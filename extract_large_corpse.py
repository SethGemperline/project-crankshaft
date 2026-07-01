from __future__ import annotations

import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


def clean(value: Any) -> str:
    return str(value or "").strip()


def safe_write_json(path: Path, data: Any) -> None:
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def walk(value: Any):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def normalize_label(label: str) -> str:
    text = clean(label).upper()
    text = re.sub(r"[^A-Z0-9]+", "_", text)
    text = re.sub(r"_+", "_", text).strip("_")

    # Light normalization for duplicate hunting.
    replacements = {
        "S": "",
        "THE": "",
        "AND": "",
        "OF": "",
        "FOR": "",
        "TO": "",
        "A": "",
        "AN": "",
    }

    parts = [
        part
        for part in text.split("_")
        if part and part not in replacements
    ]

    return "_".join(parts)


def token_set(label: str) -> set[str]:
    normalized = normalize_label(label)
    return {part for part in normalized.split("_") if part}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python extract_large_corpse.py <path_to_big_TOD.json>")
        raise SystemExit(2)

    corpse_path = Path(sys.argv[1]).resolve()
    if not corpse_path.exists():
        print(f"File not found: {corpse_path}")
        raise SystemExit(1)

    output_dir = corpse_path.parent / f"{corpse_path.stem}_analysis_extract"
    output_dir.mkdir(exist_ok=True)

    file_size_bytes = corpse_path.stat().st_size

    print(f"Loading corpse: {corpse_path}")
    print(f"Size: {file_size_bytes / (1024 * 1024):.2f} MB")

    with corpse_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    metadata = data.get("metadata", {}) if isinstance(data, dict) else {}
    payload = data.get("payload", {}) if isinstance(data, dict) else {}

    global_history = list(payload.get("global_session_history", []) or [])
    branch_state = dict(metadata.get("v6_22_branch_completion_state_by_node_id", {}) or {})

    # -----------------------------
    # Run health
    # -----------------------------
    warning_counter = Counter()

    for obj in walk(data):
        for warning in list(obj.get("warning_flags", []) or []):
            warning_counter[clean(warning)] += 1

    run_health = {
        "corpse_file": str(corpse_path),
        "file_size_bytes": file_size_bytes,
        "file_size_mb": round(file_size_bytes / (1024 * 1024), 3),
        "global_step_count": metadata.get("global_step_count") or data.get("global_step_count"),
        "runtime_step_limit": metadata.get("runtime_step_limit"),
        "runtime_step_limit_enabled": metadata.get("runtime_step_limit_enabled"),
        "latest_bridge_selected_step_type": data.get("latest_bridge_selected_step_type"),
        "latest_bridge_result_ref": data.get("latest_bridge_result_ref"),
        "latest_bridge_stop_reason": data.get("latest_bridge_stop_reason"),
        "top_level_blocking_flags": list(data.get("blocking_flags", []) or []),
        "top_warning_flags_by_count": warning_counter.most_common(50),
        "history_entry_count": len(global_history),
        "size_per_step_mb": (
            round((file_size_bytes / (1024 * 1024)) / max(1, int(metadata.get("global_step_count") or 0)), 4)
            if metadata.get("global_step_count")
            else None
        ),
    }

    safe_write_json(output_dir / "run_health.json", run_health)

    # -----------------------------
    # Tree shape
    # -----------------------------
    depth_counter = Counter()
    state_counter = Counter()
    missing_state_nodes = []
    widest_node = {"node_id": "", "label": "", "child_count": -1}

    for node_id, record in branch_state.items():
        depth = int(record.get("depth", 0) or 0)
        depth_counter[depth] += 1

        state = clean(record.get("branch_completion_state", ""))
        if state:
            state_counter[state] += 1
        else:
            state_counter["missing"] += 1
            missing_state_nodes.append({"node_id": node_id, **record})

        child_count = int(record.get("child_count", 0) or 0)
        if child_count > widest_node["child_count"]:
            widest_node = {
                "node_id": node_id,
                "label": record.get("label", node_id),
                "child_count": child_count,
                "depth": depth,
            }

    depth_bucketed = {
        "depth_0": depth_counter.get(0, 0),
        "depth_1": depth_counter.get(1, 0),
        "depth_2": depth_counter.get(2, 0),
        "depth_3": depth_counter.get(3, 0),
        "depth_4": depth_counter.get(4, 0),
        "depth_5_plus": sum(count for depth, count in depth_counter.items() if depth >= 5),
    }

    tree_shape = {
        "node_count": len(branch_state),
        "max_depth": max(depth_counter.keys()) if depth_counter else None,
        "depth_distribution_raw": dict(sorted(depth_counter.items())),
        "depth_distribution_bucketed": depth_bucketed,
        "branch_completion_state_counts": dict(state_counter),
        "missing_state_nodes": missing_state_nodes,
        "widest_node": widest_node,
        "nodes": branch_state,
    }

    safe_write_json(output_dir / "tree_shape.json", tree_shape)

    # -----------------------------
    # Seed growth events
    # -----------------------------
    seed_growth_events = []

    for entry in global_history:
        if not isinstance(entry, dict):
            continue

        if entry.get("v6_19_seed_conductor") or entry.get("step_type") == "seed_check":
            seed_growth_events.append(entry)

        if entry.get("v6_17_seed_decomposition"):
            seed_growth_events.append(entry)

    safe_write_json(output_dir / "seed_growth_events.json", seed_growth_events)

    # -----------------------------
    # Possible duplicate labels
    # -----------------------------
    label_records = []

    for node_id, record in branch_state.items():
        label = clean(record.get("label", node_id))
        label_records.append(
            {
                "node_id": node_id,
                "label": label,
                "normalized": normalize_label(label),
                "tokens": sorted(token_set(label)),
                "parent_objective_node_id": record.get("parent_objective_node_id", ""),
                "depth": record.get("depth", 0),
                "child_count": record.get("child_count", 0),
                "branch_completion_state": record.get("branch_completion_state", ""),
            }
        )

    duplicate_candidates = []

    for i, left in enumerate(label_records):
        for right in label_records[i + 1:]:
            left_tokens = set(left["tokens"])
            right_tokens = set(right["tokens"])
            score = jaccard(left_tokens, right_tokens)

            substring_hit = (
                left["normalized"]
                and right["normalized"]
                and (
                    left["normalized"] in right["normalized"]
                    or right["normalized"] in left["normalized"]
                )
            )

            same_parent = (
                clean(left.get("parent_objective_node_id"))
                and left.get("parent_objective_node_id") == right.get("parent_objective_node_id")
            )

            if score >= 0.5 or substring_hit:
                duplicate_candidates.append(
                    {
                        "score": round(score, 3),
                        "same_parent": bool(same_parent),
                        "left": left,
                        "right": right,
                        "substring_hit": bool(substring_hit),
                    }
                )

    duplicate_candidates.sort(
        key=lambda item: (
            not item["same_parent"],
            -float(item["score"]),
            item["left"]["label"],
            item["right"]["label"],
        )
    )

    safe_write_json(
        output_dir / "possible_duplicate_labels.json",
        duplicate_candidates[:200],
    )

    # -----------------------------
    # Retrieval events
    # -----------------------------
    retrieval_events = {
        "v7_5_retrieval_events": metadata.get("v7_5_retrieval_events"),
        "v7_5_retrieval_failures": metadata.get("v7_5_retrieval_failures"),
        "v7_5_retrieval_event_records": metadata.get("v7_5_retrieval_event_records", []),
        "v7_5_retrieval_failure_records": metadata.get("v7_5_retrieval_failure_records", []),
        "v7_8_synthesis_retrieval_events": metadata.get("v7_8_synthesis_retrieval_events"),
        "v7_8_synthesis_retrieval_failures": metadata.get("v7_8_synthesis_retrieval_failures"),
        "v7_8_synthesis_retrieval_event_records": metadata.get("v7_8_synthesis_retrieval_event_records", []),
        "v7_8_synthesis_retrieval_failure_records": metadata.get("v7_8_synthesis_retrieval_failure_records", []),
        "v7_1_trunk_commitment_count": metadata.get("v7_1_trunk_commitment_count"),
        "v7_5_trunk_total_commitments": metadata.get("v7_5_trunk_total_commitments"),
        "v7_5_trunk_embedded_commitments": metadata.get("v7_5_trunk_embedded_commitments"),
        "v7_3_embedding_failures": metadata.get("v7_3_embedding_failures"),
        "v7_3_embedding_failure_records": metadata.get("v7_3_embedding_failure_records", []),
        "v7_2_trunk_text_stats": metadata.get("v7_2_trunk_text_stats", {}),
    }

    safe_write_json(output_dir / "retrieval_events.json", retrieval_events)

    # -----------------------------
    # Late history tail
    # -----------------------------
    safe_write_json(
        output_dir / "late_history_tail.json",
        global_history[-100:],
    )

    # -----------------------------
    # Prompt record samples
    # -----------------------------
    prompt_samples = []
    answer_synthesis_samples = []
    leaf_samples = []

    for obj in walk(data):
        if not isinstance(obj, dict):
            continue

        prompt_type = clean(obj.get("prompt_type", ""))
        prompt_text = clean(obj.get("prompt_text", ""))

        if not prompt_text:
            continue

        sample = {
            "prompt_type": prompt_type,
            "node_id": obj.get("node_id", ""),
            "node_label": obj.get("node_label", ""),
            "metadata": obj.get("metadata", {}),
            "prompt_text_head": prompt_text[:2500],
            "prompt_text_tail": prompt_text[-2500:],
            "prompt_text_chars": len(prompt_text),
        }

        if prompt_type:
            prompt_samples.append(sample)

        if prompt_type == "answer_synthesis":
            answer_synthesis_samples.append(sample)

        if prompt_type == "leaf_execution":
            leaf_samples.append(sample)

    safe_write_json(output_dir / "prompt_record_samples.json", prompt_samples[-80:])
    safe_write_json(output_dir / "late_answer_synthesis_prompt_samples.json", answer_synthesis_samples[-20:])
    safe_write_json(output_dir / "late_leaf_prompt_samples.json", leaf_samples[-20:])

    # -----------------------------
    # Top strain starter slices
    # -----------------------------
    top_strain_slices = {
        "run_health": run_health,
        "tree_shape_summary": {
            key: value
            for key, value in tree_shape.items()
            if key != "nodes"
        },
        "seed_growth_events_tail": seed_growth_events[-25:],
        "possible_duplicate_labels_top_50": duplicate_candidates[:50],
        "retrieval_summary": {
            key: value
            for key, value in retrieval_events.items()
            if not key.endswith("_records")
        },
        "late_history_tail_40": global_history[-40:],
    }

    safe_write_json(output_dir / "top_strain_slices.json", top_strain_slices)

    # -----------------------------
    # Main compact summary
    # -----------------------------
    corpse_summary = {
        "run_health": run_health,
        "tree_shape_summary": {
            key: value
            for key, value in tree_shape.items()
            if key != "nodes"
        },
        "seed_growth_event_count": len(seed_growth_events),
        "possible_duplicate_candidate_count": len(duplicate_candidates),
        "top_duplicate_candidates": duplicate_candidates[:25],
        "retrieval_summary": {
            key: value
            for key, value in retrieval_events.items()
            if not key.endswith("_records")
        },
    }

    safe_write_json(output_dir / "corpse_summary.json", corpse_summary)

    zip_path = output_dir.with_suffix(".zip")

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(output_dir.glob("*.json")):
            zf.write(file_path, arcname=file_path.name)

    print("")
    print("Extraction complete.")
    print(f"Output folder: {output_dir}")
    print(f"Bundle zip:    {zip_path}")
    print(f"Bundle size:   {zip_path.stat().st_size / (1024 * 1024):.2f} MB")


if __name__ == "__main__":
    main()