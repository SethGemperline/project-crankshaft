from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from typing import Any, Optional

from objective_tree import (
    OBJECTIVE_NODE_STATUS_PROPOSED,
    ObjectiveTreeWidthCapExceeded,
)

from objective_agent_runtime_step import (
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
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROLL_PREREQUISITE_READINESS,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
)

# ============================================================
# PROJECT CRANKSHAFT V5.43.1 / V5.47.1 / V5.47.2
# STEP RESULT CARRYFORWARD + LIVE CANDIDATE MATERIAL STORE + LIVE SEAM CONTINUATION
# ============================================================
#
# What this module does:
# - Stores UI/runtime carryforward artifacts between Step calls.
# - Maps previous step type to the next bridge input parameter.
# - Provides scanner-visible deterministic artifacts so repeated Step calls
#   advance instead of restarting from the bootstrapped first route step.
#
# Boundary:
# - Carryforward adapter only.
# - Does not call the runtime bridge.
# - Does not scan, plan, execute, or trace.
# - Does not call live provider.
# - Does not mutate ObjectiveTree structure.
# - Does not mutate RuntimeTopology.
# - Does not create RuntimeTasks.
# - Does not route/control Judgment.
# - Does not enable organic growth.


CRANKSHAFT_STEP_CARRYFORWARD_VERSION = "v5_43_1_step_carryforward"
CRANKSHAFT_STEP_CARRYFORWARD_KIND = "crankshaft_step_carryforward"

# V5.68: Sequential spread compound artifact cap.
SPREAD_COMPOUND_ARTIFACT_CAP = 800


CARRYFORWARD_INPUT_BY_STEP_TYPE: dict[str, str] = {
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION: (
        "child_route_execution_result"
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION: "child_answer_result",
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER: (
        "child_answer_consumption_result"
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE: (
        "child_question_completion_result"
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROLL_PREREQUISITE_READINESS: (
        "readiness_result"
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL: "ready_answer_result",
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER: (
        "ready_answer_consumption_result"
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF: "leaf_execution_result",
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT: "leaf_consumption_result",
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPOUND_ARTIFACT: "compound_artifact_result",
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COMPOUND_ARTIFACT: (
        "compound_artifact_consumption_result"
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COHERENCE_REVIEW: "coherence_review_result",
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COHERENCE_REVIEW: (
        "coherence_review_consumption_result"
    ),
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT: "",
}


BRIDGE_CARRYFORWARD_INPUT_NAMES = [
    "child_route_execution_result",
    "leaf_need_plan",
    "leaf_realization_result",
    "pending_leaf_task_ids",
    "leaf_execution_result",
    "completed_leaf_task_ids",
    "leaf_consumption_result",
    "compound_artifact_result",
    "compound_artifact_consumption_result",
    "coherence_review_result",
    "coherence_review_consumption_result",
    "answer_context_report",
    "child_answer_result",
    "child_answer_consumption_result",
    "child_question_completion_result",
    "readiness_result",
    "ready_answer_result",
    "ready_answer_consumption_result",
    "missing_owner_records",
]


@dataclass(frozen=True)
class CrankshaftCarryforwardArtifact:
    artifact_kind: str
    result_id: str
    source_step_type: str

    # Common scanner flags.
    executed: bool = False
    built: bool = False
    consumed: bool = False
    completed: bool = False
    rolled_up: bool = False
    realized: bool = False

    # Child-answer scanner fields.
    answer_context_count: int = 0
    ready_answer_context_count: int = 0
    built_answer_count: int = 0
    prerequisite_ids_ready_for_completion: list[str] = field(default_factory=list)

    # Leaf scanner fields.
    executed_leaf_task_ids: list[str] = field(default_factory=list)
    consumed_leaf_task_ids: list[str] = field(default_factory=list)

    # Uphill scanner fields.
    answer_id: str = ""

    # Ownership/display fields.
    asking_node_id: str = ""
    asking_node_label: str = ""
    target_node_id: str = ""
    target_node_label: str = ""

    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass(frozen=True)
class CrankshaftLiveCandidateMaterial:
    decision_point: str
    owner_node_id: str
    owner_node_label: str
    source_step_type: str
    source_result_ref: str

    parsed_text: str = ""
    parse_status: str = ""
    prompt_text: str = ""
    raw_response: str = ""

    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass(frozen=True)
class CrankshaftStepCarryforwardState:
    version: str = CRANKSHAFT_STEP_CARRYFORWARD_VERSION
    state_kind: str = CRANKSHAFT_STEP_CARRYFORWARD_KIND

    step_count: int = 0
    last_step_type: str = ""
    last_result_ref: str = ""
    last_owner_node_id: str = ""

    # V5.51: one-step propagation signal.
    # These are set only on the consume_uphill_answer step that completes
    # a child cycle and asks the UI to activate the parent workflow.
    propagate_to_parent_node_id: str = ""
    completed_child_synthesis: str = ""

    # V5.57: one-step downward activation signal.
    # Set after route_child_question completes so the UI can activate
    # the routed child as the independent workflow owner.
    activate_child_node_id: str = ""

    # V5.67.2: proposal text that travels with the activation signal.
    # Extracted from child_proposal candidate before it is cleared.
    activate_child_proposal_text: str = ""

    # V6.3: artifact type that travels with the activation signal.
    # Extracted from ARTIFACT_TYPE: in the child proposal response.
    activate_child_artifact_type: str = ""

    # V5.69: diagnostic explanation for why this routing was chosen.
    # Candidate material only; not trusted state and not required for routing.
    activate_child_routing_reason: str = ""

    # V5.68: Sequential spread system state.
    # Empty routing mode means the normal single-child path is active.
    spread_routing_mode: str = ""
    spread_target_children: list[str] = field(default_factory=list)
    spread_completed_children: list[str] = field(default_factory=list)
    spread_compound_artifact: str = ""
    spread_cycle_complete: bool = False

    # V5.71: Parallel spread state.
    # Parallel children activate together, return independently, and are
    # reviewed together before parent synthesis.
    parallel_pending_children: list[str] = field(default_factory=list)
    parallel_completed_children: list[str] = field(default_factory=list)
    parallel_results_by_child: dict[str, str] = field(default_factory=dict)
    parallel_coherence_conflicts: list[str] = field(default_factory=list)
    parallel_cycle_complete: bool = False

    # V5.72: Root synthesis can signal that the overall loop is complete.
    loop_complete: bool = False
    loop_complete_reason: str = ""

    artifacts_by_input_name: dict[str, Any] = field(default_factory=dict)
    live_candidate_material_by_decision_point: dict[str, CrankshaftLiveCandidateMaterial] = field(
        default_factory=dict
    )
    workflow: Any = None

    # V5.59: tree reference for routing intelligence.
    # Used only to match qwen3's named TARGET against the current children.
    objective_tree: Any = None

    updates_bridge_inputs: bool = True
    preserves_step_history_for_later_ui: bool = True

    # Protected boundaries.
    calls_runtime_bridge: bool = False
    scans_runtime_state: bool = False
    executes_runtime_step: bool = False
    calls_live_provider: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    creates_runtime_tasks: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_bridge_kwargs(self) -> dict[str, Any]:
        kwargs: dict[str, Any] = {}

        for input_name in BRIDGE_CARRYFORWARD_INPUT_NAMES:
            value = self.artifacts_by_input_name.get(input_name)

            if value is None:
                continue

            kwargs[input_name] = value

        if self.live_candidate_material_by_decision_point:
            kwargs["live_candidate_material_by_decision_point"] = dict(
                self.live_candidate_material_by_decision_point
            )

        return kwargs

    def to_dict(self) -> dict[str, Any]:
        # V5.59: objective_tree is a live object reference used for matching,
        # not a corpse payload. Avoid dumping the full tree into TOD JSON.
        payload = asdict(replace(self, objective_tree=None))
        payload["artifacts_by_input_name"] = {
            key: value.to_dict() if hasattr(value, "to_dict") else value
            for key, value in self.artifacts_by_input_name.items()
        }
        payload["live_candidate_material_by_decision_point"] = {
            key: value.to_dict() if hasattr(value, "to_dict") else value
            for key, value in self.live_candidate_material_by_decision_point.items()
        }
        payload["workflow"] = _object_to_dict(self.workflow)
        payload["objective_tree"] = _objective_tree_ref(self.objective_tree)
        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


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

def _objective_tree_ref(tree: Any) -> Any:
    if tree is None:
        return None

    nodes_by_id = getattr(tree, "nodes_by_id", {}) or {}

    return {
        "tree_id": _clean_text(getattr(tree, "tree_id", "")),
        "root_objective_node_id": _clean_text(
            getattr(tree, "root_objective_node_id", "")
        ),
        "node_count": len(nodes_by_id) if isinstance(nodes_by_id, dict) else 0,
        "v5_59_tree_reference_only": True,
    }


def _extract_target_from_proposal_text(proposal_text: str) -> str:
    if not proposal_text:
        return ""

    # V5.60.4: If text looks like JSON, try to extract the response field first.
    stripped = proposal_text.strip()
    if stripped.startswith("{") and '"response"' in stripped:
        import json as _json

        try:
            parsed = _json.loads(stripped)
            inner = _clean_text(parsed.get("response", ""))

            if inner:
                proposal_text = inner
        except Exception:
            pass

    for line in proposal_text.splitlines():
        line = line.strip()

        if line.upper().startswith("TARGET:"):
            return _clean_text(line[7:])

    return ""

def _extract_spread_targets_from_proposal(proposal_text: str) -> list[str]:
    """
    Extract all TARGET: lines from a proposal response.

    One TARGET means the existing single-child path remains active.
    Multiple TARGET lines activate V5.68 sequential spread mode.
    """
    if not proposal_text:
        return []

    stripped = proposal_text.strip()
    if stripped.startswith("{") and '"response"' in stripped:
        import json as _json

        try:
            parsed = _json.loads(stripped)
            inner = _clean_text(parsed.get("response", ""))

            if inner:
                proposal_text = inner
        except Exception:
            pass

    targets: list[str] = []

    for line in proposal_text.splitlines():
        line = line.strip()

        if line.upper().startswith("TARGET:"):
            target = _clean_text(line[7:])

            if target:
                targets.append(target)

    return targets

def _extract_routing_mode_from_proposal(proposal_text: str) -> str:
    """
    Extract ROUTING_MODE from a proposal response.

    V5.71: Returns "parallel", "sequential", or "".
    Empty means the existing sequential/default behavior remains in control.
    """
    if not proposal_text:
        return ""

    stripped = proposal_text.strip()
    if stripped.startswith("{") and '"response"' in stripped:
        import json as _json

        try:
            parsed = _json.loads(stripped)
            inner = _clean_text(parsed.get("response", ""))

            if inner:
                proposal_text = inner
        except Exception:
            pass

    for line in proposal_text.splitlines():
        line = line.strip()

        if line.upper().startswith("ROUTING_MODE:"):
            mode = _clean_text(line[13:]).lower()

            if mode in {"parallel", "sequential"}:
                return mode

    return ""


def _build_parallel_child_proposal(
    child_node_id: str,
    full_proposal_text: str,
) -> str:
    """
    Extract the PROPOSAL line for one child from a multi-target proposal.

    V5.71: During parallel spread, each child receives its own task text
    from the parent's accepted proposal. If no exact proposal can be
    recovered, return a safe generic parallel-domain instruction.
    """
    if not full_proposal_text:
        return "Address your domain for the parallel spread cycle."

    stripped = full_proposal_text.strip()
    if stripped.startswith("{") and '"response"' in stripped:
        import json as _json

        try:
            parsed = _json.loads(stripped)
            inner = _clean_text(parsed.get("response", ""))

            if inner:
                full_proposal_text = inner
        except Exception:
            pass

    child_node_id_lower = _clean_text(child_node_id).lower()
    found_target = False

    for line in full_proposal_text.splitlines():
        stripped_line = line.strip()

        if stripped_line.upper().startswith("TARGET:"):
            target_value = _clean_text(stripped_line[7:]).lower()
            found_target = bool(
                child_node_id_lower
                and (
                    child_node_id_lower in target_value
                    or target_value in child_node_id_lower
                )
            )
            continue

        if found_target and stripped_line.upper().startswith("PROPOSAL:"):
            proposal = _clean_text(stripped_line[9:])

            if proposal:
                return proposal

    return "Address your domain for the parallel spread cycle."

def _node_label_by_id(tree: Any, node_id: str, fallback: str = "") -> str:
    if tree is None or not node_id:
        return fallback

    nodes_by_id = getattr(tree, "nodes_by_id", {}) or {}

    if not isinstance(nodes_by_id, dict):
        return fallback

    node = nodes_by_id.get(node_id)

    if node is None:
        return fallback

    return _clean_text(getattr(node, "label", fallback)) or fallback


def _build_next_child_proposal(
    compound_artifact: str,
    child_label: str,
) -> str:
    cleaned_compound = _clean_text(compound_artifact)
    cleaned_child_label = _clean_text(child_label)

    if cleaned_compound:
        return (
            "Here is what has been established so far: "
            f"{cleaned_compound}. "
            f"Now address: {cleaned_child_label}."
        )

    return f"Now address: {cleaned_child_label}."

def _extract_routing_reason_from_proposal_text(proposal_text: str) -> str:
    """
    Extract ROUTING_REASON from a raw child proposal response.

    V5.69: This is diagnostic material only. Missing routing reason should not
    block routing or alter target selection.
    """
    if not proposal_text:
        return ""

    stripped = proposal_text.strip()
    if stripped.startswith("{") and '"response"' in stripped:
        import json as _json

        try:
            parsed = _json.loads(stripped)
            inner = _clean_text(parsed.get("response", ""))

            if inner:
                proposal_text = inner
        except Exception:
            pass

    for line in proposal_text.splitlines():
        line = line.strip()

        if line.upper().startswith("ROUTING_REASON:"):
            return _clean_text(line[15:])

    return ""

def _extract_proposal_body(proposal_text: str) -> str:
    """
    Extract the PROPOSAL: line content from a raw proposal response.
    Mirrors _extract_target_from_proposal_text but reads PROPOSAL: not TARGET:.
    """
    if not proposal_text:
        return ""

    stripped = proposal_text.strip()
    if stripped.startswith("{") and '"response"' in stripped:
        import json as _json

        try:
            parsed = _json.loads(stripped)
            inner = _clean_text(parsed.get("response", ""))

            if inner:
                proposal_text = inner
        except Exception:
            pass

    for line in proposal_text.splitlines():
        line = line.strip()

        if line.upper().startswith("PROPOSAL:"):
            return _clean_text(line[9:])

    return ""

def _extract_artifact_type_from_proposal_text(proposal_text: str) -> str:
    """
    V6.3: Extract ARTIFACT_TYPE: from a child proposal response.

    Optional field — returns empty string when not present.
    Only meaningful when the proposal targets a leaf node.
    """
    if not proposal_text:
        return ""

    stripped = proposal_text.strip()
    if stripped.startswith("{") and '"response"' in stripped:
        import json as _json

        try:
            parsed = _json.loads(stripped)
            inner = _clean_text(parsed.get("response", ""))

            if inner:
                proposal_text = inner
        except Exception:
            pass

    for line in proposal_text.splitlines():
        line = line.strip()

        if line.upper().startswith("ARTIFACT_TYPE:"):
            return _clean_text(line[14:])

    return ""


def _unwrap_json_response(proposal_text: str) -> str:
    if not proposal_text:
        return ""

    stripped = proposal_text.strip()

    if stripped.startswith("{") and '"response"' in stripped:
        import json as _json

        try:
            parsed = _json.loads(stripped)
            inner = _clean_text(parsed.get("response", ""))

            if inner:
                return inner
        except Exception:
            pass

    return proposal_text


def _extract_proposed_children_from_proposal_text(
    proposal_text: str,
) -> list[dict[str, str]]:
    """
    V6.5: Extract PROPOSE_CHILD blocks from organic growth proposal output.

    Returns list of dicts with keys: label, description, reason.
    Returns empty list when no PROPOSE_CHILD blocks are present.
    """
    if not proposal_text:
        return []

    stripped = _unwrap_json_response(proposal_text)
    children: list[dict[str, str]] = []
    current: dict[str, str] = {}

    for line in stripped.splitlines():
        line = line.strip()
        upper = line.upper()

        if upper.startswith("PROPOSE_CHILD:"):
            if current.get("label"):
                children.append(current)

            current = {
                "label": _clean_text(line[14:]),
                "description": "",
                "reason": "",
            }
        elif upper.startswith("CHILD_DESCRIPTION:") and current:
            current["description"] = _clean_text(line[18:])
        elif upper.startswith("CHILD_REASON:") and current:
            current["reason"] = _clean_text(line[13:])

    if current.get("label"):
        children.append(current)

    return children

def _fallback_organic_child_label(
    *,
    source_label: str,
    artifact_type: str = "",
) -> str:
    cleaned_source = _clean_text(source_label)
    cleaned_artifact_type = _clean_text(artifact_type)

    if cleaned_artifact_type:
        if cleaned_artifact_type.lower() != cleaned_source.lower():
            return cleaned_artifact_type

    if cleaned_source:
        return f"{cleaned_source} Work Packet"

    return "Organic Work Packet"

def _bridge_organic_growth_allowed(bridge_result: Any) -> bool:
    metadata = _metadata_from_source(bridge_result)

    if metadata.get("organic_growth_allowed") is True:
        return True

    if metadata.get("v6_5_story_foundation_organic_growth_budget") is True:
        return True

    loop_run_report = getattr(bridge_result, "loop_run_report", None)

    for config_attr in ("config", "loop_config"):
        config = getattr(loop_run_report, config_attr, None)
        budget = getattr(config, "budget", None)

        if getattr(budget, "organic_growth_allowed", False):
            return True

    payload = _object_to_dict(bridge_result)

    if isinstance(payload, dict):
        payload_metadata = payload.get("metadata", {}) or {}

        if isinstance(payload_metadata, dict):
            if payload_metadata.get("organic_growth_allowed") is True:
                return True

            if payload_metadata.get("v6_5_story_foundation_organic_growth_budget") is True:
                return True

        report_payload = payload.get("loop_run_report", {}) or {}

        if isinstance(report_payload, dict):
            for config_key in ("config", "loop_config"):
                config_payload = report_payload.get(config_key, {}) or {}

                if not isinstance(config_payload, dict):
                    continue

                budget_payload = config_payload.get("budget", {}) or {}

                if isinstance(budget_payload, dict):
                    if budget_payload.get("organic_growth_allowed") is True:
                        return True

    return False


def _proposal_candidate_texts(candidate: Any) -> list[str]:
    """
    Return possible text fields from child_proposal candidate material.

    V5.68.1: Spread routing needs the fullest raw proposal text available.
    The parser may extract only the first PROPOSAL body into parsed_text,
    which drops later TARGET lines. Therefore, prefer raw_response and
    nested source_metadata raw fields before parsed_text.
    """
    texts: list[str] = []

    def add(value: Any) -> None:
        cleaned = _clean_text(value)

        if cleaned and cleaned not in texts:
            texts.append(cleaned)

    def add_from_mapping(mapping: Any) -> None:
        if not isinstance(mapping, dict):
            return

        for text_key in [
            "raw_response",
            "raw_text",
            "response_text",
            "raw_output",
            "text",
            "output",
            "result",
            "parsed_text",
            "result_summary",
        ]:
            add(mapping.get(text_key, ""))

    def add_from_object(obj: Any) -> None:
        if obj is None:
            return

        for text_key in [
            "raw_response",
            "raw_text",
            "response_text",
            "raw_output",
            "text",
            "output",
            "result",
            "parsed_text",
            "result_summary",
        ]:
            add(getattr(obj, text_key, ""))

    if candidate is None:
        return texts

    # Prefer full raw candidate surfaces first.
    add_from_object(candidate)

    metadata = {}

    if isinstance(candidate, dict):
        add_from_mapping(candidate)
        metadata = candidate.get("metadata", {}) or {}
    else:
        metadata = getattr(candidate, "metadata", {}) or {}

    if isinstance(metadata, dict):
        add_from_mapping(metadata)

        source_metadata = metadata.get("source_metadata", {}) or {}

        if isinstance(source_metadata, dict):
            # These are the most important V5.68.1 recovery paths.
            # They preserve every TARGET line from the provider response.
            for nested_key in [
                "parsed_output",
                "provider_bridge_result",
                "provider_result",
                "prompt_record",
            ]:
                add_from_mapping(source_metadata.get(nested_key, {}) or {})

            provider_bridge_result = source_metadata.get("provider_bridge_result")
            provider_result = source_metadata.get("provider_result")

            add_from_object(provider_bridge_result)
            add_from_object(provider_result)

            # Some provider envelopes store the Ollama JSON string as raw_output.
            # _extract_spread_targets_from_proposal can unwrap {"response": "..."}.
            for nested_key in [
                "parsed_output",
                "provider_bridge_result",
                "provider_result",
            ]:
                nested = source_metadata.get(nested_key, {}) or {}

                if isinstance(nested, dict):
                    add_from_mapping(nested)

                    nested_metadata = nested.get("metadata", {}) or {}
                    add_from_mapping(nested_metadata)

    add(candidate if isinstance(candidate, str) else "")

    return texts


def _find_child_node_id_by_label(
    target_label: str,
    tree: Any,
    parent_node_id: str,
) -> str:
    """
    Find a child node whose label fuzzy-matches target_label.

    Returns the node_id of the best match, or empty string if not found.
    """
    if not target_label or tree is None:
        return ""

    nodes_by_id = getattr(tree, "nodes_by_id", {}) or {}
    parent_node = nodes_by_id.get(parent_node_id)

    if parent_node is None:
        return ""

    child_ids = getattr(parent_node, "child_objective_node_ids", []) or []
    target_lower = target_label.lower().strip()

    # Exact match first.
    for child_id in child_ids:
        node = nodes_by_id.get(child_id)

        if node and _clean_text(getattr(node, "label", "")).lower() == target_lower:
            return child_id

    # Substring match fallback.
    for child_id in child_ids:
        node = nodes_by_id.get(child_id)

        if not node:
            continue

        label = _clean_text(getattr(node, "label", "")).lower()

        if target_lower in label or label in target_lower:
            return child_id

    return ""

def _missing_child_target_labels(
    *,
    target_labels: list[str],
    tree: Any,
    parent_node_id: str,
) -> list[str]:
    """
    V6.6.3:
    Organic growth may receive TARGET lines naming child domains that do
    not exist yet. Existing TARGET labels route normally. Missing TARGET
    labels become one-child-at-a-time organic growth candidates.
    """
    missing_labels: list[str] = []
    seen_labels: set[str] = set()

    for target_label in target_labels:
        cleaned_label = _clean_text(target_label)
        label_key = cleaned_label.lower()

        if not cleaned_label or label_key in seen_labels:
            continue

        seen_labels.add(label_key)

        matched_id = _find_child_node_id_by_label(
            target_label=cleaned_label,
            tree=tree,
            parent_node_id=parent_node_id,
        )

        if not matched_id:
            missing_labels.append(cleaned_label)

    return missing_labels

def _bridge_one_step_result(bridge_result: Any) -> Any:
    loop_run_report = getattr(bridge_result, "loop_run_report", None)

    one_step_results = getattr(loop_run_report, "one_step_results", []) or []

    if not one_step_results:
        return None

    return one_step_results[-1]

def _metadata_from_source(source: Any) -> dict[str, Any]:
    if source is None:
        return {}

    metadata = getattr(source, "metadata", {}) or {}

    if isinstance(source, dict):
        metadata = source.get("metadata", {}) or {}

    if isinstance(metadata, dict):
        return dict(metadata)

    return {}


def _handler_result_from_one_step_result(one_step_result: Any) -> Any:
    if one_step_result is None:
        return None

    direct_handler_result = getattr(one_step_result, "handler_result", None)

    if direct_handler_result is not None:
        return direct_handler_result

    execution_result = getattr(one_step_result, "execution_result", None)

    if execution_result is not None:
        handler_result = getattr(execution_result, "handler_result", None)

        if handler_result is not None:
            return handler_result

    return None


def _live_candidate_metadata_from_bridge_result(
    *,
    bridge_result: Any,
    one_step_result: Any,
) -> dict[str, Any]:
    """
    V5.47.1: detect live candidate-only material.

    Candidate-only material is not a completed backbone artifact. It must be
    stored for later live continuation instead of advancing the deterministic
    carryforward chain as though the step completed.
    """

    execution_result = getattr(one_step_result, "execution_result", None)
    handler_result = _handler_result_from_one_step_result(one_step_result)

    for candidate in [
        handler_result,
        execution_result,
        one_step_result,
        bridge_result,
    ]:
        metadata = _metadata_from_source(candidate)

        if not metadata:
            continue

        if (
            metadata.get("candidate_material_only") is True
            and _clean_text(metadata.get("v5_45_decision_point"))
        ):
            return metadata

    return {}


def _text_from_nested_dict(metadata: dict[str, Any], field_name: str, *keys: str) -> str:
    value = metadata.get(field_name)

    if isinstance(value, dict):
        for key in keys:
            cleaned = _clean_text(value.get(key))
            if cleaned:
                return cleaned

    return ""

def _result_ref_from_bridge_result(bridge_result: Any, one_step_result: Any) -> str:
    return (
        _clean_text(getattr(bridge_result, "last_result_ref", ""))
        or _clean_text(getattr(one_step_result, "result_ref", ""))
    )


def _step_type_from_bridge_result(bridge_result: Any, one_step_result: Any) -> str:
    return (
        _clean_text(getattr(bridge_result, "selected_step_type", ""))
        or _clean_text(getattr(one_step_result, "selected_step_type", ""))
    )


def _node_from_refs(refs: Any) -> str:
    try:
        ref_list = list(refs or [])
    except TypeError:
        return ""

    for ref in ref_list:
        ref_id = _clean_text(getattr(ref, "ref_id", ""))

        if ref_id:
            return ref_id

        if isinstance(ref, dict):
            ref_id = _clean_text(ref.get("ref_id", ""))

            if ref_id:
                return ref_id

    return ""


def _owner_node_id_from_step_result(
    *,
    one_step_result: Any,
    child_question_plan: Any = None,
    workflow: Any = None,
) -> str:
    if one_step_result is None:
        return (
            _clean_text(getattr(child_question_plan, "target_node_id", ""))
            or _clean_text(getattr(workflow, "source_node_id", ""))
        )

    for direct_field in [
        "node_id",
        "objective_node_id",
        "agent_node_id",
        "target_node_id",
        "source_node_id",
    ]:
        value = _clean_text(getattr(one_step_result, direct_field, ""))

        if value:
            return value

    execution_result = getattr(one_step_result, "execution_result", None)

    for candidate in [
        getattr(one_step_result, "executed_step", None),
        getattr(one_step_result, "selected_step", None),
        getattr(execution_result, "executed_step", None),
        getattr(execution_result, "selected_step", None),
    ]:
        node_id = (
            _node_from_refs(getattr(candidate, "target_refs", []))
            or _node_from_refs(getattr(candidate, "source_refs", []))
        )

        if node_id:
            return node_id

    return (
        _clean_text(getattr(child_question_plan, "target_node_id", ""))
        or _clean_text(getattr(child_question_plan, "source_node_id", ""))
        or _clean_text(getattr(workflow, "source_node_id", ""))
    )


def _owner_label_from_plan_or_workflow(
    *,
    child_question_plan: Any = None,
    workflow: Any = None,
) -> str:
    return (
        _clean_text(getattr(child_question_plan, "target_node_label", ""))
        or _clean_text(getattr(child_question_plan, "source_node_label", ""))
        or _clean_text(getattr(workflow, "source_node_label", ""))
    )

def _make_live_candidate_material(
    *,
    metadata: dict[str, Any],
    source_step_type: str,
    source_result_ref: str,
    owner_node_id: str,
    owner_node_label: str,
) -> CrankshaftLiveCandidateMaterial:
    decision_point = _clean_text(metadata.get("v5_45_decision_point"))

    parsed_text = _text_from_nested_dict(
        metadata,
        "parsed_output",
        "parsed_text",
        "text",
        "output",
        "result",
    )
    parse_status = _text_from_nested_dict(
        metadata,
        "parsed_output",
        "parse_status",
        "status",
    )
    prompt_text = _text_from_nested_dict(
        metadata,
        "prompt_record",
        "prompt_text",
        "prompt",
    )
    raw_response = (
        _text_from_nested_dict(
            metadata,
            "provider_bridge_result",
            "response_text",
            "raw_text",
            "text",
            "output",
        )
        or _text_from_nested_dict(
            metadata,
            "parsed_output",
            "raw_text",
            "response_text",
            "text",
            "output",
        )
        or _text_from_nested_dict(
            metadata,
            "provider_result",
            "raw_output",
            "response_text",
            "raw_text",
            "text",
            "output",
        )
    )

    if not raw_response:
        # V5.60.1: provider_bridge_result may be a dataclass, not a dict.
        # Try attribute access directly.
        pbr = metadata.get("provider_bridge_result")
        if pbr is not None:
            raw_response = (
                _clean_text(getattr(pbr, "response_text", ""))
                or _clean_text(getattr(pbr, "raw_output", ""))
                or _clean_text(getattr(pbr, "raw_text", ""))
                or _clean_text(getattr(pbr, "text", ""))
            )

        if not raw_response:
            pr = metadata.get("provider_result")
            if pr is not None:
                raw_response = (
                    _clean_text(getattr(pr, "raw_output", ""))
                    or _clean_text(getattr(pr, "response_text", ""))
                    or _clean_text(getattr(pr, "text", ""))
                )

    return CrankshaftLiveCandidateMaterial(
        decision_point=decision_point,
        owner_node_id=_clean_text(owner_node_id),
        owner_node_label=_clean_text(owner_node_label),
        source_step_type=_clean_text(source_step_type),
        source_result_ref=_clean_text(source_result_ref),
        parsed_text=parsed_text,
        parse_status=parse_status,
        prompt_text=prompt_text,
        raw_response=raw_response,
        metadata={
            "v5_47_slice": "V5.47.1",
            "candidate_material_only": True,
            "source_metadata": dict(metadata),
        },
    )

def _workflow_value(workflow: Any, field_name: str, default: Any = None) -> Any:
    if workflow is None:
        return default

    if isinstance(workflow, dict):
        return workflow.get(field_name, default)

    return getattr(workflow, field_name, default)


def _workflow_with_updates(workflow: Any, **updates: Any) -> Any:
    if workflow is None:
        return None

    if hasattr(workflow, "__dataclass_fields__"):
        try:
            return replace(workflow, **updates)
        except TypeError:
            return workflow

    try:
        for key, value in updates.items():
            setattr(workflow, key, value)
        return workflow
    except Exception:
        return workflow


def carryforward_input_name_for_step_type(step_type: str) -> str:
    return CARRYFORWARD_INPUT_BY_STEP_TYPE.get(_clean_text(step_type), "")


def make_initial_step_carryforward_state(
    *,
    workflow: Any = None,
    objective_tree: Any = None,
) -> CrankshaftStepCarryforwardState:
    return CrankshaftStepCarryforwardState(
        workflow=workflow,
        objective_tree=objective_tree,
    )


def update_step_carryforward_after_bridge_result(
    *,
    state: Optional[CrankshaftStepCarryforwardState],
    bridge_result: Any,
    workflow: Any = None,
    child_question_plan: Any = None,
) -> CrankshaftStepCarryforwardState:
    if state is None:
        state = make_initial_step_carryforward_state(workflow=workflow)

    one_step_result = _bridge_one_step_result(bridge_result)
    step_type = _step_type_from_bridge_result(bridge_result, one_step_result)
    result_ref = _result_ref_from_bridge_result(bridge_result, one_step_result)

    artifacts = dict(state.artifacts_by_input_name)
    live_candidate_material = dict(state.live_candidate_material_by_decision_point)
    updated_workflow = workflow if workflow is not None else state.workflow
    owner_node_id = _owner_node_id_from_step_result(
        one_step_result=one_step_result,
        child_question_plan=child_question_plan,
        workflow=updated_workflow,
    )
    owner_label = _owner_label_from_plan_or_workflow(
        child_question_plan=child_question_plan,
        workflow=updated_workflow,
    )
    activate_child_node_id = ""
    activate_child_proposal_text = ""
    activate_child_artifact_type = ""
    activate_child_routing_reason = ""
    organic_growth_allowed = _bridge_organic_growth_allowed(bridge_result)
    mutates_objective_tree_structure = bool(
        state.mutates_objective_tree_structure
    )
    organic_growth_enabled = bool(state.organic_growth_enabled)

    spread_routing_mode = state.spread_routing_mode
    spread_target_children = list(state.spread_target_children)
    spread_completed_children = list(state.spread_completed_children)
    spread_compound_artifact = state.spread_compound_artifact
    spread_cycle_complete = state.spread_cycle_complete

    parallel_pending_children = list(state.parallel_pending_children)
    parallel_completed_children = list(state.parallel_completed_children)
    parallel_results_by_child = dict(state.parallel_results_by_child)
    parallel_coherence_conflicts = list(state.parallel_coherence_conflicts)
    parallel_cycle_complete = state.parallel_cycle_complete

    loop_complete = bool(getattr(state, "loop_complete", False))
    loop_complete_reason = _clean_text(
        getattr(state, "loop_complete_reason", "")
    )

    warning_flags = list(state.warning_flags)
    blocking_flags = list(state.blocking_flags)

    if not step_type:
        blocking_flags.append("carryforward_missing_step_type")
        return replace(state, blocking_flags=blocking_flags)

    if step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT:
        return replace(
            state,
            last_step_type=step_type,
            last_result_ref=result_ref,
            last_owner_node_id=owner_node_id,
            workflow=updated_workflow,
        )

    if not result_ref:
        warning_flags.append("carryforward_missing_result_ref")

    result_id = result_ref or f"{step_type}_result"

    candidate_metadata = _live_candidate_metadata_from_bridge_result(
        bridge_result=bridge_result,
        one_step_result=one_step_result,
    )

    if candidate_metadata:
        candidate_material = _make_live_candidate_material(
            metadata=candidate_metadata,
            source_step_type=step_type,
            source_result_ref=result_id,
            owner_node_id=owner_node_id,
            owner_node_label=owner_label,
        )
        live_candidate_material[candidate_material.decision_point] = candidate_material

        return CrankshaftStepCarryforwardState(
            step_count=state.step_count + 1,
            last_step_type=step_type,
            last_result_ref=result_ref,
            last_owner_node_id=owner_node_id,
            spread_routing_mode=spread_routing_mode,
            spread_target_children=spread_target_children,
            spread_completed_children=spread_completed_children,
            spread_compound_artifact=spread_compound_artifact,
            spread_cycle_complete=spread_cycle_complete,
            parallel_pending_children=parallel_pending_children,
            parallel_completed_children=parallel_completed_children,
            parallel_results_by_child=parallel_results_by_child,
            parallel_coherence_conflicts=parallel_coherence_conflicts,
            parallel_cycle_complete=parallel_cycle_complete,
            loop_complete=loop_complete,
            loop_complete_reason=loop_complete_reason,
            artifacts_by_input_name=artifacts,
            live_candidate_material_by_decision_point=live_candidate_material,
            workflow=updated_workflow,
            objective_tree=state.objective_tree,
            updates_bridge_inputs=True,
            preserves_step_history_for_later_ui=True,
            calls_runtime_bridge=False,
            scans_runtime_state=False,
            executes_runtime_step=False,
            calls_live_provider=False,
            mutates_runtime_topology=False,
            mutates_objective_tree_structure=False,
            creates_runtime_tasks=False,
            routes_or_controls_judgment=False,
            organic_growth_enabled=False,
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        )

    if step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION:
        route_target_node_id = (
            _clean_text(getattr(child_question_plan, "target_node_id", ""))
            or owner_node_id
        )
        route_target_node_label = (
            _clean_text(getattr(child_question_plan, "target_node_label", ""))
            or owner_label
        )
        route_parent_node_id = (
            _clean_text(getattr(child_question_plan, "source_node_id", ""))
            or _clean_text(_workflow_value(updated_workflow, "source_node_id", ""))
            or owner_node_id
        )

        # V5.59: Try to override with qwen3-chosen TARGET from the child
        # proposal response. Routing intelligence is additive and never
        # blocking; unmatched names fall back to the existing child plan.
        proposal_candidate = live_candidate_material.get("child_proposal")
        named_target = ""
        proposed_children: list[dict[str, str]] = []
        organically_grown_child_ids: list[str] = []
        organically_grown_child_labels: list[str] = []
        universal_width_cap_blocked = False
        universal_width_cap_message = ""
        universal_width_cap_parent_node_id = ""
        universal_width_cap_parent_label = ""
        spread_target_labels: list[str] = []
        spread_target_node_ids: list[str] = []
        spread_routing_mode_from_proposal = ""
        spread_full_proposal_text = ""

        for proposal_text in _proposal_candidate_texts(proposal_candidate):
            candidate_named_target = _extract_target_from_proposal_text(
                proposal_text
            )
            candidate_spread_target_labels = _extract_spread_targets_from_proposal(
                proposal_text
            )
            candidate_routing_mode = _extract_routing_mode_from_proposal(
                proposal_text
            )
            candidate_proposed_children = (
                _extract_proposed_children_from_proposal_text(proposal_text)
            )

            if candidate_proposed_children and not proposed_children:
                proposed_children = list(candidate_proposed_children)

            if candidate_named_target and not named_target:
                named_target = candidate_named_target

            if candidate_routing_mode and not spread_routing_mode_from_proposal:
                spread_routing_mode_from_proposal = candidate_routing_mode

            if len(candidate_spread_target_labels) > len(spread_target_labels):
                spread_target_labels = list(candidate_spread_target_labels)
                spread_full_proposal_text = proposal_text

            if len(spread_target_labels) > 1:
                break

        # V6.6.3:
        # If an organic-growth parent emits TARGET lines for child domains
        # that do not exist yet, treat the missing TARGET as a one-child
        # organic proposal instead of falling back to an old existing child.
        if not proposed_children and state.objective_tree is not None:
            nodes_by_id = getattr(state.objective_tree, "nodes_by_id", {}) or {}
            source_node = (
                nodes_by_id.get(route_parent_node_id)
                if isinstance(nodes_by_id, dict)
                else None
            )
            source_metadata = getattr(source_node, "metadata", {}) or {}

            if not isinstance(source_metadata, dict):
                source_metadata = {}

            source_node_growth_enabled = bool(
                source_metadata.get("organic_growth_enabled", False)
            )

            target_labels_for_growth = list(spread_target_labels)

            if named_target and named_target not in target_labels_for_growth:
                target_labels_for_growth.append(named_target)

            if source_node_growth_enabled and target_labels_for_growth:
                missing_target_labels = _missing_child_target_labels(
                    target_labels=target_labels_for_growth,
                    tree=state.objective_tree,
                    parent_node_id=route_parent_node_id,
                )

                if missing_target_labels:
                    missing_label = missing_target_labels[0]
                    proposal_body = _extract_proposal_body(
                        spread_full_proposal_text
                    )
                    artifact_type = _extract_artifact_type_from_proposal_text(
                        spread_full_proposal_text
                    )

                    source_label = _clean_text(
                        getattr(source_node, "label", "")
                    )

                    if (
                        source_label
                        and missing_label.lower() == source_label.lower()
                    ):
                        missing_label = _fallback_organic_child_label(
                            source_label=source_label,
                            artifact_type=artifact_type,
                        )
                        warning_flags.append(
                            "v6_11_1b_missing_target_self_label_rewritten"
                        )

                    proposed_children = [
                        {
                            "label": missing_label,
                            "description": (
                                proposal_body
                                or f"Address this domain for the current objective: {missing_label}."
                            ),
                            "reason": (
                                "Organic parent named this missing TARGET as "
                                "needed for the current objective."
                            ),
                        }
                    ]
                    warning_flags.append(
                        "v6_6_3_missing_target_normalized_to_proposed_child"
                    )

                    if len(missing_target_labels) > 1:
                        warning_flags.append(
                            "v6_6_3_missing_target_truncated_to_one_child_"
                            f"{len(missing_target_labels)}_missing_targets"
                        )

                    # Prevent partial existing-target matches from reactivating
                    # old spread state when the useful action is to grow the
                    # first missing child.
                    spread_target_labels = []

        if len(spread_target_labels) > 1:
            for target_label in spread_target_labels:
                matched_spread_id = _find_child_node_id_by_label(
                    target_label=target_label,
                    tree=state.objective_tree,
                    parent_node_id=route_parent_node_id,
                )

                if (
                    matched_spread_id
                    and matched_spread_id not in spread_target_node_ids
                ):
                    spread_target_node_ids.append(matched_spread_id)

            if len(spread_target_node_ids) > 1:
                route_target_node_id = spread_target_node_ids[0]
                route_target_node_label = _node_label_by_id(
                    state.objective_tree,
                    route_target_node_id,
                    route_target_node_label,
                )
                warning_flags.append("v5_68_sequential_spread_targets_detected")

        if proposed_children:
            nodes_by_id = getattr(state.objective_tree, "nodes_by_id", {}) or {}
            source_node = (
                nodes_by_id.get(route_parent_node_id)
                if isinstance(nodes_by_id, dict)
                else None
            )
            source_metadata = getattr(source_node, "metadata", {}) or {}

            if not isinstance(source_metadata, dict):
                source_metadata = {}

            source_node_growth_enabled = bool(
                source_metadata.get("organic_growth_enabled", False)
            )

            if (
                state.objective_tree is not None
                and source_node is not None
                and source_node_growth_enabled
                and organic_growth_allowed
            ):
                existing_child_labels = set()

                for child_id in list(
                    getattr(source_node, "child_objective_node_ids", []) or []
                ):
                    child_node = nodes_by_id.get(child_id)

                    if child_node is None:
                        continue

                    existing_label = _clean_text(
                        getattr(child_node, "label", "")
                    ).lower()

                    if existing_label:
                        existing_child_labels.add(existing_label)

                # V6.6: Create only the first proposed child per proposal step.
                # Sequential organic growth — each child informs the next proposal.
                # If the agent proposed multiple children, take only the first.
                children_to_create = proposed_children[:1]

                if len(proposed_children) > 1:
                    warning_flags.append(
                        "v6_6_organic_growth_truncated_to_one_child_"
                        f"{len(proposed_children)}_proposed_only_first_created"
                    )

                for child_spec in children_to_create:
                    child_label = _clean_text(child_spec.get("label", ""))
                    child_description = _clean_text(
                        child_spec.get("description", "")
                    )
                    child_reason = _clean_text(child_spec.get("reason", ""))

                    if not child_label:
                        continue

                    source_label = _clean_text(
                        getattr(source_node, "label", "")
                    )

                    if (
                        source_label
                        and child_label.lower() == source_label.lower()
                    ):
                        child_label = _fallback_organic_child_label(
                            source_label=source_label,
                            artifact_type=_extract_artifact_type_from_proposal_text(
                                spread_full_proposal_text
                            ),
                        )
                        warning_flags.append(
                            "v6_11_1b_proposed_child_self_label_rewritten"
                        )

                    if child_label.lower() in existing_child_labels:
                        warning_flags.append(
                            f"v6_5_proposed_child_duplicate_skipped_{child_label}"
                        )
                        continue

                    try:
                        new_child = state.objective_tree.add_child_node(
                            parent_objective_node_id=route_parent_node_id,
                            label=child_label,
                            description=child_description,
                            status=OBJECTIVE_NODE_STATUS_PROPOSED,
                            created_by="organic_growth_v6_5",
                            notes=child_reason,
                            metadata={
                                "organic_growth_enabled": True,
                                "v6_11_recursive_depth_enabled": True,
                                "v6_5_organically_grown": True,
                                "v6_5_parent_label": _clean_text(
                                    getattr(source_node, "label", "")
                                ),
                                "v6_5_growth_reason": child_reason,
                            },
                        )
                    except ObjectiveTreeWidthCapExceeded as exc:
                        universal_width_cap_blocked = True
                        universal_width_cap_message = str(exc)
                        universal_width_cap_parent_node_id = _clean_text(
                            getattr(exc, "parent_objective_node_id", "")
                        )
                        universal_width_cap_parent_label = _clean_text(
                            getattr(exc, "parent_label", "")
                        )

                        if "v7_13_universal_width_cap_blocked" not in blocking_flags:
                            blocking_flags.append(
                                "v7_13_universal_width_cap_blocked"
                            )

                        warning_flags.append(
                            "v6_5_organic_growth_blocked_by_universal_width_cap"
                        )

                        source_metadata[
                            "v7_13_universal_width_cap_blocked"
                        ] = True
                        source_metadata[
                            "v7_13_universal_width_cap_message"
                        ] = universal_width_cap_message
                        source_metadata[
                            "v7_13_universal_width_cap_parent_node_id"
                        ] = universal_width_cap_parent_node_id
                        source_metadata[
                            "v7_13_universal_width_cap_parent_label"
                        ] = universal_width_cap_parent_label
                        break

                    organically_grown_child_ids.append(
                        new_child.objective_node_id
                    )
                    organically_grown_child_labels.append(new_child.label)
                    existing_child_labels.add(new_child.label.lower())

                if organically_grown_child_ids:
                    mutates_objective_tree_structure = True
                    organic_growth_enabled = True
                    route_target_node_id = organically_grown_child_ids[0]
                    route_target_node_label = organically_grown_child_labels[0]
                    activate_child_proposal_text = (
                        _clean_text(children_to_create[0].get("description", ""))
                        or _clean_text(children_to_create[0].get("reason", ""))
                        or f"Address your domain: {route_target_node_label}."
                    )
                    warning_flags.append("v6_5_organic_growth_created_children")
                    warning_flags.append("v6_6_organic_growth_created_one_child")

                    # V6.6/V6.6.3: Organic growth is one child at a time.
                    # Do not carry stale spread targets forward when a new
                    # organic child is created from a missing TARGET.
                    spread_routing_mode = ""
                    spread_target_children = []
                    spread_completed_children = []
                    spread_compound_artifact = ""
                    spread_cycle_complete = False

                    parallel_pending_children = []
                    parallel_completed_children = []
                    parallel_results_by_child = {}
                    parallel_coherence_conflicts = []
                    parallel_cycle_complete = False

                    # V6.6: No spread seeding — single child routes directly.
                    # Next proposal step will create the next child after this one contributes.
            else:
                warning_flags.append(
                    "v6_5_proposed_children_ignored_guard_failed"
                )

                if state.objective_tree is None:
                    warning_flags.append("v6_5_growth_guard_missing_objective_tree")

                if source_node is None:
                    warning_flags.append("v6_5_growth_guard_missing_source_node")

                if not source_node_growth_enabled:
                    warning_flags.append(
                        "v6_5_growth_guard_source_node_not_enabled"
                    )

                if not organic_growth_allowed:
                    warning_flags.append(
                        "v6_5_growth_guard_budget_not_allowed"
                    )

        if (
            named_target
            and not organically_grown_child_ids
            and not universal_width_cap_blocked
        ):
            matched_id = _find_child_node_id_by_label(
                target_label=named_target,
                tree=state.objective_tree,
                parent_node_id=route_parent_node_id,
            )

            if matched_id:
                route_target_node_id = matched_id

                nodes_by_id = (
                    getattr(state.objective_tree, "nodes_by_id", {}) or {}
                )
                matched_node = nodes_by_id.get(matched_id)

                if matched_node is not None:
                    route_target_node_label = _clean_text(
                        getattr(matched_node, "label", route_target_node_label)
                    )

                warning_flags.append(
                    f"v5_59_routing_intelligence_selected_{route_target_node_label}"
                )
            else:
                warning_flags.append(
                    f"v5_59_named_target_not_found_{named_target}_falling_back"
                )
        elif (
            proposal_candidate is not None
            and not organically_grown_child_ids
            and not universal_width_cap_blocked
        ):
            warning_flags.append(
                "v5_59_named_target_not_found_missing_target_falling_back"
            )

        artifacts["child_route_execution_result"] = CrankshaftCarryforwardArtifact(
            artifact_kind="child_route_execution_result",
            result_id=result_id,
            source_step_type=step_type,
            executed=True,
            asking_node_id=owner_node_id,
            asking_node_label=owner_label,
            target_node_id=route_target_node_id,
            target_node_label=route_target_node_label,
            metadata={
                "v5_43_slice": "V5.43.1",
                "v5_57_child_activation_target": True,
                "v5_59_routing_intelligence_target": True,
                "v5_68_route_parent_node_id": route_parent_node_id,
                "v5_69_routing_reason": activate_child_routing_reason,
                "v5_69_routing_reason_present": bool(activate_child_routing_reason),
                "v6_5_proposed_child_count": len(proposed_children),
                "v6_5_organically_grown_child_ids": list(
                    organically_grown_child_ids
                ),
                "v6_5_organically_grown_child_labels": list(
                    organically_grown_child_labels
                ),
                "v6_5_organic_growth_allowed": bool(organic_growth_allowed),
                "v6_5_organic_growth_mutated_tree": bool(
                    organically_grown_child_ids
                ),
                "v6_6_organic_growth_created_one_child": bool(
                    organically_grown_child_ids
                ),
                "v6_6_organic_growth_created_child_count": len(
                    organically_grown_child_ids
                ),
                "v7_13_universal_width_cap_blocked": bool(
                    universal_width_cap_blocked
                ),
                "v7_13_universal_width_cap_message": universal_width_cap_message,
                "v7_13_universal_width_cap_parent_node_id": (
                    universal_width_cap_parent_node_id
                ),
                "v7_13_universal_width_cap_parent_label": (
                    universal_width_cap_parent_label
                ),
                "target_node_id": route_target_node_id,
                "target_node_label": route_target_node_label,
                "next_expected_step_type": (
                    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION
                ),
            },
        )
        artifacts["answer_context_report"] = CrankshaftCarryforwardArtifact(
            artifact_kind="answer_context_report",
            result_id=f"{result_id}_answer_context_report",
            source_step_type=step_type,
            built=True,
            answer_context_count=1,
            ready_answer_context_count=1,
            asking_node_id=owner_node_id,
            asking_node_label=owner_label,
            target_node_id=route_target_node_id,
            target_node_label=route_target_node_label,
            metadata={
                "derived_from_result_ref": result_ref,
                "carryforward_support_artifact": True,
                "v5_59_routing_intelligence_target": True,
                "v5_68_route_parent_node_id": route_parent_node_id,
                "v6_5_proposed_child_count": len(proposed_children),
                "v6_5_organically_grown_child_ids": list(
                    organically_grown_child_ids
                ),
                "v6_5_organically_grown_child_labels": list(
                    organically_grown_child_labels
                ),
                "v6_6_organic_growth_created_one_child": bool(
                    organically_grown_child_ids
                ),
                "v6_6_organic_growth_created_child_count": len(
                    organically_grown_child_ids
                ),
                "v7_13_universal_width_cap_blocked": bool(
                    universal_width_cap_blocked
                ),
                "v7_13_universal_width_cap_message": universal_width_cap_message,
                "v7_13_universal_width_cap_parent_node_id": (
                    universal_width_cap_parent_node_id
                ),
                "v7_13_universal_width_cap_parent_label": (
                    universal_width_cap_parent_label
                ),
                "target_node_id": route_target_node_id,
                "target_node_label": route_target_node_label,
            },
        )

        if result_ref and "child_question_route_execution_result" in result_ref:
            # V5.49: Keep objective_interpretation alive because answer_uphill
            # synthesis still needs it after the deterministic route/stub chain.
            # Only child_proposal is no longer needed after route completion.

            # V5.67.2: Capture the PROPOSAL body before clearing the candidate.
            # The UI consumes this alongside activate_child_node_id when it
            # builds the child workflow's parent_question_text.
            #
            # V5.69: Also capture ROUTING_REASON as diagnostic material.
            for proposal_text in _proposal_candidate_texts(proposal_candidate):
                if not activate_child_routing_reason:
                    activate_child_routing_reason = (
                        _extract_routing_reason_from_proposal_text(proposal_text)
                    )

                if not activate_child_artifact_type:
                    activate_child_artifact_type = (
                        _extract_artifact_type_from_proposal_text(proposal_text)
                    )

                proposal_body = _extract_proposal_body(proposal_text)

                if proposal_body:
                    activate_child_proposal_text = proposal_body
                    break

            live_candidate_material.pop("child_proposal", None)

            # V5.68/V5.71: Multiple TARGET lines activate spread mode.
            # V5.71 recognizes ROUTING_MODE: parallel, but default/missing
            # routing mode remains sequential for backward compatibility.
            if (
                len(spread_target_node_ids) > 1
                and spread_routing_mode_from_proposal == "parallel"
            ):
                spread_routing_mode = "parallel"
                spread_target_children = list(spread_target_node_ids)
                spread_completed_children = []
                spread_compound_artifact = ""
                spread_cycle_complete = False

                parallel_pending_children = list(spread_target_node_ids)
                parallel_completed_children = []
                parallel_results_by_child = {}
                parallel_coherence_conflicts = []
                parallel_cycle_complete = False

                route_target_node_id = spread_target_node_ids[0]
                route_target_node_label = _node_label_by_id(
                    state.objective_tree,
                    route_target_node_id,
                    route_target_node_label,
                )
                activate_child_proposal_text = _build_parallel_child_proposal(
                    route_target_node_id,
                    spread_full_proposal_text,
                )
                activate_child_artifact_type = (
                    _extract_artifact_type_from_proposal_text(
                        spread_full_proposal_text
                    )
                )
                warning_flags.append("v5_71_parallel_spread_targets_detected")
            elif len(spread_target_node_ids) > 1:
                spread_routing_mode = "sequential"
                spread_target_children = list(spread_target_node_ids)
                spread_completed_children = []
                spread_compound_artifact = ""
                spread_cycle_complete = False

                parallel_pending_children = []
                parallel_completed_children = []
                parallel_results_by_child = {}
                parallel_coherence_conflicts = []
                parallel_cycle_complete = False

                route_target_node_id = spread_target_node_ids[0]
                route_target_node_label = _node_label_by_id(
                    state.objective_tree,
                    route_target_node_id,
                    route_target_node_label,
                )
                activate_child_artifact_type = (
                    _extract_artifact_type_from_proposal_text(
                        spread_full_proposal_text
                    )
                )
            else:
                # V5.68.4: A nested child may route internally while a
                # higher-level sequential spread is still active. Do not let
                # an ordinary single-child internal route wipe the parent
                # spread plan.
                if spread_routing_mode not in {"sequential", "parallel"}:
                    spread_routing_mode = ""
                    spread_target_children = []
                    spread_completed_children = []
                    spread_compound_artifact = ""
                    spread_cycle_complete = False
                    parallel_pending_children = []
                    parallel_completed_children = []
                    parallel_results_by_child = {}
                    parallel_coherence_conflicts = []
                    parallel_cycle_complete = False

            # V5.57/V5.67.2: Signal UI to activate the routed child workflow
            # owner, carrying the accepted proposal text on the same boundary.
            activate_child_node_id = route_target_node_id
    elif step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION:
        artifacts["child_answer_result"] = CrankshaftCarryforwardArtifact(
            artifact_kind="child_answer_result",
            result_id=result_id,
            source_step_type=step_type,
            built=True,
            built_answer_count=1,
            asking_node_id=owner_node_id,
            asking_node_label=owner_label,
            target_node_id=owner_node_id,
            target_node_label=owner_label,
            metadata={
                "v5_43_slice": "V5.43.1",
                "next_expected_step_type": (
                    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER
                ),
            },
        )

    elif step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER:
        artifacts["child_answer_consumption_result"] = CrankshaftCarryforwardArtifact(
            artifact_kind="child_answer_consumption_result",
            result_id=result_id,
            source_step_type=step_type,
            consumed=True,
            prerequisite_ids_ready_for_completion=[
                f"{owner_node_id or 'child'}_question_prerequisite"
            ],
            asking_node_id=owner_node_id,
            asking_node_label=owner_label,
            target_node_id=owner_node_id,
            target_node_label=owner_label,
            metadata={
                "v5_43_slice": "V5.43.1",
                "next_expected_step_type": (
                    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE
                ),
            },
        )

    elif step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE:
        artifacts["child_question_completion_result"] = (
            CrankshaftCarryforwardArtifact(
                artifact_kind="child_question_completion_result",
                result_id=result_id,
                source_step_type=step_type,
                completed=True,
                asking_node_id=owner_node_id,
                asking_node_label=owner_label,
                target_node_id=owner_node_id,
                target_node_label=owner_label,
                metadata={
                    "v5_43_slice": "V5.43.1",
                    "next_expected_step_type": (
                        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROLL_PREREQUISITE_READINESS
                    ),
                },
            )
        )

        required_count = int(_workflow_value(updated_workflow, "required_prerequisite_count", 1) or 1)
        updated_workflow = _workflow_with_updates(
            updated_workflow,
            complete_prerequisite_count=required_count,
            ready_to_answer_uphill=False,
        )

    elif step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROLL_PREREQUISITE_READINESS:
        artifacts["readiness_result"] = CrankshaftCarryforwardArtifact(
            artifact_kind="readiness_result",
            result_id=result_id,
            source_step_type=step_type,
            rolled_up=True,
            asking_node_id=owner_node_id,
            asking_node_label=owner_label,
            target_node_id=owner_node_id,
            target_node_label=owner_label,
            metadata={
                "v5_43_slice": "V5.43.1",
                "next_expected_step_type": OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
            },
        )
        updated_workflow = _workflow_with_updates(
            updated_workflow,
            ready_to_answer_uphill=True,
        )

        if result_ref and "prerequisite_readiness_rollup_result" in result_ref:
            # V5.50: Inject stub child result summary for synthesis.
            # The real child result pipeline is not yet live.
            # Synthesis needs at least one child result to proceed.
            if "child_results" not in live_candidate_material:
                objective_candidate = live_candidate_material.get(
                    "objective_interpretation"
                )
                child_summary = ""

                if hasattr(objective_candidate, "parsed_text"):
                    child_summary = _clean_text(
                        getattr(objective_candidate, "parsed_text", "")
                    )
                elif isinstance(objective_candidate, dict):
                    child_summary = (
                        _clean_text(objective_candidate.get("parsed_text"))
                        or _clean_text(objective_candidate.get("summary"))
                    )
                else:
                    child_summary = _clean_text(objective_candidate)

                if not child_summary:
                    child_summary = "Child question routed and answered via stub chain."

                live_candidate_material["child_results"] = [
                    {
                        "node_label": f"{owner_label} (child)",
                        "summary": child_summary,
                    }
                ]

    elif step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL:
        artifacts["ready_answer_result"] = CrankshaftCarryforwardArtifact(
            artifact_kind="ready_answer_result",
            result_id=result_id,
            source_step_type=step_type,
            built=True,
            answer_id=result_id,
            asking_node_id=owner_node_id,
            asking_node_label=owner_label,
            target_node_id=owner_node_id,
            target_node_label=owner_label,
            metadata={
                "v5_43_slice": "V5.43.1",
                "next_expected_step_type": (
                    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER
                ),
            },
        )

        # V5.51: Successful live synthesis is no longer candidate-only
        # after V5.50.2, so explicitly preserve the synthesis text as
        # carryforward material for parent propagation.
        if result_ref and "live_answer_synthesis_result" in result_ref:
            handler_metadata = _metadata_from_source(
                _handler_result_from_one_step_result(one_step_result)
            )
            answer_synthesis_text = _clean_text(
                handler_metadata.get("answer_synthesis")
            )

            if answer_synthesis_text:
                live_candidate_material["answer_synthesis"] = (
                    CrankshaftLiveCandidateMaterial(
                        decision_point="answer_synthesis",
                        owner_node_id=owner_node_id,
                        owner_node_label=owner_label,
                        source_step_type=step_type,
                        source_result_ref=result_id,
                        parsed_text=answer_synthesis_text,
                        parse_status="success",
                        metadata={
                            "v5_51_child_synthesis_for_parent": True,
                            "source_result_ref": result_ref,
                        },
                    )
                )

            if bool(handler_metadata.get("loop_complete", False)):
                loop_complete = True
                loop_complete_reason = (
                    _clean_text(handler_metadata.get("loop_complete_reason"))
                    or "Root signaled completion."
                )

        if result_ref and (
            "ready_uphill_answer_result" in result_ref
            or "live_answer_synthesis_result" in result_ref
        ):
            # V5.49: Synthesis has consumed the interpretation candidate.
            # Clear it only after answer_uphill completes.
            live_candidate_material.pop("objective_interpretation", None)

    elif step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER:
        artifacts["ready_answer_consumption_result"] = CrankshaftCarryforwardArtifact(
            artifact_kind="ready_answer_consumption_result",
            result_id=result_id,
            source_step_type=step_type,
            consumed=True,
            asking_node_id=owner_node_id,
            asking_node_label=owner_label,
            target_node_id=owner_node_id,
            target_node_label=owner_label,
            metadata={
                "v5_51_cycle_complete": True,
                "chain_terminal_for_current_stub_path": True,
            },
        )

        # V5.51: Extract child synthesis text for parent use.
        child_synthesis_text = ""
        synthesis_candidate = live_candidate_material.get("answer_synthesis")

        if hasattr(synthesis_candidate, "parsed_text"):
            child_synthesis_text = _clean_text(
                getattr(synthesis_candidate, "parsed_text", "")
            )
        elif isinstance(synthesis_candidate, dict):
            child_synthesis_text = (
                _clean_text(synthesis_candidate.get("parsed_text"))
                or _clean_text(synthesis_candidate.get("summary"))
                or _clean_text(synthesis_candidate.get("answer_synthesis"))
            )
        else:
            child_synthesis_text = _clean_text(synthesis_candidate)

        # V5.51: parent_source_node_id is the node that should receive
        # this completed child synthesis.
        parent_node_id = _clean_text(
            _workflow_value(updated_workflow, "parent_source_node_id", "")
        )

        owner_node_id = (
            _clean_text(_workflow_value(updated_workflow, "source_node_id", ""))
            or owner_node_id
        )

        # V5.54: If parent_node_id == source_node_id, this is the root node.
        # Do not propagate upward — signal cycle complete instead.
        is_root_node = bool(parent_node_id and parent_node_id == owner_node_id)
        if is_root_node:
            parent_node_id = ""

        # V5.68: Advance sequential spread state after a child answer is
        # consumed. This preserves single-child behavior when no spread is
        # active.
        if spread_routing_mode == "sequential" and spread_target_children:
            just_completed = owner_node_id

            # V5.70B containment: nested grandchildren also answer uphill while
            # a higher-level spread is active, but they are not spread targets.
            # Only an actual spread target may advance spread_completed_children
            # or activate the next spread child.
            if just_completed in spread_target_children:
                if just_completed not in spread_completed_children:
                    spread_completed_children = spread_completed_children + [
                        just_completed
                    ]

                remaining_children = [
                    child_id
                    for child_id in spread_target_children
                    if child_id not in spread_completed_children
                ]

                if remaining_children:
                    activate_child_node_id = remaining_children[0]
                    next_child_label = _node_label_by_id(
                        state.objective_tree,
                        activate_child_node_id,
                        activate_child_node_id,
                    )
                    activate_child_proposal_text = _build_next_child_proposal(
                        spread_compound_artifact,
                        next_child_label,
                    )
                    activate_child_artifact_type = (
                        _extract_artifact_type_from_proposal_text(
                            activate_child_proposal_text
                        )
                    )
                    spread_cycle_complete = False
                else:
                    activate_child_node_id = ""
                    activate_child_proposal_text = ""
                    activate_child_artifact_type = ""
                    spread_cycle_complete = True
            else:
                warning_flags.append(
                    f"v5_70b_ignored_nested_non_spread_completion_{just_completed}"
                )

        # V5.71: Advance parallel spread state after a direct parallel target
        # answer is consumed. Nested grandchildren may also answer uphill while
        # a parallel spread is active, but only actual parallel target children
        # may move from pending to completed.
        if spread_routing_mode == "parallel" and parallel_pending_children:
            just_completed = owner_node_id

            if just_completed in spread_target_children:
                result_text = _clean_text(child_synthesis_text)[:600]
                parallel_results_by_child = dict(parallel_results_by_child)
                parallel_results_by_child[just_completed] = result_text

                parallel_pending_children = [
                    child_id
                    for child_id in parallel_pending_children
                    if child_id != just_completed
                ]

                if just_completed not in parallel_completed_children:
                    parallel_completed_children = parallel_completed_children + [
                        just_completed
                    ]

                parallel_cycle_complete = not bool(parallel_pending_children)
            else:
                warning_flags.append(
                    f"v5_71_ignored_non_parallel_target_completion_{just_completed}"
                )

        # V5.51: Reset per-cycle artifacts and candidate material.
        artifacts = {}
        live_candidate_material = {}
        updated_workflow = _workflow_with_updates(
            updated_workflow,
            ready_to_answer_uphill=False,
        )

        return CrankshaftStepCarryforwardState(
            step_count=state.step_count + 1,
            last_step_type=step_type,
            last_result_ref=result_ref,
            last_owner_node_id=owner_node_id,
            propagate_to_parent_node_id=parent_node_id,
            completed_child_synthesis=child_synthesis_text,
            activate_child_node_id=activate_child_node_id,
            activate_child_proposal_text=activate_child_proposal_text,
            activate_child_artifact_type=activate_child_artifact_type,
            activate_child_routing_reason=activate_child_routing_reason,
            spread_routing_mode=spread_routing_mode,
            spread_target_children=spread_target_children,
            spread_completed_children=spread_completed_children,
            spread_compound_artifact=spread_compound_artifact,
            spread_cycle_complete=spread_cycle_complete,
            parallel_pending_children=parallel_pending_children,
            parallel_completed_children=parallel_completed_children,
            parallel_results_by_child=parallel_results_by_child,
            parallel_coherence_conflicts=parallel_coherence_conflicts,
            parallel_cycle_complete=parallel_cycle_complete,
            artifacts_by_input_name=artifacts,
            live_candidate_material_by_decision_point=live_candidate_material,
            workflow=updated_workflow,
            objective_tree=state.objective_tree,
            updates_bridge_inputs=True,
            preserves_step_history_for_later_ui=True,
            calls_runtime_bridge=False,
            scans_runtime_state=False,
            executes_runtime_step=False,
            calls_live_provider=False,
            mutates_runtime_topology=False,
            mutates_objective_tree_structure=False,
            creates_runtime_tasks=False,
            routes_or_controls_judgment=False,
            organic_growth_enabled=False,
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        )

    elif step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF:
        executed_leaf_id = f"{owner_node_id or 'leaf'}_task"
        artifacts["leaf_execution_result"] = CrankshaftCarryforwardArtifact(
            artifact_kind="leaf_execution_result",
            result_id=result_id,
            source_step_type=step_type,
            executed=True,
            executed_leaf_task_ids=[executed_leaf_id],
            asking_node_id=owner_node_id,
            asking_node_label=owner_label,
            target_node_id=owner_node_id,
            target_node_label=owner_label,
        )
        artifacts["completed_leaf_task_ids"] = [executed_leaf_id]

        # V5.62.4: Write leaf execution result into LCM so the scanner
        # can find it when injecting objective_interpretation for answer_uphill.
        # This preserves the normal completed_leaf_task_ids path so
        # consume_leaf_result remains eligible.
        handler_result = _handler_result_from_one_step_result(one_step_result)
        metadata = _metadata_from_source(handler_result)

        if not metadata:
            execution_result = getattr(one_step_result, "execution_result", None)
            metadata = _metadata_from_source(execution_result)

        if not metadata:
            metadata = _metadata_from_source(one_step_result)

        parsed_leaf_text = _clean_text(
            _text_from_nested_dict(
                metadata,
                "parsed_output",
                "raw_text",
                "parsed_text",
                "text",
            )
            or _text_from_nested_dict(
                metadata,
                "provider_bridge_result",
                "response_text",
                "raw_text",
            )
            or _clean_text(metadata.get("parsed_leaf_output", ""))
        )

        if parsed_leaf_text:
            live_candidate_material["leaf_execution"] = CrankshaftLiveCandidateMaterial(
                decision_point="leaf_execution",
                source_step_type=step_type,
                source_result_ref=result_ref,
                parsed_text=parsed_leaf_text,
                raw_response=parsed_leaf_text,
                owner_node_id=owner_node_id,
                owner_node_label=owner_label,
            )

    elif step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPOUND_ARTIFACT:
        handler_result = _handler_result_from_one_step_result(one_step_result)
        handler_metadata = _metadata_from_source(handler_result)
        compound_text = _clean_text(
            handler_metadata.get("compound_artifact_text", "")
        )

        artifacts["compound_artifact_result"] = CrankshaftCarryforwardArtifact(
            artifact_kind="compound_artifact_result",
            result_id=result_id,
            source_step_type=step_type,
            executed=True,
            asking_node_id=owner_node_id,
            asking_node_label=owner_label,
            target_node_id=owner_node_id,
            target_node_label=owner_label,
            metadata={
                "v5_68_compound_artifact_result": True,
                "compound_artifact_text": compound_text,
                "next_expected_step_type": (
                    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COMPOUND_ARTIFACT
                ),
            },
        )

    elif step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COMPOUND_ARTIFACT:
        compound_result = artifacts.get("compound_artifact_result")
        compound_metadata = _metadata_from_source(compound_result)
        new_compound_text = _clean_text(
            compound_metadata.get("compound_artifact_text", "")
        )

        if new_compound_text:
            spread_compound_artifact = new_compound_text[
                :SPREAD_COMPOUND_ARTIFACT_CAP
            ]

        artifacts["compound_artifact_consumption_result"] = (
            CrankshaftCarryforwardArtifact(
                artifact_kind="compound_artifact_consumption_result",
                result_id=result_id,
                source_step_type=step_type,
                consumed=True,
                asking_node_id=owner_node_id,
                asking_node_label=owner_label,
                target_node_id=owner_node_id,
                target_node_label=owner_label,
                metadata={
                    "v5_68_compound_artifact_consumed": True,
                    "compound_artifact_len": len(spread_compound_artifact),
                },
            )
        )

    elif step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COHERENCE_REVIEW:
        handler_result = _handler_result_from_one_step_result(one_step_result)
        handler_metadata = _metadata_from_source(handler_result)

        coherence_status = _clean_text(
            handler_metadata.get("coherence_status", "")
        )
        conflicts_text = _clean_text(
            handler_metadata.get("conflicts_text", "")
        )
        gaps_text = _clean_text(
            handler_metadata.get("gaps_text", "")
        )
        judgment_text = (
            _clean_text(handler_metadata.get("coherence_judgment", ""))
            or _clean_text(getattr(handler_result, "result_summary", ""))
        )
        has_conflicts = bool(handler_metadata.get("has_conflicts", False))

        if has_conflicts and conflicts_text and conflicts_text.upper() != "NONE":
            parallel_coherence_conflicts = [conflicts_text]
        else:
            parallel_coherence_conflicts = []

        artifacts["coherence_review_result"] = CrankshaftCarryforwardArtifact(
            artifact_kind="coherence_review_result",
            result_id=result_id,
            source_step_type=step_type,
            executed=True,
            asking_node_id=owner_node_id,
            asking_node_label=owner_label,
            target_node_id=owner_node_id,
            target_node_label=owner_label,
            metadata={
                "v5_71_coherence_review_result": True,
                "coherence_status": coherence_status,
                "conflicts_text": conflicts_text,
                "gaps_text": gaps_text,
                "coherence_judgment": judgment_text,
                "has_conflicts": has_conflicts,
                "parallel_child_count": len(parallel_results_by_child),
                "next_expected_step_type": (
                    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COHERENCE_REVIEW
                ),
            },
        )

    elif step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COHERENCE_REVIEW:
        coherence_result = artifacts.get("coherence_review_result")
        coherence_metadata = _metadata_from_source(coherence_result)

        judgment_text = _clean_text(
            coherence_metadata.get("coherence_judgment", "")
        )
        conflicts_text = _clean_text(
            coherence_metadata.get("conflicts_text", "")
        )
        has_conflicts = bool(coherence_metadata.get("has_conflicts", False))

        if has_conflicts and conflicts_text and conflicts_text.upper() != "NONE":
            parallel_coherence_conflicts = [conflicts_text]

        artifacts["coherence_review_consumption_result"] = (
            CrankshaftCarryforwardArtifact(
                artifact_kind="coherence_review_consumption_result",
                result_id=result_id,
                source_step_type=step_type,
                consumed=True,
                asking_node_id=owner_node_id,
                asking_node_label=owner_label,
                target_node_id=owner_node_id,
                target_node_label=owner_label,
                metadata={
                    "v5_71_coherence_review_consumed": True,
                    "coherence_judgment": judgment_text,
                    "has_conflicts": has_conflicts,
                    "conflict_count": len(parallel_coherence_conflicts),
                },
            )
        )

        if judgment_text:
            live_candidate_material["coherence_review_judgment"] = (
                CrankshaftLiveCandidateMaterial(
                    decision_point="coherence_review_judgment",
                    owner_node_id=owner_node_id,
                    owner_node_label=owner_label,
                    source_step_type=step_type,
                    source_result_ref=result_id,
                    parsed_text=judgment_text,
                    raw_response=judgment_text,
                    metadata={
                        "v5_71_coherence_review_for_synthesis": True,
                        "has_conflicts": has_conflicts,
                        "parallel_coherence_conflicts": list(
                            parallel_coherence_conflicts
                        ),
                    },
                )
            )

    elif step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT:
        artifacts["leaf_consumption_result"] = CrankshaftCarryforwardArtifact(
            artifact_kind="leaf_consumption_result",
            result_id=result_id,
            source_step_type=step_type,
            consumed=True,
            consumed_leaf_task_ids=list(artifacts.get("completed_leaf_task_ids", [])),
            asking_node_id=owner_node_id,
            asking_node_label=owner_label,
            target_node_id=owner_node_id,
            target_node_label=owner_label,
        )

        # V5.62: Leaf consumed — node is now ready to synthesize uphill.
        updated_workflow = _workflow_with_updates(
            updated_workflow,
            ready_to_answer_uphill=True,
        )

        # V5.62: Inject leaf result as child_results for synthesis prompt.
        leaf_execution = live_candidate_material.get("leaf_execution")

        if isinstance(leaf_execution, dict):
            leaf_result_text = _clean_text(leaf_execution.get("parsed_text", ""))
        else:
            leaf_result_text = _clean_text(
                getattr(leaf_execution, "parsed_text", "")
            )

        if leaf_result_text:
            live_candidate_material["child_results"] = [
                {
                    "node_label": owner_label,
                    "summary": leaf_result_text,
                }
            ]

    else:
        warning_flags.append(f"carryforward_unmapped_step_type:{step_type}")

    return CrankshaftStepCarryforwardState(
        step_count=state.step_count + 1,
        last_step_type=step_type,
        last_result_ref=result_ref,
        last_owner_node_id=owner_node_id,
        activate_child_node_id=activate_child_node_id,
        activate_child_proposal_text=activate_child_proposal_text,
        activate_child_artifact_type=activate_child_artifact_type,
        activate_child_routing_reason=activate_child_routing_reason,
        spread_routing_mode=spread_routing_mode,
        spread_target_children=spread_target_children,
        spread_completed_children=spread_completed_children,
        spread_compound_artifact=spread_compound_artifact,
        spread_cycle_complete=spread_cycle_complete,
        parallel_pending_children=parallel_pending_children,
        parallel_completed_children=parallel_completed_children,
        parallel_results_by_child=parallel_results_by_child,
        parallel_coherence_conflicts=parallel_coherence_conflicts,
        parallel_cycle_complete=parallel_cycle_complete,
        loop_complete=loop_complete,
        loop_complete_reason=loop_complete_reason,
        artifacts_by_input_name=artifacts,
        live_candidate_material_by_decision_point=live_candidate_material,
        workflow=updated_workflow,
        objective_tree=state.objective_tree,
        updates_bridge_inputs=True,
        preserves_step_history_for_later_ui=True,
        calls_runtime_bridge=False,
        scans_runtime_state=False,
        executes_runtime_step=False,
        calls_live_provider=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=mutates_objective_tree_structure,
        creates_runtime_tasks=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=organic_growth_enabled,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def validate_step_carryforward_state(
    state: Optional[CrankshaftStepCarryforwardState],
) -> list[str]:
    blockers: list[str] = []

    if state is None:
        return ["missing_step_carryforward_state"]

    if state.version != CRANKSHAFT_STEP_CARRYFORWARD_VERSION:
        blockers.append("invalid_step_carryforward_version")

    if state.state_kind != CRANKSHAFT_STEP_CARRYFORWARD_KIND:
        blockers.append("invalid_step_carryforward_kind")

    if state.updates_bridge_inputs is not True:
        blockers.append("step_carryforward_must_update_bridge_inputs")

    if not isinstance(state.live_candidate_material_by_decision_point, dict):
        blockers.append("live_candidate_material_store_must_be_dict")

    v6_5_authorized_organic_growth = (
        "v6_5_organic_growth_created_children" in state.warning_flags
        or "v6_6_organic_growth_created_one_child" in state.warning_flags
    )

    forbidden_true_flags = {
        "calls_runtime_bridge": state.calls_runtime_bridge,
        "scans_runtime_state": state.scans_runtime_state,
        "executes_runtime_step": state.executes_runtime_step,
        "calls_live_provider": state.calls_live_provider,
        "mutates_runtime_topology": state.mutates_runtime_topology,
        "mutates_objective_tree_structure": state.mutates_objective_tree_structure,
        "creates_runtime_tasks": state.creates_runtime_tasks,
        "routes_or_controls_judgment": state.routes_or_controls_judgment,
        "organic_growth_enabled": state.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            if (
                flag_name
                in {
                    "mutates_objective_tree_structure",
                    "organic_growth_enabled",
                }
                and v6_5_authorized_organic_growth
            ):
                continue

            blockers.append(f"step_carryforward_may_not_{flag_name}")

    blockers.extend(state.blocking_flags)

    return blockers