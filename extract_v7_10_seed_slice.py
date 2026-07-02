from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


NEEDLES = [
    "seed_conductor",
    "seed_check",
    "SEED_GROWTH",
    "You are the Seed conductor",
    "EXISTING DEPTH",
    "existing_children",
    "v6_19_target_branch",
    "v6_19_children_added",
    "v6_19_apply_seed_conductor_payload_added_zero_children",
]


def clean_text(value: Any, limit: int = 60000) -> str:
    text = str(value or "")

    if len(text) > limit:
        return text[:limit] + "\n...[truncated]..."

    return text


def object_contains_seed_marker(value: Any) -> bool:
    try:
        text = json.dumps(value, ensure_ascii=False)
    except TypeError:
        text = str(value)

    return any(needle in text for needle in NEEDLES)


def shrink(value: Any) -> Any:
    if isinstance(value, dict):
        kept: dict[str, Any] = {}

        for key, item in value.items():
            key_text = str(key)

            if key_text in {
                "global_step",
                "step_type",
                "node_id",
                "node_label",
                "result_ref",
                "stop_reason",
                "blocking_flags",
                "warning_flags",
                "v6_19_target_branch",
                "v6_19_children_added",
                "v6_22_seed_branch_records",
                "v6_22_seed_depth_clear_contributed_branches",
                "v6_22_seed_pending_depth_branches",
                "seed_conducted",
                "v6_19_seed_conductor",
                "prompt_type",
                "prompt_text",
                "raw_response",
                "parsed_output",
                "parsed_text",
                "metadata",
                "provider_prompt_snapshot",
                "prompt_snapshot",
                "request",
                "response",
                "text",
                "output",
                "result",
                "summary",
            }:
                kept[key_text] = shrink(item)
                continue

            if any(needle in key_text for needle in NEEDLES):
                kept[key_text] = shrink(item)
                continue

            if isinstance(item, str) and any(needle in item for needle in NEEDLES):
                kept[key_text] = clean_text(item)

        return kept

    if isinstance(value, list):
        shrunk_items = []

        for item in value:
            if object_contains_seed_marker(item):
                shrunk_items.append(shrink(item))

        return shrunk_items[:80]

    if isinstance(value, str):
        return clean_text(value)

    return value


def walk(value: Any, path: str = "$", results: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    if results is None:
        results = []

    if len(results) >= 200:
        return results

    if isinstance(value, dict):
        if object_contains_seed_marker(value):
            results.append(
                {
                    "path": path,
                    "item": shrink(value),
                }
            )

        for key, item in value.items():
            walk(item, f"{path}.{key}", results)

    elif isinstance(value, list):
        for index, item in enumerate(value):
            walk(item, f"{path}[{index}]", results)

    return results


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(
            "Usage: python extract_v7_10_seed_slice.py <full_corpse_json_path>"
        )

    input_path = Path(sys.argv[1])
    output_path = input_path.with_name(input_path.stem + "_seed_slice.json")

    with input_path.open("r", encoding="utf-8") as file:
        full_corpse = json.load(file)

    results = walk(full_corpse)

    seed_slice = {
        "slice_kind": "v7_10_seed_visibility_diagnostic_slice",
        "source_file": input_path.name,
        "item_count": len(results),
        "items": results,
    }

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(seed_slice, file, indent=2, ensure_ascii=False)

    print(f"Wrote: {output_path}")
    print(f"Items: {len(results)}")


if __name__ == "__main__":
    main()