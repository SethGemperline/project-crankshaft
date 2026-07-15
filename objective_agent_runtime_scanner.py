from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PAUSE_ONLY,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COHERENCE_REVIEW,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPOUND_ARTIFACT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COHERENCE_REVIEW,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COMPOUND_ARTIFACT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_REALIZE_LEAF_NEED,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROLL_PREREQUISITE_READINESS,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SEED_CHECK,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SURFACE_MISSING_OWNER,
    OBJECTIVE_AGENT_RUNTIME_STEP_VERSION,
    OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_PAUSE_AFTER_STEP,
    ObjectiveAgentRuntimeStep,
    make_objective_agent_runtime_step,
    make_runtime_step_boundary,
    make_runtime_step_expected_mutation,
    make_runtime_step_ref,
    validate_objective_agent_runtime_step,
)

from objective_tree import (
    BRANCH_COMPLETION_STATE_ACTIVE,
    BRANCH_COMPLETION_STATE_CONTRIBUTED,
    BRANCH_COMPLETION_STATE_KEY,
    BRANCH_COMPLETION_STATE_SEEDED,
)


# ============================================================
# PROJECT CRANKSHAFT V5.25.2
# RUNTIME ELIGIBILITY SCANNER
# ============================================================
#
# What this module does:
# - Scans known ObjectiveAgent runtime artifacts.
# - Produces eligible RuntimeStep candidates.
# - Uses the V5.25.1 RuntimeStep contract.
# - Does not choose the next step.
# - Does not execute any step.
#
# Boundary:
# - Scanner/report only.
# - Does not plan/prioritize a single next step.
# - Does not execute any step.
# - Does not loop.
# - Does not route child questions.
# - Does not answer child questions.
# - Does not consume child answers.
# - Does not create, execute, or consume leaf work.
# - Does not complete prerequisites.
# - Does not roll prerequisite readiness.
# - Does not build or consume uphill answers.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.


OBJECTIVE_AGENT_RUNTIME_SCANNER_VERSION = "v5_25_2_runtime_eligibility_scanner"

OBJECTIVE_AGENT_RUNTIME_SCAN_STATUS_CANDIDATES_FOUND = "runtime_candidates_found"
OBJECTIVE_AGENT_RUNTIME_SCAN_STATUS_NO_ELIGIBLE_STEPS = "runtime_no_eligible_steps"
OBJECTIVE_AGENT_RUNTIME_SCAN_STATUS_BLOCKED = "runtime_scan_blocked"

OBJECTIVE_AGENT_RUNTIME_SCAN_KIND = "objective_agent_runtime_eligibility_scan"

# V6.12: Model B Condition 3 — Pressure Floor.
# Minimum accumulated output (chars) before a node may propose children.
# Low and lenient — safety protocol, not an intelligence constraint.
# A node with zero accumulated output has done no work and cannot grow.
ORGANIC_GROWTH_PRESSURE_FLOOR_CHARS: int = 100

# V6.12: Context cap used for pressure ratio calculation.
# Matches the accumulated output cap in the prompt builder.
ORGANIC_GROWTH_CONTEXT_CAP_CHARS: int = 2000

# V7.12: Recency tiebreak for routing among same-rank children.
# Stored on node metadata; no new persistence layer.
V7_12_LAST_ROUTED_GLOBAL_STEP_METADATA_KEY = "v7_12_last_routed_global_step"

# V8.9: Absolute routing wait-time aging.
#
# A node that waits longer than a normal rotation may rise above ordinary
# CONTRIBUTED-tier churn. The ceiling remains rank 3, so aging can never
# outrank ACTIVE (rank 1) or PENDING_DEPTH (rank 2).
V8_9_ROUTING_AGE_ORIGIN_GLOBAL_STEP_METADATA_KEY = (
    "v8_9_routing_age_origin_global_step"
)
V8_9_ROUTING_AGING_ESCALATION_THRESHOLD_STEPS: int = 24
V8_9_ROUTING_AGED_PRIORITY_CEILING: int = 3

# V7.13: Chainmail load cap for per-branch direct children.
BRANCH_WIDTH_CAP: int = 6


@dataclass(frozen=True)
class ObjectiveAgentRuntimeEligibilityScanReport:
    version: str
    scanned: bool

    scan_id: str
    scan_kind: str
    status: str

    candidate_step_count: int = 0
    eligible_step_count: int = 0
    blocked_step_count: int = 0
    pause_step_count: int = 0

    candidate_step_types: list[str] = field(default_factory=list)
    eligible_steps: list[ObjectiveAgentRuntimeStep] = field(default_factory=list)

    inspected_artifact_kinds: list[str] = field(default_factory=list)

    # V5.25.2 boundary: scanner/report only.
    scans_runtime_state: bool = True
    chooses_next_step: bool = False
    executes_step: bool = False
    runs_loop: bool = False

    routes_child_questions: bool = False
    answers_child_questions: bool = False
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False

    realizes_leaf_needs: bool = False
    executes_leaf_tasks: bool = False
    consumes_leaf_results: bool = False

    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False

    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    judgment_control_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        payload["eligible_steps"] = [
            step.to_dict()
            for step in self.eligible_steps
        ]

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _bool_attr(obj: Any, name: str, default: bool = False) -> bool:
    if obj is None:
        return default

    return bool(getattr(obj, name, default))


def _text_attr(obj: Any, name: str, default: str = "") -> str:
    if obj is None:
        return default

    return _clean_text(getattr(obj, name, default))


def _int_attr(obj: Any, name: str, default: int = 0) -> int:
    if obj is None:
        return default

    try:
        return int(getattr(obj, name, default) or 0)
    except (TypeError, ValueError):
        return default


def _list_attr(obj: Any, name: str) -> list[Any]:
    if obj is None:
        return []

    value = getattr(obj, name, [])

    if value is None:
        return []

    return list(value)

def _dict_attr(obj: Any, name: str) -> dict[str, Any]:
    if obj is None:
        return {}

    value = getattr(obj, name, {}) or {}

    if isinstance(obj, dict):
        value = obj.get(name, {}) or {}

    if isinstance(value, dict):
        return dict(value)

    return {}

def _workflow_source_node_from_objective_tree(
    *,
    workflow: Any,
    objective_tree: Any,
) -> Any:
    if workflow is None or objective_tree is None:
        return None

    source_node_id = _text_attr(workflow, "source_node_id")

    if not source_node_id:
        return None

    nodes_by_id = getattr(objective_tree, "nodes_by_id", {}) or {}

    if not isinstance(nodes_by_id, dict):
        return None

    return nodes_by_id.get(source_node_id)


def _workflow_source_node_metadata(
    *,
    workflow: Any,
    objective_tree: Any,
) -> dict[str, Any]:
    source_node = _workflow_source_node_from_objective_tree(
        workflow=workflow,
        objective_tree=objective_tree,
    )

    if source_node is None:
        return {}

    metadata = getattr(source_node, "metadata", {}) or {}

    if isinstance(metadata, dict):
        return dict(metadata)

    return {}

def _workflow_source_is_v6_18_seed_node(
    *,
    workflow: Any,
    objective_tree: Any,
) -> bool:
    metadata = _workflow_source_node_metadata(
        workflow=workflow,
        objective_tree=objective_tree,
    )

    return bool(metadata.get("v6_18_seed_node", False))

def _workflow_source_organic_growth_enabled(
    *,
    workflow: Any,
    objective_tree: Any,
) -> bool:
    metadata = _workflow_source_node_metadata(
        workflow=workflow,
        objective_tree=objective_tree,
    )

    return bool(metadata.get("organic_growth_enabled", False))


def _objective_tree_has_organic_growth_enabled(objective_tree: Any) -> bool:
    """
    V6.9.1: Tree-wide organic-growth detector.

    Answer-uphill steps do not reliably carry the ObjectiveTree object into
    the live handler. The scanner has the tree here, so inject a stable boolean
    into answer_uphill step metadata.
    """
    if objective_tree is None:
        return False

    nodes_by_id = getattr(objective_tree, "nodes_by_id", {}) or {}

    if isinstance(objective_tree, dict):
        nodes_by_id = objective_tree.get("nodes_by_id", {}) or {}

    if not isinstance(nodes_by_id, dict):
        return False

    for node_obj in nodes_by_id.values():
        node_metadata = getattr(node_obj, "metadata", {}) or {}

        if isinstance(node_obj, dict):
            node_metadata = node_obj.get("metadata", {}) or {}

        if (
            isinstance(node_metadata, dict)
            and node_metadata.get("organic_growth_enabled")
        ):
            return True

    return False


def _object_to_dict(value: Any) -> Any:
    if value is None:
        return None

    if hasattr(value, "to_dict") and callable(value.to_dict):
        return value.to_dict()

    if hasattr(value, "__dataclass_fields__"):
        return asdict(value)

    if isinstance(value, dict):
        return dict(value)

    return repr(value)


def _live_candidate_material_payload(
    live_candidate_material_by_decision_point: Any,
    decision_point: str,
) -> dict[str, Any]:
    if not isinstance(live_candidate_material_by_decision_point, dict):
        return {}

    material = live_candidate_material_by_decision_point.get(decision_point)

    if material is None:
        return {}

    payload = _object_to_dict(material)

    if isinstance(payload, dict):
        return dict(payload)

    return {}

def _artifact_present(obj: Any) -> bool:
    return obj is not None


def _v6_12_1a_pressure_text_from_value(value: Any) -> str:
    if value is None:
        return ""

    parts: list[str] = []

    def add(candidate: Any) -> None:
        cleaned = _clean_text(candidate)

        if cleaned and cleaned not in parts:
            parts.append(cleaned)

    if isinstance(value, str):
        add(value)
        return "\n".join(parts).strip()

    if isinstance(value, list):
        for item in value:
            add(_v6_12_1a_pressure_text_from_value(item))

        return "\n".join(parts).strip()

    if isinstance(value, dict):
        for key in [
            "parsed_text",
            "result_summary",
            "raw_response",
            "summary",
            "text",
            "output",
            "result",
            "objective_interpretation",
            "parsed_leaf_output",
            "compound_artifact",
            "accepted_proposal_text",
        ]:
            add(value.get(key, ""))

        metadata = value.get("metadata", {}) or {}

        if isinstance(metadata, dict):
            for key in [
                "objective_interpretation",
                "parsed_leaf_output",
                "compound_artifact",
                "accepted_proposal_text",
            ]:
                add(metadata.get(key, ""))

            parsed_output = metadata.get("parsed_output", {}) or {}

            if isinstance(parsed_output, dict):
                for key in [
                    "parsed_text",
                    "result_summary",
                    "raw_text",
                    "response_text",
                    "text",
                    "output",
                ]:
                    add(parsed_output.get(key, ""))

        return "\n".join(parts).strip()

    for key in [
        "parsed_text",
        "result_summary",
        "raw_response",
        "summary",
        "text",
        "output",
        "result",
    ]:
        add(getattr(value, key, ""))

    return "\n".join(parts).strip()


def _v6_12_1a_add_pressure_source(
    sources: list[dict[str, Any]],
    *,
    source: str,
    value: Any,
) -> None:
    text = _v6_12_1a_pressure_text_from_value(value)

    if not text:
        return

    sources.append(
        {
            "source": _clean_text(source) or "unknown",
            "chars": len(text),
            "text": text,
        }
    )


def _v6_12_1a_pressure_source_from_context(
    *,
    live_candidate_material_by_decision_point: Optional[dict[str, Any]],
    latest_child_result_text: str = "",
    child_contribution_index: Optional[list[Any]] = None,
    owner_node_id: str = "",
) -> dict[str, Any]:
    sources: list[dict[str, Any]] = []

    for decision_point in [
        "prior_synthesis",
        "context_pressure",
        "answer_synthesis",
        "compound_artifact",
        "leaf_execution",
        "child_results",
        "episodic_index_candidate",
    ]:
        payload = _live_candidate_material_payload(
            live_candidate_material_by_decision_point,
            decision_point,
        )
        _v6_12_1a_add_pressure_source(
            sources,
            source=decision_point,
            value=payload,
        )

    if isinstance(live_candidate_material_by_decision_point, dict):
        raw_child_results = live_candidate_material_by_decision_point.get(
            "child_results"
        )
        _v6_12_1a_add_pressure_source(
            sources,
            source="child_results_raw",
            value=raw_child_results,
        )

    _v6_12_1a_add_pressure_source(
        sources,
        source="latest_child_result_text",
        value=latest_child_result_text,
    )

    contribution_lines: list[str] = []
    cleaned_owner_node_id = _clean_text(owner_node_id)

    for contribution in list(child_contribution_index or []):
        if not isinstance(contribution, dict):
            continue

        if not contribution.get("v5_73_child_contribution"):
            continue

        parent_id = _clean_text(contribution.get("parent_node_id", ""))
        contributing_child_id = _clean_text(
            contribution.get("contributing_child_node_id", "")
        )

        if cleaned_owner_node_id and (
            parent_id != cleaned_owner_node_id
            and contributing_child_id != cleaned_owner_node_id
        ):
            continue

        child_label = _clean_text(
            contribution.get("contributing_child_label", "")
        )
        absorbed_by = _clean_text(contribution.get("absorbed_by", ""))
        source_result_ref = _clean_text(contribution.get("source_result_ref", ""))

        line = child_label or contributing_child_id

        if absorbed_by:
            line = f"{line} contributed via {absorbed_by}".strip()

        if source_result_ref:
            line = f"{line} ({source_result_ref})".strip()

        if line:
            contribution_lines.append(line)

    _v6_12_1a_add_pressure_source(
        sources,
        source="child_contribution_index",
        value="\n".join(contribution_lines),
    )

    if not sources:
        return {
            "source": "none",
            "chars": 0,
            "text": "",
            "source_count": 0,
        }

    best_source = max(
        sources,
        key=lambda item: int(item.get("chars", 0) or 0),
    )

    return {
        "source": best_source.get("source", "unknown"),
        "chars": int(best_source.get("chars", 0) or 0),
        "text": best_source.get("text", ""),
        "source_count": len(sources),
    }


def _workflow_ref(workflow: Any) -> list:
    workflow_id = _text_attr(workflow, "workflow_id")

    if not workflow_id:
        return []

    return [
        make_runtime_step_ref(
            ref_type="workflow",
            ref_id=workflow_id,
            label=_text_attr(workflow, "source_node_label"),
            role="workflow",
            metadata={
                "workflow_status": _text_attr(workflow, "status"),
                "ready_to_answer_uphill": _bool_attr(
                    workflow,
                    "ready_to_answer_uphill",
                ),
            },
        )
    ]


def _agent_ref(
    *,
    node_id: str,
    label: str,
    role: str,
) -> list:
    cleaned_node_id = _clean_text(node_id)

    if not cleaned_node_id:
        return []

    return [
        make_runtime_step_ref(
            ref_type="objective_agent",
            ref_id=cleaned_node_id,
            label=label,
            role=role,
        )
    ]


def _append_if_valid(
    *,
    steps: list[ObjectiveAgentRuntimeStep],
    step: ObjectiveAgentRuntimeStep,
    warning_flags: list[str],
    blocking_flags: list[str],
) -> None:
    validation = validate_objective_agent_runtime_step(step)

    if validation.is_valid:
        steps.append(step)
        warning_flags.extend(validation.warning_flags)
        return

    blocking_flags.extend(validation.blocking_flags)


def _make_pause_step(
    *,
    scan_id: str,
    reason: str,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentRuntimeStep:
    return make_objective_agent_runtime_step(
        step_id=f"{scan_id}_pause_report",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PAUSE_ONLY,
        title="Pause runtime",
        rationale=reason,
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="none",
            mutation_summary="Report scanner pause state without mutation.",
        ),
        boundary=make_runtime_step_boundary(),
        eligible=False,
        eligibility_reason=reason,
        priority=0,
        stop_behavior=OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_PAUSE_AFTER_STEP,
        pause_after_step=True,
        scanner_id=scan_id,
        blocking_flags=list(blocking_flags or []),
    )

def _v6_18_node_id(node: Any) -> str:
    if node is None:
        return ""

    if isinstance(node, dict):
        return _clean_text(
            node.get("objective_node_id", "")
            or node.get("node_id", "")
        )

    return _clean_text(
        getattr(node, "objective_node_id", "")
        or getattr(node, "node_id", "")
    )


def _v6_18_node_label(node: Any) -> str:
    if node is None:
        return ""

    if isinstance(node, dict):
        return _clean_text(node.get("label", ""))

    return _clean_text(getattr(node, "label", ""))


def _v6_18_node_parent_id(node: Any) -> str:
    if node is None:
        return ""

    if isinstance(node, dict):
        return _clean_text(
            node.get("parent_objective_node_id", "")
            or node.get("parent_node_id", "")
        )

    return _clean_text(
        getattr(node, "parent_objective_node_id", "")
        or getattr(node, "parent_node_id", "")
    )


def _v6_18_node_metadata(node: Any) -> dict[str, Any]:
    if node is None:
        return {}

    metadata = node.get("metadata", {}) if isinstance(node, dict) else getattr(
        node,
        "metadata",
        {},
    )

    if isinstance(metadata, dict):
        return dict(metadata)

    return {}


def _v6_22_node_metadata_ref(node: Any) -> dict[str, Any]:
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

def _v7_12_safe_int(value: Any, fallback: int = -1) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return int(fallback)


def _v7_12_last_routed_global_step(node: Any) -> int:
    metadata = _v6_18_node_metadata(node)

    return _v7_12_safe_int(
        metadata.get(V7_12_LAST_ROUTED_GLOBAL_STEP_METADATA_KEY, -1),
        fallback=-1,
    )


def _v8_9_routing_age_origin_global_step(
    *,
    node: Any,
    current_global_step_count: Any,
) -> tuple[int, str]:
    """
    Resolve the point from which this node's current routing wait began.

    Last route is authoritative when available. Before the first route, use
    existing creation-step metadata when present. Older nodes without such
    metadata receive a stable first-observation origin so their wait can begin
    accumulating without requiring a new persistence layer.
    """
    last_routed_global_step = (
        _v7_12_last_routed_global_step(node)
    )

    if last_routed_global_step >= 0:
        return (
            last_routed_global_step,
            "last_routed_global_step",
        )

    metadata = _v6_22_node_metadata_ref(node)

    candidate_creation_keys = [
        V8_9_ROUTING_AGE_ORIGIN_GLOBAL_STEP_METADATA_KEY,
        "created_global_step",
        "creation_global_step",
        "node_created_global_step",
        "v6_17_created_global_step",
        "v6_19_created_global_step",
        "v7_11_created_global_step",
    ]

    for metadata_key in candidate_creation_keys:
        candidate_step = _v7_12_safe_int(
            metadata.get(metadata_key, None),
            fallback=-1,
        )

        if candidate_step < 0:
            continue

        metadata[
            V8_9_ROUTING_AGE_ORIGIN_GLOBAL_STEP_METADATA_KEY
        ] = candidate_step
        metadata[
            "v8_9_routing_age_origin_source"
        ] = metadata_key

        return candidate_step, metadata_key

    resolved_current_step = _v7_12_safe_int(
        current_global_step_count,
        fallback=-1,
    )

    if resolved_current_step < 0:
        return -1, "unavailable"

    metadata[
        V8_9_ROUTING_AGE_ORIGIN_GLOBAL_STEP_METADATA_KEY
    ] = resolved_current_step
    metadata[
        "v8_9_routing_age_origin_source"
    ] = "first_priority_observation"

    return (
        resolved_current_step,
        "first_priority_observation",
    )


def _v7_12_int_field_from_object(value: Any, field_names: list[str]) -> int:
    if value is None:
        return -1

    for field_name in list(field_names or []):
        if isinstance(value, dict):
            candidate = value.get(field_name, None)
        else:
            candidate = getattr(value, field_name, None)

        parsed = _v7_12_safe_int(candidate, fallback=-1)

        if parsed >= 0:
            return parsed

    if isinstance(value, dict):
        metadata = value.get("metadata", {}) or {}
    else:
        metadata = getattr(value, "metadata", {}) or {}

    if isinstance(metadata, dict):
        for field_name in list(field_names or []):
            parsed = _v7_12_safe_int(metadata.get(field_name, None), fallback=-1)

            if parsed >= 0:
                return parsed

    return -1


def _v7_12_resolve_current_route_global_step(
    *,
    current_global_step_count: Any = -1,
    workflow: Any = None,
    objective_tree: Any = None,
    child_nodes: Optional[list[Any]] = None,
) -> int:
    explicit_step = _v7_12_safe_int(current_global_step_count, fallback=-1)

    if explicit_step >= 0:
        return explicit_step

    candidate_field_names = [
        "current_global_step_count",
        "global_step_count",
        "runtime_global_step_count",
        "global_step",
        "step_count",
    ]

    for value in [workflow, objective_tree]:
        object_step = _v7_12_int_field_from_object(
            value,
            candidate_field_names,
        )

        if object_step >= 0:
            return object_step

    latest_seen = -1

    for child_node in list(child_nodes or []):
        latest_seen = max(latest_seen, _v7_12_last_routed_global_step(child_node))

    return latest_seen + 1


def _v7_12_mark_route_target_selected(
    *,
    node: Any,
    current_global_step_count: Any,
) -> dict[str, Any]:
    node_id = _v6_18_node_id(node)
    node_label = _v6_18_node_label(node)
    previous_step = _v7_12_last_routed_global_step(node)
    resolved_step = _v7_12_safe_int(
        current_global_step_count,
        fallback=previous_step + 1,
    )

    if resolved_step < 0:
        resolved_step = 0

    metadata = _v6_22_node_metadata_ref(node)

    if metadata:
        metadata[V7_12_LAST_ROUTED_GLOBAL_STEP_METADATA_KEY] = resolved_step
        metadata["v7_12_last_routed_update_reason"] = "route_target_selected"

    return {
        "node_id": node_id,
        "node_label": node_label,
        "previous_last_routed_global_step": previous_step,
        "current_last_routed_global_step": resolved_step,
        "updated": bool(metadata),
    }

def _v6_22_mark_seeded_node_active(node: Any) -> dict[str, Any]:
    metadata = _v6_22_node_metadata_ref(node)
    node_id = _v6_18_node_id(node)
    node_label = _v6_18_node_label(node)

    current_state = _clean_text(
        metadata.get(BRANCH_COMPLETION_STATE_KEY, "")
    )

    result = {
        "node_id": node_id,
        "node_label": node_label,
        "previous_state": current_state,
        "current_state": current_state,
        "transitioned": False,
        "missing_state": False,
        "repaired_missing_state": False,
    }

    if node is None:
        result["missing_state"] = True
        return result

    if current_state == BRANCH_COMPLETION_STATE_SEEDED:
        metadata[BRANCH_COMPLETION_STATE_KEY] = BRANCH_COMPLETION_STATE_ACTIVE
        metadata["v6_22_branch_completion_last_transition"] = (
            "seeded_to_active"
        )
        metadata["v6_22_branch_completion_last_transition_reason"] = (
            "runtime_candidate_selected"
        )

        result["current_state"] = BRANCH_COMPLETION_STATE_ACTIVE
        result["transitioned"] = True
        return result

    if not current_state:
        metadata[BRANCH_COMPLETION_STATE_KEY] = BRANCH_COMPLETION_STATE_ACTIVE
        metadata["v6_22_branch_completion_last_transition"] = (
            "missing_to_active"
        )
        metadata["v6_22_branch_completion_last_transition_reason"] = (
            "runtime_candidate_selected"
        )
        metadata["v6_22_branch_completion_repaired_missing_state"] = True

        result["current_state"] = BRANCH_COMPLETION_STATE_ACTIVE
        result["transitioned"] = True
        result["repaired_missing_state"] = True
        return result

    return result


def _v6_22_mark_seeded_node_active_by_id(
    *,
    objective_tree: Any,
    node_id: str,
) -> dict[str, Any]:
    nodes_by_id = _v6_18_nodes_by_id(objective_tree)
    node = nodes_by_id.get(_clean_text(node_id))

    return _v6_22_mark_seeded_node_active(node)


def _v6_18_nodes_by_id(objective_tree: Any) -> dict[str, Any]:
    if objective_tree is None:
        return {}

    nodes_by_id = getattr(objective_tree, "nodes_by_id", {}) or {}

    if isinstance(objective_tree, dict):
        nodes_by_id = objective_tree.get("nodes_by_id", {}) or {}

    if isinstance(nodes_by_id, dict):
        return nodes_by_id

    return {}


def _v6_22_node_completion_state(node: Any) -> str:
    metadata = _v6_18_node_metadata(node)

    return _clean_text(metadata.get(BRANCH_COMPLETION_STATE_KEY, ""))


def _v6_22_node_child_ids(node: Any) -> list[str]:
    if node is None:
        return []

    if isinstance(node, dict):
        raw_child_ids = node.get("child_objective_node_ids", []) or []
    else:
        raw_child_ids = getattr(node, "child_objective_node_ids", []) or []

    return [
        _clean_text(child_id)
        for child_id in list(raw_child_ids or [])
        if _clean_text(child_id)
    ]


def _v7_13_branch_direct_child_count(node: Any) -> int:
    return len(_v6_22_node_child_ids(node))


def _v7_13_branch_width_saturated(node: Any) -> bool:
    return _v7_13_branch_direct_child_count(node) >= BRANCH_WIDTH_CAP


def _v7_15_branch_recursive_pending_depth_report(
    *,
    node: Any,
    objective_tree: Any,
    visited_node_ids: Optional[set[str]] = None,
    path_labels: Optional[list[str]] = None,
) -> dict[str, Any]:
    """
    V7.15: Recursively inspect the full subtree beneath a branch.

    This is intentionally separate from the V6.22 direct-child pending-depth
    helper, which still governs local routing/drain behavior.
    """
    node_id = _v6_18_node_id(node)
    node_label = _v6_18_node_label(node) or node_id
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

    nodes_by_id = _v6_18_nodes_by_id(objective_tree)
    pending_descendants: list[dict[str, Any]] = []
    blocking_flags: list[str] = []
    cycle_detected = False
    current_path = [*path, node_label or node_id]

    for child_id in _v6_22_node_child_ids(node):
        child_node = nodes_by_id.get(child_id)

        if child_node is None:
            continue

        child_label = _v6_18_node_label(child_node) or child_id
        child_state = _v6_22_node_completion_state(child_node)
        child_path = [*current_path, child_label]

        if child_state in {
            BRANCH_COMPLETION_STATE_SEEDED,
            BRANCH_COMPLETION_STATE_ACTIVE,
        }:
            pending_descendants.append(
                {
                    "node_id": _v6_18_node_id(child_node) or child_id,
                    "node_label": child_label,
                    "branch_completion_state": child_state,
                    "path": " / ".join(label for label in child_path if label),
                }
            )

        child_report = _v7_15_branch_recursive_pending_depth_report(
            node=child_node,
            objective_tree=objective_tree,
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


def _v7_15_branch_has_recursive_pending_depth(
    node: Any,
    objective_tree: Any,
) -> bool:
    return bool(
        _v7_15_branch_recursive_pending_depth_report(
            node=node,
            objective_tree=objective_tree,
        ).get("has_recursive_pending_depth", False)
    )


def _v6_22_node_has_pending_depth(node: Any, objective_tree: Any) -> bool:
    if _v6_22_node_completion_state(node) != BRANCH_COMPLETION_STATE_CONTRIBUTED:
        return False

    nodes_by_id = _v6_18_nodes_by_id(objective_tree)

    for child_id in _v6_22_node_child_ids(node):
        child_node = nodes_by_id.get(child_id)

        if child_node is None:
            continue

        if _v6_22_node_completion_state(child_node) == BRANCH_COMPLETION_STATE_SEEDED:
            return True

    return False


def _v6_22_branch_routing_priority_record(
    *,
    node: Any,
    objective_tree: Any,
    original_index: int,
) -> dict[str, Any]:
    state = _v6_22_node_completion_state(node)
    has_pending_depth = _v6_22_node_has_pending_depth(node, objective_tree)
    direct_child_count = _v7_13_branch_direct_child_count(node)
    width_saturated = _v7_13_branch_width_saturated(node)

    if state == BRANCH_COMPLETION_STATE_ACTIVE:
        priority_rank = 1
        priority_label = "active"
    elif has_pending_depth:
        priority_rank = 2
        priority_label = "pending_depth"
    elif state == BRANCH_COMPLETION_STATE_CONTRIBUTED:
        priority_rank = 3
        priority_label = "contributed"
    elif state == BRANCH_COMPLETION_STATE_SEEDED:
        priority_rank = 4
        priority_label = "seeded"
    else:
        priority_rank = 5
        priority_label = "missing"

    return {
        "node_id": _v6_18_node_id(node),
        "node_label": _v6_18_node_label(node),
        "branch_completion_state": state,
        "has_pending_depth": has_pending_depth,
        "routing_priority_rank": priority_rank,
        "routing_priority_label": priority_label,
        "last_routed_global_step": _v7_12_last_routed_global_step(node),
        "direct_child_count": direct_child_count,
        "branch_width_cap": BRANCH_WIDTH_CAP,
        "width_status": "saturated" if width_saturated else "open",
        "widen_available": not width_saturated,
        "original_index": original_index,
    }


def _v6_22_contextual_child_priority_record(
    *,
    priority_record: dict[str, Any],
    owner_node: Any = None,
    objective_tree: Any = None,
) -> dict[str, Any]:
    updated_record = dict(priority_record)
    owner_has_pending_depth = _v6_22_node_has_pending_depth(
        owner_node,
        objective_tree,
    )

    if not owner_has_pending_depth:
        return updated_record

    state = _clean_text(updated_record.get("branch_completion_state", ""))
    has_pending_depth = bool(updated_record.get("has_pending_depth", False))
    base_priority_rank = int(
        updated_record.get("routing_priority_rank", 99) or 99
    )
    base_priority_label = _clean_text(
        updated_record.get("routing_priority_label", "")
    )

    if state == BRANCH_COMPLETION_STATE_ACTIVE:
        priority_rank = 1
        priority_label = "active"
    elif state == BRANCH_COMPLETION_STATE_SEEDED:
        priority_rank = 2
        priority_label = "seeded_pending_depth_drain"
    elif has_pending_depth:
        priority_rank = 3
        priority_label = "pending_depth"
    elif state == BRANCH_COMPLETION_STATE_CONTRIBUTED:
        priority_rank = 4
        priority_label = "contributed"
    else:
        priority_rank = 5
        priority_label = base_priority_label or "missing"

    updated_record["routing_priority_rank"] = priority_rank
    updated_record["routing_priority_label"] = priority_label
    updated_record["v6_22_owner_pending_depth_child_priority_applied"] = True
    updated_record["v6_22_owner_pending_depth_child_priority_mode"] = (
        "direct_seeded_children_before_contributed"
    )
    updated_record["v6_22_base_routing_priority_rank"] = base_priority_rank
    updated_record["v6_22_base_routing_priority_label"] = base_priority_label

    return updated_record


def _v8_9_apply_routing_aging(
    *,
    priority_record: dict[str, Any],
    node: Any,
    current_global_step_count: Any,
) -> dict[str, Any]:
    """
    Layer bounded wait-time aging over the completed V6.22 priority record.

    Aging may promote stale ordinary work to rank 3 and may break rank-3 ties
    ahead of unaged churn. It never promotes anything above ACTIVE rank 1 or
    PENDING_DEPTH rank 2.
    """
    updated_record = dict(priority_record)

    current_global_step = _v7_12_safe_int(
        current_global_step_count,
        fallback=-1,
    )
    wait_origin_global_step, wait_origin_source = (
        _v8_9_routing_age_origin_global_step(
            node=node,
            current_global_step_count=current_global_step,
        )
    )

    wait_steps = 0

    if (
        current_global_step >= 0
        and wait_origin_global_step >= 0
    ):
        wait_steps = max(
            0,
            current_global_step - wait_origin_global_step,
        )

    base_priority_rank = _v7_12_safe_int(
        updated_record.get(
            "routing_priority_rank",
            99,
        ),
        fallback=99,
    )
    base_priority_label = _clean_text(
        updated_record.get(
            "routing_priority_label",
            "",
        )
    )

    aging_eligible = bool(
        base_priority_rank
        >= V8_9_ROUTING_AGED_PRIORITY_CEILING
    )
    aging_applied = bool(
        aging_eligible
        and current_global_step >= 0
        and wait_origin_global_step >= 0
        and wait_steps
        > V8_9_ROUTING_AGING_ESCALATION_THRESHOLD_STEPS
    )

    effective_priority_rank = base_priority_rank

    if aging_applied:
        effective_priority_rank = min(
            base_priority_rank,
            V8_9_ROUTING_AGED_PRIORITY_CEILING,
        )

    updated_record[
        "v8_9_routing_aging_checked"
    ] = True
    updated_record[
        "v8_9_routing_aging_eligible"
    ] = aging_eligible
    updated_record[
        "v8_9_routing_aging_applied"
    ] = aging_applied
    updated_record[
        "v8_9_routing_wait_origin_global_step"
    ] = wait_origin_global_step
    updated_record[
        "v8_9_routing_wait_origin_source"
    ] = wait_origin_source
    updated_record[
        "v8_9_routing_current_global_step"
    ] = current_global_step
    updated_record[
        "v8_9_routing_wait_steps"
    ] = wait_steps
    updated_record[
        "v8_9_routing_aging_threshold_steps"
    ] = (
        V8_9_ROUTING_AGING_ESCALATION_THRESHOLD_STEPS
    )
    updated_record[
        "v8_9_routing_aged_priority_ceiling"
    ] = V8_9_ROUTING_AGED_PRIORITY_CEILING
    updated_record[
        "v8_9_base_routing_priority_rank"
    ] = base_priority_rank
    updated_record[
        "v8_9_base_routing_priority_label"
    ] = base_priority_label
    updated_record[
        "v8_9_effective_routing_priority_rank"
    ] = effective_priority_rank
    updated_record[
        "routing_priority_rank"
    ] = effective_priority_rank

    if aging_applied:
        updated_record[
            "routing_priority_label"
        ] = (
            f"aged_{base_priority_label or 'ordinary'}"
        )

    return updated_record


def _v6_22_sequential_sweep_in_progress(
    *,
    spread_routing_mode: str = "",
    spread_target_children: Optional[list[str]] = None,
    spread_completed_children: Optional[list[str]] = None,
    spread_cycle_complete: bool = False,
) -> bool:
    if _clean_text(spread_routing_mode) != "sequential":
        return False

    if bool(spread_cycle_complete):
        return False

    target_children = [
        _clean_text(child_id)
        for child_id in list(spread_target_children or [])
        if _clean_text(child_id)
    ]
    completed_children = {
        _clean_text(child_id)
        for child_id in list(spread_completed_children or [])
        if _clean_text(child_id)
    }

    return any(child_id not in completed_children for child_id in target_children)


def _v6_22_order_child_nodes_for_routing(
    *,
    child_nodes: list[Any],
    objective_tree: Any,
    owner_node: Any = None,
    spread_routing_mode: str = "",
    spread_target_children: Optional[list[str]] = None,
    spread_completed_children: Optional[list[str]] = None,
    spread_cycle_complete: bool = False,
    current_global_step_count: Any = -1,
) -> tuple[list[Any], list[dict[str, Any]], bool]:
    child_nodes = list(child_nodes or [])

    resolved_current_global_step = (
        _v7_12_resolve_current_route_global_step(
            current_global_step_count=(
                current_global_step_count
            ),
            objective_tree=objective_tree,
            child_nodes=child_nodes,
        )
    )

    priority_records = [
        _v8_9_apply_routing_aging(
            priority_record=(
                _v6_22_contextual_child_priority_record(
                    priority_record=(
                        _v6_22_branch_routing_priority_record(
                            node=child_node,
                            objective_tree=objective_tree,
                            original_index=index,
                        )
                    ),
                    owner_node=owner_node,
                    objective_tree=objective_tree,
                )
            ),
            node=child_node,
            current_global_step_count=(
                resolved_current_global_step
            ),
        )
        for index, child_node in enumerate(
            child_nodes
        )
    ]

    if _v6_22_sequential_sweep_in_progress(
        spread_routing_mode=spread_routing_mode,
        spread_target_children=spread_target_children,
        spread_completed_children=spread_completed_children,
        spread_cycle_complete=spread_cycle_complete,
    ):
        return child_nodes, priority_records, False

    ordered_pairs = sorted(
        zip(child_nodes, priority_records),
        key=lambda pair: (
            int(
                pair[1].get(
                    "routing_priority_rank",
                    99,
                )
                or 99
            ),
            (
                0
                if bool(
                    pair[1].get(
                        "v8_9_routing_aging_applied",
                        False,
                    )
                )
                else 1
            ),
            int(
                pair[1].get(
                    "last_routed_global_step",
                    -1,
                )
            ),
            int(
                pair[1].get(
                    "original_index",
                    0,
                )
                or 0
            ),
        ),
    )

    ordered_nodes = [
        node
        for node, _record in ordered_pairs
    ]
    ordered_records = [
        dict(record)
        for _node, record in ordered_pairs
    ]
    reordered = (
        [id(node) for node in ordered_nodes]
        != [id(node) for node in child_nodes]
    )

    return (
        ordered_nodes,
        ordered_records,
        reordered,
    )


def _v6_22_branch_priority_context_lines(
    priority_records: list[dict[str, Any]],
) -> list[str]:
    if not priority_records:
        return []

    if any(
        bool(record.get("v6_22_owner_pending_depth_child_priority_applied", False))
        for record in priority_records
    ):
        lines = [
            "V6.22 branch routing priority is in pending-depth drain mode: active first, direct seeded children second, pending_depth third, contributed fourth.",
            "Use the first eligible branch in this priority list before lower-priority branches:",
        ]
    else:
        lines = [
            "V6.22 branch routing priority is active first, pending_depth second, contributed third, seeded last.",
            "Use the first eligible branch in this priority list before lower-priority branches:",
        ]

    for record in priority_records[:8]:
        label = _clean_text(record.get("node_label", "")) or _clean_text(
            record.get("node_id", "")
        )
        state = _clean_text(record.get("branch_completion_state", "")) or "missing"
        priority_label = _clean_text(record.get("routing_priority_label", ""))
        pending_depth = "yes" if bool(record.get("has_pending_depth", False)) else "no"
        last_routed_global_step = int(
            record.get("last_routed_global_step", -1)
        )
        direct_child_count = int(record.get("direct_child_count", 0) or 0)
        width_status = _clean_text(record.get("width_status", "open")) or "open"
        widen_available = "yes" if bool(record.get("widen_available", True)) else "no"
        v8_9_wait_steps = int(
            record.get(
                "v8_9_routing_wait_steps",
                0,
            )
            or 0
        )
        v8_9_aging_applied = (
            "yes"
            if bool(
                record.get(
                    "v8_9_routing_aging_applied",
                    False,
                )
            )
            else "no"
        )

        lines.append(
            f"- {label}: priority={priority_label}, "
            f"completion_state={state}, pending_depth={pending_depth}, "
            f"direct_child_count={direct_child_count}, "
            f"width_status={width_status}, "
            f"WIDEN_AVAILABLE={widen_available}, "
            f"last_routed_global_step={last_routed_global_step}, "
            f"wait_steps={v8_9_wait_steps}, "
            f"AGING_APPLIED={v8_9_aging_applied}"
        )

    return lines


def _v6_22_priority_target_context_text(
    *,
    priority_record: dict[str, Any],
    priority_records: list[dict[str, Any]],
    original_route_text: str = "",
) -> str:
    target_label = _clean_text(priority_record.get("node_label", ""))
    target_id = _clean_text(priority_record.get("node_id", ""))
    target_name = target_label or target_id

    if not target_name:
        return _clean_text(original_route_text)

    priority_label = _clean_text(
        priority_record.get("routing_priority_label", "")
    ) or "unknown"
    pending_depth = (
        "yes"
        if bool(priority_record.get("has_pending_depth", False))
        else "no"
    )

    lines = [
        f"V6.22 ROUTING PRIORITY OVERRIDE: Route the next question to {target_name}.",
        (
            f"{target_name} is the highest-priority branch now available "
            f"(priority={priority_label}, pending_depth={pending_depth})."
        ),
        (
            "Ignore any older route text that names a different branch; "
            "that older text is secondary context only."
        ),
        f"TARGET must be exactly: {target_name}",
    ]

    original_text = _clean_text(original_route_text)

    if original_text:
        lines.extend(
            [
                "",
                "Older route request / secondary context:",
                original_text,
            ]
        )

    priority_context = "\n".join(
        _v6_22_branch_priority_context_lines(priority_records)
    ).strip()

    if priority_context:
        lines.extend(
            [
                "",
                priority_context,
            ]
        )

    return "\n".join(lines).strip()


def _v6_22_retarget_proposal_text(
    *,
    proposal_text: str,
    target_label: str,
) -> tuple[str, bool]:
    cleaned_target_label = _clean_text(target_label)
    cleaned_proposal_text = _clean_text(proposal_text)

    if not cleaned_target_label:
        return cleaned_proposal_text, False

    lines = list(cleaned_proposal_text.splitlines())

    for index, line in enumerate(lines):
        stripped_line = _clean_text(line)

        if not stripped_line.upper().startswith("TARGET:"):
            continue

        current_target = _clean_text(stripped_line.split(":", 1)[1])

        if current_target == cleaned_target_label:
            return "\n".join(lines).strip(), False

        lines[index] = f"TARGET: {cleaned_target_label}"
        return "\n".join(lines).strip(), True

    if not lines:
        return f"TARGET: {cleaned_target_label}", True

    return (
        f"TARGET: {cleaned_target_label}\n"
        f"{cleaned_proposal_text}"
    ).strip(), True


def _v6_18_find_seed_node(objective_tree: Any) -> Any:
    for node in _v6_18_nodes_by_id(objective_tree).values():
        metadata = _v6_18_node_metadata(node)

        if metadata.get("v6_18_seed_node"):
            return node

    return None


def _v6_18_bool_field(value: Any, key: str) -> bool:
    if value is None:
        return False

    if isinstance(value, dict):
        return bool(value.get(key, False))

    return bool(getattr(value, key, False))


def _v6_18_child_contribution_count_for_parent(
    *,
    parent_node_id: str,
    child_contribution_index: Optional[list[Any]] = None,
    live_candidate_material_by_decision_point: Optional[dict[str, Any]] = None,
) -> int:
    cleaned_parent_node_id = _clean_text(parent_node_id)

    if not cleaned_parent_node_id:
        return 0

    trusted_contributions = list(child_contribution_index or [])

    episodic_index_candidate = _live_candidate_material_payload(
        live_candidate_material_by_decision_point,
        "episodic_index_candidate",
    )

    if episodic_index_candidate:
        episodic_metadata = episodic_index_candidate.get("metadata", {}) or {}

        if isinstance(episodic_metadata, dict):
            raw_child_contribution_index = (
                episodic_metadata.get("child_contribution_index") or []
            )

            if isinstance(raw_child_contribution_index, list):
                trusted_contributions.extend(raw_child_contribution_index)

    contributed_child_ids: set[str] = set()
    contributed_child_labels: set[str] = set()

    for contribution in trusted_contributions:
        if not isinstance(contribution, dict):
            continue

        if not contribution.get("v5_73_child_contribution"):
            continue

        contribution_parent_id = _clean_text(
            contribution.get("parent_node_id", "")
        )

        if contribution_parent_id != cleaned_parent_node_id:
            continue

        child_id = _clean_text(
            contribution.get("contributing_child_node_id", "")
        )
        child_label = _clean_text(
            contribution.get("contributing_child_label", "")
        )

        if child_id:
            contributed_child_ids.add(child_id)

        if child_label:
            contributed_child_labels.add(child_label)

    return max(len(contributed_child_ids), len(contributed_child_labels))

def _v6_19_child_contribution_cycle_signature_for_parent(
    *,
    parent_node_id: str,
    ready_answer_id: str,
    child_contribution_index: Optional[list[Any]] = None,
    live_candidate_material_by_decision_point: Optional[dict[str, Any]] = None,
) -> str:
    """
    V6.19 Section 3.4: Build a Seed-check cycle signature.

    V6.18 deduped Seed checks by ready_answer_id only. In the live V6.19 loop,
    that id can remain stable across multiple Story Outline synthesis cycles,
    which prevents Seed from waking again after later child contributions.

    This signature uses trusted child-contribution events for the reasoning root.
    When another child contribution is absorbed, the signature changes and Seed
    may run once for that new synthesis cycle.
    """
    cleaned_parent_node_id = _clean_text(parent_node_id)
    cleaned_ready_answer_id = _clean_text(ready_answer_id)

    if not cleaned_parent_node_id:
        return ""

    trusted_contributions = list(child_contribution_index or [])

    episodic_index_candidate = _live_candidate_material_payload(
        live_candidate_material_by_decision_point,
        "episodic_index_candidate",
    )

    if episodic_index_candidate:
        episodic_metadata = episodic_index_candidate.get("metadata", {}) or {}

        if isinstance(episodic_metadata, dict):
            raw_child_contribution_index = (
                episodic_metadata.get("child_contribution_index") or []
            )

            if isinstance(raw_child_contribution_index, list):
                trusted_contributions.extend(raw_child_contribution_index)

    contribution_events: list[tuple[str, str, str, str, str]] = []
    seen_event_keys: set[tuple[str, str, str, str, str]] = set()

    for contribution in trusted_contributions:
        if not isinstance(contribution, dict):
            continue

        if not contribution.get("v5_73_child_contribution"):
            continue

        contribution_parent_id = _clean_text(
            contribution.get("parent_node_id", "")
        )

        if contribution_parent_id != cleaned_parent_node_id:
            continue

        child_id = _clean_text(
            contribution.get("contributing_child_node_id", "")
        )
        child_label = _clean_text(
            contribution.get("contributing_child_label", "")
        )
        contribution_cycle = _clean_text(
            contribution.get("contribution_cycle", "")
        )
        source_result_ref = _clean_text(
            contribution.get("source_result_ref", "")
        )
        summary_prefix = _clean_text(
            contribution.get("contribution_synthesis_summary", "")
        )[:120]

        event_key = (
            child_id,
            child_label,
            contribution_cycle,
            source_result_ref,
            summary_prefix,
        )

        if event_key in seen_event_keys:
            continue

        seen_event_keys.add(event_key)
        contribution_events.append(event_key)

    if not contribution_events:
        return (
            f"{cleaned_ready_answer_id or 'ready_answer'}"
            f"|parent:{cleaned_parent_node_id}"
            "|events:0"
        )

    latest_child_id, latest_child_label, latest_cycle, latest_ref, latest_summary = (
        contribution_events[-1]
    )

    latest_child = latest_child_id or latest_child_label or "unknown_child"
    latest_cycle = latest_cycle or "unknown_cycle"
    latest_ref = latest_ref or "unknown_ref"
    latest_summary_len = len(latest_summary or "")

    return (
        f"{cleaned_ready_answer_id or 'ready_answer'}"
        f"|parent:{cleaned_parent_node_id}"
        f"|events:{len(contribution_events)}"
        f"|latest_cycle:{latest_cycle}"
        f"|latest_child:{latest_child}"
        f"|latest_ref:{latest_ref}"
        f"|latest_summary_len:{latest_summary_len}"
    )

def _scan_seed_check_candidate(
    *,
    scan_id: str,
    workflow: Any,
    ready_answer_result: Any,
    objective_tree: Any = None,
    child_contribution_index: Optional[list[Any]] = None,
    live_candidate_material_by_decision_point: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
) -> Optional[ObjectiveAgentRuntimeStep]:
    """
    V6.18/V6.19: Emit a seed_check candidate at the natural root synthesis seam.

    V6.19 Section 3.4 changes dedup from "same ready answer id" to
    "same trusted synthesis-cycle signature." This allows Seed to run once after
    each new Story Outline child contribution is absorbed, while still blocking
    duplicate Seed checks for the same synthesis cycle.
    """
    if not _artifact_present(ready_answer_result):
        return None

    if not _v6_18_bool_field(ready_answer_result, "built"):
        return None

    seed_node = _v6_18_find_seed_node(objective_tree)

    if seed_node is None:
        return None

    seed_node_id = _v6_18_node_id(seed_node)

    if not seed_node_id:
        return None

    nodes_by_id = _v6_18_nodes_by_id(objective_tree)
    owner_node_id = _text_attr(workflow, "source_node_id")

    if not owner_node_id:
        return None

    owner_node = nodes_by_id.get(owner_node_id)

    if owner_node is None:
        return None

    if _v6_18_node_parent_id(owner_node) != seed_node_id:
        return None

    child_contribution_count = _v6_18_child_contribution_count_for_parent(
        parent_node_id=owner_node_id,
        child_contribution_index=child_contribution_index,
        live_candidate_material_by_decision_point=live_candidate_material_by_decision_point,
    )

    if child_contribution_count <= 0:
        return None

    local_warning_flags = warning_flags if warning_flags is not None else []
    v6_22_seed_branch_records: list[dict[str, Any]] = []
    v6_22_seed_depth_clear_contributed_branch_records: list[dict[str, Any]] = []
    v6_22_seed_pending_depth_branch_records: list[dict[str, Any]] = []

    for child_id in _v6_22_node_child_ids(owner_node):
        child_node = nodes_by_id.get(child_id)

        if child_node is None:
            continue

        child_state = _v6_22_node_completion_state(child_node)
        child_has_pending_depth = _v6_22_node_has_pending_depth(
            child_node,
            objective_tree,
        )
        child_recursive_pending_depth_report = (
            _v7_15_branch_recursive_pending_depth_report(
                node=child_node,
                objective_tree=objective_tree,
            )
        )
        child_local_branch_mature = bool(
            child_state == BRANCH_COMPLETION_STATE_CONTRIBUTED
            and not child_has_pending_depth
        )
        child_recursive_tree_mature = bool(
            child_local_branch_mature
            and not child_recursive_pending_depth_report.get(
                "has_recursive_pending_depth",
                False,
            )
        )
        child_record = {
            "node_id": _v6_18_node_id(child_node),
            "node_label": _v6_18_node_label(child_node),
            "branch_completion_state": child_state,
            "has_pending_depth": child_has_pending_depth,
            "child_count": len(_v6_22_node_child_ids(child_node)),
            "direct_child_count": _v7_13_branch_direct_child_count(child_node),
            "branch_width_cap": BRANCH_WIDTH_CAP,
            "width_status": (
                "saturated"
                if _v7_13_branch_width_saturated(child_node)
                else "open"
            ),
            "widen_available": (
                not _v7_13_branch_width_saturated(child_node)
            ),
            "v7_15_local_branch_mature": child_local_branch_mature,
            "v7_15_recursive_pending_depth": bool(
                child_recursive_pending_depth_report.get(
                    "has_recursive_pending_depth",
                    False,
                )
            ),
            "v7_15_recursive_pending_descendant_count": int(
                child_recursive_pending_depth_report.get(
                    "pending_descendant_count",
                    0,
                )
                or 0
            ),
            "v7_15_recursive_pending_descendants": list(
                child_recursive_pending_depth_report.get(
                    "pending_descendants",
                    [],
                )
                or []
            ),
            "v7_15_recursive_tree_mature": child_recursive_tree_mature,
            "v7_15_recursive_pending_depth_cycle_detected": bool(
                child_recursive_pending_depth_report.get(
                    "cycle_detected",
                    False,
                )
            ),
            "v7_15_recursive_pending_depth_blocking_flags": list(
                child_recursive_pending_depth_report.get(
                    "blocking_flags",
                    [],
                )
                or []
            ),
            "seed_growth_eligible": bool(
                child_state == BRANCH_COMPLETION_STATE_CONTRIBUTED
                and not child_has_pending_depth
            ),
        }

        v6_22_seed_branch_records.append(child_record)

        if child_state != BRANCH_COMPLETION_STATE_CONTRIBUTED:
            continue

        if child_has_pending_depth:
            v6_22_seed_pending_depth_branch_records.append(child_record)
            continue

        v6_22_seed_depth_clear_contributed_branch_records.append(child_record)

    if not v6_22_seed_depth_clear_contributed_branch_records:
        if v6_22_seed_pending_depth_branch_records:
            local_warning_flags.append("v6_22_seed_blocked_pending_depth_exists")

        return None

    seed_metadata = _v6_18_node_metadata(seed_node)
    owner_label = (
        _text_attr(workflow, "source_node_label")
        or _v6_18_node_label(owner_node)
        or owner_node_id
    )
    seed_label = _v6_18_node_label(seed_node) or "Seed"
    seed_conductor_active = bool(seed_metadata.get("seed_conductor_active", False))

    ready_answer_base_id = (
        _text_attr(ready_answer_result, "answer_id")
        or _text_attr(ready_answer_result, "result_id")
        or f"ready_answer_{owner_node_id}"
    )
    seed_check_cycle_signature = _v6_19_child_contribution_cycle_signature_for_parent(
        parent_node_id=owner_node_id,
        ready_answer_id=ready_answer_base_id,
        child_contribution_index=child_contribution_index,
        live_candidate_material_by_decision_point=live_candidate_material_by_decision_point,
    )
    ready_answer_id = seed_check_cycle_signature or ready_answer_base_id

    if (
        _clean_text(seed_metadata.get("v6_18_last_seed_check_ready_answer_id", ""))
        == ready_answer_id
    ):
        return None

    root_recursive_pending_depth_report = (
        _v7_15_branch_recursive_pending_depth_report(
            node=owner_node,
            objective_tree=objective_tree,
        )
    )
    v7_15_local_branch_mature = bool(
        v6_22_seed_branch_records
        and all(
            bool(record.get("v7_15_local_branch_mature", False))
            for record in v6_22_seed_branch_records
        )
    )
    v7_15_recursive_tree_mature = bool(
        v7_15_local_branch_mature
        and not root_recursive_pending_depth_report.get(
            "has_recursive_pending_depth",
            False,
        )
    )

    return make_objective_agent_runtime_step(
        step_id=f"{scan_id}_seed_check",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SEED_CHECK,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        title="Seed conductor check",
        rationale="Root synthesis cycle complete — checking Seed for growth decisions.",
        source_refs=[
            make_runtime_step_ref(
                ref_type="ready_uphill_answer_result",
                ref_id=ready_answer_id,
                label="Root synthesis cycle complete",
                role="root_synthesis_cycle",
                metadata={
                    "root_node_id": owner_node_id,
                    "root_node_label": owner_label,
                    "child_contribution_count": child_contribution_count,
                    "v6_19_ready_answer_base_id": ready_answer_base_id,
                    "v6_19_seed_check_cycle_signature": seed_check_cycle_signature,
                    "v6_19_seed_dedup_guard": "contribution_cycle_signature",
                },
            )
        ],
        target_refs=_agent_ref(
            node_id=seed_node_id,
            label=seed_label,
            role="seed_conductor",
        ),
        workflow_refs=_workflow_ref(workflow),
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="seed_check",
            mutation_summary="Run Seed conductor bootstrap check at root synthesis cycle boundary.",
            expected_node_metadata_change="Seed check metadata may be refreshed by handler.",
            expected_result_ref="seed_check_stub_result",
            expected_completion_signal="seed_check_complete",
        ),
        boundary=make_runtime_step_boundary(
            may_mutate_node_metadata=True,
        ),
        eligible=True,
        eligibility_reason=(
            "Root synthesis cycle complete — checking Seed for growth decisions"
        ),
        priority=110,
        scanner_id=scan_id,
        metadata={
            "v6_18_seed_check": True,
            "v6_18_root_synthesis_cycle_complete": True,
            "v6_18_seed_node_id": seed_node_id,
            "v6_18_seed_node_label": seed_label,
            "v6_18_root_child_node_id": owner_node_id,
            "v6_18_root_child_node_label": owner_label,
            "v6_18_child_contribution_count": child_contribution_count,
            "v6_18_ready_answer_id": ready_answer_id,
            "v6_19_ready_answer_base_id": ready_answer_base_id,
            "v6_19_seed_check_cycle_signature": seed_check_cycle_signature,
            "v6_19_seed_dedup_guard": "contribution_cycle_signature",
            "v6_22_seed_eligibility_checked": True,
            "v6_22_seed_branch_records": v6_22_seed_branch_records,
            "v6_22_seed_depth_clear_contributed_branch_count": len(
                v6_22_seed_depth_clear_contributed_branch_records
            ),
            "v6_22_seed_depth_clear_contributed_branches": (
                v6_22_seed_depth_clear_contributed_branch_records
            ),
            "v6_22_seed_pending_depth_branch_count": len(
                v6_22_seed_pending_depth_branch_records
            ),
            "v6_22_seed_pending_depth_branches": (
                v6_22_seed_pending_depth_branch_records
            ),
            "v7_15_local_branch_mature": v7_15_local_branch_mature,
            "v7_15_recursive_tree_mature": v7_15_recursive_tree_mature,
            "v7_15_recursive_pending_depth": bool(
                root_recursive_pending_depth_report.get(
                    "has_recursive_pending_depth",
                    False,
                )
            ),
            "v7_15_recursive_pending_descendant_count": int(
                root_recursive_pending_depth_report.get(
                    "pending_descendant_count",
                    0,
                )
                or 0
            ),
            "v7_15_recursive_pending_descendants": list(
                root_recursive_pending_depth_report.get(
                    "pending_descendants",
                    [],
                )
                or []
            ),
            "v7_15_recursive_pending_depth_cycle_detected": bool(
                root_recursive_pending_depth_report.get(
                    "cycle_detected",
                    False,
                )
            ),
            "v7_15_recursive_pending_depth_blocking_flags": list(
                root_recursive_pending_depth_report.get(
                    "blocking_flags",
                    [],
                )
                or []
            ),
            "seed_conductor_active": seed_conductor_active,
            "seed_conducted": False,
            "reason": (
                ""
                if seed_conductor_active
                else "conductor_not_yet_active"
            ),
            "mutates_objective_tree_structure": False,
            "calls_live_provider": False,
            "creates_runtime_tasks": False,
        },
    )

def _scan_route_child_question_candidate(
    *,
    scan_id: str,
    child_question_plan: Any,
    child_route_execution_result: Any,
    workflow: Any,
    live_candidate_material_by_decision_point: Optional[dict[str, Any]] = None,
    objective_tree: Any = None,
    spread_routing_mode: str = "",
    spread_target_children: Optional[list[str]] = None,
    spread_completed_children: Optional[list[str]] = None,
    spread_cycle_complete: bool = False,
    current_global_step_count: Any = -1,
) -> Optional[ObjectiveAgentRuntimeStep]:
    if not _artifact_present(child_question_plan):
        return None

    planned_count = _int_attr(child_question_plan, "planned_question_count")

    if planned_count <= 0:
        return None

    if _bool_attr(child_route_execution_result, "executed"):
        return None

    plan_id = _text_attr(child_question_plan, "plan_id")

    fallback_target_node_id = (
        _text_attr(child_question_plan, "target_node_id")
        or _text_attr(child_question_plan, "source_node_id")
    )
    fallback_target_label = (
        _text_attr(child_question_plan, "target_node_label")
        or _text_attr(child_question_plan, "source_node_label")
    )

    # V5.60.1: The route step is owned by the active workflow source node.
    # The child_question_plan target is only the deterministic fallback target.
    # If the route step targets the fallback child, the live prompt thinks the
    # child is the current objective and qwen3 will naturally pick that child.
    owner_node_id = (
        _text_attr(workflow, "source_node_id")
        or _text_attr(child_question_plan, "source_node_id")
        or fallback_target_node_id
    )
    owner_label = (
        _text_attr(workflow, "source_node_label")
        or _text_attr(child_question_plan, "source_node_label")
        or fallback_target_label
    )

    parent_node_id = (
        _text_attr(workflow, "parent_source_node_id")
        or owner_node_id
    )
    parent_label = (
        _text_attr(workflow, "parent_source_node_label")
        or owner_label
    )

    if _workflow_source_is_v6_18_seed_node(
        workflow=workflow,
        objective_tree=objective_tree,
    ):
        return None

    route_question_text = _text_attr(child_question_plan, "question_text")

    live_objective_interpretation = _live_candidate_material_payload(
        live_candidate_material_by_decision_point,
        "objective_interpretation",
    )
    live_child_proposal = _live_candidate_material_payload(
        live_candidate_material_by_decision_point,
        "child_proposal",
    )
    prior_synthesis_candidate = _live_candidate_material_payload(
        live_candidate_material_by_decision_point,
        "prior_synthesis",
    )
    episodic_index_candidate = _live_candidate_material_payload(
        live_candidate_material_by_decision_point,
        "episodic_index_candidate",
    )

    step_metadata: dict[str, Any] = {
        "node_id": owner_node_id,
        "node_label": owner_label,
        "parent_node_id": parent_node_id,
        "parent_node_label": parent_label,
        "fallback_target_node_id": fallback_target_node_id,
        "fallback_target_node_label": fallback_target_label,
        "objective_interpretation_parent_context": (
            f"Address the objective: {owner_label or owner_node_id}."
        ),
        "v5_60_1_route_owner_is_workflow_source": True,
        "v6_15_2_interpretation_context_neutralized": True,
    }

    v6_22_route_transition = _v6_22_mark_seeded_node_active_by_id(
        objective_tree=objective_tree,
        node_id=owner_node_id,
    )
    step_metadata["v6_22_branch_completion_transition_checked"] = True
    step_metadata["v6_22_branch_completion_transitioned_to_active"] = bool(
        v6_22_route_transition.get("transitioned", False)
    )
    step_metadata["v6_22_branch_completion_missing_state"] = bool(
        v6_22_route_transition.get("missing_state", False)
    )
    step_metadata["v6_22_branch_completion_previous_state"] = (
        v6_22_route_transition.get("previous_state", "")
    )
    step_metadata["v6_22_branch_completion_current_state"] = (
        v6_22_route_transition.get("current_state", "")
    )
    step_metadata["v6_22_branch_completion_repaired_missing_state"] = bool(
        v6_22_route_transition.get("repaired_missing_state", False)
    )

    if route_question_text:
        step_metadata["route_question_text"] = route_question_text
        step_metadata["parent_context"] = route_question_text
        step_metadata["v5_60_1_semantic_route_question_seed"] = True
        step_metadata["v6_15_2_route_question_preserved_for_proposal"] = True

    # V5.63.1: Inject prior synthesis as context for the interpretation
    # prompt so the agent knows what it already concluded.
    if prior_synthesis_candidate:
        prior_text = _clean_text(
            prior_synthesis_candidate.get("parsed_text")
            or prior_synthesis_candidate.get("result_summary")
            or prior_synthesis_candidate.get("raw_response")
        )

        if prior_text:
            step_metadata["prior_synthesis"] = prior_text
            step_metadata["v5_63_1_prior_synthesis_injected"] = True

    # V5.68-pre-A: Inject compact prior-cycle index for the wake context.
    # V5.73: Also pass through trusted child contribution records so the
    # coverage map can become truthful instead of relying on root-only episodes.
    if episodic_index_candidate:
        episodic_metadata = episodic_index_candidate.get("metadata", {}) or {}
        episodic_index: list[Any] = []
        child_contribution_index: list[Any] = []

        if isinstance(episodic_metadata, dict):
            raw_episodic_index = episodic_metadata.get("episodic_index") or []

            if isinstance(raw_episodic_index, list):
                episodic_index = list(raw_episodic_index)

            raw_child_contribution_index = (
                episodic_metadata.get("child_contribution_index") or []
            )

            if isinstance(raw_child_contribution_index, list):
                child_contribution_index = list(raw_child_contribution_index)

        if episodic_index:
            step_metadata["episodic_index"] = episodic_index
            step_metadata["v5_68_pre_a_episodic_index_injected"] = True
            step_metadata["v5_68_pre_a_episodic_index_count"] = len(episodic_index)

        if child_contribution_index:
            step_metadata["child_contribution_index"] = child_contribution_index
            step_metadata["v5_73_child_contribution_index_injected"] = True
            step_metadata["v5_73_child_contribution_count"] = len(
                child_contribution_index
            )

    if live_objective_interpretation:
        parsed_text = _clean_text(live_objective_interpretation.get("parsed_text"))
        source_result_ref = _clean_text(
            live_objective_interpretation.get("source_result_ref")
        )

        step_metadata.update(
            {
                "v5_47_slice": "V5.47.2",
                "live_seam_continuation": True,
                "live_objective_interpretation": live_objective_interpretation,
                "objective_interpretation": parsed_text,
                "objective_interpretation_result_ref": source_result_ref,
            }
        )

    # V5.60: Inject the active workflow owner's full child roster so the
    # live child proposal prompt sees all sibling choices, not only the
    # deterministic fallback target.
    if objective_tree is not None:
        active_source_node_id = owner_node_id
        nodes_by_id = getattr(objective_tree, "nodes_by_id", {}) or {}

        if isinstance(nodes_by_id, dict):
            source_node = nodes_by_id.get(active_source_node_id)

            if source_node is not None:
                source_description = _text_attr(source_node, "description")
                source_parent_node_id = _text_attr(
                    source_node,
                    "parent_objective_node_id",
                )
                source_depth = _int_attr(source_node, "depth", 0)

                step_metadata["node_depth"] = source_depth
                step_metadata["objective_node_description"] = source_description
                step_metadata["node_description"] = source_description
                step_metadata["objective_interpretation_parent_context"] = (
                    f"Address the objective: {source_description or owner_label or owner_node_id}."
                )
                step_metadata["v6_15_2_objective_identity_from_tree"] = True

                if source_parent_node_id:
                    source_parent_node = nodes_by_id.get(source_parent_node_id)
                    step_metadata["parent_node_id"] = source_parent_node_id
                    step_metadata["parent_node_label"] = (
                        _text_attr(source_parent_node, "label")
                        or source_parent_node_id
                    )
                else:
                    step_metadata["parent_node_id"] = ""
                    step_metadata["parent_node_label"] = ""
                    step_metadata["v6_15_2_root_parent_self_reference_removed"] = True

                source_metadata = getattr(source_node, "metadata", {}) or {}

                if isinstance(source_metadata, dict):
                    source_organic_growth_enabled = bool(
                        source_metadata.get("organic_growth_enabled", False)
                    )
                    step_metadata["organic_growth_enabled"] = source_organic_growth_enabled
                    step_metadata["v6_5_source_node_organic_growth_enabled"] = (
                        source_organic_growth_enabled
                    )
                    step_metadata["v6_5_source_node_is_organic_growth_node"] = bool(
                        source_metadata.get("v6_5_organic_growth_node", False)
                    )

                child_ids = list(
                    getattr(source_node, "child_objective_node_ids", []) or []
                )
                child_nodes_for_routing: list[Any] = []

                for child_id in child_ids:
                    child = nodes_by_id.get(child_id)

                    if child is None:
                        continue

                    child_nodes_for_routing.append(child)

                (
                    ordered_child_nodes,
                    v6_22_priority_records,
                    v6_22_priority_reordered,
                ) = _v6_22_order_child_nodes_for_routing(
                    child_nodes=child_nodes_for_routing,
                    objective_tree=objective_tree,
                    owner_node=source_node,
                    spread_routing_mode=spread_routing_mode,
                    spread_target_children=spread_target_children,
                    spread_completed_children=spread_completed_children,
                    spread_cycle_complete=spread_cycle_complete,
                    current_global_step_count=current_global_step_count,
                )

                child_node_dicts: list[dict[str, Any]] = []
                v6_22_priority_record_by_node_id = {
                    _clean_text(record.get("node_id", "")): dict(record)
                    for record in v6_22_priority_records
                    if _clean_text(record.get("node_id", ""))
                }

                for child in ordered_child_nodes:
                    child_id = _v6_18_node_id(child)

                    if not child_id:
                        continue

                    child_priority = v6_22_priority_record_by_node_id.get(
                        child_id,
                        _v6_22_branch_routing_priority_record(
                            node=child,
                            objective_tree=objective_tree,
                            original_index=len(child_node_dicts),
                        ),
                    )
                    child_metadata = dict(getattr(child, "metadata", {}) or {})
                    child_metadata["v6_22_branch_completion_state"] = (
                        child_priority.get("branch_completion_state", "")
                    )
                    child_metadata["v6_22_branch_has_pending_depth"] = bool(
                        child_priority.get("has_pending_depth", False)
                    )
                    child_metadata["v6_22_branch_routing_priority_label"] = (
                        child_priority.get("routing_priority_label", "")
                    )
                    child_metadata["v6_22_branch_routing_priority_rank"] = (
                        child_priority.get("routing_priority_rank", 99)
                    )
                    child_metadata["v7_12_last_routed_global_step"] = (
                        child_priority.get("last_routed_global_step", -1)
                    )
                    child_metadata["v7_13_direct_child_count"] = (
                        child_priority.get("direct_child_count", 0)
                    )
                    child_metadata["v7_13_branch_width_cap"] = (
                        child_priority.get("branch_width_cap", BRANCH_WIDTH_CAP)
                    )
                    child_metadata["v7_13_width_status"] = (
                        child_priority.get("width_status", "open")
                    )
                    child_metadata["v7_13_widen_available"] = bool(
                        child_priority.get("widen_available", True)
                    )

                    child_node_dicts.append(
                        {
                            "objective_node_id": child_id,
                            "node_id": child_id,
                            "label": getattr(child, "label", child_id),
                            "description": getattr(child, "description", ""),
                            "parent_objective_node_id": active_source_node_id,
                            "metadata": child_metadata,
                        }
                    )

                if child_node_dicts:
                    step_metadata["child_nodes"] = child_node_dicts
                    step_metadata["v5_60_child_roster_injected"] = True
                    step_metadata["v5_60_child_count"] = len(child_node_dicts)
                    step_metadata["v6_22_branch_routing_priority_applied"] = True
                    step_metadata["v6_22_branch_routing_priority_reordered"] = (
                        v6_22_priority_reordered
                    )
                    step_metadata["v6_22_branch_routing_priority_order"] = (
                        v6_22_priority_records
                    )
                    step_metadata["v6_22_branch_routing_priority_context"] = (
                        _v6_22_branch_priority_context_lines(
                            v6_22_priority_records
                        )
                    )

                    if v6_22_priority_records:
                        first_priority = v6_22_priority_records[0]
                        step_metadata["fallback_target_node_id"] = (
                            first_priority.get("node_id", "")
                        )
                        step_metadata["fallback_target_node_label"] = (
                            first_priority.get("node_label", "")
                        )
                        step_metadata["v6_22_priority_target_node_id"] = (
                            first_priority.get("node_id", "")
                        )
                        step_metadata["v6_22_priority_target_node_label"] = (
                            first_priority.get("node_label", "")
                        )

                        v7_12_route_global_step = _v7_12_resolve_current_route_global_step(
                            current_global_step_count=current_global_step_count,
                            workflow=workflow,
                            objective_tree=objective_tree,
                            child_nodes=ordered_child_nodes,
                        )
                        v7_12_selected_route_target_record = (
                            _v7_12_mark_route_target_selected(
                                node=(
                                    ordered_child_nodes[0]
                                    if ordered_child_nodes
                                    else None
                                ),
                                current_global_step_count=v7_12_route_global_step,
                            )
                        )
                        step_metadata["v7_12_route_recency_tiebreak_applied"] = True
                        step_metadata["v7_12_route_global_step_used"] = (
                            v7_12_route_global_step
                        )
                        step_metadata["v7_12_selected_route_target_record"] = (
                            v7_12_selected_route_target_record
                        )

                        original_route_question_text = _clean_text(
                            step_metadata.get("parent_context", "")
                            or route_question_text
                        )
                        priority_context = _v6_22_priority_target_context_text(
                            priority_record=first_priority,
                            priority_records=v6_22_priority_records,
                            original_route_text=original_route_question_text,
                        )

                        if priority_context:
                            step_metadata["parent_context"] = priority_context
                            step_metadata["route_question_text"] = priority_context
                            step_metadata["v6_22_priority_route_override_applied"] = True
                            step_metadata["v6_22_priority_original_route_question_text"] = (
                                original_route_question_text
                            )

    if live_objective_interpretation and live_child_proposal:
        # V5.48 / V5.60: Auto-accept proposal. No human review gate.
        # V5.60 child roster metadata stays on the same route step.
        original_proposal_parsed_text = _clean_text(
            live_child_proposal.get("parsed_text")
        )
        proposal_parsed_text = original_proposal_parsed_text
        proposal_ref = _clean_text(live_child_proposal.get("source_result_ref"))

        priority_target_label = _clean_text(
            step_metadata.get("v6_22_priority_target_node_label", "")
        )

        if priority_target_label:
            (
                proposal_parsed_text,
                proposal_retargeted,
            ) = _v6_22_retarget_proposal_text(
                proposal_text=proposal_parsed_text,
                target_label=priority_target_label,
            )
            step_metadata["v6_22_priority_accepted_proposal_retargeted"] = bool(
                proposal_retargeted
            )
            step_metadata["v6_22_priority_original_accepted_proposal_text"] = (
                original_proposal_parsed_text
            )
        else:
            step_metadata["v6_22_priority_accepted_proposal_retargeted"] = False

        step_metadata.update(
            {
                "v5_48_auto_accepted_proposal": True,
                "live_seam_continuation": True,
                "live_objective_interpretation": live_objective_interpretation,
                "live_child_proposal": live_child_proposal,
                "accepted_proposal_text": proposal_parsed_text,
                "accepted_proposal_result_ref": proposal_ref,
            }
        )

    return make_objective_agent_runtime_step(
        step_id=f"{scan_id}_route_child_question",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        title=(
            "Complete route using accepted live proposal"
            if step_metadata.get("v5_48_auto_accepted_proposal")
            else "Route planned child questions"
        ),
        rationale=(
            "Live proposal auto-accepted. Completing route."
            if step_metadata.get("v5_48_auto_accepted_proposal")
            else (
                f"{planned_count} planned child question(s) exist and have not "
                "been routed yet."
            )
        ),
        source_refs=[
            make_runtime_step_ref(
                ref_type="child_question_plan",
                ref_id=plan_id,
                label="Planned child-question route plan",
            )
        ],
        target_refs=_agent_ref(
            node_id=owner_node_id,
            label=owner_label,
            role="asking_node",
        ),
        workflow_refs=_workflow_ref(workflow),
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="route_child_question",
            mutation_summary="Route planned child questions one layer down.",
            expected_registry_change="child agent states receive pending routed questions",
            expected_node_metadata_change="child node metadata refreshed",
            expected_result_ref="child_question_route_execution_result",
            expected_completion_signal="routed_prerequisite_refs",
        ),
        boundary=make_runtime_step_boundary(
            may_mutate_agent_registry=True,
            may_mutate_node_metadata=True,
        ),
        eligible=True,
        eligibility_reason=(
            "Live child proposal was auto-accepted for route completion."
            if step_metadata.get("v5_48_auto_accepted_proposal")
            else "Planned child questions are pending route execution."
        ),
        priority=100,
        scanner_id=scan_id,
        metadata=step_metadata,
    )

def _v6_11_1_int_from_contribution(value: Any) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return 0



def _scan_organic_growth_route_candidate(
    *,
    scan_id: str,
    workflow: Any,
    child_question_plan: Any,
    child_route_execution_result: Any,
    live_candidate_material_by_decision_point: Optional[dict[str, Any]] = None,
    objective_tree: Any = None,
    spread_routing_mode: str = "",
    spread_target_children: Optional[list[str]] = None,
    spread_completed_children: Optional[list[str]] = None,
    spread_cycle_complete: bool = False,
    latest_child_result_text: str = "",
    compound_artifact_consumption_result: Any = None,
    child_contribution_index: Optional[list[Any]] = None,
    warning_flags: Optional[list[str]] = None,
    current_global_step_count: Any = -1,
) -> Optional[ObjectiveAgentRuntimeStep]:
    """
    V6.5.1: Organic-growth nodes with no predefined children must wake as
    route_child_question agents so they can propose their own child domains.

    Without this seam, an empty organic-growth node is mistaken for a leaf and
    executes directly before it ever reaches the PROPOSE_CHILD prompt.
    """
    if _artifact_present(child_question_plan):
        return None

    if _bool_attr(child_route_execution_result, "executed"):
        return None

    # V6.20: Sequential sweep completion/subset checks are evaluated after
    # the sweep-aware pulse-to-root guard below. That lets a completed sweep
    # with workflow.ready_to_answer_uphill report the normal pulse block,
    # while an incomplete sweep can defer that block and continue routing.

    # V6.6.2: If a sequential child result is waiting to be integrated,
    # the parent must compound/consume it before asking or proposing again.
    if (
        _clean_text(spread_routing_mode) == "sequential"
        and _clean_text(latest_child_result_text)
        and not _bool_attr(compound_artifact_consumption_result, "consumed")
    ):
        return None

    source_node = _workflow_source_node_from_objective_tree(
        workflow=workflow,
        objective_tree=objective_tree,
    )

    if source_node is None:
        return None

    source_metadata = _workflow_source_node_metadata(
        workflow=workflow,
        objective_tree=objective_tree,
    )

    if bool(source_metadata.get("v6_18_seed_node", False)):
        return None

    if not bool(source_metadata.get("organic_growth_enabled", False)):
        return None

    local_warning_flags = warning_flags if warning_flags is not None else []

    # V6.20: A sequential spread must be allowed to finish before the
    # pulse-to-root rule forces the parent to synthesize. If a sequential
    # spread is active and there are pending targets, defer this block and
    # allow the next spread route to be selected. Outside an active incomplete
    # sequential sweep, preserve the V6.7 pulse-to-root behavior.
    v6_20_spread_target_children = [
        _clean_text(child_id)
        for child_id in list(spread_target_children or [])
        if _clean_text(child_id)
    ]
    v6_20_spread_completed_children = {
        _clean_text(child_id)
        for child_id in list(spread_completed_children or [])
        if _clean_text(child_id)
    }
    v6_20_pending_spread_children = [
        child_id
        for child_id in v6_20_spread_target_children
        if child_id not in v6_20_spread_completed_children
    ]
    v6_20_sequential_sweep_in_progress = (
        _clean_text(spread_routing_mode) == "sequential"
        and not bool(spread_cycle_complete)
        and bool(v6_20_pending_spread_children)
    )

    # V6.7: Pulse-to-root priority rule.
    # If this organic node is ready to answer uphill, do not allow another
    # organic route/proposal step to outrank the uphill pulse unless V6.20 has
    # detected an active incomplete sequential spread.
    if _bool_attr(workflow, "ready_to_answer_uphill"):
        if v6_20_sequential_sweep_in_progress:
            local_warning_flags.append(
                "v6_20_pulse_to_root_deferred_sweep_in_progress"
            )
        else:
            local_warning_flags.append(
                "v6_7_organic_route_blocked_pending_uphill_pulse"
            )
            return None

    # V6.6.4: Once a sequential spread has completed, the organic parent
    # should synthesize upward instead of replaying completed children.
    if bool(spread_cycle_complete):
        return None

    if _clean_text(spread_routing_mode) == "sequential":
        target_set = set(v6_20_spread_target_children)
        completed_set = set(v6_20_spread_completed_children)

        if target_set and target_set.issubset(completed_set):
            return None

    owner_node_id = (
        _text_attr(workflow, "source_node_id")
        or _text_attr(source_node, "objective_node_id")
    )
    owner_label = (
        _text_attr(workflow, "source_node_label")
        or _text_attr(source_node, "label")
        or owner_node_id
    )
    parent_node_id = (
        _text_attr(workflow, "parent_source_node_id")
        or owner_node_id
    )
    parent_label = (
        _text_attr(workflow, "parent_source_node_label")
        or owner_label
    )
    route_question_text = (
        _text_attr(workflow, "accepted_proposal_text")
        or _text_attr(workflow, "parent_question_text")
        or f"Decompose {owner_label} into the child domains needed to fulfill this objective."
    )

    trusted_child_contribution_index = list(child_contribution_index or [])

    episodic_index_candidate_for_contributions = _live_candidate_material_payload(
        live_candidate_material_by_decision_point,
        "episodic_index_candidate",
    )

    if (
        not trusted_child_contribution_index
        and episodic_index_candidate_for_contributions
    ):
        episodic_metadata = (
            episodic_index_candidate_for_contributions.get("metadata", {})
            or {}
        )

        if isinstance(episodic_metadata, dict):
            raw_child_contribution_index = (
                episodic_metadata.get("child_contribution_index") or []
            )

            if isinstance(raw_child_contribution_index, list):
                trusted_child_contribution_index = list(
                    raw_child_contribution_index
                )

    # V6.14: Per-node organic child contribution check.
    # Replaces V6.11.1 global tree-wide node-count growth lock.
    # Each node independently checks whether its own organic children
    # have contributed before it is allowed to propose another child.
    # Other nodes in the tree are not affected by this node's state.
    nodes_by_id_v614 = getattr(objective_tree, "nodes_by_id", {}) or {}
    source_child_ids = list(
        getattr(source_node, "child_objective_node_ids", []) or []
    )

    contributed_child_ids: set[str] = set()

    for contribution in list(trusted_child_contribution_index or []):
        if not isinstance(contribution, dict):
            continue

        if not contribution.get("v5_73_child_contribution"):
            continue

        parent_id = _clean_text(contribution.get("parent_node_id", ""))

        if parent_id != owner_node_id:
            continue

        child_id = _clean_text(
            contribution.get("contributing_child_node_id", "")
        )

        if child_id:
            contributed_child_ids.add(child_id)

    uncontributed_organic_children: list[str] = []

    for child_id in source_child_ids:
        if child_id in contributed_child_ids:
            continue

        child_node = nodes_by_id_v614.get(child_id)

        if child_node is None:
            continue

        child_meta = getattr(child_node, "metadata", {}) or {}

        if not isinstance(child_meta, dict):
            child_meta = {}

        if (
            child_meta.get("v6_5_organically_grown")
            or child_meta.get("v6_11_recursive_depth_enabled")
        ):
            child_label = _clean_text(getattr(child_node, "label", ""))
            uncontributed_organic_children.append(child_label or child_id)

    if uncontributed_organic_children:
        local_warning_flags.append(
            "v6_14_growth_blocked_uncontributed_organic_children_exist"
        )
        return None

    # V6.14.1: Self-contribution gate.
    # An organically grown node must have contributed uphill at least once
    # before it may grow children of its own. This closes the design gap
    # where newly created nodes immediately propose grandchildren.
    source_meta = getattr(source_node, "metadata", {}) or {}

    if not isinstance(source_meta, dict):
        source_meta = {}

    source_is_seed_exempt = bool(source_meta.get("v6_17_seed_exempt", False))
    source_has_interpreted = bool(
        source_meta.get("v6_17_seed_first_interpretation_done", False)
    )
    source_seed_first_wake_exempt = bool(
        source_is_seed_exempt and not source_has_interpreted
    )

    if source_seed_first_wake_exempt:
        local_warning_flags.append("v6_17_seed_exempt_first_wake_allowed")

    node_is_organically_grown = bool(
        source_meta.get("v6_5_organically_grown")
        or source_meta.get("v6_11_recursive_depth_enabled")
    )

    if node_is_organically_grown and not source_seed_first_wake_exempt:
        node_has_contributed = any(
            isinstance(contribution, dict)
            and contribution.get("v5_73_child_contribution")
            and _clean_text(
                contribution.get("contributing_child_node_id", "")
            ) == owner_node_id
            for contribution in list(trusted_child_contribution_index or [])
        )

        if not node_has_contributed:
            local_warning_flags.append(
                "v6_14_1_growth_blocked_node_has_not_contributed_uphill"
            )
            return None

    # V6.12.1a: Model B pressure source fallback.
    # V6.12 originally read only prior_synthesis. That can report 0 chars
    # even when the node has useful local context in leaf/synthesis/compound
    # candidate material. Use the richest scanner-visible shelf before
    # applying the floor so the guard does not smother active nodes.
    pressure_source = _v6_12_1a_pressure_source_from_context(
        live_candidate_material_by_decision_point=live_candidate_material_by_decision_point,
        latest_child_result_text=latest_child_result_text,
        child_contribution_index=trusted_child_contribution_index,
        owner_node_id=owner_node_id,
    )
    accumulated_chars = int(pressure_source.get("chars", 0) or 0)
    pressure_ratio = accumulated_chars / max(
        ORGANIC_GROWTH_CONTEXT_CAP_CHARS,
        1,
    )
    pressure_source_name = _clean_text(
        pressure_source.get("source", "none")
    ) or "none"
    pressure_source_count = int(
        pressure_source.get("source_count", 0) or 0
    )

    if accumulated_chars < ORGANIC_GROWTH_PRESSURE_FLOOR_CHARS and not source_seed_first_wake_exempt:
        local_warning_flags.append(
            "v6_12_growth_blocked_pressure_floor_"
            f"{accumulated_chars}_chars_below_"
            f"{ORGANIC_GROWTH_PRESSURE_FLOOR_CHARS}_threshold"
        )
        local_warning_flags.append(
            "v6_12_1a_pressure_floor_source_"
            f"{pressure_source_name}"
        )
        return None

    # V6.7: Block new organic growth if uncontributed organic children exist.
    # Existing organic children must run/contribute before this parent can
    # propose or route more organic growth.
    nodes_by_id_for_growth = getattr(objective_tree, "nodes_by_id", {}) or {}

    if isinstance(nodes_by_id_for_growth, dict):
        child_ids_for_growth = list(
            getattr(source_node, "child_objective_node_ids", []) or []
        )
        contributed_child_ids: set[str] = set()
        contributed_child_labels: set[str] = set()

        for contribution in trusted_child_contribution_index:
            if not isinstance(contribution, dict):
                continue

            if not contribution.get("v5_73_child_contribution"):
                continue

            contribution_parent_id = _clean_text(
                contribution.get("parent_node_id", "")
            )

            if contribution_parent_id and contribution_parent_id != owner_node_id:
                continue

            contributed_child_id = _clean_text(
                contribution.get("contributing_child_node_id", "")
            )
            contributed_child_label = _clean_text(
                contribution.get("contributing_child_label", "")
            )

            if contributed_child_id:
                contributed_child_ids.add(contributed_child_id)

            if contributed_child_label:
                contributed_child_labels.add(contributed_child_label)

        organic_uncontributed: list[str] = []

        for child_id in child_ids_for_growth:
            child = nodes_by_id_for_growth.get(child_id)

            if child is None:
                continue

            child_metadata = getattr(child, "metadata", {}) or {}

            if not isinstance(child_metadata, dict):
                child_metadata = {}

            if not child_metadata.get("v6_5_organically_grown"):
                continue

            child_label = _clean_text(getattr(child, "label", child_id))

            if (
                child_id not in contributed_child_ids
                and child_label not in contributed_child_labels
            ):
                organic_uncontributed.append(child_label or child_id)

        if organic_uncontributed:
            local_warning_flags.append(
                "v6_7_organic_route_blocked_uncontributed_organic_children_exist"
            )
            return None

    # V6.16: Depth-first priority check.
    # Before allowing a new sibling proposal, check whether any existing
    # organic children have contributed but have no children of their own.
    # Those children deserve a depth-growth visit before this node grows wider.
    # Block the new proposal and fall through to the regular route scanner.
    nodes_by_id_v616 = getattr(objective_tree, "nodes_by_id", {}) or {}

    depth_eligible_children: list[str] = []

    for child_id in source_child_ids:
        if child_id not in contributed_child_ids:
            continue

        child_node_v616 = nodes_by_id_v616.get(child_id)

        if child_node_v616 is None:
            continue

        child_meta_v616 = getattr(child_node_v616, "metadata", {}) or {}

        if not isinstance(child_meta_v616, dict):
            child_meta_v616 = {}

        if not (
            child_meta_v616.get("v6_5_organically_grown")
            or child_meta_v616.get("v6_11_recursive_depth_enabled")
        ):
            continue

        child_own_children = list(
            getattr(child_node_v616, "child_objective_node_ids", []) or []
        )

        if not child_own_children:
            child_label_v616 = _clean_text(
                getattr(child_node_v616, "label", "")
            )
            depth_eligible_children.append(child_label_v616 or child_id)

    if depth_eligible_children:
        local_warning_flags.append(
            "v6_16_new_sibling_blocked_depth_eligible_children_exist"
        )
        return None

    live_objective_interpretation = _live_candidate_material_payload(
        live_candidate_material_by_decision_point,
        "objective_interpretation",
    )
    live_child_proposal = _live_candidate_material_payload(
        live_candidate_material_by_decision_point,
        "child_proposal",
    )
    prior_synthesis_candidate = _live_candidate_material_payload(
        live_candidate_material_by_decision_point,
        "prior_synthesis",
    )
    episodic_index_candidate = _live_candidate_material_payload(
        live_candidate_material_by_decision_point,
        "episodic_index_candidate",
    )

    # V6.8.2: Resolve actual node depth from the tree before assembling step metadata.
    # The owner node is the node currently being activated for organic routing.
    owner_node_depth: int = 0
    if source_node is not None:
        try:
            owner_node_depth = int(getattr(source_node, "depth", 0) or 0)
        except (TypeError, ValueError):
            owner_node_depth = 0

    v6_22_organic_route_transition = _v6_22_mark_seeded_node_active(source_node)

    if bool(v6_22_organic_route_transition.get("missing_state", False)):
        local_warning_flags.append("v6_22_missing_branch_completion_state")

    step_metadata: dict[str, Any] = {
        "node_id": owner_node_id,
        "node_label": owner_label,
        "node_depth": owner_node_depth,
        "parent_node_id": parent_node_id,
        "parent_node_label": parent_label,
        "fallback_target_node_id": owner_node_id,
        "fallback_target_node_label": owner_label,
        "route_question_text": route_question_text,
        "parent_context": route_question_text,
        "organic_growth_enabled": True,
        "v6_5_organic_growth_route_seed": True,
        "v6_5_source_node_organic_growth_enabled": True,
        "v6_7_pulse_to_root_rule_checked": True,
        "v6_7_uphill_pulse_pending": False,
        "v6_11_pulse_to_root_condition_passed": True,
        "v6_12_accumulated_chars": accumulated_chars,
        "v6_12_pressure_ratio": round(pressure_ratio, 3),
        "v6_12_pressure_floor_passed": True,
        "v6_12_pressure_floor_threshold": ORGANIC_GROWTH_PRESSURE_FLOOR_CHARS,
        "v6_12_1a_pressure_source": pressure_source_name,
        "v6_12_1a_pressure_source_count": pressure_source_count,
        "v6_12_1a_pressure_fallback_used": bool(
            pressure_source_name != "prior_synthesis"
        ),
        "v6_14_per_node_child_check_passed": True,
        "v6_14_contributed_child_count": len(contributed_child_ids),
        "v6_14_uncontributed_organic_children": [],
        "v6_14_1_self_contribution_check_passed": True,
        "v6_14_1_node_is_organically_grown": node_is_organically_grown,
        "v6_17_seed_exempt": source_is_seed_exempt,
        "v6_17_seed_first_interpretation_done": source_has_interpreted,
        "v6_17_seed_exempt_first_wake_allowed": source_seed_first_wake_exempt,
        "v6_20_sequential_sweep_in_progress": v6_20_sequential_sweep_in_progress,
        "v6_20_pending_spread_children": list(v6_20_pending_spread_children),
        "v6_20_next_pending_spread_child": (
            v6_20_pending_spread_children[0]
            if v6_20_pending_spread_children
            else ""
        ),
        "v6_20_pulse_to_root_deferred_for_sweep": bool(
            _bool_attr(workflow, "ready_to_answer_uphill")
            and v6_20_sequential_sweep_in_progress
        ),
        "v6_8_2_node_depth_injected": True,
        "v6_5_source_node_is_organic_growth_node": bool(
            source_metadata.get("v6_5_organic_growth_node", False)
            or source_metadata.get("v6_5_organically_grown", False)
        ),
        "v6_22_branch_completion_transition_checked": True,
        "v6_22_branch_completion_transitioned_to_active": bool(
            v6_22_organic_route_transition.get("transitioned", False)
        ),
        "v6_22_branch_completion_missing_state": bool(
            v6_22_organic_route_transition.get("missing_state", False)
        ),
        "v6_22_branch_completion_previous_state": (
            v6_22_organic_route_transition.get("previous_state", "")
        ),
        "v6_22_branch_completion_current_state": (
            v6_22_organic_route_transition.get("current_state", "")
        ),
        "v6_22_branch_completion_repaired_missing_state": bool(
            v6_22_organic_route_transition.get("repaired_missing_state", False)
        ),
    }

    # V6.6.2: Organic parents are only empty before their first growth.
    # Once grown children exist, route/proposal prompts need the real roster
    # so the coverage map can render existing/contributed child state.
    child_node_dicts: list[dict[str, Any]] = []
    nodes_by_id = getattr(objective_tree, "nodes_by_id", {}) or {}

    if isinstance(nodes_by_id, dict):
        child_ids = list(
            getattr(source_node, "child_objective_node_ids", []) or []
        )
        child_nodes_for_routing: list[Any] = []

        for child_id in child_ids:
            child = nodes_by_id.get(child_id)

            if child is None:
                continue

            child_nodes_for_routing.append(child)

        (
            ordered_child_nodes,
            v6_22_priority_records,
            v6_22_priority_reordered,
        ) = _v6_22_order_child_nodes_for_routing(
            child_nodes=child_nodes_for_routing,
            objective_tree=objective_tree,
            owner_node=source_node,
            spread_routing_mode=spread_routing_mode,
            spread_target_children=spread_target_children,
            spread_completed_children=spread_completed_children,
            spread_cycle_complete=spread_cycle_complete,
            current_global_step_count=current_global_step_count,
        )
        v6_22_priority_record_by_node_id = {
            _clean_text(record.get("node_id", "")): dict(record)
            for record in v6_22_priority_records
            if _clean_text(record.get("node_id", ""))
        }

        for child in ordered_child_nodes:
            child_id = _v6_18_node_id(child)

            if not child_id:
                continue

            child_priority = v6_22_priority_record_by_node_id.get(
                child_id,
                _v6_22_branch_routing_priority_record(
                    node=child,
                    objective_tree=objective_tree,
                    original_index=len(child_node_dicts),
                ),
            )
            child_metadata = dict(getattr(child, "metadata", {}) or {})
            child_metadata["v6_22_branch_completion_state"] = (
                child_priority.get("branch_completion_state", "")
            )
            child_metadata["v6_22_branch_has_pending_depth"] = bool(
                child_priority.get("has_pending_depth", False)
            )
            child_metadata["v6_22_branch_routing_priority_label"] = (
                child_priority.get("routing_priority_label", "")
            )
            child_metadata["v6_22_branch_routing_priority_rank"] = (
                child_priority.get("routing_priority_rank", 99)
            )
            child_metadata["v7_12_last_routed_global_step"] = (
                child_priority.get("last_routed_global_step", -1)
            )
            child_metadata["v7_13_direct_child_count"] = (
                child_priority.get("direct_child_count", 0)
            )
            child_metadata["v7_13_branch_width_cap"] = (
                child_priority.get("branch_width_cap", BRANCH_WIDTH_CAP)
            )
            child_metadata["v7_13_width_status"] = (
                child_priority.get("width_status", "open")
            )
            child_metadata["v7_13_widen_available"] = bool(
                child_priority.get("widen_available", True)
            )

            child_node_dicts.append(
                {
                    "objective_node_id": child_id,
                    "node_id": child_id,
                    "label": getattr(child, "label", child_id),
                    "description": getattr(child, "description", ""),
                    "parent_objective_node_id": owner_node_id,
                    "metadata": child_metadata,
                }
            )
    else:
        v6_22_priority_records = []
        v6_22_priority_reordered = False

    if child_node_dicts:
        step_metadata["child_nodes"] = child_node_dicts
        step_metadata["v6_6_2_organic_child_roster_injected"] = True
        step_metadata["v6_6_2_organic_child_count"] = len(child_node_dicts)
        step_metadata["v6_22_branch_routing_priority_applied"] = True
        step_metadata["v6_22_branch_routing_priority_reordered"] = (
            v6_22_priority_reordered
        )
        step_metadata["v6_22_branch_routing_priority_order"] = (
            v6_22_priority_records
        )
        step_metadata["v6_22_branch_routing_priority_context"] = (
            _v6_22_branch_priority_context_lines(v6_22_priority_records)
        )

        if v6_22_priority_records:
            first_priority = v6_22_priority_records[0]
            step_metadata["fallback_target_node_id"] = (
                first_priority.get("node_id", "")
            )
            step_metadata["fallback_target_node_label"] = (
                first_priority.get("node_label", "")
            )
            step_metadata["v6_22_priority_target_node_id"] = (
                first_priority.get("node_id", "")
            )
            step_metadata["v6_22_priority_target_node_label"] = (
                first_priority.get("node_label", "")
            )

            v7_12_route_global_step = _v7_12_resolve_current_route_global_step(
                current_global_step_count=current_global_step_count,
                workflow=workflow,
                objective_tree=objective_tree,
                child_nodes=ordered_child_nodes,
            )
            v7_12_selected_route_target_record = (
                _v7_12_mark_route_target_selected(
                    node=(
                        ordered_child_nodes[0]
                        if ordered_child_nodes
                        else None
                    ),
                    current_global_step_count=v7_12_route_global_step,
                )
            )
            step_metadata["v7_12_route_recency_tiebreak_applied"] = True
            step_metadata["v7_12_route_global_step_used"] = (
                v7_12_route_global_step
            )
            step_metadata["v7_12_selected_route_target_record"] = (
                v7_12_selected_route_target_record
            )

            original_route_question_text = _clean_text(
                step_metadata.get("parent_context", "")
                or route_question_text
            )
            priority_context = _v6_22_priority_target_context_text(
                priority_record=first_priority,
                priority_records=v6_22_priority_records,
                original_route_text=original_route_question_text,
            )

            if priority_context:
                step_metadata["parent_context"] = priority_context
                step_metadata["route_question_text"] = priority_context
                step_metadata["v6_22_priority_route_override_applied"] = True
                step_metadata["v6_22_priority_original_route_question_text"] = (
                    original_route_question_text
                )
    else:
        step_metadata["v6_5_no_predefined_children_expected"] = True
        step_metadata["v6_5_child_roster_intentionally_empty"] = True

    prior_text = ""

    if prior_synthesis_candidate:
        prior_text = _clean_text(
            prior_synthesis_candidate.get("parsed_text")
            or prior_synthesis_candidate.get("result_summary")
            or prior_synthesis_candidate.get("raw_response")
        )

    if prior_text:
        step_metadata["prior_synthesis"] = prior_text
        step_metadata["v5_63_1_prior_synthesis_injected"] = True

    if episodic_index_candidate:
        episodic_metadata = episodic_index_candidate.get("metadata", {}) or {}

        if isinstance(episodic_metadata, dict):
            raw_episodic_index = episodic_metadata.get("episodic_index") or []
            raw_child_contribution_index = (
                episodic_metadata.get("child_contribution_index") or []
            )

            if isinstance(raw_episodic_index, list) and raw_episodic_index:
                step_metadata["episodic_index"] = list(raw_episodic_index)
                step_metadata["v5_68_pre_a_episodic_index_injected"] = True
                step_metadata["v5_68_pre_a_episodic_index_count"] = len(
                    raw_episodic_index
                )

            if (
                isinstance(raw_child_contribution_index, list)
                and raw_child_contribution_index
            ):
                step_metadata["child_contribution_index"] = list(
                    raw_child_contribution_index
                )
                step_metadata["v5_73_child_contribution_index_injected"] = True
                step_metadata["v5_73_child_contribution_count"] = len(
                    raw_child_contribution_index
                )

    if live_objective_interpretation:
        parsed_text = _clean_text(live_objective_interpretation.get("parsed_text"))
        source_result_ref = _clean_text(
            live_objective_interpretation.get("source_result_ref")
        )

        step_metadata.update(
            {
                "v5_47_slice": "V5.47.2",
                "live_seam_continuation": True,
                "live_objective_interpretation": live_objective_interpretation,
                "objective_interpretation": parsed_text,
                "objective_interpretation_result_ref": source_result_ref,
            }
        )

    if live_objective_interpretation and live_child_proposal:
        original_proposal_parsed_text = _clean_text(
            live_child_proposal.get("parsed_text")
        )
        proposal_parsed_text = original_proposal_parsed_text
        proposal_ref = _clean_text(live_child_proposal.get("source_result_ref"))

        priority_target_label = _clean_text(
            step_metadata.get("v6_22_priority_target_node_label", "")
        )

        if priority_target_label:
            (
                proposal_parsed_text,
                proposal_retargeted,
            ) = _v6_22_retarget_proposal_text(
                proposal_text=proposal_parsed_text,
                target_label=priority_target_label,
            )
            step_metadata["v6_22_priority_accepted_proposal_retargeted"] = bool(
                proposal_retargeted
            )
            step_metadata["v6_22_priority_original_accepted_proposal_text"] = (
                original_proposal_parsed_text
            )
        else:
            step_metadata["v6_22_priority_accepted_proposal_retargeted"] = False

        step_metadata.update(
            {
                "v5_48_auto_accepted_proposal": True,
                "live_seam_continuation": True,
                "live_objective_interpretation": live_objective_interpretation,
                "live_child_proposal": live_child_proposal,
                "accepted_proposal_text": proposal_parsed_text,
                "accepted_proposal_result_ref": proposal_ref,
                "v6_5_organic_child_proposal_auto_accepted": True,
            }
        )

    return make_objective_agent_runtime_step(
        step_id=f"{scan_id}_organic_growth_route_child_question",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        title=(
            "Complete organic child proposal"
            if step_metadata.get("v5_48_auto_accepted_proposal")
            else "Route organic growth seed"
        ),
        rationale=(
            "Organic child proposal auto-accepted. Completing guarded tree growth route."
            if step_metadata.get("v5_48_auto_accepted_proposal")
            else "Organic growth is enabled for this node."
        ),
        source_refs=[
            make_runtime_step_ref(
                ref_type="organic_growth_seed",
                ref_id=f"v6_5_organic_growth_seed_{owner_node_id}",
                label="Organic growth seed",
            )
        ],
        target_refs=_agent_ref(
            node_id=owner_node_id,
            label=owner_label,
            role="asking_node",
        ),
        workflow_refs=_workflow_ref(workflow),
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="route_child_question",
            mutation_summary="Route organic child proposal through guarded carryforward.",
            expected_registry_change="organic child agent state receives routed question",
            expected_node_metadata_change="organic parent node metadata refreshed",
            expected_result_ref="child_question_route_execution_result",
            expected_completion_signal="routed_prerequisite_refs",
        ),
        boundary=make_runtime_step_boundary(
            may_mutate_agent_registry=True,
            may_mutate_node_metadata=True,
        ),
        eligible=True,
        eligibility_reason=(
            "Live organic child proposal was auto-accepted for route completion."
            if step_metadata.get("v5_48_auto_accepted_proposal")
            else "Organic growth node is active and ready."
        ),
        priority=105,
        scanner_id=scan_id,
        metadata=step_metadata,
    )


def _scan_realize_leaf_need_candidate(
    *,
    scan_id: str,
    leaf_need_plan: Any,
    leaf_realization_result: Any,
    workflow: Any,
) -> Optional[ObjectiveAgentRuntimeStep]:
    if not _artifact_present(leaf_need_plan):
        return None

    planned_count = (
        _int_attr(leaf_need_plan, "planned_leaf_need_count")
        or _int_attr(leaf_need_plan, "leaf_need_count")
        or _int_attr(leaf_need_plan, "planned_need_count")
    )

    if planned_count <= 0:
        return None

    if _bool_attr(leaf_realization_result, "realized"):
        return None

    plan_id = _text_attr(leaf_need_plan, "plan_id")
    owner_node_id = _text_attr(leaf_need_plan, "target_node_id") or _text_attr(
        leaf_need_plan,
        "owner_node_id",
    )
    owner_label = _text_attr(leaf_need_plan, "target_node_label") or _text_attr(
        leaf_need_plan,
        "owner_node_label",
    )

    return make_objective_agent_runtime_step(
        step_id=f"{scan_id}_realize_leaf_need",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_REALIZE_LEAF_NEED,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        title="Realize planned leaf need",
        rationale=(
            f"{planned_count} planned leaf need(s) exist and have not been "
            "realized into leaf task records yet."
        ),
        source_refs=[
            make_runtime_step_ref(
                ref_type="leaf_need_plan",
                ref_id=plan_id,
                label="Planned leaf need",
            )
        ],
        target_refs=_agent_ref(
            node_id=owner_node_id,
            label=owner_label,
            role="leaf_owner",
        ),
        workflow_refs=_workflow_ref(workflow),
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="realize_leaf_need",
            mutation_summary="Create pending leaf task records from planned leaf needs.",
            expected_registry_change="owner agent receives leaf task refs",
            expected_leaf_registry_change="pending leaf tasks created",
            expected_node_metadata_change="owner node metadata refreshed",
            expected_result_ref="leaf_need_realization_result",
            expected_completion_signal="created_leaf_task_ids",
        ),
        boundary=make_runtime_step_boundary(
            may_mutate_agent_registry=True,
            may_mutate_leaf_registry=True,
            may_mutate_node_metadata=True,
        ),
        eligible=True,
        eligibility_reason="Planned leaf needs are pending realization.",
        priority=95,
        scanner_id=scan_id,
    )


def _scan_answer_child_question_candidate(
    *,
    scan_id: str,
    answer_context_report: Any,
    child_answer_result: Any,
    workflow: Any,
) -> Optional[ObjectiveAgentRuntimeStep]:
    if not _artifact_present(answer_context_report):
        return None

    if not _bool_attr(answer_context_report, "built"):
        return None

    ready_count = _int_attr(answer_context_report, "ready_answer_context_count")
    context_count = _int_attr(answer_context_report, "answer_context_count")

    if context_count <= 0 or ready_count != context_count:
        return None

    if _bool_attr(child_answer_result, "built"):
        return None

    return make_objective_agent_runtime_step(
        step_id=f"{scan_id}_answer_child_question",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        title="Build child answer packets",
        rationale=(
            f"{ready_count} pending child-question answer context(s) are ready "
            "for child answer packet build."
        ),
        source_refs=[
            make_runtime_step_ref(
                ref_type="answer_context_report",
                ref_id=_text_attr(answer_context_report, "report_id"),
                label="Pending child-question answer contexts",
            )
        ],
        target_refs=_agent_ref(
            node_id=_text_attr(answer_context_report, "asking_node_id"),
            label=_text_attr(answer_context_report, "asking_node_label"),
            role="asking_node",
        ),
        workflow_refs=_workflow_ref(workflow),
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="answer_child_question",
            mutation_summary="Build child answer packets for ready routed child-question contexts.",
            expected_registry_change="child agent states store answer packets",
            expected_node_metadata_change="child node metadata refreshed",
            expected_result_ref="child_answer_packet_runtime_result",
            expected_completion_signal="answer_packet_ids",
        ),
        boundary=make_runtime_step_boundary(
            may_mutate_agent_registry=True,
            may_mutate_node_metadata=True,
        ),
        eligible=True,
        eligibility_reason="All pending child-question answer contexts are ready.",
        priority=90,
        scanner_id=scan_id,
    )


def _scan_consume_child_answer_candidate(
    *,
    scan_id: str,
    child_answer_result: Any,
    child_answer_consumption_result: Any,
    workflow: Any,
) -> Optional[ObjectiveAgentRuntimeStep]:
    if not _artifact_present(child_answer_result):
        return None

    if not _bool_attr(child_answer_result, "built"):
        return None

    built_count = _int_attr(child_answer_result, "built_answer_count")

    if built_count <= 0:
        return None

    if _bool_attr(child_answer_consumption_result, "consumed"):
        return None

    return make_objective_agent_runtime_step(
        step_id=f"{scan_id}_consume_child_answer",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        title="Consume child answer packets",
        rationale=(
            f"{built_count} child answer packet(s) are built and have not "
            "been consumed by the asking node yet."
        ),
        source_refs=[
            make_runtime_step_ref(
                ref_type="child_answer_runtime_result",
                ref_id=_text_attr(child_answer_result, "result_id"),
                label="Built child answer packets",
            )
        ],
        target_refs=_agent_ref(
            node_id=_text_attr(child_answer_result, "asking_node_id"),
            label=_text_attr(child_answer_result, "asking_node_label"),
            role="asking_node",
        ),
        workflow_refs=_workflow_ref(workflow),
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="consume_child_answer",
            mutation_summary="Consume child answer packets at the asking node.",
            expected_registry_change="asking node and child states update",
            expected_node_metadata_change="asking and child node metadata refreshed",
            expected_result_ref="child_answer_consumption_runtime_result",
            expected_completion_signal="prerequisite_ids_ready_for_completion",
        ),
        boundary=make_runtime_step_boundary(
            may_mutate_agent_registry=True,
            may_mutate_node_metadata=True,
        ),
        eligible=True,
        eligibility_reason="Built child answer packets are pending asking-node consumption.",
        priority=80,
        scanner_id=scan_id,
    )


def _scan_complete_child_question_prerequisite_candidate(
    *,
    scan_id: str,
    child_answer_consumption_result: Any,
    child_question_completion_result: Any,
    workflow: Any,
) -> Optional[ObjectiveAgentRuntimeStep]:
    if not _artifact_present(child_answer_consumption_result):
        return None

    if not _bool_attr(child_answer_consumption_result, "consumed"):
        return None

    ready_ids = _list_attr(
        child_answer_consumption_result,
        "prerequisite_ids_ready_for_completion",
    )

    if not ready_ids:
        return None

    if _bool_attr(child_question_completion_result, "completed"):
        return None

    return make_objective_agent_runtime_step(
        step_id=f"{scan_id}_complete_child_question_prerequisite",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        title="Complete child-question prerequisites",
        rationale=(
            f"{len(ready_ids)} consumed child answer prerequisite id(s) are "
            "ready for workflow completion rollup."
        ),
        source_refs=[
            make_runtime_step_ref(
                ref_type="child_answer_consumption_result",
                ref_id=_text_attr(child_answer_consumption_result, "result_id"),
                label="Consumed child answers",
            )
        ],
        prerequisite_refs=[
            make_runtime_step_ref(
                ref_type="prerequisite",
                ref_id=str(prereq_id),
                label="Child-question prerequisite ready for completion",
            )
            for prereq_id in ready_ids
        ],
        workflow_refs=_workflow_ref(workflow),
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="complete_child_question_prerequisite",
            mutation_summary="Mark child-question prerequisites complete after asking-node answer consumption.",
            expected_workflow_change="child-question refs complete; readiness rebuilt",
            expected_result_ref="child_question_prerequisite_completion_result",
            expected_completion_signal="ready_to_answer_uphill_after",
        ),
        boundary=make_runtime_step_boundary(
            may_mutate_workflow=True,
        ),
        eligible=True,
        eligibility_reason="Consumed child answers are ready to complete child-question prerequisites.",
        priority=70,
        scanner_id=scan_id,
    )


def _scan_execute_leaf_candidate(
    *,
    scan_id: str,
    pending_leaf_task_ids: list[str],
    leaf_execution_result: Any,
    workflow: Any,
    objective_tree: Any = None,
    warning_flags: Optional[list[str]] = None,
) -> Optional[ObjectiveAgentRuntimeStep]:
    # V6.11.1a: Organic nodes are allowed to execute local leaf tasks.
    # V6.11.1's growth lock blocks additional child proposal after tree growth;
    # without this fallback, the newly created organic child has no eligible
    # non-pause step. Root leaf execution is still blocked below.
    source_is_organic_growth_node = _workflow_source_organic_growth_enabled(
        workflow=workflow,
        objective_tree=objective_tree,
    )

    # V6.11: Root nodes synthesize — they do not execute leaf tasks directly.
    # A root node that has reached execute_leaf has lost its identity.
    # Block it and let the synthesis path handle it instead.
    local_warning_flags = warning_flags if warning_flags is not None else []

    source_node = _workflow_source_node_from_objective_tree(
        workflow=workflow,
        objective_tree=objective_tree,
    )

    source_node_id = _text_attr(workflow, "source_node_id")
    parent_source_node_id = (
        _text_attr(workflow, "parent_source_node_id")
        or _text_attr(workflow, "parent_node_id")
    )
    root_node_id = _text_attr(objective_tree, "root_objective_node_id")

    source_node_depth: Optional[int] = None
    workflow_node_depth = getattr(workflow, "node_depth", None)

    if workflow_node_depth is not None:
        source_node_depth = _int_attr(workflow, "node_depth")

    if source_node_depth is None and source_node is not None:
        source_depth = getattr(source_node, "depth", None)

        if source_depth is not None:
            try:
                source_node_depth = int(source_depth)
            except (TypeError, ValueError):
                source_node_depth = None

    is_root_leaf_executor = bool(
        (source_node_depth == 0 and source_node_id)
        or (root_node_id and source_node_id == root_node_id)
        or (
            parent_source_node_id
            and source_node_id
            and parent_source_node_id == source_node_id
        )
    )

    if is_root_leaf_executor:
        local_warning_flags.append("v6_11_root_leaf_execution_blocked")
        return None

    if not pending_leaf_task_ids:
        return None

    if _bool_attr(leaf_execution_result, "executed"):
        return None

    v6_22_execute_leaf_transition = _v6_22_mark_seeded_node_active(source_node)

    if bool(v6_22_execute_leaf_transition.get("missing_state", False)):
        local_warning_flags.append("v6_22_missing_branch_completion_state")

    source_objective_node_id = (
        _v6_18_node_id(source_node)
        or source_node_id
    )
    source_node_label = (
        _v6_18_node_label(source_node)
        or _text_attr(workflow, "source_node_label")
        or source_objective_node_id
    )
    source_node_description = ""

    if source_node is not None:
        if isinstance(source_node, dict):
            source_node_description = _clean_text(
                source_node.get("description", "")
            )
        else:
            source_node_description = _text_attr(source_node, "description")

    source_parent_node_id = (
        _v6_18_node_parent_id(source_node)
        or parent_source_node_id
    )
    source_parent_node_label = _text_attr(
        workflow,
        "parent_source_node_label",
    )

    if not source_parent_node_label and source_parent_node_id:
        source_parent_node = _v6_18_nodes_by_id(objective_tree).get(
            source_parent_node_id
        )
        source_parent_node_label = _v6_18_node_label(source_parent_node)

    leaf_task_label = source_node_label or "Pending leaf task"
    parent_context = (
        _text_attr(workflow, "parent_question_text")
        or ""
    )
    organic_task = (
        _text_attr(workflow, "accepted_proposal_text")
        or _text_attr(workflow, "parent_question_text")
        or leaf_task_label
        or "Execute leaf task"
    )
    artifact_type = (
        _text_attr(workflow, "expected_artifact_type")
        or _text_attr(workflow, "artifact_type")
        or _text_attr(workflow, "leaf_artifact_type")
        or ""
    )

    return make_objective_agent_runtime_step(
        step_id=f"{scan_id}_execute_leaf",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        title="Execute pending leaf task",
        rationale=f"{len(pending_leaf_task_ids)} pending leaf task(s) are executable.",
        source_refs=[
            make_runtime_step_ref(
                ref_type="leaf_task",
                ref_id=leaf_task_id,
                label=leaf_task_label,
            )
            for leaf_task_id in pending_leaf_task_ids
        ],
        workflow_refs=_workflow_ref(workflow),
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="execute_leaf",
            mutation_summary="Execute pending leaf tasks deterministically.",
            expected_leaf_registry_change="leaf task status pending -> complete",
            expected_result_ref="leaf_execution_result",
            expected_completion_signal="executed_leaf_task_ids",
        ),
        boundary=make_runtime_step_boundary(
            may_mutate_leaf_registry=True,
            may_mutate_node_metadata=True,
        ),
        metadata={
            "leaf_node_id": source_objective_node_id,
            "leaf_node_label": source_node_label,
            "leaf_node_description": source_node_description,
            "parent_node_id": source_parent_node_id,
            "parent_node_label": source_parent_node_label,
            "v7_6_leaf_objective_metadata_injected": True,
            "task_description": organic_task,
            "organic_task_description": organic_task,
            "static_leaf_label": leaf_task_label,
            "parent_context": parent_context,
            "parent_question_text": parent_context,
            "artifact_type": artifact_type,
            "v6_2_artifact_type_injected": bool(artifact_type),
            "v5_62_6_leaf_task_grounded": True,
            "v5_65_organic_leaf_task": True,
            "v6_22_branch_completion_transition_checked": True,
            "v6_22_branch_completion_transitioned_to_active": bool(
                v6_22_execute_leaf_transition.get("transitioned", False)
            ),
            "v6_22_branch_completion_missing_state": bool(
                v6_22_execute_leaf_transition.get("missing_state", False)
            ),
            "v6_22_branch_completion_previous_state": (
                v6_22_execute_leaf_transition.get("previous_state", "")
            ),
            "v6_22_branch_completion_current_state": (
                v6_22_execute_leaf_transition.get("current_state", "")
            ),
            "v6_22_branch_completion_repaired_missing_state": bool(
                v6_22_execute_leaf_transition.get("repaired_missing_state", False)
            ),
            "v6_11_1a_organic_leaf_execution_unblocked": bool(
                source_is_organic_growth_node
            ),
        },
        eligible=True,
        eligibility_reason="Pending leaf tasks are available for execution.",
        priority=65,
        scanner_id=scan_id,
    )

def _scan_consume_leaf_result_candidate(
    *,
    scan_id: str,
    completed_leaf_task_ids: list[str],
    leaf_consumption_result: Any,
    workflow: Any,
) -> Optional[ObjectiveAgentRuntimeStep]:
    if not completed_leaf_task_ids:
        return None

    if _bool_attr(leaf_consumption_result, "consumed"):
        return None

    return make_objective_agent_runtime_step(
        step_id=f"{scan_id}_consume_leaf_result",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        title="Consume completed leaf result",
        rationale=f"{len(completed_leaf_task_ids)} completed leaf result(s) need owner consumption.",
        source_refs=[
            make_runtime_step_ref(
                ref_type="leaf_task",
                ref_id=leaf_task_id,
                label="Completed leaf task",
            )
            for leaf_task_id in completed_leaf_task_ids
        ],
        workflow_refs=_workflow_ref(workflow),
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="consume_leaf_result",
            mutation_summary="Consume completed leaf result into owning agent state.",
            expected_registry_change="owner agent consumes leaf result artifact",
            expected_leaf_registry_change="leaf task status complete -> consumed",
            expected_node_metadata_change="owner node metadata refreshed",
            expected_result_ref="leaf_result_consumption_result",
            expected_completion_signal="consumed_leaf_task_ids",
        ),
        boundary=make_runtime_step_boundary(
            may_mutate_agent_registry=True,
            may_mutate_leaf_registry=True,
            may_mutate_node_metadata=True,
        ),
        eligible=True,
        eligibility_reason="Completed leaf results are pending owner consumption.",
        priority=60,
        scanner_id=scan_id,
    )

def _scan_compound_artifact_candidate(
    *,
    scan_id: str,
    spread_routing_mode: str,
    spread_compound_artifact: str,
    latest_child_result_text: str,
    compound_artifact_result: Any,
    workflow: Any,
) -> Optional[ObjectiveAgentRuntimeStep]:
    cleaned_mode = _clean_text(spread_routing_mode)

    if cleaned_mode != "sequential":
        return None

    cleaned_child_result = _clean_text(latest_child_result_text)

    if not cleaned_child_result:
        return None

    if _bool_attr(compound_artifact_result, "executed"):
        return None

    return make_objective_agent_runtime_step(
        step_id=f"{scan_id}_compound_artifact",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPOUND_ARTIFACT,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        title="Generate compound artifact from child results",
        rationale="Sequential spread: new child result available for integration.",
        metadata={
            "spread_routing_mode": cleaned_mode,
            "spread_compound_artifact": _clean_text(spread_compound_artifact),
            "latest_child_result_text": cleaned_child_result,
            "node_label": _text_attr(workflow, "source_node_label"),
            "node_id": _text_attr(workflow, "source_node_id"),
            "completed_child_label": _text_attr(workflow, "source_node_label"),
            "v5_68_compound_artifact_step": True,
        },
        workflow_refs=_workflow_ref(workflow),
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="compound_artifact",
            mutation_summary="Parent integrates child result into compound artifact.",
            expected_result_ref="live_compound_artifact_result",
            expected_completion_signal="compound_artifact_complete",
        ),
        # V5.68.6: Keep the scanner step contract validation-safe.
        # Live-provider permission for this handler must be handled at the
        # executor/live-handler seam, not by putting may_call_live_provider=True
        # on the scanner-created RuntimeStep, because V5.25.1 validation blocks it.
        boundary=make_runtime_step_boundary(),
        eligible=True,
        eligibility_reason="Sequential spread child result ready to compound.",
        priority=65,
        scanner_id=scan_id,
    )

def _scan_coherence_review_candidate(
    *,
    scan_id: str,
    spread_routing_mode: str,
    parallel_cycle_complete: bool,
    parallel_results_by_child: dict[str, str],
    coherence_review_result: Any,
    coherence_review_consumption_result: Any,
    workflow: Any,
) -> Optional[ObjectiveAgentRuntimeStep]:
    if _clean_text(spread_routing_mode) != "parallel":
        return None

    if not parallel_cycle_complete:
        return None

    if not parallel_results_by_child:
        return None

    if _artifact_present(coherence_review_result):
        return None

    if _artifact_present(coherence_review_consumption_result):
        return None

    return make_objective_agent_runtime_step(
        step_id=f"{scan_id}_coherence_review",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COHERENCE_REVIEW,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        title="Coherence review of parallel child results",
        rationale="All parallel children returned — reviewing for consistency.",
        metadata={
            "parallel_results_by_child": dict(parallel_results_by_child),
            "parallel_child_count": len(parallel_results_by_child),
            "node_label": _text_attr(workflow, "source_node_label"),
            "node_id": _text_attr(workflow, "source_node_id"),
            "v5_71_coherence_review_step": True,
        },
        workflow_refs=_workflow_ref(workflow),
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="coherence_review",
            mutation_summary="Parent reviews parallel child results for coherence.",
            expected_result_ref="live_coherence_review_result",
            expected_completion_signal="coherence_review_complete",
        ),
        # V5.71: Keep scanner step validation-safe. Live-provider permission
        # for coherence_review is granted at the executor/live-handler seam,
        # matching the existing compound_artifact pattern.
        boundary=make_runtime_step_boundary(),
        eligible=True,
        eligibility_reason="All parallel children returned.",
        priority=65,
        scanner_id=scan_id,
    )


def _scan_consume_coherence_review_candidate(
    *,
    scan_id: str,
    coherence_review_result: Any,
    coherence_review_consumption_result: Any,
    workflow: Any,
) -> Optional[ObjectiveAgentRuntimeStep]:
    if not _artifact_present(coherence_review_result):
        return None

    if not _bool_attr(coherence_review_result, "executed"):
        return None

    if _bool_attr(coherence_review_consumption_result, "consumed"):
        return None

    return make_objective_agent_runtime_step(
        step_id=f"{scan_id}_consume_coherence_review",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COHERENCE_REVIEW,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        title="Consume coherence review",
        rationale="Parallel spread coherence review is ready for synthesis.",
        source_refs=[
            make_runtime_step_ref(
                ref_type="coherence_review_result",
                ref_id=_text_attr(coherence_review_result, "result_id"),
                label="Coherence review result",
            )
        ],
        workflow_refs=_workflow_ref(workflow),
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="consume_coherence_review",
            mutation_summary="Consume coherence review before parent synthesis.",
            expected_result_ref="coherence_review_consumption_result",
            expected_completion_signal="coherence_review_consumed",
        ),
        metadata={
            "v5_71_consume_coherence_review": True,
        },
        boundary=make_runtime_step_boundary(),
        eligible=True,
        eligibility_reason="Coherence review result is pending carryforward consumption.",
        priority=64,
        scanner_id=scan_id,
    )

def _scan_consume_compound_artifact_candidate(
    *,
    scan_id: str,
    compound_artifact_result: Any,
    compound_artifact_consumption_result: Any,
    workflow: Any,
) -> Optional[ObjectiveAgentRuntimeStep]:
    if not _artifact_present(compound_artifact_result):
        return None

    if not _bool_attr(compound_artifact_result, "executed"):
        return None

    if _bool_attr(compound_artifact_consumption_result, "consumed"):
        return None

    return make_objective_agent_runtime_step(
        step_id=f"{scan_id}_consume_compound_artifact",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COMPOUND_ARTIFACT,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        title="Consume compound artifact",
        rationale="Sequential spread compound artifact is ready to update carryforward state.",
        source_refs=[
            make_runtime_step_ref(
                ref_type="compound_artifact_result",
                ref_id=_text_attr(compound_artifact_result, "result_id"),
                label="Compound artifact result",
            )
        ],
        workflow_refs=_workflow_ref(workflow),
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="consume_compound_artifact",
            mutation_summary="Consume compound artifact into spread carryforward state.",
            expected_result_ref="compound_artifact_consumption_result",
            expected_completion_signal="compound_artifact_consumed",
        ),
        boundary=make_runtime_step_boundary(),
        eligible=True,
        eligibility_reason="Compound artifact result is pending carryforward consumption.",
        priority=64,
        scanner_id=scan_id,
    )

def _scan_roll_prerequisite_readiness_candidate(
    *,
    scan_id: str,
    workflow: Any,
    readiness_result: Any,
) -> Optional[ObjectiveAgentRuntimeStep]:
    if not _artifact_present(workflow):
        return None

    if _bool_attr(workflow, "ready_to_answer_uphill"):
        return None

    if _bool_attr(readiness_result, "rolled_up"):
        return None

    complete_count = _int_attr(workflow, "complete_prerequisite_count")
    required_count = _int_attr(workflow, "required_prerequisite_count")

    if required_count <= 0:
        return None

    if complete_count < required_count:
        return None

    return make_objective_agent_runtime_step(
        step_id=f"{scan_id}_roll_prerequisite_readiness",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROLL_PREREQUISITE_READINESS,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        title="Roll prerequisite readiness",
        rationale="All required prerequisites appear complete and workflow readiness has not been rolled up yet.",
        workflow_refs=_workflow_ref(workflow),
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="roll_prerequisite_readiness",
            mutation_summary="Rebuild workflow readiness from completed prerequisite refs.",
            expected_workflow_change="workflow status may become ready_to_answer_uphill",
            expected_result_ref="prerequisite_readiness_rollup_result",
            expected_completion_signal="ready_to_answer_uphill_after",
        ),
        boundary=make_runtime_step_boundary(
            may_mutate_workflow=True,
        ),
        eligible=True,
        eligibility_reason="Workflow prerequisites are complete but readiness is not rolled up.",
        priority=50,
        scanner_id=scan_id,
    )

def _workflow_is_inside_parallel_target_branch(
    *,
    workflow: Any,
    objective_tree: Any,
    parallel_target_children: Optional[list[str]] = None,
    parallel_pending_children: Optional[list[str]] = None,
) -> bool:
    current_node_id = _text_attr(workflow, "source_node_id")

    if not current_node_id:
        return False

    target_ids = set(parallel_target_children or []) | set(
        parallel_pending_children or []
    )

    if not target_ids:
        return False

    if current_node_id in target_ids:
        return True

    parent_source_node_id = _text_attr(workflow, "parent_source_node_id")

    if parent_source_node_id in target_ids:
        return True

    nodes_by_id = getattr(objective_tree, "nodes_by_id", {}) or {}

    if not isinstance(nodes_by_id, dict):
        return False

    visited: set[str] = set()
    cursor = current_node_id

    while cursor and cursor not in visited:
        visited.add(cursor)

        if cursor in target_ids:
            return True

        node = nodes_by_id.get(cursor)

        if node is None:
            return False

        cursor = (
            _text_attr(node, "parent_objective_node_id")
            or _text_attr(node, "parent_node_id")
        )

    return False

def _spread_waiting_for_compound_artifact(
    *,
    spread_routing_mode: str,
    latest_child_result_text: str,
    compound_artifact_consumption_result: Any,
) -> bool:
    cleaned_mode = _clean_text(spread_routing_mode)

    if cleaned_mode != "sequential":
        return False

    if not _clean_text(latest_child_result_text):
        return False

    if _bool_attr(compound_artifact_consumption_result, "consumed"):
        return False

    return True

def _scan_answer_uphill_candidate(
    *,
    scan_id: str,
    workflow: Any,
    ready_answer_result: Any,
    live_candidate_material_by_decision_point: Optional[dict[str, Any]] = None,
    spread_routing_mode: str = "",
    spread_completed_children: Optional[list[str]] = None,
    spread_cycle_complete: bool = False,
    latest_child_result_text: str = "",
    compound_artifact_consumption_result: Any = None,
    parallel_target_children: Optional[list[str]] = None,
    parallel_pending_children: Optional[list[str]] = None,
    objective_tree: Any = None,
    coherence_review_consumption_result: Any = None,
) -> Optional[ObjectiveAgentRuntimeStep]:
    if not _artifact_present(workflow):
        return None

    if not _bool_attr(workflow, "ready_to_answer_uphill"):
        return None

    if _bool_attr(ready_answer_result, "built"):
        return None

    if _workflow_source_is_v6_18_seed_node(
        workflow=workflow,
        objective_tree=objective_tree,
    ):
        return None

    # V5.68.6: A parent cannot synthesize uphill while a sequential spread
    # child result is waiting to be compounded. The expected next step is:
    # compound_artifact -> consume_compound_artifact -> next spread child.
    if _spread_waiting_for_compound_artifact(
        spread_routing_mode=spread_routing_mode,
        latest_child_result_text=latest_child_result_text,
        compound_artifact_consumption_result=compound_artifact_consumption_result,
    ):
        return None

    # V5.71.10b: Only the parallel coordinator is blocked while parallel
    # children are pending or while coherence review is not consumed.
    # Direct target branches and their nested descendants must still be able
    # to answer uphill so pending children can actually complete.
    if _clean_text(spread_routing_mode) == "parallel":
        inside_parallel_branch = _workflow_is_inside_parallel_target_branch(
            workflow=workflow,
            objective_tree=objective_tree,
            parallel_target_children=parallel_target_children,
            parallel_pending_children=parallel_pending_children,
        )

        if not inside_parallel_branch:
            if parallel_pending_children:
                return None

            if not _artifact_present(coherence_review_consumption_result):
                return None

    live_objective_interpretation = _live_candidate_material_payload(
        live_candidate_material_by_decision_point,
        "objective_interpretation",
    )

    prior_synthesis_candidate = _live_candidate_material_payload(
        live_candidate_material_by_decision_point,
        "prior_synthesis",
    )
    coherence_review_candidate = _live_candidate_material_payload(
        live_candidate_material_by_decision_point,
        "coherence_review_judgment",
    )

    synthesis_metadata: dict[str, Any] = {}

    if live_objective_interpretation:
        parsed_text = _clean_text(live_objective_interpretation.get("parsed_text"))
        source_ref = _clean_text(
            live_objective_interpretation.get("source_result_ref")
        )

        synthesis_metadata = {
            "live_objective_interpretation": live_objective_interpretation,
            "objective_interpretation": parsed_text,
            "objective_interpretation_result_ref": source_ref,
            "v5_49_synthesis_candidate_injected": True,
        }

    if prior_synthesis_candidate:
        prior_text = _clean_text(
            prior_synthesis_candidate.get("parsed_text")
            or prior_synthesis_candidate.get("result_summary")
            or prior_synthesis_candidate.get("raw_response")
        )

        if prior_text:
            synthesis_metadata["prior_synthesis"] = prior_text
            synthesis_metadata["v5_67_prior_synthesis_for_synthesis"] = True

    if coherence_review_candidate:
        coherence_judgment = _clean_text(
            coherence_review_candidate.get("parsed_text")
            or coherence_review_candidate.get("result_summary")
            or coherence_review_candidate.get("raw_response")
        )

        if coherence_judgment:
            synthesis_metadata["coherence_judgment"] = coherence_judgment
            synthesis_metadata["v5_71_coherence_judgment_for_synthesis"] = True
            
    # V5.62.2: Leaf node fallback.
    # If no objective_interpretation exists, leaf nodes can use their
    # leaf_execution result as the interpretation candidate for synthesis.
    if not synthesis_metadata and live_candidate_material_by_decision_point:
        leaf_candidate = _live_candidate_material_payload(
            live_candidate_material_by_decision_point,
            "leaf_execution",
        )

        if leaf_candidate:
            leaf_text = _clean_text(
                getattr(leaf_candidate, "parsed_text", "")
                or (
                    leaf_candidate.get("parsed_text")
                    if isinstance(leaf_candidate, dict)
                    else ""
                )
            )

            if leaf_text:
                synthesis_metadata = {
                    "live_objective_interpretation": {
                        "parsed_text": leaf_text,
                    },
                    "objective_interpretation": leaf_text,
                    "objective_interpretation_result_ref": "live_leaf_execution_result",
                    "v5_62_leaf_interpretation_injected": True,
                }

    child_results = _live_candidate_material_payload(
        live_candidate_material_by_decision_point,
        "child_results",
    )

    if not child_results and live_candidate_material_by_decision_point:
        raw_child_results = live_candidate_material_by_decision_point.get(
            "child_results"
        )
        if isinstance(raw_child_results, list):
            child_results = raw_child_results

    if child_results:
        synthesis_metadata["child_results"] = child_results
        synthesis_metadata["v5_50_child_results_injected"] = True

    if (
        _clean_text(spread_routing_mode) == "sequential"
        and bool(spread_cycle_complete)
    ):
        synthesis_metadata["v6_6_4_spread_cycle_complete_for_synthesis"] = True
        synthesis_metadata["v6_6_4_spread_completed_child_count"] = len(
            list(spread_completed_children or [])
        )

    # V5.74.1: Inject child_contribution_index so the answer synthesis handler
    # can pass real contribution data into build_answer_synthesis_prompt.
    # The episodic_index_candidate carries this from the UI via V5.73 seam.
    episodic_index_candidate = _live_candidate_material_payload(
        live_candidate_material_by_decision_point,
        "episodic_index_candidate",
    )
    if episodic_index_candidate:
        episodic_meta = episodic_index_candidate.get("metadata", {}) or {}

        if isinstance(episodic_meta, dict):
            raw_cci = episodic_meta.get("child_contribution_index") or []

            if isinstance(raw_cci, list) and raw_cci:
                synthesis_metadata["child_contribution_index"] = list(raw_cci)
                synthesis_metadata["v5_74_1_cci_injected_for_synthesis"] = True
                synthesis_metadata["v5_74_1_cci_count"] = len(raw_cci)

    # V5.74.1: Inject root child_nodes so build_answer_synthesis_prompt
    # can render the CHILD COVERAGE block at root synthesis time.
    if objective_tree is not None:
        synthesis_node_id = _text_attr(workflow, "source_node_id")
        nodes_by_id = getattr(objective_tree, "nodes_by_id", {}) or {}

        if isinstance(nodes_by_id, dict) and synthesis_node_id:
            synthesis_node = nodes_by_id.get(synthesis_node_id)

            if synthesis_node is not None:
                child_ids = list(
                    getattr(synthesis_node, "child_objective_node_ids", []) or []
                )
                child_node_dicts: list[dict] = []

                for child_id in child_ids:
                    child = nodes_by_id.get(child_id)

                    if child is None:
                        continue

                    child_node_dicts.append(
                        {
                            "objective_node_id": child_id,
                            "node_id": child_id,
                            "label": getattr(child, "label", child_id),
                            "description": getattr(child, "description", ""),
                            "parent_objective_node_id": synthesis_node_id,
                        }
                    )

                if child_node_dicts:
                    synthesis_metadata["child_nodes"] = child_node_dicts
                    synthesis_metadata["v5_74_1_child_nodes_injected"] = True
                    synthesis_metadata["v5_74_1_child_node_count"] = len(child_node_dicts)

    # V6.9.1: Propagate tree-wide organic-growth state into answer_uphill
    # metadata. The live answer synthesis handler cannot reliably recover the
    # ObjectiveTree object from the step, so this is the stable seam.
    organic_growth_active = _objective_tree_has_organic_growth_enabled(
        objective_tree
    )
    synthesis_metadata["v6_9_1_organic_growth_active"] = bool(
        organic_growth_active
    )
    synthesis_metadata["v6_9_1_organic_growth_active_source"] = (
        "objective_tree_metadata"
        if organic_growth_active
        else "objective_tree_metadata_false_or_unavailable"
    )

    # V5.62.2: Also inject leaf execution result as child_results if present
    # and child_results not already populated.
    if not child_results and live_candidate_material_by_decision_point:
        leaf_candidate = _live_candidate_material_payload(
            live_candidate_material_by_decision_point,
            "leaf_execution",
        )

        if leaf_candidate:
            leaf_text = _clean_text(
                getattr(leaf_candidate, "parsed_text", "")
                or (
                    leaf_candidate.get("parsed_text")
                    if isinstance(leaf_candidate, dict)
                    else ""
                )
            )

            if leaf_text:
                child_results = [
                    {
                        "node_label": "leaf result",
                        "summary": leaf_text,
                    }
                ]
                synthesis_metadata["child_results"] = child_results
                synthesis_metadata["v5_62_leaf_child_results_injected"] = True

    # V6.12.1c: Answer synthesis interpretation fallback.
    # Some organic / repeated child cycles can reach answer_uphill with
    # child_results and prior_synthesis present but no explicit
    # objective_interpretation candidate. The live answer synthesis handler
    # correctly blocks without interpretation, so provide a scanner-visible
    # fallback from the best synthesis context already present on the step.
    if not _clean_text(synthesis_metadata.get("objective_interpretation", "")):
        fallback_interpretation = ""
        fallback_source = ""

        prior_synthesis_text = _clean_text(
            synthesis_metadata.get("prior_synthesis", "")
        )

        if prior_synthesis_text:
            fallback_interpretation = prior_synthesis_text
            fallback_source = "prior_synthesis"

        if not fallback_interpretation:
            child_result_lines: list[str] = []

            for index, child_result in enumerate(
                list(synthesis_metadata.get("child_results", []) or []),
                start=1,
            ):
                if isinstance(child_result, dict):
                    child_label = _clean_text(
                        child_result.get("node_label", "")
                        or child_result.get("label", "")
                        or f"child {index}"
                    )
                    child_summary = _clean_text(
                        child_result.get("summary", "")
                        or child_result.get("parsed_text", "")
                        or child_result.get("result_summary", "")
                    )

                    if child_summary:
                        child_result_lines.append(
                            f"{child_label}: {child_summary}"
                        )
                        continue

                child_text = _clean_text(child_result)

                if child_text:
                    child_result_lines.append(child_text)

            fallback_interpretation = "\n".join(child_result_lines).strip()
            fallback_source = "child_results"

        if fallback_interpretation:
            synthesis_metadata["objective_interpretation"] = fallback_interpretation
            synthesis_metadata["live_objective_interpretation"] = {
                "parsed_text": fallback_interpretation,
                "result_summary": fallback_interpretation,
                "source_result_ref": "v6_12_1c_answer_synthesis_interpretation_fallback",
                "metadata": {
                    "v6_12_1c_answer_synthesis_interpretation_fallback": True,
                    "fallback_source": fallback_source,
                },
            }
            synthesis_metadata[
                "v6_12_1c_answer_synthesis_interpretation_fallback"
            ] = True
            synthesis_metadata[
                "v6_12_1c_answer_synthesis_interpretation_source"
            ] = fallback_source

    return make_objective_agent_runtime_step(
        step_id=f"{scan_id}_answer_uphill",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        title="Build ready uphill answer",
        rationale="Workflow is ready_to_answer_uphill and no ready uphill answer has been built yet.",
        target_refs=_agent_ref(
            node_id=_text_attr(workflow, "source_node_id"),
            label=_text_attr(workflow, "source_node_label"),
            role="answering_agent",
        ),
        workflow_refs=_workflow_ref(workflow),
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="answer_uphill",
            mutation_summary="Build uphill answer packet for the original parent question.",
            expected_registry_change="answering agent state stores answer packet",
            expected_node_metadata_change="answering node metadata refreshed",
            expected_result_ref="ready_uphill_answer_result",
            expected_completion_signal="answer_packet_id",
        ),
        boundary=make_runtime_step_boundary(
            may_mutate_agent_registry=True,
            may_mutate_node_metadata=True,
        ),
        eligible=True,
        eligibility_reason="Workflow is ready and awaiting uphill answer build.",
        priority=40,
        scanner_id=scan_id,
        metadata=synthesis_metadata,
    )

def _scan_consume_uphill_answer_candidate(
    *,
    scan_id: str,
    ready_answer_result: Any,
    ready_answer_consumption_result: Any,
    workflow: Any,
) -> Optional[ObjectiveAgentRuntimeStep]:
    if not _artifact_present(ready_answer_result):
        return None

    if not _bool_attr(ready_answer_result, "built"):
        return None

    if _bool_attr(ready_answer_consumption_result, "consumed"):
        return None

    return make_objective_agent_runtime_step(
        step_id=f"{scan_id}_consume_uphill_answer",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        title="Consume ready uphill answer",
        rationale="A ready uphill answer packet exists and has not been consumed by the parent/source node.",
        source_refs=[
            make_runtime_step_ref(
                ref_type="ready_uphill_answer_result",
                ref_id=_text_attr(ready_answer_result, "answer_id"),
                label="Ready uphill answer",
            )
        ],
        workflow_refs=_workflow_ref(workflow),
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="consume_uphill_answer",
            mutation_summary="Parent/source node consumes the ready uphill answer packet.",
            expected_registry_change="parent and child answer states update",
            expected_node_metadata_change="parent and child node metadata refreshed",
            expected_result_ref="ready_uphill_answer_consumption_result",
            expected_completion_signal="consumed",
        ),
        boundary=make_runtime_step_boundary(
            may_mutate_agent_registry=True,
            may_mutate_node_metadata=True,
        ),
        eligible=True,
        eligibility_reason="Ready uphill answer is awaiting parent/source consumption.",
        priority=30,
        scanner_id=scan_id,
    )


def _scan_missing_owner_candidate(
    *,
    scan_id: str,
    missing_owner_records: list[Any],
) -> Optional[ObjectiveAgentRuntimeStep]:
    if not missing_owner_records:
        return None

    return make_objective_agent_runtime_step(
        step_id=f"{scan_id}_surface_missing_owner",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SURFACE_MISSING_OWNER,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        title="Surface missing owner proposal",
        rationale=(
            f"{len(missing_owner_records)} missing-owner/unroutable state(s) "
            "need safe reporting."
        ),
        source_refs=[
            make_runtime_step_ref(
                ref_type="missing_owner_record",
                ref_id=_text_attr(record, "record_id", f"missing_owner_{index}"),
                label=_text_attr(record, "label", "Missing owner"),
            )
            for index, record in enumerate(missing_owner_records)
        ],
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="surface_missing_owner",
            mutation_summary="Report missing child-agent owner proposal without applying tree growth.",
            expected_result_ref="missing_owner_report",
            expected_completion_signal="operator_review_required",
        ),
        boundary=make_runtime_step_boundary(),
        eligible=True,
        eligibility_reason="Missing-owner records exist and must be surfaced safely.",
        priority=20,
        scanner_id=scan_id,
    )


def scan_runtime_eligible_steps(
    *,
    scan_id: str = "runtime_eligibility_scan",
    current_global_step_count: Any = -1,
    workflow: Any = None,
    child_question_plan: Any = None,
    child_route_execution_result: Any = None,
    live_candidate_material_by_decision_point: Optional[dict[str, Any]] = None,
    objective_tree: Any = None,
    child_contribution_index: Optional[list[Any]] = None,
    leaf_need_plan: Any = None,
    leaf_realization_result: Any = None,
    pending_leaf_task_ids: Optional[list[str]] = None,
    leaf_execution_result: Any = None,
    completed_leaf_task_ids: Optional[list[str]] = None,
    leaf_consumption_result: Any = None,
    spread_routing_mode: str = "",
    spread_target_children: Optional[list[str]] = None,
    spread_completed_children: Optional[list[str]] = None,
    spread_compound_artifact: str = "",
    spread_cycle_complete: bool = False,
    latest_child_result_text: str = "",
    compound_artifact_result: Any = None,
    compound_artifact_consumption_result: Any = None,
    parallel_pending_children: Optional[list[str]] = None,
    parallel_completed_children: Optional[list[str]] = None,
    parallel_results_by_child: Optional[dict[str, str]] = None,
    parallel_cycle_complete: bool = False,
    coherence_review_result: Any = None,
    coherence_review_consumption_result: Any = None,
    answer_context_report: Any = None,
    child_answer_result: Any = None,
    child_answer_consumption_result: Any = None,
    child_question_completion_result: Any = None,
    readiness_result: Any = None,
    ready_answer_result: Any = None,
    ready_answer_consumption_result: Any = None,
    missing_owner_records: Optional[list[Any]] = None,
) -> ObjectiveAgentRuntimeEligibilityScanReport:
    """
    Scan known runtime artifacts and produce eligible RuntimeStep candidates.

    This does not choose one candidate and does not execute anything.
    """

    cleaned_scan_id = _clean_text(scan_id) or "runtime_eligibility_scan"

    inspected: list[str] = []
    warning_flags: list[str] = []
    blocking_flags: list[str] = []
    candidate_steps: list[ObjectiveAgentRuntimeStep] = []

    artifact_map = {
        "workflow": workflow,
        "child_question_plan": child_question_plan,
        "child_route_execution_result": child_route_execution_result,
        "live_candidate_material_by_decision_point": live_candidate_material_by_decision_point,
        "objective_tree": objective_tree,
        "child_contribution_index": list(child_contribution_index or []),
        "leaf_need_plan": leaf_need_plan,
        "leaf_realization_result": leaf_realization_result,
        "leaf_execution_result": leaf_execution_result,
        "leaf_consumption_result": leaf_consumption_result,
        "compound_artifact_result": compound_artifact_result,
        "compound_artifact_consumption_result": compound_artifact_consumption_result,
        "spread_target_children": list(spread_target_children or []),
        "spread_completed_children": list(spread_completed_children or []),
        "spread_cycle_complete": bool(spread_cycle_complete),
        "parallel_pending_children": list(parallel_pending_children or []),
        "parallel_completed_children": list(parallel_completed_children or []),
        "parallel_results_by_child": dict(parallel_results_by_child or {}),
        "coherence_review_result": coherence_review_result,
        "coherence_review_consumption_result": coherence_review_consumption_result,
        "answer_context_report": answer_context_report,
        "child_answer_result": child_answer_result,
        "child_answer_consumption_result": child_answer_consumption_result,
        "child_question_completion_result": child_question_completion_result,
        "readiness_result": readiness_result,
        "ready_answer_result": ready_answer_result,
        "ready_answer_consumption_result": ready_answer_consumption_result,
    }

    inspected.extend(
        name
        for name, value in artifact_map.items()
        if value is not None
    )

    if pending_leaf_task_ids:
        inspected.append("pending_leaf_task_ids")

    if completed_leaf_task_ids:
        inspected.append("completed_leaf_task_ids")

    if spread_routing_mode:
        inspected.append("spread_routing_mode")

    if spread_target_children:
        inspected.append("spread_target_children")

    if spread_completed_children:
        inspected.append("spread_completed_children")

    if spread_cycle_complete:
        inspected.append("spread_cycle_complete")

    if spread_compound_artifact:
        inspected.append("spread_compound_artifact")

    if latest_child_result_text:
        inspected.append("latest_child_result_text")

    if parallel_pending_children:
        inspected.append("parallel_pending_children")

    if parallel_completed_children:
        inspected.append("parallel_completed_children")

    if parallel_results_by_child:
        inspected.append("parallel_results_by_child")

    if parallel_cycle_complete:
        inspected.append("parallel_cycle_complete")

    if missing_owner_records:
        inspected.append("missing_owner_records")

    scanners = [
        _scan_seed_check_candidate(
            scan_id=cleaned_scan_id,
            workflow=workflow,
            ready_answer_result=ready_answer_result,
            objective_tree=objective_tree,
            child_contribution_index=list(child_contribution_index or []),
            live_candidate_material_by_decision_point=live_candidate_material_by_decision_point,
            warning_flags=warning_flags,
        ),
        _scan_organic_growth_route_candidate(
            scan_id=cleaned_scan_id,
            workflow=workflow,
            child_question_plan=child_question_plan,
            child_route_execution_result=child_route_execution_result,
            live_candidate_material_by_decision_point=live_candidate_material_by_decision_point,
            objective_tree=objective_tree,
            spread_routing_mode=spread_routing_mode,
            spread_target_children=list(spread_target_children or []),
            spread_completed_children=list(spread_completed_children or []),
            spread_cycle_complete=bool(spread_cycle_complete),
            latest_child_result_text=latest_child_result_text,
            compound_artifact_consumption_result=compound_artifact_consumption_result,
            child_contribution_index=list(child_contribution_index or []),
            warning_flags=warning_flags,
            current_global_step_count=current_global_step_count,
        ),
        _scan_route_child_question_candidate(
            scan_id=cleaned_scan_id,
            child_question_plan=child_question_plan,
            child_route_execution_result=child_route_execution_result,
            workflow=workflow,
            live_candidate_material_by_decision_point=live_candidate_material_by_decision_point,
            objective_tree=objective_tree,
            spread_routing_mode=spread_routing_mode,
            spread_target_children=list(spread_target_children or []),
            spread_completed_children=list(spread_completed_children or []),
            spread_cycle_complete=bool(spread_cycle_complete),
            current_global_step_count=current_global_step_count,
        ),
        _scan_realize_leaf_need_candidate(
            scan_id=cleaned_scan_id,
            leaf_need_plan=leaf_need_plan,
            leaf_realization_result=leaf_realization_result,
            workflow=workflow,
        ),
        _scan_answer_child_question_candidate(
            scan_id=cleaned_scan_id,
            answer_context_report=answer_context_report,
            child_answer_result=child_answer_result,
            workflow=workflow,
        ),
        _scan_consume_child_answer_candidate(
            scan_id=cleaned_scan_id,
            child_answer_result=child_answer_result,
            child_answer_consumption_result=child_answer_consumption_result,
            workflow=workflow,
        ),
        _scan_complete_child_question_prerequisite_candidate(
            scan_id=cleaned_scan_id,
            child_answer_consumption_result=child_answer_consumption_result,
            child_question_completion_result=child_question_completion_result,
            workflow=workflow,
        ),
        _scan_execute_leaf_candidate(
            scan_id=cleaned_scan_id,
            pending_leaf_task_ids=list(pending_leaf_task_ids or []),
            leaf_execution_result=leaf_execution_result,
            workflow=workflow,
            objective_tree=objective_tree,
            warning_flags=warning_flags,
        ),
        _scan_consume_leaf_result_candidate(
            scan_id=cleaned_scan_id,
            completed_leaf_task_ids=list(completed_leaf_task_ids or []),
            leaf_consumption_result=leaf_consumption_result,
            workflow=workflow,
        ),
        _scan_compound_artifact_candidate(
            scan_id=cleaned_scan_id,
            spread_routing_mode=spread_routing_mode,
            spread_compound_artifact=spread_compound_artifact,
            latest_child_result_text=latest_child_result_text,
            compound_artifact_result=compound_artifact_result,
            workflow=workflow,
        ),
        _scan_consume_compound_artifact_candidate(
            scan_id=cleaned_scan_id,
            compound_artifact_result=compound_artifact_result,
            compound_artifact_consumption_result=compound_artifact_consumption_result,
            workflow=workflow,
        ),
        _scan_coherence_review_candidate(
            scan_id=cleaned_scan_id,
            spread_routing_mode=spread_routing_mode,
            parallel_cycle_complete=bool(parallel_cycle_complete),
            parallel_results_by_child=dict(parallel_results_by_child or {}),
            coherence_review_result=coherence_review_result,
            coherence_review_consumption_result=coherence_review_consumption_result,
            workflow=workflow,
        ),
        _scan_consume_coherence_review_candidate(
            scan_id=cleaned_scan_id,
            coherence_review_result=coherence_review_result,
            coherence_review_consumption_result=coherence_review_consumption_result,
            workflow=workflow,
        ),
        _scan_roll_prerequisite_readiness_candidate(
            scan_id=cleaned_scan_id,
            workflow=workflow,
            readiness_result=readiness_result,
        ),
        _scan_answer_uphill_candidate(
            scan_id=cleaned_scan_id,
            workflow=workflow,
            ready_answer_result=ready_answer_result,
            live_candidate_material_by_decision_point=live_candidate_material_by_decision_point,
            spread_routing_mode=spread_routing_mode,
            spread_completed_children=list(spread_completed_children or []),
            spread_cycle_complete=bool(spread_cycle_complete),
            latest_child_result_text=latest_child_result_text,
            compound_artifact_consumption_result=compound_artifact_consumption_result,
            parallel_target_children=list(spread_target_children or []),
            parallel_pending_children=list(parallel_pending_children or []),
            objective_tree=objective_tree,
            coherence_review_consumption_result=coherence_review_consumption_result,
        ),
        _scan_consume_uphill_answer_candidate(
            scan_id=cleaned_scan_id,
            ready_answer_result=ready_answer_result,
            ready_answer_consumption_result=ready_answer_consumption_result,
            workflow=workflow,
        ),
        _scan_missing_owner_candidate(
            scan_id=cleaned_scan_id,
            missing_owner_records=list(missing_owner_records or []),
        ),
    ]

    for step in scanners:
        if step is None:
            continue

        _append_if_valid(
            steps=candidate_steps,
            step=step,
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        )

    if not candidate_steps:
        pause_step = _make_pause_step(
            scan_id=cleaned_scan_id,
            reason="No eligible runtime step was found.",
            blocking_flags=["no_eligible_runtime_step"],
        )
        candidate_steps.append(pause_step)

    eligible_count = len(
        [
            step
            for step in candidate_steps
            if step.eligible
        ]
    )
    pause_count = len(
        [
            step
            for step in candidate_steps
            if step.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
        ]
    )
    blocked_count = len(
        [
            step
            for step in candidate_steps
            if step.blocking_flags
        ]
    )

    status = (
        OBJECTIVE_AGENT_RUNTIME_SCAN_STATUS_CANDIDATES_FOUND
        if eligible_count > 0
        else OBJECTIVE_AGENT_RUNTIME_SCAN_STATUS_NO_ELIGIBLE_STEPS
    )

    if blocking_flags:
        status = OBJECTIVE_AGENT_RUNTIME_SCAN_STATUS_BLOCKED

    return ObjectiveAgentRuntimeEligibilityScanReport(
        version=OBJECTIVE_AGENT_RUNTIME_SCANNER_VERSION,
        scanned=True,
        scan_id=cleaned_scan_id,
        scan_kind=OBJECTIVE_AGENT_RUNTIME_SCAN_KIND,
        status=status,
        candidate_step_count=len(candidate_steps),
        eligible_step_count=eligible_count,
        blocked_step_count=blocked_count,
        pause_step_count=pause_count,
        candidate_step_types=[
            step.step_type
            for step in candidate_steps
        ],
        eligible_steps=candidate_steps,
        inspected_artifact_kinds=inspected,
        scans_runtime_state=True,
        chooses_next_step=False,
        executes_step=False,
        runs_loop=False,
        routes_child_questions=False,
        answers_child_questions=False,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        realizes_leaf_needs=False,
        executes_leaf_tasks=False,
        consumes_leaf_results=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
        message=(
            f"Found {eligible_count} eligible runtime step candidate(s)."
            if eligible_count > 0
            else "No eligible runtime step found; pause report candidate created."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def validate_runtime_eligibility_scan_report(
    report: Optional[ObjectiveAgentRuntimeEligibilityScanReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_runtime_eligibility_scan_report"]

    if report.version != OBJECTIVE_AGENT_RUNTIME_SCANNER_VERSION:
        blockers.append("invalid_runtime_scanner_version")

    if not report.scanned:
        blockers.append("runtime_scan_not_marked_scanned")

    if not _clean_text(report.scan_id):
        blockers.append("missing_scan_id")

    if report.scan_kind != OBJECTIVE_AGENT_RUNTIME_SCAN_KIND:
        blockers.append("invalid_runtime_scan_kind")

    if report.candidate_step_count != len(report.eligible_steps):
        blockers.append("candidate_step_count_mismatch")

    for step in report.eligible_steps:
        step_validation = validate_objective_agent_runtime_step(step)

        if not step_validation.is_valid:
            blockers.extend(
                [
                    f"invalid_step:{step.step_id}:{flag}"
                    for flag in step_validation.blocking_flags
                ]
            )

    if report.chooses_next_step:
        blockers.append("v5_25_2_scanner_may_not_choose_next_step")

    if report.executes_step:
        blockers.append("v5_25_2_scanner_may_not_execute_step")

    if report.runs_loop:
        blockers.append("v5_25_2_scanner_may_not_run_loop")

    if report.creates_runtime_tasks:
        blockers.append("v5_25_2_scanner_may_not_create_runtime_tasks")

    if report.mutates_runtime_topology:
        blockers.append("v5_25_2_scanner_may_not_mutate_runtime_topology")

    if report.mutates_objective_tree_structure:
        blockers.append("v5_25_2_scanner_may_not_mutate_objective_tree_structure")

    if report.recursive_execution_started:
        blockers.append("v5_25_2_scanner_may_not_start_recursive_execution")

    if report.calls_live_provider:
        blockers.append("v5_25_2_scanner_may_not_call_live_provider")

    if report.judgment_control_enabled:
        blockers.append("v5_25_2_scanner_may_not_route_or_control_judgment")

    return blockers


def format_runtime_eligibility_scan_report(
    report: ObjectiveAgentRuntimeEligibilityScanReport,
) -> str:
    validation_blockers = validate_runtime_eligibility_scan_report(report)

    lines = [
        "OBJECTIVE AGENT RUNTIME ELIGIBILITY SCAN",
        "========================================",
        f"Version: {report.version}",
        f"Scanned: {report.scanned}",
        f"Status: {report.status}",
        f"Scan id: {report.scan_id}",
        f"Candidate steps: {report.candidate_step_count}",
        f"Eligible steps: {report.eligible_step_count}",
        f"Blocked steps: {report.blocked_step_count}",
        f"Pause steps: {report.pause_step_count}",
        "",
        "Inspected artifact kinds:",
    ]

    if report.inspected_artifact_kinds:
        lines.extend(f"- {kind}" for kind in report.inspected_artifact_kinds)
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            "Candidate step types:",
        ]
    )

    if report.candidate_step_types:
        lines.extend(f"- {step_type}" for step_type in report.candidate_step_types)
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            "Execution boundary:",
            f"- Scans runtime state: {report.scans_runtime_state}",
            f"- Chooses next step: {report.chooses_next_step}",
            f"- Executes step: {report.executes_step}",
            f"- Runs loop: {report.runs_loop}",
            f"- Routes child questions: {report.routes_child_questions}",
            f"- Answers child questions: {report.answers_child_questions}",
            f"- Consumes child answers: {report.consumes_child_answers}",
            f"- Completes child-question prerequisites: {report.completes_child_question_prerequisites}",
            f"- Realizes leaf needs: {report.realizes_leaf_needs}",
            f"- Executes leaf tasks: {report.executes_leaf_tasks}",
            f"- Consumes leaf results: {report.consumes_leaf_results}",
            f"- Rolls prerequisite readiness: {report.rolls_prerequisite_readiness}",
            f"- Builds uphill answers: {report.builds_uphill_answers}",
            f"- Consumes uphill answers: {report.consumes_uphill_answers}",
            f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
            f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
            f"- Mutates ObjectiveTree structure: {report.mutates_objective_tree_structure}",
            f"- Recursive execution started: {report.recursive_execution_started}",
        ]
    )

    if report.eligible_steps:
        lines.extend(["", "Candidate steps:"])

        for step in report.eligible_steps:
            lines.append(
                f"- [{step.step_type}] {step.title} "
                f"(eligible={step.eligible}, priority={step.priority})"
            )
            lines.append(f"  Reason: {step.eligibility_reason}")

            if step.blocking_flags:
                lines.append(
                    "  Blocking flags: "
                    + ", ".join(step.blocking_flags)
                )

    if report.message:
        lines.extend(["", "Message:", report.message])

    if validation_blockers:
        lines.extend(["", "Validation blockers:"])
        lines.extend(f"- {flag}" for flag in validation_blockers)

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()


def objective_agent_runtime_scanner_boundary_summary() -> list[str]:
    return [
        "V5.25.2 scans known runtime artifacts and returns eligible RuntimeStep candidates.",
        "It uses the V5.25.1 RuntimeStep contract.",
        "It can identify candidate steps for child-question routing, child answering, child answer consumption, child-question prerequisite completion, leaf realization, leaf execution, leaf result consumption, compound artifact build/consumption, readiness rollup, uphill answer, uphill answer consumption, missing-owner reporting, and pause reporting.",
        "It does not choose the next step.",
        "It does not execute any step.",
        "It does not run a loop.",
        "It does not route child questions.",
        "It does not answer child questions.",
        "It does not consume child answers.",
        "It does not complete prerequisites.",
        "It does not create, execute, or consume leaf work.",
        "It does not roll prerequisite readiness.",
        "It does not build or consume uphill answers.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
    ]