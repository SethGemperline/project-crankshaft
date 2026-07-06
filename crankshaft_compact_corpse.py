from __future__ import annotations

import copy
import json
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


COMPACT_CORPSE_VERSION = "v7_9_compact_diagnostic_corpse"

DEFAULT_LATE_LEAF_OUTPUT_LIMIT = 8
DEFAULT_LATE_SYNTHESIS_OUTPUT_LIMIT = 6
DEFAULT_LATE_HISTORY_TAIL_LIMIT = 25
DEFAULT_WIDEST_NODE_LIMIT = 10
DEFAULT_DUPLICATE_CANDIDATE_LIMIT = 200
V7_16_EXPANDED_DIAGNOSTIC_SUMMARY_MAX_CHARS = 1200

UNAVAILABLE_STATUS = "unavailable"


def unavailable(reason: str, *, field: str = "") -> dict[str, str]:
    marker = {
        "status": UNAVAILABLE_STATUS,
        "reason": str(reason or "missing_source_data"),
    }

    if field:
        marker["field"] = str(field)

    return marker


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _dict_or_empty(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return value

    return {}


def _list_or_empty(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value

    return []


def _json_safe_copy(value: Any) -> Any:
    return copy.deepcopy(value)


def _walk(value: Any):
    if isinstance(value, dict):
        yield value

        for child in value.values():
            yield from _walk(child)

    elif isinstance(value, list):
        for child in value:
            yield from _walk(child)


def _value_at_path(value: Any, path: tuple[Any, ...]) -> Any:
    current = value

    for key in path:
        if isinstance(current, dict) and key in current:
            current = current[key]
            continue

        if isinstance(current, list) and isinstance(key, int) and 0 <= key < len(current):
            current = current[key]
            continue

        return None

    return current


def _first_available(
    value: Any,
    paths: list[tuple[Any, ...]],
    *,
    field: str,
) -> Any:
    for path in paths:
        found = _value_at_path(value, path)

        if found is not None:
            return _json_safe_copy(found)

    return unavailable("missing_source_data", field=field)


def _metadata(full_capture: dict[str, Any]) -> dict[str, Any]:
    return _dict_or_empty(full_capture.get("metadata"))


def _payload(full_capture: dict[str, Any]) -> dict[str, Any]:
    return _dict_or_empty(full_capture.get("payload"))


def _global_history_entries(full_capture: dict[str, Any]) -> list[dict[str, Any]]:
    payload = _payload(full_capture)
    global_history = payload.get("global_session_history")

    if isinstance(global_history, list):
        return [
            entry
            for entry in global_history
            if isinstance(entry, dict)
        ]

    return []


def _runtime_history_entries(full_capture: dict[str, Any]) -> list[dict[str, Any]]:
    payload = _payload(full_capture)
    runtime_history_state = _dict_or_empty(payload.get("runtime_history_state"))
    runtime_entries = runtime_history_state.get("entries")

    if isinstance(runtime_entries, list):
        return [
            entry
            for entry in runtime_entries
            if isinstance(entry, dict)
        ]

    return []


def _history_entries(full_capture: dict[str, Any]) -> list[dict[str, Any]]:
    global_entries = _global_history_entries(full_capture)

    if global_entries:
        return global_entries

    return _runtime_history_entries(full_capture)


def _warning_family_counts(full_capture: dict[str, Any]) -> dict[str, int]:
    counter: Counter[str] = Counter()

    for obj in _walk(full_capture):
        for key in ("warning_flags", "blocking_flags"):
            flags = obj.get(key)

            if not isinstance(flags, list):
                continue

            for flag in flags:
                clean_flag = _clean_text(flag)

                if clean_flag:
                    counter[clean_flag] += 1

    return dict(
        sorted(
            counter.items(),
            key=lambda item: (-item[1], item[0]),
        )
    )


def _build_run_health(full_capture: dict[str, Any]) -> dict[str, Any]:
    history = _history_entries(full_capture)

    return {
        "global_step_count": _first_available(
            full_capture,
            [
                ("metadata", "global_step_count"),
                ("payload", "global_step_count"),
                ("global_step_count",),
                ("step_count",),
            ],
            field="global_step_count",
        ),
        "step_limit": _first_available(
            full_capture,
            [
                ("metadata", "runtime_step_limit"),
            ],
            field="runtime_step_limit",
        ),
        "step_limit_enabled": _first_available(
            full_capture,
            [
                ("metadata", "runtime_step_limit_enabled"),
            ],
            field="runtime_step_limit_enabled",
        ),
        "stop_reason": _first_available(
            full_capture,
            [
                ("latest_bridge_stop_reason",),
                ("payload", "latest_bridge_result", "final_stop_reason"),
                ("payload", "latest_bridge_result", "stop_reason"),
            ],
            field="stop_reason",
        ),
        "latest_step_type": _first_available(
            full_capture,
            [
                ("latest_bridge_selected_step_type",),
                ("last_step_type",),
            ],
            field="latest_step_type",
        ),
        "top_level_blocking_flags": _json_safe_copy(
            _list_or_empty(full_capture.get("blocking_flags"))
        ),
        "history_entry_count": len(history),
        "warning_family_counts": _warning_family_counts(full_capture),
    }


def _normalize_label(label: str) -> str:
    text = _clean_text(label).upper()
    text = re.sub(r"[^A-Z0-9]+", "_", text)
    text = re.sub(r"_+", "_", text).strip("_")

    stop_words = {
        "A",
        "AN",
        "AND",
        "FOR",
        "OF",
        "THE",
        "TO",
    }

    return "_".join(
        part
        for part in text.split("_")
        if part and part not in stop_words
    )


def _token_set(label: str) -> set[str]:
    return {
        part
        for part in _normalize_label(label).split("_")
        if part
    }


def _jaccard(left: set[str], right: set[str]) -> float:
    if not left and not right:
        return 1.0

    if not left or not right:
        return 0.0

    return len(left & right) / len(left | right)


def _branch_state(full_capture: dict[str, Any]) -> dict[str, Any]:
    state = _metadata(full_capture).get(
        "v6_22_branch_completion_state_by_node_id"
    )

    if isinstance(state, dict):
        return state

    return {}


def _record_node_label(node_id: str, record: dict[str, Any]) -> str:
    return (
        _clean_text(record.get("label"))
        or _clean_text(record.get("node_label"))
        or _clean_text(record.get("objective_label"))
        or _clean_text(node_id)
    )


def _record_parent_id(record: dict[str, Any]) -> str:
    return (
        _clean_text(record.get("parent_objective_node_id"))
        or _clean_text(record.get("parent_node_id"))
        or _clean_text(record.get("parent_id"))
    )


def _build_tree_shape(full_capture: dict[str, Any]) -> dict[str, Any]:
    state = _branch_state(full_capture)

    if not state:
        marker = unavailable(
            "metadata.v6_22_branch_completion_state_by_node_id missing",
            field="tree_shape",
        )

        return {
            "available": False,
            "unavailable": marker,
            "total_node_count": marker,
            "max_depth": marker,
            "depth_distribution": marker,
            "branch_completion_state_counts": marker,
            "widest_nodes": marker,
            "missing_state_nodes": marker,
        }

    depth_counter: Counter[int] = Counter()
    state_counter: Counter[str] = Counter()
    missing_state_nodes: list[dict[str, Any]] = []
    widest_records: list[dict[str, Any]] = []

    for node_id, raw_record in state.items():
        record = _dict_or_empty(raw_record)
        depth = int(record.get("depth", 0) or 0)
        depth_counter[depth] += 1

        branch_state = _clean_text(
            record.get("branch_completion_state")
            or record.get("completion_state")
            or record.get("state")
        )

        if branch_state:
            state_counter[branch_state] += 1
        else:
            state_counter["missing"] += 1
            missing_state_nodes.append(
                {
                    "node_id": node_id,
                    "label": _record_node_label(node_id, record),
                    "depth": depth,
                }
            )

        widest_records.append(
            {
                "node_id": node_id,
                "label": _record_node_label(node_id, record),
                "depth": depth,
                "direct_child_count": int(record.get("child_count", 0) or 0),
            }
        )

    widest_records.sort(
        key=lambda record: (
            -int(record.get("direct_child_count", 0)),
            record["label"],
        )
    )

    depth_distribution = {
        "depth_0": depth_counter.get(0, 0),
        "depth_1": depth_counter.get(1, 0),
        "depth_2": depth_counter.get(2, 0),
        "depth_3": depth_counter.get(3, 0),
        "depth_4": depth_counter.get(4, 0),
        "depth_5_plus": sum(
            count
            for depth, count in depth_counter.items()
            if depth >= 5
        ),
        "raw": dict(sorted(depth_counter.items())),
    }

    return {
        "available": True,
        "total_node_count": len(state),
        "max_depth": max(depth_counter.keys()) if depth_counter else 0,
        "depth_distribution": depth_distribution,
        "branch_completion_state_counts": dict(state_counter),
        "widest_nodes": widest_records[:DEFAULT_WIDEST_NODE_LIMIT],
        "missing_state_nodes": missing_state_nodes,
    }


def _looks_like_child_proposal_item(value: Any) -> bool:
    if not isinstance(value, dict):
        return False

    label = (
        value.get("label")
        or value.get("node_label")
        or value.get("child_label")
        or value.get("objective_label")
        or value.get("domain_label")
        or value.get("name")
    )
    purpose = (
        value.get("purpose")
        or value.get("description")
        or value.get("child_purpose")
        or value.get("task_description")
        or value.get("objective_description")
    )

    return bool(_clean_text(label)) and bool(_clean_text(purpose))


def _proposal_item_to_record(value: dict[str, Any]) -> dict[str, str]:
    return {
        "label": _clean_text(
            value.get("label")
            or value.get("node_label")
            or value.get("child_label")
            or value.get("objective_label")
            or value.get("domain_label")
            or value.get("name")
        ),
        "purpose": _clean_text(
            value.get("purpose")
            or value.get("description")
            or value.get("child_purpose")
            or value.get("task_description")
            or value.get("objective_description")
        ),
    }


def _extract_proposed_children_from_known_keys(
    entry: dict[str, Any],
) -> list[dict[str, str]]:
    candidate_keys = {
        "seed_domains",
        "domains",
        "proposed_children",
        "proposed_child_nodes",
        "proposed_child_specs",
        "proposed_seed_children",
        "seed_child_proposals",
        "child_proposals",
        "children_to_add",
        "children_added",
        "parsed_children",
        "parsed_seed_children",
    }

    proposals: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()

    for obj in _walk(entry):
        for key, value in obj.items():
            if key not in candidate_keys or not isinstance(value, list):
                continue

            for item in value:
                if not _looks_like_child_proposal_item(item):
                    continue

                record = _proposal_item_to_record(item)
                identity = (record["label"], record["purpose"])

                if identity in seen:
                    continue

                seen.add(identity)
                proposals.append(record)

    return proposals


def _seed_apply_zero_reason(entry: dict[str, Any]) -> Any:
    exact_keys = (
        "apply_zero_reason",
        "zero_children_reason",
        "seed_apply_block_reason",
        "seed_conductor_apply_block_reason",
    )

    for obj in _walk(entry):
        for key in exact_keys:
            if key in obj and _clean_text(obj.get(key)):
                return _clean_text(obj.get(key))

    flags = []

    for key in ("blocking_flags", "warning_flags"):
        for flag in _list_or_empty(entry.get(key)):
            clean_flag = _clean_text(flag)

            if clean_flag:
                flags.append(clean_flag)

    if flags:
        return {
            "source": "blocking_or_warning_flags",
            "flags": flags,
        }

    result_ref = _clean_text(entry.get("result_ref"))
    stop_reason = _clean_text(entry.get("stop_reason"))

    if result_ref or stop_reason:
        return {
            "source": "result_ref_or_stop_reason",
            "result_ref": result_ref,
            "stop_reason": stop_reason,
        }

    return unavailable(
        "apply-zero reason not present in source event",
        field="seed_apply_zero_reason",
    )


def _entry_is_seed_activation(entry: dict[str, Any]) -> bool:
    if entry.get("v6_17_seed_decomposition"):
        return True

    if entry.get("v6_19_seed_conductor"):
        return True

    if _clean_text(entry.get("step_type")) == "seed_check":
        return True

    if _clean_text(entry.get("result_ref")) in {
        "seed_conductor_result",
        "seed_conductor_apply_blocked",
        "v6_17_seed_decomposition_result",
    }:
        return True

    return False


def _v7_15_seed_maturity_fields_from_entry(
    entry: dict[str, Any],
) -> dict[str, Any]:
    maturity_context = _dict_or_empty(
        entry.get("v7_15_seed_maturity_context")
    )

    def field_value(key: str) -> Any:
        if key in entry:
            return _json_safe_copy(entry.get(key))

        if key in maturity_context:
            return _json_safe_copy(maturity_context.get(key))

        return unavailable(
            "V7.15 maturity field missing from source event",
            field=key,
        )

    return {
        "v7_15_local_branch_mature": field_value(
            "v7_15_local_branch_mature"
        ),
        "v7_15_recursive_tree_mature": field_value(
            "v7_15_recursive_tree_mature"
        ),
        "v7_15_recursive_pending_depth": field_value(
            "v7_15_recursive_pending_depth"
        ),
        "v7_15_recursive_pending_descendant_count": field_value(
            "v7_15_recursive_pending_descendant_count"
        ),
        "v7_15_recursive_pending_descendants": field_value(
            "v7_15_recursive_pending_descendants"
        ),
        "v7_15_recursive_pending_depth_cycle_detected": field_value(
            "v7_15_recursive_pending_depth_cycle_detected"
        ),
        "v7_15_recursive_pending_depth_blocking_flags": field_value(
            "v7_15_recursive_pending_depth_blocking_flags"
        ),
        "v7_15_seed_branch_maturity_records": field_value(
            "v7_15_seed_branch_maturity_records"
        ),
    }


def _build_seed_growth_events(full_capture: dict[str, Any]) -> dict[str, Any]:
    history = _history_entries(full_capture)

    if not history:
        return {
            "available": False,
            "unavailable": unavailable(
                "runtime history missing",
                field="seed_growth_events",
            ),
            "count": 0,
            "items": [],
        }

    seed_events: list[dict[str, Any]] = []

    for entry in history:
        if not _entry_is_seed_activation(entry):
            continue

        children_added = entry.get("v6_19_children_added")
        v7_10_1_proposed_children = entry.get(
            "v7_10_1_parsed_proposed_children"
        )
        legacy_proposed_children = _extract_proposed_children_from_known_keys(entry)

        if isinstance(v7_10_1_proposed_children, list):
            proposed_children_value: Any = _json_safe_copy(
                v7_10_1_proposed_children
            )
            proposed_children_source = "v7_10_1_parsed_proposed_children"
        elif legacy_proposed_children:
            proposed_children_value = legacy_proposed_children
            proposed_children_source = "legacy_known_keys"
        else:
            proposed_children_value = unavailable(
                "exact proposed child labels/purposes not present in source event",
                field="seed_growth_events.proposed_children",
            )
            proposed_children_source = "unavailable"

        target_branch = (
            _clean_text(entry.get("v7_10_1_parsed_target_branch", ""))
            or _clean_text(entry.get("v6_19_target_branch", ""))
        )

        event_record = {
            **_v7_15_seed_maturity_fields_from_entry(entry),
            "global_step": entry.get(
                "global_step",
                entry.get(
                    "step_number",
                    unavailable("missing global step", field="global_step"),
                ),
            ),
            "step_type": entry.get("step_type", ""),
            "node_id": entry.get("node_id", ""),
            "node_label": entry.get("node_label", ""),
            "result_ref": entry.get("result_ref", ""),
            "target_branch": target_branch,
            "children_added": (
                children_added
                if children_added is not None
                else unavailable(
                    "children added count missing",
                    field="v6_19_children_added",
                )
            ),
            "proposed_children": proposed_children_value,
            "proposed_children_source": proposed_children_source,
            "blocking_flags": _json_safe_copy(
                _list_or_empty(entry.get("blocking_flags"))
            ),
            "warning_flags": _json_safe_copy(
                _list_or_empty(entry.get("warning_flags"))
            ),
        }

        if entry.get("v7_10_1_seed_diagnostic_capture"):
            event_record["v7_10_1_seed_diagnostic_capture"] = True
            event_record["raw_seed_response"] = _json_safe_copy(
                entry.get(
                    "v7_10_1_raw_seed_response",
                    unavailable(
                        "raw Seed response missing from V7.10.1 source event",
                        field="v7_10_1_raw_seed_response",
                    ),
                )
            )
            event_record["raw_seed_response_chars"] = entry.get(
                "v7_10_1_raw_seed_response_chars",
                unavailable(
                    "raw Seed response character count missing",
                    field="v7_10_1_raw_seed_response_chars",
                ),
            )
            event_record["parsed_target_branch"] = _json_safe_copy(
                entry.get(
                    "v7_10_1_parsed_target_branch",
                    unavailable(
                        "parsed target branch missing from V7.10.1 source event",
                        field="v7_10_1_parsed_target_branch",
                    ),
                )
            )
            event_record["existing_children_snapshot"] = _json_safe_copy(
                entry.get(
                    "v7_10_1_existing_children_snapshot",
                    unavailable(
                        "existing children snapshot missing from V7.10.1 source event",
                        field="v7_10_1_existing_children_snapshot",
                    ),
                )
            )
            event_record["prompt_flags_present"] = _json_safe_copy(
                entry.get(
                    "v7_10_1_prompt_flags_present",
                    unavailable(
                        "prompt flags missing from V7.10.1 source event",
                        field="v7_10_1_prompt_flags_present",
                    ),
                )
            )
            event_record["prompt_text_excerpt"] = _json_safe_copy(
                entry.get(
                    "v7_10_1_prompt_text_excerpt",
                    unavailable(
                        "prompt text excerpt missing from V7.10.1 source event",
                        field="v7_10_1_prompt_text_excerpt",
                    ),
                )
            )
            event_record["prompt_text_chars"] = entry.get(
                "v7_10_1_prompt_text_chars",
                unavailable(
                    "prompt text character count missing",
                    field="v7_10_1_prompt_text_chars",
                ),
            )
            event_record["apply_outcome"] = _json_safe_copy(
                entry.get(
                    "v7_10_1_apply_outcome",
                    unavailable(
                        "apply outcome missing from V7.10.1 source event",
                        field="v7_10_1_apply_outcome",
                    ),
                )
            )
            event_record["diagnostic_bounds"] = _json_safe_copy(
                entry.get(
                    "v7_10_1_diagnostic_bounds",
                    unavailable(
                        "diagnostic bounds missing from V7.10.1 source event",
                        field="v7_10_1_diagnostic_bounds",
                    ),
                )
            )
        else:
            event_record["v7_10_1_seed_diagnostic_capture"] = False

        try:
            numeric_children_added = int(children_added or 0)
        except (TypeError, ValueError):
            numeric_children_added = 0

        if numeric_children_added == 0 and entry.get("v6_19_seed_conductor"):
            event_record["apply_zero_reason"] = _seed_apply_zero_reason(entry)

        seed_events.append(event_record)

    return {
        "available": True,
        "count": len(seed_events),
        "items": seed_events,
    }

def _build_duplicate_candidates(full_capture: dict[str, Any]) -> dict[str, Any]:
    state = _branch_state(full_capture)

    if not state:
        return {
            "available": False,
            "unavailable": unavailable(
                "metadata.v6_22_branch_completion_state_by_node_id missing",
                field="duplicate_candidates",
            ),
            "count": 0,
            "items": [],
        }

    records_by_parent: dict[str, list[dict[str, Any]]] = defaultdict(list)
    labels_by_id: dict[str, str] = {}

    for node_id, raw_record in state.items():
        record = _dict_or_empty(raw_record)
        labels_by_id[node_id] = _record_node_label(node_id, record)

    for node_id, raw_record in state.items():
        record = _dict_or_empty(raw_record)
        parent_id = _record_parent_id(record)

        if not parent_id:
            continue

        label = _record_node_label(node_id, record)

        records_by_parent[parent_id].append(
            {
                "node_id": node_id,
                "label": label,
                "normalized": _normalize_label(label),
                "tokens": sorted(_token_set(label)),
                "parent_node_id": parent_id,
                "parent_label": labels_by_id.get(parent_id, parent_id),
                "depth": record.get("depth", 0),
            }
        )

    candidates: list[dict[str, Any]] = []

    for parent_id, siblings in records_by_parent.items():
        for index, left in enumerate(siblings):
            for right in siblings[index + 1:]:
                left_tokens = set(left["tokens"])
                right_tokens = set(right["tokens"])
                score = _jaccard(left_tokens, right_tokens)

                substring_hit = bool(
                    left["normalized"]
                    and right["normalized"]
                    and (
                        left["normalized"] in right["normalized"]
                        or right["normalized"] in left["normalized"]
                    )
                )

                if score < 0.5 and not substring_hit:
                    continue

                candidates.append(
                    {
                        "parent_node_id": parent_id,
                        "parent_label": labels_by_id.get(parent_id, parent_id),
                        "score": round(score, 3),
                        "substring_hit": substring_hit,
                        "left": left,
                        "right": right,
                    }
                )

    candidates.sort(
        key=lambda item: (
            item["parent_label"],
            -float(item["score"]),
            item["left"]["label"],
            item["right"]["label"],
        )
    )

    return {
        "available": True,
        "count": len(candidates),
        "items": candidates[:DEFAULT_DUPLICATE_CANDIDATE_LIMIT],
    }


def _build_trunk_stats(full_capture: dict[str, Any]) -> dict[str, Any]:
    metadata = _metadata(full_capture)
    v7_15_trunk_summary = metadata.get("v7_15_trunk_commitment_summary")

    if not isinstance(v7_15_trunk_summary, dict):
        v7_15_trunk_summary = unavailable(
            "missing V7.15 trunk commitment summary",
            field="v7_15_trunk_commitment_summary",
        )

    if isinstance(v7_15_trunk_summary, dict):
        per_node_commitments = v7_15_trunk_summary.get(
            "by_node",
            unavailable(
                "missing per-node trunk commitment breakdown",
                field="v7_15_trunk_commitment_summary.by_node",
            ),
        )
    else:
        per_node_commitments = unavailable(
            "missing V7.15 trunk commitment summary",
            field="v7_15_trunk_commitment_summary",
        )

    return {
        "commitment_count": metadata.get(
            "v7_1_trunk_commitment_count",
            metadata.get(
                "v7_5_trunk_total_commitments",
                unavailable(
                    "missing trunk count",
                    field="v7_1_trunk_commitment_count",
                ),
            ),
        ),
        "embedded_count": metadata.get(
            "v7_3_commitments_with_embedding",
            metadata.get(
                "v7_5_trunk_embedded_commitments",
                unavailable(
                    "missing embedded count",
                    field="v7_3_commitments_with_embedding",
                ),
            ),
        ),
        "embedding_failures": metadata.get(
            "v7_3_embedding_failures",
            unavailable(
                "missing embedding failure count",
                field="v7_3_embedding_failures",
            ),
        ),
        "embedding_failure_records": _json_safe_copy(
            metadata.get("v7_3_embedding_failure_records", [])
        ),
        "embedding_dimension": metadata.get(
            "v7_3_embedding_dim",
            unavailable(
                "missing embedding dimension",
                field="v7_3_embedding_dim",
            ),
        ),
        "text_length_stats": _json_safe_copy(
            metadata.get(
                "v7_2_trunk_text_stats",
                unavailable(
                    "missing trunk text stats",
                    field="v7_2_trunk_text_stats",
                ),
            )
        ),
        "v7_15_trunk_commitment_summary": _json_safe_copy(
            v7_15_trunk_summary
        ),
        "per_node_commitments": _json_safe_copy(per_node_commitments),
    }


def _scope_leak_observations(full_capture: dict[str, Any]) -> list[dict[str, Any]]:
    state = _branch_state(full_capture)

    if not state:
        return []

    parent_by_node: dict[str, str] = {}
    children_by_node: dict[str, set[str]] = defaultdict(set)

    for node_id, raw_record in state.items():
        parent_id = _record_parent_id(_dict_or_empty(raw_record))

        if not parent_id:
            continue

        parent_by_node[node_id] = parent_id
        children_by_node[parent_id].add(node_id)

    event_records = _list_or_empty(
        _metadata(full_capture).get("v7_8_synthesis_retrieval_event_records")
    )
    leaks: list[dict[str, Any]] = []

    for event in event_records:
        if not isinstance(event, dict):
            continue

        query_node_key = _clean_text(
            event.get("query_node_key")
            or event.get("node_key")
            or event.get("node_id")
        )

        if not query_node_key:
            continue

        scope_node_keys = event.get("scope_node_keys")

        if not isinstance(scope_node_keys, list):
            continue

        parent_id = parent_by_node.get(query_node_key, "")
        allowed = set(children_by_node.get(query_node_key, set()))

        if parent_id:
            allowed.update(children_by_node.get(parent_id, set()))

        allowed.discard(query_node_key)

        for scoped_node_key in scope_node_keys:
            scoped_node_key = _clean_text(scoped_node_key)

            if scoped_node_key and scoped_node_key not in allowed:
                leaks.append(
                    {
                        "query_node_key": query_node_key,
                        "leaked_scope_node_key": scoped_node_key,
                        "scope_node_keys": _json_safe_copy(scope_node_keys),
                        "allowed_scope_node_keys": sorted(allowed),
                    }
                )

    return leaks


def _build_retrieval_stats(full_capture: dict[str, Any]) -> dict[str, Any]:
    metadata = _metadata(full_capture)
    v7_5_events = _list_or_empty(metadata.get("v7_5_retrieval_event_records"))
    v7_8_events = _list_or_empty(
        metadata.get("v7_8_synthesis_retrieval_event_records")
    )

    v7_5_self_excluded = 0
    v7_5_self_violations: list[dict[str, Any]] = []

    for event in v7_5_events:
        if not isinstance(event, dict):
            continue

        if event.get("self_match_excluded"):
            v7_5_self_excluded += 1

        query_node_key = _clean_text(
            event.get("query_node_key")
            or event.get("node_key")
        )

        for item in _list_or_empty(event.get("retrieved_commitments")):
            if not isinstance(item, dict):
                continue

            if query_node_key and query_node_key == _clean_text(item.get("node_key")):
                v7_5_self_violations.append(_json_safe_copy(event))
                break

    scope_leaks = _scope_leak_observations(full_capture)

    return {
        "v7_5_leaf_events": metadata.get(
            "v7_5_retrieval_events",
            len(v7_5_events),
        ),
        "v7_5_leaf_failures": metadata.get(
            "v7_5_retrieval_failures",
            len(_list_or_empty(metadata.get("v7_5_retrieval_failure_records"))),
        ),
        "v7_5_self_match_excluded_count": v7_5_self_excluded,
        "v7_5_self_retrieval_violation_count": len(v7_5_self_violations),
        "v7_5_self_retrieval_violations": v7_5_self_violations[:20],
        "v7_8_synthesis_events": metadata.get(
            "v7_8_synthesis_retrieval_events",
            len(v7_8_events),
        ),
        "v7_8_synthesis_failures": metadata.get(
            "v7_8_synthesis_retrieval_failures",
            len(
                _list_or_empty(
                    metadata.get("v7_8_synthesis_retrieval_failure_records")
                )
            ),
        ),
        "v7_8_scope_leak_count": len(scope_leaks),
        "v7_8_scope_leak_observations": scope_leaks[:20],
        "v7_5_failure_records": _json_safe_copy(
            _list_or_empty(metadata.get("v7_5_retrieval_failure_records"))
        ),
        "v7_8_failure_records": _json_safe_copy(
            _list_or_empty(
                metadata.get("v7_8_synthesis_retrieval_failure_records")
            )
        ),
    }


def _entry_text_from_paths(
    entry: dict[str, Any],
    paths: list[tuple[Any, ...]],
) -> str:
    for path in paths:
        value = _value_at_path(entry, path)
        text = _clean_text(value)

        if text:
            return text

    return ""


def _v7_16_bounded_diagnostic_text(
    value: Any,
    max_chars: int = V7_16_EXPANDED_DIAGNOSTIC_SUMMARY_MAX_CHARS,
) -> str:
    text = _clean_text(value)
    safe_max_chars = max(1, int(max_chars or 1))

    if len(text) <= safe_max_chars:
        return text

    suffix = "..."
    available_chars = max(1, safe_max_chars - len(suffix))

    return text[:available_chars].rstrip() + suffix


def _entry_text_report_from_paths(
    entry: dict[str, Any],
    paths: list[tuple[str, tuple[Any, ...]]],
) -> dict[str, Any]:
    for source_name, path in paths:
        value = _value_at_path(entry, path)
        text = _clean_text(value)

        if text:
            bounded_text = _v7_16_bounded_diagnostic_text(text)

            return {
                "available": True,
                "source": source_name,
                "text": bounded_text,
                "text_chars": len(text),
                "bounded_text_chars": len(bounded_text),
                "bounded": len(bounded_text) < len(text),
                "max_chars": V7_16_EXPANDED_DIAGNOSTIC_SUMMARY_MAX_CHARS,
            }

    return {
        "available": False,
        "source": "",
        "text": "",
        "text_chars": 0,
        "bounded_text_chars": 0,
        "bounded": False,
        "max_chars": V7_16_EXPANDED_DIAGNOSTIC_SUMMARY_MAX_CHARS,
    }


def _entry_step(entry: dict[str, Any]) -> Any:
    return entry.get("global_step", entry.get("step_number", ""))


def _latest_items_by_step(
    items: list[dict[str, Any]],
    limit: int,
) -> list[dict[str, Any]]:
    if limit <= 0:
        return []

    def step_sort_key(item: dict[str, Any]) -> int:
        try:
            return int(_entry_step(item) or 0)
        except (TypeError, ValueError):
            return 0

    ordered = sorted(
        list(items or []),
        key=step_sort_key,
        reverse=True,
    )

    return ordered[:limit]


def _build_late_leaf_outputs(
    full_capture: dict[str, Any],
    limit: int,
) -> dict[str, Any]:
    outputs: list[dict[str, Any]] = []
    output_history = _runtime_history_entries(full_capture) or _history_entries(full_capture)

    for entry in output_history:
        metadata = _dict_or_empty(entry.get("metadata"))
        is_leaf = (
            _clean_text(entry.get("step_type")) == "execute_leaf"
            or _clean_text(entry.get("result_ref")) == "live_leaf_execution_result"
            or "parsed_leaf_output" in metadata
            or "live_leaf_execution_result_ref" in metadata
        )

        if not is_leaf:
            continue

        text = _entry_text_from_paths(
            entry,
            [
                ("metadata", "parsed_leaf_output"),
                ("metadata", "parsed_output", "parsed_text"),
                ("metadata", "provider_result", "response", "text"),
                ("metadata", "provider_result", "response_text"),
                ("metadata", "provider_result", "raw_output"),
            ],
        )

        if not text:
            text_value: Any = unavailable(
                "actual leaf output text not present in source event",
                field="late_leaf_outputs.text",
            )
        else:
            text_value = text

        outputs.append(
            {
                "global_step": _entry_step(entry),
                "step_type": entry.get("step_type", ""),
                "node_id": entry.get("node_id", ""),
                "node_label": entry.get("node_label", ""),
                "result_ref": entry.get("result_ref", ""),
                "text": text_value,
                "text_chars": len(text) if text else 0,
            }
        )

    return {
        "available": bool(outputs),
        "limit": limit,
        "count": len(outputs[-limit:]),
        "items": outputs[-limit:],
        "unavailable": (
            None
            if outputs
            else unavailable("no leaf output events found", field="late_leaf_outputs")
        ),
    }


def _build_late_synthesis_outputs(
    full_capture: dict[str, Any],
    limit: int,
) -> dict[str, Any]:
    outputs: list[dict[str, Any]] = []
    output_history = _runtime_history_entries(full_capture) or _history_entries(full_capture)

    for entry in output_history:
        metadata = _dict_or_empty(entry.get("metadata"))
        is_synthesis = (
            _clean_text(entry.get("step_type")) == "answer_synthesis"
            or _clean_text(entry.get("result_ref")) == "live_answer_synthesis_result"
            or "answer_synthesis" in metadata
            or "live_answer_synthesis_result_ref" in metadata
        )

        if not is_synthesis:
            continue

        diagnostic_report = _entry_text_report_from_paths(
            entry,
            [
                (
                    "metadata.parsed_output.parsed_text",
                    ("metadata", "parsed_output", "parsed_text"),
                ),
                ("metadata.answer_synthesis", ("metadata", "answer_synthesis")),
                (
                    "metadata.objective_interpretation",
                    ("metadata", "objective_interpretation"),
                ),
                (
                    "metadata.provider_result.response.text",
                    ("metadata", "provider_result", "response", "text"),
                ),
                (
                    "metadata.provider_result.response_text",
                    ("metadata", "provider_result", "response_text"),
                ),
                (
                    "metadata.provider_result.raw_output",
                    ("metadata", "provider_result", "raw_output"),
                ),
                ("result_summary", ("result_summary",)),
            ],
        )
        short_summary = _entry_text_from_paths(
            entry,
            [
                ("result_summary",),
                ("metadata", "answer_synthesis"),
                ("metadata", "result_summary"),
            ],
        )

        if not diagnostic_report.get("available"):
            text_value: Any = unavailable(
                "actual synthesis output text not present in source event",
                field="late_synthesis_outputs.text",
            )
            expanded_summary: Any = unavailable(
                "expanded diagnostic summary not present in source event",
                field="v7_16_expanded_diagnostic_summary",
            )
        else:
            text_value = diagnostic_report.get("text", "")
            expanded_summary = diagnostic_report.get("text", "")

        outputs.append(
            {
                "global_step": _entry_step(entry),
                "step_type": entry.get("step_type", ""),
                "node_id": entry.get("node_id", ""),
                "node_label": entry.get("node_label", ""),
                "result_ref": entry.get("result_ref", ""),
                "text": text_value,
                "text_chars": diagnostic_report.get("text_chars", 0),
                "v7_16_trace_summary_fidelity": True,
                "v7_16_shared_result_summary_unchanged": True,
                "v7_16_expanded_diagnostic_summary": expanded_summary,
                "v7_16_expanded_diagnostic_summary_source": (
                    diagnostic_report.get("source", "")
                ),
                "v7_16_expanded_diagnostic_summary_chars": (
                    diagnostic_report.get("text_chars", 0)
                ),
                "v7_16_expanded_diagnostic_summary_bounded": bool(
                    diagnostic_report.get("bounded", False)
                ),
                "v7_16_expanded_diagnostic_summary_max_chars": (
                    V7_16_EXPANDED_DIAGNOSTIC_SUMMARY_MAX_CHARS
                ),
                "v7_16_short_summary_preserved": (
                    short_summary
                    if short_summary
                    else unavailable(
                        "short result summary not present",
                        field="v7_16_short_summary_preserved",
                    )
                ),
            }
        )

    return {
        "available": bool(outputs),
        "limit": limit,
        "count": len(outputs[-limit:]),
        "items": outputs[-limit:],
        "unavailable": (
            None
            if outputs
            else unavailable(
                "no synthesis output events found",
                field="late_synthesis_outputs",
            )
        ),
    }

def _build_v7_16_latest_synthesis_outputs(
    full_capture: dict[str, Any],
    limit: int,
) -> dict[str, Any]:
    """
    V7.16.1: Diagnostic-only latest synthesis view.

    This intentionally does not change the legacy V7.9 late_synthesis_outputs
    field. It gives V7.16 a separate newest-by-step view so older compact-corpse
    smoke expectations remain stable.
    """
    all_synthesis_outputs = _build_late_synthesis_outputs(
        full_capture,
        1000000,
    )
    outputs = list(all_synthesis_outputs.get("items", []) or [])
    latest_outputs = _latest_items_by_step(outputs, limit)

    return {
        "v7_16_latest_synthesis_outputs": True,
        "available": bool(outputs),
        "legacy_field_unchanged": True,
        "source_field": "late_synthesis_outputs",
        "ordering": "highest_global_step_first",
        "limit": limit,
        "count": len(latest_outputs),
        "items": latest_outputs,
        "unavailable": (
            None
            if outputs
            else unavailable(
                "no synthesis output events found",
                field="v7_16_latest_synthesis_outputs",
            )
        ),
    }

def _build_late_history_tail(
    full_capture: dict[str, Any],
    limit: int,
) -> dict[str, Any]:
    history = _history_entries(full_capture)

    if not history:
        return {
            "available": False,
            "limit": limit,
            "count": 0,
            "items": [],
            "unavailable": unavailable(
                "runtime history missing",
                field="late_history_tail",
            ),
        }

    return {
        "available": True,
        "limit": limit,
        "count": len(history[-limit:]),
        "items": _json_safe_copy(history[-limit:]),
    }


def _build_context_pressure_report(full_capture: dict[str, Any]) -> Any:
    metadata = _metadata(full_capture)
    v7_16_report = metadata.get("v7_16_context_pressure_report")

    if isinstance(v7_16_report, dict):
        return _json_safe_copy(v7_16_report)

    legacy_pressure = metadata.get("context_pressure_by_node_id")

    if isinstance(legacy_pressure, dict):
        return {
            "v7_16_context_pressure_report": True,
            "mechanism_changed_by_v7_16": False,
            "available": True,
            "source": "metadata.context_pressure_by_node_id",
            "meaning": (
                "Legacy context pressure records were present, but the "
                "V7.16 explanatory report was not present in this capture."
            ),
            "records": _json_safe_copy(legacy_pressure),
        }

    return unavailable(
        "V7.16 context pressure report missing from source capture",
        field="v7_16_context_pressure_report",
    )


def build_compact_diagnostic_corpse(
    full_capture: dict[str, Any],
    *,
    late_leaf_output_limit: int = DEFAULT_LATE_LEAF_OUTPUT_LIMIT,
    late_synthesis_output_limit: int = DEFAULT_LATE_SYNTHESIS_OUTPUT_LIMIT,
    late_history_tail_limit: int = DEFAULT_LATE_HISTORY_TAIL_LIMIT,
) -> dict[str, Any]:
    """Build a V7.9 compact diagnostic corpse from a full run capture.

    This function is intentionally read-only. It consumes the full capture packet
    and returns a separate compact dictionary without mutating the input.
    """

    if not isinstance(full_capture, dict):
        return {
            "version": COMPACT_CORPSE_VERSION,
            "status": "blocked",
            "blocking_flags": ["full_capture_must_be_dict"],
            "unavailable": unavailable(
                "full_capture was not a dictionary",
                field="full_capture",
            ),
        }

    return {
        "version": COMPACT_CORPSE_VERSION,
        "packet_kind": "compact_diagnostic_corpse",
        "source_capture_id": full_capture.get(
            "capture_id",
            unavailable("missing source capture id", field="capture_id"),
        ),
        "source_timestamp": full_capture.get(
            "timestamp",
            unavailable("missing source timestamp", field="timestamp"),
        ),
        "read_only_derived_artifact": True,
        "mutates_source_capture": False,
        "run_health": _build_run_health(full_capture),
        "tree_shape": _build_tree_shape(full_capture),
        "seed_growth_events": _build_seed_growth_events(full_capture),
        "duplicate_candidates": _build_duplicate_candidates(full_capture),
        "trunk_stats": _build_trunk_stats(full_capture),
        "retrieval_stats": _build_retrieval_stats(full_capture),
        "context_pressure_report": _build_context_pressure_report(full_capture),
        "late_leaf_outputs": _build_late_leaf_outputs(
            full_capture,
            max(0, int(late_leaf_output_limit or 0)),
        ),
        "late_synthesis_outputs": _build_late_synthesis_outputs(
            full_capture,
            max(0, int(late_synthesis_output_limit or 0)),
        ),
        "v7_16_latest_synthesis_outputs": (
            _build_v7_16_latest_synthesis_outputs(
                full_capture,
                max(0, int(late_synthesis_output_limit or 0)),
            )
        ),
        "late_history_tail": _build_late_history_tail(
            full_capture,
            max(0, int(late_history_tail_limit or 0)),
        ),
    }


def sanitize_corpse_save_name(name: str, *, max_length: int = 80) -> str:
    cleaned = _clean_text(name)
    cleaned = re.sub(r'[<>:"/\\|?*]+', "_", cleaned)
    cleaned = re.sub(r"\s+", "_", cleaned)
    cleaned = re.sub(r"_+", "_", cleaned).strip("._ ")

    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length].rstrip("._ ")

    return cleaned


def write_compact_diagnostic_corpse_json(
    *,
    compact_packet: dict[str, Any],
    output_path: str | Path,
) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(compact_packet, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    return path


def write_compact_diagnostic_corpse_zip(
    *,
    compact_packet: dict[str, Any],
    output_path: str | Path,
    json_arcname: str | None = None,
) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    arcname = json_arcname or (path.stem + ".json")
    json_bytes = json.dumps(
        compact_packet,
        indent=2,
        ensure_ascii=False,
    ).encode("utf-8")

    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(arcname, json_bytes)

    return path