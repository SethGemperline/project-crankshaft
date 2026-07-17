from __future__ import annotations

import hashlib
import json
import shutil
import sys
import uuid
import zipfile
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import Any, Optional

from crankshaft_ui_map_panel import CrankshaftObjectiveAgentMapPanel
from crankshaft_ui_diagnostic_panel import CrankshaftNodeDiagnosticPanel
from crankshaft_runtime_bridge import (
    bootstrap_crankshaft_workflow,
    build_crankshaft_handler_registry,
    run_crankshaft_one_step,
)
from crankshaft_step_carryforward import (
    CrankshaftLiveCandidateMaterial,
    _build_parallel_child_proposal,
    _extract_artifact_type_from_proposal_text,
    make_initial_step_carryforward_state,
    update_step_carryforward_after_bridge_result,
)
from crankshaft_runtime_history import (
    append_runtime_history_from_bridge_result,
    clear_runtime_history_state,
    make_initial_runtime_history_state,
)
from crankshaft_run_capture import (
    make_crankshaft_run_capture,
    save_crankshaft_run_capture_json,
)
from crankshaft_compact_corpse import (
    build_compact_diagnostic_corpse,
    sanitize_corpse_save_name,
    write_compact_diagnostic_corpse_json,
    write_compact_diagnostic_corpse_zip,
)
from crankshaft_ui_run_controls import CrankshaftRunControlsBar
from objective_agent_prerequisite_runtime import build_bidirectional_growth_workflow_unit
from objective_agent_registry import make_objective_agent_registry
from crankshaft_ui_status_bar import CrankshaftStatusBar
from crankshaft_canopy_tree import CanopyTree, flatten_canopy_sequence
from crankshaft_canopy_writing_leaf import (
    build_canopy_writing_prompt,
    find_next_writable_canopy_position,
    parse_canopy_writing_response,
    write_all_remaining_canopy_sections,
    write_canopy_prose_commitment,
)
from crankshaft_canopy_assembly import (
    IncompleteCanopyError,
    assemble_canopy_artifact,
    strip_internal_identifiers_for_export,
)
from crankshaft_core_facts import (
    build_core_facts_extraction_prompt,
    detect_prompt_truncation,
    get_core_facts,
    parse_core_facts_response,
    write_core_facts_commitment,
)
from crankshaft_canon_facts import (
    build_child_canon_fact_packet,
    write_origin_canon_fact,
    write_reconciled_canon_fact,
)
from crankshaft_reasoning_anchor import (
    build_reasoning_anchor_extraction_prompt,
    get_reasoning_anchor,
    parse_reasoning_anchor_response,
    write_reasoning_anchor_commitment,
)
from crankshaft_sprout_prompt_builder import (
    build_sprout_structure_prompt,
    parse_sprout_structure_response,
)
from crankshaft_trunk_store import Commitment, TrunkStore
from crankshaft_embedding_provider import (
    EXPECTED_EMBEDDING_DIMENSION,
    EmbeddingError,
    embed_text,
)
from crankshaft_agent_prompt_builder import (
    build_seed_conductor_prompt,
    build_seed_decomposition_prompt,
    validate_crankshaft_prompt_build_result,
)
from crankshaft_provider_bridge import (
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS,
    call_provider_bridge,
    validate_provider_bridge_result,
)
from objective_tree import (
    BRANCH_COMPLETION_STATE_ACTIVE,
    BRANCH_COMPLETION_STATE_CONTRIBUTED,
    BRANCH_COMPLETION_STATE_KEY,
    BRANCH_COMPLETION_STATE_SEEDED,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    ObjectiveTreeWidthCapExceeded,
)
from crankshaft_ollama_config import (
    CRANKSHAFT_OLLAMA_STATUS_CONNECTED,
    CRANKSHAFT_OLLAMA_STATUS_MALFORMED,
    CRANKSHAFT_OLLAMA_STATUS_OFFLINE,
    CRANKSHAFT_OLLAMA_STATUS_TIMEOUT,
    CRANKSHAFT_OLLAMA_STATUS_UNAVAILABLE,
    check_ollama_model_available,
    disable_ollama_provider,
    enable_ollama_provider,
    make_default_ollama_config,
    replace_ollama_config,
)
from crankshaft_trace_registry import make_crankshaft_trace_registry
from objective_tree_demo_templates import build_default_novel_objective_tree

from PyQt6.QtCore import QObject, QThread, QTimer, Qt, pyqtSignal
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)


# ============================================================
# PROJECT CRANKSHAFT V5.41.2 / V5.43.5 / V5.44.5
# PYQT6 APPLICATION SHELL + PROVIDER STATUS UI
# ============================================================
#
# V5.43.1a patch:
# - Treat pause_report as a stop condition, not a productive action step.
# - Stop Play when pause_report is reached.
# - Show paused state/status when no visible map movement remains.
# - Do not keep reporting "Step N complete — pause_report" as progress.
# - Preserve visible Play state between timer-driven Step ticks.
# - Stop Play cleanly on pause_report, blocked, or missing_handler.
#
# Boundary:
# - UI shell only.
# - No live provider calls.
# - No parent/root completion logic.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No RuntimeTask creation.
# - No AJ integration.
# - No organic growth.


CRANKSHAFT_UI_VERSION = "v5_41_2_pyqt6_application_shell"
CRANKSHAFT_UI_WINDOW_TITLE = "Project Crankshaft — V5.41.6 Thin Visibility"
CRANKSHAFT_UI_LIVE_PROVIDER_TIMEOUT_SECONDS = 300.0
CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS = 2000
V7_5_RETRIEVAL_VISIBLE_TOP_K = 3
V7_5_RETRIEVAL_SEARCH_TOP_K = 4
V7_5_RETRIEVAL_SNIPPET_CHARS = 400


def _v6_17_clean_text(value: Any) -> str:
    return str(value or "").strip()


V7_10_1_RAW_SEED_RESPONSE_MAX_CHARS = 3000
V7_10_1_PROMPT_EXCERPT_MAX_CHARS = 3000
V7_10_1_CHILD_PURPOSE_MAX_CHARS = 1000
V7_10_1_EXISTING_CHILD_PURPOSE_MAX_CHARS = 120
V7_13_BRANCH_WIDTH_CAP = 6
V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD = 3


def _v7_10_1_bounded_text(value: Any, max_chars: int) -> str:
    text = _v6_17_clean_text(value)
    safe_max_chars = max(1, int(max_chars or 1))

    if len(text) <= safe_max_chars:
        return text

    suffix = "..."
    available_chars = max(1, safe_max_chars - len(suffix))

    return text[:available_chars].rstrip() + suffix


def _v7_10_1_node_label(node: Any, fallback: str = "") -> str:
    if node is None:
        return _v6_17_clean_text(fallback)

    if isinstance(node, dict):
        return _v6_17_clean_text(
            node.get("label")
            or node.get("node_label")
            or node.get("objective_label")
            or fallback
        )

    return _v6_17_clean_text(
        getattr(node, "label", "")
        or getattr(node, "node_label", "")
        or getattr(node, "objective_label", "")
        or fallback
    )


def _v7_10_1_node_description(node: Any) -> str:
    if node is None:
        return ""

    if isinstance(node, dict):
        return _v6_17_clean_text(
            node.get("description")
            or node.get("purpose")
            or node.get("objective")
            or node.get("task_description")
            or ""
        )

    return _v6_17_clean_text(
        getattr(node, "description", "")
        or getattr(node, "purpose", "")
        or getattr(node, "objective", "")
        or getattr(node, "task_description", "")
        or ""
    )


def _v7_10_1_node_child_ids(node: Any) -> list[str]:
    if node is None:
        return []

    if isinstance(node, dict):
        raw_child_ids = (
            node.get("child_objective_node_ids")
            or node.get("child_node_ids")
            or []
        )
    else:
        raw_child_ids = (
            getattr(node, "child_objective_node_ids", None)
            or getattr(node, "child_node_ids", None)
            or []
        )

    return [
        _v6_17_clean_text(child_id)
        for child_id in list(raw_child_ids or [])
        if _v6_17_clean_text(child_id)
    ]


def _v7_13_direct_child_count(node: Any) -> int:
    return len(_v7_10_1_node_child_ids(node))


def _v7_13_branch_width_saturated(node: Any) -> bool:
    return _v7_13_direct_child_count(node) >= V7_13_BRANCH_WIDTH_CAP


def _v7_10_1_nodes_by_id(tree: Any) -> dict[str, Any]:
    if tree is None:
        return {}

    if isinstance(tree, dict):
        nodes_by_id = tree.get("nodes_by_id") or tree.get("node_by_id") or {}
    else:
        nodes_by_id = (
            getattr(tree, "nodes_by_id", None)
            or getattr(tree, "node_by_id", None)
            or {}
        )

    if isinstance(nodes_by_id, dict):
        return nodes_by_id

    return {}


def _v7_10_1_prompt_record_metadata(prompt_record: Any) -> dict[str, Any]:
    if prompt_record is None:
        return {}

    if isinstance(prompt_record, dict):
        metadata = prompt_record.get("metadata", {}) or {}

        if isinstance(metadata, dict):
            return metadata

        return {}

    metadata = getattr(prompt_record, "metadata", None)

    if isinstance(metadata, dict):
        return metadata

    if hasattr(prompt_record, "to_dict") and callable(prompt_record.to_dict):
        return _v7_10_1_prompt_record_metadata(prompt_record.to_dict())

    return {}


def _v7_10_1_prompt_flags_present(prompt_record: Any) -> dict[str, bool]:
    metadata = _v7_10_1_prompt_record_metadata(prompt_record)

    return {
        "v7_10_existing_children_shown": bool(
            metadata.get("v7_10_existing_children_shown", False)
        ),
        "v7_10_no_duplicate_framing": bool(
            metadata.get("v7_10_no_duplicate_framing", False)
        ),
        "v7_10_same_parent_duplicate_scope": bool(
            metadata.get("v7_10_same_parent_duplicate_scope", False)
        ),
    }


def _v7_10_1_seed_prompt_existing_children_snapshot(
    *,
    child_nodes: list[Any],
    tree: Any,
) -> dict[str, Any]:
    nodes_by_id = _v7_10_1_nodes_by_id(tree)
    branch_records: list[dict[str, Any]] = []
    by_normalized_label: dict[str, dict[str, Any]] = {}

    for branch_node in list(child_nodes or []):
        branch_label = _v7_10_1_node_label(branch_node)
        normalized_branch_label = _v6_19_normalize_seed_label(branch_label)
        existing_children: list[dict[str, str]] = []

        for child_id in _v7_10_1_node_child_ids(branch_node):
            child_node = nodes_by_id.get(child_id)
            child_label = _v7_10_1_node_label(child_node, child_id)

            if not child_label:
                continue

            child_purpose = _v7_10_1_bounded_text(
                _v7_10_1_node_description(child_node),
                V7_10_1_EXISTING_CHILD_PURPOSE_MAX_CHARS,
            )

            existing_children.append(
                {
                    "label": child_label,
                    "purpose": child_purpose or "[no purpose recorded]",
                }
            )

        branch_record = {
            "branch_label": branch_label,
            "normalized_branch_label": normalized_branch_label,
            "existing_child_count": len(existing_children),
            "existing_child_labels": [
                child["label"]
                for child in existing_children
            ],
            "existing_children": existing_children,
        }
        branch_records.append(branch_record)

        if normalized_branch_label:
            by_normalized_label[normalized_branch_label] = branch_record

    return {
        "snapshot_scope": "seed_prompt_story_outline_branches",
        "snapshot_source": "prompt_build_time",
        "branch_count": len(branch_records),
        "branches": branch_records,
        "by_normalized_branch_label": by_normalized_label,
    }


def _v7_10_1_proposed_children_from_payload(
    payload: dict[str, Any],
) -> list[dict[str, str]]:
    raw_children = payload.get("proposed_children")

    if not isinstance(raw_children, list):
        parse_result = payload.get("parse_result", {}) or {}

        if isinstance(parse_result, dict):
            raw_children = parse_result.get("proposed_children")

    proposed_children: list[dict[str, str]] = []

    for child in list(raw_children or []):
        if not isinstance(child, dict):
            continue

        label = _v6_17_clean_text(
            child.get("label")
            or child.get("child_label")
            or child.get("node_label")
            or ""
        )

        if not label:
            continue

        proposed_children.append(
            {
                "label": label,
                "purpose": _v7_10_1_bounded_text(
                    child.get("purpose")
                    or child.get("description")
                    or child.get("child_purpose")
                    or "",
                    V7_10_1_CHILD_PURPOSE_MAX_CHARS,
                ),
            }
        )

    return proposed_children


def _v7_10_1_target_existing_children_snapshot(
    *,
    target_branch: str,
    payload: dict[str, Any],
    prompt_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    prompt_context = prompt_context or {}
    snapshots = (
        payload.get("v7_10_1_branch_existing_children_snapshots")
        or prompt_context.get("v7_10_1_branch_existing_children_snapshots")
        or {}
    )

    if not isinstance(snapshots, dict):
        snapshots = {}

    normalized_target = _v6_19_normalize_seed_label(target_branch)
    by_normalized = snapshots.get("by_normalized_branch_label", {})

    if isinstance(by_normalized, dict) and normalized_target in by_normalized:
        record = by_normalized.get(normalized_target)

        if isinstance(record, dict):
            return {
                "available": True,
                "snapshot_source": "prompt_build_time",
                "target_branch": target_branch,
                "normalized_target_branch": normalized_target,
                "branch_label": record.get("branch_label", ""),
                "existing_child_count": record.get("existing_child_count", 0),
                "existing_child_labels": list(
                    record.get("existing_child_labels", []) or []
                ),
                "existing_children": list(record.get("existing_children", []) or []),
            }

    return {
        "available": False,
        "snapshot_source": "prompt_build_time",
        "target_branch": target_branch,
        "normalized_target_branch": normalized_target,
        "reason": (
            "missing_target_branch"
            if not normalized_target
            else "target_branch_snapshot_not_found"
        ),
        "available_branch_labels": [
            branch.get("branch_label", "")
            for branch in list(snapshots.get("branches", []) or [])
            if isinstance(branch, dict)
        ],
    }


def _v7_10_1_seed_diagnostic_record(
    *,
    payload: dict[str, Any],
    prompt_context: dict[str, Any] | None = None,
    apply_outcome: str,
    apply_reason: str = "",
    children_added: int = 0,
) -> dict[str, Any]:
    prompt_context = prompt_context or {}
    raw_text = _v6_17_clean_text(payload.get("raw_text", ""))
    prompt_text = _v6_17_clean_text(payload.get("prompt_text", ""))
    prompt_record = payload.get("prompt_record", {}) or {}
    parse_result = payload.get("parse_result", {}) or {}

    if not isinstance(parse_result, dict):
        parse_result = {}

    target_branch = _v6_17_clean_text(
        payload.get("target_branch", "")
        or parse_result.get("target_branch", "")
    )
    proposed_children = _v7_10_1_proposed_children_from_payload(payload)

    prompt_flags = payload.get("v7_10_1_prompt_flags_present")

    if not isinstance(prompt_flags, dict):
        prompt_flags = _v7_10_1_prompt_flags_present(prompt_record)

    return {
        "v7_10_1_seed_diagnostic_capture": True,
        "v7_10_1_raw_seed_response": _v7_10_1_bounded_text(
            raw_text,
            V7_10_1_RAW_SEED_RESPONSE_MAX_CHARS,
        ),
        "v7_10_1_raw_seed_response_chars": len(raw_text),
        "v7_10_1_parsed_target_branch": target_branch,
        "v7_10_1_parsed_proposed_children": proposed_children,
        "v7_10_1_parsed_proposed_child_count": len(proposed_children),
        "v7_11_weigh_outcome": _v6_17_clean_text(
            payload.get("v7_11_weigh_outcome", "")
            or parse_result.get("v7_11_weigh_outcome", "")
        ),
        "v7_11_seed_mature_no_growth": bool(
            payload.get("v7_11_seed_mature_no_growth", False)
            or parse_result.get("v7_11_seed_mature_no_growth", False)
        ),
        "v7_11_mature_reason": _v6_17_clean_text(
            payload.get("v7_11_mature_reason", "")
            or parse_result.get("v7_11_mature_reason", "")
        ),
        "v7_11_deepen_target_child": (
            payload.get("v7_11_deepen_target_child", None)
        ),
        "v7_11_deepen_target_child_label": _v6_17_clean_text(
            payload.get("v7_11_deepen_target_child_label", "")
            or parse_result.get("v7_11_deepen_target_child_label", "")
            or parse_result.get("target_child", "")
        ),
        "v7_11_apply_blocking_flags": list(
            payload.get("v7_11_apply_blocking_flags", []) or []
        ),
        "v7_10_1_existing_children_snapshot": (
            _v7_10_1_target_existing_children_snapshot(
                target_branch=target_branch,
                payload=payload,
                prompt_context=prompt_context,
            )
        ),
        "v7_10_1_prompt_flags_present": dict(prompt_flags),
        "v7_10_1_prompt_text_excerpt": _v7_10_1_bounded_text(
            prompt_text,
            V7_10_1_PROMPT_EXCERPT_MAX_CHARS,
        ),
        "v7_10_1_prompt_text_chars": len(prompt_text),
        "v7_10_1_apply_outcome": {
            "outcome": _v6_17_clean_text(apply_outcome),
            "reason": _v6_17_clean_text(apply_reason),
            "children_added": int(children_added or 0),
            "blocking_flags": list(payload.get("blocking_flags", []) or []),
            "warning_flags": list(payload.get("warning_flags", []) or []),
        },
        "v7_10_1_diagnostic_bounds": {
            "raw_seed_response_max_chars": V7_10_1_RAW_SEED_RESPONSE_MAX_CHARS,
            "prompt_excerpt_max_chars": V7_10_1_PROMPT_EXCERPT_MAX_CHARS,
            "parsed_child_purpose_max_chars": V7_10_1_CHILD_PURPOSE_MAX_CHARS,
            "existing_child_purpose_max_chars": (
                V7_10_1_EXISTING_CHILD_PURPOSE_MAX_CHARS
            ),
        },
    }


def _v7_5_node_query_parts(node: Any) -> tuple[str, str, str]:
    node_id = _v6_17_clean_text(
        getattr(node, "objective_node_id", "")
        or getattr(node, "node_id", "")
    )
    node_label = _v6_17_clean_text(getattr(node, "label", ""))
    node_description = _v6_17_clean_text(getattr(node, "description", ""))

    return node_id, node_label, node_description

def _v7_6_node_parent_label(node: Any) -> str:
    metadata = getattr(node, "metadata", {}) or {}

    if isinstance(metadata, dict):
        for key in [
            "parent_node_label",
            "parent_label",
            "parent_objective_label",
        ]:
            parent_label = _v6_17_clean_text(metadata.get(key, ""))

            if parent_label:
                return parent_label

    for attr_name in [
        "parent_node_label",
        "parent_label",
        "parent_objective_label",
    ]:
        parent_label = _v6_17_clean_text(getattr(node, attr_name, ""))

        if parent_label:
            return parent_label

    return ""

def _v7_5_bounded_snippet(text: Any, max_chars: int) -> str:
    cleaned_text = _v6_17_clean_text(text)
    safe_max_chars = max(1, int(max_chars or V7_5_RETRIEVAL_SNIPPET_CHARS))

    if len(cleaned_text) <= safe_max_chars:
        return cleaned_text

    suffix = "..."
    available_chars = max(1, safe_max_chars - len(suffix))

    return cleaned_text[:available_chars].rstrip() + suffix


def _v7_5_empty_retrieval_packet(
    *,
    query_node_key: str = "",
    query_text: str = "",
    skipped_reason: str = "",
    failure: bool = False,
    failure_message: str = "",
    global_step_count: int = 0,
    runtime_cycle_count: int = 0,
) -> dict[str, Any]:
    return {
        "v7_5_retrieval_packet": True,
        "query_node_key": query_node_key,
        "query_text": query_text,
        "requested_top_k": V7_5_RETRIEVAL_VISIBLE_TOP_K,
        "search_top_k": V7_5_RETRIEVAL_SEARCH_TOP_K,
        "retrieved_count": 0,
        "retrieved_commitments": [],
        "self_match_excluded": False,
        "skipped_reason": skipped_reason,
        "failure": bool(failure),
        "failure_message": failure_message,
        "global_step_count": int(global_step_count or 0),
        "runtime_cycle_count": int(runtime_cycle_count or 0),
    }


def _build_v7_5_retrieval_packet_from_store(
    *,
    trunk_store: Any,
    node: Any,
    embed_callable: Any = embed_text,
    top_k: int = V7_5_RETRIEVAL_VISIBLE_TOP_K,
    search_top_k: int = V7_5_RETRIEVAL_SEARCH_TOP_K,
    snippet_chars: int = V7_5_RETRIEVAL_SNIPPET_CHARS,
    global_step_count: int = 0,
    runtime_cycle_count: int = 0,
) -> dict[str, Any]:
    query_node_key, node_label, node_description = _v7_5_node_query_parts(node)
    parent_label = _v7_6_node_parent_label(node)

    query_parts = [
        part
        for part in [
            node_label,
            node_description,
            parent_label,
        ]
        if part
    ]
    query_text = " — ".join(query_parts).strip()
    if not query_text:
        return _v7_5_empty_retrieval_packet(
            query_node_key=query_node_key,
            query_text="",
            skipped_reason="empty_node_label_and_description",
            global_step_count=global_step_count,
            runtime_cycle_count=runtime_cycle_count,
        )

    if trunk_store is None:
        return _v7_5_empty_retrieval_packet(
            query_node_key=query_node_key,
            query_text=query_text,
            skipped_reason="missing_trunk_store",
            global_step_count=global_step_count,
            runtime_cycle_count=runtime_cycle_count,
        )

    try:
        query_vector = embed_callable(query_text)
        search_results = trunk_store.search_by_vector(
            query_vector,
            top_k=max(int(search_top_k or 0), int(top_k or 0)),
        )
    except Exception as exc:
        return _v7_5_empty_retrieval_packet(
            query_node_key=query_node_key,
            query_text=query_text,
            failure=True,
            failure_message=str(exc),
            global_step_count=global_step_count,
            runtime_cycle_count=runtime_cycle_count,
        )

    retrieved_commitments: list[dict[str, Any]] = []
    self_match_excluded = False

    for commitment, score in list(search_results or []):
        commitment_node_key = _v6_17_clean_text(
            getattr(commitment, "node_key", "")
        )

        if query_node_key and commitment_node_key == query_node_key:
            self_match_excluded = True
            continue

        retrieved_commitments.append(
            {
                "node_key": commitment_node_key,
                "commitment_id": _v6_17_clean_text(
                    getattr(commitment, "commitment_id", "")
                ),
                "score": float(score),
                "text_snippet": _v7_5_bounded_snippet(
                    getattr(commitment, "text", ""),
                    snippet_chars,
                ),
                "text_chars": len(
                    _v6_17_clean_text(getattr(commitment, "text", ""))
                ),
                "depth": int(getattr(commitment, "depth", 0) or 0),
                "cycle": int(getattr(commitment, "cycle", 0) or 0),
                "type_tag": _v6_17_clean_text(
                    getattr(commitment, "type_tag", "")
                ),
            }
        )

        if len(retrieved_commitments) >= int(top_k or V7_5_RETRIEVAL_VISIBLE_TOP_K):
            break

    return {
        "v7_5_retrieval_packet": True,
        "query_node_key": query_node_key,
        "query_text": query_text,
        "requested_top_k": int(top_k or V7_5_RETRIEVAL_VISIBLE_TOP_K),
        "search_top_k": int(search_top_k or V7_5_RETRIEVAL_SEARCH_TOP_K),
        "retrieved_count": len(retrieved_commitments),
        "retrieved_commitments": retrieved_commitments,
        "self_match_excluded": self_match_excluded,
        "skipped_reason": "",
        "failure": False,
        "failure_message": "",
        "global_step_count": int(global_step_count or 0),
        "runtime_cycle_count": int(runtime_cycle_count or 0),
    }


def _v7_8_node_key(node: Any) -> str:
    if node is None:
        return ""

    if isinstance(node, dict):
        return _v6_17_clean_text(
            node.get("objective_node_id")
            or node.get("node_id")
            or node.get("id")
            or ""
        )

    return _v6_17_clean_text(
        getattr(node, "objective_node_id", "")
        or getattr(node, "node_id", "")
        or getattr(node, "id", "")
    )


def _v7_8_parent_node_key(node: Any) -> str:
    if node is None:
        return ""

    if isinstance(node, dict):
        return _v6_17_clean_text(
            node.get("parent_objective_node_id")
            or node.get("parent_node_id")
            or ""
        )

    return _v6_17_clean_text(
        getattr(node, "parent_objective_node_id", "")
        or getattr(node, "parent_node_id", "")
    )


def _v7_8_child_node_keys(node: Any) -> list[str]:
    if node is None:
        return []

    if isinstance(node, dict):
        raw_children = (
            node.get("child_objective_node_ids")
            or node.get("child_node_ids")
            or node.get("children")
            or node.get("child_nodes")
            or []
        )
    else:
        raw_children = (
            getattr(node, "child_objective_node_ids", None)
            or getattr(node, "child_node_ids", None)
            or getattr(node, "children", None)
            or getattr(node, "child_nodes", None)
            or []
        )

    child_node_keys: list[str] = []

    for raw_child in list(raw_children or []):
        if isinstance(raw_child, str):
            child_node_key = _v6_17_clean_text(raw_child)
        else:
            child_node_key = _v7_8_node_key(raw_child)

        if child_node_key:
            child_node_keys.append(child_node_key)

    return child_node_keys


def _v7_8_nodes_by_id(tree: Any) -> dict[str, Any]:
    if tree is None:
        return {}

    if isinstance(tree, dict):
        nodes_by_id = (
            tree.get("nodes_by_id")
            or tree.get("node_by_id")
            or {}
        )
    else:
        nodes_by_id = (
            getattr(tree, "nodes_by_id", None)
            or getattr(tree, "node_by_id", None)
            or {}
        )

    if isinstance(nodes_by_id, dict):
        return nodes_by_id

    return {}


def _v7_8_chainmail_scope_node_keys_for_tree(
    *,
    node: Any,
    tree: Any,
) -> set[str]:
    current_node_key = _v7_8_node_key(node)
    nodes_by_id = _v7_8_nodes_by_id(tree)
    scope_node_keys: set[str] = set()

    for child_node_key in _v7_8_child_node_keys(node):
        if child_node_key and child_node_key != current_node_key:
            scope_node_keys.add(child_node_key)

    parent_node_key = _v7_8_parent_node_key(node)
    parent_node = nodes_by_id.get(parent_node_key)

    if parent_node is not None:
        for sibling_node_key in _v7_8_child_node_keys(parent_node):
            if sibling_node_key and sibling_node_key != current_node_key:
                scope_node_keys.add(sibling_node_key)

    scope_node_keys.discard(current_node_key)

    return scope_node_keys


def _v7_8_resolve_node_and_tree_for_scope(
    *,
    node: Any,
    tree: Any,
    fallback_tree: Any = None,
) -> tuple[Any, Any]:
    runtime_tree = tree or fallback_tree
    runtime_node = node
    node_key = _v7_8_node_key(node)
    nodes_by_id = _v7_8_nodes_by_id(runtime_tree)

    if node_key and node_key in nodes_by_id:
        runtime_node = nodes_by_id.get(node_key) or node

    return runtime_node, runtime_tree


def _v7_8_node_label(node: Any, fallback: str = "") -> str:
    if node is None:
        return _v6_17_clean_text(fallback)

    if isinstance(node, dict):
        return _v6_17_clean_text(
            node.get("label")
            or node.get("node_label")
            or fallback
        )

    return _v6_17_clean_text(
        getattr(node, "label", "")
        or getattr(node, "node_label", "")
        or fallback
    )


def _v7_8_empty_synthesis_packet(
    *,
    query_node_key: str = "",
    scope_node_keys: set[str] | None = None,
    skipped_reason: str = "",
    failure: bool = False,
    failure_message: str = "",
    global_step_count: int = 0,
    runtime_cycle_count: int = 0,
) -> dict[str, Any]:
    return {
        "v7_8_synthesis_packet": True,
        "query_node_key": query_node_key,
        "scope_node_keys": sorted(scope_node_keys or set()),
        "children_commitments": [],
        "sibling_commitments": [],
        "children_count": 0,
        "siblings_count": 0,
        "commitment_count": 0,
        "skipped_reason": skipped_reason,
        "failure": bool(failure),
        "failure_message": failure_message,
        "global_step_count": int(global_step_count or 0),
        "runtime_cycle_count": int(runtime_cycle_count or 0),
    }


def _v7_8_latest_active_commitment(commitments: list[Any]) -> Any:
    active_commitments = [
        commitment
        for commitment in list(commitments or [])
        if not _v6_17_clean_text(getattr(commitment, "superseded_by", ""))
    ]

    if not active_commitments:
        return None

    active_commitments.sort(
        key=lambda commitment: (
            int(getattr(commitment, "cycle", 0) or 0),
            _v6_17_clean_text(getattr(commitment, "commitment_id", "")),
        )
    )

    return active_commitments[-1]


def _v7_8_synthesis_commitment_record(
    *,
    commitment: Any,
    relationship: str,
    node_label: str,
) -> dict[str, Any]:
    text = _v6_17_clean_text(getattr(commitment, "text", ""))

    return {
        "relationship": relationship,
        "node_key": _v6_17_clean_text(getattr(commitment, "node_key", "")),
        "node_label": _v6_17_clean_text(node_label),
        "commitment_id": _v6_17_clean_text(
            getattr(commitment, "commitment_id", "")
        ),
        "text": text,
        "text_chars": len(text),
        "depth": int(getattr(commitment, "depth", 0) or 0),
        "cycle": int(getattr(commitment, "cycle", 0) or 0),
        "type_tag": _v6_17_clean_text(getattr(commitment, "type_tag", "")),
    }


def _build_v7_8_synthesis_packet_from_store(
    *,
    trunk_store: Any,
    node: Any,
    tree: Any,
    global_step_count: int = 0,
    runtime_cycle_count: int = 0,
) -> dict[str, Any]:
    query_node_key = _v7_8_node_key(node)
    nodes_by_id = _v7_8_nodes_by_id(tree)
    scope_node_keys = _v7_8_chainmail_scope_node_keys_for_tree(
        node=node,
        tree=tree,
    )

    if not scope_node_keys:
        return _v7_8_empty_synthesis_packet(
            query_node_key=query_node_key,
            scope_node_keys=scope_node_keys,
            skipped_reason="empty_chainmail_scope",
            global_step_count=global_step_count,
            runtime_cycle_count=runtime_cycle_count,
        )

    if trunk_store is None:
        return _v7_8_empty_synthesis_packet(
            query_node_key=query_node_key,
            scope_node_keys=scope_node_keys,
            skipped_reason="missing_trunk_store",
            failure=True,
            failure_message="missing_trunk_store",
            global_step_count=global_step_count,
            runtime_cycle_count=runtime_cycle_count,
        )

    child_node_keys = set(_v7_8_child_node_keys(node))
    parent_node_key = _v7_8_parent_node_key(node)
    parent_node = nodes_by_id.get(parent_node_key)
    sibling_node_keys: set[str] = set()

    if parent_node is not None:
        sibling_node_keys = {
            sibling_node_key
            for sibling_node_key in _v7_8_child_node_keys(parent_node)
            if sibling_node_key and sibling_node_key != query_node_key
        }

    children_commitments: list[dict[str, Any]] = []
    sibling_commitments: list[dict[str, Any]] = []

    for scoped_node_key in sorted(scope_node_keys):
        if scoped_node_key == query_node_key:
            continue

        scoped_node = nodes_by_id.get(scoped_node_key)
        scoped_node_label = _v7_8_node_label(scoped_node, scoped_node_key)
        commitments = trunk_store.read_by_node_key(scoped_node_key)
        latest_commitment = _v7_8_latest_active_commitment(commitments)

        if latest_commitment is None:
            continue

        if scoped_node_key in child_node_keys:
            children_commitments.append(
                _v7_8_synthesis_commitment_record(
                    commitment=latest_commitment,
                    relationship="child",
                    node_label=scoped_node_label,
                )
            )
            continue

        if scoped_node_key in sibling_node_keys:
            sibling_commitments.append(
                _v7_8_synthesis_commitment_record(
                    commitment=latest_commitment,
                    relationship="sibling",
                    node_label=scoped_node_label,
                )
            )

    return {
        "v7_8_synthesis_packet": True,
        "query_node_key": query_node_key,
        "scope_node_keys": sorted(scope_node_keys),
        "children_commitments": children_commitments,
        "sibling_commitments": sibling_commitments,
        "children_count": len(children_commitments),
        "siblings_count": len(sibling_commitments),
        "commitment_count": (
            len(children_commitments)
            + len(sibling_commitments)
        ),
        "skipped_reason": "",
        "failure": False,
        "failure_message": "",
        "global_step_count": int(global_step_count or 0),
        "runtime_cycle_count": int(runtime_cycle_count or 0),
    }

def _v6_19_clean_seed_label(value: Any) -> str:
    label = _v6_17_clean_text(value)

    if not label:
        return ""

    for prefix in ("- ", "* ", "• "):
        if label.startswith(prefix):
            label = label[len(prefix):].strip()

    label = label.strip().strip("`*_").strip()

    wrapper_pairs = [
        ("[", "]"),
        ("(", ")"),
        ("{", "}"),
        ("<", ">"),
    ]

    changed = True

    while changed and label:
        changed = False
        label = label.strip().strip("`*_").strip()

        for left_wrapper, right_wrapper in wrapper_pairs:
            if (
                label.startswith(left_wrapper)
                and label.endswith(right_wrapper)
                and len(label) > 1
            ):
                label = label[1:-1].strip()
                changed = True
                break

    return " ".join(label.strip().strip(":").split())

def _parse_seed_decomposition(response_text: str) -> list[dict[str, str]]:
    """Parse DOMAIN:/PURPOSE: pairs from a SEED_DECOMPOSITION response."""
    domains: list[dict[str, str]] = []
    current_domain: Optional[dict[str, str]] = None
    in_section = False

    for raw_line in str(response_text or "").splitlines():
        line = raw_line.strip()

        if not line:
            continue

        if line.upper().startswith("SEED_DECOMPOSITION:"):
            in_section = True
            remainder = line.split(":", 1)[1].strip()

            if remainder.upper().startswith("DOMAIN:"):
                line = remainder
            else:
                continue

        if not in_section:
            continue

        if line.upper().startswith("DOMAIN:"):
            if current_domain and current_domain.get("label"):
                domains.append(current_domain)

            current_domain = {
                "label": _v6_19_clean_seed_label(line.split(":", 1)[1]),
                "purpose": "",
            }
            continue

        if line.upper().startswith("PURPOSE:") and current_domain is not None:
            current_domain["purpose"] = line.split(":", 1)[1].strip()

    if current_domain and current_domain.get("label"):
        domains.append(current_domain)

    cleaned_domains: list[dict[str, str]] = []

    for domain in domains:
        label = _v6_19_clean_seed_label(domain.get("label", ""))
        purpose = _v6_17_clean_text(domain.get("purpose", ""))

        if not label:
            continue

        cleaned_domains.append(
            {
                "label": label,
                "purpose": purpose,
            }
        )

    return cleaned_domains[:6]


def _v6_19_normalize_seed_label(value: Any) -> str:
    cleaned = _v6_19_clean_seed_label(value).upper()

    for punctuation in [
        "[",
        "]",
        "(",
        ")",
        "{",
        "}",
        "<",
        ">",
        '"',
        "'",
        "“",
        "”",
        "‘",
        "’",
        ".",
        ",",
        ";",
        ":",
    ]:
        cleaned = cleaned.replace(punctuation, " ")

    cleaned = (
        cleaned
        .replace("&", " AND ")
        .replace("/", " ")
        .replace("\\", " ")
        .replace("-", " ")
    )

    return "_".join(cleaned.split())


def _v6_19_is_degenerate_seed_label(value: Any) -> bool:
    normalized = _v6_19_normalize_seed_label(value)

    return normalized in {
        "",
        "NONE",
        "N_A",
        "NA",
        "N/A",
        "UNKNOWN",
        "NULL",
    }


def _parse_seed_conductor_output(
    response_text: str,
    story_outline_child_labels: Optional[list[str]] = None,
) -> dict[str, Any]:
    """
    V6.19: Parse BRANCH:/CHILD:/PURPOSE: records from a SEED_GROWTH response.

    V7.11: Support the Seed nucleus rewrite:
    - SEED_GROWTH: NONE is a valid MATURE / no-growth success.
    - OUTCOME: DEEPEN requires TARGET_CHILD and later applies under that child.
    - OUTCOME: WIDEN preserves the old direct-branch growth path.
    - Missing/malformed outcomes fail loudly instead of falling back to WIDEN.

    This parser validates candidate material only. It does not mutate the
    ObjectiveTree and does not promote raw provider output into trusted state.
    """
    raw_text = str(response_text or "")
    known_child_labels = [
        _v6_19_normalize_seed_label(label)
        for label in list(story_outline_child_labels or [])
        if _v6_19_normalize_seed_label(label)
    ]
    known_child_label_set = set(known_child_labels)

    target_branch = ""
    target_child = ""
    weigh_outcome = ""
    mature_reason = ""
    proposed_children: list[dict[str, str]] = []
    current_child: Optional[dict[str, str]] = None
    blocking_flags: list[str] = []
    warning_flags: list[str] = []
    in_section = False
    seed_growth_none = False

    for raw_line in raw_text.splitlines():
        line = raw_line.strip()

        if not line:
            continue

        if line.upper().startswith("SEED_GROWTH:"):
            in_section = True
            remainder = line.split(":", 1)[1].strip()

            if _v6_19_normalize_seed_label(remainder) == "NONE":
                seed_growth_none = True
                weigh_outcome = "MATURE"
                continue

            if remainder.upper().startswith("OUTCOME:"):
                line = remainder
            elif remainder.upper().startswith("BRANCH:"):
                line = remainder
            else:
                continue

        if not in_section:
            continue

        if line.upper().startswith("OUTCOME:"):
            weigh_outcome = _v6_19_normalize_seed_label(
                line.split(":", 1)[1].strip()
            )
            continue

        if line.upper().startswith("BRANCH:"):
            target_branch = _v6_19_normalize_seed_label(
                line.split(":", 1)[1].strip()
            )
            continue

        if line.upper().startswith("TARGET_CHILD:"):
            target_child = _v6_19_normalize_seed_label(
                line.split(":", 1)[1].strip()
            )
            continue

        if line.upper().startswith("REASON:"):
            mature_reason = _v6_17_clean_text(line.split(":", 1)[1].strip())
            continue

        if line.upper().startswith("CHILD:"):
            if current_child is not None:
                proposed_children.append(current_child)

            current_child = {
                "label": _v6_19_normalize_seed_label(
                    line.split(":", 1)[1].strip()
                ),
                "purpose": "",
            }
            continue

        if line.upper().startswith("PURPOSE:") and current_child is not None:
            current_child["purpose"] = _v6_17_clean_text(
                line.split(":", 1)[1].strip()
            )

    if current_child is not None:
        proposed_children.append(current_child)

    if seed_growth_none:
        if proposed_children:
            blocking_flags.append("v7_11_mature_no_growth_with_children")

        return {
            "succeeded": not blocking_flags,
            "target_branch": "",
            "target_child": "",
            "proposed_children": [],
            "child_count": 0,
            "blocking_flags": blocking_flags,
            "warning_flags": warning_flags,
            "raw_text": raw_text,
            "v6_19_seed_conductor_parse": True,
            "v7_11_seed_conductor_parse": True,
            "v7_11_weigh_outcome": "MATURE",
            "v7_11_seed_mature_no_growth": True,
            "v7_11_mature_reason": mature_reason,
            "v7_11_deepen_target_child_label": "",
        }

    if not weigh_outcome:
        blocking_flags.append("v7_11_missing_weigh_outcome")
    elif weigh_outcome not in {"SUBDIVIDE_EXISTING_CHILD", "WIDEN"}:
        blocking_flags.append("v7_12_invalid_weigh_outcome")

    if not target_branch:
        blocking_flags.append("v6_19_missing_target_branch")
    elif known_child_label_set and target_branch not in known_child_label_set:
        blocking_flags.append("v6_19_unknown_target_branch")

    if weigh_outcome == "SUBDIVIDE_EXISTING_CHILD":
        if _v6_19_is_degenerate_seed_label(target_child):
            blocking_flags.append("v7_12_subdivide_existing_child_missing_target_child")
    elif weigh_outcome == "WIDEN":
        if target_child and not _v6_19_is_degenerate_seed_label(target_child):
            warning_flags.append("v7_11_widen_target_child_ignored")
            target_child = ""

    cleaned_children: list[dict[str, str]] = []
    seen_child_labels: set[str] = set()

    for child in proposed_children:
        label = _v6_19_normalize_seed_label(child.get("label", ""))
        purpose = _v6_17_clean_text(child.get("purpose", ""))

        if _v6_19_is_degenerate_seed_label(label):
            blocking_flags.append("v6_19_degenerate_child_label")
            continue

        if label in seen_child_labels:
            blocking_flags.append("v6_19_duplicate_child_label")
            continue

        seen_child_labels.add(label)
        cleaned_children.append(
            {
                "label": label,
                "purpose": purpose,
            }
        )

    if len(cleaned_children) < 1:
        blocking_flags.append("v6_19_seed_growth_child_count_below_1")

    if len(cleaned_children) > 4:
        blocking_flags.append("v6_19_seed_growth_child_count_above_4")

    if blocking_flags:
        cleaned_children = []

    return {
        "succeeded": not blocking_flags,
        "target_branch": target_branch if not blocking_flags else "",
        "target_child": target_child if not blocking_flags else "",
        "proposed_children": cleaned_children,
        "child_count": len(cleaned_children),
        "blocking_flags": blocking_flags,
        "warning_flags": warning_flags,
        "raw_text": raw_text,
        "v6_19_seed_conductor_parse": True,
        "v7_11_seed_conductor_parse": True,
        "v7_11_weigh_outcome": weigh_outcome if not blocking_flags else "",
        "v7_11_seed_mature_no_growth": False,
        "v7_11_mature_reason": "",
        "v7_12_subdivide_existing_child_target_label": (
            target_child
            if weigh_outcome == "SUBDIVIDE_EXISTING_CHILD" and not blocking_flags
            else ""
        ),
    }

def _provider_result_text_for_seed(provider_result: Any) -> str:
    if provider_result is None:
        return ""

    if isinstance(provider_result, dict):
        for key in [
            "raw_text",
            "response_text",
            "raw_response",
            "text",
            "output",
            "result",
        ]:
            text = _v6_17_clean_text(provider_result.get(key, ""))

            if text:
                return text

        metadata = provider_result.get("metadata", {}) or {}

        if isinstance(metadata, dict):
            for key in [
                "raw_text",
                "response_text",
                "raw_response",
                "text",
                "output",
            ]:
                text = _v6_17_clean_text(metadata.get(key, ""))

                if text:
                    return text

    for key in [
        "raw_text",
        "response_text",
        "raw_response",
        "text",
        "output",
        "result",
    ]:
        text = _v6_17_clean_text(getattr(provider_result, key, ""))

        if text:
            return text

    if hasattr(provider_result, "to_dict") and callable(provider_result.to_dict):
        return _provider_result_text_for_seed(provider_result.to_dict())

    return ""

def _build_conductor_index(
    child_contribution_index: list[dict[str, Any]],
    cap_chars: int = 2000,
) -> str:
    """
    V6.13: Build root accumulated output as a structured conductor index.

    Each contributing child gets one entry showing what it produced.
    Most recent contribution per child label wins when deduplicating.
    Total output stays within cap_chars.
    """
    seen: dict[str, dict[str, Any]] = {}

    for entry in list(child_contribution_index or []):
        if not isinstance(entry, dict):
            continue

        label = str(entry.get("contributing_child_label", "") or "").strip()
        summary = str(entry.get("contribution_synthesis_summary", "") or "").strip()

        if label and summary:
            seen[label] = entry

    if not seen:
        return ""

    lines: list[str] = []

    for label, entry in seen.items():
        cycle = entry.get("contribution_cycle", "?")
        summary = str(entry.get("contribution_synthesis_summary", "") or "").strip()
        parent = str(entry.get("parent_node_label", "") or "").strip()
        parent_str = f" (via {parent})" if parent else ""

        lines.append(f"[{label}{parent_str} — cycle {cycle}]\n{summary}")

    index_text = "\n\n".join(lines).strip()

    if len(index_text) > cap_chars:
        index_text = index_text[:cap_chars].rstrip() + "..."

    return index_text


def _count_conductor_index_entries(
    child_contribution_index: list[dict[str, Any]],
) -> int:
    labels: set[str] = set()

    for entry in list(child_contribution_index or []):
        if not isinstance(entry, dict):
            continue

        label = str(entry.get("contributing_child_label", "") or "").strip()
        summary = str(entry.get("contribution_synthesis_summary", "") or "").strip()

        if label and summary:
            labels.add(label)

    return len(labels)

def _phase_prefix_for_display(result_ref: str) -> str:
    r = str(result_ref or "")

    if "synthesis" in r or "uphill" in r:
        return "↑ "

    if "child" in r or "route" in r or "proposal" in r:
        return "↓ "

    if "readiness" in r or "prerequisite" in r:
        return "→ "

    return ""


def _short_result_label(result_ref: str) -> str:
    r = str(result_ref or "")

    if "live_answer_synthesis" in r:
        return "live synthesis"

    if "ready_uphill_answer_consumption" in r:
        return "consumed uphill"

    if "live_objective_interpretation" in r:
        return "interpreted"

    if "live_child_proposal" in r:
        return "proposed"

    if "prerequisite_readiness_rollup" in r:
        return "readiness rolled"

    if "child_question_route_execution" in r:
        return "route complete"

    return r.replace("_result", "").replace("_", " ")


@dataclass(frozen=True)
class CrankshaftUiDemoChildQuestionPlan:
    plan_id: str = "v5_41_5_ui_child_question_plan"
    planned_question_count: int = 1
    target_node_id: str = ""
    target_node_label: str = ""
    source_node_id: str = ""
    source_node_label: str = ""
    question_text: str = ""


@dataclass(frozen=True)
class CrankshaftUiShellReport:
    version: str
    built: bool

    window_title: str
    top_bar_present: bool
    left_map_panel_present: bool
    right_diagnostic_panel_present: bool
    bottom_status_bar_present: bool

    provider_status_indicator_present: bool
    live_provider_toggle_present: bool
    provider_status_check_on_refresh: bool
    provider_check_does_not_run_on_step: bool

    play_button_present: bool
    pause_button_present: bool
    step_button_present: bool
    refresh_button_present: bool

    placeholder_only: bool = True
    pyqt6_shell_created: bool = True
    runtime_bridge_connected: bool = False
    objective_tree_data_connected: bool = False
    diagnostic_data_connected: bool = False
    run_controls_connected: bool = False

    # Protected boundaries.
    calls_live_provider: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    creates_runtime_tasks: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class CrankshaftTopBar(QFrame):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setObjectName("crankshaft_top_bar")
        self.setFixedHeight(56)

        layout = QHBoxLayout()
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(10)

        self.title_label = QLabel("Project Crankshaft")
        self.title_label.setObjectName("crankshaft_title_label")
        self.title_label.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )

        self.play_button = QPushButton("Play")
        self.play_button.setObjectName("crankshaft_play_button")
        self.play_button.setEnabled(False)

        self.pause_button = QPushButton("Pause")
        self.pause_button.setObjectName("crankshaft_pause_button")
        self.pause_button.setEnabled(False)

        self.step_button = QPushButton("Step")
        self.step_button.setObjectName("crankshaft_step_button")
        self.step_button.setEnabled(False)

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.setObjectName("crankshaft_refresh_button")
        self.refresh_button.setEnabled(False)

        self.clock_label = QLabel("Runtime: 00:00")
        self.clock_label.setObjectName("crankshaft_runtime_clock_label")

        self.agent_count_label = QLabel("Agents: 0")
        self.agent_count_label.setObjectName("crankshaft_agent_count_label")

        layout.addWidget(self.title_label)
        layout.addWidget(self.play_button)
        layout.addWidget(self.pause_button)
        layout.addWidget(self.step_button)
        layout.addWidget(self.refresh_button)
        layout.addWidget(self.clock_label)
        layout.addWidget(self.agent_count_label)

        self.setLayout(layout)


class CrankshaftMapPlaceholderPanel(QFrame):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setObjectName("crankshaft_map_panel")
        self.setMinimumWidth(320)

        layout = QVBoxLayout()
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        self.heading_label = QLabel("Objective Agent Map")
        self.heading_label.setObjectName("crankshaft_map_heading_label")

        self.placeholder_label = QLabel(
            "V5.41.2 placeholder.\n\n"
            "V5.41.3 will populate this panel with real ObjectiveTree nodes, "
            "agent status badges, and current backbone stage labels."
        )
        self.placeholder_label.setObjectName("crankshaft_map_placeholder_label")
        self.placeholder_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.placeholder_label.setWordWrap(True)

        layout.addWidget(self.heading_label)
        layout.addWidget(self.placeholder_label)
        layout.addStretch(1)

        self.setLayout(layout)


class CrankshaftDiagnosticPlaceholderPanel(QFrame):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setObjectName("crankshaft_diagnostic_panel")

        layout = QVBoxLayout()
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        self.heading_label = QLabel("Node Diagnostic")
        self.heading_label.setObjectName("crankshaft_diagnostic_heading_label")

        self.placeholder_label = QLabel(
            "V5.41.2 placeholder.\n\n"
            "V5.41.4 will populate this panel from selected node data, "
            "ObjectiveAgentState, runtime trace records, result refs, "
            "pending prerequisites, blocking flags, and parent consumption refs."
        )
        self.placeholder_label.setObjectName(
            "crankshaft_diagnostic_placeholder_label"
        )
        self.placeholder_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.placeholder_label.setWordWrap(True)

        layout.addWidget(self.heading_label)
        layout.addStretch(1)

        self.setLayout(layout)

class CrankshaftLiveStepWorker(QObject):
    finished = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(
        self,
        *,
        run_callable=run_crankshaft_one_step,
        run_kwargs: dict[str, Any],
    ) -> None:
        super().__init__()
        self.run_callable = run_callable
        self.run_kwargs = dict(run_kwargs)

    def run(self) -> None:
        try:
            result = self.run_callable(**self.run_kwargs)
        except Exception as exc:
            self.failed.emit(str(exc))
            return

        self.finished.emit(result)

class CrankshaftCanopyWriteAllWorker(QObject):
    progress = pyqtSignal(object)
    finished = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(
        self,
        *,
        run_callable: Any,
        run_kwargs: dict[str, Any],
    ) -> None:
        super().__init__()
        self.run_callable = run_callable
        self.run_kwargs = dict(run_kwargs)

    def run(self) -> None:
        try:
            result = self.run_callable(
                progress_callback=self.progress.emit,
                **self.run_kwargs,
            )
        except Exception as exc:
            self.failed.emit(str(exc))
            return

        self.finished.emit(result)

class CrankshaftMainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("crankshaft_main_window")
        self.setWindowTitle(CRANKSHAFT_UI_WINDOW_TITLE)
        self.resize(1200, 760)

        self.runtime_registry = make_objective_agent_registry()
        self.runtime_tree = build_default_novel_objective_tree()
        self.runtime_workflow = None
        self.runtime_child_question_plan = None
        self.runtime_pending_leaf_task_ids: list[str] = []
        self.workflow_by_node_id: dict[str, Any] = {}
        self.active_node_id: str = ""
        self.latest_bootstrap_result = None
        self.latest_bridge_result = None
        self.latest_seed_decomposition_result: dict[str, Any] = {}
        self.latest_seed_conductor_result: dict[str, Any] = {}
        self.pending_seed_conductor_context: dict[str, Any] = {}
        self.latest_run_capture_save_result = None
        self.latest_compact_run_capture_save_result: dict[str, Any] = {}
        self.latest_corpse_json_path: str = ""
        self.latest_corpse_zip_path: str = ""
        self.step_carryforward_state = make_initial_step_carryforward_state()
        self.runtime_history_state = make_initial_runtime_history_state()
        self.trace_registry = make_crankshaft_trace_registry()
        self.trunk_store = TrunkStore()
        self.v7_3_embedding_failures: list[dict[str, Any]] = []
        self.v7_5_retrieval_failures: list[dict[str, Any]] = []
        self.v7_5_retrieval_event_records: list[dict[str, Any]] = []
        self.v7_8_synthesis_retrieval_failures: list[dict[str, Any]] = []
        self.v7_8_synthesis_retrieval_event_records: list[dict[str, Any]] = []

        # V8.8:
        # Corpse-visible evidence of every Seed WEIGH and reasoning-leaf
        # decision point that received the fixed Reasoning Anchor.
        self.v8_8_reasoning_anchor_decision_records: list[
            dict[str, Any]
        ] = []

        self.handler_registry = None
        self.handler_registry_blocking_flags = []
        self.rebuild_handler_registry()
        self.latest_trace_by_node_id = {}
        self.latest_parent_consumption_by_node_id = {}
        self.global_step_count: int = 0
        self.runtime_step_limit: int = 50  # V5.72: pause after this many steps
        self.runtime_step_limit_enabled: bool = True
        self.runtime_step_limit_last_pause_threshold: int = 0
        self.global_session_history: list[dict[str, Any]] = []
        self.runtime_cycle_count: int = 0
        self.runtime_accumulated_output: str = ""   # V5.64: appends across cycles
        self.runtime_accumulated_output_capture_metadata: dict[str, Any] = {}
        self.runtime_cycle_index: list[dict[str, Any]] = []
        self.child_contribution_index: list[dict[str, Any]] = []
        self.context_pressure_by_node_id: dict[str, dict[str, Any]] = {}
        self.latest_spread_child_result_text: str = ""
        self._last_activated_child_id: str = ""

        self.production_mode_enabled: bool = False
        self.v8_1_recursive_maturity_stable_readings: int = 0
        self.latest_v8_1_stable_maturity_lock_result: dict[str, Any] = {}
        self.latest_v8_1_switch_to_production_result: dict[str, Any] = {}
        self.canopy_tree = CanopyTree(tree_id="v8_1_canopy_tree")
        self.latest_v8_1_sprout_structure_result: dict[str, Any] = {}
        self.pending_v8_1_sprout_context: dict[str, Any] = {}
        self.latest_v8_3_canopy_writing_result: dict[str, Any] = {}
        self.v8_3_canopy_writing_results: list[dict[str, Any]] = []
        self.pending_v8_3_canopy_writing_context: dict[str, Any] = {}
        self.latest_v8_4_write_all_result: dict[str, Any] = {}
        self.v8_4_write_all_results: list[dict[str, Any]] = []
        self.latest_v8_4_assembly_result: dict[str, Any] = {}
        self.latest_v8_4_assembled_artifact_path: str = ""
        self.pending_v8_4_write_all_context: dict[str, Any] = {}

        self.latest_v8_6_core_facts_result: dict[str, Any] = {}
        self.v8_6_core_facts_results: list[dict[str, Any]] = []
        self.pending_v8_6_core_facts_context: dict[str, Any] = {}

        self.ollama_config = make_default_ollama_config()
        self.latest_ollama_check_result = None

        self.live_step_thread = None
        self.live_step_worker = None
        self.live_call_running = False
        self.live_waiting_tick = 0
        self.live_waiting_timer = QTimer(self)
        self.live_waiting_timer.setInterval(500)
        self.live_waiting_timer.timeout.connect(self._update_live_waiting_indicator)

        self.top_bar = CrankshaftRunControlsBar()
        self.top_bar.set_live_provider_mode(
            bool(getattr(self.ollama_config, "enabled", False))
        )
        self.top_bar.step_requested.connect(self.handle_step_requested)
        self.top_bar.refresh_requested.connect(self.handle_refresh_requested)
        self.top_bar.play_requested.connect(self.handle_play_requested)
        self.top_bar.pause_requested.connect(self.handle_pause_requested)

        self.map_panel = CrankshaftObjectiveAgentMapPanel(
            tree=self.runtime_tree,
            registry=self.runtime_registry,
            latest_trace_by_node_id=self.latest_trace_by_node_id,
            trace_registry=self.trace_registry,
            context_pressure_by_node_id=self.context_pressure_by_node_id,
            canopy_tree=self.canopy_tree,
            trunk_store=self.trunk_store,
            production_mode_enabled=self.production_mode_enabled,
            production_artifact_label=(
                str(getattr(self.runtime_tree, "label", "") or "").strip()
                or "Production Canopy"
            ),
        )

        self.bootstrap_runtime_sources()

        self.diagnostic_panel = CrankshaftNodeDiagnosticPanel(
            tree=self.map_panel.tree,
            registry=self.runtime_registry,
            workflow=self.runtime_workflow,
            latest_trace_by_node_id=self.latest_trace_by_node_id,
            trace_registry=self.trace_registry,
            latest_parent_consumption_by_node_id=self.latest_parent_consumption_by_node_id,
            runtime_history_state=self.runtime_history_state,
            canopy_tree=self.canopy_tree,
            trunk_store=self.trunk_store,
        )

        self.map_panel.node_selected.connect(self.handle_map_node_selected)
        self.top_bar.set_agent_count(len(self.runtime_registry.states_by_node_id))

        self.content_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.content_splitter.setObjectName("crankshaft_content_splitter")
        self.content_splitter.addWidget(self.map_panel)
        self.content_splitter.addWidget(self.diagnostic_panel)
        self.content_splitter.setStretchFactor(0, 1)
        self.content_splitter.setStretchFactor(1, 2)

        central = QWidget()
        central.setObjectName("crankshaft_central_widget")

        central_layout = QVBoxLayout()
        central_layout.setContentsMargins(0, 0, 0, 0)
        central_layout.setSpacing(0)
        central_layout.addWidget(self.top_bar)
        central_layout.addWidget(self.content_splitter)

        central.setLayout(central_layout)
        self.setCentralWidget(central)

        self.status_bar = CrankshaftStatusBar()
        self.setStatusBar(self.status_bar)

        self.v8_1_maturity_counter_label = QLabel()
        self.v8_1_maturity_counter_label.setObjectName(
            "crankshaft_v8_1_maturity_counter_label"
        )
        self.status_bar.addPermanentWidget(self.v8_1_maturity_counter_label)
        self._update_v8_1_maturity_counter_display()

        self.refresh_provider_status_indicator(show_action=False)

        bootstrapped_node_count = getattr(
            self.latest_bootstrap_result,
            "bootstrapped_node_count",
            2,
        )
        self.status_bar.show_ready(
            f"Bootstrapped {bootstrapped_node_count} agents — "
            "ready for step carryforward, runtime history, and provider status."
        )

        self.apply_dark_shell_theme()
        self._build_registry_lifecycle_menu()

    def apply_dark_shell_theme(self) -> None:
        self.setStyleSheet(
            """
            QMainWindow {
                background-color: #202124;
                color: #E8EAED;
            }

            QFrame#crankshaft_top_bar {
                background-color: #2B2D31;
                border-bottom: 1px solid #3A3D42;
            }

            QFrame#crankshaft_map_panel,
            QFrame#crankshaft_diagnostic_panel {
                background-color: #25272B;
                border: 1px solid #3A3D42;
            }

            QScrollArea#crankshaft_diagnostic_scroll_area,
            QWidget#crankshaft_diagnostic_form_widget {
                background-color: #25272B;
                color: #E8EAED;
                border: none;
            }

            QScrollArea#crankshaft_diagnostic_scroll_area QLabel,
            QWidget#crankshaft_diagnostic_form_widget QLabel {
                background-color: #25272B;
                color: #E8EAED;
            }

            QLabel {
                color: #E8EAED;
                font-size: 13px;
            }

            QLabel#crankshaft_title_label,
            QLabel#crankshaft_map_heading_label,
            QLabel#crankshaft_diagnostic_heading_label {
                font-size: 16px;
                font-weight: 700;
            }

            QPushButton {
                background-color: #3A3D42;
                color: #E8EAED;
                border: 1px solid #555A60;
                border-radius: 6px;
                padding: 6px 12px;
            }

            QPushButton:disabled {
                color: #888888;
                background-color: #2F3237;
                border: 1px solid #44484E;
            }

            QSplitter::handle {
                background-color: #3A3D42;
            }

            QStatusBar {
                background-color: #1F2023;
                color: #C9CCD1;
                border-top: 1px solid #3A3D42;
            }

            QStatusBar QLabel {
                background-color: #1F2023;
                color: #C9CCD1;
                padding-left: 8px;
                padding-right: 8px;
            }

            QLabel#crankshaft_status_system_label {
                font-weight: 700;
            }

            QLabel#crankshaft_status_action_label {
                color: #E8EAED;
            }

            QLabel#crankshaft_status_timestamp_label {
                color: #AEB4BC;
            }
            """
        )

    def _write_v8_13_origin_canon_fact(
        self,
        *,
        node_key: str,
        fact_text: str,
        depth: int,
        cycle: int,
    ) -> Any:
        """
        Persist one reasoning-leaf ORIGIN fact through a
        worker-thread-local connection to the UI-owned store.

        Duplicate detection, lineage enforcement, and atomic
        storage remain inside crankshaft_canon_facts.
        """
        local_trunk_store: TrunkStore | None = None

        try:
            local_trunk_store = TrunkStore(
                self.trunk_store.db_path
            )

            return write_origin_canon_fact(
                local_trunk_store,
                node_key=node_key,
                fact_text=fact_text,
                depth=depth,
                cycle=cycle,
            )
        finally:
            if local_trunk_store is not None:
                local_trunk_store.close()

    def _build_v8_13_canon_fact_packet(
        self,
        node: Any,
        tree: Any,
    ) -> Any:
        """
        Build the synthesis canon packet from active facts owned
        by the synthesizing node's direct children only.

        Synthesis runs in a worker thread, so this callback opens
        a short-lived TrunkStore connection at the UI-owned
        database path instead of using the UI connection directly.
        """
        map_panel = getattr(self, "map_panel", None)
        fallback_tree = getattr(map_panel, "tree", None)
        runtime_node, runtime_tree = (
            _v7_8_resolve_node_and_tree_for_scope(
                node=node,
                tree=tree,
                fallback_tree=fallback_tree,
            )
        )

        parent_node_key = _v7_8_node_key(
            runtime_node
        )

        raw_parent_depth = getattr(
            runtime_node,
            "depth",
            None,
        )

        if raw_parent_depth is None:
            metadata = getattr(
                runtime_node,
                "metadata",
                {},
            ) or {}

            if isinstance(metadata, dict):
                raw_parent_depth = metadata.get(
                    "depth",
                    0,
                )

        try:
            parent_depth = int(
                raw_parent_depth or 0
            )
        except (TypeError, ValueError):
            parent_depth = 0

        direct_child_node_keys = (
            _v7_8_child_node_keys(
                runtime_node
            )
        )
        nodes_by_id = _v7_8_nodes_by_id(
            runtime_tree
        )
        child_labels_by_node_key = {
            child_node_key: _v7_8_node_label(
                nodes_by_id.get(
                    child_node_key
                ),
                child_node_key,
            )
            for child_node_key
            in direct_child_node_keys
        }

        local_trunk_store: TrunkStore | None = None

        try:
            local_trunk_store = TrunkStore(
                self.trunk_store.db_path
            )

            return build_child_canon_fact_packet(
                local_trunk_store,
                parent_node_key=parent_node_key,
                parent_depth=parent_depth,
                direct_child_node_keys=(
                    direct_child_node_keys
                ),
                child_labels_by_node_key=(
                    child_labels_by_node_key
                ),
            )
        finally:
            if local_trunk_store is not None:
                local_trunk_store.close()

    def _write_v8_13_reconciled_canon_fact(
        self,
        **kwargs: Any,
    ) -> Any:
        """
        Persist one parsed synthesis reconciliation through a
        worker-thread-local connection to the UI-owned store.
        """
        local_trunk_store: TrunkStore | None = None

        try:
            local_trunk_store = TrunkStore(
                self.trunk_store.db_path
            )

            return write_reconciled_canon_fact(
                local_trunk_store,
                **kwargs,
            )
        finally:
            if local_trunk_store is not None:
                local_trunk_store.close()

    def rebuild_handler_registry(self) -> None:
        self.handler_registry, self.handler_registry_blocking_flags = (
            build_crankshaft_handler_registry(
                ollama_config=getattr(
                    self,
                    "ollama_config",
                    None,
                ),
                leaf_retrieval_packet_builder=(
                    self._build_v7_5_retrieval_packet
                ),
                synthesis_retrieval_packet_builder=(
                    self._build_v7_8_synthesis_packet
                ),
                canon_fact_origin_writer=(
                    self._write_v8_13_origin_canon_fact
                ),
                canon_fact_packet_builder=(
                    self._build_v8_13_canon_fact_packet
                ),
                canon_fact_reconciliation_writer=(
                    self._write_v8_13_reconciled_canon_fact
                ),
            )
        )

    def _build_registry_lifecycle_menu(self) -> None:
        registry_menu = self.menuBar().addMenu("Registry")

        self.rebuild_registry_action = QAction("Rebuild Handler Registry", self)
        self.rebuild_registry_action.setObjectName(
            "crankshaft_rebuild_handler_registry_action"
        )
        self.rebuild_registry_action.triggered.connect(
            self.handle_rebuild_registry_requested
        )

        self.toggle_live_provider_action = QAction("Enable Live Provider", self)
        self.toggle_live_provider_action.setObjectName(
            "crankshaft_toggle_live_provider_action"
        )
        self.toggle_live_provider_action.triggered.connect(
            self.handle_toggle_live_provider_requested
        )

        self.save_run_capture_action = QAction("Save Corpse", self)
        self.save_run_capture_action.setObjectName(
            "crankshaft_save_run_capture_action"
        )
        self.save_run_capture_action.triggered.connect(
            self.handle_save_run_capture_requested
        )

        self.save_run_capture_as_action = QAction("Save Corpse As...", self)
        self.save_run_capture_as_action.setObjectName(
            "crankshaft_save_run_capture_as_action"
        )
        self.save_run_capture_as_action.triggered.connect(
            self.handle_save_run_capture_as_requested
        )

        self.export_corpse_zip_action = QAction("Export Corpse as ZIP", self)
        self.export_corpse_zip_action.setObjectName(
            "crankshaft_export_corpse_zip_action"
        )
        self.export_corpse_zip_action.triggered.connect(
            self.handle_export_corpse_zip_requested
        )

        self.save_compact_run_capture_action = QAction(
            "Save Compact Diagnostic Corpse",
            self,
        )
        self.save_compact_run_capture_action.setObjectName(
            "crankshaft_save_compact_run_capture_action"
        )
        self.save_compact_run_capture_action.triggered.connect(
            self.handle_save_compact_diagnostic_corpse_requested
        )

        self.save_compact_run_capture_as_action = QAction(
            "Save Compact Diagnostic Corpse As...",
            self,
        )
        self.save_compact_run_capture_as_action.setObjectName(
            "crankshaft_save_compact_run_capture_as_action"
        )
        self.save_compact_run_capture_as_action.triggered.connect(
            self.handle_save_compact_diagnostic_corpse_as_requested
        )

        self.clear_trunk_store_action = QAction("Clear Trunk Store...", self)
        self.clear_trunk_store_action.setObjectName(
            "crankshaft_clear_trunk_store_action"
        )
        self.clear_trunk_store_action.triggered.connect(
            self.handle_clear_trunk_store_requested
        )

        self.show_trunk_commitment_summary_action = QAction(
            "Show Trunk Commitment Summary",
            self,
        )
        self.show_trunk_commitment_summary_action.setObjectName(
            "crankshaft_show_trunk_commitment_summary_action"
        )
        self.show_trunk_commitment_summary_action.triggered.connect(
            self.handle_show_trunk_commitment_summary_requested
        )

        self.switch_to_production_action = QAction(
            "Switch to Production",
            self,
        )
        self.switch_to_production_action.setObjectName(
            "crankshaft_switch_to_production_action"
        )
        self.switch_to_production_action.triggered.connect(
            self.handle_switch_to_production_requested
        )

        self.run_sprout_structure_action = QAction(
            "Run Sprout Structure Proposal",
            self,
        )
        self.run_sprout_structure_action.setObjectName(
            "crankshaft_run_sprout_structure_action"
        )
        self.run_sprout_structure_action.triggered.connect(
            self.handle_run_sprout_structure_requested
        )

        self.extract_core_facts_action = QAction(
            "Extract Core Facts (Optional Report)",
            self,
        )
        self.extract_core_facts_action.setObjectName(
            "crankshaft_extract_core_facts_action"
        )
        self.extract_core_facts_action.triggered.connect(
            self.handle_extract_core_facts_requested
        )

        self.write_next_canopy_section_action = QAction(
            "Write Next Canopy Section",
            self,
        )
        self.write_next_canopy_section_action.setObjectName(
            "crankshaft_write_next_canopy_section_action"
        )
        self.write_next_canopy_section_action.triggered.connect(
            self.handle_write_next_canopy_section_requested
        )

        self.write_all_remaining_canopy_sections_action = QAction(
            "Write All Remaining Sections",
            self,
        )
        self.write_all_remaining_canopy_sections_action.setObjectName(
            "crankshaft_write_all_remaining_canopy_sections_action"
        )
        self.write_all_remaining_canopy_sections_action.triggered.connect(
            self.handle_write_all_remaining_canopy_sections_requested
        )

        self.export_assembled_artifact_action = QAction(
            "Export Assembled Artifact",
            self,
        )
        self.export_assembled_artifact_action.setObjectName(
            "crankshaft_export_assembled_artifact_action"
        )
        self.export_assembled_artifact_action.triggered.connect(
            self.handle_export_assembled_artifact_requested
        )

        registry_menu.addAction(self.rebuild_registry_action)
        registry_menu.addSeparator()
        registry_menu.addAction(self.toggle_live_provider_action)
        registry_menu.addSeparator()
        registry_menu.addAction(self.save_run_capture_action)
        registry_menu.addAction(self.save_run_capture_as_action)
        registry_menu.addAction(self.export_corpse_zip_action)
        registry_menu.addSeparator()
        registry_menu.addAction(self.save_compact_run_capture_action)
        registry_menu.addAction(self.save_compact_run_capture_as_action)
        registry_menu.addSeparator()
        registry_menu.addAction(self.show_trunk_commitment_summary_action)
        registry_menu.addSeparator()
        registry_menu.addAction(self.switch_to_production_action)
        registry_menu.addAction(self.run_sprout_structure_action)
        registry_menu.addAction(self.extract_core_facts_action)
        registry_menu.addAction(self.write_next_canopy_section_action)
        registry_menu.addAction(
            self.write_all_remaining_canopy_sections_action
        )
        registry_menu.addAction(self.export_assembled_artifact_action)
        registry_menu.addSeparator()
        registry_menu.addAction(self.clear_trunk_store_action)

        self._sync_live_provider_toggle_text()
        self._sync_v8_4_canopy_action_states()

    def _live_provider_runtime_config(self):
        return replace_ollama_config(
            self.ollama_config,
            timeout_seconds=CRANKSHAFT_UI_LIVE_PROVIDER_TIMEOUT_SECONDS,
        )

    def _provider_status_check_config(self):
        return replace_ollama_config(
            self.ollama_config,
            timeout_seconds=min(2.0, float(self.ollama_config.timeout_seconds or 2.0)),
        )

    def _sync_live_provider_toggle_text(self) -> None:
        if not hasattr(self, "toggle_live_provider_action"):
            return

        if self.ollama_config.enabled:
            self.toggle_live_provider_action.setText("Disable Live Provider")
        else:
            self.toggle_live_provider_action.setText("Enable Live Provider")

    def _v7_14_save_result_field(
        self,
        result: Any,
        field_name: str,
        default: Any = "",
    ) -> Any:
        if result is None:
            return default

        if isinstance(result, dict):
            return result.get(field_name, default)

        return getattr(result, field_name, default)

    def _v7_14_remember_corpse_save_result(self, result: Any) -> None:
        json_path = self._v7_14_save_result_field(
            result,
            "json_output_path",
            "",
        )
        output_path = self._v7_14_save_result_field(
            result,
            "output_path",
            "",
        )
        zip_path = self._v7_14_save_result_field(
            result,
            "zip_output_path",
            "",
        )

        if not json_path and str(output_path or "").lower().endswith(".json"):
            json_path = output_path

        if not zip_path and str(output_path or "").lower().endswith(".zip"):
            zip_path = output_path

        if json_path:
            self.latest_corpse_json_path = str(json_path)

        if zip_path:
            self.latest_corpse_zip_path = str(zip_path)

    def _v7_14_zip_json_file(self, json_path: Any) -> dict[str, Any]:
        source_path = Path(str(json_path or "")).expanduser()

        if not source_path.exists():
            return {
                "v7_14_zip_result": True,
                "zipped": False,
                "source_path": str(source_path),
                "zip_output_path": "",
                "blocking_flags": ["v7_14_zip_source_missing"],
                "warning_flags": [],
            }

        if not source_path.is_file():
            return {
                "v7_14_zip_result": True,
                "zipped": False,
                "source_path": str(source_path),
                "zip_output_path": "",
                "blocking_flags": ["v7_14_zip_source_not_file"],
                "warning_flags": [],
            }

        if source_path.suffix.lower() != ".json":
            return {
                "v7_14_zip_result": True,
                "zipped": False,
                "source_path": str(source_path),
                "zip_output_path": "",
                "blocking_flags": ["v7_14_zip_source_not_json"],
                "warning_flags": [],
            }

        zip_path = source_path.with_suffix(".zip")

        try:
            with zipfile.ZipFile(
                zip_path,
                mode="w",
                compression=zipfile.ZIP_DEFLATED,
            ) as zip_archive:
                zip_archive.write(source_path, arcname=source_path.name)

            source_bytes = source_path.stat().st_size
            zip_bytes = zip_path.stat().st_size
        except OSError as exc:
            return {
                "v7_14_zip_result": True,
                "zipped": False,
                "source_path": str(source_path),
                "zip_output_path": str(zip_path),
                "blocking_flags": [f"v7_14_zip_write_failed:{exc}"],
                "warning_flags": [],
            }

        self.latest_corpse_json_path = str(source_path)
        self.latest_corpse_zip_path = str(zip_path)

        return {
            "v7_14_zip_result": True,
            "zipped": True,
            "source_path": str(source_path),
            "zip_output_path": str(zip_path),
            "zip_filename": zip_path.name,
            "source_bytes": source_bytes,
            "zip_bytes": zip_bytes,
            "blocking_flags": [],
            "warning_flags": [],
        }

    def handle_export_corpse_zip_requested(self) -> None:
        packet = self._build_current_run_capture_packet()
        result = save_crankshaft_run_capture_json(packet=packet)
        self.latest_run_capture_save_result = result
        self._v7_14_remember_corpse_save_result(result)

        if not result.saved:
            self.status_bar.show_blocked(
                "Corpse zip export blocked — fresh save failed first: "
                + ", ".join(
                    result.blocking_flags or ["unknown save failure"]
                )
            )
            return

        json_path = getattr(self, "latest_corpse_json_path", "")

        zip_result = self._v7_14_zip_json_file(json_path)
        zip_result["v7_14_fresh_json_written_before_zip"] = True

        if zip_result.get("zipped"):
            self.status_bar.show_ready(
                "Corpse ZIP exported from fresh capture — "
                f"{zip_result.get('zip_output_path')} "
                f"({zip_result.get('zip_bytes')} bytes)"
            )
            return

        self.status_bar.show_blocked(
            "Corpse zip export blocked — "
            + ", ".join(
                zip_result.get("blocking_flags")
                or ["unknown zip failure"]
            )
        )

    def _v7_14_trunk_delete_target_path(self, db_path_value: Any) -> Path:
        db_path_text = str(db_path_value or "").strip()

        if not db_path_text:
            return Path("trunk_store")

        db_path = Path(db_path_text)

        if db_path.parent.name == "trunk_store":
            return db_path.parent

        return db_path

    def _v7_14_reopen_trunk_store(self, db_path_value: Any) -> None:
        if db_path_value:
            self.trunk_store = TrunkStore(db_path_value)
            return

        self.trunk_store = TrunkStore()

    def _v7_14_clear_trunk_store_now(self) -> dict[str, Any]:
        db_path_value = getattr(self.trunk_store, "db_path", None)
        delete_target = self._v7_14_trunk_delete_target_path(db_path_value)

        if str(delete_target).strip() in {"", "."}:
            return {
                "v7_14_clear_trunk_store_result": True,
                "cleared": False,
                "delete_target": str(delete_target),
                "trunk_count": -1,
                "blocking_flags": ["v7_14_refusing_to_delete_unsafe_path"],
                "warning_flags": [],
            }

        try:
            close_callable = getattr(self.trunk_store, "close", None)

            if callable(close_callable):
                close_callable()
        except Exception as exc:
            return {
                "v7_14_clear_trunk_store_result": True,
                "cleared": False,
                "delete_target": str(delete_target),
                "trunk_count": -1,
                "blocking_flags": [f"v7_14_trunk_close_failed:{exc}"],
                "warning_flags": [],
            }

        try:
            if delete_target.exists():
                if delete_target.is_dir():
                    shutil.rmtree(delete_target)
                else:
                    delete_target.unlink()
        except Exception as exc:
            reopen_flags: list[str] = []

            try:
                self._v7_14_reopen_trunk_store(db_path_value)
            except Exception as reopen_exc:
                reopen_flags.append(
                    f"v7_14_trunk_reopen_after_delete_failure_failed:{reopen_exc}"
                )

            return {
                "v7_14_clear_trunk_store_result": True,
                "cleared": False,
                "delete_target": str(delete_target),
                "trunk_count": -1,
                "blocking_flags": [
                    f"v7_14_trunk_delete_failed:{exc}",
                    *reopen_flags,
                ],
                "warning_flags": [],
            }

        try:
            self._v7_14_reopen_trunk_store(db_path_value)
            trunk_count = int(self.trunk_store.count())
        except Exception as exc:
            return {
                "v7_14_clear_trunk_store_result": True,
                "cleared": False,
                "delete_target": str(delete_target),
                "trunk_count": -1,
                "blocking_flags": [f"v7_14_trunk_reopen_failed:{exc}"],
                "warning_flags": [],
            }

        if trunk_count != 0:
            return {
                "v7_14_clear_trunk_store_result": True,
                "cleared": False,
                "delete_target": str(delete_target),
                "trunk_count": trunk_count,
                "blocking_flags": ["v7_14_trunk_clear_count_not_zero"],
                "warning_flags": [],
            }

        return {
            "v7_14_clear_trunk_store_result": True,
            "cleared": True,
            "delete_target": str(delete_target),
            "trunk_count": trunk_count,
            "blocking_flags": [],
            "warning_flags": [],
        }

    def handle_clear_trunk_store_requested(self) -> None:
        message_box = QMessageBox(self)
        message_box.setWindowTitle("Clear Trunk Store")
        message_box.setIcon(QMessageBox.Icon.Warning)
        message_box.setText(
            "This will permanently delete all trunk commitments "
            "accumulated so far."
        )
        message_box.setInformativeText(
            "This cannot be undone. Continue?"
        )
        message_box.setStandardButtons(
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No
        )
        message_box.setDefaultButton(QMessageBox.StandardButton.No)
        message_box.setEscapeButton(QMessageBox.StandardButton.No)

        response = message_box.exec()

        if response != QMessageBox.StandardButton.Yes:
            self.status_bar.show_ready("Trunk clear cancelled.")
            return

        result = self._v7_14_clear_trunk_store_now()

        if result.get("cleared"):
            self.status_bar.show_ready(
                f"Trunk store cleared — {result.get('trunk_count', 0)} commitments."
            )
            return

        self.status_bar.show_blocked(
            "Trunk clear blocked — "
            + ", ".join(
                result.get("blocking_flags")
                or ["unknown trunk clear failure"]
            )
        )

    def _v7_15_node_label_by_id(self) -> dict[str, str]:
        tree = getattr(self.map_panel, "tree", None)
        nodes_by_id = getattr(tree, "nodes_by_id", {}) or {}

        if not isinstance(nodes_by_id, dict):
            return {}

        labels: dict[str, str] = {}

        for node_id, node in nodes_by_id.items():
            labels[str(node_id)] = _v6_17_clean_text(
                getattr(node, "label", "")
            ) or str(node_id)

        return labels

    def _v7_15_trunk_commitment_summary(self) -> dict[str, Any]:
        """
        V7.15: Read-only trunk visibility grouped by node_key.

        This does not write, mutate, supersede, embed, or alter trunk state.
        """
        labels_by_id = self._v7_15_node_label_by_id()

        try:
            commitments = list(self.trunk_store.read_all())
        except Exception as exc:
            return {
                "v7_15_trunk_commitment_summary": True,
                "read_only": True,
                "available": False,
                "total_commitments": -1,
                "grouped_node_count": 0,
                "by_node": [],
                "blocking_flags": [f"v7_15_trunk_summary_read_failed:{exc}"],
                "warning_flags": [],
            }

        grouped: dict[str, dict[str, Any]] = {}

        for commitment in commitments:
            node_key = _v6_17_clean_text(
                getattr(commitment, "node_key", "")
            ) or "[missing_node_key]"

            record = grouped.setdefault(
                node_key,
                {
                    "node_key": node_key,
                    "node_label": labels_by_id.get(node_key, node_key),
                    "commitment_count": 0,
                    "commitment_ids": [],
                    "cycles": [],
                    "steps": [],
                    "latest_cycle": -1,
                    "latest_step": -1,
                    "latest_commitment_id": "",
                    "latest_type_tag": "",
                    "latest_text_chars": 0,
                },
            )

            commitment_id = _v6_17_clean_text(
                getattr(commitment, "commitment_id", "")
            )
            cycle = self._v7_15_safe_int(
                getattr(commitment, "cycle", -1),
                fallback=-1,
            )
            step = self._v7_15_commitment_step(commitment)
            text = _v6_17_clean_text(getattr(commitment, "text", ""))

            record["commitment_count"] += 1

            if commitment_id:
                record["commitment_ids"].append(commitment_id)

            if cycle >= 0:
                record["cycles"].append(cycle)

            if step >= 0:
                record["steps"].append(step)

            latest_key = (
                int(record.get("latest_cycle", -1) or -1),
                int(record.get("latest_step", -1) or -1),
                _v6_17_clean_text(record.get("latest_commitment_id", "")),
            )
            candidate_key = (cycle, step, commitment_id)

            if candidate_key >= latest_key:
                record["latest_cycle"] = cycle
                record["latest_step"] = step
                record["latest_commitment_id"] = commitment_id
                record["latest_type_tag"] = _v6_17_clean_text(
                    getattr(commitment, "type_tag", "")
                )
                record["latest_text_chars"] = len(text)

        by_node = list(grouped.values())

        for record in by_node:
            record["commitment_ids"] = list(record["commitment_ids"])
            record["cycles"] = sorted(set(record["cycles"]))
            record["steps"] = sorted(set(record["steps"]))

        by_node.sort(
            key=lambda record: (
                -int(record.get("commitment_count", 0) or 0),
                _v6_17_clean_text(record.get("node_label", "")),
                _v6_17_clean_text(record.get("node_key", "")),
            )
        )

        return {
            "v7_15_trunk_commitment_summary": True,
            "read_only": True,
            "available": True,
            "total_commitments": len(commitments),
            "grouped_node_count": len(by_node),
            "by_node": by_node,
            "blocking_flags": [],
            "warning_flags": [],
        }

    def _v7_15_safe_int(self, value: Any, fallback: int = -1) -> int:
        try:
            return int(value)
        except (TypeError, ValueError):
            return int(fallback)

    def _v7_15_commitment_step(self, commitment: Any) -> int:
        for field_name in [
            "global_step_count",
            "global_step",
            "step_count",
            "runtime_step",
            "step",
        ]:
            parsed = self._v7_15_safe_int(
                getattr(commitment, field_name, None),
                fallback=-1,
            )

            if parsed >= 0:
                return parsed

        return -1

    def handle_show_trunk_commitment_summary_requested(self) -> None:
        summary = self._v7_15_trunk_commitment_summary()

        if not summary.get("available"):
            self.status_bar.show_blocked(
                "Trunk commitment summary blocked — "
                + ", ".join(
                    summary.get("blocking_flags")
                    or ["unknown trunk summary failure"]
                )
            )
            return

        by_node = list(summary.get("by_node", []) or [])
        lines = [
            "V7.15 Trunk Commitment Summary",
            "",
            f"Total commitments: {summary.get('total_commitments', 0)}",
            f"Nodes with commitments: {summary.get('grouped_node_count', 0)}",
            "",
        ]

        for record in by_node[:30]:
            latest_cycle = record.get("latest_cycle", -1)
            latest_step = record.get("latest_step", -1)
            latest_step_text = (
                f", latest step {latest_step}"
                if int(latest_step or -1) >= 0
                else ""
            )
            lines.append(
                f"- {record.get('node_label', record.get('node_key', ''))}: "
                f"{record.get('commitment_count', 0)} commitments "
                f"(latest cycle {latest_cycle}{latest_step_text})"
            )

        if len(by_node) > 30:
            lines.append(f"... {len(by_node) - 30} more nodes omitted.")

        QMessageBox.information(
            self,
            "Trunk Commitment Summary",
            "\n".join(lines),
        )
        self.status_bar.show_ready(
            "Trunk commitment summary shown — read-only query, no trunk changes."
        )

    def refresh_provider_status_indicator(self, *, show_action: bool = False) -> None:
        check_config = self._provider_status_check_config()
        result = check_ollama_model_available(check_config)
        self.latest_ollama_check_result = result

        detail = result.message or "Ollama status checked."

        if not self.ollama_config.enabled:
            if result.status == CRANKSHAFT_OLLAMA_STATUS_CONNECTED:
                self.status_bar.show_ollama_connected(
                    enabled=False,
                    detail=f"{detail} Live provider is disabled.",
                )
            elif result.status == CRANKSHAFT_OLLAMA_STATUS_OFFLINE:
                self.status_bar.show_ollama_offline(
                    enabled=False,
                    detail=f"{detail} Live provider is disabled.",
                )
            else:
                self.status_bar.show_ollama_unavailable(
                    enabled=False,
                    detail=f"{detail} Live provider is disabled.",
                )

            if show_action:
                self.status_bar.show_ready(
                    "Provider status refreshed — live provider remains disabled."
                )

            return

        if result.status == CRANKSHAFT_OLLAMA_STATUS_CONNECTED and result.model_available:
            self.status_bar.show_ollama_connected(enabled=True, detail=detail)
            if show_action:
                self.status_bar.show_ready(
                    f"Provider status refreshed — Ollama connected using {self.ollama_config.model}."
                )
            return

        if result.status == CRANKSHAFT_OLLAMA_STATUS_OFFLINE:
            self.status_bar.show_ollama_offline(enabled=True, detail=detail)
            if show_action:
                self.status_bar.show_blocked(
                    "Provider status refreshed — Ollama offline."
                )
            return

        if result.status in {
            CRANKSHAFT_OLLAMA_STATUS_TIMEOUT,
            CRANKSHAFT_OLLAMA_STATUS_MALFORMED,
            CRANKSHAFT_OLLAMA_STATUS_UNAVAILABLE,
        }:
            self.status_bar.show_ollama_unavailable(enabled=True, detail=detail)
            if show_action:
                self.status_bar.show_blocked(
                    f"Provider status refreshed — Ollama unavailable: {detail}"
                )
            return

        self.status_bar.show_ollama_unavailable(enabled=True, detail=detail)
        if show_action:
            self.status_bar.show_blocked(
                f"Provider status refreshed — Ollama status unclear: {detail}"
            )

        return

    def handle_toggle_live_provider_requested(self) -> None:
        if self.ollama_config.enabled:
            self.ollama_config = disable_ollama_provider(self.ollama_config)
            self.top_bar.set_live_provider_mode(False)
            self.rebuild_handler_registry()
            self._sync_live_provider_toggle_text()
            self.refresh_provider_status_indicator(show_action=False)

            if self.handler_registry_blocking_flags:
                self.status_bar.show_blocked(
                    "Live provider disabled, but registry rebuild blocked — "
                    + ", ".join(self.handler_registry_blocking_flags)
                )
                return

            self.status_bar.show_ready(
                "Live provider disabled — stub provider path remains default."
            )
            return

        self.ollama_config = enable_ollama_provider(
            self._live_provider_runtime_config()
        )
        self.top_bar.set_live_provider_mode(True)
        self.rebuild_handler_registry()
        self._sync_live_provider_toggle_text()
        self.refresh_provider_status_indicator(show_action=False)

        if self.handler_registry_blocking_flags:
            self.status_bar.show_blocked(
                "Live provider enabled, but live registry rebuild blocked — "
                + ", ".join(self.handler_registry_blocking_flags)
            )
            return

        if (
            self.latest_ollama_check_result is not None
            and self.latest_ollama_check_result.connected
            and self.latest_ollama_check_result.model_available
        ):
            self.status_bar.show_ready(
                f"Live provider enabled — Ollama connected using {self.ollama_config.model}."
            )
            return

        self.status_bar.show_blocked(
            "Live provider enabled with 300s live provider timeout, but Ollama is not ready. "
            "Check local Ollama/model status."
        )

    def handle_rebuild_registry_requested(self) -> None:
        self.rebuild_handler_registry()

        if self.handler_registry_blocking_flags:
            self.status_bar.show_blocked(
                "Registry rebuild blocked — "
                + ", ".join(self.handler_registry_blocking_flags)
            )
            return

        self.status_bar.show_ready("Handler registry rebuilt and ready.")

    def _v6_22_node_metadata_ref(self, node: Any) -> dict[str, Any]:
        if node is None:
            return {}

        if isinstance(node, dict):
            metadata = node.get("metadata", None)

            if not isinstance(metadata, dict):
                metadata = {}
                node["metadata"] = metadata

            return metadata

        metadata = getattr(node, "metadata", None)

        if not isinstance(metadata, dict):
            metadata = {}

            try:
                setattr(node, "metadata", metadata)
            except Exception:
                return {}

        return metadata


    def _v6_22_mark_seeded_node_active(
        self,
        node: Any,
        *,
        reason: str,
    ) -> bool:
        if node is None:
            return False

        metadata = self._v6_22_node_metadata_ref(node)

        current_state = _v6_17_clean_text(
            metadata.get(BRANCH_COMPLETION_STATE_KEY, "")
        )

        if current_state == BRANCH_COMPLETION_STATE_SEEDED:
            metadata[BRANCH_COMPLETION_STATE_KEY] = BRANCH_COMPLETION_STATE_ACTIVE
            metadata["v6_22_branch_completion_last_transition"] = (
                "seeded_to_active"
            )
            metadata["v6_22_branch_completion_last_transition_reason"] = reason
            metadata["v6_22_branch_completion_last_transition_global_step"] = (
                self.global_step_count
            )
            return True

        if not current_state:
            metadata[BRANCH_COMPLETION_STATE_KEY] = BRANCH_COMPLETION_STATE_ACTIVE
            metadata["v6_22_branch_completion_last_transition"] = (
                "missing_to_active"
            )
            metadata["v6_22_branch_completion_last_transition_reason"] = reason
            metadata["v6_22_branch_completion_last_transition_global_step"] = (
                self.global_step_count
            )
            metadata["v6_22_branch_completion_repaired_missing_state"] = True
            return True

        return False


    def _v6_22_mark_node_contributed_after_uphill_consumption(
        self,
        node: Any,
        *,
        result_ref: str,
    ) -> bool:
        if node is None:
            return False

        metadata = self._v6_22_node_metadata_ref(node)

        current_state = _v6_17_clean_text(
            metadata.get(BRANCH_COMPLETION_STATE_KEY, "")
        )

        if current_state == BRANCH_COMPLETION_STATE_ACTIVE:
            metadata[BRANCH_COMPLETION_STATE_KEY] = (
                BRANCH_COMPLETION_STATE_CONTRIBUTED
            )
            metadata["v6_22_branch_completion_last_transition"] = (
                "active_to_contributed"
            )
            metadata["v6_22_branch_completion_last_transition_reason"] = (
                "uphill_answer_consumed"
            )
            metadata["v6_22_branch_completion_last_transition_result_ref"] = (
                result_ref
            )
            metadata["v6_22_branch_completion_last_transition_global_step"] = (
                self.global_step_count
            )
            return True

        if current_state == BRANCH_COMPLETION_STATE_CONTRIBUTED:
            metadata["v6_22_branch_completion_last_contribution_result_ref"] = (
                result_ref
            )
            metadata["v6_22_branch_completion_last_contribution_global_step"] = (
                self.global_step_count
            )
            return False

        if current_state == BRANCH_COMPLETION_STATE_SEEDED:
            metadata["v6_22_contribution_blocked_from_seeded_warning"] = True
            metadata["v6_22_contribution_blocked_result_ref"] = result_ref
            metadata["v6_22_contribution_blocked_global_step"] = (
                self.global_step_count
            )
            return False

        if not current_state:
            metadata[BRANCH_COMPLETION_STATE_KEY] = (
                BRANCH_COMPLETION_STATE_CONTRIBUTED
            )
            metadata["v6_22_branch_completion_last_transition"] = (
                "missing_to_contributed"
            )
            metadata["v6_22_branch_completion_last_transition_reason"] = (
                "uphill_answer_consumed"
            )
            metadata["v6_22_branch_completion_last_transition_result_ref"] = (
                result_ref
            )
            metadata["v6_22_branch_completion_last_transition_global_step"] = (
                self.global_step_count
            )
            metadata["v6_22_branch_completion_repaired_missing_state"] = True
            return True

        return False

    def _v6_22_mark_missing_branch_completion_states_active(
        self,
        *,
        reason: str,
    ) -> list[dict[str, Any]]:
        tree = getattr(self.map_panel, "tree", None)

        if tree is None:
            return []

        nodes_by_id = getattr(tree, "nodes_by_id", {}) or {}

        if not isinstance(nodes_by_id, dict):
            return []

        repaired_nodes: list[dict[str, Any]] = []

        for node_id, node in nodes_by_id.items():
            if node is None:
                continue

            metadata = self._v6_22_node_metadata_ref(node)
            current_state = _v6_17_clean_text(
                metadata.get(BRANCH_COMPLETION_STATE_KEY, "")
            )

            if current_state:
                continue

            metadata[BRANCH_COMPLETION_STATE_KEY] = BRANCH_COMPLETION_STATE_ACTIVE
            metadata["v6_22_branch_completion_last_transition"] = (
                "missing_to_active"
            )
            metadata["v6_22_branch_completion_last_transition_reason"] = reason
            metadata["v6_22_branch_completion_last_transition_global_step"] = (
                self.global_step_count
            )
            metadata["v6_22_branch_completion_repaired_missing_state"] = True

            repaired_nodes.append(
                {
                    "node_id": node_id,
                    "node_label": getattr(node, "label", node_id),
                    "branch_completion_state": BRANCH_COMPLETION_STATE_ACTIVE,
                    "repair_reason": reason,
                }
            )

        return repaired_nodes

    def _v6_22_branch_completion_state_snapshot(self) -> dict[str, dict[str, Any]]:
        tree = getattr(self.map_panel, "tree", None)

        if tree is None:
            return {}

        nodes_by_id = getattr(tree, "nodes_by_id", {}) or {}

        if not isinstance(nodes_by_id, dict):
            return {}

        snapshot: dict[str, dict[str, Any]] = {}

        for node_id, node in nodes_by_id.items():
            metadata = self._v6_22_node_metadata_ref(node)
            completion_state = _v6_17_clean_text(
                metadata.get(BRANCH_COMPLETION_STATE_KEY, "")
            )

            snapshot[node_id] = {
                "label": getattr(node, "label", node_id),
                "depth": getattr(node, "depth", 0),
                "parent_objective_node_id": getattr(
                    node,
                    "parent_objective_node_id",
                    "",
                )
                or "",
                "child_count": len(
                    list(getattr(node, "child_objective_node_ids", []) or [])
                ),
                "branch_completion_state": completion_state,
                "missing_branch_completion_state": not bool(completion_state),
                "v6_19_seed_conductor_child": bool(
                    metadata.get("v6_19_seed_conductor_child", False)
                ),
                "v6_17_seed_node": bool(
                    metadata.get("v6_17_seed_node", False)
                ),
            }

        return snapshot

    def _v6_22_node_child_ids(self, node: Any) -> list[str]:
        if node is None:
            return []

        return [
            _v6_17_clean_text(child_id)
            for child_id in list(
                getattr(node, "child_objective_node_ids", []) or []
            )
            if _v6_17_clean_text(child_id)
        ]

    def _v6_22_node_completion_state(self, node: Any) -> str:
        metadata = self._v6_22_node_metadata_ref(node)

        return _v6_17_clean_text(metadata.get(BRANCH_COMPLETION_STATE_KEY, ""))

    def _v7_15_branch_recursive_pending_depth_report(
        self,
        *,
        node: Any,
        tree: Any,
        visited_node_ids: Optional[set[str]] = None,
        path_labels: Optional[list[str]] = None,
    ) -> dict[str, Any]:
        node_id = _v6_17_clean_text(
            getattr(node, "objective_node_id", "")
            or getattr(node, "node_id", "")
        )
        node_label = _v6_17_clean_text(
            getattr(node, "label", "")
        ) or node_id
        visited = set(visited_node_ids or set())
        path = list(path_labels or [])

        if node_id:
            if node_id in visited:
                cycle_path = [*path, node_label or node_id]
                return {
                    "v7_15_recursive_pending_depth_report": True,
                    "has_recursive_pending_depth": True,
                    "pending_descendant_count": 0,
                    "pending_descendants": [],
                    "cycle_detected": True,
                    "blocking_flags": [
                        "v7_15_recursive_pending_depth_cycle_detected"
                    ],
                    "cycle_path": " / ".join(
                        label for label in cycle_path if label
                    ),
                }

            visited.add(node_id)

        nodes_by_id = getattr(tree, "nodes_by_id", {}) or {}

        if not isinstance(nodes_by_id, dict):
            return {
                "v7_15_recursive_pending_depth_report": True,
                "has_recursive_pending_depth": False,
                "pending_descendant_count": 0,
                "pending_descendants": [],
                "cycle_detected": False,
                "blocking_flags": [],
                "cycle_path": "",
            }

        pending_descendants: list[dict[str, Any]] = []
        blocking_flags: list[str] = []
        cycle_detected = False
        current_path = [*path, node_label or node_id]

        for child_id in self._v6_22_node_child_ids(node):
            child_node = nodes_by_id.get(child_id)

            if child_node is None:
                continue

            child_label = _v6_17_clean_text(
                getattr(child_node, "label", "")
            ) or child_id
            child_state = self._v6_22_node_completion_state(child_node)
            child_path = [*current_path, child_label]

            if child_state in {
                BRANCH_COMPLETION_STATE_SEEDED,
                BRANCH_COMPLETION_STATE_ACTIVE,
            }:
                pending_descendants.append(
                    {
                        "node_id": _v6_17_clean_text(
                            getattr(child_node, "objective_node_id", "")
                            or child_id
                        ),
                        "node_label": child_label,
                        "branch_completion_state": child_state,
                        "path": " / ".join(
                            label for label in child_path if label
                        ),
                    }
                )

            child_report = self._v7_15_branch_recursive_pending_depth_report(
                node=child_node,
                tree=tree,
                visited_node_ids=set(visited),
                path_labels=current_path,
            )

            pending_descendants.extend(
                list(child_report.get("pending_descendants", []) or [])
            )
            blocking_flags.extend(
                list(child_report.get("blocking_flags", []) or [])
            )
            cycle_detected = cycle_detected or bool(
                child_report.get("cycle_detected", False)
            )

        return {
            "v7_15_recursive_pending_depth_report": True,
            "has_recursive_pending_depth": bool(
                pending_descendants or blocking_flags
            ),
            "pending_descendant_count": len(pending_descendants),
            "pending_descendants": pending_descendants[:40],
            "cycle_detected": cycle_detected,
            "blocking_flags": blocking_flags,
            "cycle_path": "",
        }
    
    def _v8_1_3_6_descendant_normalized_labels(
        self,
        *,
        node: Any,
        tree: Any,
        visited_node_ids: Optional[set[str]] = None,
    ) -> set[str]:
        """
        V8.1.3.6:
        Return normalized labels for every descendant under node.

        Used by Seed WIDEN apply to prevent sibling duplicates of labels that
        already exist deeper inside the same branch subtree.
        """
        if node is None or tree is None:
            return set()

        node_id = _v6_17_clean_text(
            getattr(node, "objective_node_id", "")
            or getattr(node, "node_id", "")
        )
        visited = set(visited_node_ids or set())

        if node_id:
            if node_id in visited:
                return set()

            visited.add(node_id)

        nodes_by_id = getattr(tree, "nodes_by_id", {}) or {}

        if not isinstance(nodes_by_id, dict):
            return set()

        descendant_labels: set[str] = set()

        for child_id in self._v6_22_node_child_ids(node):
            child_node = nodes_by_id.get(child_id)

            if child_node is None:
                continue

            child_label = _v6_19_normalize_seed_label(
                getattr(child_node, "label", "")
                or getattr(child_node, "node_label", "")
                or child_id
            )

            if child_label:
                descendant_labels.add(child_label)

            descendant_labels.update(
                self._v8_1_3_6_descendant_normalized_labels(
                    node=child_node,
                    tree=tree,
                    visited_node_ids=set(visited),
                )
            )

        return descendant_labels

    def _v7_15_seed_maturity_context(self) -> dict[str, Any]:
        tree = getattr(self.map_panel, "tree", None)
        story_outline_node = self._v6_18_reasoning_root_node()

        if tree is None or story_outline_node is None:
            return {
                "v7_15_maturity_context_available": False,
                "v7_15_local_branch_mature": False,
                "v7_15_recursive_tree_mature": False,
                "v7_15_recursive_pending_depth": False,
                "v7_15_recursive_pending_descendant_count": 0,
                "v7_15_recursive_pending_descendants": [],
                "v7_15_recursive_pending_depth_cycle_detected": False,
                "v7_15_recursive_pending_depth_blocking_flags": [],
            }

        nodes_by_id = getattr(tree, "nodes_by_id", {}) or {}

        if not isinstance(nodes_by_id, dict):
            return {
                "v7_15_maturity_context_available": False,
                "v7_15_local_branch_mature": False,
                "v7_15_recursive_tree_mature": False,
                "v7_15_recursive_pending_depth": False,
                "v7_15_recursive_pending_descendant_count": 0,
                "v7_15_recursive_pending_descendants": [],
                "v7_15_recursive_pending_depth_cycle_detected": False,
                "v7_15_recursive_pending_depth_blocking_flags": [
                    "v7_15_missing_nodes_by_id"
                ],
            }

        branch_records: list[dict[str, Any]] = []

        for child_id in self._v6_22_node_child_ids(story_outline_node):
            child_node = nodes_by_id.get(child_id)

            if child_node is None:
                continue

            child_state = self._v6_22_node_completion_state(child_node)
            child_has_pending_depth = self._v6_22_node_has_pending_depth(
                child_node,
                tree,
            )
            child_recursive_report = (
                self._v7_15_branch_recursive_pending_depth_report(
                    node=child_node,
                    tree=tree,
                )
            )
            child_local_branch_mature = bool(
                child_state == BRANCH_COMPLETION_STATE_CONTRIBUTED
                and not child_has_pending_depth
            )
            child_recursive_tree_mature = bool(
                child_local_branch_mature
                and not child_recursive_report.get(
                    "has_recursive_pending_depth",
                    False,
                )
            )

            branch_records.append(
                {
                    "node_id": _v6_17_clean_text(
                        getattr(child_node, "objective_node_id", "")
                        or child_id
                    ),
                    "node_label": _v6_17_clean_text(
                        getattr(child_node, "label", "")
                    )
                    or child_id,
                    "branch_completion_state": child_state,
                    "has_pending_depth": child_has_pending_depth,
                    "v7_15_local_branch_mature": child_local_branch_mature,
                    "v7_15_recursive_tree_mature": child_recursive_tree_mature,
                    "v7_15_recursive_pending_depth": bool(
                        child_recursive_report.get(
                            "has_recursive_pending_depth",
                            False,
                        )
                    ),
                    "v7_15_recursive_pending_descendant_count": int(
                        child_recursive_report.get(
                            "pending_descendant_count",
                            0,
                        )
                        or 0
                    ),
                    "v7_15_recursive_pending_descendants": list(
                        child_recursive_report.get(
                            "pending_descendants",
                            [],
                        )
                        or []
                    ),
                    "v7_15_recursive_pending_depth_cycle_detected": bool(
                        child_recursive_report.get("cycle_detected", False)
                    ),
                    "v7_15_recursive_pending_depth_blocking_flags": list(
                        child_recursive_report.get("blocking_flags", []) or []
                    ),
                }
            )

        root_recursive_report = self._v7_15_branch_recursive_pending_depth_report(
            node=story_outline_node,
            tree=tree,
        )
        local_branch_mature = bool(
            branch_records
            and all(
                bool(record.get("v7_15_local_branch_mature", False))
                for record in branch_records
            )
        )
        recursive_tree_mature = bool(
            local_branch_mature
            and not root_recursive_report.get(
                "has_recursive_pending_depth",
                False,
            )
        )

        return {
            "v7_15_maturity_context_available": True,
            "v7_15_local_branch_mature": local_branch_mature,
            "v7_15_recursive_tree_mature": recursive_tree_mature,
            "v7_15_recursive_pending_depth": bool(
                root_recursive_report.get(
                    "has_recursive_pending_depth",
                    False,
                )
            ),
            "v7_15_recursive_pending_descendant_count": int(
                root_recursive_report.get("pending_descendant_count", 0) or 0
            ),
            "v7_15_recursive_pending_descendants": list(
                root_recursive_report.get("pending_descendants", []) or []
            ),
            "v7_15_recursive_pending_depth_cycle_detected": bool(
                root_recursive_report.get("cycle_detected", False)
            ),
            "v7_15_recursive_pending_depth_blocking_flags": list(
                root_recursive_report.get("blocking_flags", []) or []
            ),
            "v7_15_seed_branch_maturity_records": branch_records,
        }

    def _v6_22_node_has_pending_depth(
        self,
        node: Any,
        tree: Any,
    ) -> bool:
        if self._v6_22_node_completion_state(node) != BRANCH_COMPLETION_STATE_CONTRIBUTED:
            return False

        nodes_by_id = getattr(tree, "nodes_by_id", {}) or {}

        if not isinstance(nodes_by_id, dict):
            return False

        for child_id in self._v6_22_node_child_ids(node):
            child_node = nodes_by_id.get(child_id)

            if child_node is None:
                continue

            if self._v6_22_node_completion_state(child_node) == BRANCH_COMPLETION_STATE_SEEDED:
                return True

        return False

    def _v6_22_seed_eligibility_snapshot(self) -> dict[str, Any]:
        tree = getattr(self.map_panel, "tree", None)

        if tree is None:
            return {
                "v6_22_seed_eligibility_checked": False,
                "v6_22_seed_eligibility_unavailable_reason": "missing_tree",
            }

        story_outline_node = self._v6_18_reasoning_root_node()

        if story_outline_node is None:
            return {
                "v6_22_seed_eligibility_checked": False,
                "v6_22_seed_eligibility_unavailable_reason": (
                    "missing_reasoning_root"
                ),
            }

        nodes_by_id = getattr(tree, "nodes_by_id", {}) or {}

        if not isinstance(nodes_by_id, dict):
            return {
                "v6_22_seed_eligibility_checked": False,
                "v6_22_seed_eligibility_unavailable_reason": (
                    "missing_nodes_by_id"
                ),
            }

        branch_records: list[dict[str, Any]] = []
        depth_clear_contributed_branches: list[dict[str, Any]] = []
        pending_depth_branches: list[dict[str, Any]] = []

        for child_id in self._v6_22_node_child_ids(story_outline_node):
            child_node = nodes_by_id.get(child_id)

            if child_node is None:
                continue

            child_state = self._v6_22_node_completion_state(child_node)
            child_has_pending_depth = self._v6_22_node_has_pending_depth(
                child_node,
                tree,
            )
            child_recursive_report = (
                self._v7_15_branch_recursive_pending_depth_report(
                    node=child_node,
                    tree=tree,
                )
            )
            child_recursive_pending_depth = bool(
                child_recursive_report.get(
                    "has_recursive_pending_depth",
                    False,
                )
            )
            child_local_branch_mature = bool(
                child_state == BRANCH_COMPLETION_STATE_CONTRIBUTED
                and not child_has_pending_depth
            )
            child_recursive_tree_mature = bool(
                child_local_branch_mature
                and not child_recursive_pending_depth
            )
            child_record = {
                "node_id": getattr(child_node, "objective_node_id", child_id),
                "node_label": getattr(child_node, "label", child_id),
                "branch_completion_state": child_state,
                "has_pending_depth": child_has_pending_depth,
                "child_count": len(self._v6_22_node_child_ids(child_node)),
                "v7_15_local_branch_mature": child_local_branch_mature,
                "v7_15_recursive_tree_mature": child_recursive_tree_mature,
                "v7_15_recursive_pending_depth": child_recursive_pending_depth,
                "v7_15_recursive_pending_descendant_count": int(
                    child_recursive_report.get("pending_descendant_count", 0)
                    or 0
                ),
                "v7_15_recursive_pending_descendants": list(
                    child_recursive_report.get("pending_descendants", []) or []
                ),
                "v7_15_recursive_pending_depth_cycle_detected": bool(
                    child_recursive_report.get("cycle_detected", False)
                ),
                "v7_15_recursive_pending_depth_blocking_flags": list(
                    child_recursive_report.get("blocking_flags", []) or []
                ),
                "seed_growth_eligible": bool(
                    child_state == BRANCH_COMPLETION_STATE_CONTRIBUTED
                    and not child_has_pending_depth
                    and not child_recursive_pending_depth
                ),
            }

            branch_records.append(child_record)

            if child_state != BRANCH_COMPLETION_STATE_CONTRIBUTED:
                continue

            if child_has_pending_depth or child_recursive_pending_depth:
                pending_depth_branches.append(child_record)
                continue

            depth_clear_contributed_branches.append(child_record)

        v7_15_maturity_context = self._v7_15_seed_maturity_context()

        return {
            "v6_22_seed_eligibility_checked": True,
            "v6_22_seed_branch_records": branch_records,
            "v7_15_seed_maturity_context": v7_15_maturity_context,
            "v7_15_local_branch_mature": bool(
                v7_15_maturity_context.get("v7_15_local_branch_mature", False)
            ),
            "v7_15_recursive_tree_mature": bool(
                v7_15_maturity_context.get("v7_15_recursive_tree_mature", False)
            ),
            "v7_15_recursive_pending_depth": bool(
                v7_15_maturity_context.get(
                    "v7_15_recursive_pending_depth",
                    False,
                )
            ),
            "v7_15_recursive_pending_descendant_count": int(
                v7_15_maturity_context.get(
                    "v7_15_recursive_pending_descendant_count",
                    0,
                )
                or 0
            ),
            "v7_15_recursive_pending_descendants": list(
                v7_15_maturity_context.get(
                    "v7_15_recursive_pending_descendants",
                    [],
                )
                or []
            ),
            "v6_22_seed_depth_clear_contributed_branch_count": len(
                depth_clear_contributed_branches
            ),
            "v6_22_seed_depth_clear_contributed_branches": (
                depth_clear_contributed_branches
            ),
            "v6_22_seed_pending_depth_branch_count": len(
                pending_depth_branches
            ),
            "v6_22_seed_pending_depth_branches": pending_depth_branches,
            "v6_22_seed_pending_depth_exists": bool(pending_depth_branches),
            "v6_22_seed_blocked_pending_depth_exists": bool(
                pending_depth_branches
                and not depth_clear_contributed_branches
            ),
        }

    def _v7_3_commitments_with_embedding_count(self) -> int:
        return sum(
            1
            for commitment in self.trunk_store.read_all()
            if commitment.embedding is not None
        )

    def _log_v7_3_embedding_failure(
        self,
        exc: EmbeddingError,
        node_id: str,
        text_chars: int,
    ) -> None:
        failure_record = {
            "v7_3_embedding_failure": True,
            "node_id": str(node_id or ""),
            "text_chars": int(text_chars or 0),
            "global_step_count": self.global_step_count,
            "runtime_cycle_count": self.runtime_cycle_count,
            "message": str(exc),
        }
        self.v7_3_embedding_failures.append(failure_record)
        print(
            "[V7.3 embedding failure] "
            f"node={failure_record['node_id']} "
            f"text_chars={failure_record['text_chars']} "
            f"message={failure_record['message']}"
        )

    def _log_v7_5_retrieval_failure(
        self,
        packet: dict[str, Any],
    ) -> None:
        failure_record = {
            "v7_5_retrieval_failure": True,
            "query_node_key": str(packet.get("query_node_key", "") or ""),
            "query_text": str(packet.get("query_text", "") or ""),
            "global_step_count": self.global_step_count,
            "runtime_cycle_count": self.runtime_cycle_count,
            "message": str(packet.get("failure_message", "") or ""),
        }
        self.v7_5_retrieval_failures.append(failure_record)
        print(
            "[V7.5 retrieval failure] "
            f"node={failure_record['query_node_key']} "
            f"message={failure_record['message']}"
        )

    def _v8_8_reasoning_anchor_packet(self) -> dict[str, Any]:
        """
        V8.8: Retrieve the one active Reasoning Anchor by exact sentinel key.

        This method is safe to call from worker threads because it opens a
        short-lived SQLite connection at the UI-owned store's database path.
        It performs no similarity search and no broad trunk read.
        """
        local_trunk_store: TrunkStore | None = None

        try:
            local_trunk_store = TrunkStore(
                self.trunk_store.db_path
            )
            active_anchor = get_reasoning_anchor(
                local_trunk_store
            )

            if active_anchor is None:
                return {
                    "v8_8_reasoning_anchor_packet": True,
                    "available": False,
                    "reason": (
                        "active_reasoning_anchor_missing"
                    ),
                    "anchor_text": "",
                    "commitment_id": "",
                    "type_tag": "",
                    "retrieval_mode": (
                        "fixed_node_key_exact_match"
                    ),
                    "reads_broad_trunk": False,
                    "uses_similarity_search": False,
                    "embedding_present": False,
                    "global_sequence_index": None,
                    "blocking_flags": [
                        "v8_8_active_reasoning_anchor_missing"
                    ],
                    "warning_flags": [],
                }

            anchor_text = _v6_17_clean_text(
                getattr(active_anchor, "text", "")
            )
            commitment_id = _v6_17_clean_text(
                getattr(
                    active_anchor,
                    "commitment_id",
                    "",
                )
            )
            type_tag = _v6_17_clean_text(
                getattr(active_anchor, "type_tag", "")
            )
            embedding = getattr(
                active_anchor,
                "embedding",
                None,
            )
            global_sequence_index = getattr(
                active_anchor,
                "global_sequence_index",
                None,
            )

            blocking_flags: list[str] = []

            if not anchor_text:
                blocking_flags.append(
                    "v8_8_active_reasoning_anchor_text_empty"
                )

            if not commitment_id:
                blocking_flags.append(
                    "v8_8_active_reasoning_anchor_id_missing"
                )

            if type_tag != "reasoning_anchor":
                blocking_flags.append(
                    "v8_8_active_reasoning_anchor_wrong_type"
                )

            if embedding is not None:
                blocking_flags.append(
                    "v8_8_reasoning_anchor_may_not_have_embedding"
                )

            if global_sequence_index is not None:
                blocking_flags.append(
                    "v8_8_reasoning_anchor_may_not_have_"
                    "global_sequence_index"
                )

            return {
                "v8_8_reasoning_anchor_packet": True,
                "available": not blocking_flags,
                "reason": (
                    "active_reasoning_anchor_ready"
                    if not blocking_flags
                    else "active_reasoning_anchor_invalid"
                ),
                "anchor_text": (
                    anchor_text
                    if not blocking_flags
                    else ""
                ),
                "commitment_id": commitment_id,
                "type_tag": type_tag,
                "retrieval_mode": (
                    "fixed_node_key_exact_match"
                ),
                "reads_broad_trunk": False,
                "uses_similarity_search": False,
                "embedding_present": embedding is not None,
                "global_sequence_index": (
                    global_sequence_index
                ),
                "blocking_flags": blocking_flags,
                "warning_flags": [],
            }
        except Exception as exc:
            return {
                "v8_8_reasoning_anchor_packet": True,
                "available": False,
                "reason": "reasoning_anchor_read_failed",
                "anchor_text": "",
                "commitment_id": "",
                "type_tag": "",
                "retrieval_mode": (
                    "fixed_node_key_exact_match"
                ),
                "reads_broad_trunk": False,
                "uses_similarity_search": False,
                "embedding_present": False,
                "global_sequence_index": None,
                "blocking_flags": [
                    "v8_8_reasoning_anchor_read_failed:"
                    f"{exc}"
                ],
                "warning_flags": [],
            }
        finally:
            if local_trunk_store is not None:
                try:
                    local_trunk_store.close()
                except Exception:
                    pass


    def _build_v7_5_retrieval_packet(self, node: Any) -> dict[str, Any]:
        local_trunk_store: TrunkStore | None = None
        packet: dict[str, Any] | None = None

        try:
            # V7.5.1: Worker-thread safe retrieval.
            # Do not use self.trunk_store for search here. The UI-owned
            # connection belongs to the main thread, while live leaf wakes run
            # in worker threads. Open a short-lived read connection at the same
            # file path for this retrieval call only.
            local_trunk_store = TrunkStore(self.trunk_store.db_path)

            packet = _build_v7_5_retrieval_packet_from_store(
                trunk_store=local_trunk_store,
                node=node,
                embed_callable=embed_text,
                top_k=V7_5_RETRIEVAL_VISIBLE_TOP_K,
                search_top_k=V7_5_RETRIEVAL_SEARCH_TOP_K,
                snippet_chars=V7_5_RETRIEVAL_SNIPPET_CHARS,
                global_step_count=self.global_step_count,
                runtime_cycle_count=self.runtime_cycle_count,
            )
        except Exception as exc:
            query_node_key, node_label, node_description = (
                _v7_5_node_query_parts(node)
            )
            query_parts = [
                part
                for part in [
                    node_label,
                    node_description,
                ]
                if part
            ]
            query_text = " — ".join(query_parts).strip()

            packet = _v7_5_empty_retrieval_packet(
                query_node_key=query_node_key,
                query_text=query_text,
                failure=True,
                failure_message=str(exc),
                global_step_count=self.global_step_count,
                runtime_cycle_count=self.runtime_cycle_count,
            )
        finally:
            if local_trunk_store is not None:
                try:
                    local_trunk_store.close()
                except Exception as exc:
                    if packet is None or not bool(packet.get("failure", False)):
                        query_node_key, node_label, node_description = (
                            _v7_5_node_query_parts(node)
                        )
                        query_parts = [
                            part
                            for part in [
                                node_label,
                                node_description,
                            ]
                            if part
                        ]
                        query_text = " — ".join(query_parts).strip()

                        packet = _v7_5_empty_retrieval_packet(
                            query_node_key=query_node_key,
                            query_text=query_text,
                            failure=True,
                            failure_message=f"retrieval connection close failed: {exc}",
                            global_step_count=self.global_step_count,
                            runtime_cycle_count=self.runtime_cycle_count,
                        )

        if packet is None:
            query_node_key, node_label, node_description = (
                _v7_5_node_query_parts(node)
            )
            query_parts = [
                part
                for part in [
                    node_label,
                    node_description,
                ]
                if part
            ]
            query_text = " — ".join(query_parts).strip()

            packet = _v7_5_empty_retrieval_packet(
                query_node_key=query_node_key,
                query_text=query_text,
                failure=True,
                failure_message=(
                    "retrieval packet builder returned no packet"
                ),
                global_step_count=self.global_step_count,
                runtime_cycle_count=self.runtime_cycle_count,
            )

        # V8.8:
        # Carry the one fixed Reasoning Anchor beside the existing
        # node-specific similarity-retrieval results.
        #
        # The anchor is not part of similarity search. It is obtained through
        # one separate exact-key lookup and is required by every live reasoning
        # leaf prompt.
        reasoning_anchor_packet = (
            self._v8_8_reasoning_anchor_packet()
        )
        reasoning_anchor_available = bool(
            reasoning_anchor_packet.get(
                "available",
                False,
            )
        )
        reasoning_anchor_text = _v6_17_clean_text(
            reasoning_anchor_packet.get(
                "anchor_text",
                "",
            )
        )
        reasoning_anchor_commitment_id = (
            _v6_17_clean_text(
                reasoning_anchor_packet.get(
                    "commitment_id",
                    "",
                )
            )
        )

        packet.update(
            {
                "v8_8_reasoning_anchor_required": True,
                "v8_8_reasoning_anchor_present": (
                    reasoning_anchor_available
                ),
                "v8_8_reasoning_anchor_text": (
                    reasoning_anchor_text
                    if reasoning_anchor_available
                    else ""
                ),
                "v8_8_reasoning_anchor_commitment_id": (
                    reasoning_anchor_commitment_id
                ),
                "v8_8_reasoning_anchor_packet": dict(
                    reasoning_anchor_packet
                ),
                "v8_8_leaf_anchor_checked": (
                    reasoning_anchor_available
                ),
                "v8_8_reasoning_anchor_retrieval_mode": (
                    "fixed_node_key_exact_match"
                ),
                "v8_8_reasoning_anchor_reads_broad_trunk": False,
                "v8_8_reasoning_anchor_uses_similarity_search": False,
                "v8_8_similarity_retrieval_remains_separate": True,
            }
        )

        # V8.8 diagnostic visibility:
        # This packet is the prompt input for one reasoning-leaf execution.
        # Record whether the required exact-key anchor was attached.
        self.v8_8_reasoning_anchor_decision_records.append(
            {
                "v8_8_reasoning_anchor_decision_reference": True,
                "decision_point_type": "leaf_execution",
                "anchor_present": (
                    reasoning_anchor_available
                ),
                "anchor_commitment_id": (
                    reasoning_anchor_commitment_id
                ),
                "anchor_text_chars": len(
                    reasoning_anchor_text
                ),
                "node_key": _v6_17_clean_text(
                    packet.get(
                        "query_node_key",
                        "",
                    )
                ),
                "node_label": _v7_10_1_node_label(
                    node
                ),
                "global_step_count": int(
                    self.global_step_count or 0
                ),
                "runtime_cycle_count": int(
                    self.runtime_cycle_count or 0
                ),
                "prompt_input_packet_built": True,
                "anchor_required": True,
                "retrieval_mode": (
                    "fixed_node_key_exact_match"
                ),
                "reads_broad_trunk": False,
                "uses_similarity_search_for_anchor": False,
            }
        )

        if bool(packet.get("failure", False)):
            self._log_v7_5_retrieval_failure(packet)

        retrieved_commitments = list(
            packet.get("retrieved_commitments", []) or []
        )

        if retrieved_commitments:
            event_record = {
                "v7_5_retrieval_event": True,
                "querying_node_key": str(
                    packet.get("query_node_key", "") or ""
                ),
                "query_text": str(packet.get("query_text", "") or ""),
                "retrieved_count": len(retrieved_commitments),
                "retrieved_node_scores": [
                    {
                        "node_key": str(item.get("node_key", "") or ""),
                        "score": float(item.get("score", 0.0) or 0.0),
                    }
                    for item in retrieved_commitments
                    if isinstance(item, dict)
                ],
                "self_match_excluded": bool(
                    packet.get("self_match_excluded", False)
                ),
                "global_step_count": self.global_step_count,
                "runtime_cycle_count": self.runtime_cycle_count,
            }
            self.v7_5_retrieval_event_records.append(event_record)

        return packet

    def _v7_8_chainmail_scope_node_keys(
        self,
        node: Any,
        tree: Any,
    ) -> set[str]:
        map_panel = getattr(self, "map_panel", None)
        fallback_tree = getattr(map_panel, "tree", None)
        runtime_node, runtime_tree = _v7_8_resolve_node_and_tree_for_scope(
            node=node,
            tree=tree,
            fallback_tree=fallback_tree,
        )

        return _v7_8_chainmail_scope_node_keys_for_tree(
            node=runtime_node,
            tree=runtime_tree,
        )

    def _record_v7_8_synthesis_retrieval_failure(
        self,
        *,
        packet: dict[str, Any],
    ) -> None:
        failure_record = {
            "v7_8_synthesis_retrieval_failure": True,
            "query_node_key": str(packet.get("query_node_key", "") or ""),
            "scope_node_keys": list(packet.get("scope_node_keys", []) or []),
            "global_step_count": self.global_step_count,
            "runtime_cycle_count": self.runtime_cycle_count,
            "message": str(packet.get("failure_message", "") or ""),
        }
        self.v7_8_synthesis_retrieval_failures.append(failure_record)
        print(
            "[V7.8 synthesis retrieval failure] "
            f"node={failure_record['query_node_key']} "
            f"message={failure_record['message']}"
        )

    def _build_v7_8_synthesis_packet(
        self,
        node: Any,
        tree: Any,
    ) -> dict[str, Any]:
        local_trunk_store: TrunkStore | None = None
        packet: dict[str, Any] | None = None
        map_panel = getattr(self, "map_panel", None)
        fallback_tree = getattr(map_panel, "tree", None)
        runtime_node, runtime_tree = _v7_8_resolve_node_and_tree_for_scope(
            node=node,
            tree=tree,
            fallback_tree=fallback_tree,
        )

        try:
            local_trunk_store = TrunkStore(self.trunk_store.db_path)
            packet = _build_v7_8_synthesis_packet_from_store(
                trunk_store=local_trunk_store,
                node=runtime_node,
                tree=runtime_tree,
                global_step_count=self.global_step_count,
                runtime_cycle_count=self.runtime_cycle_count,
            )
        except Exception as exc:
            scope_node_keys = self._v7_8_chainmail_scope_node_keys(
                runtime_node,
                runtime_tree,
            )
            packet = _v7_8_empty_synthesis_packet(
                query_node_key=_v7_8_node_key(runtime_node),
                scope_node_keys=scope_node_keys,
                failure=True,
                failure_message=str(exc),
                global_step_count=self.global_step_count,
                runtime_cycle_count=self.runtime_cycle_count,
            )
        finally:
            if local_trunk_store is not None:
                try:
                    local_trunk_store.close()
                except Exception as exc:
                    if packet is None or not bool(packet.get("failure", False)):
                        scope_node_keys = self._v7_8_chainmail_scope_node_keys(
                            runtime_node,
                            runtime_tree,
                        )
                        packet = _v7_8_empty_synthesis_packet(
                            query_node_key=_v7_8_node_key(runtime_node),
                            scope_node_keys=scope_node_keys,
                            failure=True,
                            failure_message=(
                                "synthesis retrieval connection close failed: "
                                f"{exc}"
                            ),
                            global_step_count=self.global_step_count,
                            runtime_cycle_count=self.runtime_cycle_count,
                        )

        if packet is None:
            scope_node_keys = self._v7_8_chainmail_scope_node_keys(
                runtime_node,
                runtime_tree,
            )
            packet = _v7_8_empty_synthesis_packet(
                query_node_key=_v7_8_node_key(runtime_node),
                scope_node_keys=scope_node_keys,
                failure=True,
                failure_message="synthesis packet builder returned no packet",
                global_step_count=self.global_step_count,
                runtime_cycle_count=self.runtime_cycle_count,
            )

        if bool(packet.get("failure", False)):
            self._record_v7_8_synthesis_retrieval_failure(packet=packet)

        if int(packet.get("commitment_count", 0) or 0) > 0:
            event_record = {
                "v7_8_synthesis_retrieval_event": True,
                "query_node_key": str(packet.get("query_node_key", "") or ""),
                "scope_node_keys": list(packet.get("scope_node_keys", []) or []),
                "children_count": int(packet.get("children_count", 0) or 0),
                "siblings_count": int(packet.get("siblings_count", 0) or 0),
                "commitment_count": int(packet.get("commitment_count", 0) or 0),
                "global_step_count": self.global_step_count,
                "runtime_cycle_count": self.runtime_cycle_count,
            }
            self.v7_8_synthesis_retrieval_event_records.append(event_record)

        return packet
        local_trunk_store: TrunkStore | None = None
        packet: dict[str, Any] | None = None

        try:
            local_trunk_store = TrunkStore(self.trunk_store.db_path)
            packet = _build_v7_8_synthesis_packet_from_store(
                trunk_store=local_trunk_store,
                node=node,
                tree=tree,
                global_step_count=self.global_step_count,
                runtime_cycle_count=self.runtime_cycle_count,
            )
        except Exception as exc:
            scope_node_keys = self._v7_8_chainmail_scope_node_keys(
                node,
                tree,
            )
            packet = _v7_8_empty_synthesis_packet(
                query_node_key=_v7_8_node_key(node),
                scope_node_keys=scope_node_keys,
                failure=True,
                failure_message=str(exc),
                global_step_count=self.global_step_count,
                runtime_cycle_count=self.runtime_cycle_count,
            )
        finally:
            if local_trunk_store is not None:
                try:
                    local_trunk_store.close()
                except Exception as exc:
                    if packet is None or not bool(packet.get("failure", False)):
                        scope_node_keys = self._v7_8_chainmail_scope_node_keys(
                            node,
                            tree,
                        )
                        packet = _v7_8_empty_synthesis_packet(
                            query_node_key=_v7_8_node_key(node),
                            scope_node_keys=scope_node_keys,
                            failure=True,
                            failure_message=(
                                "synthesis retrieval connection close failed: "
                                f"{exc}"
                            ),
                            global_step_count=self.global_step_count,
                            runtime_cycle_count=self.runtime_cycle_count,
                        )

        if packet is None:
            scope_node_keys = self._v7_8_chainmail_scope_node_keys(
                node,
                tree,
            )
            packet = _v7_8_empty_synthesis_packet(
                query_node_key=_v7_8_node_key(node),
                scope_node_keys=scope_node_keys,
                failure=True,
                failure_message="synthesis packet builder returned no packet",
                global_step_count=self.global_step_count,
                runtime_cycle_count=self.runtime_cycle_count,
            )

        if bool(packet.get("failure", False)):
            self._record_v7_8_synthesis_retrieval_failure(packet=packet)

        if int(packet.get("commitment_count", 0) or 0) > 0:
            event_record = {
                "v7_8_synthesis_retrieval_event": True,
                "query_node_key": str(packet.get("query_node_key", "") or ""),
                "scope_node_keys": list(packet.get("scope_node_keys", []) or []),
                "children_count": int(packet.get("children_count", 0) or 0),
                "siblings_count": int(packet.get("siblings_count", 0) or 0),
                "commitment_count": int(packet.get("commitment_count", 0) or 0),
                "global_step_count": self.global_step_count,
                "runtime_cycle_count": self.runtime_cycle_count,
            }
            self.v7_8_synthesis_retrieval_event_records.append(event_record)

        return packet
    
    def _v8_1_reasoning_root_child_labels(self) -> list[str]:
        tree = getattr(self.map_panel, "tree", None)
        reasoning_root = self._v6_18_reasoning_root_node()

        if tree is None or reasoning_root is None:
            return []

        nodes_by_id = getattr(tree, "nodes_by_id", {}) or {}

        if not isinstance(nodes_by_id, dict):
            return []

        labels: list[str] = []

        for child_id in list(
            getattr(reasoning_root, "child_objective_node_ids", []) or []
        ):
            child_node = nodes_by_id.get(child_id)

            if child_node is None:
                continue

            label = _v6_17_clean_text(
                getattr(child_node, "label", "")
            ) or _v6_17_clean_text(child_id)

            if label:
                labels.append(label)

        return labels

    def _v8_1_json_digest(self, payload: Any) -> str:
        encoded = json.dumps(
            payload,
            sort_keys=True,
            default=str,
            separators=(",", ":"),
        ).encode("utf-8")

        return hashlib.sha256(encoded).hexdigest()

    def _v8_1_objective_tree_state_hash(self) -> str:
        tree = getattr(self.map_panel, "tree", None)

        if tree is None:
            return self._v8_1_json_digest({"tree": None})

        nodes_by_id = getattr(tree, "nodes_by_id", {}) or {}

        if not isinstance(nodes_by_id, dict):
            nodes_by_id = {}

        node_records: list[dict[str, Any]] = []

        for node_id, node in sorted(nodes_by_id.items()):
            raw_metadata = getattr(node, "metadata", {}) or {}

            if not isinstance(raw_metadata, dict):
                raw_metadata = {}

            node_records.append(
                {
                    "node_id": str(node_id),
                    "objective_node_id": _v6_17_clean_text(
                        getattr(node, "objective_node_id", "")
                    ),
                    "label": _v6_17_clean_text(getattr(node, "label", "")),
                    "description": _v6_17_clean_text(
                        getattr(node, "description", "")
                    ),
                    "status": _v6_17_clean_text(getattr(node, "status", "")),
                    "parent_objective_node_id": _v6_17_clean_text(
                        getattr(node, "parent_objective_node_id", "")
                    ),
                    "child_objective_node_ids": [
                        str(child_id)
                        for child_id in list(
                            getattr(node, "child_objective_node_ids", []) or []
                        )
                    ],
                    "metadata": dict(raw_metadata),
                }
            )

        return self._v8_1_json_digest(
            {
                "tree_id": _v6_17_clean_text(getattr(tree, "tree_id", "")),
                "root_objective_node_id": _v6_17_clean_text(
                    getattr(tree, "root_objective_node_id", "")
                ),
                "nodes": node_records,
            }
        )

    def _v8_1_commitment_signature(self, commitment: Any) -> dict[str, Any]:
        embedding = getattr(commitment, "embedding", None)
        embedding_digest = ""

        if embedding is not None:
            embedding_digest = self._v8_1_json_digest(list(embedding))

        return {
            "commitment_id": _v6_17_clean_text(
                getattr(commitment, "commitment_id", "")
            ),
            "text": _v6_17_clean_text(getattr(commitment, "text", "")),
            "node_key": _v6_17_clean_text(getattr(commitment, "node_key", "")),
            "depth": int(getattr(commitment, "depth", 0) or 0),
            "cycle": int(getattr(commitment, "cycle", 0) or 0),
            "type_tag": _v6_17_clean_text(getattr(commitment, "type_tag", "")),
            "superseded_by": _v6_17_clean_text(
                getattr(commitment, "superseded_by", "")
            ),
            "embedding_present": embedding is not None,
            "embedding_digest": embedding_digest,
        }

    def _v8_1_trunk_state_hash_for_store(self, trunk_store: Any) -> str:
        commitments = list(trunk_store.read_all())
        records = [
            self._v8_1_commitment_signature(commitment)
            for commitment in commitments
        ]
        records.sort(
            key=lambda record: (
                int(record.get("cycle", 0) or 0),
                _v6_17_clean_text(record.get("node_key", "")),
                _v6_17_clean_text(record.get("commitment_id", "")),
            )
        )

        return self._v8_1_json_digest(records)

    def _v8_1_trunk_state_hash(self) -> str:
        return self._v8_1_trunk_state_hash_for_store(self.trunk_store)

    def _v8_1_state_snapshot(self) -> dict[str, Any]:
        return {
            "objective_tree_hash": self._v8_1_objective_tree_state_hash(),
            "trunk_hash": self._v8_1_trunk_state_hash(),
            "trunk_commitment_count": int(self.trunk_store.count()),
        }
    
    def _update_v8_1_maturity_counter_display(self) -> None:
        label = getattr(self, "v8_1_maturity_counter_label", None)

        if label is None:
            return

        stable_readings = int(
            getattr(self, "v8_1_recursive_maturity_stable_readings", 0)
            or 0
        )
        threshold = int(V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD)

        label.setText(
            f"Stable maturity readings: {stable_readings} / {threshold}"
        )

    def _v8_1_reset_maturity_stability(
        self,
        *,
        reason: str,
    ) -> dict[str, Any]:
        self.v8_1_recursive_maturity_stable_readings = 0
        self._update_v8_1_maturity_counter_display()

        return {
            "v8_1_maturity_stability_reset": True,
            "reason": _v6_17_clean_text(reason),
            "stable_readings": 0,
            "recommended_threshold": V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD,
        }

    def _v8_1_record_maturity_stability_reading(
        self,
        *,
        source: str,
    ) -> dict[str, Any]:
        maturity_context = self._v7_15_seed_maturity_context()
        recursive_tree_mature = bool(
            maturity_context.get("v7_15_recursive_tree_mature", False)
        )

        if recursive_tree_mature:
            self.v8_1_recursive_maturity_stable_readings += 1
        else:
            self.v8_1_recursive_maturity_stable_readings = 0

        self._update_v8_1_maturity_counter_display()

        stable_readings = int(
            self.v8_1_recursive_maturity_stable_readings
        )
        threshold = int(V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD)

        return {
            "v8_1_maturity_stability_reading": True,
            "source": _v6_17_clean_text(source),
            "recursive_tree_mature": recursive_tree_mature,
            "stable_readings": stable_readings,
            "recommended_threshold": threshold,
            "stable_maturity_threshold_met": bool(
                recursive_tree_mature
                and stable_readings >= threshold
            ),
            "maturity_context": maturity_context,
        }

    def _v8_1_3_7_stable_maturity_lock_report(
        self,
        *,
        maturity_stability_reading: dict[str, Any],
    ) -> dict[str, Any]:
        """
        V8.1.3.7:
        Lock Root growth once recursive maturity has been observed stably.

        This is intentionally not an automatic production switch. It suppresses
        Seed growth and exposes readiness so the operator can inspect/save the
        corpse before manually switching to production.
        """
        reading = (
            dict(maturity_stability_reading)
            if isinstance(maturity_stability_reading, dict)
            else {}
        )
        stable_readings = int(reading.get("stable_readings", 0) or 0)
        threshold = int(
            reading.get(
                "recommended_threshold",
                V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD,
            )
            or V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD
        )
        recursive_tree_mature = bool(
            reading.get("recursive_tree_mature", False)
        )
        locked = bool(
            recursive_tree_mature
            and stable_readings >= threshold
        )

        return {
            "v8_1_3_7_stable_maturity_lock": True,
            "locked": locked,
            "reason": (
                "stable_recursive_maturity_threshold_met"
                if locked
                else "stable_recursive_maturity_threshold_not_met"
            ),
            "recursive_tree_mature": recursive_tree_mature,
            "stable_readings": stable_readings,
            "recommended_threshold": threshold,
            "suppresses_seed_provider_call": locked,
            "suppresses_seed_growth_application": locked,
            "ready_for_manual_production_switch": locked,
            "manual_production_switch_required": locked,
            "auto_switch_to_production": False,
            "maturity_stability_reading": reading,
        }

    def _v8_1_switch_to_production_gate_report(self) -> dict[str, Any]:
        maturity_context = self._v7_15_seed_maturity_context()
        recursive_tree_mature = bool(
            maturity_context.get("v7_15_recursive_tree_mature", False)
        )
        stable_readings = int(
            self.v8_1_recursive_maturity_stable_readings or 0
        )

        if not recursive_tree_mature:
            return {
                "v8_1_switch_gate": True,
                "allowed": False,
                "reason": "root_not_recursive_tree_mature",
                "stable_readings": stable_readings,
                "recommended_threshold": V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD,
                "maturity_context": maturity_context,
            }

        if stable_readings < V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD:
            return {
                "v8_1_switch_gate": True,
                "allowed": False,
                "reason": "stable_recursive_maturity_readings_below_threshold",
                "stable_readings": stable_readings,
                "recommended_threshold": V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD,
                "maturity_context": maturity_context,
            }

        return {
            "v8_1_switch_gate": True,
            "allowed": True,
            "reason": "stable_recursive_maturity_threshold_met",
            "stable_readings": stable_readings,
            "recommended_threshold": V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD,
            "maturity_context": maturity_context,
        }

    def _v8_1_switch_to_production(self) -> dict[str, Any]:
        before_snapshot = self._v8_1_state_snapshot()
        gate_report = self._v8_1_switch_to_production_gate_report()

        if not bool(gate_report.get("allowed", False)):
            result = {
                "v8_1_switch_to_production": True,
                "switched": False,
                "blocking_flags": [
                    f"v8_1_switch_blocked:{gate_report.get('reason', 'unknown')}"
                ],
                "warning_flags": [],
                "gate_report": gate_report,
                "before_snapshot": before_snapshot,
                "after_snapshot": before_snapshot,
                "objective_tree_unchanged": True,
                "trunk_unchanged": True,
                "production_mode_enabled": bool(self.production_mode_enabled),
            }
            self.latest_v8_1_switch_to_production_result = result
            return result

        stop_play = getattr(self.top_bar, "stop_play_for_runtime_stop", None)

        if callable(stop_play):
            stop_play("paused")

        self.production_mode_enabled = True
        self.canopy_tree = CanopyTree(tree_id="v8_1_canopy_tree")
        self.latest_v8_6_core_facts_result = {}
        self.pending_v8_6_core_facts_context = {}
        after_snapshot = self._v8_1_state_snapshot()
        objective_tree_unchanged = (
            before_snapshot.get("objective_tree_hash")
            == after_snapshot.get("objective_tree_hash")
        )
        trunk_unchanged = (
            before_snapshot.get("trunk_hash")
            == after_snapshot.get("trunk_hash")
        )

        result = {
            "v8_1_switch_to_production": True,
            "switched": True,
            "blocking_flags": [],
            "warning_flags": [],
            "gate_report": gate_report,
            "before_snapshot": before_snapshot,
            "after_snapshot": after_snapshot,
            "objective_tree_unchanged": objective_tree_unchanged,
            "trunk_unchanged": trunk_unchanged,
            "production_mode_enabled": True,
            "seed_check_suppressed_after_switch": True,
        }
        self.latest_v8_1_switch_to_production_result = result

        self.global_session_history.append(
            {
                "global_step": self.global_step_count,
                "node_id": self._v6_18_reasoning_root_node_id(),
                "node_label": getattr(
                    self._v6_18_reasoning_root_node(),
                    "label",
                    "root",
                ),
                "step_type": "switch_to_production",
                "result_ref": "v8_1_switch_to_production_result",
                "stop_reason": "production_mode_enabled",
                "v8_1_switch_to_production": True,
                "objective_tree_unchanged": objective_tree_unchanged,
                "trunk_unchanged": trunk_unchanged,
            }
        )

        return result

    def handle_switch_to_production_requested(self) -> None:
        result = self._v8_1_switch_to_production()

        if result.get("switched"):
            self.handle_refresh_requested(check_provider_status=False)
            self.status_bar.show_ready(
                "V8.1 production mode enabled — root/Seed reasoning is paused; "
                "run Sprout Structure Proposal next."
            )
            return

        gate_report = result.get("gate_report", {}) or {}
        stable_readings = int(gate_report.get("stable_readings", 0) or 0)
        threshold = int(
            gate_report.get(
                "recommended_threshold",
                V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD,
            )
            or V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD
        )

        self.status_bar.show_blocked(
            "Switch to Production blocked — root has not reached stable "
            f"recursive maturity yet ({stable_readings}/{threshold} readings)."
        )

    def _v8_1_artifact_objective_text(self) -> str:
        reasoning_root = self._v6_18_reasoning_root_node()

        if reasoning_root is None:
            return ""

        label = _v6_17_clean_text(getattr(reasoning_root, "label", ""))
        description = _v6_17_clean_text(
            getattr(reasoning_root, "description", "")
        )

        if label and description:
            return f"{label}: {description}"

        return description or label

    def _run_v8_1_sprout_structure_provider_call(
        self,
        *,
        artifact_objective: str,
        artifact_type: str,
        config: Any,
    ) -> dict[str, Any]:
        prompt_result = build_sprout_structure_prompt(
            artifact_objective=artifact_objective,
            artifact_type=artifact_type,
        )

        if prompt_result.blocking_flags:
            return {
                "v8_1_sprout_structure": True,
                "v8_1_3_blind_sprout_germination": True,
                "succeeded": False,
                "blocking_flags": list(prompt_result.blocking_flags),
                "warning_flags": list(prompt_result.warning_flags),
                "prompt_record": dict(prompt_result.prompt_record),
                "prompt_text_chars": len(prompt_result.prompt_text),
                "raw_text": "",
                "parse_result": {},
                "canopy_tree": None,
                "artifact_objective": _v6_17_clean_text(artifact_objective),
                "artifact_type": _v6_17_clean_text(artifact_type),
                "root_top_level_labels": [],
                "commitment_count": 0,
                "reads_trunk_commitments": False,
                "reads_root_top_level_labels": False,
                "writes_trunk_store": False,
                "writes_objective_tree": False,
            }

        bridge_result = call_provider_bridge(
            prompt=prompt_result.prompt_text,
            config=config,
            context={
                "v8_1_sprout_structure": True,
                "v8_1_3_blind_sprout_germination": True,
                "v5_45_decision_point": "sprout_structure",
                "read_mode": "blind_objective_only",
                "structure_only_no_prose": True,
            },
            prompt_ref="v8_1_sprout_structure_prompt",
            output_ref="v8_1_sprout_structure_output",
        )
        bridge_blockers = validate_provider_bridge_result(bridge_result)

        provider_result = getattr(bridge_result, "provider_result", None)
        raw_text = (
            _provider_result_text_for_seed(provider_result)
            or _provider_result_text_for_seed(bridge_result)
        )
        parse_result = parse_sprout_structure_response(raw_text)

        blocking_flags: list[str] = []
        warning_flags: list[str] = list(
            getattr(bridge_result, "warning_flags", []) or []
        )
        warning_flags.extend(list(prompt_result.warning_flags))

        if bridge_blockers:
            blocking_flags.extend(
                f"bridge_validation:{flag}"
                for flag in bridge_blockers
            )

        if getattr(bridge_result, "status", "") != CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS:
            blocking_flags.append(
                f"provider_bridge_status:{getattr(bridge_result, 'status', 'unknown')}"
            )
            blocking_flags.extend(
                list(getattr(bridge_result, "blocking_flags", []) or [])
            )

        if not bool(parse_result.succeeded):
            blocking_flags.extend(
                f"parse:{flag}"
                for flag in list(parse_result.blocking_flags or [])
            )

        succeeded = not blocking_flags

        return {
            "v8_1_sprout_structure": True,
            "v8_1_3_blind_sprout_germination": True,
            "succeeded": succeeded,
            "blocking_flags": blocking_flags,
            "warning_flags": warning_flags,
            "prompt_record": dict(prompt_result.prompt_record),
            "prompt_text_chars": len(prompt_result.prompt_text),
            "provider_bridge_result": (
                bridge_result.to_dict()
                if hasattr(bridge_result, "to_dict")
                else {}
            ),
            "raw_text": raw_text,
            "parse_result": parse_result.to_dict(),
            "canopy_tree": (
                parse_result.canopy_tree.to_dict()
                if parse_result.canopy_tree is not None
                else None
            ),
            "artifact_objective": _v6_17_clean_text(artifact_objective),
            "artifact_type": _v6_17_clean_text(artifact_type),
            "root_top_level_labels": [],
            "commitment_count": 0,
            "reads_trunk_commitments": False,
            "reads_root_top_level_labels": False,
            "writes_trunk_store": False,
            "writes_objective_tree": False,
        }

    def _start_v8_1_sprout_structure_worker(self) -> bool:
        if self.live_call_running:
            return True

        if not self._live_provider_enabled_for_runtime():
            return False

        run_kwargs = {
            "artifact_objective": self._v8_1_artifact_objective_text(),
            "artifact_type": "short story",
            "config": self._live_provider_runtime_config(),
        }
        self.pending_v8_1_sprout_context = dict(run_kwargs)

        self.live_step_thread = QThread(self)
        self.live_step_worker = CrankshaftLiveStepWorker(
            run_callable=self._run_v8_1_sprout_structure_provider_call,
            run_kwargs=run_kwargs,
        )
        self.live_step_worker.moveToThread(self.live_step_thread)

        self.live_step_thread.started.connect(self.live_step_worker.run)
        self.live_step_worker.finished.connect(self._handle_v8_1_sprout_structure_finished)
        self.live_step_worker.failed.connect(self._handle_v8_1_sprout_structure_failed)
        self.live_step_worker.finished.connect(self.live_step_thread.quit)
        self.live_step_worker.failed.connect(self.live_step_thread.quit)
        self.live_step_thread.finished.connect(self.live_step_worker.deleteLater)
        self.live_step_thread.finished.connect(self.live_step_thread.deleteLater)
        self.live_step_thread.finished.connect(self._clear_live_step_worker_refs)

        self._set_live_call_running(True)
        self.status_bar.show_running("V8.1.3 blind Sprout germination — waiting for qwen3.")
        self.live_step_thread.start()

        return True

    def handle_run_sprout_structure_requested(self) -> None:
        if not self.production_mode_enabled:
            self.status_bar.show_blocked(
                "Sprout structure proposal blocked — switch to production first."
            )
            return

        if self.live_call_running:
            self.status_bar.show_running(
                "Sprout structure proposal already running."
            )
            return

        if not self._live_provider_enabled_for_runtime():
            self.status_bar.show_blocked(
                "Sprout structure proposal blocked — Live Provider is OFF."
            )
            return

        worker_started = self._start_v8_1_sprout_structure_worker()

        if not worker_started:
            self.status_bar.show_blocked(
                "Sprout structure proposal blocked — worker did not start."
            )

    def _handle_v8_1_sprout_structure_finished(self, payload: Any) -> None:
        self._set_live_call_running(False)

        if not isinstance(payload, dict):
            payload = {
                "v8_1_sprout_structure": True,
                "succeeded": False,
                "blocking_flags": ["v8_1_invalid_sprout_payload"],
                "warning_flags": [],
                "raw_text": "",
                "parse_result": {},
                "canopy_tree": None,
            }

        self.latest_v8_1_sprout_structure_result = dict(payload)

        if not bool(payload.get("succeeded", False)):
            blockers = list(payload.get("blocking_flags", []) or [])
            self.status_bar.show_blocked(
                "V8.1 Sprout structure blocked — "
                + ", ".join(blockers or ["unknown_sprout_failure"])
            )
            return

        parse_result = parse_sprout_structure_response(
            _v6_17_clean_text(payload.get("raw_text", ""))
        )

        if not parse_result.succeeded or parse_result.canopy_tree is None:
            blockers = list(parse_result.blocking_flags or [])
            self.status_bar.show_blocked(
                "V8.1 Sprout structure parse blocked — "
                + ", ".join(blockers or ["unknown_sprout_parse_failure"])
            )
            return

        self.canopy_tree = parse_result.canopy_tree
        self.latest_v8_6_core_facts_result = {}
        self.pending_v8_6_core_facts_context = {}
        self.latest_v8_1_sprout_structure_result["canopy_tree"] = (
            self.canopy_tree.to_dict()
        )
        self.latest_v8_1_sprout_structure_result["parse_result"] = (
            parse_result.to_dict()
        )

        self.global_session_history.append(
            {
                "global_step": self.global_step_count,
                "node_id": "v8_1_sprout",
                "node_label": "Sprout",
                "step_type": "sprout_structure",
                "result_ref": "v8_1_sprout_structure_result",
                "stop_reason": "sprout_structure_complete",
                "v8_1_sprout_structure": True,
                "canopy_node_count": self.canopy_tree.node_count(),
                "writes_trunk_store": False,
                "writes_objective_tree": False,
            }
        )

        self.handle_refresh_requested(check_provider_status=False)

        root_units = self.canopy_tree.children_of(None)
        self.status_bar.show_ready(
            "V8.1 Sprout structure complete — "
            f"{len(root_units)} top-level units, "
            f"{self.canopy_tree.node_count()} canopy nodes."
        )

    def _handle_v8_1_sprout_structure_failed(self, message: str) -> None:
        self._set_live_call_running(False)
        self.status_bar.show_error(
            f"V8.1 Sprout structure failed before provider result: {message}"
        )

    def _v8_6_core_facts_status_report(self) -> dict[str, Any]:
        canopy_ready = bool(
            self.production_mode_enabled
            and self.canopy_tree is not None
            and self.canopy_tree.node_count() > 0
        )
        writing_started = False
        active_commitment = None
        blocking_flags: list[str] = []

        try:
            for commitment in self.trunk_store.read_all():
                if (
                    _v6_17_clean_text(
                        getattr(commitment, "type_tag", "")
                    )
                    != "canopy_prose"
                ):
                    continue

                if _v6_17_clean_text(
                    getattr(commitment, "superseded_by", "")
                ):
                    continue

                writing_started = True
                break
        except Exception as exc:
            blocking_flags.append(
                f"v8_6_canopy_prose_status_read_failed:{exc}"
            )

        try:
            active_commitment = get_core_facts(
                self.trunk_store
            )
        except Exception as exc:
            blocking_flags.append(
                f"v8_6_core_facts_status_read_failed:{exc}"
            )

        core_facts_text = (
            _v6_17_clean_text(
                getattr(active_commitment, "text", "")
            )
            if active_commitment is not None
            else ""
        )
        fact_count = len(
            [
                line
                for line in core_facts_text.splitlines()
                if line.strip().startswith("- ")
            ]
        )

        latest_result = getattr(
            self,
            "latest_v8_6_core_facts_result",
            {},
        ) or {}
        latest_extraction_succeeded = bool(
            latest_result.get("succeeded", False)
        )
        latest_commitment_id = _v6_17_clean_text(
            latest_result.get(
                "core_facts_commitment_id",
                "",
            )
        )
        active_commitment_id = (
            _v6_17_clean_text(
                getattr(
                    active_commitment,
                    "commitment_id",
                    "",
                )
            )
            if active_commitment is not None
            else ""
        )
        current_canopy_core_facts_ready = bool(
            latest_extraction_succeeded
            and latest_commitment_id
            and active_commitment_id
            and latest_commitment_id
            == active_commitment_id
        )

        return {
            "v8_6_core_facts_status_report": True,
            "production_mode_enabled": bool(
                self.production_mode_enabled
            ),
            "canopy_ready": canopy_ready,
            "canopy_node_count": (
                self.canopy_tree.node_count()
                if self.canopy_tree is not None
                else 0
            ),
            "writing_started": writing_started,
            "core_facts_present": (
                active_commitment is not None
            ),
            "latest_extraction_succeeded": (
                latest_extraction_succeeded
            ),
            "latest_extraction_commitment_id": (
                latest_commitment_id
            ),
            "core_facts_ready_for_current_canopy": (
                current_canopy_core_facts_ready
            ),
            "core_facts_commitment_id": (
                _v6_17_clean_text(
                    getattr(
                        active_commitment,
                        "commitment_id",
                        "",
                    )
                )
                if active_commitment is not None
                else ""
            ),
            "core_facts_text": core_facts_text,
            "core_facts_text_chars": len(
                core_facts_text
            ),
            "fact_count": fact_count,
            "embedding_present": bool(
                active_commitment is not None
                and getattr(
                    active_commitment,
                    "embedding",
                    None,
                )
                is not None
            ),
            "extraction_allowed": bool(
                canopy_ready
                and not writing_started
                and not blocking_flags
            ),
            "writing_allowed": bool(
                canopy_ready
            ),
            "v8_13_core_facts_optional_report": True,
            "v8_13_core_facts_authoritative": False,
            "v8_13_core_facts_blocks_writing": False,
            "v8_13_production_writing_gate": (
                "reasoning_anchor_plus_root_canon_"
                "prompt_validation"
            ),
            "blocking_flags": blocking_flags,
            "warning_flags": [],
        }

    def _run_v8_6_core_facts_provider_call(
        self,
        *,
        artifact_objective: str,
        config: Any,
    ) -> dict[str, Any]:
        local_trunk_store: TrunkStore | None = None
        objective_tree_before_hash = (
            self._v8_1_objective_tree_state_hash()
        )
        trunk_before_hash = ""

        try:
            local_trunk_store = TrunkStore(
                self.trunk_store.db_path
            )
            trunk_before_hash = (
                self._v8_1_trunk_state_hash_for_store(
                    local_trunk_store
                )
            )
            commitments = list(
                local_trunk_store.read_all()
            )
            prompt_result = (
                build_core_facts_extraction_prompt(
                    artifact_objective=(
                        artifact_objective
                    ),
                    commitments=commitments,
                )
            )

            if prompt_result.blocking_flags:
                return {
                    "v8_6_core_facts_extraction": True,
                    "succeeded": False,
                    "blocking_flags": list(
                        prompt_result.blocking_flags
                    ),
                    "warning_flags": list(
                        prompt_result.warning_flags
                    ),
                    "artifact_objective": (
                        _v6_17_clean_text(
                            artifact_objective
                        )
                    ),
                    "prompt_record": dict(
                        prompt_result.prompt_record
                    ),
                    "prompt_text_chars": len(
                        prompt_result.prompt_text
                    ),
                    "raw_text": "",
                    "parse_result": {},
                    "commit_result": {},
                    "reads_trunk_commitments": True,
                    "uses_similarity_search": False,
                    "writes_trunk_store": False,
                    "writes_objective_tree": False,
                    "objective_tree_unchanged": True,
                    "trunk_changed": False,
                }

            bridge_result = call_provider_bridge(
                prompt=prompt_result.prompt_text,
                config=config,
                context={
                    "v8_6_core_facts_extraction": True,
                    "v5_45_decision_point": (
                        "core_facts_extraction"
                    ),
                    "read_mode": (
                        "broad_active_reasoning"
                    ),
                    "uses_similarity_search": False,
                    "fixed_key_output": True,
                    "bounded_facts_list": True,
                },
                prompt_ref=(
                    "v8_6_core_facts_extraction_prompt"
                ),
                output_ref=(
                    "v8_6_core_facts_extraction_output"
                ),
            )
            bridge_blockers = (
                validate_provider_bridge_result(
                    bridge_result
                )
            )
            provider_result = getattr(
                bridge_result,
                "provider_result",
                None,
            )
            structured_payload = getattr(
                provider_result,
                "structured_payload",
                {},
            )
            truncation_check = (
                detect_prompt_truncation(
                    prompt_text=(
                        prompt_result.prompt_text
                    ),
                    structured_payload=(
                        structured_payload
                        if isinstance(
                            structured_payload,
                            dict,
                        )
                        else {}
                    ),
                )
            )
            raw_text = (
                _provider_result_text_for_seed(
                    provider_result
                )
                or _provider_result_text_for_seed(
                    bridge_result
                )
            )
            parse_result = (
                parse_core_facts_response(
                    raw_text
                )
            )
            blocking_flags: list[str] = []
            warning_flags: list[str] = list(
                getattr(
                    bridge_result,
                    "warning_flags",
                    [],
                )
                or []
            )
            warning_flags.extend(
                list(
                    prompt_result.warning_flags
                    or []
                )
            )
            warning_flags.extend(
                list(
                    parse_result.warning_flags
                    or []
                )
            )

            if bridge_blockers:
                blocking_flags.extend(
                    f"bridge_validation:{flag}"
                    for flag in bridge_blockers
                )

            if (
                getattr(
                    bridge_result,
                    "status",
                    "",
                )
                != CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS
            ):
                blocking_flags.append(
                    "provider_bridge_status:"
                    f"{getattr(bridge_result, 'status', 'unknown')}"
                )
                blocking_flags.extend(
                    list(
                        getattr(
                            bridge_result,
                            "blocking_flags",
                            [],
                        )
                        or []
                    )
                )

            if truncation_check.get(
                "truncation_suspected",
                False,
            ):
                blocking_flags.append(
                    "v8_12_core_facts_prompt_truncation_suspected"
                )

            if not parse_result.succeeded:
                blocking_flags.extend(
                    f"parse:{flag}"
                    for flag in list(
                        parse_result.blocking_flags
                        or []
                    )
                )

            commit_result = None

            if not blocking_flags:
                commit_result = (
                    write_core_facts_commitment(
                        trunk_store=(
                            local_trunk_store
                        ),
                        facts_text=(
                            parse_result.facts_text
                        ),
                        cycle=(
                            self.global_step_count
                        ),
                    )
                )

                if not commit_result.succeeded:
                    blocking_flags.extend(
                        f"commit:{flag}"
                        for flag in list(
                            commit_result.blocking_flags
                            or []
                        )
                    )

                warning_flags.extend(
                    list(
                        commit_result.warning_flags
                        or []
                    )
                )

            objective_tree_after_hash = (
                self._v8_1_objective_tree_state_hash()
            )
            trunk_after_hash = (
                self._v8_1_trunk_state_hash_for_store(
                    local_trunk_store
                )
            )
            objective_tree_unchanged = bool(
                objective_tree_before_hash
                == objective_tree_after_hash
            )
            trunk_changed = bool(
                trunk_before_hash
                != trunk_after_hash
            )

            if not objective_tree_unchanged:
                blocking_flags.append(
                    "v8_6_objective_tree_changed"
                )

            succeeded = not blocking_flags

            return {
                "v8_6_core_facts_extraction": True,
                "succeeded": succeeded,
                "blocking_flags": blocking_flags,
                "warning_flags": warning_flags,
                "artifact_objective": (
                    _v6_17_clean_text(
                        artifact_objective
                    )
                ),
                "prompt_record": dict(
                    prompt_result.prompt_record
                ),
                "prompt_text_chars": len(
                    prompt_result.prompt_text
                ),
                "v8_12_prompt_truncation_check": dict(
                    truncation_check
                ),
                "provider_bridge_result": (
                    bridge_result.to_dict()
                    if hasattr(
                        bridge_result,
                        "to_dict",
                    )
                    else {}
                ),
                "raw_text": raw_text,
                "parse_result": (
                    parse_result.to_dict()
                ),
                "commit_result": (
                    commit_result.to_dict()
                    if commit_result is not None
                    else {}
                ),
                "core_facts_commitment_id": (
                    commit_result.commitment_id
                    if commit_result is not None
                    else ""
                ),
                "core_facts_text": (
                    commit_result.facts_text
                    if commit_result is not None
                    else ""
                ),
                "fact_count": (
                    commit_result.fact_count
                    if commit_result is not None
                    else 0
                ),
                "superseded_commitment_ids": (
                    list(
                        commit_result
                        .superseded_commitment_ids
                    )
                    if commit_result is not None
                    else []
                ),
                "core_facts_embedding_generated": False,
                "retrieval_mode": (
                    "broad_active_reasoning_read"
                ),
                "standing_retrieval_mode": (
                    "fixed_node_key_exact_match"
                ),
                "reads_trunk_commitments": True,
                "uses_similarity_search": False,
                "writes_trunk_store": bool(
                    commit_result is not None
                    and commit_result.succeeded
                ),
                "writes_objective_tree": False,
                "objective_tree_unchanged": (
                    objective_tree_unchanged
                ),
                "trunk_changed": trunk_changed,
            }
        except Exception as exc:
            return {
                "v8_6_core_facts_extraction": True,
                "succeeded": False,
                "blocking_flags": [
                    "v8_6_core_facts_exception:"
                    f"{exc}"
                ],
                "warning_flags": [],
                "artifact_objective": (
                    _v6_17_clean_text(
                        artifact_objective
                    )
                ),
                "prompt_record": {},
                "raw_text": "",
                "parse_result": {},
                "commit_result": {},
                "reads_trunk_commitments": True,
                "uses_similarity_search": False,
                "writes_trunk_store": False,
                "writes_objective_tree": False,
                "objective_tree_unchanged": False,
                "trunk_changed": False,
            }
        finally:
            if local_trunk_store is not None:
                try:
                    local_trunk_store.close()
                except Exception:
                    pass

    def _start_v8_6_core_facts_worker(
        self,
    ) -> bool:
        if self.live_call_running:
            return True

        if not self._live_provider_enabled_for_runtime():
            return False

        run_kwargs = {
            "artifact_objective": (
                self._v8_1_artifact_objective_text()
            ),
            "config": (
                self._live_provider_runtime_config()
            ),
        }
        self.pending_v8_6_core_facts_context = dict(
            run_kwargs
        )

        self.live_step_thread = QThread(self)
        self.live_step_worker = (
            CrankshaftLiveStepWorker(
                run_callable=(
                    self._run_v8_6_core_facts_provider_call
                ),
                run_kwargs=run_kwargs,
            )
        )
        self.live_step_worker.moveToThread(
            self.live_step_thread
        )

        self.live_step_thread.started.connect(
            self.live_step_worker.run
        )
        self.live_step_worker.finished.connect(
            self._handle_v8_6_core_facts_finished
        )
        self.live_step_worker.failed.connect(
            self._handle_v8_6_core_facts_failed
        )
        self.live_step_worker.finished.connect(
            self.live_step_thread.quit
        )
        self.live_step_worker.failed.connect(
            self.live_step_thread.quit
        )
        self.live_step_thread.finished.connect(
            self.live_step_worker.deleteLater
        )
        self.live_step_thread.finished.connect(
            self.live_step_thread.deleteLater
        )
        self.live_step_thread.finished.connect(
            self._clear_live_step_worker_refs
        )

        self._set_live_call_running(True)
        self.status_bar.show_running(
            "V8.6 Core Facts extraction — "
            "waiting for qwen3."
        )
        self.live_step_thread.start()

        return True

    def handle_extract_core_facts_requested(
        self,
    ) -> None:
        status_report = (
            self._v8_6_core_facts_status_report()
        )

        if not self.production_mode_enabled:
            self.status_bar.show_blocked(
                "Core Facts extraction blocked — "
                "switch to production first."
            )
            return

        if self.canopy_tree.node_count() <= 0:
            self.status_bar.show_blocked(
                "Core Facts extraction blocked — "
                "run Sprout Structure Proposal first."
            )
            return

        if status_report.get(
            "writing_started",
            False,
        ):
            self.status_bar.show_blocked(
                "Core Facts extraction blocked — "
                "canopy writing has already begun."
            )
            return

        if status_report.get("blocking_flags"):
            self.status_bar.show_blocked(
                "Core Facts extraction blocked — "
                + ", ".join(
                    status_report.get(
                        "blocking_flags",
                        [],
                    )
                )
            )
            return

        if self.live_call_running:
            self.status_bar.show_running(
                "Core Facts extraction already running."
            )
            return

        if not self._live_provider_enabled_for_runtime():
            self.status_bar.show_blocked(
                "Core Facts extraction blocked — "
                "Live Provider is OFF."
            )
            return

        worker_started = (
            self._start_v8_6_core_facts_worker()
        )

        if not worker_started:
            self.status_bar.show_blocked(
                "Core Facts extraction blocked — "
                "worker did not start."
            )

    def _handle_v8_6_core_facts_finished(
        self,
        payload: Any,
    ) -> None:
        self._set_live_call_running(False)

        if not isinstance(payload, dict):
            payload = {
                "v8_6_core_facts_extraction": True,
                "succeeded": False,
                "blocking_flags": [
                    "v8_6_invalid_core_facts_payload"
                ],
                "warning_flags": [],
            }

        self.latest_v8_6_core_facts_result = dict(
            payload
        )
        self.v8_6_core_facts_results.append(
            dict(payload)
        )

        if not bool(
            payload.get("succeeded", False)
        ):
            blockers = list(
                payload.get(
                    "blocking_flags",
                    [],
                )
                or []
            )
            self.status_bar.show_blocked(
                "V8.6 Core Facts extraction "
                "blocked — "
                + ", ".join(
                    blockers
                    or [
                        "unknown_core_facts_failure"
                    ]
                )
            )
            return

        self.global_session_history.append(
            {
                "global_step": (
                    self.global_step_count
                ),
                "node_id": (
                    "__crankshaft_core_facts__"
                ),
                "node_label": "Core Facts",
                "step_type": (
                    "core_facts_extraction"
                ),
                "result_ref": (
                    "v8_6_core_facts_result"
                ),
                "stop_reason": (
                    "core_facts_extraction_complete"
                ),
                "v8_6_core_facts_extraction": True,
                "fact_count": payload.get(
                    "fact_count",
                    0,
                ),
                "core_facts_commitment_id": (
                    payload.get(
                        "core_facts_commitment_id",
                        "",
                    )
                ),
                "superseded_commitment_ids": (
                    list(
                        payload.get(
                            "superseded_commitment_ids",
                            [],
                        )
                        or []
                    )
                ),
                "uses_similarity_search": False,
                "writes_trunk_store": bool(
                    payload.get(
                        "writes_trunk_store",
                        False,
                    )
                ),
                "writes_objective_tree": False,
                "objective_tree_unchanged": (
                    bool(
                        payload.get(
                            "objective_tree_unchanged",
                            False,
                        )
                    )
                ),
            }
        )

        self.handle_refresh_requested(
            check_provider_status=False
        )

        superseded_count = len(
            list(
                payload.get(
                    "superseded_commitment_ids",
                    [],
                )
                or []
            )
        )
        supersession_text = (
            f"; superseded {superseded_count} "
            "prior record"
            if superseded_count == 1
            else (
                f"; superseded {superseded_count} "
                "prior records"
                if superseded_count > 1
                else ""
            )
        )

        self.status_bar.show_ready(
            "V8.6 optional Core Facts report extracted — "
            f"{payload.get('fact_count', 0)} facts"
            f"{supersession_text}. "
            "Production writing remains governed by the "
            "Reasoning Anchor and root canon."
        )

    def _handle_v8_6_core_facts_failed(
        self,
        message: str,
    ) -> None:
        self._set_live_call_running(False)
        self.status_bar.show_error(
            "V8.6 Core Facts extraction failed "
            f"before provider result: {message}"
        )

    def _v8_6_internal_identifier_leak_report(
        self,
    ) -> dict[str, Any]:
        flagged_sections: list[dict[str, Any]] = []
        all_matches: list[str] = []
        seen_matches: set[str] = set()

        for result in list(
            self.v8_3_canopy_writing_results or []
        ):
            if not isinstance(result, dict):
                continue

            matches = list(
                result.get(
                    "internal_identifier_matches",
                    [],
                )
                or []
            )

            if not matches:
                commit_result = (
                    result.get(
                        "commit_result",
                        {},
                    )
                    or {}
                )

                if isinstance(commit_result, dict):
                    matches = list(
                        commit_result.get(
                            "internal_identifier_matches",
                            [],
                        )
                        or []
                    )

            if not matches:
                continue

            normalized_matches = [
                str(match)
                for match in matches
                if str(match or "").strip()
            ]

            if not normalized_matches:
                continue

            for match in normalized_matches:
                if match in seen_matches:
                    continue

                seen_matches.add(match)
                all_matches.append(match)

            flagged_sections.append(
                {
                    "global_sequence_index": result.get(
                        "global_sequence_index",
                        -1,
                    ),
                    "canopy_node_id": result.get(
                        "canopy_node_id",
                        "",
                    ),
                    "canopy_node_label": result.get(
                        "canopy_node_label",
                        "",
                    ),
                    "core_facts_commitment_id": (
                        result.get(
                            "core_facts_commitment_id",
                            "",
                        )
                    ),
                    "commitment_id": (
                        (
                            result.get(
                                "commit_result",
                                {},
                            )
                            or {}
                        ).get(
                            "commitment_id",
                            "",
                        )
                        if isinstance(
                            result.get(
                                "commit_result",
                                {},
                            ),
                            dict,
                        )
                        else ""
                    ),
                    "matches": normalized_matches,
                }
            )

        return {
            "v8_6_internal_identifier_leak_report": True,
            "leak_detected": bool(flagged_sections),
            "flagged_section_count": len(
                flagged_sections
            ),
            "flagged_sections": flagged_sections,
            "unique_match_count": len(all_matches),
            "unique_matches": all_matches,
            "detection_only": True,
            "auto_edits_prose": False,
            "blocks_commitment_write": False,
        }

    def _run_v8_3_canopy_writing_provider_call(
        self,
        *,
        config: Any,
    ) -> dict[str, Any]:
        local_trunk_store: TrunkStore | None = None
        objective_tree_before_hash = self._v8_1_objective_tree_state_hash()
        trunk_before_hash = ""

        try:
            local_trunk_store = TrunkStore(self.trunk_store.db_path)
            trunk_before_hash = self._v8_1_trunk_state_hash_for_store(
                local_trunk_store
            )
            next_position = find_next_writable_canopy_position(
                canopy_tree=self.canopy_tree,
                trunk_store=local_trunk_store,
            )

            if next_position.complete:
                return {
                    "v8_3_canopy_writing_leaf": True,
                    "succeeded": False,
                    "complete": True,
                    "blocking_flags": ["v8_3_canopy_sequence_complete"],
                    "warning_flags": [],
                    "next_writable_position": next_position.to_dict(),
                    "writes_trunk_store": False,
                    "writes_objective_tree": False,
                    "objective_tree_unchanged": True,
                    "trunk_changed": False,
                }

            if not next_position.found or next_position.canopy_node is None:
                return {
                    "v8_3_canopy_writing_leaf": True,
                    "succeeded": False,
                    "complete": False,
                    "blocking_flags": list(
                        next_position.blocking_flags
                        or ["v8_3_no_next_writable_canopy_position"]
                    ),
                    "warning_flags": list(next_position.warning_flags),
                    "next_writable_position": next_position.to_dict(),
                    "writes_trunk_store": False,
                    "writes_objective_tree": False,
                    "objective_tree_unchanged": True,
                    "trunk_changed": False,
                }

            prompt_result = build_canopy_writing_prompt(
                canopy_node=next_position.canopy_node,
                global_sequence_index=next_position.global_sequence_index,
                total_units=next_position.total_units,
                trunk_store=local_trunk_store,
                embed_callable=embed_text,
                root_node_key=(
                    self._v6_18_reasoning_root_node_id()
                ),
            )

            if prompt_result.blocking_flags:
                return {
                    "v8_3_canopy_writing_leaf": True,
                    "succeeded": False,
                    "complete": False,
                    "blocking_flags": list(prompt_result.blocking_flags),
                    "warning_flags": list(prompt_result.warning_flags),
                    "next_writable_position": next_position.to_dict(),
                    "prompt_record": dict(prompt_result.prompt_record),
                    "prompt_text_chars": len(prompt_result.prompt_text),
                    "writes_trunk_store": False,
                    "writes_objective_tree": False,
                    "objective_tree_unchanged": True,
                    "trunk_changed": False,
                }

            bridge_result = call_provider_bridge(
                prompt=prompt_result.prompt_text,
                config=config,
                context={
                    "v8_3_canopy_writing_leaf": True,
                    "v5_45_decision_point": "canopy_writing_leaf",
                    "canopy_node_id": next_position.canopy_node.node_id,
                    "canopy_node_label": next_position.canopy_node.label,
                    "global_sequence_index": next_position.global_sequence_index,
                    "total_units": next_position.total_units,
                    "reasoning_anchor_commitment_id": (
                        prompt_result.prompt_record.get(
                            "v8_8_reasoning_anchor_commitment_id",
                            "",
                        )
                    ),
                    "root_node_key": (
                        prompt_result.prompt_record.get(
                            "v8_13_root_node_key",
                            "",
                        )
                    ),
                    "canon_fact_count": int(
                        prompt_result.prompt_record.get(
                            "v8_13_canon_fact_count",
                            0,
                        )
                        or 0
                    ),
                    "uses_reasoning_anchor_exact_lookup": True,
                    "uses_root_canon_exact_lookup": True,
                    "core_facts_authoritative": False,
                    "return_only_prose": True,
                },
                prompt_ref="v8_3_canopy_writing_prompt",
                output_ref="v8_3_canopy_writing_output",
            )
            bridge_blockers = validate_provider_bridge_result(bridge_result)
            provider_result = getattr(
                bridge_result,
                "provider_result",
                None,
            )
            structured_payload = getattr(
                provider_result,
                "structured_payload",
                {},
            )
            truncation_check = (
                detect_prompt_truncation(
                    prompt_text=(
                        prompt_result.prompt_text
                    ),
                    structured_payload=(
                        structured_payload
                        if isinstance(
                            structured_payload,
                            dict,
                        )
                        else {}
                    ),
                )
            )
            raw_text = (
                _provider_result_text_for_seed(
                    provider_result
                )
                or _provider_result_text_for_seed(
                    bridge_result
                )
            )
            parse_result = (
                parse_canopy_writing_response(
                    raw_text
                )
            )

            blocking_flags: list[str] = []
            warning_flags: list[str] = list(
                getattr(bridge_result, "warning_flags", []) or []
            )
            warning_flags.extend(list(prompt_result.warning_flags))
            warning_flags.extend(list(parse_result.warning_flags))

            if truncation_check.get(
                "truncation_suspected",
                False,
            ):
                warning_flags.append(
                    "v8_12_writing_prompt_truncation_suspected:"
                    f"{truncation_check.get('prompt_eval_count')}/"
                    f"{truncation_check.get('estimated_tokens')}"
                )

            if bridge_blockers:
                blocking_flags.extend(
                    f"bridge_validation:{flag}"
                    for flag in bridge_blockers
                )

            if (
                getattr(bridge_result, "status", "")
                != CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS
            ):
                blocking_flags.append(
                    f"provider_bridge_status:"
                    f"{getattr(bridge_result, 'status', 'unknown')}"
                )
                blocking_flags.extend(
                    list(getattr(bridge_result, "blocking_flags", []) or [])
                )

            if not parse_result.succeeded:
                blocking_flags.extend(
                    f"parse:{flag}"
                    for flag in list(parse_result.blocking_flags or [])
                )

            commit_result = None

            if not blocking_flags:
                commit_result = write_canopy_prose_commitment(
                    trunk_store=local_trunk_store,
                    canopy_tree=self.canopy_tree,
                    canopy_node=next_position.canopy_node,
                    global_sequence_index=next_position.global_sequence_index,
                    prose_text=parse_result.prose_text,
                    cycle=self.global_step_count,
                    embed_callable=embed_text,
                )

                if not commit_result.succeeded:
                    blocking_flags.extend(
                        f"commit:{flag}"
                        for flag in list(commit_result.blocking_flags or [])
                    )

                warning_flags.extend(list(commit_result.warning_flags or []))

            objective_tree_after_hash = self._v8_1_objective_tree_state_hash()
            trunk_after_hash = self._v8_1_trunk_state_hash_for_store(
                local_trunk_store
            )
            objective_tree_unchanged = (
                objective_tree_before_hash == objective_tree_after_hash
            )
            trunk_changed = trunk_before_hash != trunk_after_hash

            if not objective_tree_unchanged:
                blocking_flags.append("v8_3_objective_tree_changed")

            succeeded = not blocking_flags

            return {
                "v8_3_canopy_writing_leaf": True,
                "succeeded": succeeded,
                "complete": False,
                "blocking_flags": blocking_flags,
                "warning_flags": warning_flags,
                "next_writable_position": next_position.to_dict(),
                "prompt_record": dict(prompt_result.prompt_record),
                "prompt_text_chars": len(prompt_result.prompt_text),
                "v8_12_prompt_truncation_check": dict(
                    truncation_check
                ),
                "provider_bridge_result": (
                    bridge_result.to_dict()
                    if hasattr(bridge_result, "to_dict")
                    else {}
                ),
                "raw_text": raw_text,
                "parse_result": parse_result.to_dict(),
                "commit_result": (
                    commit_result.to_dict()
                    if commit_result is not None
                    else {}
                ),
                "canopy_node_id": next_position.canopy_node.node_id,
                "canopy_node_label": next_position.canopy_node.label,
                "global_sequence_index": next_position.global_sequence_index,
                "total_units": next_position.total_units,
                "text_chars": len(parse_result.prose_text),
                "reasoning_anchor_present": bool(
                    prompt_result.prompt_record.get(
                        "v8_8_reasoning_anchor_present",
                        False,
                    )
                ),
                "reasoning_anchor_commitment_id": (
                    prompt_result.prompt_record.get(
                        "v8_8_reasoning_anchor_commitment_id",
                        "",
                    )
                ),
                "reasoning_anchor_text_chars": int(
                    prompt_result.prompt_record.get(
                        "v8_8_reasoning_anchor_text_chars",
                        0,
                    )
                    or 0
                ),
                "root_node_key": (
                    prompt_result.prompt_record.get(
                        "v8_13_root_node_key",
                        "",
                    )
                ),
                "canon_fact_count": int(
                    prompt_result.prompt_record.get(
                        "v8_13_canon_fact_count",
                        0,
                    )
                    or 0
                ),
                "canon_fact_commitment_ids": list(
                    prompt_result.prompt_record.get(
                        "v8_13_canon_fact_commitment_ids",
                        [],
                    )
                    or []
                ),
                "canon_fact_text_chars": int(
                    prompt_result.prompt_record.get(
                        "v8_13_canon_fact_text_chars",
                        0,
                    )
                    or 0
                ),
                "canon_retrieval_mode": (
                    prompt_result.prompt_record.get(
                        "v8_13_canon_retrieval_mode",
                        "",
                    )
                ),
                "real_commitment_ids_model_visible": bool(
                    prompt_result.prompt_record.get(
                        "v8_13_real_commitment_ids_model_visible",
                        False,
                    )
                ),

                # Retained as legacy diagnostic fields only.
                "core_facts_present": False,
                "core_facts_commitment_id": "",
                "core_facts_text_chars": 0,
                "core_facts_authoritative": False,
                "core_facts_blocks_writing": False,
                "immediate_prior_present": bool(
                    prompt_result.prompt_record.get(
                        "immediate_prior_present",
                        False,
                    )
                ),
                "immediate_prior_commitment_id": (
                    prompt_result.prompt_record.get(
                        "immediate_prior_commitment_id",
                        "",
                    )
                ),
                "internal_identifier_leak_detected": bool(
                    commit_result is not None
                    and commit_result.internal_identifier_leak_detected
                ),
                "internal_identifier_matches": (
                    list(
                        commit_result.internal_identifier_matches
                    )
                    if commit_result is not None
                    else []
                ),
                "writes_trunk_store": bool(
                    commit_result is not None
                    and commit_result.succeeded
                ),
                "writes_objective_tree": False,
                "objective_tree_unchanged": objective_tree_unchanged,
                "trunk_changed": trunk_changed,
            }
        except Exception as exc:
            return {
                "v8_3_canopy_writing_leaf": True,
                "succeeded": False,
                "complete": False,
                "blocking_flags": [f"v8_3_canopy_writing_exception:{exc}"],
                "warning_flags": [],
                "writes_trunk_store": False,
                "writes_objective_tree": False,
                "objective_tree_unchanged": False,
                "trunk_changed": False,
            }
        finally:
            if local_trunk_store is not None:
                try:
                    local_trunk_store.close()
                except Exception:
                    pass

    def _start_v8_3_canopy_writing_worker(self) -> bool:
        if self.live_call_running:
            return True

        if not self._live_provider_enabled_for_runtime():
            return False

        run_kwargs = {
            "config": self._live_provider_runtime_config(),
        }
        self.pending_v8_3_canopy_writing_context = dict(run_kwargs)

        self.live_step_thread = QThread(self)
        self.live_step_worker = CrankshaftLiveStepWorker(
            run_callable=self._run_v8_3_canopy_writing_provider_call,
            run_kwargs=run_kwargs,
        )
        self.live_step_worker.moveToThread(self.live_step_thread)

        self.live_step_thread.started.connect(self.live_step_worker.run)
        self.live_step_worker.finished.connect(
            self._handle_v8_3_canopy_writing_finished
        )
        self.live_step_worker.failed.connect(
            self._handle_v8_3_canopy_writing_failed
        )
        self.live_step_worker.finished.connect(self.live_step_thread.quit)
        self.live_step_worker.failed.connect(self.live_step_thread.quit)
        self.live_step_thread.finished.connect(self.live_step_worker.deleteLater)
        self.live_step_thread.finished.connect(self.live_step_thread.deleteLater)
        self.live_step_thread.finished.connect(self._clear_live_step_worker_refs)

        self._set_live_call_running(True)
        self.status_bar.show_running(
            "V8.3 canopy writing leaf — waiting for qwen3."
        )
        self.live_step_thread.start()

        return True

    def handle_write_next_canopy_section_requested(self) -> None:
        if not self.production_mode_enabled:
            self.status_bar.show_blocked(
                "Canopy writing blocked — "
                "switch to production first."
            )
            return

        if self.canopy_tree.node_count() <= 0:
            self.status_bar.show_blocked(
                "Canopy writing blocked — "
                "run Sprout Structure Proposal first."
            )
            return

        if self.live_call_running:
            self.status_bar.show_running(
                "A live provider action is already running."
            )
            return

        if not self._live_provider_enabled_for_runtime():
            self.status_bar.show_blocked(
                "Canopy writing blocked — "
                "Live Provider is OFF."
            )
            return

        worker_started = (
            self._start_v8_3_canopy_writing_worker()
        )

        if not worker_started:
            self.status_bar.show_blocked(
                "Canopy writing blocked — "
                "worker did not start."
            )

    def _handle_v8_3_canopy_writing_finished(
        self,
        payload: Any,
    ) -> None:
        self._set_live_call_running(False)

        if not isinstance(payload, dict):
            payload = {
                "v8_3_canopy_writing_leaf": True,
                "succeeded": False,
                "blocking_flags": [
                    "v8_3_invalid_canopy_writing_payload"
                ],
                "warning_flags": [],
            }

        self.latest_v8_3_canopy_writing_result = dict(
            payload
        )
        self.v8_3_canopy_writing_results.append(
            dict(payload)
        )

        if not bool(
            payload.get("succeeded", False)
        ):
            blockers = list(
                payload.get(
                    "blocking_flags",
                    [],
                )
                or []
            )
            self.status_bar.show_blocked(
                "V8.3 canopy writing blocked — "
                + ", ".join(
                    blockers
                    or [
                        "unknown_canopy_writing_failure"
                    ]
                )
            )
            return

        identifier_matches = list(
            payload.get(
                "internal_identifier_matches",
                [],
            )
            or []
        )
        identifier_leak_detected = bool(
            payload.get(
                "internal_identifier_leak_detected",
                False,
            )
            or identifier_matches
        )

        self.global_session_history.append(
            {
                "global_step": (
                    self.global_step_count
                ),
                "node_id": payload.get(
                    "canopy_node_id",
                    "v8_3_canopy",
                ),
                "node_label": payload.get(
                    "canopy_node_label",
                    "Canopy",
                ),
                "step_type": (
                    "canopy_writing_leaf"
                ),
                "result_ref": (
                    "v8_3_canopy_writing_leaf_result"
                ),
                "stop_reason": (
                    "canopy_writing_leaf_complete"
                ),
                "v8_3_canopy_writing_leaf": True,
                "global_sequence_index": (
                    payload.get(
                        "global_sequence_index",
                        -1,
                    )
                ),
                "text_chars": payload.get(
                    "text_chars",
                    0,
                ),
                "core_facts_present": bool(
                    payload.get(
                        "core_facts_present",
                        False,
                    )
                ),
                "core_facts_commitment_id": (
                    payload.get(
                        "core_facts_commitment_id",
                        "",
                    )
                ),
                "immediate_prior_present": bool(
                    payload.get(
                        "immediate_prior_present",
                        False,
                    )
                ),
                "immediate_prior_commitment_id": (
                    payload.get(
                        "immediate_prior_commitment_id",
                        "",
                    )
                ),
                "internal_identifier_leak_detected": (
                    identifier_leak_detected
                ),
                "internal_identifier_matches": (
                    identifier_matches
                ),
                "writes_trunk_store": bool(
                    payload.get(
                        "writes_trunk_store",
                        False,
                    )
                ),
                "writes_objective_tree": False,
                "objective_tree_unchanged": bool(
                    payload.get(
                        "objective_tree_unchanged",
                        False,
                    )
                ),
            }
        )

        self.handle_refresh_requested(
            check_provider_status=False
        )

        leakage_text = (
            " Internal identifier leakage was "
            "detected and recorded."
            if identifier_leak_detected
            else ""
        )

        self.status_bar.show_ready(
            "V8.3 canopy section written — "
            f"position "
            f"{payload.get('global_sequence_index', '?')} "
            f"({payload.get('text_chars', 0)} chars)."
            f"{leakage_text}"
        )

    def _handle_v8_3_canopy_writing_failed(self, message: str) -> None:
        self._set_live_call_running(False)
        self.status_bar.show_error(
            f"V8.3 canopy writing failed before provider result: {message}"
        )

    def _v8_4_canopy_completion_report(self) -> dict[str, Any]:
        if not self.production_mode_enabled:
            return {
                "v8_4_canopy_completion_report": True,
                "complete": False,
                "available": False,
                "reason": "production_mode_not_enabled",
                "blocking_flags": [],
                "warning_flags": [],
            }

        if (
            self.canopy_tree is None
            or self.canopy_tree.node_count() <= 0
        ):
            return {
                "v8_4_canopy_completion_report": True,
                "complete": False,
                "available": False,
                "reason": "canopy_tree_not_ready",
                "blocking_flags": [],
                "warning_flags": [],
            }

        try:
            next_position = find_next_writable_canopy_position(
                canopy_tree=self.canopy_tree,
                trunk_store=self.trunk_store,
            )
        except Exception as exc:
            return {
                "v8_4_canopy_completion_report": True,
                "complete": False,
                "available": False,
                "reason": "completion_check_failed",
                "blocking_flags": [
                    f"v8_4_completion_check_failed:{exc}"
                ],
                "warning_flags": [],
            }

        return {
            "v8_4_canopy_completion_report": True,
            "complete": bool(next_position.complete),
            "available": True,
            "reason": (
                "all_canopy_leaves_written"
                if next_position.complete
                else "unwritten_canopy_leaves_remain"
            ),
            "next_writable_position": next_position.to_dict(),
            "blocking_flags": list(next_position.blocking_flags),
            "warning_flags": list(next_position.warning_flags),
        }

    def _sync_v8_4_canopy_action_states(self) -> None:
        extract_action = getattr(
            self,
            "extract_core_facts_action",
            None,
        )
        write_next_action = getattr(
            self,
            "write_next_canopy_section_action",
            None,
        )
        write_all_action = getattr(
            self,
            "write_all_remaining_canopy_sections_action",
            None,
        )
        export_action = getattr(
            self,
            "export_assembled_artifact_action",
            None,
        )

        if (
            extract_action is None
            and write_next_action is None
            and write_all_action is None
            and export_action is None
        ):
            return

        busy = bool(self.live_call_running)
        core_facts_status = (
            self._v8_6_core_facts_status_report()
        )
        canopy_ready = bool(
            core_facts_status.get(
                "canopy_ready",
                False,
            )
        )
        extraction_allowed = bool(
            core_facts_status.get(
                "extraction_allowed",
                False,
            )
        )

        completion_report = (
            self._v8_4_canopy_completion_report()
        )
        complete = bool(
            completion_report.get(
                "complete",
                False,
            )
        )

        # Core Facts remains an optional report that may
        # only be generated before writing begins.
        if extract_action is not None:
            extract_action.setEnabled(
                extraction_allowed
                and not busy
            )

        # V8.13:
        # Writing readiness depends on the canopy existing.
        # Reasoning Anchor and root-canon validity are checked
        # by the production prompt builder itself.
        if write_next_action is not None:
            write_next_action.setEnabled(
                canopy_ready
                and not busy
                and not complete
            )

        if write_all_action is not None:
            write_all_action.setEnabled(
                canopy_ready
                and not busy
                and not complete
            )

        if export_action is not None:
            export_action.setEnabled(
                canopy_ready
                and not busy
                and complete
            )

    def _run_v8_4_write_all_remaining_sections_provider_call(
        self,
        *,
        config: Any,
        progress_callback: Any = None,
    ) -> dict[str, Any]:
        local_trunk_store: TrunkStore | None = None
        objective_tree_before_hash = (
            self._v8_1_objective_tree_state_hash()
        )
        trunk_before_hash = ""

        try:
            local_trunk_store = TrunkStore(
                self.trunk_store.db_path
            )
            trunk_before_hash = (
                self._v8_1_trunk_state_hash_for_store(
                    local_trunk_store
                )
            )
            result = write_all_remaining_canopy_sections(
                canopy_tree=self.canopy_tree,
                trunk_store=local_trunk_store,
                write_next_callable=(
                    lambda: (
                        self._run_v8_3_canopy_writing_provider_call(
                            config=config,
                        )
                    )
                ),
                progress_callback=progress_callback,
            )

            objective_tree_after_hash = (
                self._v8_1_objective_tree_state_hash()
            )
            trunk_after_hash = (
                self._v8_1_trunk_state_hash_for_store(
                    local_trunk_store
                )
            )
            objective_tree_unchanged = (
                objective_tree_before_hash
                == objective_tree_after_hash
            )
            trunk_changed = (
                trunk_before_hash
                != trunk_after_hash
            )
            blocking_flags = list(
                result.get("blocking_flags", []) or []
            )

            if not objective_tree_unchanged:
                blocking_flags.append(
                    "v8_4_objective_tree_changed"
                )
                result["completed"] = False

            result.update(
                {
                    "v8_4_write_all_remaining_sections": True,
                    "blocking_flags": blocking_flags,
                    "writes_trunk_store": bool(
                        result.get("written_count", 0)
                    ),
                    "writes_objective_tree": False,
                    "objective_tree_unchanged": (
                        objective_tree_unchanged
                    ),
                    "trunk_changed": trunk_changed,
                    "objective_tree_before_hash": (
                        objective_tree_before_hash
                    ),
                    "objective_tree_after_hash": (
                        objective_tree_after_hash
                    ),
                    "trunk_before_hash": trunk_before_hash,
                    "trunk_after_hash": trunk_after_hash,
                }
            )
            return result
        except Exception as exc:
            return {
                "v8_4_write_all_remaining_sections": True,
                "v8_4_sequential_canopy_completion": True,
                "completed": False,
                "written": [],
                "written_count": 0,
                "failed_at": None,
                "reason": [
                    f"v8_4_write_all_exception:{exc}"
                ],
                "blocking_flags": [
                    f"v8_4_write_all_exception:{exc}"
                ],
                "warning_flags": [],
                "writes_trunk_store": False,
                "writes_objective_tree": False,
                "objective_tree_unchanged": False,
                "trunk_changed": False,
            }
        finally:
            if local_trunk_store is not None:
                try:
                    local_trunk_store.close()
                except Exception:
                    pass

    def _start_v8_4_write_all_remaining_sections_worker(
        self,
    ) -> bool:
        if self.live_call_running:
            return True

        if not self._live_provider_enabled_for_runtime():
            return False

        run_kwargs = {
            "config": self._live_provider_runtime_config(),
        }
        self.pending_v8_4_write_all_context = dict(
            run_kwargs
        )

        self.live_step_thread = QThread(self)
        self.live_step_worker = (
            CrankshaftCanopyWriteAllWorker(
                run_callable=(
                    self._run_v8_4_write_all_remaining_sections_provider_call
                ),
                run_kwargs=run_kwargs,
            )
        )
        self.live_step_worker.moveToThread(
            self.live_step_thread
        )

        self.live_step_thread.started.connect(
            self.live_step_worker.run
        )
        self.live_step_worker.progress.connect(
            self._handle_v8_4_write_all_progress
        )
        self.live_step_worker.finished.connect(
            self._handle_v8_4_write_all_finished
        )
        self.live_step_worker.failed.connect(
            self._handle_v8_4_write_all_failed
        )
        self.live_step_worker.finished.connect(
            self.live_step_thread.quit
        )
        self.live_step_worker.failed.connect(
            self.live_step_thread.quit
        )
        self.live_step_thread.finished.connect(
            self.live_step_worker.deleteLater
        )
        self.live_step_thread.finished.connect(
            self.live_step_thread.deleteLater
        )
        self.live_step_thread.finished.connect(
            self._clear_live_step_worker_refs
        )

        self._set_live_call_running(True)
        self._sync_v8_4_canopy_action_states()
        self.status_bar.show_running(
            "V8.4 writing all remaining canopy sections — "
            "waiting for qwen3."
        )
        self.live_step_thread.start()

        return True

    def handle_write_all_remaining_canopy_sections_requested(
        self,
    ) -> None:
        if not self.production_mode_enabled:
            self.status_bar.show_blocked(
                "Write-all blocked — "
                "switch to production first."
            )
            return

        if self.canopy_tree.node_count() <= 0:
            self.status_bar.show_blocked(
                "Write-all blocked — "
                "run Sprout Structure Proposal first."
            )
            return

        if self.live_call_running:
            self.status_bar.show_running(
                "A live provider action is already running."
            )
            return

        if not self._live_provider_enabled_for_runtime():
            self.status_bar.show_blocked(
                "Write-all blocked — "
                "Live Provider is OFF."
            )
            return

        completion_report = (
            self._v8_4_canopy_completion_report()
        )

        if completion_report.get("complete"):
            self._sync_v8_4_canopy_action_states()
            self.status_bar.show_ready(
                "Canopy is already complete — "
                "Export Assembled Artifact is ready."
            )
            return

        worker_started = (
            self._start_v8_4_write_all_remaining_sections_worker()
        )

        if not worker_started:
            self.status_bar.show_blocked(
                "Write-all blocked — "
                "worker did not start."
            )

    def _handle_v8_4_write_all_progress(
        self,
        payload: Any,
    ) -> None:
        if not isinstance(payload, dict):
            self.status_bar.show_error(
                "V8.4 write-all emitted an invalid "
                "progress payload."
            )
            return

        self.latest_v8_3_canopy_writing_result = dict(
            payload
        )
        self.v8_3_canopy_writing_results.append(
            dict(payload)
        )

        self.global_session_history.append(
            {
                "global_step": self.global_step_count,
                "node_id": payload.get(
                    "canopy_node_id",
                    "v8_4_canopy",
                ),
                "node_label": payload.get(
                    "canopy_node_label",
                    "Canopy",
                ),
                "step_type": "canopy_writing_leaf",
                "result_ref": (
                    "v8_3_canopy_writing_leaf_result"
                ),
                "stop_reason": (
                    "canopy_writing_leaf_complete"
                ),
                "v8_3_canopy_writing_leaf": True,
                "v8_4_write_all_progress": True,
                "global_sequence_index": payload.get(
                    "global_sequence_index",
                    -1,
                ),
                "text_chars": payload.get(
                    "text_chars",
                    0,
                ),
                "core_facts_present": bool(
                    payload.get(
                        "core_facts_present",
                        False,
                    )
                ),
                "core_facts_commitment_id": (
                    payload.get(
                        "core_facts_commitment_id",
                        "",
                    )
                ),
                "immediate_prior_present": bool(
                    payload.get(
                        "immediate_prior_present",
                        False,
                    )
                ),
                "immediate_prior_commitment_id": (
                    payload.get(
                        "immediate_prior_commitment_id",
                        "",
                    )
                ),
                "internal_identifier_leak_detected": bool(
                    payload.get(
                        "internal_identifier_leak_detected",
                        False,
                    )
                ),
                "internal_identifier_matches": list(
                    payload.get(
                        "internal_identifier_matches",
                        [],
                    )
                    or []
                ),
                "writes_trunk_store": bool(
                    payload.get(
                        "writes_trunk_store",
                        False,
                    )
                ),
                "writes_objective_tree": False,
                "objective_tree_unchanged": bool(
                    payload.get(
                        "objective_tree_unchanged",
                        False,
                    )
                ),
            }
        )

        self.handle_refresh_requested(
            check_provider_status=False
        )

        position = int(
            payload.get("global_sequence_index", -1)
        ) + 1
        total_units = int(
            payload.get("total_units", 0) or 0
        )
        self.status_bar.show_running(
            "V8.4 canopy progress — "
            f"written {position}/{total_units}; continuing."
        )

    def _handle_v8_4_write_all_finished(
        self,
        payload: Any,
    ) -> None:
        self._set_live_call_running(False)

        if not isinstance(payload, dict):
            payload = {
                "v8_4_write_all_remaining_sections": True,
                "completed": False,
                "written": [],
                "written_count": 0,
                "blocking_flags": [
                    "v8_4_invalid_write_all_payload"
                ],
                "warning_flags": [],
            }

        self.latest_v8_4_write_all_result = dict(
            payload
        )
        self.v8_4_write_all_results.append(
            dict(payload)
        )

        self.global_session_history.append(
            {
                "global_step": self.global_step_count,
                "node_id": "v8_4_canopy",
                "node_label": "Canopy",
                "step_type": (
                    "write_all_remaining_canopy_sections"
                ),
                "result_ref": (
                    "v8_4_write_all_remaining_sections_result"
                ),
                "stop_reason": (
                    "canopy_write_all_complete"
                    if payload.get("completed")
                    else "canopy_write_all_stopped_on_failure"
                ),
                "v8_4_write_all_remaining_sections": True,
                "completed": bool(
                    payload.get("completed", False)
                ),
                "written_count": int(
                    payload.get("written_count", 0) or 0
                ),
                "writes_trunk_store": bool(
                    payload.get(
                        "writes_trunk_store",
                        False,
                    )
                ),
                "writes_objective_tree": False,
                "objective_tree_unchanged": bool(
                    payload.get(
                        "objective_tree_unchanged",
                        False,
                    )
                ),
            }
        )

        self.handle_refresh_requested(
            check_provider_status=False
        )

        if not bool(payload.get("completed", False)):
            blockers = list(
                payload.get("blocking_flags", []) or []
            )
            failed_at = (
                payload.get("failed_at", {}) or {}
            )
            failed_index = failed_at.get(
                "global_sequence_index",
                "?",
            )
            self.status_bar.show_blocked(
                "V8.4 write-all stopped at position "
                f"{failed_index} — "
                + ", ".join(
                    blockers
                    or ["unknown_write_all_failure"]
                )
            )
            return

        self.status_bar.show_ready(
            "V8.4 canopy complete — "
            f"{payload.get('written_count', 0)} "
            "remaining sections written; "
            "Export Assembled Artifact is ready."
        )

    def _handle_v8_4_write_all_failed(
        self,
        message: str,
    ) -> None:
        self._set_live_call_running(False)
        self._sync_v8_4_canopy_action_states()
        self.status_bar.show_error(
            "V8.4 write-all failed before a result "
            f"was returned: {message}"
        )

    def _v8_4_default_artifact_export_path(
        self,
    ) -> Path:
        objective_text = (
            self._v8_1_artifact_objective_text()
        )
        objective_label = objective_text.split(
            ":",
            1,
        )[0].strip()
        safe_name = "_".join(
            part
            for part in "".join(
                character.lower()
                if character.isalnum()
                else "_"
                for character in objective_label
            ).split("_")
            if part
        )

        if not safe_name:
            safe_name = "canopy_artifact"

        return (
            Path("assembled_artifacts")
            / f"{safe_name}_assembled.md"
        )

    def handle_export_assembled_artifact_requested(
        self,
    ) -> None:
        completion_report = (
            self._v8_4_canopy_completion_report()
        )

        if not bool(
            completion_report.get("complete", False)
        ):
            self._sync_v8_4_canopy_action_states()
            self.status_bar.show_blocked(
                "Artifact export blocked — "
                "every canopy leaf must be written first."
            )
            return

        before_snapshot = self._v8_1_state_snapshot()
        raw_artifact_text = ""
        artifact_text = ""
        stripped_matches: list[str] = []
        strip_records: list[dict[str, Any]] = []

        try:
            raw_artifact_text = assemble_canopy_artifact(
                self.trunk_store,
                self.canopy_tree,
            )
            (
                artifact_text,
                stripped_matches,
            ) = strip_internal_identifiers_for_export(
                raw_artifact_text
            )
            strip_records = [
                {
                    "matched_text": matched_text,
                    "occurrence_count": (
                        raw_artifact_text.count(
                            matched_text
                        )
                    ),
                    "source": (
                        "assembled_artifact_export_copy"
                    ),
                    "removed": True,
                }
                for matched_text in stripped_matches
            ]

            output_path = (
                self._v8_4_default_artifact_export_path()
            )
            output_path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )
            output_path.write_text(
                artifact_text,
                encoding="utf-8",
            )
        except IncompleteCanopyError as exc:
            self._sync_v8_4_canopy_action_states()
            self.status_bar.show_blocked(
                f"Artifact export blocked — {exc}"
            )
            return
        except OSError as exc:
            self.status_bar.show_error(
                "Artifact export failed while writing "
                f"the file: {exc}"
            )
            return
        except Exception as exc:
            self.status_bar.show_error(
                f"Artifact export failed: {exc}"
            )
            return

        after_snapshot = self._v8_1_state_snapshot()
        objective_tree_unchanged = (
            before_snapshot.get("objective_tree_hash")
            == after_snapshot.get("objective_tree_hash")
        )
        trunk_unchanged = (
            before_snapshot.get("trunk_hash")
            == after_snapshot.get("trunk_hash")
        )
        section_count = len(
            flatten_canopy_sequence(self.canopy_tree)
        )
        warning_flags = [
            (
                "v8_9_export_internal_identifier_stripped:"
                f"{matched_text}"
            )
            for matched_text in stripped_matches
        ]

        result = {
            "v8_4_deterministic_assembly": True,
            "v8_4_export_assembled_artifact": True,
            "exported": True,
            "output_path": str(output_path),
            "artifact_chars": len(artifact_text),
            "section_count": section_count,
            "artifact_sha256": hashlib.sha256(
                artifact_text.encode("utf-8")
            ).hexdigest(),
            "v8_9_export_identifier_stripping": True,
            "v8_9_export_copy_cleaned": bool(
                stripped_matches
            ),
            "v8_9_internal_identifiers_detected": bool(
                stripped_matches
            ),
            "v8_9_internal_identifiers_removed": bool(
                stripped_matches
            ),
            "v8_9_internal_identifier_match_count": len(
                stripped_matches
            ),
            "v8_9_internal_identifier_matches": list(
                stripped_matches
            ),
            "v8_9_internal_identifier_strip_records": list(
                strip_records
            ),
            "v8_9_pre_export_assembly_chars": len(
                raw_artifact_text
            ),
            "v8_9_export_copy_chars": len(
                artifact_text
            ),
            "v8_9_pre_export_assembly_sha256": (
                hashlib.sha256(
                    raw_artifact_text.encode("utf-8")
                ).hexdigest()
            ),
            "v8_9_export_copy_sha256": hashlib.sha256(
                artifact_text.encode("utf-8")
            ).hexdigest(),
            "v8_9_stripping_scope": (
                "v8_6_narrow_internal_identifier_patterns"
            ),
            "v8_9_stored_commitments_edited": False,
            "provider_calls": 0,
            "embedding_calls": 0,
            "writes_trunk_store": False,
            "writes_objective_tree": False,
            "objective_tree_unchanged": (
                objective_tree_unchanged
            ),
            "trunk_unchanged": trunk_unchanged,
            "blocking_flags": [],
            "warning_flags": warning_flags,
        }
        self.latest_v8_4_assembly_result = result
        self.latest_v8_4_assembled_artifact_path = str(
            output_path
        )

        self.global_session_history.append(
            {
                "global_step": self.global_step_count,
                "node_id": "v8_4_canopy",
                "node_label": "Canopy",
                "step_type": "assemble_canopy_artifact",
                "result_ref": (
                    "v8_4_deterministic_assembly_result"
                ),
                "stop_reason": (
                    "assembled_artifact_exported"
                ),
                "v8_4_deterministic_assembly": True,
                "v8_9_export_identifier_stripping": True,
                "output_path": str(output_path),
                "section_count": section_count,
                "artifact_chars": len(artifact_text),
                "v8_9_pre_export_assembly_chars": len(
                    raw_artifact_text
                ),
                "v8_9_internal_identifier_match_count": (
                    len(stripped_matches)
                ),
                "v8_9_internal_identifier_matches": list(
                    stripped_matches
                ),
                "v8_9_internal_identifier_strip_records": list(
                    strip_records
                ),
                "v8_9_internal_identifiers_removed": bool(
                    stripped_matches
                ),
                "v8_9_stored_commitments_edited": False,
                "writes_trunk_store": False,
                "writes_objective_tree": False,
                "objective_tree_unchanged": (
                    objective_tree_unchanged
                ),
                "trunk_unchanged": trunk_unchanged,
                "warning_flags": warning_flags,
            }
        )

        self._sync_v8_4_canopy_action_states()

        strip_message = ""

        if stripped_matches:
            strip_message = (
                "; stripped "
                f"{len(stripped_matches)} "
                "internal identifier pattern(s)"
            )

        self.status_bar.show_ready(
            "V8.9 assembled artifact exported — "
            f"{output_path} ({section_count} sections, "
            f"{len(artifact_text)} chars"
            f"{strip_message})."
        )

    def _v8_8_reasoning_anchor_status_report(
        self,
    ) -> dict[str, Any]:
        """
        V8.8 corpse-visible Reasoning Anchor report.

        Includes the active anchor content once and summarizes every recorded
        Seed WEIGH and reasoning-leaf prompt reference. This is visibility
        only and does not alter routing, reasoning, or trunk state.
        """
        anchor_packet = (
            self._v8_8_reasoning_anchor_packet()
        )
        decision_records = [
            dict(record)
            for record in list(
                self.v8_8_reasoning_anchor_decision_records
                or []
            )
            if isinstance(record, dict)
        ]

        seed_weigh_records = [
            record
            for record in decision_records
            if (
                _v6_17_clean_text(
                    record.get(
                        "decision_point_type",
                        "",
                    )
                )
                == "seed_weigh"
            )
        ]
        leaf_execution_records = [
            record
            for record in decision_records
            if (
                _v6_17_clean_text(
                    record.get(
                        "decision_point_type",
                        "",
                    )
                )
                == "leaf_execution"
            )
        ]
        referenced_records = [
            record
            for record in decision_records
            if bool(
                record.get(
                    "anchor_present",
                    False,
                )
            )
        ]
        missing_records = [
            record
            for record in decision_records
            if not bool(
                record.get(
                    "anchor_present",
                    False,
                )
            )
        ]

        active_anchor_text = _v6_17_clean_text(
            anchor_packet.get(
                "anchor_text",
                "",
            )
        )

        return {
            "v8_8_reasoning_anchor_status_report": True,
            "anchor_available": bool(
                anchor_packet.get(
                    "available",
                    False,
                )
            ),
            "anchor_content": active_anchor_text,
            "anchor_content_chars": len(
                active_anchor_text
            ),
            "anchor_commitment_id": (
                _v6_17_clean_text(
                    anchor_packet.get(
                        "commitment_id",
                        "",
                    )
                )
            ),
            "anchor_type_tag": _v6_17_clean_text(
                anchor_packet.get(
                    "type_tag",
                    "",
                )
            ),
            "anchor_retrieval_mode": (
                "fixed_node_key_exact_match"
            ),
            "anchor_reads_broad_trunk": False,
            "anchor_uses_similarity_search": False,
            "anchor_embedding_present": bool(
                anchor_packet.get(
                    "embedding_present",
                    False,
                )
            ),
            "anchor_global_sequence_index": (
                anchor_packet.get(
                    "global_sequence_index",
                    None,
                )
            ),
            "decision_point_count": len(
                decision_records
            ),
            "decision_points_with_anchor_count": len(
                referenced_records
            ),
            "decision_points_missing_anchor_count": len(
                missing_records
            ),
            "seed_weigh_reference_count": len(
                seed_weigh_records
            ),
            "seed_weigh_with_anchor_count": sum(
                1
                for record in seed_weigh_records
                if bool(
                    record.get(
                        "anchor_present",
                        False,
                    )
                )
            ),
            "leaf_execution_reference_count": len(
                leaf_execution_records
            ),
            "leaf_execution_with_anchor_count": sum(
                1
                for record in leaf_execution_records
                if bool(
                    record.get(
                        "anchor_present",
                        False,
                    )
                )
            ),
            "decision_point_records": (
                decision_records
            ),
            "missing_anchor_decision_points": (
                missing_records
            ),
            "anchor_packet_blocking_flags": list(
                anchor_packet.get(
                    "blocking_flags",
                    [],
                )
                or []
            ),
            "anchor_packet_warning_flags": list(
                anchor_packet.get(
                    "warning_flags",
                    [],
                )
                or []
            ),
        }


    def _build_current_run_capture_packet(self) -> Any:
        return make_crankshaft_run_capture(
            runtime_history_state=self.runtime_history_state,
            trace_registry=self.trace_registry,
            step_carryforward_state=self.step_carryforward_state,
            latest_bridge_result=self.latest_bridge_result,
            capture_id=f"crankshaft_run_capture_step_{self.step_carryforward_state.step_count}",
            metadata={
                "created_by_ui_action": True,
                "ui_version": CRANKSHAFT_UI_VERSION,
                "selected_node_id": getattr(self.map_panel, "selected_node_id", ""),
                "global_step_count": self.global_step_count,
                "runtime_step_limit": self.runtime_step_limit,
                "runtime_step_limit_enabled": self.runtime_step_limit_enabled,
                "runtime_cycle_count": self.runtime_cycle_count,
                "v6_22_branch_completion_state_by_node_id": (
                    self._v6_22_branch_completion_state_snapshot()
                ),
                "v6_22_seed_eligibility_snapshot": (
                    self._v6_22_seed_eligibility_snapshot()
                ),
                "v7_1_trunk_commitment_count": self.trunk_store.count(),
                "v7_2_trunk_text_stats": self.trunk_store.text_length_stats(),
                "v7_3_commitments_with_embedding": (
                    self._v7_3_commitments_with_embedding_count()
                ),
                "v7_3_embedding_failures": len(self.v7_3_embedding_failures),
                "v7_3_embedding_failure_records": list(
                    self.v7_3_embedding_failures
                ),
                "v7_3_embedding_dim": EXPECTED_EMBEDDING_DIMENSION,
                "v7_5_trunk_total_commitments": self.trunk_store.count(),
                "v7_5_trunk_embedded_commitments": (
                    self._v7_3_commitments_with_embedding_count()
                ),
                "v7_15_trunk_commitment_summary": (
                    self._v7_15_trunk_commitment_summary()
                ),
                "v7_15_seed_maturity_context": (
                    self._v7_15_seed_maturity_context()
                ),
                "v7_16_context_pressure_report": (
                    self._v7_16_context_pressure_report()
                ),
                "v8_8_reasoning_anchor_status_report": (
                    self._v8_8_reasoning_anchor_status_report()
                ),
                "v8_8_reasoning_anchor_decision_point_count": len(
                    self.v8_8_reasoning_anchor_decision_records
                ),
                "context_pressure_by_node_id": dict(
                    self.context_pressure_by_node_id
                ),
                "v8_1_production_mode_enabled": bool(
                    self.production_mode_enabled
                ),
                "v8_1_recursive_maturity_stable_readings": int(
                    self.v8_1_recursive_maturity_stable_readings or 0
                ),
                "v8_1_3_7_stable_maturity_lock_result": dict(
                    getattr(
                        self,
                        "latest_v8_1_stable_maturity_lock_result",
                        {},
                    )
                    or {}
                ),
                "v8_1_3_7_stable_maturity_locked": bool(
                    (
                        getattr(
                            self,
                            "latest_v8_1_stable_maturity_lock_result",
                            {},
                        )
                        or {}
                    ).get("locked", False)
                ),
                "v8_1_switch_to_production_result": dict(
                    self.latest_v8_1_switch_to_production_result
                ),
                "v8_1_canopy_tree": self.canopy_tree.to_dict(),
                "v8_1_latest_sprout_structure_result": dict(
                    self.latest_v8_1_sprout_structure_result
                ),
                "v8_6_latest_core_facts_result": dict(
                    self.latest_v8_6_core_facts_result
                ),
                "v8_6_core_facts_results": list(
                    self.v8_6_core_facts_results
                ),
                "v8_6_core_facts_result_count": len(
                    self.v8_6_core_facts_results
                ),
                "v8_6_core_facts_status_report": (
                    self._v8_6_core_facts_status_report()
                ),
                "v8_6_internal_identifier_leak_report": (
                    self._v8_6_internal_identifier_leak_report()
                ),
                "v8_3_latest_canopy_writing_result": dict(
                    self.latest_v8_3_canopy_writing_result
                ),
                "v8_3_canopy_writing_results": list(
                    self.v8_3_canopy_writing_results
                ),
                "v8_3_canopy_writing_result_count": len(
                    self.v8_3_canopy_writing_results
                ),
                "v8_4_latest_write_all_result": dict(
                    self.latest_v8_4_write_all_result
                ),
                "v8_4_write_all_results": list(
                    self.v8_4_write_all_results
                ),
                "v8_4_write_all_result_count": len(
                    self.v8_4_write_all_results
                ),
                "v8_4_latest_assembly_result": dict(
                    self.latest_v8_4_assembly_result
                ),
                "v8_4_assembled_artifact_path": str(
                    self.latest_v8_4_assembled_artifact_path
                ),
                "v8_4_canopy_completion_report": (
                    self._v8_4_canopy_completion_report()
                ),
                "v7_5_retrieval_events": len(
                    self.v7_5_retrieval_event_records
                ),
                "v7_5_retrieval_event_records": list(
                    self.v7_5_retrieval_event_records
                ),
                "v7_5_retrieval_failures": len(self.v7_5_retrieval_failures),
                "v7_5_retrieval_failure_records": list(
                    self.v7_5_retrieval_failures
                ),
                "v7_8_synthesis_retrieval_events": len(
                    self.v7_8_synthesis_retrieval_event_records
                ),
                "v7_8_synthesis_retrieval_event_records": list(
                    self.v7_8_synthesis_retrieval_event_records
                ),
                "v7_8_synthesis_retrieval_failures": len(
                    self.v7_8_synthesis_retrieval_failures
                ),
                "v7_8_synthesis_retrieval_failure_records": list(
                    self.v7_8_synthesis_retrieval_failures
                ),
                "loop_complete": getattr(
                    self.step_carryforward_state,
                    "loop_complete",
                    False,
                ),
                "loop_complete_reason": getattr(
                    self.step_carryforward_state,
                    "loop_complete_reason",
                    "",
                ),
                "runtime_accumulated_output": self.runtime_accumulated_output,
                "runtime_accumulated_output_capture_metadata": dict(
                    self.runtime_accumulated_output_capture_metadata
                ),
                "runtime_cycle_index": list(self.runtime_cycle_index),
                "child_contribution_index": list(self.child_contribution_index),
                "child_contribution_count": len(self.child_contribution_index),
                "spread_routing_mode": getattr(
                    self.step_carryforward_state,
                    "spread_routing_mode",
                    "",
                ),
                "spread_target_children": list(
                    getattr(
                        self.step_carryforward_state,
                        "spread_target_children",
                        [],
                    )
                    or []
                ),
                "spread_completed_children": list(
                    getattr(
                        self.step_carryforward_state,
                        "spread_completed_children",
                        [],
                    )
                    or []
                ),
                "spread_compound_artifact": getattr(
                    self.step_carryforward_state,
                    "spread_compound_artifact",
                    "",
                ),
                "spread_cycle_complete": getattr(
                    self.step_carryforward_state,
                    "spread_cycle_complete",
                    False,
                ),
                "latest_spread_child_result_text": self.latest_spread_child_result_text,
                "parallel_pending_children": list(
                    getattr(
                        self.step_carryforward_state,
                        "parallel_pending_children",
                        [],
                    )
                    or []
                ),
                "parallel_completed_children": list(
                    getattr(
                        self.step_carryforward_state,
                        "parallel_completed_children",
                        [],
                    )
                    or []
                ),
                "parallel_results_by_child": dict(
                    getattr(
                        self.step_carryforward_state,
                        "parallel_results_by_child",
                        {},
                    )
                    or {}
                ),
                "parallel_coherence_conflicts": list(
                    getattr(
                        self.step_carryforward_state,
                        "parallel_coherence_conflicts",
                        [],
                    )
                    or []
                ),
                "parallel_cycle_complete": getattr(
                    self.step_carryforward_state,
                    "parallel_cycle_complete",
                    False,
                ),
            },
            global_session_history=self.global_session_history,
            global_step_count=self.global_step_count,
        )

    def handle_save_run_capture_requested(self) -> None:
        packet = self._build_current_run_capture_packet()

        result = save_crankshaft_run_capture_json(packet=packet)
        self.latest_run_capture_save_result = result
        self._v7_14_remember_corpse_save_result(result)

        if result.saved:
            self.status_bar.show_ready(
                f"Corpse saved — {result.output_path}"
            )
            return

        self.status_bar.show_blocked(
            "Corpse save blocked — "
            + ", ".join(result.blocking_flags or ["unknown save failure"])
        )

    def _v7_9_timestamp_filename_part(self, packet: Any) -> str:
        timestamp = sanitize_corpse_save_name(
            str(getattr(packet, "timestamp", "") or ""),
            max_length=64,
        )

        return timestamp or "capture"

    def _v7_9_step_count_for_filename(self, packet: Any) -> int:
        try:
            return int(getattr(packet, "step_count", 0) or 0)
        except (TypeError, ValueError):
            return 0

    def _v7_9_named_corpse_filename(
        self,
        *,
        packet: Any,
        operator_name: str,
        compact: bool = False,
        extension: str = ".json",
    ) -> str:
        safe_name = sanitize_corpse_save_name(operator_name)

        if not safe_name:
            return ""

        step_count = self._v7_9_step_count_for_filename(packet)
        suffix = "_compact" if compact else ""

        return f"{safe_name}_step_{step_count}{suffix}{extension}"

    def _v7_9_default_compact_corpse_stem(self, packet: Any) -> str:
        step_count = self._v7_9_step_count_for_filename(packet)
        timestamp = self._v7_9_timestamp_filename_part(packet)

        return f"TOD_{step_count}_{timestamp}_compact"

    def _v7_9_prompt_for_corpse_name(self, *, title: str) -> tuple[bool, str]:
        name, accepted = QInputDialog.getText(
            self,
            title,
            "Optional corpse name:",
        )

        if not accepted:
            return False, ""

        return True, sanitize_corpse_save_name(name)

    def handle_save_run_capture_as_requested(self) -> None:
        accepted, corpse_name = self._v7_9_prompt_for_corpse_name(
            title="Save Corpse As",
        )

        if not accepted:
            self.status_bar.show_ready("Corpse save-as cancelled.")
            return

        packet = self._build_current_run_capture_packet()
        filename = self._v7_9_named_corpse_filename(
            packet=packet,
            operator_name=corpse_name,
            compact=False,
            extension=".json",
        )

        result = save_crankshaft_run_capture_json(
            packet=packet,
            filename=filename,
        )
        self.latest_run_capture_save_result = result
        self._v7_14_remember_corpse_save_result(result)

        if result.saved:
            self.status_bar.show_ready(
                f"Corpse saved — {result.output_path}"
            )
            return

        self.status_bar.show_blocked(
            "Corpse save-as blocked — "
            + ", ".join(result.blocking_flags or ["unknown save failure"])
        )

    def _save_compact_diagnostic_corpse(
        self,
        *,
        operator_name: str = "",
    ) -> dict[str, Any]:
        packet = self._build_current_run_capture_packet()
        full_capture = packet.to_dict()
        compact_packet = build_compact_diagnostic_corpse(full_capture)

        output_dir = Path("corpse_folder")
        filename = self._v7_9_named_corpse_filename(
            packet=packet,
            operator_name=operator_name,
            compact=True,
            extension=".json",
        )

        if filename:
            compact_json_path = output_dir / filename
        else:
            compact_json_path = (
                output_dir / f"{self._v7_9_default_compact_corpse_stem(packet)}.json"
            )

        compact_zip_path = compact_json_path.with_suffix(".zip")

        try:
            json_path = write_compact_diagnostic_corpse_json(
                compact_packet=compact_packet,
                output_path=compact_json_path,
            )
            zip_path = write_compact_diagnostic_corpse_zip(
                compact_packet=compact_packet,
                output_path=compact_zip_path,
                json_arcname=json_path.name,
            )
        except OSError as exc:
            return {
                "v7_9_compact_save_result": True,
                "saved": False,
                "json_written": False,
                "zip_written": False,
                "output_path": "",
                "json_output_path": "",
                "zip_output_path": "",
                "blocking_flags": [f"compact_corpse_write_failed:{exc}"],
                "warning_flags": [],
            }

        return {
            "v7_9_compact_save_result": True,
            "saved": True,
            "json_written": True,
            "zip_written": True,
            "output_path": str(zip_path),
            "json_output_path": str(json_path),
            "zip_output_path": str(zip_path),
            "filename": zip_path.name,
            "json_filename": json_path.name,
            "zip_filename": zip_path.name,
            "source_capture_id": getattr(packet, "capture_id", ""),
            "compact_packet_kind": compact_packet.get("packet_kind", ""),
            "compact_version": compact_packet.get("version", ""),
            "blocking_flags": [],
            "warning_flags": [],
        }

    def handle_save_compact_diagnostic_corpse_requested(self) -> None:
        result = self._save_compact_diagnostic_corpse()
        self.latest_compact_run_capture_save_result = result
        self._v7_14_remember_corpse_save_result(result)

        if result.get("saved"):
            self.status_bar.show_ready(
                f"Compact diagnostic corpse saved — {result.get('zip_output_path')}"
            )
            return

        self.status_bar.show_blocked(
            "Compact diagnostic corpse save blocked — "
            + ", ".join(result.get("blocking_flags") or ["unknown compact save failure"])
        )

    def handle_save_compact_diagnostic_corpse_as_requested(self) -> None:
        accepted, corpse_name = self._v7_9_prompt_for_corpse_name(
            title="Save Compact Diagnostic Corpse As",
        )

        if not accepted:
            self.status_bar.show_ready("Compact diagnostic corpse save-as cancelled.")
            return

        result = self._save_compact_diagnostic_corpse(
            operator_name=corpse_name,
        )
        self.latest_compact_run_capture_save_result = result
        self._v7_14_remember_corpse_save_result(result)

        if result.get("saved"):
            self.status_bar.show_ready(
                f"Compact diagnostic corpse saved — {result.get('zip_output_path')}"
            )
            return

        self.status_bar.show_blocked(
            "Compact diagnostic corpse save-as blocked — "
            + ", ".join(result.get("blocking_flags") or ["unknown compact save failure"])
        )


    def bootstrap_runtime_sources(self) -> None:
        bootstrap_result = bootstrap_crankshaft_workflow(
            tree=self.map_panel.tree,
            registry=self.runtime_registry,
        )

        self.latest_bootstrap_result = bootstrap_result

        if bootstrap_result.updated_registry is not None:
            self.runtime_registry = bootstrap_result.updated_registry

        if bootstrap_result.workflow is not None:
            self.runtime_workflow = bootstrap_result.workflow
            self.active_node_id = (
                getattr(self.runtime_workflow, "source_node_id", "") or ""
            )
            if self.active_node_id:
                self.workflow_by_node_id[self.active_node_id] = self.runtime_workflow

        if bootstrap_result.child_question_plan is not None:
            self.runtime_child_question_plan = bootstrap_result.child_question_plan

        if self.runtime_workflow is None:
            self._activate_root_organic_workflow_if_available()

        self.step_carryforward_state = make_initial_step_carryforward_state(
            workflow=self.runtime_workflow,
            objective_tree=self.map_panel.tree,
        )
        self.runtime_history_state = clear_runtime_history_state()

        self.map_panel.refresh_from_sources(
            tree=self.map_panel.tree,
            registry=self.runtime_registry,
            trace_registry=self.trace_registry,
            active_node_id=self.active_node_id,
            session_history=self.global_session_history,
            cycle_count=self.runtime_cycle_count,
            context_pressure_by_node_id=self.context_pressure_by_node_id,
        )
        self.top_bar.set_agent_count(len(self.runtime_registry.states_by_node_id))
        self.top_bar.set_step_count(self.step_carryforward_state.step_count)
        self.top_bar.set_run_state("ready")

    def _activate_root_organic_workflow_if_available(self) -> None:
        tree = self.map_panel.tree

        if tree is None:
            return

        if self._seed_decomposition_pending_root_node() is not None:
            return

        root_node = self._v6_18_reasoning_root_node()

        if root_node is None:
            return

        root_node_id = getattr(root_node, "objective_node_id", "") or ""

        if not root_node_id:
            return

        root_metadata = getattr(root_node, "metadata", {}) or {}

        if not isinstance(root_metadata, dict):
            root_metadata = {}

        if not bool(root_metadata.get("organic_growth_enabled", False)):
            return

        from crankshaft_workflow_bootstrap import CrankshaftBootstrapWorkflow
        import datetime

        created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        tree_id = getattr(tree, "tree_id", "crankshaft_tree")
        root_label = getattr(root_node, "label", root_node_id)

        root_workflow = CrankshaftBootstrapWorkflow(
            workflow_id=f"v6_7_root_organic_workflow_{root_node_id}",
            tree_id=tree_id,
            source_node_id=root_node_id,
            source_node_label=root_label,
            source_agent_id=f"objective_agent_{root_node_id}",
            parent_question_id=f"v6_7_root_organic_question_{root_node_id}",
            parent_source_node_id=root_node_id,
            parent_source_node_label=root_label,
            parent_question_text=(
                f"Address the objective: {root_label}"
            ),
            strategy_decision="route_child_question",
            status="bootstrapped",
            required_prerequisite_count=1,
            complete_prerequisite_count=0,
            pending_prerequisite_count=0,
            ready_to_answer_uphill=False,
            created_at=created_at,
            metadata={
                "v6_7_root_organic_bootstrap": True,
                "root_only_organic_demo": True,
                "source_node_is_root": True,
                "organic_growth_enabled": True,
                "created_by_ui_bootstrap_fallback": True,
            },
        )

        self.runtime_workflow = root_workflow
        self.active_node_id = root_node_id
        self.workflow_by_node_id[root_node_id] = root_workflow
        self.runtime_child_question_plan = None
        self.runtime_pending_leaf_task_ids = []

    def _seed_decomposition_pending_root_node(self) -> Any:
        tree = self.map_panel.tree

        if tree is None:
            return None

        root_node = self._v6_18_reasoning_root_node()

        if root_node is None:
            return None

        root_metadata = getattr(root_node, "metadata", {}) or {}

        if not isinstance(root_metadata, dict):
            return None

        if not bool(root_metadata.get("v6_17_seed_decomposition_pending", False)):
            return None

        if bool(root_metadata.get("v6_17_seed_decomposition_complete", False)):
            return None

        return root_node

    def _run_seed_decomposition_provider_call(
        self,
        *,
        root_node_id: str,
        config: Any,
    ) -> dict[str, Any]:
        """
        V8.8:
        Establish the fixed Reasoning Anchor before Seed germination.

        The extraction call reads only the bare objective. It does not read
        trunk reasoning, perform similarity search, or inspect grown tree
        content. Seed decomposition cannot proceed unless the anchor parses,
        commits, and is exactly retrievable from its fixed sentinel key.
        """
        tree = self.map_panel.tree

        root_node = (
            tree.nodes_by_id.get(root_node_id)
            if tree is not None and root_node_id
            else None
        )

        if root_node is None:
            return {
                "succeeded": False,
                "blocking_flags": [
                    "v6_17_missing_seed_root_node"
                ],
                "warning_flags": [],
                "domains": [],
                "raw_text": "",
                "v8_8_reasoning_anchor_required": True,
                "v8_8_reasoning_anchor_established": False,
            }

        artifact_objective = _v6_17_clean_text(
            getattr(root_node, "description", "")
            or getattr(root_node, "label", "")
        )

        local_trunk_store: TrunkStore | None = None

        try:
            # ------------------------------------------------------------
            # V8.8 stage one:
            # Blind objective-only Reasoning Anchor extraction.
            # ------------------------------------------------------------
            anchor_prompt_result = (
                build_reasoning_anchor_extraction_prompt(
                    artifact_objective=artifact_objective,
                )
            )

            if anchor_prompt_result.blocking_flags:
                return {
                    "succeeded": False,
                    "blocking_flags": [
                        f"anchor_prompt:{flag}"
                        for flag in list(
                            anchor_prompt_result.blocking_flags
                            or []
                        )
                    ],
                    "warning_flags": list(
                        anchor_prompt_result.warning_flags
                        or []
                    ),
                    "domains": [],
                    "raw_text": "",
                    "prompt_text": "",
                    "prompt_record": {},
                    "v6_17_seed_decomposition": True,
                    "v8_8_reasoning_anchor_required": True,
                    "v8_8_reasoning_anchor_established": False,
                    "v8_8_anchor_prompt_text": (
                        anchor_prompt_result.prompt_text
                    ),
                    "v8_8_anchor_prompt_record": dict(
                        anchor_prompt_result.prompt_record
                    ),
                    "v8_8_anchor_raw_text": "",
                    "v8_8_anchor_parse_result": {},
                    "v8_8_anchor_commit_result": {},
                    "v8_8_germination_blocked_before_seed_call": True,
                    "v8_8_anchor_reads_bare_objective_only": True,
                    "v8_8_anchor_reads_trunk_commitments": False,
                    "v8_8_anchor_uses_similarity_search": False,
                }

            anchor_bridge_result = call_provider_bridge(
                prompt=anchor_prompt_result.prompt_text,
                config=config,
                context={
                    "v8_8_reasoning_anchor_extraction": True,
                    "v5_45_decision_point": (
                        "reasoning_anchor_extraction"
                    ),
                    "read_mode": "blind_objective_only",
                    "reads_trunk_commitments": False,
                    "uses_similarity_search": False,
                    "fixed_key_output": True,
                    "node_id": getattr(
                        root_node,
                        "objective_node_id",
                        root_node_id,
                    ),
                    "node_label": getattr(
                        root_node,
                        "label",
                        root_node_id,
                    ),
                },
                prompt_ref=(
                    "v8_8_reasoning_anchor_prompt_"
                    f"{root_node_id}"
                ),
                output_ref=(
                    "v8_8_reasoning_anchor_output_"
                    f"{root_node_id}"
                ),
            )

            anchor_bridge_blockers = (
                validate_provider_bridge_result(
                    anchor_bridge_result
                )
            )
            anchor_provider_result = getattr(
                anchor_bridge_result,
                "provider_result",
                None,
            )
            anchor_raw_text = (
                _provider_result_text_for_seed(
                    anchor_provider_result
                )
                or _provider_result_text_for_seed(
                    anchor_bridge_result
                )
            )
            anchor_parse_result = (
                parse_reasoning_anchor_response(
                    anchor_raw_text
                )
            )

            anchor_blocking_flags: list[str] = []
            anchor_warning_flags: list[str] = list(
                getattr(
                    anchor_bridge_result,
                    "warning_flags",
                    [],
                )
                or []
            )
            anchor_warning_flags.extend(
                list(
                    anchor_prompt_result.warning_flags
                    or []
                )
            )
            anchor_warning_flags.extend(
                list(
                    anchor_parse_result.warning_flags
                    or []
                )
            )

            if anchor_bridge_blockers:
                anchor_blocking_flags.extend(
                    f"anchor_bridge_validation:{flag}"
                    for flag in anchor_bridge_blockers
                )

            if (
                getattr(
                    anchor_bridge_result,
                    "status",
                    "",
                )
                != CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS
            ):
                anchor_blocking_flags.append(
                    "anchor_provider_bridge_status:"
                    f"{getattr(anchor_bridge_result, 'status', 'unknown')}"
                )
                anchor_blocking_flags.extend(
                    f"anchor_provider:{flag}"
                    for flag in list(
                        getattr(
                            anchor_bridge_result,
                            "blocking_flags",
                            [],
                        )
                        or []
                    )
                )

            if not anchor_parse_result.succeeded:
                anchor_blocking_flags.extend(
                    f"anchor_parse:{flag}"
                    for flag in list(
                        anchor_parse_result.blocking_flags
                        or []
                    )
                )

            if anchor_blocking_flags:
                return {
                    "succeeded": False,
                    "blocking_flags": anchor_blocking_flags,
                    "warning_flags": anchor_warning_flags,
                    "domains": [],
                    "raw_text": "",
                    "prompt_text": "",
                    "prompt_record": {},
                    "v6_17_seed_decomposition": True,
                    "v8_8_reasoning_anchor_required": True,
                    "v8_8_reasoning_anchor_established": False,
                    "v8_8_anchor_prompt_text": (
                        anchor_prompt_result.prompt_text
                    ),
                    "v8_8_anchor_prompt_record": dict(
                        anchor_prompt_result.prompt_record
                    ),
                    "v8_8_anchor_provider_bridge_result": (
                        anchor_bridge_result.to_dict()
                        if hasattr(
                            anchor_bridge_result,
                            "to_dict",
                        )
                        else {}
                    ),
                    "v8_8_anchor_raw_text": anchor_raw_text,
                    "v8_8_anchor_parse_result": (
                        anchor_parse_result.to_dict()
                    ),
                    "v8_8_anchor_commit_result": {},
                    "v8_8_germination_blocked_before_seed_call": True,
                    "v8_8_anchor_reads_bare_objective_only": True,
                    "v8_8_anchor_reads_trunk_commitments": False,
                    "v8_8_anchor_uses_similarity_search": False,
                }

            # ------------------------------------------------------------
            # V8.8 stage two:
            # Store one exact-key, non-embedded anchor commitment.
            # Use a worker-local SQLite connection.
            # ------------------------------------------------------------
            local_trunk_store = TrunkStore(
                self.trunk_store.db_path
            )
            anchor_commit_result = (
                write_reasoning_anchor_commitment(
                    trunk_store=local_trunk_store,
                    anchor_response_text=(
                        anchor_parse_result.anchor_text
                    ),
                    cycle=self.global_step_count,
                )
            )

            if not anchor_commit_result.succeeded:
                return {
                    "succeeded": False,
                    "blocking_flags": [
                        f"anchor_commit:{flag}"
                        for flag in list(
                            anchor_commit_result.blocking_flags
                            or []
                        )
                    ],
                    "warning_flags": [
                        *anchor_warning_flags,
                        *list(
                            anchor_commit_result.warning_flags
                            or []
                        ),
                    ],
                    "domains": [],
                    "raw_text": "",
                    "prompt_text": "",
                    "prompt_record": {},
                    "v6_17_seed_decomposition": True,
                    "v8_8_reasoning_anchor_required": True,
                    "v8_8_reasoning_anchor_established": False,
                    "v8_8_anchor_prompt_text": (
                        anchor_prompt_result.prompt_text
                    ),
                    "v8_8_anchor_prompt_record": dict(
                        anchor_prompt_result.prompt_record
                    ),
                    "v8_8_anchor_provider_bridge_result": (
                        anchor_bridge_result.to_dict()
                        if hasattr(
                            anchor_bridge_result,
                            "to_dict",
                        )
                        else {}
                    ),
                    "v8_8_anchor_raw_text": anchor_raw_text,
                    "v8_8_anchor_parse_result": (
                        anchor_parse_result.to_dict()
                    ),
                    "v8_8_anchor_commit_result": (
                        anchor_commit_result.to_dict()
                    ),
                    "v8_8_germination_blocked_before_seed_call": True,
                    "v8_8_anchor_reads_bare_objective_only": True,
                    "v8_8_anchor_reads_trunk_commitments": False,
                    "v8_8_anchor_uses_similarity_search": False,
                }

            active_anchor = get_reasoning_anchor(
                local_trunk_store
            )

            if active_anchor is None:
                return {
                    "succeeded": False,
                    "blocking_flags": [
                        "v8_8_reasoning_anchor_missing_after_commit"
                    ],
                    "warning_flags": [
                        *anchor_warning_flags,
                        *list(
                            anchor_commit_result.warning_flags
                            or []
                        ),
                    ],
                    "domains": [],
                    "raw_text": "",
                    "prompt_text": "",
                    "prompt_record": {},
                    "v6_17_seed_decomposition": True,
                    "v8_8_reasoning_anchor_required": True,
                    "v8_8_reasoning_anchor_established": False,
                    "v8_8_anchor_prompt_text": (
                        anchor_prompt_result.prompt_text
                    ),
                    "v8_8_anchor_prompt_record": dict(
                        anchor_prompt_result.prompt_record
                    ),
                    "v8_8_anchor_provider_bridge_result": (
                        anchor_bridge_result.to_dict()
                        if hasattr(
                            anchor_bridge_result,
                            "to_dict",
                        )
                        else {}
                    ),
                    "v8_8_anchor_raw_text": anchor_raw_text,
                    "v8_8_anchor_parse_result": (
                        anchor_parse_result.to_dict()
                    ),
                    "v8_8_anchor_commit_result": (
                        anchor_commit_result.to_dict()
                    ),
                    "v8_8_germination_blocked_before_seed_call": True,
                    "v8_8_anchor_reads_bare_objective_only": True,
                    "v8_8_anchor_reads_trunk_commitments": False,
                    "v8_8_anchor_uses_similarity_search": False,
                }

            anchor_text = _v6_17_clean_text(
                getattr(active_anchor, "text", "")
            )

            if not anchor_text:
                return {
                    "succeeded": False,
                    "blocking_flags": [
                        "v8_8_reasoning_anchor_text_empty_after_commit"
                    ],
                    "warning_flags": anchor_warning_flags,
                    "domains": [],
                    "raw_text": "",
                    "prompt_text": "",
                    "prompt_record": {},
                    "v6_17_seed_decomposition": True,
                    "v8_8_reasoning_anchor_required": True,
                    "v8_8_reasoning_anchor_established": False,
                    "v8_8_anchor_prompt_text": (
                        anchor_prompt_result.prompt_text
                    ),
                    "v8_8_anchor_prompt_record": dict(
                        anchor_prompt_result.prompt_record
                    ),
                    "v8_8_anchor_provider_bridge_result": (
                        anchor_bridge_result.to_dict()
                        if hasattr(
                            anchor_bridge_result,
                            "to_dict",
                        )
                        else {}
                    ),
                    "v8_8_anchor_raw_text": anchor_raw_text,
                    "v8_8_anchor_parse_result": (
                        anchor_parse_result.to_dict()
                    ),
                    "v8_8_anchor_commit_result": (
                        anchor_commit_result.to_dict()
                    ),
                    "v8_8_germination_blocked_before_seed_call": True,
                    "v8_8_anchor_reads_bare_objective_only": True,
                    "v8_8_anchor_reads_trunk_commitments": False,
                    "v8_8_anchor_uses_similarity_search": False,
                }

            # ------------------------------------------------------------
            # V8.8 stage three:
            # Seed decomposition receives the exact stored anchor.
            # ------------------------------------------------------------
            prompt_result = build_seed_decomposition_prompt(
                node=root_node,
                artifact_type="a structured artifact",
                reasoning_anchor=anchor_text,
            )
            prompt_blockers = (
                validate_crankshaft_prompt_build_result(
                    prompt_result
                )
            )

            if prompt_blockers:
                return {
                    "succeeded": False,
                    "blocking_flags": [
                        f"prompt:{flag}"
                        for flag in prompt_blockers
                    ],
                    "warning_flags": [
                        *anchor_warning_flags,
                        *list(
                            prompt_result.warning_flags
                            or []
                        ),
                    ],
                    "domains": [],
                    "raw_text": "",
                    "prompt_text": prompt_result.prompt_text,
                    "prompt_record": (
                        prompt_result.prompt_record.to_dict()
                    ),
                    "v6_17_seed_decomposition": True,
                    "v8_8_reasoning_anchor_required": True,
                    "v8_8_reasoning_anchor_established": True,
                    "v8_8_reasoning_anchor_text": anchor_text,
                    "v8_8_reasoning_anchor_commitment_id": (
                        anchor_commit_result.commitment_id
                    ),
                    "v8_8_anchor_prompt_text": (
                        anchor_prompt_result.prompt_text
                    ),
                    "v8_8_anchor_prompt_record": dict(
                        anchor_prompt_result.prompt_record
                    ),
                    "v8_8_anchor_provider_bridge_result": (
                        anchor_bridge_result.to_dict()
                        if hasattr(
                            anchor_bridge_result,
                            "to_dict",
                        )
                        else {}
                    ),
                    "v8_8_anchor_raw_text": anchor_raw_text,
                    "v8_8_anchor_parse_result": (
                        anchor_parse_result.to_dict()
                    ),
                    "v8_8_anchor_commit_result": (
                        anchor_commit_result.to_dict()
                    ),
                    "v8_8_germination_blocked_before_seed_call": True,
                    "v8_8_anchor_reads_bare_objective_only": True,
                    "v8_8_anchor_reads_trunk_commitments": False,
                    "v8_8_anchor_uses_similarity_search": False,
                }

            bridge_result = call_provider_bridge(
                prompt=prompt_result.prompt_text,
                config=config,
                context={
                    "v6_17_seed_decomposition": True,
                    "v8_8_reasoning_anchor_present": True,
                    "v8_8_reasoning_anchor_commitment_id": (
                        anchor_commit_result.commitment_id
                    ),
                    "v5_45_decision_point": (
                        "seed_decomposition"
                    ),
                    "node_id": getattr(
                        root_node,
                        "objective_node_id",
                        root_node_id,
                    ),
                    "node_label": getattr(
                        root_node,
                        "label",
                        root_node_id,
                    ),
                },
                prompt_ref=(
                    "v6_17_seed_decomposition_prompt_"
                    f"{root_node_id}"
                ),
                output_ref=(
                    "v6_17_seed_decomposition_output_"
                    f"{root_node_id}"
                ),
            )
            bridge_blockers = (
                validate_provider_bridge_result(
                    bridge_result
                )
            )

            provider_result = getattr(
                bridge_result,
                "provider_result",
                None,
            )
            raw_text = (
                _provider_result_text_for_seed(
                    provider_result
                )
                or _provider_result_text_for_seed(
                    bridge_result
                )
            )
            domains = _parse_seed_decomposition(
                raw_text
            )

            blocking_flags: list[str] = []
            warning_flags: list[str] = [
                *anchor_warning_flags,
                *list(
                    anchor_commit_result.warning_flags
                    or []
                ),
                *list(
                    getattr(
                        bridge_result,
                        "warning_flags",
                        [],
                    )
                    or []
                ),
                *list(
                    prompt_result.warning_flags
                    or []
                ),
            ]

            if bridge_blockers:
                blocking_flags.extend(
                    f"bridge_validation:{flag}"
                    for flag in bridge_blockers
                )

            if (
                getattr(
                    bridge_result,
                    "status",
                    "",
                )
                != CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS
            ):
                blocking_flags.append(
                    "provider_bridge_status:"
                    f"{getattr(bridge_result, 'status', 'unknown')}"
                )
                blocking_flags.extend(
                    list(
                        getattr(
                            bridge_result,
                            "blocking_flags",
                            [],
                        )
                        or []
                    )
                )

            if len(domains) < 3:
                blocking_flags.append(
                    "v6_17_seed_domain_count_below_3"
                )

            if len(domains) > 5:
                blocking_flags.append(
                    "v6_17_seed_domain_count_above_5"
                )

            return {
                "succeeded": not blocking_flags,
                "blocking_flags": blocking_flags,
                "warning_flags": warning_flags,
                "domains": domains,
                "domain_count": len(domains),
                "raw_text": raw_text,
                "prompt_text": prompt_result.prompt_text,
                "prompt_record": (
                    prompt_result.prompt_record.to_dict()
                ),
                "provider_bridge_result": (
                    bridge_result.to_dict()
                    if hasattr(
                        bridge_result,
                        "to_dict",
                    )
                    else {}
                ),
                "v6_17_seed_decomposition": True,
                "v8_1_3_5_germination_trim_active": False,
                "v8_1_3_6_germination_restored": True,
                "v8_1_3_6_seed_decomposition_target_domain_range": (
                    "3-5"
                ),
                "v8_8_reasoning_anchor_required": True,
                "v8_8_reasoning_anchor_established": True,
                "v8_8_reasoning_anchor_text": anchor_text,
                "v8_8_reasoning_anchor_commitment_id": (
                    anchor_commit_result.commitment_id
                ),
                "v8_8_reasoning_anchor_operational_step_count": (
                    anchor_commit_result.operational_step_count
                ),
                "v8_8_reasoning_anchor_identity_element_count": (
                    anchor_commit_result.identity_element_count
                ),
                "v8_8_reasoning_anchor_identity_none_declared": (
                    anchor_commit_result.identity_none_declared
                ),
                "v8_8_reasoning_anchor_embedding_generated": False,
                "v8_8_reasoning_anchor_global_sequence_index": None,
                "v8_8_reasoning_anchor_retrieval_mode": (
                    "fixed_node_key_exact_match"
                ),
                "v8_8_anchor_prompt_text": (
                    anchor_prompt_result.prompt_text
                ),
                "v8_8_anchor_prompt_record": dict(
                    anchor_prompt_result.prompt_record
                ),
                "v8_8_anchor_provider_bridge_result": (
                    anchor_bridge_result.to_dict()
                    if hasattr(
                        anchor_bridge_result,
                        "to_dict",
                    )
                    else {}
                ),
                "v8_8_anchor_raw_text": anchor_raw_text,
                "v8_8_anchor_parse_result": (
                    anchor_parse_result.to_dict()
                ),
                "v8_8_anchor_commit_result": (
                    anchor_commit_result.to_dict()
                ),
                "v8_8_germination_blocked_before_seed_call": False,
                "v8_8_anchor_reads_bare_objective_only": True,
                "v8_8_anchor_reads_trunk_commitments": False,
                "v8_8_anchor_uses_similarity_search": False,
                "v8_8_seed_decomposition_uses_similarity_search": False,
            }
        except Exception as exc:
            return {
                "succeeded": False,
                "blocking_flags": [
                    "v8_8_reasoning_anchor_germination_exception:"
                    f"{exc}"
                ],
                "warning_flags": [],
                "domains": [],
                "raw_text": "",
                "prompt_text": "",
                "prompt_record": {},
                "v6_17_seed_decomposition": True,
                "v8_8_reasoning_anchor_required": True,
                "v8_8_reasoning_anchor_established": False,
                "v8_8_germination_blocked_before_seed_call": True,
                "v8_8_anchor_reads_bare_objective_only": True,
                "v8_8_anchor_reads_trunk_commitments": False,
                "v8_8_anchor_uses_similarity_search": False,
            }
        finally:
            if local_trunk_store is not None:
                try:
                    local_trunk_store.close()
                except Exception:
                    pass

    def _start_seed_decomposition_worker_if_needed(self) -> bool:
        root_node = self._seed_decomposition_pending_root_node()

        if root_node is None:
            return False

        if self.live_call_running:
            return True

        if not self._live_provider_enabled_for_runtime():
            self.top_bar.stop_play_for_runtime_stop("blocked")
            self.status_bar.show_blocked(
                "V6.17 seed decomposition is pending, but Live Provider is OFF. "
                "Enable Live Provider before starting the seed step."
            )
            return True

        root_node_id = getattr(root_node, "objective_node_id", "") or ""

        if not root_node_id:
            self.top_bar.stop_play_for_runtime_stop("blocked")
            self.status_bar.show_blocked(
                "V6.17 seed decomposition blocked — root node id missing."
            )
            return True

        run_kwargs = {
            "root_node_id": root_node_id,
            "config": self._live_provider_runtime_config(),
        }

        self.live_step_thread = QThread(self)
        self.live_step_worker = CrankshaftLiveStepWorker(
            run_callable=self._run_seed_decomposition_provider_call,
            run_kwargs=run_kwargs,
        )
        self.live_step_worker.moveToThread(self.live_step_thread)

        self.live_step_thread.started.connect(self.live_step_worker.run)
        self.live_step_worker.finished.connect(self._handle_seed_decomposition_finished)
        self.live_step_worker.failed.connect(self._handle_seed_decomposition_failed)
        self.live_step_worker.finished.connect(self.live_step_thread.quit)
        self.live_step_worker.failed.connect(self.live_step_thread.quit)
        self.live_step_thread.finished.connect(self.live_step_worker.deleteLater)
        self.live_step_thread.finished.connect(self.live_step_thread.deleteLater)
        self.live_step_thread.finished.connect(self._clear_live_step_worker_refs)

        self._set_live_call_running(True)
        self.status_bar.show_running("V6.17 seed decomposition — waiting for qwen3.")
        self.live_step_thread.start()

        return True

    def _build_seed_child_question_plan(
        self,
        root_node: Any,
    ) -> Optional[CrankshaftUiDemoChildQuestionPlan]:
        tree = self.map_panel.tree

        if tree is None or root_node is None:
            return None

        root_node_id = getattr(root_node, "objective_node_id", "") or ""
        root_label = getattr(root_node, "label", root_node_id)

        child_ids = list(getattr(root_node, "child_objective_node_ids", []) or [])

        if not child_ids:
            return None

        first_child_id = child_ids[0]
        first_child = tree.nodes_by_id.get(first_child_id)

        if first_child is None:
            return None

        first_child_label = getattr(first_child, "label", first_child_id)

        return CrankshaftUiDemoChildQuestionPlan(
            plan_id=f"v6_17_seed_route_plan_{root_node_id}_to_{first_child_id}",
            planned_question_count=1,
            source_node_id=root_node_id,
            source_node_label=root_label,
            target_node_id=first_child_id,
            target_node_label=first_child_label,
            question_text=(
                f"{root_label} has established seed domains. Route the next "
                f"question to {first_child_label}, or to the existing seed "
                "domain best positioned to grow depth next."
            ),
        )

    def _apply_seed_decomposition_payload(self, payload: dict[str, Any]) -> int:
        tree = self.map_panel.tree

        if tree is None:
            return 0

        root_node = (
            self._seed_decomposition_pending_root_node()
            or self._v6_18_reasoning_root_node()
        )

        if root_node is None:
            return 0

        root_node_id = getattr(root_node, "objective_node_id", "") or ""

        if not root_node_id:
            return 0

        root_metadata = getattr(root_node, "metadata", {}) or {}

        if not isinstance(root_metadata, dict):
            root_metadata = {}
            root_node.metadata = root_metadata

        domains = list(payload.get("domains", []) or [])
        seen_labels: set[str] = set()
        added_count = 0

        for index, domain in enumerate(domains, start=1):
            if not isinstance(domain, dict):
                continue

            label = _v6_19_clean_seed_label(domain.get("label", ""))
            purpose = _v6_17_clean_text(domain.get("purpose", ""))

            if not label:
                continue

            label_key = _v6_19_normalize_seed_label(label)

            if label_key in seen_labels:
                continue

            seen_labels.add(label_key)

            child_node = tree.add_child_node(
                parent_objective_node_id=root_node.objective_node_id,
                label=label,
                description=purpose or label,
                status=OBJECTIVE_NODE_STATUS_PROPOSED,
                created_by=CRANKSHAFT_UI_VERSION,
                notes="V6.17 seed decomposition domain. Structure only; organic growth fills depth.",
                metadata={
                    "organic_growth_enabled": True,
                    "v6_5_organically_grown": True,
                    "v6_11_recursive_depth_enabled": True,
                    "v6_17_seed_node": True,
                    "v6_17_seed_exempt": True,
                    "v6_17_seed_domain_index": index,
                    "v6_17_seed_parent_node_id": root_node.objective_node_id,
                    "v6_17_seed_decomposition_result": True,
                    BRANCH_COMPLETION_STATE_KEY: BRANCH_COMPLETION_STATE_ACTIVE,
                },
            )

            child_node.metadata["v6_17_seed_node"] = True
            child_node.metadata["v6_17_seed_exempt"] = True
            child_node.metadata["organic_growth_enabled"] = True
            child_node.metadata[BRANCH_COMPLETION_STATE_KEY] = (
                BRANCH_COMPLETION_STATE_ACTIVE
            )
            added_count += 1

        root_metadata["v6_17_seed_decomposition_pending"] = False
        root_metadata["v6_17_seed_decomposition_complete"] = True
        root_metadata["v6_17_seed_domain_count"] = added_count
        root_metadata["v6_17_seed_raw_response"] = _v6_17_clean_text(
            payload.get("raw_text", "")
        )[:2000]

        bootstrap_result = bootstrap_crankshaft_workflow(
            tree=tree,
            registry=self.runtime_registry,
        )
        self.latest_bootstrap_result = bootstrap_result

        if bootstrap_result.updated_registry is not None:
            self.runtime_registry = bootstrap_result.updated_registry

        if bootstrap_result.workflow is not None:
            self.runtime_workflow = bootstrap_result.workflow
            self.active_node_id = (
                getattr(self.runtime_workflow, "source_node_id", "") or root_node_id
            )
            self.workflow_by_node_id[self.active_node_id] = self.runtime_workflow

        self.runtime_child_question_plan = self._build_seed_child_question_plan(root_node)
        self.runtime_pending_leaf_task_ids = []

        self.step_carryforward_state = make_initial_step_carryforward_state(
            workflow=self.runtime_workflow,
            objective_tree=tree,
        )

        return added_count

    def _handle_seed_decomposition_finished(self, payload: Any) -> None:
        self._set_live_call_running(False)

        if not isinstance(payload, dict):
            self.top_bar.stop_play_for_runtime_stop("blocked")
            self.status_bar.show_blocked(
                "V6.17 seed decomposition blocked — invalid provider payload."
            )
            return

        self.latest_seed_decomposition_result = dict(payload)

        if not bool(payload.get("succeeded", False)):
            blockers = list(payload.get("blocking_flags", []) or ["unknown_seed_failure"])
            self.top_bar.stop_play_for_runtime_stop("blocked")
            self.global_step_count += 1
            self.global_session_history.append(
                {
                    "global_step": self.global_step_count,
                    "node_id": getattr(
                        self._seed_decomposition_pending_root_node(),
                        "objective_node_id",
                        "",
                    ),
                    "node_label": getattr(
                        self._seed_decomposition_pending_root_node(),
                        "label",
                        "root",
                    ),
                    "step_type": "seed_decomposition",
                    "result_ref": "v6_17_seed_decomposition_blocked",
                    "stop_reason": "blocked",
                    "blocking_flags": blockers,
                    "v6_17_seed_decomposition": True,
                }
            )
            self.handle_refresh_requested(check_provider_status=False)
            self.status_bar.show_blocked(
                "V6.17 seed decomposition blocked — "
                + ", ".join(blockers)
            )
            return

        added_count = self._apply_seed_decomposition_payload(payload)

        self.global_step_count += 1
        self.global_session_history.append(
            {
                "global_step": self.global_step_count,
                "node_id": getattr(self.runtime_workflow, "source_node_id", ""),
                "node_label": getattr(self.runtime_workflow, "source_node_label", "root"),
                "step_type": "seed_decomposition",
                "result_ref": "v6_17_seed_decomposition_result",
                "stop_reason": "seed_decomposition_complete",
                "seed_domain_count": added_count,
                "seed_domains": list(payload.get("domains", []) or []),
                "v6_17_seed_decomposition": True,
            }
        )

        self.handle_refresh_requested(check_provider_status=False)

        if self.top_bar.is_playing():
            self.top_bar.set_run_state("playing")
        else:
            self.top_bar.set_run_state("ready")

        self.status_bar.show_ready(
            f"V6.17 seed decomposition complete — added {added_count} seed domains."
        )

    def _handle_seed_decomposition_failed(self, message: str) -> None:
        self._set_live_call_running(False)
        self.top_bar.stop_play_for_runtime_stop("blocked")
        self.status_bar.show_error(
            f"V6.17 seed decomposition failed before provider result: {message}"
        )

    def _mark_v6_17_seed_interpretation_done_if_needed(
        self,
        result: Any = None,
    ) -> None:
        """
        V6.17 repair: consume the seed-node first-wake exemption after the
        seed node's first successful live objective interpretation.

        The first implementation only trusted carryforward last_owner_node_id.
        In the live route path that ownership can lag or point at the routing
        parent. This repair also inspects the just-completed bridge result and
        marks whichever referenced ObjectiveTree node is actually seed-exempt.
        """
        result_ref = ""

        if result is not None:
            result_ref = _v6_17_clean_text(getattr(result, "last_result_ref", ""))

        if not result_ref and self.step_carryforward_state is not None:
            result_ref = _v6_17_clean_text(
                getattr(self.step_carryforward_state, "last_result_ref", "")
            )

        if result_ref != "live_objective_interpretation_result":
            return

        tree = self.map_panel.tree

        if tree is None:
            return

        candidate_node_ids: list[str] = []

        def add_candidate(value: Any) -> None:
            cleaned_value = _v6_17_clean_text(value)

            if not cleaned_value:
                return

            if cleaned_value in candidate_node_ids:
                return

            candidate_node_ids.append(cleaned_value)

        def add_from_mapping_or_object(value: Any) -> None:
            if value is None:
                return

            for key in (
                "node_id",
                "owner_node_id",
                "source_node_id",
                "child_node_id",
                "target_node_id",
                "last_owner_node_id",
            ):
                if isinstance(value, dict):
                    add_candidate(value.get(key, ""))
                else:
                    add_candidate(getattr(value, key, ""))

            metadata = (
                value.get("metadata", {})
                if isinstance(value, dict)
                else getattr(value, "metadata", {})
            ) or {}

            if isinstance(metadata, dict):
                for key in (
                    "node_id",
                    "owner_node_id",
                    "source_node_id",
                    "child_node_id",
                    "target_node_id",
                    "parent_node_id",
                ):
                    add_candidate(metadata.get(key, ""))

            for refs_key in ("target_refs", "source_refs", "workflow_refs"):
                refs = (
                    value.get(refs_key, [])
                    if isinstance(value, dict)
                    else getattr(value, refs_key, [])
                ) or []

                for ref in list(refs):
                    if isinstance(ref, dict):
                        add_candidate(ref.get("ref_id", ""))
                    else:
                        add_candidate(getattr(ref, "ref_id", ""))

        if self.step_carryforward_state is not None:
            add_candidate(
                getattr(self.step_carryforward_state, "last_owner_node_id", "")
            )

        add_candidate(self.active_node_id)

        if self.runtime_workflow is not None:
            add_candidate(getattr(self.runtime_workflow, "source_node_id", ""))

        add_from_mapping_or_object(result)

        selected_step = getattr(result, "selected_step", None) if result is not None else None
        add_from_mapping_or_object(selected_step)

        loop_report = getattr(result, "loop_run_report", None) if result is not None else None
        one_step_results = list(getattr(loop_report, "one_step_results", []) or [])

        for one_step_result in one_step_results:
            add_from_mapping_or_object(one_step_result)

            nested_selected_step = getattr(one_step_result, "selected_step", None)
            add_from_mapping_or_object(nested_selected_step)

            execution_result = getattr(one_step_result, "execution_result", None)
            add_from_mapping_or_object(execution_result)

            executed_step = getattr(execution_result, "executed_step", None)
            add_from_mapping_or_object(executed_step)

            handler_result = getattr(execution_result, "handler_result", None)
            add_from_mapping_or_object(handler_result)

            handler_metadata = (
                getattr(handler_result, "metadata", {}) if handler_result is not None else {}
            ) or {}

            if isinstance(handler_metadata, dict):
                add_from_mapping_or_object(handler_metadata)

                parsed_output = handler_metadata.get("parsed_output", None)
                add_from_mapping_or_object(parsed_output)

                live_interpretation = handler_metadata.get(
                    "live_objective_interpretation",
                    None,
                )
                add_from_mapping_or_object(live_interpretation)

        for node_id in candidate_node_ids:
            node = tree.nodes_by_id.get(node_id)

            if node is None:
                continue

            metadata = getattr(node, "metadata", {}) or {}

            if not isinstance(metadata, dict):
                metadata = {}
                node.metadata = metadata

            if not bool(metadata.get("v6_17_seed_exempt", False)):
                continue

            if bool(metadata.get("v6_17_seed_first_interpretation_done", False)):
                return

            metadata["v6_17_seed_first_interpretation_done"] = True
            metadata["v6_17_seed_first_interpretation_result_ref"] = result_ref
            metadata["v6_17_seed_first_interpretation_global_step"] = self.global_step_count
            metadata["v6_17_seed_first_interpretation_marker_source"] = (
                "bridge_result_candidate_scan"
            )
            return
        
    def _v6_18_seed_node(self) -> Any:
        tree = self.map_panel.tree

        if tree is None:
            return None

        for node in tree.nodes_by_id.values():
            metadata = getattr(node, "metadata", {}) or {}

            if not isinstance(metadata, dict):
                continue

            if metadata.get("v6_18_seed_node"):
                return node

        return None
    
    def _v6_18_reasoning_root_node(self) -> Any:
        """
        V6.18: Seed is the structural tree root. Its first direct child is the
        normal reasoning/runtime root.
        """
        tree = self.map_panel.tree

        if tree is None:
            return None

        structural_root_id = getattr(tree, "root_objective_node_id", "") or ""

        if not structural_root_id:
            return None

        structural_root = tree.nodes_by_id.get(structural_root_id)

        if structural_root is None:
            return None

        structural_metadata = getattr(structural_root, "metadata", {}) or {}

        if (
            isinstance(structural_metadata, dict)
            and structural_metadata.get("v6_18_seed_node")
        ):
            for child_id in list(
                getattr(structural_root, "child_objective_node_ids", []) or []
            ):
                child_node = tree.nodes_by_id.get(child_id)

                if child_node is not None:
                    return child_node

        return structural_root

    def _v6_18_reasoning_root_node_id(self) -> str:
        reasoning_root = self._v6_18_reasoning_root_node()

        if reasoning_root is None:
            return ""

        return getattr(reasoning_root, "objective_node_id", "") or ""

    def _v6_18_latest_step_and_handler_metadata(
        self,
        result: Any,
    ) -> tuple[Any, dict[str, Any]]:
        selected_step = getattr(result, "selected_step", None)
        handler_metadata: dict[str, Any] = {}

        loop_report = getattr(result, "loop_run_report", None)
        one_step_results = list(getattr(loop_report, "one_step_results", []) or [])

        if one_step_results:
            one_step_result = one_step_results[-1]

            if selected_step is None:
                selected_step = getattr(one_step_result, "selected_step", None)

            execution_result = getattr(one_step_result, "execution_result", None)

            if selected_step is None and execution_result is not None:
                selected_step = getattr(execution_result, "executed_step", None)

            handler_result = (
                getattr(execution_result, "handler_result", None)
                if execution_result is not None
                else None
            )
            raw_metadata = (
                getattr(handler_result, "metadata", {})
                if handler_result is not None
                else {}
            ) or {}

            if isinstance(raw_metadata, dict):
                handler_metadata = dict(raw_metadata)

        return selected_step, handler_metadata

    def _v6_18_first_ref_id(self, refs: Any) -> str:
        for ref in list(refs or []):
            if isinstance(ref, dict):
                ref_id = _v6_17_clean_text(ref.get("ref_id", ""))
            else:
                ref_id = _v6_17_clean_text(getattr(ref, "ref_id", ""))

            if ref_id:
                return ref_id

        return ""

    def _v6_19_story_outline_child_nodes(
        self,
        story_outline_node: Any,
    ) -> list[Any]:
        tree = self.map_panel.tree

        if tree is None or story_outline_node is None:
            return []

        child_nodes: list[Any] = []

        for child_id in list(
            getattr(story_outline_node, "child_objective_node_ids", []) or []
        ):
            child_node = tree.nodes_by_id.get(child_id)

            if child_node is not None:
                child_nodes.append(child_node)

        return child_nodes

    def _v6_19_story_outline_child_labels(
        self,
        story_outline_node: Any,
    ) -> list[str]:
        return [
            str(getattr(child_node, "label", "") or "").strip()
            for child_node in self._v6_19_story_outline_child_nodes(story_outline_node)
            if str(getattr(child_node, "label", "") or "").strip()
        ]

    def _v6_19_update_latest_seed_check_history(
        self,
        *,
        seed_node: Any,
        result_ref: str,
        stop_reason: str = "seed_check_complete",
        extra: Optional[dict[str, Any]] = None,
    ) -> None:
        seed_node_id = getattr(seed_node, "objective_node_id", "") or ""
        seed_label = getattr(seed_node, "label", "") or "Seed"

        if not self.global_session_history:
            return

        latest_history = self.global_session_history[-1]

        if not isinstance(latest_history, dict):
            return

        if latest_history.get("step_type") != "seed_check":
            return

        latest_history["node_id"] = seed_node_id
        latest_history["node_label"] = seed_label
        latest_history["result_ref"] = result_ref
        latest_history["stop_reason"] = stop_reason

        if extra:
            latest_history.update(dict(extra))

        latest_history.update(self._v7_15_seed_maturity_context())

    def _v6_19_restore_runtime_after_seed_check(
        self,
        *,
        root_child_node_id: str,
        result_ref: str,
    ) -> None:
        if not root_child_node_id:
            self.runtime_child_question_plan = None
            return

        root_child_workflow = self.workflow_by_node_id.get(root_child_node_id)

        if root_child_workflow is None:
            self.runtime_child_question_plan = None
            return

        workflow_metadata = dict(
            getattr(root_child_workflow, "metadata", {}) or {}
        )
        workflow_metadata["v6_18_returned_from_seed_check"] = True
        workflow_metadata["v6_18_seed_check_result_ref"] = result_ref
        workflow_metadata["v6_19_returned_from_seed_conductor"] = True

        if hasattr(root_child_workflow, "__dataclass_fields__"):
            try:
                root_child_workflow = replace(
                    root_child_workflow,
                    complete_prerequisite_count=0,
                    pending_prerequisite_count=0,
                    ready_to_answer_uphill=False,
                    metadata=workflow_metadata,
                )
            except TypeError:
                pass
        else:
            try:
                setattr(root_child_workflow, "metadata", workflow_metadata)
                setattr(root_child_workflow, "complete_prerequisite_count", 0)
                setattr(root_child_workflow, "pending_prerequisite_count", 0)
                setattr(root_child_workflow, "ready_to_answer_uphill", False)
            except Exception:
                pass

        self.workflow_by_node_id[root_child_node_id] = root_child_workflow
        self.runtime_workflow = root_child_workflow
        self.active_node_id = root_child_node_id

        self.step_carryforward_state = make_initial_step_carryforward_state(
            workflow=root_child_workflow,
            objective_tree=self.map_panel.tree,
        )

        self.runtime_child_question_plan = None
        self.runtime_pending_leaf_task_ids = []
        self.runtime_cycle_count += 1
        self._seed_next_cycle()

    def _run_seed_conductor_provider_call(
        self,
        *,
        seed_node_id: str,
        story_outline_node_id: str,
        root_child_node_id: str,
        root_child_node_label: str,
        ready_answer_id: str,
        seed_check_count: int,
        child_contribution_index: list[dict[str, Any]],
        config: Any,
    ) -> dict[str, Any]:
        tree = self.map_panel.tree

        seed_node = (
            tree.nodes_by_id.get(seed_node_id)
            if tree is not None and seed_node_id
            else None
        )
        story_outline_node = (
            tree.nodes_by_id.get(story_outline_node_id)
            if tree is not None and story_outline_node_id
            else None
        )

        if seed_node is None:
            return {
                "succeeded": False,
                "blocking_flags": ["v6_19_missing_seed_node"],
                "warning_flags": [],
                "raw_text": "",
                "root_child_node_id": root_child_node_id,
                "root_child_node_label": root_child_node_label,
                "ready_answer_id": ready_answer_id,
                "v6_19_seed_conductor": True,
            }

        if story_outline_node is None:
            return {
                "succeeded": False,
                "blocking_flags": ["v6_19_missing_story_outline_node"],
                "warning_flags": [],
                "raw_text": "",
                "root_child_node_id": root_child_node_id,
                "root_child_node_label": root_child_node_label,
                "ready_answer_id": ready_answer_id,
                "v6_19_seed_conductor": True,
            }

        child_nodes = self._v6_19_story_outline_child_nodes(story_outline_node)
        child_labels = self._v6_19_story_outline_child_labels(story_outline_node)
        existing_children_snapshot = _v7_10_1_seed_prompt_existing_children_snapshot(
            child_nodes=child_nodes,
            tree=tree,
        )

        reasoning_anchor_packet = (
            self._v8_8_reasoning_anchor_packet()
        )
        reasoning_anchor_text = _v6_17_clean_text(
            reasoning_anchor_packet.get(
                "anchor_text",
                "",
            )
        )

        if not bool(
            reasoning_anchor_packet.get(
                "available",
                False,
            )
        ):
            return {
                "succeeded": False,
                "blocking_flags": list(
                    reasoning_anchor_packet.get(
                        "blocking_flags",
                        [],
                    )
                    or [
                        "v8_8_seed_conductor_anchor_unavailable"
                    ]
                ),
                "warning_flags": list(
                    reasoning_anchor_packet.get(
                        "warning_flags",
                        [],
                    )
                    or []
                ),
                "raw_text": "",
                "prompt_text": "",
                "prompt_record": {},
                "v7_10_1_branch_existing_children_snapshots": (
                    existing_children_snapshot
                ),
                "v7_10_1_prompt_flags_present": {},
                "root_child_node_id": root_child_node_id,
                "root_child_node_label": (
                    root_child_node_label
                ),
                "ready_answer_id": ready_answer_id,
                "seed_check_count": seed_check_count,
                "v6_19_seed_conductor": True,
                "v8_8_reasoning_anchor_required": True,
                "v8_8_reasoning_anchor_present": False,
                "v8_8_reasoning_anchor_packet": dict(
                    reasoning_anchor_packet
                ),
                "v8_8_seed_provider_call_suppressed": True,
            }

        prompt_result = build_seed_conductor_prompt(
            seed_node=seed_node,
            story_outline_node=story_outline_node,
            child_nodes=child_nodes,
            child_contribution_index=list(child_contribution_index or []),
            seed_check_count=seed_check_count,
            artifact_type="a structured artifact",
            objective_tree=tree,
            reasoning_anchor=reasoning_anchor_text,
        )
        prompt_blockers = validate_crankshaft_prompt_build_result(prompt_result)

        if prompt_blockers:
            return {
                "succeeded": False,
                "blocking_flags": [f"prompt:{flag}" for flag in prompt_blockers],
                "warning_flags": list(prompt_result.warning_flags),
                "raw_text": "",
                "prompt_text": prompt_result.prompt_text,
                "prompt_record": prompt_result.prompt_record.to_dict(),
                "v7_10_1_branch_existing_children_snapshots": existing_children_snapshot,
                "v7_10_1_prompt_flags_present": (
                    _v7_10_1_prompt_flags_present(prompt_result.prompt_record)
                ),
                "root_child_node_id": root_child_node_id,
                "root_child_node_label": root_child_node_label,
                "ready_answer_id": ready_answer_id,
                "v6_19_seed_conductor": True,
            }

        # V8.8 diagnostic visibility:
        # Validation succeeded, so this exact Seed WEIGH prompt contains the
        # fixed Reasoning Anchor and is about to be sent to the provider.
        self.v8_8_reasoning_anchor_decision_records.append(
            {
                "v8_8_reasoning_anchor_decision_reference": True,
                "decision_point_type": "seed_weigh",
                "anchor_present": bool(
                    reasoning_anchor_text
                ),
                "anchor_commitment_id": _v6_17_clean_text(
                    reasoning_anchor_packet.get(
                        "commitment_id",
                        "",
                    )
                ),
                "anchor_text_chars": len(
                    reasoning_anchor_text
                ),
                "seed_node_id": seed_node_id,
                "story_outline_node_id": (
                    story_outline_node_id
                ),
                "seed_check_count": int(
                    seed_check_count or 0
                ),
                "global_step_count": int(
                    self.global_step_count or 0
                ),
                "runtime_cycle_count": int(
                    self.runtime_cycle_count or 0
                ),
                "prompt_validated": True,
                "provider_call_pending": True,
                "retrieval_mode": (
                    "fixed_node_key_exact_match"
                ),
                "reads_broad_trunk": False,
                "uses_similarity_search_for_anchor": False,
            }
        )

        bridge_result = call_provider_bridge(
            prompt=prompt_result.prompt_text,
            config=config,
            context={
                "v6_19_seed_conductor": True,
                "v5_45_decision_point": "seed_conductor",
                "seed_node_id": seed_node_id,
                "seed_node_label": getattr(seed_node, "label", seed_node_id),
                "story_outline_node_id": story_outline_node_id,
                "story_outline_node_label": getattr(
                    story_outline_node,
                    "label",
                    story_outline_node_id,
                ),
                "ready_answer_id": ready_answer_id,
                "seed_check_count": seed_check_count,
                "v8_8_reasoning_anchor_present": True,
                "v8_8_reasoning_anchor_commitment_id": (
                    reasoning_anchor_packet.get(
                        "commitment_id",
                        "",
                    )
                ),
                "v8_8_reasoning_anchor_retrieval_mode": (
                    "fixed_node_key_exact_match"
                ),
                "v8_8_seed_weigh_anchor_checked": True,
                "v8_8_seed_reads_broad_trunk": False,
                "v8_8_seed_uses_similarity_search_for_anchor": False,
            },
            prompt_ref=f"v6_19_seed_conductor_prompt_{seed_node_id}_{seed_check_count}",
            output_ref=f"v6_19_seed_conductor_output_{seed_node_id}_{seed_check_count}",
        )
        bridge_blockers = validate_provider_bridge_result(bridge_result)

        provider_result = getattr(bridge_result, "provider_result", None)
        raw_text = (
            _provider_result_text_for_seed(provider_result)
            or _provider_result_text_for_seed(bridge_result)
        )
        parse_result = _parse_seed_conductor_output(
            raw_text,
            story_outline_child_labels=child_labels,
        )

        blocking_flags: list[str] = []
        warning_flags: list[str] = list(getattr(bridge_result, "warning_flags", []) or [])

        if bridge_blockers:
            blocking_flags.extend(
                f"bridge_validation:{flag}"
                for flag in bridge_blockers
            )

        if getattr(bridge_result, "status", "") != CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS:
            blocking_flags.append(
                f"provider_bridge_status:{getattr(bridge_result, 'status', 'unknown')}"
            )
            blocking_flags.extend(
                list(getattr(bridge_result, "blocking_flags", []) or [])
            )

        if not bool(parse_result.get("succeeded", False)):
            blocking_flags.extend(
                f"parse:{flag}"
                for flag in list(parse_result.get("blocking_flags", []) or [])
            )

        return {
            "succeeded": not blocking_flags,
            "blocking_flags": blocking_flags,
            "warning_flags": warning_flags,
            "raw_text": raw_text,
            "prompt_text": prompt_result.prompt_text,
            "prompt_record": prompt_result.prompt_record.to_dict(),
            "v7_10_1_branch_existing_children_snapshots": existing_children_snapshot,
            "v7_10_1_prompt_flags_present": (
                _v7_10_1_prompt_flags_present(prompt_result.prompt_record)
            ),
            "provider_bridge_result": (
                bridge_result.to_dict()
                if hasattr(bridge_result, "to_dict")
                else {}
            ),
            "parse_result": parse_result,
            "target_branch": parse_result.get("target_branch", ""),
            "target_child": parse_result.get("target_child", ""),
            "proposed_children": list(parse_result.get("proposed_children", []) or []),
            "child_count": int(parse_result.get("child_count", 0) or 0),
            "v7_11_weigh_outcome": parse_result.get("v7_11_weigh_outcome", ""),
            "v7_11_seed_mature_no_growth": bool(
                parse_result.get("v7_11_seed_mature_no_growth", False)
            ),
            "v7_11_mature_reason": parse_result.get("v7_11_mature_reason", ""),
            "v7_12_subdivide_existing_child_target_label": parse_result.get(
                "v7_12_subdivide_existing_child_target_label",
                "",
            ),
            "root_child_node_id": root_child_node_id,
            "root_child_node_label": root_child_node_label,
            "ready_answer_id": ready_answer_id,
            "seed_check_count": seed_check_count,
            "v6_19_seed_conductor": True,
            "v8_8_reasoning_anchor_required": True,
            "v8_8_reasoning_anchor_present": True,
            "v8_8_reasoning_anchor_text": (
                reasoning_anchor_text
            ),
            "v8_8_reasoning_anchor_commitment_id": (
                reasoning_anchor_packet.get(
                    "commitment_id",
                    "",
                )
            ),
            "v8_8_reasoning_anchor_packet": dict(
                reasoning_anchor_packet
            ),
            "v8_8_seed_weigh_anchor_checked": True,
            "v8_8_seed_anchor_retrieval_mode": (
                "fixed_node_key_exact_match"
            ),
            "v8_8_seed_anchor_reads_broad_trunk": False,
            "v8_8_seed_anchor_uses_similarity_search": False,
        }

    def _apply_seed_conductor_payload(self, payload: dict[str, Any]) -> int:
        tree = self.map_panel.tree
        payload["v7_11_apply_blocking_flags"] = []
        payload["v7_11_deepen_target_child"] = None

        if tree is None:
            payload["v7_11_apply_blocking_flags"] = ["v7_11_missing_tree"]
            return 0

        story_outline_node = self._v6_18_reasoning_root_node()

        if story_outline_node is None:
            payload["v7_11_apply_blocking_flags"] = [
                "v7_11_missing_reasoning_root"
            ]
            return 0

        parse_result = payload.get("parse_result", {}) or {}

        if not isinstance(parse_result, dict):
            parse_result = {}

        weigh_outcome = _v6_19_normalize_seed_label(
            payload.get("v7_11_weigh_outcome", "")
            or parse_result.get("v7_11_weigh_outcome", "")
        )

        if bool(
            payload.get("v7_11_seed_mature_no_growth", False)
            or parse_result.get("v7_11_seed_mature_no_growth", False)
        ):
            payload["v7_11_weigh_outcome"] = "MATURE"
            payload["v7_11_seed_mature_no_growth"] = True
            return 0

        if weigh_outcome not in {"SUBDIVIDE_EXISTING_CHILD", "WIDEN"}:
            payload["v7_11_apply_blocking_flags"] = [
                "v7_12_apply_missing_or_invalid_weigh_outcome"
            ]
            return 0

        payload["v7_11_weigh_outcome"] = weigh_outcome

        target_branch = _v6_19_normalize_seed_label(
            payload.get("target_branch", "")
        )

        if not target_branch:
            payload["v7_11_apply_blocking_flags"] = [
                "v7_11_apply_missing_target_branch"
            ]
            return 0

        target_node = None
        target_label = ""

        for child_node in self._v6_19_story_outline_child_nodes(story_outline_node):
            child_label = getattr(child_node, "label", "") or ""

            if _v6_19_normalize_seed_label(child_label) == target_branch:
                target_node = child_node
                target_label = child_label
                break

        if target_node is None:
            payload["v7_11_apply_blocking_flags"] = [
                "v7_11_apply_unknown_target_branch"
            ]
            return 0

        target_metadata = self._v6_22_node_metadata_ref(target_node)
        target_state = _v6_17_clean_text(
            target_metadata.get(BRANCH_COMPLETION_STATE_KEY, "")
        )

        if target_state != BRANCH_COMPLETION_STATE_CONTRIBUTED:
            target_metadata["v6_22_seed_apply_blocked_state"] = target_state
            payload["v7_11_apply_blocking_flags"] = [
                "v7_11_apply_target_branch_not_contributed"
            ]
            return 0

        target_child_ids = list(
            getattr(target_node, "child_objective_node_ids", []) or []
        )
        target_child_by_normalized_label: dict[str, Any] = {}

        for target_child_id in target_child_ids:
            target_child_node = tree.nodes_by_id.get(target_child_id)

            if target_child_node is None:
                continue

            target_child_label = _v6_19_normalize_seed_label(
                getattr(target_child_node, "label", target_child_id)
            )

            if target_child_label:
                target_child_by_normalized_label[target_child_label] = (
                    target_child_node
                )

            target_child_metadata = self._v6_22_node_metadata_ref(target_child_node)
            target_child_state = _v6_17_clean_text(
                target_child_metadata.get(BRANCH_COMPLETION_STATE_KEY, "")
            )

            if target_child_state == BRANCH_COMPLETION_STATE_SEEDED:
                target_metadata["v6_22_seed_apply_blocked_pending_depth"] = True
                target_metadata["v6_22_seed_apply_blocked_child_node_id"] = (
                    target_child_id
                )
                payload["v7_11_apply_blocking_flags"] = [
                    "v7_11_apply_target_branch_has_pending_depth"
                ]
                return 0

        target_metadata["v6_22_seed_apply_checked"] = True
        target_metadata["v6_22_seed_apply_existing_child_count"] = len(
            target_child_ids
        )
        target_metadata["v7_11_seed_apply_weigh_outcome"] = weigh_outcome

        target_direct_child_count = _v7_13_direct_child_count(target_node)
        target_width_saturated = _v7_13_branch_width_saturated(target_node)
        target_metadata["v7_13_branch_width_cap"] = V7_13_BRANCH_WIDTH_CAP
        target_metadata["v7_13_direct_child_count"] = target_direct_child_count
        target_metadata["v7_13_width_status"] = (
            "saturated" if target_width_saturated else "open"
        )
        payload["v7_13_branch_width_cap"] = V7_13_BRANCH_WIDTH_CAP
        payload["v7_13_target_branch_direct_child_count"] = (
            target_direct_child_count
        )
        payload["v7_13_target_branch_width_status"] = (
            "saturated" if target_width_saturated else "open"
        )

        if weigh_outcome == "WIDEN" and target_width_saturated:
            payload["v7_11_apply_blocking_flags"] = [
                "v7_13_widen_blocked_branch_width_saturated"
            ]
            target_metadata["v7_13_widen_blocked_branch_width_saturated"] = True
            target_metadata["v7_13_widen_blocked_direct_child_count"] = (
                target_direct_child_count
            )
            return 0

        target_recursive_pending_report = (
            self._v7_15_branch_recursive_pending_depth_report(
                node=target_node,
                tree=tree,
            )
        )
        target_recursive_pending_depth = bool(
            target_recursive_pending_report.get(
                "has_recursive_pending_depth",
                False,
            )
        )
        target_metadata["v8_1_3_6_recursive_pending_depth_checked"] = True
        target_metadata["v8_1_3_6_recursive_pending_depth"] = (
            target_recursive_pending_depth
        )
        target_metadata["v8_1_3_6_pending_descendant_count"] = int(
            target_recursive_pending_report.get("pending_descendant_count", 0)
            or 0
        )
        payload["v8_1_3_6_recursive_pending_depth_checked"] = True
        payload["v8_1_3_6_target_recursive_pending_depth"] = (
            target_recursive_pending_depth
        )
        payload["v8_1_3_6_target_pending_descendant_count"] = int(
            target_recursive_pending_report.get("pending_descendant_count", 0)
            or 0
        )
        payload["v8_1_3_6_target_pending_descendants"] = list(
            target_recursive_pending_report.get("pending_descendants", []) or []
        )

        if weigh_outcome == "WIDEN" and target_recursive_pending_depth:
            payload["v7_11_apply_blocking_flags"] = [
                "v7_15_widen_blocked_branch_recursive_pending_depth"
            ]
            target_metadata[
                "v7_15_widen_blocked_branch_recursive_pending_depth"
            ] = True
            target_metadata[
                "v7_15_widen_blocked_pending_descendant_count"
            ] = int(
                target_recursive_pending_report.get("pending_descendant_count", 0)
                or 0
            )
            target_metadata[
                "v7_15_widen_blocked_pending_descendants"
            ] = list(
                target_recursive_pending_report.get("pending_descendants", [])
                or []
            )
            return 0

        apply_parent_node = target_node
        apply_parent_label = target_label or target_branch
        apply_parent_id = getattr(target_node, "objective_node_id", "")

        if weigh_outcome == "SUBDIVIDE_EXISTING_CHILD":
            target_child_label = _v6_19_normalize_seed_label(
                payload.get("target_child", "")
                or payload.get("v7_12_subdivide_existing_child_target_label", "")
                or parse_result.get("target_child", "")
                or parse_result.get("v7_12_subdivide_existing_child_target_label", "")
            )

            if _v6_19_is_degenerate_seed_label(target_child_label):
                payload["v7_11_apply_blocking_flags"] = [
                    "v7_11_deepen_missing_target_child"
                ]
                return 0

            apply_parent_node = target_child_by_normalized_label.get(
                target_child_label
            )

            if apply_parent_node is None:
                payload["v7_11_apply_blocking_flags"] = [
                    "v7_12_subdivide_existing_child_unresolvable_target_child"
                ]
                payload["v7_12_subdivide_existing_child_target_label"] = (
                    target_child_label
                )
                target_metadata[
                    "v7_12_subdivide_existing_child_unresolvable_target_child"
                ] = target_child_label
                return 0

            apply_parent_label = getattr(
                apply_parent_node,
                "label",
                target_child_label,
            )
            apply_parent_id = getattr(
                apply_parent_node,
                "objective_node_id",
                "",
            )
            subdivide_target_record = {
                "node_id": apply_parent_id,
                "label": apply_parent_label,
            }

            payload["v7_12_subdivide_existing_child_target"] = dict(
                subdivide_target_record
            )
            payload["v7_12_subdivide_existing_child_target_label"] = (
                target_child_label
            )

            # Legacy diagnostic aliases retained for old corpse readers/tests.
            payload["v7_11_deepen_target_child"] = dict(subdivide_target_record)
            payload["v7_11_deepen_target_child_label"] = target_child_label

            target_metadata["v7_12_last_subdivide_existing_child_target_node_id"] = (
                apply_parent_id
            )
            target_metadata["v7_12_last_subdivide_existing_child_target_label"] = (
                apply_parent_label
            )

        apply_parent_metadata = self._v6_22_node_metadata_ref(apply_parent_node)
        apply_parent_child_ids = list(
            getattr(apply_parent_node, "child_objective_node_ids", []) or []
        )
        existing_child_labels: set[str] = set()

        for apply_child_id in apply_parent_child_ids:
            apply_child_node = tree.nodes_by_id.get(apply_child_id)

            if apply_child_node is None:
                continue

            apply_child_label = _v6_19_normalize_seed_label(
                getattr(apply_child_node, "label", apply_child_id)
            )

            if apply_child_label:
                existing_child_labels.add(apply_child_label)

            apply_child_metadata = self._v6_22_node_metadata_ref(apply_child_node)
            apply_child_state = _v6_17_clean_text(
                apply_child_metadata.get(BRANCH_COMPLETION_STATE_KEY, "")
            )

            if apply_child_state == BRANCH_COMPLETION_STATE_SEEDED:
                apply_parent_metadata["v7_11_seed_apply_blocked_pending_depth"] = True
                apply_parent_metadata["v7_11_seed_apply_blocked_child_node_id"] = (
                    apply_child_id
                )
                payload["v7_11_apply_blocking_flags"] = [
                    "v7_11_apply_parent_has_pending_depth"
                ]
                return 0

        apply_parent_metadata["v7_11_seed_apply_checked"] = True
        apply_parent_metadata["v7_11_seed_apply_weigh_outcome"] = weigh_outcome
        apply_parent_metadata["v7_11_seed_apply_existing_child_count"] = len(
            apply_parent_child_ids
        )

        proposed_children = list(payload.get("proposed_children", []) or [])

        if weigh_outcome == "SUBDIVIDE_EXISTING_CHILD":
            distinct_new_subdivide_labels: list[str] = []
            seen_subdivide_labels: set[str] = set()

            for child in proposed_children:
                if not isinstance(child, dict):
                    continue

                label = _v6_19_normalize_seed_label(child.get("label", ""))

                if not label:
                    continue

                if label in seen_subdivide_labels or label in existing_child_labels:
                    continue

                seen_subdivide_labels.add(label)
                distinct_new_subdivide_labels.append(label)

            projected_direct_child_count = (
                len(apply_parent_child_ids)
                + len(distinct_new_subdivide_labels)
            )

            payload["v7_13_subdivide_distinct_new_child_count"] = len(
                distinct_new_subdivide_labels
            )
            payload["v7_13_subdivide_projected_direct_child_count"] = (
                projected_direct_child_count
            )
            apply_parent_metadata[
                "v7_13_subdivide_projected_direct_child_count"
            ] = projected_direct_child_count

            if projected_direct_child_count > V7_13_BRANCH_WIDTH_CAP:
                payload["v7_11_apply_blocking_flags"] = [
                    "v7_13_subdivide_blocked_target_child_width_saturated"
                ]
                apply_parent_metadata[
                    "v7_13_subdivide_blocked_target_child_width_saturated"
                ] = True
                apply_parent_metadata["v7_13_branch_width_cap"] = (
                    V7_13_BRANCH_WIDTH_CAP
                )
                apply_parent_metadata["v7_13_existing_direct_child_count"] = (
                    len(apply_parent_child_ids)
                )
                apply_parent_metadata[
                    "v7_13_subdivide_distinct_new_child_count"
                ] = len(distinct_new_subdivide_labels)
                return 0

        if weigh_outcome == "WIDEN":
            distinct_new_widen_labels: list[str] = []
            seen_widen_labels: set[str] = set()
            descendant_existing_labels = (
                self._v8_1_3_6_descendant_normalized_labels(
                    node=apply_parent_node,
                    tree=tree,
                )
            )
            descendant_duplicate_labels: list[str] = []

            for child in proposed_children:
                if not isinstance(child, dict):
                    continue

                label = _v6_19_normalize_seed_label(child.get("label", ""))

                if not label:
                    continue

                if label in seen_widen_labels or label in existing_child_labels:
                    continue

                if label in descendant_existing_labels:
                    descendant_duplicate_labels.append(label)
                    continue

                seen_widen_labels.add(label)
                distinct_new_widen_labels.append(label)

            if descendant_duplicate_labels:
                payload["v7_11_apply_blocking_flags"] = [
                    "v8_1_3_6_widen_blocked_descendant_duplicate_label"
                ]
                payload["v8_1_3_6_descendant_duplicate_labels"] = sorted(
                    set(descendant_duplicate_labels)
                )
                apply_parent_metadata[
                    "v8_1_3_6_widen_blocked_descendant_duplicate_label"
                ] = True
                apply_parent_metadata[
                    "v8_1_3_6_descendant_duplicate_labels"
                ] = sorted(set(descendant_duplicate_labels))
                return 0

            projected_direct_child_count = (
                len(apply_parent_child_ids)
                + len(distinct_new_widen_labels)
            )

            payload["v7_13_widen_distinct_new_child_count"] = len(
                distinct_new_widen_labels
            )
            payload["v7_13_widen_projected_direct_child_count"] = (
                projected_direct_child_count
            )
            apply_parent_metadata["v7_13_widen_projected_direct_child_count"] = (
                projected_direct_child_count
            )

            if projected_direct_child_count > V7_13_BRANCH_WIDTH_CAP:
                payload["v7_11_apply_blocking_flags"] = [
                    "v7_13_widen_blocked_branch_width_saturated"
                ]
                apply_parent_metadata[
                    "v7_13_widen_blocked_branch_width_saturated"
                ] = True
                apply_parent_metadata["v7_13_branch_width_cap"] = (
                    V7_13_BRANCH_WIDTH_CAP
                )
                apply_parent_metadata["v7_13_existing_direct_child_count"] = (
                    len(apply_parent_child_ids)
                )
                return 0

        added_count = 0
        seen_labels: set[str] = set()

        for index, child in enumerate(proposed_children, start=1):
            if not isinstance(child, dict):
                continue

            label = _v6_19_normalize_seed_label(child.get("label", ""))
            purpose = _v6_17_clean_text(child.get("purpose", ""))

            if not label:
                continue

            if label in seen_labels:
                continue

            if label in existing_child_labels:
                continue

            seen_labels.add(label)

            try:
                tree.add_child_node(
                    parent_objective_node_id=apply_parent_id,
                    label=label,
                    description=purpose or label,
                    status=OBJECTIVE_NODE_STATUS_PROPOSED,
                    created_by=CRANKSHAFT_UI_VERSION,
                    notes=(
                        "V7.11 Seed conductor child. Structure only; "
                        "centralized Seed growth path."
                    ),
                    metadata={
                        "organic_growth_enabled": False,
                        "v6_17_seed_exempt": True,
                        "v6_19_seed_conductor_child": True,
                        "v6_19_seed_conductor_result": True,
                        "v6_19_seed_parent_label": apply_parent_label,
                        "v6_19_seed_parent_node_id": apply_parent_id,
                        "v6_19_seed_child_index": index,
                        "v6_19_structure_only": True,
                        "v7_11_seed_nucleus_rewrite_child": True,
                        "v7_11_weigh_outcome": weigh_outcome,
                        "v7_11_seed_growth_parent_branch_label": (
                            target_label or target_branch
                        ),
                        "v7_11_seed_growth_parent_branch_node_id": getattr(
                            target_node,
                            "objective_node_id",
                            "",
                        ),
                        "v7_12_subdivide_existing_child_target_node_id": (
                            apply_parent_id
                            if weigh_outcome == "SUBDIVIDE_EXISTING_CHILD"
                            else ""
                        ),
                        "v7_12_subdivide_existing_child_target_label": (
                            apply_parent_label
                            if weigh_outcome == "SUBDIVIDE_EXISTING_CHILD"
                            else ""
                        ),
                        BRANCH_COMPLETION_STATE_KEY: BRANCH_COMPLETION_STATE_SEEDED,
                    },
                )
            except ObjectiveTreeWidthCapExceeded as exc:
                payload["v7_11_apply_blocking_flags"] = [
                    "v7_13_universal_width_cap_blocked"
                ]
                apply_parent_metadata["v7_13_universal_width_cap_blocked"] = True
                apply_parent_metadata["v7_13_universal_width_cap_message"] = str(exc)
                apply_parent_metadata["v7_13_branch_width_cap"] = (
                    V7_13_BRANCH_WIDTH_CAP
                )
                apply_parent_metadata["v7_13_existing_direct_child_count"] = (
                    len(apply_parent_child_ids)
                )
                return added_count

            added_count += 1

        if added_count <= 0:
            payload["v7_11_apply_blocking_flags"] = [
                "v7_11_apply_added_zero_children"
            ]

        return added_count
    def _start_seed_conductor_worker(
        self,
        *,
        seed_node_id: str,
        story_outline_node_id: str,
        root_child_node_id: str,
        root_child_node_label: str,
        ready_answer_id: str,
        seed_check_count: int,
    ) -> bool:
        if self.live_call_running:
            return True

        if not self._live_provider_enabled_for_runtime():
            return False

        run_kwargs = {
            "seed_node_id": seed_node_id,
            "story_outline_node_id": story_outline_node_id,
            "root_child_node_id": root_child_node_id,
            "root_child_node_label": root_child_node_label,
            "ready_answer_id": ready_answer_id,
            "seed_check_count": seed_check_count,
            "child_contribution_index": list(self.child_contribution_index or []),
            "config": self._live_provider_runtime_config(),
        }

        self.pending_seed_conductor_context = dict(run_kwargs)

        self.live_step_thread = QThread(self)
        self.live_step_worker = CrankshaftLiveStepWorker(
            run_callable=self._run_seed_conductor_provider_call,
            run_kwargs=run_kwargs,
        )
        self.live_step_worker.moveToThread(self.live_step_thread)

        self.live_step_thread.started.connect(self.live_step_worker.run)
        self.live_step_worker.finished.connect(self._handle_seed_conductor_finished)
        self.live_step_worker.failed.connect(self._handle_seed_conductor_failed)
        self.live_step_worker.finished.connect(self.live_step_thread.quit)
        self.live_step_worker.failed.connect(self.live_step_thread.quit)
        self.live_step_thread.finished.connect(self.live_step_worker.deleteLater)
        self.live_step_thread.finished.connect(self.live_step_thread.deleteLater)
        self.live_step_thread.finished.connect(self._clear_live_step_worker_refs)

        self._set_live_call_running(True)
        self.status_bar.show_running("V6.19 Seed conductor — waiting for qwen3.")
        self.live_step_thread.start()

        return True

    def _handle_seed_conductor_finished(self, payload: Any) -> None:
        self._set_live_call_running(False)

        seed_node = self._v6_18_seed_node()

        if seed_node is None:
            self.top_bar.stop_play_for_runtime_stop("blocked")
            self.status_bar.show_blocked(
                "V6.19 Seed conductor blocked — Seed node missing."
            )
            return

        seed_metadata = getattr(seed_node, "metadata", {}) or {}

        if not isinstance(seed_metadata, dict):
            seed_metadata = {}
            seed_node.metadata = seed_metadata

        if not isinstance(payload, dict):
            payload = {
                "succeeded": False,
                "blocking_flags": ["v6_19_invalid_seed_conductor_payload"],
                "warning_flags": [],
                "root_child_node_id": self.pending_seed_conductor_context.get(
                    "root_child_node_id",
                    "",
                ),
                "root_child_node_label": self.pending_seed_conductor_context.get(
                    "root_child_node_label",
                    "",
                ),
                "v6_19_seed_conductor": True,
            }

        self.latest_seed_conductor_result = dict(payload)

        root_child_node_id = _v6_17_clean_text(
            payload.get("root_child_node_id", "")
            or self.pending_seed_conductor_context.get("root_child_node_id", "")
        )
        blockers = list(payload.get("blocking_flags", []) or [])
        warnings = list(payload.get("warning_flags", []) or [])
        raw_text = _v6_17_clean_text(payload.get("raw_text", ""))
        pending_seed_context = dict(self.pending_seed_conductor_context or {})

        seed_metadata["v6_19_seed_conductor"] = True
        seed_metadata["v6_19_last_seed_conductor_global_step"] = self.global_step_count
        seed_metadata["v6_19_last_seed_conductor_ready_answer_id"] = _v6_17_clean_text(
            payload.get("ready_answer_id", "")
            or self.pending_seed_conductor_context.get("ready_answer_id", "")
        )
        seed_metadata["v6_19_last_seed_conductor_raw_response"] = raw_text[:2000]
        seed_metadata["v6_19_last_seed_conductor_blocking_flags"] = list(blockers)
        seed_metadata["v6_19_last_seed_conductor_warning_flags"] = list(warnings)

        if not bool(payload.get("succeeded", False)):
            reason = ", ".join(blockers or ["unknown_seed_conductor_failure"])
            maturity_reset = self._v8_1_reset_maturity_stability(reason=reason)
            seed_metadata["v6_18_seed_conducted"] = False
            seed_metadata["v6_19_seed_conducted"] = False
            seed_metadata["v6_19_last_seed_check_reason"] = reason
            seed_metadata["v6_19_children_added"] = 0
            seed_metadata["v8_1_maturity_stability_reset"] = True
            seed_metadata["v8_1_maturity_stability_reset_reason"] = reason

            self._v6_19_update_latest_seed_check_history(
                seed_node=seed_node,
                result_ref="seed_conductor_blocked",
                extra={
                    "v6_19_seed_conductor": True,
                    "seed_conducted": False,
                    "blocking_flags": list(blockers),
                    "warning_flags": list(warnings),
                    "v8_1_maturity_stability_reset": maturity_reset,
                    **_v7_10_1_seed_diagnostic_record(
                        payload=payload,
                        prompt_context=pending_seed_context,
                        apply_outcome="blocked",
                        apply_reason=reason,
                        children_added=0,
                    ),
                },
            )
            self._v6_19_restore_runtime_after_seed_check(
                root_child_node_id=root_child_node_id,
                result_ref="seed_conductor_blocked",
            )
            self.handle_refresh_requested(check_provider_status=False)

            if self._pause_for_runtime_step_limit_if_needed():
                return

            if self.top_bar.is_playing():
                self.top_bar.set_run_state("playing")
            else:
                self.top_bar.set_run_state("ready")

            self.status_bar.show_ready(
                "V6.19 Seed conductor did not grow this cycle — "
                + reason
            )
            return

        if bool(payload.get("v7_11_seed_mature_no_growth", False)):
            seed_metadata["seed_conductor_active"] = True
            seed_metadata["v6_18_seed_conducted"] = True
            seed_metadata["v6_19_seed_conducted"] = True
            seed_metadata["v6_19_target_branch"] = ""
            seed_metadata["v6_19_proposed_child_count"] = 0
            seed_metadata["v6_19_children_added"] = 0
            seed_metadata["v6_19_last_seed_check_reason"] = (
                "v7_11_seed_mature_no_growth"
            )
            seed_metadata["v7_11_weigh_outcome"] = "MATURE"
            seed_metadata["v7_11_seed_mature_no_growth"] = True
            seed_metadata["v7_11_mature_reason"] = _v6_17_clean_text(
                payload.get("v7_11_mature_reason", "")
            )

            self._v6_19_update_latest_seed_check_history(
                seed_node=seed_node,
                result_ref="seed_conductor_mature_no_growth",
                extra={
                    "v6_19_seed_conductor": True,
                    "seed_conducted": True,
                    "v6_19_children_added": 0,
                    "v7_11_weigh_outcome": "MATURE",
                    "v7_11_seed_mature_no_growth": True,
                    "v7_11_mature_reason": seed_metadata["v7_11_mature_reason"],
                    "blocking_flags": [],
                    "warning_flags": list(warnings),
                    **_v7_10_1_seed_diagnostic_record(
                        payload=payload,
                        prompt_context=pending_seed_context,
                        apply_outcome="mature_no_growth",
                        apply_reason=(
                            seed_metadata["v7_11_mature_reason"]
                            or "v7_11_seed_mature_no_growth"
                        ),
                        children_added=0,
                    ),
                },
            )
            self._v6_19_restore_runtime_after_seed_check(
                root_child_node_id=root_child_node_id,
                result_ref="seed_conductor_mature_no_growth",
            )
            self.handle_refresh_requested(check_provider_status=False)

            if self._pause_for_runtime_step_limit_if_needed():
                return

            if self.top_bar.is_playing():
                self.top_bar.set_run_state("playing")
            else:
                self.top_bar.set_run_state("ready")

            self.status_bar.show_ready(
                "V7.11 Seed conductor complete — no growth needed this cycle."
            )
            return

        added_count = self._apply_seed_conductor_payload(payload)

        seed_metadata["v6_19_target_branch"] = _v6_17_clean_text(
            payload.get("target_branch", "")
        )
        seed_metadata["v6_19_proposed_child_count"] = int(
            payload.get("child_count", 0) or 0
        )
        seed_metadata["v6_19_children_added"] = added_count
        seed_metadata["v7_11_weigh_outcome"] = _v6_17_clean_text(
            payload.get("v7_11_weigh_outcome", "")
        )
        seed_metadata["v7_11_seed_mature_no_growth"] = bool(
            payload.get("v7_11_seed_mature_no_growth", False)
        )
        seed_metadata["v7_11_deepen_target_child"] = (
            payload.get("v7_11_deepen_target_child", None)
        )
        seed_metadata["v7_11_deepen_target_child_label"] = _v6_17_clean_text(
            payload.get("v7_11_deepen_target_child_label", "")
        )
        seed_metadata["v7_11_apply_blocking_flags"] = list(
            payload.get("v7_11_apply_blocking_flags", []) or []
        )

        if added_count <= 0:
            apply_blocking_flags = list(
                payload.get("v7_11_apply_blocking_flags", []) or []
            )
            apply_reason = ", ".join(
                apply_blocking_flags
                or ["v6_19_apply_seed_conductor_payload_added_zero_children"]
            )
            maturity_reset = self._v8_1_reset_maturity_stability(
                reason=apply_reason
            )
            seed_metadata["v6_18_seed_conducted"] = False
            seed_metadata["v6_19_seed_conducted"] = False
            seed_metadata["v6_19_last_seed_check_reason"] = apply_reason
            seed_metadata["v8_1_maturity_stability_reset"] = True
            seed_metadata["v8_1_maturity_stability_reset_reason"] = apply_reason

            self._v6_19_update_latest_seed_check_history(
                seed_node=seed_node,
                result_ref="seed_conductor_apply_blocked",
                extra={
                    "v6_19_seed_conductor": True,
                    "seed_conducted": False,
                    "v6_19_children_added": 0,
                    "v7_11_weigh_outcome": seed_metadata["v7_11_weigh_outcome"],
                    "v7_11_deepen_target_child": seed_metadata[
                        "v7_11_deepen_target_child"
                    ],
                    "v7_11_deepen_target_child_label": seed_metadata[
                        "v7_11_deepen_target_child_label"
                    ],
                    "v7_11_apply_blocking_flags": apply_blocking_flags,
                    "blocking_flags": apply_blocking_flags
                    or [
                        "v6_19_apply_seed_conductor_payload_added_zero_children"
                    ],
                    "v8_1_maturity_stability_reset": maturity_reset,
                    **_v7_10_1_seed_diagnostic_record(
                        payload=payload,
                        prompt_context=pending_seed_context,
                        apply_outcome="apply_zero",
                        apply_reason=apply_reason,
                        children_added=0,
                    ),
                },
            )
            self._v6_19_restore_runtime_after_seed_check(
                root_child_node_id=root_child_node_id,
                result_ref="seed_conductor_apply_blocked",
            )
            self.handle_refresh_requested(check_provider_status=False)

            if self._pause_for_runtime_step_limit_if_needed():
                return

            if self.top_bar.is_playing():
                self.top_bar.set_run_state("playing")
            else:
                self.top_bar.set_run_state("ready")

            self.status_bar.show_ready(
                "V6.19 Seed conductor produced valid output, but added 0 children."
            )
            return

        maturity_reset = self._v8_1_reset_maturity_stability(
            reason="seed_conductor_added_children"
        )

        seed_metadata["seed_conductor_active"] = True
        seed_metadata["v6_18_seed_conducted"] = True
        seed_metadata["v6_19_seed_conducted"] = True
        seed_metadata["v6_19_last_seed_check_reason"] = "seed_conductor_success"
        seed_metadata["v8_1_maturity_stability_reset"] = True
        seed_metadata["v8_1_maturity_stability_reset_reason"] = (
            "seed_conductor_added_children"
        )

        self._v6_19_update_latest_seed_check_history(
            seed_node=seed_node,
            result_ref="seed_conductor_result",
                extra={
                    "v6_19_seed_conductor": True,
                    "seed_conducted": True,
                    "v6_19_children_added": added_count,
                    "v6_19_target_branch": seed_metadata["v6_19_target_branch"],
                    "v7_11_weigh_outcome": seed_metadata["v7_11_weigh_outcome"],
                    "v7_11_deepen_target_child": seed_metadata[
                        "v7_11_deepen_target_child"
                    ],
                    "v7_11_deepen_target_child_label": seed_metadata[
                        "v7_11_deepen_target_child_label"
                    ],
                    "v7_11_apply_blocking_flags": [],
                    "v8_1_maturity_stability_reset": maturity_reset,
                    **_v7_10_1_seed_diagnostic_record(
                        payload=payload,
                        prompt_context=pending_seed_context,
                        apply_outcome="success",
                        apply_reason="seed_conductor_success",
                        children_added=added_count,
                    ),
                },
        )
        self._v6_19_restore_runtime_after_seed_check(
            root_child_node_id=root_child_node_id,
            result_ref="seed_conductor_result",
        )
        self.handle_refresh_requested(check_provider_status=False)

        if self._pause_for_runtime_step_limit_if_needed():
            return

        if self.top_bar.is_playing():
            self.top_bar.set_run_state("playing")
        else:
            self.top_bar.set_run_state("ready")

        self.status_bar.show_ready(
            f"V6.19 Seed conductor complete — added {added_count} children."
        )

    def _handle_seed_conductor_failed(self, message: str) -> None:
        self._set_live_call_running(False)

        seed_node = self._v6_18_seed_node()

        if seed_node is not None:
            seed_metadata = getattr(seed_node, "metadata", {}) or {}

            if not isinstance(seed_metadata, dict):
                seed_metadata = {}
                seed_node.metadata = seed_metadata

            seed_metadata["v6_19_seed_conductor"] = True
            seed_metadata["v6_19_seed_conducted"] = False
            seed_metadata["v6_19_last_seed_check_reason"] = message
            seed_metadata["v6_19_children_added"] = 0

            self._v6_19_update_latest_seed_check_history(
                seed_node=seed_node,
                result_ref="seed_conductor_failed",
                extra={
                    "v6_19_seed_conductor": True,
                    "seed_conducted": False,
                    "blocking_flags": [message],
                    **_v7_10_1_seed_diagnostic_record(
                        payload={
                            "succeeded": False,
                            "blocking_flags": [message],
                            "warning_flags": [],
                            "raw_text": "",
                        },
                        prompt_context=dict(
                            self.pending_seed_conductor_context or {}
                        ),
                        apply_outcome="failed",
                        apply_reason=message,
                        children_added=0,
                    ),
                },
            )

        self._v6_19_restore_runtime_after_seed_check(
            root_child_node_id=self.pending_seed_conductor_context.get(
                "root_child_node_id",
                "",
            ),
            result_ref="seed_conductor_failed",
        )
        self.handle_refresh_requested(check_provider_status=False)

        if self._pause_for_runtime_step_limit_if_needed():
            return

        if self.top_bar.is_playing():
            self.top_bar.set_run_state("playing")
        else:
            self.top_bar.set_run_state("ready")

        self.status_bar.show_ready(
            f"V6.19 Seed conductor failed before provider result: {message}"
        )

    def _handle_v6_18_seed_check_result_if_needed(self, result: Any) -> bool:
        selected_step_type = _v6_17_clean_text(
            getattr(result, "selected_step_type", "")
        )
        result_ref = _v6_17_clean_text(getattr(result, "last_result_ref", ""))

        if (
            selected_step_type != "seed_check"
            and result_ref != "seed_check_stub_result"
        ):
            return False

        seed_node = self._v6_18_seed_node()

        if seed_node is None:
            return False

        seed_metadata = getattr(seed_node, "metadata", {}) or {}

        if not isinstance(seed_metadata, dict):
            seed_metadata = {}
            seed_node.metadata = seed_metadata

        story_outline_node = self._v6_18_reasoning_root_node()

        if story_outline_node is None:
            seed_metadata["v6_19_seed_conducted"] = False
            seed_metadata["v6_19_last_seed_check_reason"] = (
                "v6_19_missing_story_outline_node"
            )
            return True

        selected_step, handler_metadata = self._v6_18_latest_step_and_handler_metadata(
            result
        )
        step_metadata = (
            getattr(selected_step, "metadata", {})
            if selected_step is not None
            else {}
        ) or {}

        if not isinstance(step_metadata, dict):
            step_metadata = {}

        v6_22_seed_eligibility_context_keys = [
            "v6_22_seed_eligibility_checked",
            "v6_22_seed_branch_records",
            "v6_22_seed_depth_clear_contributed_branch_count",
            "v6_22_seed_depth_clear_contributed_branches",
            "v6_22_seed_pending_depth_branch_count",
            "v6_22_seed_pending_depth_branches",
        ]
        v6_22_seed_eligibility_context = {
            key: step_metadata.get(key)
            for key in v6_22_seed_eligibility_context_keys
            if key in step_metadata
        }

        if not v6_22_seed_eligibility_context:
            v6_22_seed_eligibility_context = (
                self._v6_22_seed_eligibility_snapshot()
            )

        ready_answer_id = (
            _v6_17_clean_text(handler_metadata.get("ready_answer_id", ""))
            or _v6_17_clean_text(step_metadata.get("v6_18_ready_answer_id", ""))
            or self._v6_18_first_ref_id(
                getattr(selected_step, "source_refs", [])
                if selected_step is not None
                else []
            )
        )

        root_child_node_id = (
            _v6_17_clean_text(handler_metadata.get("root_child_node_id", ""))
            or _v6_17_clean_text(
                step_metadata.get("v6_18_root_child_node_id", "")
            )
            or getattr(story_outline_node, "objective_node_id", "")
            or ""
        )
        root_child_node_label = (
            _v6_17_clean_text(handler_metadata.get("root_child_node_label", ""))
            or _v6_17_clean_text(
                step_metadata.get("v6_18_root_child_node_label", "")
            )
            or getattr(story_outline_node, "label", "")
            or "Story Outline"
        )

        prior_count = int(seed_metadata.get("v6_18_seed_check_count", 0) or 0)
        next_count = prior_count + 1

        seed_metadata["v6_18_seed_check_count"] = next_count
        seed_metadata["v6_18_last_seed_check_result_ref"] = (
            result_ref or "seed_check_stub_result"
        )
        seed_metadata["v6_18_last_seed_check_global_step"] = self.global_step_count
        seed_metadata["v6_18_last_seed_check_ready_answer_id"] = ready_answer_id
        seed_metadata["v6_18_last_seed_check_root_child_node_id"] = root_child_node_id
        seed_metadata["v6_18_last_seed_check_root_child_node_label"] = root_child_node_label
        seed_metadata["v6_18_seed_check_stub_result"] = False
        seed_metadata["v6_18_calls_live_provider"] = True
        seed_metadata["v6_18_mutates_objective_tree_structure"] = False
        seed_metadata["v6_18_creates_runtime_tasks"] = False
        seed_metadata["v6_19_seed_conductor"] = True
        seed_metadata["v6_19_seed_conductor_active_before_run"] = bool(
            seed_metadata.get("seed_conductor_active", False)
        )

        if v6_22_seed_eligibility_context:
            seed_metadata["v6_22_last_seed_eligibility_context"] = dict(
                v6_22_seed_eligibility_context
            )

            for key, value in v6_22_seed_eligibility_context.items():
                seed_metadata[key] = value

        v8_1_maturity_stability_reading = (
            self._v8_1_record_maturity_stability_reading(
                source="seed_check",
            )
        )

        self._v6_19_update_latest_seed_check_history(
            seed_node=seed_node,
            result_ref="seed_conductor_pending",
            extra={
                "v6_19_seed_conductor": True,
                "seed_conducted": False,
                "v8_1_maturity_stability_reading": (
                    v8_1_maturity_stability_reading
                ),
                **dict(v6_22_seed_eligibility_context or {}),
            },
        )

        stable_maturity_lock_report = (
            self._v8_1_3_7_stable_maturity_lock_report(
                maturity_stability_reading=v8_1_maturity_stability_reading,
            )
        )
        self.latest_v8_1_stable_maturity_lock_result = dict(
            stable_maturity_lock_report
        )
        seed_metadata["v8_1_3_7_stable_maturity_lock_result"] = dict(
            stable_maturity_lock_report
        )
        seed_metadata["v8_1_3_7_stable_maturity_locked"] = bool(
            stable_maturity_lock_report.get("locked", False)
        )

        if bool(stable_maturity_lock_report.get("locked", False)):
            seed_metadata["v6_18_calls_live_provider"] = False
            seed_metadata["v6_18_seed_conducted"] = False
            seed_metadata["v6_19_seed_conducted"] = False
            seed_metadata["v6_19_children_added"] = 0
            seed_metadata["v6_19_last_seed_check_reason"] = (
                "v8_1_3_7_stable_maturity_threshold_lock"
            )
            seed_metadata["v8_1_ready_for_manual_production_switch"] = True
            seed_metadata["v8_1_manual_production_switch_required"] = True
            seed_metadata[
                "v8_1_seed_growth_suppressed_by_stable_maturity_lock"
            ] = True

            stop_play = getattr(
                getattr(self, "top_bar", None),
                "stop_play_for_runtime_stop",
                None,
            )

            if callable(stop_play):
                stop_play("paused")

            self._v6_19_update_latest_seed_check_history(
                seed_node=seed_node,
                result_ref="v8_1_3_7_stable_maturity_threshold_lock",
                stop_reason="stable_recursive_maturity_threshold_met",
                extra={
                    "v6_19_seed_conductor": False,
                    "seed_conducted": False,
                    "v6_19_children_added": 0,
                    "v8_1_maturity_stability_reading": (
                        v8_1_maturity_stability_reading
                    ),
                    "v8_1_3_7_stable_maturity_lock": (
                        stable_maturity_lock_report
                    ),
                    "v8_1_ready_for_manual_production_switch": True,
                    "v8_1_manual_production_switch_required": True,
                    "v8_1_auto_switch_to_production": False,
                    "v8_1_seed_growth_suppressed_by_stable_maturity_lock": (
                        True
                    ),
                    **dict(v6_22_seed_eligibility_context or {}),
                },
            )
            self.handle_refresh_requested(check_provider_status=False)
            self.status_bar.show_ready(
                "Stable recursive maturity reached — Root growth locked. "
                "Save/inspect corpse, then manually Switch to Production."
            )
            return True

        seed_node_id = getattr(seed_node, "objective_node_id", "") or ""
        story_outline_node_id = (
            getattr(story_outline_node, "objective_node_id", "") or ""
        )

        if not self._live_provider_enabled_for_runtime():
            seed_metadata["v6_18_seed_conducted"] = False
            seed_metadata["v6_19_seed_conducted"] = False
            seed_metadata["v6_19_last_seed_check_reason"] = (
                "v6_19_live_provider_disabled"
            )
            seed_metadata["v6_19_children_added"] = 0

            self._v6_19_update_latest_seed_check_history(
                seed_node=seed_node,
                result_ref="seed_conductor_blocked",
                extra={
                    "v6_19_seed_conductor": True,
                    "seed_conducted": False,
                    "blocking_flags": ["v6_19_live_provider_disabled"],
                },
            )
            self._v6_19_restore_runtime_after_seed_check(
                root_child_node_id=root_child_node_id,
                result_ref="seed_conductor_blocked",
            )
            self.status_bar.show_ready(
                "V6.19 Seed conductor skipped — Live Provider is disabled."
            )
            return True

        worker_started = self._start_seed_conductor_worker(
            seed_node_id=seed_node_id,
            story_outline_node_id=story_outline_node_id,
            root_child_node_id=root_child_node_id,
            root_child_node_label=root_child_node_label,
            ready_answer_id=ready_answer_id,
            seed_check_count=next_count,
        )

        if not worker_started:
            seed_metadata["v6_18_seed_conducted"] = False
            seed_metadata["v6_19_seed_conducted"] = False
            seed_metadata["v6_19_last_seed_check_reason"] = (
                "v6_19_seed_conductor_worker_not_started"
            )
            seed_metadata["v6_19_children_added"] = 0

            self._v6_19_update_latest_seed_check_history(
                seed_node=seed_node,
                result_ref="seed_conductor_blocked",
                extra={
                    "v6_19_seed_conductor": True,
                    "seed_conducted": False,
                    "blocking_flags": ["v6_19_seed_conductor_worker_not_started"],
                },
            )
            self._v6_19_restore_runtime_after_seed_check(
                root_child_node_id=root_child_node_id,
                result_ref="seed_conductor_blocked",
            )
            self.status_bar.show_ready(
                "V6.19 Seed conductor skipped — worker did not start."
            )
            return True

        self.status_bar.show_running(
            "V6.19 Seed conductor running — waiting for qwen3."
        )
        return True

    def handle_map_node_selected(self, node_id: str) -> None:
        self.diagnostic_panel.select_node(node_id)
        self.status_bar.show_ready(f"Selected node: {node_id}")

    def _build_ui_demo_workflow(self):
        return build_bidirectional_growth_workflow_unit(
            tree_id="v5_41_5_ui_tree",
            source_node_id="v5_41_5_ui_source_node",
            source_node_label="V5.41.5 UI Source Node",
            source_agent_id="objective_agent_v5_41_5_ui_source",
            parent_question_id="v5_41_5_ui_parent_question",
            parent_source_node_id="v5_41_5_ui_parent_node",
            parent_source_node_label="V5.41.5 UI Parent Node",
            parent_question_text="Exercise the V5.41.5 run controls.",
            strategy_decision="route_child_question",
            prerequisite_refs=[],
            workflow_id="v5_41_5_ui_workflow",
            created_at="2026-06-09T00:00:00+00:00",
        )

    def _build_ui_demo_child_question_plan(self) -> CrankshaftUiDemoChildQuestionPlan:
        tree = self.map_panel.tree
        root_node = self._v6_18_reasoning_root_node()
        child_node = None

        if root_node is not None:
            for child_id in list(getattr(root_node, "child_objective_node_ids", []) or []):
                if child_id in tree.nodes_by_id:
                    child_node = tree.nodes_by_id[child_id]
                    break

        if child_node is None:
            child_node = root_node

        source_node_id = getattr(root_node, "objective_node_id", "") if root_node else ""
        source_node_label = getattr(root_node, "label", "") if root_node else ""

        target_node_id = (
            getattr(child_node, "objective_node_id", "")
            if child_node is not None
            else source_node_id
        )
        target_node_label = (
            getattr(child_node, "label", "")
            if child_node is not None
            else source_node_label
        )

        return CrankshaftUiDemoChildQuestionPlan(
            plan_id="v5_60_1_ui_character_route_question_plan",
            planned_question_count=1,
            source_node_id=source_node_id,
            source_node_label=source_node_label,
            target_node_id=target_node_id,
            target_node_label=target_node_label,
            question_text=(
                "Route this question to the child objective best suited to define "
                "the protagonist's goal, pressure, wound, and arc seed for the "
                "Story Outline."
            ),
        )

    def _build_ui_demo_child_question_plan_for_node(
        self,
        node_id: str,
    ) -> CrankshaftUiDemoChildQuestionPlan:
        tree = self.map_panel.tree
        node = tree.nodes_by_id.get(node_id) if tree is not None else None

        if node is None:
            return self._build_ui_demo_child_question_plan()

        node_label = getattr(node, "label", node_id)

        # V5.51 proof rule:
        # The activated parent cycle must be owned by the parent node.
        # The current scanner/history path keys route ownership from the
        # target refs, so target the active node itself for this proof pass.
        return CrankshaftUiDemoChildQuestionPlan(
            plan_id=f"v5_51_child_question_plan_{node_id}",
            planned_question_count=1,
            source_node_id=node_id,
            source_node_label=node_label,
            target_node_id=getattr(node, "objective_node_id", node_id),
            target_node_label=node_label,
        )
    
    def _seed_next_cycle(self) -> None:
        """
        V5.63/V5.64: Prepare the root workflow for another bounded question cycle.

        This is not organic growth yet. The UI still seeds the next question;
        the root agent does not autonomously generate the next question.
        """
        tree = self.map_panel.tree

        if tree is None:
            return

        root_node_id = (
            getattr(self.runtime_workflow, "source_node_id", "")
            or getattr(tree, "root_objective_node_id", "")
            or ""
        )
        root_node = tree.nodes_by_id.get(root_node_id)

        if root_node is None:
            return

        child_ids = list(getattr(root_node, "child_objective_node_ids", []) or [])

        if not child_ids:
            return

        last_child = self._last_activated_child_id or ""
        remaining = [child_id for child_id in child_ids if child_id != last_child]

        if not remaining:
            remaining = child_ids

        next_child_id = remaining[0]
        next_child = tree.nodes_by_id.get(next_child_id)

        if next_child is None:
            return

        next_child_label = getattr(next_child, "label", next_child_id)
        root_label = getattr(root_node, "label", root_node_id)

        self.active_node_id = root_node_id
        self.runtime_pending_leaf_task_ids = []
        self.runtime_workflow = self.workflow_by_node_id.get(
            root_node_id,
            self.runtime_workflow,
        )

        self.step_carryforward_state = make_initial_step_carryforward_state(
            workflow=self.runtime_workflow,
            objective_tree=tree,
        )

        if self.runtime_accumulated_output:
            live_candidate_material = dict(
                self.step_carryforward_state.live_candidate_material_by_decision_point
            )
            live_candidate_material["prior_synthesis"] = CrankshaftLiveCandidateMaterial(
                decision_point="prior_synthesis",
                owner_node_id=root_node_id,
                owner_node_label=root_label,
                source_step_type="answer_uphill",
                source_result_ref="live_answer_synthesis_result",
                parsed_text=self.runtime_accumulated_output,
                raw_response=self.runtime_accumulated_output,
                metadata={
                    "v5_64_accumulated_output": True,
                    "injected_for_next_cycle": True,
                    "max_chars": 2000,
                },
            )
            self.step_carryforward_state = replace(
                self.step_carryforward_state,
                live_candidate_material_by_decision_point=live_candidate_material,
            )

        if self.runtime_cycle_index:
            episodic_index = list(self.runtime_cycle_index)
            episodic_index_text = "\n".join(
                (
                    f"Cycle {episode.get('cycle', index)} — "
                    f"{episode.get('node_label', 'root')}: "
                    f"{episode.get('summary', '')}"
                ).strip()
                for index, episode in enumerate(episodic_index)
            )

            live_candidate_material = dict(
                self.step_carryforward_state.live_candidate_material_by_decision_point
            )
            live_candidate_material["episodic_index_candidate"] = CrankshaftLiveCandidateMaterial(
                decision_point="episodic_index_candidate",
                owner_node_id=root_node_id,
                owner_node_label=root_label,
                source_step_type="answer_uphill",
                source_result_ref="live_answer_synthesis_result",
                parsed_text=episodic_index_text,
                raw_response=episodic_index_text,
                metadata={
                    "v5_68_pre_a_episodic_index": True,
                    "injected_for_next_cycle": True,
                    "episodic_index": episodic_index,
                    "episode_count": len(episodic_index),
                    "child_contribution_index": list(self.child_contribution_index),
                    "child_contribution_count": len(self.child_contribution_index),
                },
            )
            self.step_carryforward_state = replace(
                self.step_carryforward_state,
                live_candidate_material_by_decision_point=live_candidate_material,
            )

        self.runtime_child_question_plan = CrankshaftUiDemoChildQuestionPlan(
            plan_id=(
                f"v5_63_cycle_{self.runtime_cycle_count}_plan_"
                f"{root_node_id}_to_{next_child_id}"
            ),
            planned_question_count=1,
            source_node_id=root_node_id,
            source_node_label=root_label,
            target_node_id=next_child_id,
            target_node_label=next_child_label,
            question_text=(
                f"{root_label} should now engage {next_child_label}. "
                "Route the next question to the most appropriate sub-objective."
            ),
        )

        self.status_bar.show_ready(
            f"Next cycle ready — {root_label} will ask {next_child_label}"
        )
    
    def _inject_coverage_index_for_answer_synthesis(self) -> None:
        """
        V5.74.2 local repair:
        Seed trusted root synthesis context before root answer_uphill scans.

        Root answer synthesis needs two separate pieces of state:
        - child_contribution_index / child_nodes coverage state, so completion
          can know which child domains contributed.
        - runtime_accumulated_output as prior_synthesis, so the model can see
          the actual accumulated work instead of only the latest child packet.
        """
        if self.step_carryforward_state is None:
            return

        workflow = self.step_carryforward_state.workflow or self.runtime_workflow

        if workflow is None:
            return

        if not bool(getattr(workflow, "ready_to_answer_uphill", False)):
            return

        tree = self.map_panel.tree

        if tree is None:
            return

        root_node_id = self._v6_18_reasoning_root_node_id()
        owner_node_id = (
            getattr(workflow, "source_node_id", "")
            or self.active_node_id
            or ""
        )

        if not root_node_id or owner_node_id != root_node_id:
            return

        child_contribution_index = list(self.child_contribution_index or [])
        accumulated_output = str(self.runtime_accumulated_output or "").strip()

        if not child_contribution_index and not accumulated_output:
            return

        owner_node = tree.nodes_by_id.get(owner_node_id)
        owner_label = (
            getattr(owner_node, "label", "")
            if owner_node is not None
            else ""
        ) or getattr(workflow, "source_node_label", "") or owner_node_id

        live_candidate_material = dict(
            self.step_carryforward_state.live_candidate_material_by_decision_point
        )

        if accumulated_output:
            live_candidate_material["prior_synthesis"] = CrankshaftLiveCandidateMaterial(
                decision_point="prior_synthesis",
                owner_node_id=owner_node_id,
                owner_node_label=owner_label,
                source_step_type="answer_uphill",
                source_result_ref="v5_74_2_answer_synthesis_accumulated_output_seed",
                parsed_text=accumulated_output,
                raw_response=accumulated_output,
                metadata={
                    "v5_74_2_answer_synthesis_accumulated_output_seed": True,
                    "v5_67_prior_synthesis_for_synthesis": True,
                    "injected_for_answer_synthesis": True,
                    "accumulated_output_len": len(accumulated_output),
                },
            )

        if child_contribution_index:
            episodic_index = list(self.runtime_cycle_index or [])

            if episodic_index:
                episodic_index_text = "\n".join(
                    (
                        f"Cycle {episode.get('cycle', index)} — "
                        f"{episode.get('node_label', 'root')}: "
                        f"{episode.get('summary', '')}"
                    ).strip()
                    for index, episode in enumerate(episodic_index)
                    if isinstance(episode, dict)
                )
            else:
                episodic_index_text = "\n".join(
                    (
                        f"{entry.get('contributing_child_label', 'child')} "
                        f"contributed via {entry.get('absorbed_by', 'unknown')}"
                    ).strip()
                    for entry in child_contribution_index
                    if isinstance(entry, dict)
                )

            live_candidate_material["episodic_index_candidate"] = CrankshaftLiveCandidateMaterial(
                decision_point="episodic_index_candidate",
                owner_node_id=owner_node_id,
                owner_node_label=owner_label,
                source_step_type="answer_uphill",
                source_result_ref="v5_74_1_answer_synthesis_coverage_seed",
                parsed_text=episodic_index_text,
                raw_response=episodic_index_text,
                metadata={
                    "v5_74_1_answer_synthesis_coverage_seed": True,
                    "injected_for_answer_synthesis": True,
                    "episodic_index": episodic_index,
                    "episode_count": len(episodic_index),
                    "child_contribution_index": child_contribution_index,
                    "child_contribution_count": len(child_contribution_index),
                },
            )

        self.step_carryforward_state = replace(
            self.step_carryforward_state,
            live_candidate_material_by_decision_point=live_candidate_material,
        )

    def _inject_owner_child_contribution_index_for_route_context(self) -> None:
        """
        V6.6.1:
        Seed trusted direct-child contribution coverage before route/proposal
        scans for the active owner node.

        V5.74.2 only seeded coverage for root answer synthesis. Organic
        parents such as Story Foundation also need to see which of their
        already-created children have contributed before deciding whether to
        route an existing child again or propose the next child.
        """
        if self.step_carryforward_state is None:
            return

        workflow = self.step_carryforward_state.workflow or self.runtime_workflow

        if workflow is None:
            return

        tree = self.map_panel.tree

        if tree is None:
            return

        owner_node_id = (
            getattr(workflow, "source_node_id", "")
            or self.active_node_id
            or ""
        )

        if not owner_node_id:
            return

        owner_node = tree.nodes_by_id.get(owner_node_id)

        if owner_node is None:
            return

        owner_child_ids = list(
            getattr(owner_node, "child_objective_node_ids", []) or []
        )

        if not owner_child_ids:
            return

        owner_child_id_set = set(owner_child_ids)
        owner_child_contribution_index: list[dict[str, Any]] = []

        for entry in list(self.child_contribution_index or []):
            if not isinstance(entry, dict):
                continue

            contributing_child_id = str(
                entry.get("contributing_child_node_id", "") or ""
            ).strip()
            entry_parent_id = str(entry.get("parent_node_id", "") or "").strip()

            if contributing_child_id in owner_child_id_set or entry_parent_id == owner_node_id:
                owner_child_contribution_index.append(dict(entry))

        if not owner_child_contribution_index:
            return

        owner_label = (
            getattr(owner_node, "label", "")
            or getattr(workflow, "source_node_label", "")
            or owner_node_id
        )

        episodic_index = list(self.runtime_cycle_index or [])
        contribution_lines: list[str] = []

        for index, entry in enumerate(owner_child_contribution_index, start=1):
            child_label = str(
                entry.get("contributing_child_label", "")
                or entry.get("contributing_child_node_id", "")
                or f"child {index}"
            ).strip()
            contribution_cycle = str(
                entry.get("contribution_cycle", "")
            ).strip()
            absorbed_by = str(entry.get("absorbed_by", "") or "").strip()

            if contribution_cycle:
                contribution_lines.append(
                    f"{child_label} contributed in cycle {contribution_cycle}"
                    + (f" via {absorbed_by}." if absorbed_by else ".")
                )
            else:
                contribution_lines.append(
                    f"{child_label} contributed"
                    + (f" via {absorbed_by}." if absorbed_by else ".")
                )

        contribution_text = "\n".join(contribution_lines).strip()

        live_candidate_material = dict(
            self.step_carryforward_state.live_candidate_material_by_decision_point
        )

        live_candidate_material["episodic_index_candidate"] = CrankshaftLiveCandidateMaterial(
            decision_point="episodic_index_candidate",
            owner_node_id=owner_node_id,
            owner_node_label=owner_label,
            source_step_type="route_child_question",
            source_result_ref="v6_6_1_owner_child_contribution_route_seed",
            parsed_text=contribution_text,
            raw_response=contribution_text,
            metadata={
                "v6_6_1_owner_child_contribution_route_seed": True,
                "injected_for_route_context": True,
                "owner_node_id": owner_node_id,
                "owner_node_label": owner_label,
                "owner_child_node_ids": list(owner_child_ids),
                "owner_child_count": len(owner_child_ids),
                "episodic_index": episodic_index,
                "episode_count": len(episodic_index),
                "child_contribution_index": owner_child_contribution_index,
                "child_contribution_count": len(owner_child_contribution_index),
                "global_child_contribution_count": len(
                    self.child_contribution_index or []
                ),
            },
        )

        self.step_carryforward_state = replace(
            self.step_carryforward_state,
            live_candidate_material_by_decision_point=live_candidate_material,
        )

    def _inject_context_pressure_for_route_context(self) -> None:
        """
        V6.12.1b:
        Feed UI-visible node context pressure back into scanner-visible
        candidate material before each scan.

        V6.12.1a proved the scanner could still see source_none / 0 chars
        even when the UI gauge showed local node context. This bridges the
        runtime context shelf into live_candidate_material_by_decision_point.
        """
        if self.step_carryforward_state is None:
            return

        workflow = self.step_carryforward_state.workflow or self.runtime_workflow

        if workflow is None:
            return

        owner_node_id = (
            getattr(workflow, "source_node_id", "")
            or self.active_node_id
            or ""
        )

        if not owner_node_id:
            return

        tree = self.map_panel.tree if self.map_panel is not None else None
        owner_node = (
            tree.nodes_by_id.get(owner_node_id)
            if tree is not None
            else None
        )
        owner_label = (
            getattr(owner_node, "label", "")
            if owner_node is not None
            else ""
        ) or getattr(workflow, "source_node_label", "") or owner_node_id

        pressure_entry = dict(
            self.context_pressure_by_node_id.get(owner_node_id, {}) or {}
        )
        context_text = str(pressure_entry.get("text", "") or "").strip()

        root_node_id = self._v6_18_reasoning_root_node_id()

        if (
            not context_text
            and owner_node_id == root_node_id
            and str(self.runtime_accumulated_output or "").strip()
        ):
            context_text = str(self.runtime_accumulated_output or "").strip()

        if not context_text:
            return

        cap_chars = int(
            pressure_entry.get(
                "cap_chars",
                CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS,
            )
            or CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS
        )

        context_text = context_text[-max(1, cap_chars):].strip()

        if not context_text:
            return

        live_candidate_material = dict(
            self.step_carryforward_state.live_candidate_material_by_decision_point
        )

        existing_prior = live_candidate_material.get("prior_synthesis")
        existing_prior_text = self._candidate_text_for_context_pressure(
            existing_prior
        )

        context_candidate = CrankshaftLiveCandidateMaterial(
            decision_point="context_pressure",
            owner_node_id=owner_node_id,
            owner_node_label=owner_label,
            source_step_type="runtime_context_pressure",
            source_result_ref="v6_12_1b_context_pressure_seed",
            parsed_text=context_text,
            raw_response=context_text,
            metadata={
                "v6_12_1b_runtime_pressure_context_seed": True,
                "injected_for_scanner_pressure_floor": True,
                "context_pressure_source": pressure_entry.get("source", ""),
                "context_pressure_chars": len(context_text),
                "context_pressure_cap_chars": cap_chars,
            },
        )

        live_candidate_material["context_pressure"] = context_candidate

        if not existing_prior_text:
            live_candidate_material["prior_synthesis"] = CrankshaftLiveCandidateMaterial(
                decision_point="prior_synthesis",
                owner_node_id=owner_node_id,
                owner_node_label=owner_label,
                source_step_type="runtime_context_pressure",
                source_result_ref="v6_12_1b_prior_synthesis_pressure_seed",
                parsed_text=context_text,
                raw_response=context_text,
                metadata={
                    "v6_12_1b_runtime_pressure_context_seed": True,
                    "injected_for_route_context": True,
                    "context_pressure_source": pressure_entry.get("source", ""),
                    "context_pressure_chars": len(context_text),
                    "context_pressure_cap_chars": cap_chars,
                },
            )

        self.step_carryforward_state = replace(
            self.step_carryforward_state,
            live_candidate_material_by_decision_point=live_candidate_material,
        )

    def _store_runtime_workflow(self, workflow: Any) -> None:
        if workflow is None:
            return

        node_id = getattr(workflow, "source_node_id", "") or ""

        if not node_id:
            return

        self.workflow_by_node_id[node_id] = workflow
        self.active_node_id = node_id
        self.runtime_workflow = workflow

    def _inject_parent_child_result(
        self,
        *,
        parent_node_id: str,
        child_node_id: str,
        child_synthesis: str,
    ) -> None:
        if not child_synthesis:
            return

        tree = self.map_panel.tree

        parent_node = (
            tree.nodes_by_id.get(parent_node_id)
            if tree is not None and parent_node_id
            else None
        )
        child_node = (
            tree.nodes_by_id.get(child_node_id)
            if tree is not None and child_node_id
            else None
        )

        parent_label = (
            getattr(parent_node, "label", "")
            if parent_node is not None
            else ""
        ) or parent_node_id or "Parent node"

        child_label = (
            getattr(child_node, "label", "")
            if child_node is not None
            else ""
        ) or child_node_id or "Child node"

        parent_description = ""
        if parent_node is not None:
            parent_description = (
                getattr(parent_node, "description", "")
                or getattr(parent_node, "summary", "")
                or getattr(parent_node, "assignment", "")
                or ""
            )

        parent_interpretation = (
            f'The "{parent_label}" objective should synthesize accepted child '
            f"results into a coherent uphill answer for its own objective."
        )

        if parent_description:
            parent_interpretation = (
                f"{parent_interpretation} Local objective context: "
                f"{parent_description}"
            )

        live_candidate_material = dict(
            self.step_carryforward_state.live_candidate_material_by_decision_point
        )

        # V5.53.2b: Match the candidate payload shape expected by the scanner.
        # The scanner does not use a plain string here; it expects a candidate
        # payload with parsed_text/source_result_ref, like the real live
        # objective_interpretation seam produces.
        parent_interpretation_candidate = {
            "decision_point": "objective_interpretation",
            "parsed_text": parent_interpretation,
            "result_summary": parent_interpretation,
            "source_result_ref": "v5_53_2_parent_handoff_interpretation_seed",
            "metadata": {
                "candidate_material_only": True,
                "created_by": "v5_53_2_parent_handoff_seed",
                "objective_interpretation": parent_interpretation,
                "parent_node_id": parent_node_id,
                "parent_node_label": parent_label,
                "child_node_id": child_node_id,
                "child_node_label": child_label,
            },
        }

        live_candidate_material["objective_interpretation"] = parent_interpretation_candidate
        live_candidate_material["child_results"] = [
            {
                "node_label": child_label,
                "summary": child_synthesis,
                "v5_51_real_child_synthesis": True,
                "child_node_id": child_node_id,
                "parent_node_id": parent_node_id,
            }
        ]

        self.step_carryforward_state = replace(
            self.step_carryforward_state,
            live_candidate_material_by_decision_point=live_candidate_material,
        )

    def _latest_accepted_proposal_text(self) -> str:
        live_candidate_material = (
            getattr(
                self.step_carryforward_state,
                "live_candidate_material_by_decision_point",
                {},
            )
            or {}
        )

        child_proposal = live_candidate_material.get("child_proposal")

        if child_proposal is not None:
            proposal_text = (
                getattr(child_proposal, "parsed_text", "")
                or getattr(child_proposal, "result_summary", "")
                or getattr(child_proposal, "raw_response", "")
            )

            if not proposal_text and isinstance(child_proposal, dict):
                proposal_text = (
                    child_proposal.get("accepted_proposal_text")
                    or child_proposal.get("parsed_text")
                    or child_proposal.get("result_summary")
                    or child_proposal.get("raw_response")
                    or ""
                )

                metadata = child_proposal.get("metadata", {}) or {}
                if not proposal_text and isinstance(metadata, dict):
                    proposal_text = (
                        metadata.get("accepted_proposal_text")
                        or metadata.get("child_proposal")
                        or ""
                    )

            proposal_text = str(proposal_text or "").strip()

            if proposal_text:
                return proposal_text

        latest_bridge_result = getattr(self, "latest_bridge_result", None)
        loop_report = getattr(latest_bridge_result, "loop_run_report", None)
        one_step_results = list(getattr(loop_report, "one_step_results", []) or [])

        if one_step_results:
            execution_result = getattr(one_step_results[-1], "execution_result", None)
            handler_result = getattr(execution_result, "handler_result", None)
            handler_metadata = getattr(handler_result, "metadata", {}) or {}

            if isinstance(handler_metadata, dict):
                proposal_text = (
                    handler_metadata.get("accepted_proposal_text")
                    or handler_metadata.get("child_proposal")
                    or ""
                )
                proposal_text = str(proposal_text or "").strip()

                if proposal_text:
                    return proposal_text

        return ""

    def _workflow_with_artifact_type_fields(
        self,
        workflow: Any,
        artifact_type: str,
    ) -> Any:
        """
        V6.3 repair: The scanner reads artifact_type / expected_artifact_type
        as workflow attributes. The bootstrap workflow may not formally define
        those fields yet, so preserve the metadata copy and attach attributes
        defensively for the V6.2 scanner seam.
        """
        if workflow is None:
            return None

        cleaned_artifact_type = str(artifact_type or "").strip()

        metadata = dict(getattr(workflow, "metadata", {}) or {})
        metadata.update(
            {
                "artifact_type": cleaned_artifact_type,
                "expected_artifact_type": cleaned_artifact_type,
                "v6_3_artifact_type_from_proposal": bool(cleaned_artifact_type),
            }
        )

        if hasattr(workflow, "__dataclass_fields__"):
            try:
                workflow = replace(workflow, metadata=metadata)
            except TypeError:
                pass
        else:
            try:
                setattr(workflow, "metadata", metadata)
            except Exception:
                pass

        for field_name in ("artifact_type", "expected_artifact_type"):
            try:
                setattr(workflow, field_name, cleaned_artifact_type)
            except Exception:
                try:
                    object.__setattr__(workflow, field_name, cleaned_artifact_type)
                except Exception:
                    pass

        return workflow


    def _activate_child_node(
        self,
        child_node_id: str,
        proposal_text: str = "",
        spread_state: Optional[dict[str, Any]] = None,
        artifact_type: str = "",
    ) -> None:
        tree = self.map_panel.tree

        if tree is None or child_node_id not in tree.nodes_by_id:
            return

        child_node = tree.nodes_by_id[child_node_id]
        self._v6_22_mark_seeded_node_active(
            child_node,
            reason="activate_child_node",
        )
        parent_node_id = self.active_node_id or (
            getattr(self.runtime_workflow, "source_node_id", "") or ""
        )
        parent_node = tree.nodes_by_id.get(parent_node_id)

        from crankshaft_workflow_bootstrap import CrankshaftBootstrapWorkflow
        import datetime

        created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        tree_id = getattr(tree, "tree_id", "crankshaft_tree")
        child_label = getattr(child_node, "label", child_node_id)
        parent_label = (
            getattr(parent_node, "label", parent_node_id)
            if parent_node is not None
            else parent_node_id
        )

        child_state = getattr(
            getattr(self.runtime_registry, "states_by_node_id", {}),
            "get",
            lambda _key: None,
        )(child_node_id)
        child_agent_id = (
            getattr(child_state, "agent_id", "")
            or f"objective_agent_{child_node_id}"
        )

        activate_child_proposal_text = str(proposal_text or "").strip()
        accepted_proposal_text = (
            activate_child_proposal_text
            or self._latest_accepted_proposal_text()
        )
        accepted_artifact_type = (
            str(artifact_type or "").strip()
            or _extract_artifact_type_from_proposal_text(accepted_proposal_text)
        )
        child_parent_question_text = (
            activate_child_proposal_text
            or accepted_proposal_text
            or f"Address your objective: {child_label}."
        )

        child_workflow = CrankshaftBootstrapWorkflow(
            workflow_id=f"v5_60_child_workflow_{child_node_id}",
            tree_id=tree_id,
            source_node_id=child_node_id,
            source_node_label=child_label,
            source_agent_id=child_agent_id,
            parent_question_id=f"v5_60_question_{parent_node_id}_to_{child_node_id}",
            parent_source_node_id=parent_node_id,
            parent_source_node_label=parent_label,
            parent_question_text=child_parent_question_text,
            strategy_decision="route_child_question",
            status="bootstrapped",
            required_prerequisite_count=1,
            complete_prerequisite_count=0,
            pending_prerequisite_count=0,    # V5.61: allow scanner to find route_child_question eligible
            ready_to_answer_uphill=False,
            created_at=created_at,
            metadata={
                "v5_57_slice": "V5.57",
                "v5_60_slice": "V5.60",
                "child_activation": True,
                "parent_node_id": parent_node_id,
                "parent_node_label": parent_label,
                "questions_move_downward": True,
                "answers_and_artifacts_move_upward": True,
                "v5_65_organic_proposal_in_child_workflow": bool(accepted_proposal_text),
                "v5_65_parent_question_text_source": (
                    "live_proposal"
                    if accepted_proposal_text
                    else "generic_fallback"
                ),
                "artifact_type": accepted_artifact_type,
                "expected_artifact_type": accepted_artifact_type,
                "v6_3_artifact_type_from_proposal": bool(accepted_artifact_type),
            },
        )

        child_workflow = self._workflow_with_artifact_type_fields(
            child_workflow,
            accepted_artifact_type,
        )

        # Preserve the parent workflow so the uphill handoff can restore it.
        if parent_node_id and self.runtime_workflow is not None:
            self.workflow_by_node_id[parent_node_id] = self.runtime_workflow

        self.workflow_by_node_id[child_node_id] = child_workflow
        self.active_node_id = child_node_id
        self._last_activated_child_id = child_node_id
        self.runtime_workflow = child_workflow

        # V5.57: Preserve route artifacts from the parent route step so the
        # child cycle can continue using the routed context.
        # V5.61.1: Use make_initial_step_carryforward_state instead of replace().
        # replace() preserves the parent's artifacts (answer_context_report,
        # child_route_execution_result) which confuse the scanner into thinking
        # routing is already done. Character System needs a clean slate.
        self.step_carryforward_state = make_initial_step_carryforward_state(
            workflow=child_workflow,
            objective_tree=self.map_panel.tree,
        )
        self._apply_spread_state_snapshot(spread_state)
        self.latest_spread_child_result_text = ""

        if self.runtime_child_question_plan is not None:
            # V5.61.2: Inject a marker so the corpse proves the grandchild plan
            # was active when the child workflow was activated.
            from dataclasses import replace as dc_replace

            self.step_carryforward_state = dc_replace(
                self.step_carryforward_state,
                warning_flags=[
                    f'v5_61_2_grandchild_plan_set_{getattr(self.runtime_child_question_plan, "target_node_label", "unknown")}'
                ],
            )

        # V5.60.1: If this child has children, give it a semantic question
        # seed and its full child roster will be injected by the scanner.
        # If it has no children, treat it as the stub-answer node.
        grandchild_nodes: list[Any] = []
        grandchild_ids = list(
            getattr(child_node, "child_objective_node_ids", []) or []
        )

        for grandchild_id in grandchild_ids:
            grandchild = tree.nodes_by_id.get(grandchild_id)

            if grandchild is not None:
                grandchild_nodes.append(grandchild)

        if grandchild_nodes:
            first_grandchild = grandchild_nodes[0]
            grandchild_id = getattr(
                first_grandchild,
                "objective_node_id",
                "",
            ) or grandchild_ids[0]
            grandchild_label = getattr(
                first_grandchild,
                "label",
                grandchild_id,
            )

            self.runtime_child_question_plan = CrankshaftUiDemoChildQuestionPlan(
                plan_id=f"v5_60_child_plan_{child_node_id}_to_{grandchild_id}",
                planned_question_count=1,
                source_node_id=child_node_id,
                source_node_label=child_label,
                target_node_id=grandchild_id,
                target_node_label=grandchild_label,
                question_text=(
                    "Route this question to the child objective best suited to "
                    "define the protagonist's external goal, pressure, wound, "
                    "and arc seed."
                ),
            )

            # V5.62: This activated node has children, so it is not a leaf.
            # Clear any prior leaf task IDs so they cannot leak into this node.
            self.runtime_pending_leaf_task_ids = []
        else:
            self.runtime_child_question_plan = None

            # V5.62: Leaf node — create a pending leaf task so the scanner
            # finds execute_leaf eligible on the next step.
            leaf_task_id = f"v5_62_leaf_{child_node_id}"
            self.runtime_pending_leaf_task_ids = [leaf_task_id]
            self.status_bar.show_ready(
                f"Leaf activated: {child_label} — leaf task ready for execution"
            )

        self.status_bar.show_ready(
            f"Child activated: {child_label} — answering from {parent_label}"
        )

    def _activate_parent_node(
        self,
        parent_node_id: str,
        child_synthesis: str,
        child_node_id: str = "",
        spread_state: Optional[dict[str, Any]] = None,
    ) -> None:
        tree = self.map_panel.tree

        if tree is None or parent_node_id not in tree.nodes_by_id:
            return

        parent_node = tree.nodes_by_id[parent_node_id]
        grandparent_id = getattr(parent_node, "parent_objective_node_id", "") or ""
        grandparent_node = tree.nodes_by_id.get(grandparent_id)

        from crankshaft_workflow_bootstrap import CrankshaftBootstrapWorkflow
        import datetime

        created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        tree_id = getattr(tree, "tree_id", "crankshaft_tree")
        parent_label = getattr(parent_node, "label", parent_node_id)
        grandparent_label = (
            getattr(grandparent_node, "label", grandparent_id)
            if grandparent_node
            else parent_label
        )

        parent_workflow = CrankshaftBootstrapWorkflow(
            workflow_id=f"v5_52_parent_workflow_{parent_node_id}",
            tree_id=tree_id,
            source_node_id=parent_node_id,
            source_node_label=parent_label,
            source_agent_id=f"objective_agent_{parent_node_id}",
            parent_question_id=(
                f"v5_52_parent_question_"
                f"{grandparent_id or parent_node_id}_to_{parent_node_id}"
            ),
            parent_source_node_id=grandparent_id or parent_node_id,
            parent_source_node_label=grandparent_label,
            parent_question_text=f"Synthesize results uphill from {parent_label}.",
            strategy_decision="route_child_question",
            status="bootstrapped",
            required_prerequisite_count=1,
            complete_prerequisite_count=1,
            pending_prerequisite_count=0,
            ready_to_answer_uphill=True,
            created_at=created_at,
            metadata={
                "v5_52_slice": "V5.52",
                "bootstrap_only": True,
                "scanner_target_step_type": "answer_uphill",
                "does_not_complete_objective": True,
                "does_not_complete_backbone_stage": True,
                "propagated_from_child": child_node_id,
                "activated_parent_node_id": parent_node_id,
            },
        )

        self._store_runtime_workflow(parent_workflow)

        self.step_carryforward_state = make_initial_step_carryforward_state(
            workflow=parent_workflow,
            objective_tree=self.map_panel.tree,
        )
        self._apply_spread_state_snapshot(spread_state)
        # V5.52: The propagated parent already has a completed child result.
        # Do not pass a child-question plan into the scanner, or route_child_question
        # remains eligible and wins priority over answer_uphill.
        self.runtime_child_question_plan = None

        self._inject_parent_child_result(
            parent_node_id=parent_node_id,
            child_node_id=child_node_id,
            child_synthesis=child_synthesis,
        )

        self.status_bar.show_ready(
            f"Propagated to parent node: {parent_label}"
        )

    def _switch_active_node(
        self,
        parent_node_id: str,
        child_synthesis: str,
        child_node_id: str = "",
        spread_state: Optional[dict[str, Any]] = None,
    ) -> None:
        parent_workflow = self.workflow_by_node_id.get(parent_node_id)

        if parent_workflow is None:
            self._activate_parent_node(
                parent_node_id,
                child_synthesis,
                child_node_id=child_node_id,
                spread_state=spread_state,
            )
            return

        # V5.57: Restoring a saved parent workflow after child synthesis must
        # mark it ready to answer uphill. Otherwise the scanner can fall back
        # into routing instead of parent synthesis.
        if hasattr(parent_workflow, "__dataclass_fields__"):
            try:
                parent_workflow = replace(
                    parent_workflow,
                    complete_prerequisite_count=max(
                        int(getattr(parent_workflow, "complete_prerequisite_count", 0) or 0),
                        1,
                    ),
                    pending_prerequisite_count=0,
                    ready_to_answer_uphill=True,
                )
            except TypeError:
                pass

        self._store_runtime_workflow(parent_workflow)

        self.step_carryforward_state = make_initial_step_carryforward_state(
            workflow=parent_workflow,
            objective_tree=self.map_panel.tree,
        )
        self._apply_spread_state_snapshot(spread_state)
        # V5.52b / V5.57: The restored parent already has a completed child
        # result. Do not restore a child-question plan.
        self.runtime_child_question_plan = None

        self._inject_parent_child_result(
            parent_node_id=parent_node_id,
            child_node_id=child_node_id,
            child_synthesis=child_synthesis,
        )

        tree = self.map_panel.tree
        parent_node = (
            tree.nodes_by_id.get(parent_node_id)
            if tree is not None
            else None
        )
        parent_label = (
            getattr(parent_node, "label", "")
            if parent_node is not None
            else ""
        ) or parent_node_id

        self.status_bar.show_ready(
            f"Parent restored: {parent_label}"
        )

    def _spread_state_snapshot(self) -> dict[str, Any]:
        return {
            "spread_routing_mode": getattr(
                self.step_carryforward_state,
                "spread_routing_mode",
                "",
            ),
            "spread_target_children": list(
                getattr(
                    self.step_carryforward_state,
                    "spread_target_children",
                    [],
                )
                or []
            ),
            "spread_completed_children": list(
                getattr(
                    self.step_carryforward_state,
                    "spread_completed_children",
                    [],
                )
                or []
            ),
            "spread_compound_artifact": getattr(
                self.step_carryforward_state,
                "spread_compound_artifact",
                "",
            ),
            "spread_cycle_complete": getattr(
                self.step_carryforward_state,
                "spread_cycle_complete",
                False,
            ),
            "parallel_pending_children": list(
                getattr(
                    self.step_carryforward_state,
                    "parallel_pending_children",
                    [],
                )
                or []
            ),
            "parallel_completed_children": list(
                getattr(
                    self.step_carryforward_state,
                    "parallel_completed_children",
                    [],
                )
                or []
            ),
            "parallel_results_by_child": dict(
                getattr(
                    self.step_carryforward_state,
                    "parallel_results_by_child",
                    {},
                )
                or {}
            ),
            "parallel_coherence_conflicts": list(
                getattr(
                    self.step_carryforward_state,
                    "parallel_coherence_conflicts",
                    [],
                )
                or []
            ),
            "parallel_cycle_complete": bool(
                getattr(
                    self.step_carryforward_state,
                    "parallel_cycle_complete",
                    False,
                )
            ),
        }

    def _apply_spread_state_snapshot(self, spread_state: Optional[dict[str, Any]]) -> None:
        if not spread_state:
            return

        self.step_carryforward_state = replace(
            self.step_carryforward_state,
            spread_routing_mode=str(
                spread_state.get("spread_routing_mode", "") or ""
            ),
            spread_target_children=list(
                spread_state.get("spread_target_children", []) or []
            ),
            spread_completed_children=list(
                spread_state.get("spread_completed_children", []) or []
            ),
            spread_compound_artifact=str(
                spread_state.get("spread_compound_artifact", "") or ""
            ),
            spread_cycle_complete=bool(
                spread_state.get("spread_cycle_complete", False)
            ),
            parallel_pending_children=list(
                spread_state.get("parallel_pending_children", []) or []
            ),
            parallel_completed_children=list(
                spread_state.get("parallel_completed_children", []) or []
            ),
            parallel_results_by_child=dict(
                spread_state.get("parallel_results_by_child", {}) or {}
            ),
            parallel_coherence_conflicts=list(
                spread_state.get("parallel_coherence_conflicts", []) or []
            ),
            parallel_cycle_complete=bool(
                spread_state.get("parallel_cycle_complete", False)
            ),
        )

    def _spread_followup_proposal_text(self, child_node_id: str) -> str:
        tree = self.map_panel.tree
        child_node = (
            tree.nodes_by_id.get(child_node_id)
            if tree is not None and child_node_id
            else None
        )
        child_label = (
            getattr(child_node, "label", "")
            if child_node is not None
            else ""
        ) or child_node_id or "next child"

        compound = str(
            getattr(
                self.step_carryforward_state,
                "spread_compound_artifact",
                "",
            )
            or ""
        ).strip()

        if compound:
            return (
                "Here is the compound artifact established so far: "
                f"{compound}\n\n"
                f"Now continue the sequential spread by addressing {child_label}."
            )

        return f"Continue the sequential spread by addressing {child_label}."
    
    def _activate_remaining_parallel_children_after_first(
        self,
        *,
        first_child_id: str,
        spread_state: dict[str, Any],
        full_proposal_text: str,
    ) -> bool:
        if not spread_state:
            return False

        if str(spread_state.get("spread_routing_mode", "") or "") != "parallel":
            return False

        pending_children = list(spread_state.get("parallel_pending_children", []) or [])
        target_children = list(spread_state.get("spread_target_children", []) or [])
        completed_children = list(
            spread_state.get("parallel_completed_children", []) or []
        )

        # V5.71.10a: Only the initial activation of a direct parallel target
        # may fan out sibling workflows. Nested internal routes under a
        # parallel child must not re-trigger top-level parallel batch activation.
        if first_child_id not in pending_children:
            return False

        if target_children and first_child_id not in target_children:
            return False

        if len(pending_children) <= 1:
            return False

        activated_any = False

        for parallel_child_id in pending_children:
            if parallel_child_id == first_child_id:
                continue

            if parallel_child_id in completed_children:
                continue

            proposal_text = _build_parallel_child_proposal(
                parallel_child_id,
                full_proposal_text,
            )

            self._activate_child_node(
                parallel_child_id,
                proposal_text=proposal_text,
                spread_state=spread_state,
            )
            activated_any = True

        return activated_any
    
    def _record_child_contribution_after_consumption(self, result: Any) -> None:
        """
        V5.73: Record truthful child-domain contribution facts for coverage maps.

        This is UI-owned because the UI has access to the ObjectiveTree for
        label resolution. It does not mutate the tree, topology, scanner,
        carryforward schema, or runtime step types.
        """
        if result is None:
            return

        if self.step_carryforward_state.last_step_type != "consume_uphill_answer":
            return

        completed_child_node_id = (
            self.step_carryforward_state.last_owner_node_id or ""
        )

        if not completed_child_node_id:
            return

        tree = self.map_panel.tree

        tree_root_node_id = self._v6_18_reasoning_root_node_id()

        if completed_child_node_id == tree_root_node_id:
            return

        child_synthesis = (
            self.step_carryforward_state.completed_child_synthesis or ""
        )
        full_synthesis_text = str(child_synthesis or "").strip()

        synthesis_summary = full_synthesis_text

        if not full_synthesis_text:
            return

        if len(synthesis_summary) > 400:
            synthesis_summary = synthesis_summary[:400].rstrip() + "..."

        parent_id = (
            self.step_carryforward_state.propagate_to_parent_node_id or ""
        )
        spread_mode = str(
            getattr(self.step_carryforward_state, "spread_routing_mode", "")
            or ""
        ).strip()

        if not parent_id and not spread_mode:
            return

        if spread_mode == "sequential":
            absorbed_by = "compound_artifact"
        elif spread_mode == "parallel":
            absorbed_by = "parallel_consumption"
        else:
            absorbed_by = "root_synthesis"

        source_result_ref = str(getattr(result, "last_result_ref", "") or "")

        contrib_node = (
            tree.nodes_by_id.get(completed_child_node_id)
            if tree is not None
            else None
        )
        contrib_label = (
            getattr(contrib_node, "label", "")
            if contrib_node is not None
            else ""
        ) or completed_child_node_id

        self._v6_22_mark_node_contributed_after_uphill_consumption(
            contrib_node,
            result_ref=source_result_ref,
        )

        parent_node = (
            tree.nodes_by_id.get(parent_id)
            if tree is not None and parent_id
            else None
        )
        parent_label = (
            getattr(parent_node, "label", "")
            if parent_node is not None
            else ""
        ) or parent_id

        tree_node_count = (
            len(getattr(tree, "nodes_by_id", {}) or {})
            if tree is not None
            else 0
        )

        contribution_entry = {
            "contributing_child_node_id": completed_child_node_id,
            "contributing_child_label": contrib_label,
            "parent_node_id": parent_id,
            "parent_node_label": parent_label,
            "contribution_cycle": self.runtime_cycle_count,
            "absorbed_by": absorbed_by,
            "source_result_ref": source_result_ref,
            "contribution_synthesis_summary": synthesis_summary,
            "v6_13_synthesis_summary_stored": bool(synthesis_summary),
            "v6_13_synthesis_summary_chars": len(synthesis_summary),
            "tree_node_count_at_contribution": tree_node_count,
            "v6_11_1_node_count_recorded": True,
            "v5_73_child_contribution": True,
            "v6_6_1_parent_scoped_contribution": bool(parent_id),
        }

        for existing in list(self.child_contribution_index or []):
            if not isinstance(existing, dict):
                continue

            if (
                existing.get("contributing_child_node_id") == completed_child_node_id
                and existing.get("contribution_cycle") == self.runtime_cycle_count
                and existing.get("absorbed_by") == absorbed_by
                and existing.get("source_result_ref") == source_result_ref
            ):
                return

        self.child_contribution_index.append(contribution_entry)

        producing_node = (
            tree.nodes_by_id.get(completed_child_node_id)
            if tree is not None and completed_child_node_id
            else None
        )
        node_depth = (
            int(getattr(producing_node, "depth", 0) or 0)
            if producing_node is not None
            else 0
        )

        try:
            commitment_embedding = embed_text(full_synthesis_text)
        except EmbeddingError as exc:
            commitment_embedding = None
            self._log_v7_3_embedding_failure(
                exc,
                completed_child_node_id,
                len(full_synthesis_text),
            )

        commitment = Commitment(
            commitment_id=str(uuid.uuid4()),
            text=full_synthesis_text,
            node_key=completed_child_node_id,
            depth=node_depth,
            cycle=self.runtime_cycle_count,
            type_tag="reasoning",
            superseded_by=None,
            embedding=commitment_embedding,
        )
        self.trunk_store.write_commitment(commitment)

    def _inject_compound_artifact_for_synthesis(self) -> None:
        compound = str(
            getattr(
                self.step_carryforward_state,
                "spread_compound_artifact",
                "",
            )
            or ""
        ).strip()

        if not compound:
            return

        workflow = self.step_carryforward_state.workflow or self.runtime_workflow
        owner_node_id = getattr(workflow, "source_node_id", "") or self.active_node_id
        owner_node_label = getattr(workflow, "source_node_label", "") or owner_node_id

        live_candidate_material = dict(
            self.step_carryforward_state.live_candidate_material_by_decision_point
        )

        live_candidate_material["compound_artifact"] = CrankshaftLiveCandidateMaterial(
            decision_point="compound_artifact",
            owner_node_id=owner_node_id,
            owner_node_label=owner_node_label,
            source_step_type="consume_compound_artifact",
            source_result_ref="compound_artifact_consumption_result",
            parsed_text=compound,
            raw_response=compound,
            metadata={
                "v5_68_compound_artifact_for_synthesis": True,
                "compound_artifact_len": len(compound),
            },
        )

        # Reuse the existing answer_synthesis child_results path so the
        # scanner and synthesis handler do not need a second special case.
        live_candidate_material["child_results"] = [
            {
                "node_label": "Compound artifact",
                "summary": compound,
                "v5_68_compound_artifact_child_result": True,
            }
        ]

        self.step_carryforward_state = replace(
            self.step_carryforward_state,
            live_candidate_material_by_decision_point=live_candidate_material,
            spread_cycle_complete=True,
        )

        self.runtime_child_question_plan = None
        self.runtime_pending_leaf_task_ids = []
        self.latest_spread_child_result_text = ""


    def _inject_coherence_review_for_synthesis(self) -> None:
        coherence_result = self.step_carryforward_state.artifacts_by_input_name.get(
            "coherence_review_result"
        )

        if coherence_result is None:
            return

        coherence_metadata = getattr(coherence_result, "metadata", {}) or {}

        if not isinstance(coherence_metadata, dict):
            return

        judgment = str(
            coherence_metadata.get("coherence_judgment", "") or ""
        ).strip()

        if not judgment:
            return

        workflow = self.step_carryforward_state.workflow or self.runtime_workflow
        owner_node_id = getattr(workflow, "source_node_id", "") or self.active_node_id
        owner_node_label = getattr(workflow, "source_node_label", "") or owner_node_id

        live_candidate_material = dict(
            self.step_carryforward_state.live_candidate_material_by_decision_point
        )

        live_candidate_material["coherence_review_judgment"] = (
            CrankshaftLiveCandidateMaterial(
                decision_point="coherence_review_judgment",
                owner_node_id=owner_node_id,
                owner_node_label=owner_node_label,
                source_step_type="consume_coherence_review",
                source_result_ref="coherence_review_consumption_result",
                parsed_text=judgment,
                raw_response=judgment,
                metadata={
                    "v5_71_coherence_review_for_synthesis": True,
                    "has_conflicts": bool(
                        coherence_metadata.get("has_conflicts", False)
                    ),
                    "parallel_coherence_conflicts": list(
                        getattr(
                            self.step_carryforward_state,
                            "parallel_coherence_conflicts",
                            [],
                        )
                        or []
                    ),
                },
            )
        )

        self.step_carryforward_state = replace(
            self.step_carryforward_state,
            live_candidate_material_by_decision_point=live_candidate_material,
        )

        self.runtime_child_question_plan = None
        self.runtime_pending_leaf_task_ids = []

    def _activate_next_spread_child_after_compound(self) -> bool:
        if self.step_carryforward_state.last_step_type != "consume_compound_artifact":
            return False

        if getattr(self.step_carryforward_state, "spread_routing_mode", "") != "sequential":
            return False

        target_children = list(
            getattr(self.step_carryforward_state, "spread_target_children", []) or []
        )
        completed_children = list(
            getattr(self.step_carryforward_state, "spread_completed_children", []) or []
        )

        remaining_children = [
            child_id
            for child_id in target_children
            if child_id not in completed_children
        ]

        if remaining_children:
            spread_state = self._spread_state_snapshot()
            next_child_id = remaining_children[0]
            proposal_text = self._spread_followup_proposal_text(next_child_id)
            self.latest_spread_child_result_text = ""
            self._activate_child_node(
                next_child_id,
                proposal_text=proposal_text,
                spread_state=spread_state,
            )
            return True

        self._inject_compound_artifact_for_synthesis()
        return False
    
    def _v7_16_context_pressure_report(self) -> dict[str, Any]:
        """
        V7.16: Diagnostic explanation of the legacy context-pressure figure.

        This reports what the number means without changing the cap,
        injection behavior, routing, growth, trunk, retrieval, or prompts.
        """
        raw_pressure = self.context_pressure_by_node_id or {}

        if not isinstance(raw_pressure, dict):
            raw_pressure = {}

        def safe_int(value: Any, fallback: int = 0) -> int:
            try:
                return int(value)
            except (TypeError, ValueError):
                return int(fallback)

        records: list[dict[str, Any]] = []

        for node_id, raw_record in raw_pressure.items():
            if not isinstance(raw_record, dict):
                continue

            chars = safe_int(raw_record.get("chars", 0), fallback=0)
            cap_chars = max(
                1,
                safe_int(
                    raw_record.get(
                        "cap_chars",
                        CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS,
                    ),
                    fallback=CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS,
                ),
            )
            percent = max(
                0,
                min(
                    100,
                    safe_int(
                        raw_record.get(
                            "percent",
                            round((chars / cap_chars) * 100),
                        ),
                        fallback=0,
                    ),
                ),
            )
            text = _v6_17_clean_text(raw_record.get("text", ""))

            records.append(
                {
                    "node_id": _v6_17_clean_text(node_id),
                    "chars": chars,
                    "cap_chars": cap_chars,
                    "percent": percent,
                    "ratio": round(chars / cap_chars, 3),
                    "source": _v6_17_clean_text(
                        raw_record.get("source", "")
                    ),
                    "text_chars": len(text),
                    "text_present": bool(text),
                }
            )

        records.sort(
            key=lambda record: (
                -int(record.get("percent", 0) or 0),
                _v6_17_clean_text(record.get("node_id", "")),
            )
        )

        return {
            "v7_16_context_pressure_report": True,
            "mechanism_changed_by_v7_16": False,
            "cap_setting": CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS,
            "formula": (
                "percent = clamp(round(chars / cap_chars * 100), 0, 100)"
            ),
            "meaning": (
                "Legacy bounded inline-context shelf pressure. "
                "This is a character-count ratio against the local cap, "
                "not qwen3 actual model context-window utilization."
            ),
            "functional_status": (
                "Still functionally present as legacy context-pressure and "
                "organic-growth pressure-floor evidence; not merely UI paint."
            ),
            "overlaps_with_v7_retrieval": True,
            "overlap_explanation": (
                "V6 context pressure manages bounded inline accumulated "
                "context. V7.5/V7.8 retrieval manages trunk-backed memory. "
                "They can duplicate remembered material, but V7.16 does not "
                "alter either system."
            ),
            "records": records,
            "record_count": len(records),
            "max_percent": max(
                [int(record.get("percent", 0) or 0) for record in records],
                default=0,
            ),
            "max_chars": max(
                [int(record.get("chars", 0) or 0) for record in records],
                default=0,
            ),
        }

    def _remember_context_pressure_for_node(
        self,
        *,
        node_id: str,
        chars: int,
        source: str,
        cap_chars: int = CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS,
        text: str = "",
    ) -> None:
        cleaned_node_id = str(node_id or "").strip()

        if not cleaned_node_id:
            return

        try:
            cleaned_chars = max(0, int(chars or 0))
        except (TypeError, ValueError):
            cleaned_chars = 0

        try:
            cleaned_cap = max(1, int(cap_chars or CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS))
        except (TypeError, ValueError):
            cleaned_cap = CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS

        cleaned_text = str(text or "").strip()
        cleaned_source = str(source or "runtime").strip() or "runtime"

        existing_entry = dict(
            self.context_pressure_by_node_id.get(cleaned_node_id, {}) or {}
        )
        existing_text = str(existing_entry.get("text", "") or "").strip()

        if not cleaned_text and existing_text:
            cleaned_text = existing_text

        if cleaned_text and existing_text and len(existing_text) > len(cleaned_text):
            cleaned_text = existing_text
            cleaned_chars = max(cleaned_chars, len(existing_text))
            cleaned_source = f"{cleaned_source}+preserved_richer_context"

        if cleaned_text and cleaned_chars <= 0:
            cleaned_chars = len(cleaned_text)

        if cleaned_text and len(cleaned_text) > cleaned_cap:
            cleaned_text = cleaned_text[-cleaned_cap:].strip()
            cleaned_chars = max(cleaned_chars, len(cleaned_text))

        percent = int(round((cleaned_chars / max(cleaned_cap, 1)) * 100))
        percent = max(0, min(100, percent))

        self.context_pressure_by_node_id[cleaned_node_id] = {
            "chars": cleaned_chars,
            "cap_chars": cleaned_cap,
            "percent": percent,
            "ratio": round(cleaned_chars / max(cleaned_cap, 1), 3),
            "source": cleaned_source,
            "text": cleaned_text,
            "v6_12_1b_context_text_available": bool(cleaned_text),
        }

    def _candidate_text_for_context_pressure(self, candidate: Any) -> str:
        if candidate is None:
            return ""

        if isinstance(candidate, dict):
            return str(
                candidate.get("parsed_text")
                or candidate.get("result_summary")
                or candidate.get("raw_response")
                or ""
            ).strip()

        return str(
            getattr(candidate, "parsed_text", "")
            or getattr(candidate, "result_summary", "")
            or getattr(candidate, "raw_response", "")
            or ""
        ).strip()

    def _candidate_owner_node_id_for_context_pressure(
        self,
        candidate: Any,
        fallback_node_id: str,
    ) -> str:
        if candidate is None:
            return fallback_node_id

        if isinstance(candidate, dict):
            return str(
                candidate.get("owner_node_id")
                or candidate.get("node_id")
                or fallback_node_id
                or ""
            ).strip()

        return str(
            getattr(candidate, "owner_node_id", "")
            or getattr(candidate, "node_id", "")
            or fallback_node_id
            or ""
        ).strip()

    def _update_context_pressure_after_step(
        self,
        *,
        result: Any,
        display_node_id: str,
        completed_child_node_id: str,
        child_synthesis: str,
    ) -> None:
        tree = self.map_panel.tree if self.map_panel is not None else None
        root_node_id = self._v6_18_reasoning_root_node_id()

        accumulated_output = str(self.runtime_accumulated_output or "").strip()

        if root_node_id and accumulated_output:
            self._remember_context_pressure_for_node(
                node_id=root_node_id,
                chars=len(accumulated_output),
                source="runtime_accumulated_output",
                text=accumulated_output,
            )

        cleaned_child_synthesis = str(child_synthesis or "").strip()

        if completed_child_node_id and cleaned_child_synthesis:
            self._remember_context_pressure_for_node(
                node_id=completed_child_node_id,
                chars=len(cleaned_child_synthesis),
                source="completed_child_synthesis",
                text=cleaned_child_synthesis,
            )

        parent_node_id = (
            getattr(
                self.step_carryforward_state,
                "propagate_to_parent_node_id",
                "",
            )
            or ""
        )

        if parent_node_id and cleaned_child_synthesis:
            self._remember_context_pressure_for_node(
                node_id=parent_node_id,
                chars=len(cleaned_child_synthesis),
                source="parent_received_child_synthesis",
                text=cleaned_child_synthesis,
            )

        live_candidate_material = getattr(
            self.step_carryforward_state,
            "live_candidate_material_by_decision_point",
            {},
        ) or {}

        for decision_point in (
            "prior_synthesis",
            "answer_synthesis",
            "leaf_execution",
            "compound_artifact",
            "coherence_review_judgment",
        ):
            candidate = live_candidate_material.get(decision_point)

            candidate_text = self._candidate_text_for_context_pressure(candidate)

            if not candidate_text:
                continue

            owner_node_id = self._candidate_owner_node_id_for_context_pressure(
                candidate,
                display_node_id,
            )

            self._remember_context_pressure_for_node(
                node_id=owner_node_id,
                chars=len(candidate_text),
                source=decision_point,
                text=candidate_text,
            )

        artifacts_by_input_name = getattr(
            self.step_carryforward_state,
            "artifacts_by_input_name",
            {},
        ) or {}

        compound_artifact_result = artifacts_by_input_name.get(
            "compound_artifact_result"
        )
        compound_metadata = getattr(
            compound_artifact_result,
            "metadata",
            {},
        ) or {}

        if isinstance(compound_metadata, dict):
            compound_text = str(
                compound_metadata.get("compound_artifact_text", "") or ""
            ).strip()

            if compound_text:
                self._remember_context_pressure_for_node(
                    node_id=display_node_id,
                    chars=len(compound_text),
                    source="compound_artifact_result",
                    text=compound_text,
                )

        coherence_review_result = artifacts_by_input_name.get(
            "coherence_review_result"
        )
        coherence_metadata = getattr(
            coherence_review_result,
            "metadata",
            {},
        ) or {}

        if isinstance(coherence_metadata, dict):
            coherence_text = str(
                coherence_metadata.get("coherence_judgment", "") or ""
            ).strip()

            if coherence_text:
                self._remember_context_pressure_for_node(
                    node_id=display_node_id,
                    chars=len(coherence_text),
                    source="coherence_review_result",
                    text=coherence_text,
                )

        selected_step = getattr(result, "selected_step", None)

        if selected_step is None:
            loop_report = getattr(result, "loop_run_report", None)
            one_step_results = list(getattr(loop_report, "one_step_results", []) or [])

            if one_step_results:
                selected_step = getattr(one_step_results[-1], "selected_step", None)

        step_metadata = getattr(selected_step, "metadata", {}) or {}

        if isinstance(step_metadata, dict):
            accumulated_chars = step_metadata.get("v6_12_accumulated_chars")

            if accumulated_chars is not None:
                metadata_node_id = str(
                    step_metadata.get("node_id")
                    or step_metadata.get("owner_node_id")
                    or display_node_id
                    or ""
                ).strip()

                self._remember_context_pressure_for_node(
                    node_id=metadata_node_id,
                    chars=accumulated_chars,
                    source="v6_12_step_metadata",
                    cap_chars=step_metadata.get(
                        "v6_12_context_cap",
                        CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS,
                    ),
                )


    def _current_runtime_display_node_id(self) -> str:
        selected_node_id = getattr(self.map_panel, "selected_node_id", "") or ""

        if selected_node_id:
            return selected_node_id

        return self._v6_18_reasoning_root_node_id()

    def handle_refresh_requested(self, *, check_provider_status: bool = True) -> None:
        self.map_panel.refresh_from_sources(
            tree=self.map_panel.tree,
            registry=self.runtime_registry,
            trace_registry=self.trace_registry,
            active_node_id=self.active_node_id,
            session_history=self.global_session_history,
            cycle_count=self.runtime_cycle_count,
            context_pressure_by_node_id=self.context_pressure_by_node_id,
            canopy_tree=self.canopy_tree,
            trunk_store=self.trunk_store,
            production_mode_enabled=self.production_mode_enabled,
            production_artifact_label=self._v8_1_artifact_objective_text(),
        )
        self.diagnostic_panel.refresh_from_sources(
            tree=self.map_panel.tree,
            registry=self.runtime_registry,
            workflow=self.runtime_workflow,
            latest_trace_by_node_id=self.latest_trace_by_node_id,
            trace_registry=self.trace_registry,
            latest_parent_consumption_by_node_id=self.latest_parent_consumption_by_node_id,
            runtime_history_state=self.runtime_history_state,
            canopy_tree=self.canopy_tree,
            trunk_store=self.trunk_store,
        )

        if self.map_panel.selected_node_id:
            self.diagnostic_panel.select_node(self.map_panel.selected_node_id)

        self.top_bar.set_agent_count(
            len(self.runtime_registry.states_by_node_id)
        )
        self.top_bar.set_step_count(
            self.step_carryforward_state.step_count
        )
        self._sync_v8_4_canopy_action_states()

        if check_provider_status:
            self.refresh_provider_status_indicator(show_action=False)
            self.status_bar.show_ready(
                "Refresh complete — UI re-read current runtime sources and provider status."
            )
        else:
            self.status_bar.show_ready(
                "Refresh complete — UI re-read current runtime sources."
            )

    def _live_provider_enabled_for_runtime(self) -> bool:
        return bool(getattr(self.ollama_config, "enabled", False))
    
    def _update_current_state_display(self) -> None:
        wf = (
            self.step_carryforward_state.workflow
            if self.step_carryforward_state is not None
            else None
        )
        node_label = getattr(wf, "source_node_label", "") if wf else ""
        result_ref = (
            self.step_carryforward_state.last_result_ref
            if self.step_carryforward_state is not None
            else ""
        )
        phase = _phase_prefix_for_display(result_ref)
        cycle_prefix = (
            f"[Cycle {self.runtime_cycle_count}] "
            if self.runtime_cycle_count > 0
            else ""
        )

        if node_label and result_ref:
            self.status_bar.show_ready(
                f"{cycle_prefix}{node_label} — "
                f"{phase}{_short_result_label(result_ref)}"
            )
    def _build_step_run_kwargs(self) -> dict[str, Any]:
        self._inject_owner_child_contribution_index_for_route_context()
        self._inject_context_pressure_for_route_context()
        self._inject_coverage_index_for_answer_synthesis()

        carryforward_kwargs = self.step_carryforward_state.to_bridge_kwargs()

        child_question_plan = self.runtime_child_question_plan

        # V5.53: If the active workflow is already ready to answer uphill,
        # do not pass a child-question plan. Otherwise the scanner can see
        # both route_child_question and answer_uphill, and route wins priority.
        if bool(getattr(self.runtime_workflow, "ready_to_answer_uphill", False)):
            child_question_plan = None

        return {
            "tree": self.map_panel.tree,
            "registry": self.runtime_registry,
            "workflow": self.runtime_workflow,
            "child_question_plan": child_question_plan,
            "pending_leaf_task_ids": self.runtime_pending_leaf_task_ids,
            "trace_registry": self.trace_registry,
            "handler_registry": self.handler_registry,
            "spread_routing_mode": getattr(
                self.step_carryforward_state,
                "spread_routing_mode",
                "",
            ),
            "spread_target_children": list(
                getattr(
                    self.step_carryforward_state,
                    "spread_target_children",
                    [],
                )
                or []
            ),
            "spread_completed_children": list(
                getattr(
                    self.step_carryforward_state,
                    "spread_completed_children",
                    [],
                )
                or []
            ),
            "spread_compound_artifact": getattr(
                self.step_carryforward_state,
                "spread_compound_artifact",
                "",
            ),
            "spread_cycle_complete": bool(
                getattr(
                    self.step_carryforward_state,
                    "spread_cycle_complete",
                    False,
                )
            ),
            "latest_child_result_text": self.latest_spread_child_result_text,
            "parallel_pending_children": list(
                getattr(
                    self.step_carryforward_state,
                    "parallel_pending_children",
                    [],
                )
                or []
            ),
            "parallel_completed_children": list(
                getattr(
                    self.step_carryforward_state,
                    "parallel_completed_children",
                    [],
                )
                or []
            ),
            "parallel_results_by_child": dict(
                getattr(
                    self.step_carryforward_state,
                    "parallel_results_by_child",
                    {},
                )
                or {}
            ),
            "parallel_cycle_complete": bool(
                getattr(
                    self.step_carryforward_state,
                    "parallel_cycle_complete",
                    False,
                )
            ),
            **carryforward_kwargs,
            "current_global_step_count": self.global_step_count,
        }

    def _sync_runtime_step_limit_from_controls(self) -> None:
        get_step_limit = getattr(self.top_bar, "get_step_limit", None)
        is_step_limit_enabled = getattr(
            self.top_bar,
            "is_step_limit_enabled",
            None,
        )

        if callable(get_step_limit):
            self.runtime_step_limit = int(get_step_limit())

        if callable(is_step_limit_enabled):
            self.runtime_step_limit_enabled = bool(is_step_limit_enabled())

    def _pause_for_runtime_step_limit_if_needed(self) -> bool:
        self._sync_runtime_step_limit_from_controls()

        if not self.runtime_step_limit_enabled:
            return False

        if self.runtime_step_limit <= 0:
            return False

        if self.global_step_count < self.runtime_step_limit:
            return False

        # Pause once per configured threshold. This lets the operator resume
        # after the limit pause without immediately re-pausing on every later
        # step unless they change the threshold.
        if self.runtime_step_limit_last_pause_threshold == self.runtime_step_limit:
            return False

        self.runtime_step_limit_last_pause_threshold = self.runtime_step_limit
        self.top_bar.stop_play_for_runtime_stop("paused")

        message = (
            f"Step limit reached ({self.global_step_count} steps). "
            "Paused. Save corpse or resume."
        )
        self.status_bar.show_paused(message)
        return True

    def _set_live_call_running(self, running: bool) -> None:
        self.live_call_running = bool(running)

        if self.live_call_running:
            self.live_waiting_tick = 0
            self.top_bar.set_live_call_running(True)
            self.status_bar.show_running("Waiting for qwen3.")
            self.live_waiting_timer.start()
            self._sync_v8_4_canopy_action_states()
            return

        self.live_waiting_timer.stop()
        self.top_bar.set_live_call_running(False)
        self._sync_v8_4_canopy_action_states()

    def _update_live_waiting_indicator(self) -> None:
        if not self.live_call_running:
            return

        self.live_waiting_tick += 1
        dots = "." * ((self.live_waiting_tick % 3) + 1)
        self.status_bar.show_running(f"Waiting for qwen3{dots}")

    def _start_live_step_worker(self) -> None:
        if self.live_call_running:
            return

        if self.production_mode_enabled:
            self.status_bar.show_paused(
                "Production mode is active — reasoning steps and seed_check cycles are paused."
            )
            return

        # V6.17: One-time root seed decomposition runs inside the live-worker
        # seam so older live-mode tests still prove handle_step_requested()
        # dispatches through _start_live_step_worker().
        if self._start_seed_decomposition_worker_if_needed():
            return

        run_kwargs = self._build_step_run_kwargs()

        self.live_step_thread = QThread(self)
        self.live_step_worker = CrankshaftLiveStepWorker(run_kwargs=run_kwargs)
        self.live_step_worker.moveToThread(self.live_step_thread)

        self.live_step_thread.started.connect(self.live_step_worker.run)
        self.live_step_worker.finished.connect(self._handle_live_step_finished)
        self.live_step_worker.failed.connect(self._handle_live_step_failed)
        self.live_step_worker.finished.connect(self.live_step_thread.quit)
        self.live_step_worker.failed.connect(self.live_step_thread.quit)
        self.live_step_thread.finished.connect(self.live_step_worker.deleteLater)
        self.live_step_thread.finished.connect(self.live_step_thread.deleteLater)
        self.live_step_thread.finished.connect(self._clear_live_step_worker_refs)

        self._set_live_call_running(True)
        self.live_step_thread.start()

    def _clear_live_step_worker_refs(self) -> None:
        self.live_step_thread = None
        self.live_step_worker = None

    def _handle_live_step_finished(self, result: Any) -> None:
        self._set_live_call_running(False)
        self._handle_step_bridge_result(result)

    def _handle_live_step_failed(self, message: str) -> None:
        self._set_live_call_running(False)
        self.top_bar.stop_play_for_runtime_stop("blocked")
        self.status_bar.show_error(
            f"Live provider step failed before bridge result: {message}"
        )

    def handle_step_requested(self) -> None:
        if self.live_call_running:
            return

        self._sync_runtime_step_limit_from_controls()

        if self.production_mode_enabled:
            self.top_bar.stop_play_for_runtime_stop("paused")
            self.status_bar.show_paused(
                "Production mode is active — use Run Sprout Structure Proposal instead of Step."
            )
            return

        # V5.53.1: Do not re-bootstrap merely because child_question_plan is None.
        # Parent-synthesis handoff intentionally clears runtime_child_question_plan
        # so answer_uphill can win instead of route_child_question.
        if self.runtime_workflow is None:
            self.bootstrap_runtime_sources()

        if self._live_provider_enabled_for_runtime():
            self._start_live_step_worker()
            return

        self.top_bar.set_run_state("stepping")

        result = run_crankshaft_one_step(**self._build_step_run_kwargs())

        self._handle_step_bridge_result(result)

    def _handle_step_bridge_result(self, result: Any) -> None:
        self.latest_bridge_result = result

        if result.updated_trace_registry is not None:
            self.trace_registry = result.updated_trace_registry

        if result.updated_registry is not None:
            self.runtime_registry = result.updated_registry

        self.step_carryforward_state = update_step_carryforward_after_bridge_result(
            state=self.step_carryforward_state,
            bridge_result=result,
            workflow=self.runtime_workflow,
            child_question_plan=self.runtime_child_question_plan,
        )

        # V6.17: Once a seed node has produced its first live interpretation,
        # consume the one-time Model B exemption. Normal growth gates apply
        # after this point.
        self._mark_v6_17_seed_interpretation_done_if_needed(result)

        if (
            self.step_carryforward_state.last_step_type == "route_child_question"
            and _v6_17_clean_text(getattr(result, "last_result_ref", ""))
            == "child_question_route_execution_result"
        ):
            self._v6_22_mark_missing_branch_completion_states_active(
                reason="route_child_question_created_normal_node",
            )

        # V5.67.3: Capture root synthesis for use in the next cycle.
        # Use the node actually responsible for this completed step, not the
        # active carryforward workflow owner. During uphill propagation, the
        # carryforward workflow can still be owned by a child while the step
        # being recorded is the root's live_answer_synthesis_result.
        tree_root_node_id = self._v6_18_reasoning_root_node_id()
        display_node_id = (
            self.step_carryforward_state.last_owner_node_id
            or self._current_runtime_display_node_id()
        )
        # V5.68.4: Extended root synthesis detection for spread cycles.
        # last_owner_node_id may lag behind in spread cycles — also check
        # the latest bridge result node metadata directly.
        _bridge_node_id = (
            getattr(result, "node_id", "")
            or getattr(result, "owner_node_id", "")
            or getattr(getattr(result, "selected_step", None), "node_id", "")
            or getattr(getattr(result, "selected_step", None), "owner_node_id", "")
            or ""
        )
        is_root_synthesis = (
            bool(display_node_id)
            and display_node_id == tree_root_node_id
            and getattr(result, "last_result_ref", "") == "live_answer_synthesis_result"
        ) or (
            bool(_bridge_node_id)
            and _bridge_node_id == tree_root_node_id
            and getattr(result, "last_result_ref", "") == "live_answer_synthesis_result"
        )

        # V5.68.4 fallback: if carryforward ownership lagged and the bridge
        # result does not expose node metadata, use the most recent recorded
        # answer_uphill history entry.
        if (
            not is_root_synthesis
            and getattr(result, "last_result_ref", "") == "live_answer_synthesis_result"
        ):
            _history = (
                getattr(self.runtime_history_state, "entries", [])
                if hasattr(self, "runtime_history_state")
                else []
            )
            _last_synthesis = next(
                (
                    e for e in reversed(list(_history or []))
                    if (
                        e.get("step_type", "") if isinstance(e, dict)
                        else getattr(e, "step_type", "")
                    ) == "answer_uphill"
                ),
                None,
            )

            if _last_synthesis is not None:
                _hist_node_id = (
                    _last_synthesis.get("node_id", "")
                    if isinstance(_last_synthesis, dict)
                    else getattr(_last_synthesis, "node_id", "")
                )
                if _hist_node_id == tree_root_node_id:
                    is_root_synthesis = True
                    display_node_id = _hist_node_id

        if is_root_synthesis:
            live_candidate_material = (
                self.step_carryforward_state.live_candidate_material_by_decision_point
            )
            synthesis_candidate = live_candidate_material.get("answer_synthesis")

            if synthesis_candidate is not None:
                synthesis_text = (
                    getattr(synthesis_candidate, "parsed_text", "")
                    or (
                        synthesis_candidate.get("parsed_text")
                        if isinstance(synthesis_candidate, dict)
                        else ""
                    )
                )
                synthesis_text = str(synthesis_text or "").strip()

                if synthesis_text:
                    new_accumulated = _build_conductor_index(
                        self.child_contribution_index,
                        cap_chars=CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS,
                    )

                    if new_accumulated:
                        self.runtime_accumulated_output = new_accumulated
                        self.runtime_accumulated_output_capture_metadata = {
                            "v5_67_3_root_detection_fixed": True,
                            "v6_13_conductor_index": True,
                            "v6_13_entries": _count_conductor_index_entries(
                                self.child_contribution_index
                            ),
                            "captured_cycle": str(self.runtime_cycle_count),
                            "captured_node_id": display_node_id,
                            "tree_root_node_id": tree_root_node_id,
                            "captured_result_ref": getattr(result, "last_result_ref", ""),
                            "synthesis_text_present": True,
                        }

                    captured_node = (
                        self.map_panel.tree.nodes_by_id.get(display_node_id)
                        if self.map_panel.tree is not None
                        else None
                    )
                    captured_node_label = (
                        getattr(captured_node, "label", "")
                        if captured_node is not None
                        else ""
                    ) or display_node_id or "root"

                    self.runtime_cycle_index.append(
                        {
                            "cycle": self.runtime_cycle_count,
                            "node_id": display_node_id,
                            "node_label": captured_node_label,
                            "result_ref": getattr(result, "last_result_ref", ""),
                            "summary": synthesis_text[:700],
                            "v5_68_pre_a_episode_summary": True,
                        }
                    )

        # V5.62: Clear pending leaf task IDs after execute_leaf fires.
        # The carryforward state now owns completed_leaf_task_ids for the
        # next consume_leaf_result step.
        if self.step_carryforward_state.last_step_type == "execute_leaf":
            self.runtime_pending_leaf_task_ids = []

        if self.step_carryforward_state.workflow is not None:
            self._store_runtime_workflow(self.step_carryforward_state.workflow)

        parent_id = (
            self.step_carryforward_state.propagate_to_parent_node_id or ""
        )
        child_synthesis = (
            self.step_carryforward_state.completed_child_synthesis or ""
        )
        completed_child_node_id = (
            self.step_carryforward_state.last_owner_node_id or ""
        )
        child_activation_id = (
            self.step_carryforward_state.activate_child_node_id or ""
        )
        spread_state = self._spread_state_snapshot()
        spread_target_children = list(
            getattr(
                self.step_carryforward_state,
                "spread_target_children",
                [],
            )
            or []
        )
        spread_child_result_ready = (
            getattr(self.step_carryforward_state, "spread_routing_mode", "") == "sequential"
            and self.step_carryforward_state.last_step_type == "consume_uphill_answer"
            and bool(child_synthesis)
            and completed_child_node_id in spread_target_children
        )

        if spread_child_result_ready:
            self.latest_spread_child_result_text = child_synthesis
            # Do not jump directly to the next spread child yet.
            # The parent must first run compound_artifact + consume_compound_artifact.
            child_activation_id = ""

        self._record_child_contribution_after_consumption(result)

        self._update_context_pressure_after_step(
            result=result,
            display_node_id=display_node_id,
            completed_child_node_id=completed_child_node_id,
            child_synthesis=child_synthesis,
        )

        root_cycle_complete = (
            self.step_carryforward_state.last_step_type == "consume_uphill_answer"
            and not parent_id
        )

        if parent_id and parent_id != completed_child_node_id:
            if parent_id in self.workflow_by_node_id:
                self._switch_active_node(
                    parent_id,
                    child_synthesis,
                    child_node_id=completed_child_node_id,
                    spread_state=spread_state,
                )
            else:
                self._activate_parent_node(
                    parent_id,
                    child_synthesis,
                    child_node_id=completed_child_node_id,
                    spread_state=spread_state,
                )

        self.top_bar.set_step_count(self.step_carryforward_state.step_count)

        one_step_result = (
            result.loop_run_report.one_step_results[-1]
            if result.loop_run_report is not None
            and result.loop_run_report.one_step_results
            else None
        )

        trace_report = (
            getattr(one_step_result, "trace_report", None)
            if one_step_result is not None
            else None
        )

        display_node_id = (
            self.step_carryforward_state.last_owner_node_id
            or self._current_runtime_display_node_id()
        )

        workflow_for_history = self.step_carryforward_state.workflow or self.runtime_workflow
        node_label = (
            getattr(workflow_for_history, "source_node_label", "")
            if workflow_for_history is not None
            else ""
        ) or ""

        if trace_report is not None and display_node_id:
            self.latest_trace_by_node_id[display_node_id] = trace_report

        selected_step_type = result.selected_step_type or "no step"
        stop_reason = result.final_stop_reason or "unknown"
        pause_report_reached = (
            selected_step_type == "pause_report"
            or stop_reason == "pause_report"
        )

        if result.loop_run_report is not None and not pause_report_reached:
            self.global_step_count += 1

            self.runtime_history_state = append_runtime_history_from_bridge_result(
                state=self.runtime_history_state,
                bridge_result=result,
                step_number=self.global_step_count,
                fallback_node_id=display_node_id,
                fallback_node_label=node_label,
            )

            self.global_session_history.append(
                {
                    "global_step": self.global_step_count,
                    "node_id": display_node_id,
                    "node_label": node_label,
                    "step_type": selected_step_type,
                    "result_ref": result.last_result_ref or "",
                    "stop_reason": stop_reason,
                }
            )

        if self._handle_v6_18_seed_check_result_if_needed(result):
            self.handle_refresh_requested(check_provider_status=False)

            if self._pause_for_runtime_step_limit_if_needed():
                return

            return

        if self.step_carryforward_state.last_step_type == "consume_coherence_review":
            self._inject_coherence_review_for_synthesis()

        spread_child_activated = self._activate_next_spread_child_after_compound()

        # V5.57: Step #3 still belongs to the parent in history. After it is
        # recorded, switch active workflow ownership down to the routed child.
        if child_activation_id and not spread_child_activated:
            activation_proposal_text = (
                getattr(
                    self.step_carryforward_state,
                    "activate_child_proposal_text",
                    "",
                )
                or ""
            )
            activation_artifact_type = (
                getattr(
                    self.step_carryforward_state,
                    "activate_child_artifact_type",
                    "",
                )
                or ""
            )
            self._activate_child_node(
                child_activation_id,
                proposal_text=activation_proposal_text,
                spread_state=spread_state,
                artifact_type=activation_artifact_type,
            )

            # V5.71: Parallel spread activates the first child through the
            # existing single-child path, then immediately creates workflows
            # for the remaining pending parallel children from the same parent
            # spread snapshot.
            self._activate_remaining_parallel_children_after_first(
                first_child_id=child_activation_id,
                spread_state=spread_state,
                full_proposal_text=activation_proposal_text,
            )

        self.handle_refresh_requested(check_provider_status=False)

        if getattr(self.step_carryforward_state, "loop_complete", False):
            loop_reason = str(
                getattr(
                    self.step_carryforward_state,
                    "loop_complete_reason",
                    "",
                )
                or "Root signaled completion."
            ).strip()

            self.top_bar.stop_play_for_runtime_stop("paused")
            self.status_bar.show_paused(
                f"Run complete: {loop_reason} Save corpse to review output."
            )
            print(
                f"[V5.72 loop-stop] Complete after {self.global_step_count} steps."
            )
            print(f"[V5.72 loop-stop] Reason: {loop_reason}")
            return

        if root_cycle_complete:
            self.runtime_cycle_count += 1

            # V5.63.1: Do not stop Play on cycle completion.
            # _seed_next_cycle prepares the next question, and Play continues
            # naturally unless a true blocker or pause condition appears.

            root_label = (
                getattr(self.step_carryforward_state.workflow, "source_node_label", "")
                if self.step_carryforward_state.workflow is not None
                else ""
            ) or node_label

            self.status_bar.show_ready(
                (
                    f"Cycle {self.runtime_cycle_count} complete — {root_label}. "
                    "Ready for next cycle."
                )
                if root_label
                else (
                    f"Cycle {self.runtime_cycle_count} complete — "
                    "ready for next cycle."
                )
            )

            if getattr(self.step_carryforward_state, "loop_complete", False):
                loop_reason = str(
                    getattr(
                        self.step_carryforward_state,
                        "loop_complete_reason",
                        "",
                    )
                    or "Root signaled completion."
                ).strip()

                self.top_bar.stop_play_for_runtime_stop("paused")
                self.handle_refresh_requested(check_provider_status=False)
                self.status_bar.show_paused(
                    f"Run complete: {loop_reason} Save corpse to review output."
                )
                print(
                    f"[V5.72 loop-stop] Complete after {self.global_step_count} steps."
                )
                print(f"[V5.72 loop-stop] Reason: {loop_reason}")
                return

            self._seed_next_cycle()
            self.handle_refresh_requested(check_provider_status=False)

            if self._pause_for_runtime_step_limit_if_needed():
                return

            return

        if self._pause_for_runtime_step_limit_if_needed():
            return

        if pause_report_reached:
            action = (
                "Runtime paused — no eligible visible map movement remains "
                "for the current carryforward chain."
            )
            self.top_bar.stop_play_for_runtime_stop("paused")
        elif result.loop_run_report is not None:
            action = (
                f"Step {self.step_carryforward_state.step_count} complete — "
                f"{selected_step_type} "
                f"-> {result.last_result_ref or 'no result'} | stop={stop_reason}"
            )
        else:
            action = "Step blocked — no loop run report."

        if result.blocking_flags:
            action = f"{action} | blockers={', '.join(result.blocking_flags)}"
            self.top_bar.stop_play_for_runtime_stop("blocked")

        if self.step_carryforward_state.warning_flags:
            action = (
                f"{action} | carryforward warnings="
                f"{', '.join(self.step_carryforward_state.warning_flags)}"
            )

        if pause_report_reached:
            self.status_bar.show_paused(action)
        elif result.blocking_flags:
            self.status_bar.show_blocked(action)
        else:
            if self.top_bar.is_playing():
                self.top_bar.set_run_state("playing")
            else:
                self.top_bar.set_run_state("ready")

            self._update_current_state_display()

        if result.final_stop_reason == "pause_report":
            self.top_bar.stop_play_for_runtime_stop("paused")
        elif result.final_stop_reason in {"blocked", "missing_handler"}:
            self.top_bar.stop_play_for_runtime_stop("blocked")

    def handle_play_requested(self) -> None:
        if self.production_mode_enabled:
            self.top_bar.stop_play_for_runtime_stop("paused")
            self.status_bar.show_paused(
                "Production mode is active — root/Seed reasoning is paused. "
                "Run Sprout Structure Proposal from the Registry menu."
            )
            return

        self.top_bar.set_run_state("playing")
        self.status_bar.show_running(
            "Play started — timer will emit repeated Step requests until Pause, "
            "blocked, missing_handler, or pause_report."
        )

    def handle_pause_requested(self) -> None:
        self.top_bar.set_run_state("paused")
        self.status_bar.show_paused(
            "Paused by operator — repeated Step signals stopped."
        )


def build_crankshaft_main_window() -> CrankshaftMainWindow:
    return CrankshaftMainWindow()


def inspect_crankshaft_ui_shell(
    window: CrankshaftMainWindow,
) -> CrankshaftUiShellReport:
    top_bar = window.findChild(QFrame, "crankshaft_top_bar")
    map_panel = window.findChild(QFrame, "crankshaft_map_panel")
    diagnostic_panel = window.findChild(QFrame, "crankshaft_diagnostic_panel")
    status_bar = window.findChild(QStatusBar, "crankshaft_bottom_status_bar")

    provider_label = window.findChild(QLabel, "crankshaft_status_provider_label")
    live_provider_toggle = window.findChild(
        QAction,
        "crankshaft_toggle_live_provider_action",
    )

    save_run_capture_action = window.findChild(
        QAction,
        "crankshaft_save_run_capture_action",
    )

    play_button = window.findChild(QPushButton, "crankshaft_play_button")
    pause_button = window.findChild(QPushButton, "crankshaft_pause_button")
    step_button = window.findChild(QPushButton, "crankshaft_step_button")
    refresh_button = window.findChild(QPushButton, "crankshaft_refresh_button")

    blocking_flags: list[str] = []

    if top_bar is None:
        blocking_flags.append("missing_top_bar")

    if map_panel is None:
        blocking_flags.append("missing_left_map_panel")

    if diagnostic_panel is None:
        blocking_flags.append("missing_right_diagnostic_panel")

    if status_bar is None:
        blocking_flags.append("missing_bottom_status_bar")

    if play_button is None:
        blocking_flags.append("missing_play_button")

    if pause_button is None:
        blocking_flags.append("missing_pause_button")

    if step_button is None:
        blocking_flags.append("missing_step_button")

    if refresh_button is None:
        blocking_flags.append("missing_refresh_button")

    return CrankshaftUiShellReport(
        version=CRANKSHAFT_UI_VERSION,
        built=not blocking_flags,
        window_title=window.windowTitle(),
        top_bar_present=top_bar is not None,
        left_map_panel_present=map_panel is not None,
        right_diagnostic_panel_present=diagnostic_panel is not None,
        bottom_status_bar_present=status_bar is not None,
        provider_status_indicator_present=provider_label is not None,
        live_provider_toggle_present=live_provider_toggle is not None,
        provider_status_check_on_refresh=True,
        provider_check_does_not_run_on_step=True,
        play_button_present=play_button is not None,
        pause_button_present=pause_button is not None,
        step_button_present=step_button is not None,
        refresh_button_present=refresh_button is not None,
        placeholder_only=True,
        pyqt6_shell_created=True,
        runtime_bridge_connected=False,
        objective_tree_data_connected=False,
        diagnostic_data_connected=False,
        run_controls_connected=False,
        calls_live_provider=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        creates_runtime_tasks=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        blocking_flags=blocking_flags,
        metadata={
            "v5_41_slice": "V5.41.2",
            "v5_43_patch": "pause_report_semantics_cleanup",
            "next_milestone": "V5.43.2 Runtime History List",
            "manual_verification_required": True,
            "save_run_capture_action_present": save_run_capture_action is not None,
            "v5_47_5_save_run_capture_ui": True,
        },
    )


def validate_crankshaft_ui_shell_report(
    report: Optional[CrankshaftUiShellReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_crankshaft_ui_shell_report"]

    if report.version != CRANKSHAFT_UI_VERSION:
        blockers.append("invalid_crankshaft_ui_shell_version")

    if not report.built:
        blockers.append("crankshaft_ui_shell_not_built")

    if report.window_title != CRANKSHAFT_UI_WINDOW_TITLE:
        blockers.append("invalid_crankshaft_ui_window_title")

    required_true_flags = {
        "top_bar_present": report.top_bar_present,
        "left_map_panel_present": report.left_map_panel_present,
        "right_diagnostic_panel_present": report.right_diagnostic_panel_present,
        "bottom_status_bar_present": report.bottom_status_bar_present,
        "provider_status_indicator_present": report.provider_status_indicator_present,
        "live_provider_toggle_present": report.live_provider_toggle_present,
        "provider_status_check_on_refresh": report.provider_status_check_on_refresh,
        "provider_check_does_not_run_on_step": report.provider_check_does_not_run_on_step,
        "play_button_present": report.play_button_present,
        "pause_button_present": report.pause_button_present,
        "step_button_present": report.step_button_present,
        "refresh_button_present": report.refresh_button_present,
        "placeholder_only": report.placeholder_only,
        "pyqt6_shell_created": report.pyqt6_shell_created,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"crankshaft_ui_shell_requires_{flag_name}")

    forbidden_true_flags = {
        "runtime_bridge_connected": report.runtime_bridge_connected,
        "objective_tree_data_connected": report.objective_tree_data_connected,
        "diagnostic_data_connected": report.diagnostic_data_connected,
        "run_controls_connected": report.run_controls_connected,
        "calls_live_provider": report.calls_live_provider,
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"crankshaft_ui_shell_may_not_{flag_name}")

    blockers.extend(report.blocking_flags)

    return blockers


def main() -> int:
    app = QApplication(sys.argv)

    window = build_crankshaft_main_window()
    window.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())