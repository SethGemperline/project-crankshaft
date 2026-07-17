from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Optional, TypeAlias

from crankshaft_agent_output_parser import (
    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS,
    CRANKSHAFT_AGENT_OUTPUT_STEP_ANSWER_SYNTHESIS,
    CRANKSHAFT_AGENT_OUTPUT_STEP_CHILD_PROPOSAL,
    CRANKSHAFT_AGENT_OUTPUT_STEP_LEAF_EXECUTION,
    CRANKSHAFT_AGENT_OUTPUT_STEP_OBJECTIVE_INTERPRETATION,
    CrankshaftParsedAgentOutput,
    parse_agent_output,
    validate_parsed_agent_output,
)
from crankshaft_agent_prompt_builder import (
    CrankshaftPromptBuildResult,
    build_answer_synthesis_prompt,
    build_child_proposal_prompt,
    build_compound_artifact_prompt,
    build_coherence_review_prompt,
    build_leaf_execution_prompt,
    build_objective_interpretation_prompt,
    validate_crankshaft_prompt_build_result,
)
from crankshaft_core_facts import (
    detect_prompt_truncation,
)
from crankshaft_ollama_config import CrankshaftOllamaConfig, make_default_ollama_config
from crankshaft_provider_bridge import (
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS,
    CrankshaftProviderBridgeResult,
    ProviderGenerateTransport,
    ProviderModelCheckTransport,
    call_provider_bridge,
    validate_provider_bridge_result,
)
from objective_agent_runtime_executor import (
    ObjectiveAgentRuntimeStepHandler,
    ObjectiveAgentRuntimeStepHandlerResult,
    make_runtime_step_handler_result,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COHERENCE_REVIEW,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPOUND_ARTIFACT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COHERENCE_REVIEW,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COMPOUND_ARTIFACT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
)


# ============================================================
# PROJECT CRANKSHAFT V5.45.3
# LIVE AGENT HANDLER — LEAF EXECUTION
# ============================================================
#
# Purpose:
# - Provide the first live ObjectiveAgent runtime handler.
# - Wire execute_leaf through:
#       prompt builder -> provider bridge -> output parser -> handler result
# - Fall back to the existing stub handler when live provider is disabled.
#
# Boundary:
# - Leaf execution decision point only.
# - No parent objective interpretation.
# - No child proposal.
# - No answer synthesis.
# - No ObjectiveTree structural mutation.
# - No RuntimeTopology mutation.
# - No RuntimeTask creation.
# - No AJ integration.
# - No organic growth.
# - No trusted-state mutation outside the existing handler result envelope.


CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION = "v5_45_4_live_agent_handler"

CRANKSHAFT_LIVE_LEAF_EXECUTION_HANDLER_ID = "v5_45_3_live_execute_leaf_handler"
CRANKSHAFT_LIVE_LEAF_EXECUTION_RESULT_REF = "live_leaf_execution_result"
CRANKSHAFT_LIVE_LEAF_EXECUTION_BLOCKED_REF = "live_leaf_execution_blocked"

CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_HANDLER_ID = (
    "v5_45_4_live_objective_interpretation_handler"
)
CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_RESULT_REF = (
    "live_objective_interpretation_result"
)
CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_BLOCKED_REF = (
    "live_objective_interpretation_blocked"
)
CRANKSHAFT_LIVE_CHILD_PROPOSAL_HANDLER_ID = (
    "v5_45_5_live_child_proposal_handler"
)
CRANKSHAFT_LIVE_CHILD_PROPOSAL_RESULT_REF = "live_child_proposal_result"
CRANKSHAFT_LIVE_CHILD_PROPOSAL_BLOCKED_REF = "live_child_proposal_blocked"
CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID = (
    "v5_45_6_live_answer_synthesis_handler"
)
CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_RESULT_REF = "live_answer_synthesis_result"
CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF = "live_answer_synthesis_blocked"

CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_HANDLER_ID = (
    "v5_68_live_compound_artifact_handler"
)
CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_RESULT_REF = "live_compound_artifact_result"
CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_BLOCKED_REF = "live_compound_artifact_blocked"

CRANKSHAFT_CONSUME_COMPOUND_ARTIFACT_HANDLER_ID = (
    "v5_68_consume_compound_artifact_handler"
)
CRANKSHAFT_CONSUME_COMPOUND_ARTIFACT_RESULT_REF = (
    "compound_artifact_consumption_result"
)
CRANKSHAFT_CONSUME_COMPOUND_ARTIFACT_BLOCKED_REF = (
    "compound_artifact_consumption_blocked"
)

CRANKSHAFT_LIVE_COHERENCE_REVIEW_HANDLER_ID = (
    "v5_71_live_coherence_review_handler"
)
CRANKSHAFT_LIVE_COHERENCE_REVIEW_RESULT_REF = "live_coherence_review_result"
CRANKSHAFT_LIVE_COHERENCE_REVIEW_BLOCKED_REF = "live_coherence_review_blocked"

CRANKSHAFT_CONSUME_COHERENCE_REVIEW_HANDLER_ID = (
    "v5_71_consume_coherence_review_handler"
)
CRANKSHAFT_CONSUME_COHERENCE_REVIEW_RESULT_REF = (
    "coherence_review_consumption_result"
)
CRANKSHAFT_CONSUME_COHERENCE_REVIEW_BLOCKED_REF = (
    "coherence_review_consumption_blocked"
)

LiveFallbackHandler: TypeAlias = Callable[[Any], ObjectiveAgentRuntimeStepHandlerResult]
RetrievalPacketBuilder: TypeAlias = Callable[[Any], dict[str, Any]]
SynthesisPacketBuilder: TypeAlias = Callable[[Any, Any], dict[str, Any]]
CanonFactOriginWriter: TypeAlias = Callable[..., Any]
CanonFactCandidatePacketBuilder: TypeAlias = Callable[
    [Any, Any],
    Any,
]
CanonFactReconciliationWriter: TypeAlias = Callable[
    ...,
    Any,
]


@dataclass(frozen=True)
class CrankshaftLiveLeafExecutionHandlerReport:
    version: str
    report_kind: str
    built: bool

    handler_id: str
    step_type: str

    live_provider_enabled: bool
    fallback_handler_present: bool
    generate_transport_injected: bool
    model_check_transport_injected: bool

    handler_callable: bool = True
    uses_prompt_builder: bool = True
    uses_provider_bridge: bool = True
    uses_output_parser: bool = True
    falls_back_to_stub_when_disabled: bool = True

    # V5.45.3 intended behavior.
    leaf_execution_only: bool = True
    parent_interpretation_deferred: bool = True
    child_proposal_deferred: bool = True
    answer_synthesis_deferred: bool = True

    # Protected boundaries.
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

@dataclass(frozen=True)
class CrankshaftLiveObjectiveInterpretationHandlerReport:
    version: str
    report_kind: str
    built: bool

    handler_id: str
    step_type: str

    live_provider_enabled: bool
    fallback_handler_present: bool
    generate_transport_injected: bool
    model_check_transport_injected: bool

    handler_callable: bool = True
    uses_prompt_builder: bool = True
    uses_provider_bridge: bool = True
    uses_output_parser: bool = True
    falls_back_to_stub_when_disabled: bool = True

    # V5.45.4 intended behavior.
    objective_interpretation_only: bool = True
    leaf_execution_already_available: bool = True
    child_proposal_deferred: bool = True
    answer_synthesis_deferred: bool = True
    no_new_backbone_stage: bool = True

    # Protected boundaries.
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
    
@dataclass(frozen=True)
class CrankshaftLiveChildProposalHandlerReport:
    version: str
    report_kind: str
    built: bool

    handler_id: str
    step_type: str

    live_provider_enabled: bool
    fallback_handler_present: bool
    generate_transport_injected: bool
    model_check_transport_injected: bool

    handler_callable: bool = True
    uses_prompt_builder: bool = True
    uses_provider_bridge: bool = True
    uses_output_parser: bool = True
    falls_back_to_stub_when_disabled: bool = True

    # V5.45.5 intended behavior.
    child_proposal_only: bool = True
    requires_objective_interpretation_candidate: bool = True
    leaf_execution_already_available: bool = True
    objective_interpretation_already_available: bool = True
    answer_synthesis_deferred: bool = True
    no_new_backbone_stage: bool = True

    # Protected boundaries.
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

@dataclass(frozen=True)
class CrankshaftLiveAnswerSynthesisHandlerReport:
    version: str
    report_kind: str
    built: bool

    handler_id: str
    step_type: str

    live_provider_enabled: bool
    fallback_handler_present: bool
    generate_transport_injected: bool
    model_check_transport_injected: bool

    handler_callable: bool = True
    uses_prompt_builder: bool = True
    uses_provider_bridge: bool = True
    uses_output_parser: bool = True
    falls_back_to_stub_when_disabled: bool = True

    # V5.45.6 intended behavior.
    answer_synthesis_only: bool = True
    requires_objective_interpretation_candidate: bool = True
    requires_child_or_leaf_results: bool = True
    leaf_execution_already_available: bool = True
    objective_interpretation_already_available: bool = True
    child_proposal_already_available: bool = True
    no_new_backbone_stage: bool = True

    # Protected boundaries.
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

@dataclass(frozen=True)
class _LivePromptNode:
    objective_node_id: str
    label: str
    description: str = ""
    parent_objective_node_id: str = ""
    depth: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _object_to_dict(value: Any) -> Any:
    if value is None:
        return None

    if hasattr(value, "to_dict"):
        return value.to_dict()

    if hasattr(value, "__dict__"):
        return dict(value.__dict__)

    return value


def _first_ref(refs: Any) -> Any:
    try:
        values = list(refs or [])
    except TypeError:
        return None

    return values[0] if values else None


def _ref_text(ref: Any, attr_name: str, fallback: str = "") -> str:
    if ref is None:
        return fallback

    value = _clean_text(getattr(ref, attr_name, ""))

    if value:
        return value

    if isinstance(ref, dict):
        return _clean_text(ref.get(attr_name, fallback))

    return fallback


def _ref_metadata_text(ref: Any, key: str, fallback: str = "") -> str:
    if ref is None:
        return fallback

    metadata = getattr(ref, "metadata", {}) or {}

    if isinstance(ref, dict):
        metadata = ref.get("metadata", {}) or {}

    if not isinstance(metadata, dict):
        return fallback

    return _clean_text(metadata.get(key, fallback))


def _step_metadata_text(step: Any, key: str, fallback: str = "") -> str:
    metadata = getattr(step, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        return fallback

    return _clean_text(metadata.get(key, fallback))


def _step_metadata_bool(step: Any, key: str, fallback: bool = False) -> bool:
    metadata = getattr(step, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        return bool(fallback)

    value = metadata.get(key, fallback)

    if isinstance(value, bool):
        return value

    if isinstance(value, str):
        cleaned = value.strip().lower()

        if cleaned in {"true", "1", "yes", "y", "on"}:
            return True

        if cleaned in {"false", "0", "no", "n", "off", ""}:
            return False

    return bool(value)


def _step_metadata_list(step: Any, key: str) -> list[Any]:
    metadata = getattr(step, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        return []

    value = metadata.get(key)

    if isinstance(value, list):
        return list(value)

    return []


def _step_metadata_dict(step: Any, key: str) -> dict[str, Any]:
    metadata = getattr(step, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        return {}

    value = metadata.get(key)

    if isinstance(value, dict):
        return dict(value)

    return {}

def _extract_prefixed_line_text(raw_text: str, prefix: str) -> str:
    """
    Extract a single prefixed line from provider text.

    Handles normal plain-text responses and Ollama-style JSON strings whose
    useful model output is stored under "response".
    """
    cleaned_text = _clean_text(raw_text)

    if not cleaned_text:
        return ""

    stripped = cleaned_text.strip()

    if stripped.startswith("{") and '"response"' in stripped:
        import json as _json

        try:
            parsed = _json.loads(stripped)
            inner = _clean_text(parsed.get("response", ""))

            if inner:
                cleaned_text = inner
        except Exception:
            pass

    expected_prefix = prefix.upper()

    for line in cleaned_text.splitlines():
        stripped_line = line.strip()

        if stripped_line.upper().startswith(expected_prefix):
            return _clean_text(stripped_line[len(prefix):])

    return ""

def _provider_bridge_text(bridge_result: Any) -> str:
    for candidate in [
        bridge_result,
        getattr(bridge_result, "provider_result", None),
    ]:
        if candidate is None:
            continue

        for field_name in [
            "response_text",
            "raw_output",
            "raw_text",
            "text",
            "output",
            "result",
        ]:
            text = _clean_text(getattr(candidate, field_name, ""))

            if text:
                return text

        if isinstance(candidate, dict):
            for field_name in [
                "response_text",
                "raw_output",
                "raw_text",
                "text",
                "output",
                "result",
            ]:
                text = _clean_text(candidate.get(field_name, ""))

                if text:
                    return text

    return ""

def _infer_leaf_node_from_step(step: Any) -> _LivePromptNode:
    target_ref = _first_ref(getattr(step, "target_refs", []))
    source_ref = _first_ref(getattr(step, "source_refs", []))

    node_id = (
        _ref_text(target_ref, "ref_id")
        or _step_metadata_text(step, "leaf_node_id")
        or _ref_text(source_ref, "ref_id")
        or "live_leaf_node"
    )

    label = (
        _ref_text(target_ref, "label")
        or _step_metadata_text(step, "leaf_node_label")
        or _step_metadata_text(step, "target_node_label")
        or _clean_text(getattr(step, "title", ""))
        or "Live Leaf Task"
    )

    description = (
        _ref_metadata_text(target_ref, "description")
        or _step_metadata_text(step, "leaf_node_description")
        or _clean_text(getattr(step, "rationale", ""))
    )

    parent_node_id = (
        _step_metadata_text(step, "parent_node_id")
        or _ref_metadata_text(target_ref, "parent_node_id")
        or _ref_text(source_ref, "ref_id")
    )
    parent_node_label = (
        _step_metadata_text(step, "parent_node_label")
        or _ref_metadata_text(target_ref, "parent_node_label")
        or _ref_metadata_text(source_ref, "parent_node_label")
    )

    return _LivePromptNode(
        objective_node_id=node_id,
        label=label,
        description=description,
        parent_objective_node_id=parent_node_id,
        depth=3,
        metadata={
            "created_by": CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
            "derived_from_runtime_step": True,
            "parent_node_id": parent_node_id,
            "parent_node_label": parent_node_label,
            "v7_6_parent_label_available_for_retrieval": bool(
                parent_node_label
            ),
        },
    )


def _infer_parent_node_from_step(step: Any) -> Optional[_LivePromptNode]:
    workflow_ref = _first_ref(getattr(step, "workflow_refs", []))
    source_ref = _first_ref(getattr(step, "source_refs", []))

    parent_node_id = (
        _step_metadata_text(step, "parent_node_id")
        or _ref_text(source_ref, "ref_id")
        or _ref_text(workflow_ref, "ref_id")
    )

    parent_label = (
        _step_metadata_text(step, "parent_node_label")
        or _ref_text(source_ref, "label")
        or _ref_text(workflow_ref, "label")
    )

    if not parent_node_id and not parent_label:
        return None

    return _LivePromptNode(
        objective_node_id=parent_node_id or "live_leaf_parent_node",
        label=parent_label or parent_node_id or "Parent Objective",
        description=_step_metadata_text(step, "parent_node_description"),
        depth=2,
        metadata={
            "created_by": CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
            "derived_from_runtime_step": True,
        },
    )


def _infer_leaf_task_description_from_step(step: Any) -> str:
    source_ref = _first_ref(getattr(step, "source_refs", []))
    target_ref = _first_ref(getattr(step, "target_refs", []))

    return (
        _step_metadata_text(step, "task_description")
        or _step_metadata_text(step, "leaf_task_description")
        or _ref_metadata_text(source_ref, "task_description")
        or _ref_metadata_text(target_ref, "task_description")
        or _ref_text(source_ref, "label")
        or _clean_text(getattr(step, "title", ""))
        or _clean_text(getattr(step, "rationale", ""))
        or "Complete the leaf task described by this runtime step."
    )


def _infer_parent_context_from_step(step: Any) -> str:
    return (
        _step_metadata_text(step, "parent_context")
        or _step_metadata_text(step, "route_question_text")
        or _step_metadata_text(step, "parent_question_text")
        or _step_metadata_text(step, "context")
        or _clean_text(getattr(step, "rationale", ""))
        or "Runtime execute_leaf step context."
    )

def _infer_objective_node_from_route_step(step: Any) -> _LivePromptNode:
    target_ref = _first_ref(getattr(step, "target_refs", []))
    source_ref = _first_ref(getattr(step, "source_refs", []))
    workflow_ref = _first_ref(getattr(step, "workflow_refs", []))

    node_id = (
        _ref_text(target_ref, "ref_id")
        or _step_metadata_text(step, "node_id")
        or _step_metadata_text(step, "objective_node_id")
        or _ref_text(source_ref, "ref_id")
        or _ref_text(workflow_ref, "ref_id")
        or "live_objective_node"
    )

    label = (
        _ref_text(target_ref, "label")
        or _step_metadata_text(step, "node_label")
        or _step_metadata_text(step, "objective_node_label")
        or _ref_text(source_ref, "label")
        or _ref_text(workflow_ref, "label")
        or _clean_text(getattr(step, "title", ""))
        or "Live Objective"
    )

    description = (
        _ref_metadata_text(target_ref, "description")
        or _step_metadata_text(step, "objective_node_description")
        or _step_metadata_text(step, "node_description")
        or _clean_text(getattr(step, "rationale", ""))
    )

    parent_node_id = (
        _step_metadata_text(step, "parent_node_id")
        or _ref_metadata_text(target_ref, "parent_node_id")
        or _ref_metadata_text(source_ref, "parent_node_id")
    )

    depth_text = (
        _step_metadata_text(step, "node_depth")
        or _ref_metadata_text(target_ref, "depth")
        or "1"
    )

    try:
        depth = int(depth_text)
    except (TypeError, ValueError):
        depth = 1

    return _LivePromptNode(
        objective_node_id=node_id,
        label=label,
        description=description,
        parent_objective_node_id=parent_node_id,
        depth=depth,
        metadata={
            "created_by": CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
            "derived_from_route_child_question_step": True,
        },
    )


def _infer_parent_node_from_route_step(step: Any) -> Optional[_LivePromptNode]:
    source_ref = _first_ref(getattr(step, "source_refs", []))
    workflow_ref = _first_ref(getattr(step, "workflow_refs", []))

    parent_node_id = (
        _step_metadata_text(step, "parent_node_id")
        or _ref_text(source_ref, "ref_id")
        or _ref_text(workflow_ref, "ref_id")
    )

    parent_label = (
        _step_metadata_text(step, "parent_node_label")
        or _ref_text(source_ref, "label")
        or _ref_text(workflow_ref, "label")
    )

    if not parent_node_id and not parent_label:
        return None

    return _LivePromptNode(
        objective_node_id=parent_node_id or "live_objective_parent_node",
        label=parent_label or parent_node_id or "Parent Objective",
        description=_step_metadata_text(step, "parent_node_description"),
        depth=0,
        metadata={
            "created_by": CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
            "derived_from_route_child_question_step": True,
        },
    )

def _resolve_parent_node_from_route_step_tree(
    *,
    step: Any,
    objective_node: Any,
    fallback_parent_node: Any = None,
) -> Any:
    metadata = getattr(step, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        metadata = {}

    tree = (
        getattr(step, "tree", None)
        or getattr(step, "objective_tree", None)
        or metadata.get("tree")
        or metadata.get("objective_tree")
    )

    parent_node_id = _clean_text(
        getattr(objective_node, "parent_objective_node_id", "")
    )

    if tree is None or not parent_node_id:
        return fallback_parent_node

    nodes_by_id = getattr(tree, "nodes_by_id", {}) or {}

    if not isinstance(nodes_by_id, dict):
        return fallback_parent_node

    return nodes_by_id.get(parent_node_id) or fallback_parent_node

def _resolve_sibling_nodes_from_route_step_tree(
    *,
    step: Any,
    objective_node: Any,
    parent_node: Any = None,
) -> list[Any]:
    metadata = getattr(step, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        metadata = {}

    objective_tree = (
        getattr(step, "tree", None)
        or getattr(step, "objective_tree", None)
        or metadata.get("tree")
        or metadata.get("objective_tree")
    )

    if objective_tree is None or parent_node is None:
        return []

    parent_child_ids = list(
        getattr(parent_node, "child_objective_node_ids", []) or []
    )
    nodes_by_id = getattr(objective_tree, "nodes_by_id", {}) or {}

    if not isinstance(nodes_by_id, dict):
        return []

    current_node_id = _clean_text(
        getattr(objective_node, "objective_node_id", "")
    )
    sibling_nodes: list[Any] = []

    for sibling_id in parent_child_ids:
        if sibling_id == current_node_id:
            continue

        sibling_node = nodes_by_id.get(sibling_id)

        if sibling_node is not None:
            sibling_nodes.append(sibling_node)

    return sibling_nodes

def _infer_objective_parent_context_from_step(step: Any) -> str:
    return (
        _step_metadata_text(step, "parent_context")
        or _step_metadata_text(step, "context")
        or _clean_text(getattr(step, "rationale", ""))
        or "Runtime route_child_question step context."
    )

def _resolve_objective_interpretation_node_from_step_metadata(
    *,
    step: Any,
    fallback_node: Any,
) -> Any:
    metadata_node_id = (
        _step_metadata_text(step, "node_id")
        or _step_metadata_text(step, "objective_node_id")
        or _clean_text(getattr(fallback_node, "objective_node_id", ""))
        or "live_objective_node"
    )
    metadata_label = (
        _step_metadata_text(step, "node_label")
        or _step_metadata_text(step, "objective_node_label")
        or _clean_text(getattr(fallback_node, "label", ""))
        or metadata_node_id
    )
    metadata_description = (
        _step_metadata_text(step, "objective_node_description")
        or _step_metadata_text(step, "node_description")
        or _clean_text(getattr(fallback_node, "description", ""))
    )
    metadata_parent_node_id = _step_metadata_text(step, "parent_node_id")

    try:
        metadata_depth = int(
            _step_metadata_text(step, "node_depth")
            or _clean_text(getattr(fallback_node, "depth", 0))
            or 0
        )
    except (TypeError, ValueError):
        metadata_depth = 0

    fallback_metadata = getattr(fallback_node, "metadata", {}) or {}

    if not isinstance(fallback_metadata, dict):
        fallback_metadata = {}

    return _LivePromptNode(
        objective_node_id=metadata_node_id,
        label=metadata_label,
        description=metadata_description,
        parent_objective_node_id=metadata_parent_node_id,
        depth=metadata_depth,
        metadata={
            **fallback_metadata,
            "v6_15_3_objective_interpretation_node_from_step_metadata": True,
        },
    )

def _infer_objective_interpretation_parent_context_from_step(
    step: Any,
    *,
    objective_node: Any = None,
) -> str:
    explicit_context = (
        _step_metadata_text(step, "objective_interpretation_parent_context")
        or _step_metadata_text(step, "objective_interpretation_context")
        or _step_metadata_text(step, "objective_awareness_context")
    )

    if explicit_context:
        return explicit_context

    objective_description = (
        _step_metadata_text(step, "objective_node_description")
        or _step_metadata_text(step, "node_description")
        or _clean_text(getattr(objective_node, "description", ""))
    )

    objective_label = (
        _step_metadata_text(step, "node_label")
        or _step_metadata_text(step, "objective_node_label")
        or _clean_text(getattr(objective_node, "label", ""))
        or "the current objective"
    )

    objective_text = objective_description or objective_label

    return f"Address the objective: {objective_text}."

def _infer_objective_interpretation_from_step(step: Any) -> str:
    metadata = getattr(step, "metadata", {}) or {}

    if isinstance(metadata, dict):
        live_metadata = metadata.get("live_objective_interpretation") or {}
        if isinstance(live_metadata, dict):
            interpretation = _clean_text(
                live_metadata.get("objective_interpretation")
                or live_metadata.get("parsed_text")
                or live_metadata.get("result_summary")
            )
            if interpretation:
                return interpretation

    return (
        _step_metadata_text(step, "objective_interpretation")
        or _step_metadata_text(step, "interpretation")
        or _step_metadata_text(step, "live_objective_interpretation")
    )


def _infer_child_nodes_from_route_step(step: Any) -> list[_LivePromptNode]:
    child_nodes: list[_LivePromptNode] = []

    raw_child_nodes = getattr(step, "child_nodes", None)
    if raw_child_nodes is None:
        metadata = getattr(step, "metadata", {}) or {}
        if isinstance(metadata, dict):
            raw_child_nodes = metadata.get("child_nodes")

    if raw_child_nodes:
        for index, child in enumerate(list(raw_child_nodes), start=1):
            if isinstance(child, dict):
                child_nodes.append(
                    _LivePromptNode(
                        objective_node_id=_clean_text(
                            child.get("objective_node_id")
                            or child.get("node_id")
                            or child.get("id")
                            or f"child_node_{index}"
                        ),
                        label=_clean_text(
                            child.get("label")
                            or child.get("node_label")
                            or f"Child Node {index}"
                        ),
                        description=_clean_text(child.get("description")),
                        parent_objective_node_id=_clean_text(
                            child.get("parent_objective_node_id")
                            or child.get("parent_node_id")
                        ),
                        depth=2,
                        metadata={
                            "created_by": CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
                            "derived_from_route_step_child_nodes": True,
                        },
                    )
                )
            else:
                child_nodes.append(
                    _LivePromptNode(
                        objective_node_id=_clean_text(
                            getattr(child, "objective_node_id", "")
                        )
                        or _clean_text(getattr(child, "node_id", ""))
                        or f"child_node_{index}",
                        label=_clean_text(getattr(child, "label", ""))
                        or _clean_text(getattr(child, "node_label", ""))
                        or f"Child Node {index}",
                        description=_clean_text(getattr(child, "description", "")),
                        parent_objective_node_id=_clean_text(
                            getattr(child, "parent_objective_node_id", "")
                        ),
                        depth=2,
                        metadata={
                            "created_by": CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
                            "derived_from_route_step_child_nodes": True,
                        },
                    )
                )

    if child_nodes:
        return child_nodes

    if (
        _step_metadata_bool(step, "organic_growth_enabled")
        or _step_metadata_bool(step, "v6_5_source_node_organic_growth_enabled")
    ):
        return []

    target_ref = _first_ref(getattr(step, "target_refs", []))

    label = (
        _ref_metadata_text(target_ref, "first_child_label")
        or _step_metadata_text(step, "first_child_label")
        or _ref_text(target_ref, "label")
        or "First Child Objective"
    )

    node_id = (
        _ref_metadata_text(target_ref, "first_child_node_id")
        or _step_metadata_text(step, "first_child_node_id")
        or "first_child_objective"
    )

    description = (
        _ref_metadata_text(target_ref, "first_child_description")
        or _step_metadata_text(step, "first_child_description")
    )

    return [
        _LivePromptNode(
            objective_node_id=node_id,
            label=label,
            description=description,
            parent_objective_node_id=_step_metadata_text(step, "node_id"),
            depth=2,
            metadata={
                "created_by": CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
                "fallback_first_child_from_route_step": True,
            },
        )
    ]

def _infer_child_results_from_answer_step(step: Any) -> list[dict[str, str]]:
    metadata = getattr(step, "metadata", {}) or {}
    child_results: list[dict[str, str]] = []

    raw_results = None

    if isinstance(metadata, dict):
        raw_results = (
            metadata.get("child_results")
            or metadata.get("leaf_results")
            or metadata.get("child_leaf_results")
            or metadata.get("answer_synthesis_child_results")
        )

    if raw_results:
        for index, result in enumerate(list(raw_results), start=1):
            if isinstance(result, dict):
                label = _clean_text(
                    result.get("node_label")
                    or result.get("label")
                    or result.get("source_node_label")
                    or result.get("child_label")
                    or f"Child result {index}"
                )
                text = _clean_text(
                    result.get("summary")
                    or result.get("text")
                    or result.get("output")
                    or result.get("result")
                    or result.get("result_summary")
                )
            else:
                label = (
                    _clean_text(getattr(result, "node_label", ""))
                    or _clean_text(getattr(result, "label", ""))
                    or f"Child result {index}"
                )
                text = (
                    _clean_text(getattr(result, "summary", ""))
                    or _clean_text(getattr(result, "result_summary", ""))
                    or _clean_text(result)
                )

            if text:
                child_results.append(
                    {
                        "node_label": label or f"Child result {index}",
                        "summary": text,
                    }
                )

    if not child_results:
        leaf_text = _step_metadata_text(step, "parsed_leaf_output")
        leaf_label = (
            _step_metadata_text(step, "node_label")
            or _step_metadata_text(step, "leaf_node_label")
            or "Leaf result"
        )

        if leaf_text:
            child_results.append(
                {
                    "node_label": leaf_label,
                    "summary": leaf_text,
                }
            )

    return child_results

def _infer_child_nodes_from_answer_step(step: Any) -> list[_LivePromptNode]:
    """
    V5.74: Strictly extract child nodes for answer synthesis coverage.

    Unlike _infer_child_nodes_from_route_step, this helper does not fabricate
    a fallback child node. If the answer_uphill step does not carry real
    child-node data, return an empty list so root coverage injection skips
    gracefully.
    """
    child_nodes: list[_LivePromptNode] = []

    raw_child_nodes = getattr(step, "child_nodes", None)

    if raw_child_nodes is None:
        metadata = getattr(step, "metadata", {}) or {}

        if isinstance(metadata, dict):
            raw_child_nodes = metadata.get("child_nodes")

    if not raw_child_nodes:
        return []

    for index, child in enumerate(list(raw_child_nodes), start=1):
        if isinstance(child, dict):
            child_nodes.append(
                _LivePromptNode(
                    objective_node_id=_clean_text(
                        child.get("objective_node_id")
                        or child.get("node_id")
                        or child.get("id")
                        or f"child_node_{index}"
                    ),
                    label=_clean_text(
                        child.get("label")
                        or child.get("node_label")
                        or f"Child Node {index}"
                    ),
                    description=_clean_text(child.get("description")),
                    parent_objective_node_id=_clean_text(
                        child.get("parent_objective_node_id")
                        or child.get("parent_node_id")
                    ),
                    depth=2,
                    metadata={
                        "created_by": CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
                        "derived_from_answer_step_child_nodes": True,
                    },
                )
            )
        else:
            child_nodes.append(
                _LivePromptNode(
                    objective_node_id=_clean_text(
                        getattr(child, "objective_node_id", "")
                    )
                    or _clean_text(getattr(child, "node_id", ""))
                    or f"child_node_{index}",
                    label=_clean_text(getattr(child, "label", ""))
                    or _clean_text(getattr(child, "node_label", ""))
                    or f"Child Node {index}",
                    description=_clean_text(getattr(child, "description", "")),
                    parent_objective_node_id=_clean_text(
                        getattr(child, "parent_objective_node_id", "")
                    ),
                    depth=2,
                    metadata={
                        "created_by": CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
                        "derived_from_answer_step_child_nodes": True,
                    },
                )
            )

    return child_nodes

def _metadata_payload(
    *,
    prompt_result: Optional[CrankshaftPromptBuildResult] = None,
    provider_bridge_result: Optional[CrankshaftProviderBridgeResult] = None,
    parsed_output: Optional[CrankshaftParsedAgentOutput] = None,
    extra: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    payload = {
        "created_by": CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
        "v5_45_decision_point": "leaf_execution",
        "parent_interpretation_deferred": True,
        "child_proposal_deferred": True,
        "answer_synthesis_deferred": True,
        "objective_tree_structure_mutated": False,
        "runtime_topology_mutated": False,
        "runtime_tasks_created": False,
        "organic_growth_enabled": False,
    }

    if prompt_result is not None:
        payload["prompt_build_result"] = _object_to_dict(prompt_result)
        payload["prompt_record"] = _object_to_dict(prompt_result.prompt_record)

    if provider_bridge_result is not None:
        payload["provider_bridge_result"] = _object_to_dict(provider_bridge_result)
        payload["provider_result"] = _object_to_dict(
            getattr(provider_bridge_result, "provider_result", None)
        )

    if parsed_output is not None:
        payload["parsed_output"] = _object_to_dict(parsed_output)

    payload.update(dict(extra or {}))
    return payload


def _blocked_handler_result(
    *,
    reason: str,
    blocking_flags: list[str],
    prompt_result: Optional[CrankshaftPromptBuildResult] = None,
    provider_bridge_result: Optional[CrankshaftProviderBridgeResult] = None,
    parsed_output: Optional[CrankshaftParsedAgentOutput] = None,
    called_live_provider: bool = False,
    warning_flags: Optional[list[str]] = None,
    extra_metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentRuntimeStepHandlerResult:
    return make_runtime_step_handler_result(
        handler_id=CRANKSHAFT_LIVE_LEAF_EXECUTION_HANDLER_ID,
        succeeded=False,
        result_ref=CRANKSHAFT_LIVE_LEAF_EXECUTION_BLOCKED_REF,
        result_summary=reason,
        mutated_leaf_registry=False,
        called_live_provider=called_live_provider,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
        metadata=_metadata_payload(
            prompt_result=prompt_result,
            provider_bridge_result=provider_bridge_result,
            parsed_output=parsed_output,
            extra={
                "blocked_reason": reason,
                **dict(extra_metadata or {}),
            },
        ),
    )


def make_live_leaf_execution_handler(
    *,
    config: Optional[CrankshaftOllamaConfig] = None,
    fallback_handler: Optional[LiveFallbackHandler] = None,
    transport: Optional[ProviderGenerateTransport] = None,
    model_check_transport: Optional[ProviderModelCheckTransport] = None,
    retrieval_packet_builder: Optional[RetrievalPacketBuilder] = None,
    canon_fact_origin_writer: Optional[
        CanonFactOriginWriter
    ] = None,
) -> ObjectiveAgentRuntimeStepHandler:
    """
    Build an executor-compatible execute_leaf handler.

    If config.enabled is false, this delegates to fallback_handler when present.
    That preserves the V5.40 deterministic stub path as the default behavior.
    """

    active_config = config or make_default_ollama_config()

    def handler(step: Any) -> ObjectiveAgentRuntimeStepHandlerResult:
        if _clean_text(getattr(step, "step_type", "")) != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF:
            return _blocked_handler_result(
                reason="Live leaf handler received a non-execute_leaf step.",
                blocking_flags=["live_leaf_handler_wrong_step_type"],
                called_live_provider=False,
            )

        if not active_config.enabled:
            if fallback_handler is not None:
                fallback_result = fallback_handler(step)

                metadata = dict(getattr(fallback_result, "metadata", {}) or {})
                metadata["v5_45_3_live_handler_delegated_to_stub"] = True
                metadata["live_provider_enabled"] = False

                return make_runtime_step_handler_result(
                    handler_id=getattr(
                        fallback_result,
                        "handler_id",
                        "v5_45_3_fallback_stub_handler",
                    ),
                    succeeded=bool(getattr(fallback_result, "succeeded", False)),
                    result_ref=_clean_text(getattr(fallback_result, "result_ref", "")),
                    result_summary=_clean_text(
                        getattr(fallback_result, "result_summary", "")
                    ),
                    mutated_agent_registry=bool(
                        getattr(fallback_result, "mutated_agent_registry", False)
                    ),
                    mutated_leaf_registry=bool(
                        getattr(fallback_result, "mutated_leaf_registry", False)
                    ),
                    mutated_workflow=bool(
                        getattr(fallback_result, "mutated_workflow", False)
                    ),
                    mutated_node_metadata=bool(
                        getattr(fallback_result, "mutated_node_metadata", False)
                    ),
                    created_runtime_tasks=False,
                    mutated_runtime_topology=False,
                    mutated_objective_tree_structure=False,
                    started_recursive_execution=False,
                    called_live_provider=False,
                    routed_or_controlled_judgment=False,
                    warning_flags=list(getattr(fallback_result, "warning_flags", []) or []),
                    blocking_flags=list(getattr(fallback_result, "blocking_flags", []) or []),
                    metadata=metadata,
                )

            return _blocked_handler_result(
                reason="Live provider disabled and no fallback handler was supplied.",
                blocking_flags=["live_provider_disabled_no_fallback_handler"],
                called_live_provider=False,
            )

        leaf_node = _infer_leaf_node_from_step(step)
        parent_node = _infer_parent_node_from_step(step)
        task_description = _infer_leaf_task_description_from_step(step)
        parent_context = (
            _infer_parent_context_from_step(step)
            or _step_metadata_text(step, "route_question_text")
            or _step_metadata_text(step, "parent_question_text")
        )
        artifact_type = _step_metadata_text(step, "artifact_type")
        retrieval_packet: Optional[dict[str, Any]] = None

        if retrieval_packet_builder is not None:
            try:
                retrieval_packet = retrieval_packet_builder(leaf_node)
            except Exception as exc:
                retrieval_packet = {
                    "v7_5_retrieval_packet": True,
                    "query_node_key": getattr(leaf_node, "objective_node_id", ""),
                    "query_text": getattr(leaf_node, "label", ""),
                    "retrieved_count": 0,
                    "retrieved_commitments": [],
                    "self_match_excluded": False,
                    "failure": True,
                    "failure_message": str(exc),
                    "skipped_reason": "retrieval_packet_builder_exception",
                }

        prompt_result = build_leaf_execution_prompt(
            node=leaf_node,
            parent_node=parent_node,
            task_description=task_description,
            parent_context=parent_context,
            artifact_type=artifact_type,
            retrieval_packet=retrieval_packet,
        )
        prompt_blockers = validate_crankshaft_prompt_build_result(prompt_result)

        if prompt_blockers:
            return _blocked_handler_result(
                reason="Live leaf prompt build failed.",
                blocking_flags=[f"prompt:{flag}" for flag in prompt_blockers],
                prompt_result=prompt_result,
                called_live_provider=False,
                warning_flags=list(prompt_result.warning_flags),
            )

        bridge_result = call_provider_bridge(
            prompt=prompt_result.prompt_text,
            config=active_config,
            context={
                "v5_45_decision_point": "leaf_execution",
                "step_type": OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
                "step_id": _clean_text(getattr(step, "step_id", "")),
                "node_id": leaf_node.objective_node_id,
                "node_label": leaf_node.label,
                "parent_node_id": getattr(parent_node, "objective_node_id", ""),
                "parent_node_label": getattr(parent_node, "label", ""),
            },
            prompt_ref=f"{_clean_text(getattr(step, 'step_id', 'live_leaf'))}_prompt",
            output_ref=f"{_clean_text(getattr(step, 'step_id', 'live_leaf'))}_output",
            transport=transport,
            model_check_transport=model_check_transport,
        )
        bridge_blockers = validate_provider_bridge_result(bridge_result)

        if bridge_blockers:
            return _blocked_handler_result(
                reason="Provider bridge result failed validation.",
                blocking_flags=[f"bridge_validation:{flag}" for flag in bridge_blockers],
                prompt_result=prompt_result,
                provider_bridge_result=bridge_result,
                called_live_provider=bool(bridge_result.live_provider_used),
                warning_flags=list(bridge_result.warning_flags),
            )

        if bridge_result.status != CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS:
            return _blocked_handler_result(
                reason=f"Provider bridge returned {bridge_result.status}.",
                blocking_flags=[
                    f"provider_bridge_status:{bridge_result.status}",
                    *list(bridge_result.blocking_flags),
                ],
                prompt_result=prompt_result,
                provider_bridge_result=bridge_result,
                called_live_provider=bool(bridge_result.live_provider_used),
                warning_flags=list(bridge_result.warning_flags),
            )

        parsed_output = parse_agent_output(
            provider_result=bridge_result.provider_result,
            step_type=CRANKSHAFT_AGENT_OUTPUT_STEP_LEAF_EXECUTION,
            prompt_text=prompt_result.prompt_text,
        )
        parse_blockers = validate_parsed_agent_output(parsed_output)

        if (
            parse_blockers
            or parsed_output.parse_status
            != CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
            or not parsed_output.safe_for_backbone_candidate
        ):
            return _blocked_handler_result(
                reason=(
                    "Live leaf output parse failed: "
                    f"{parsed_output.parse_status}."
                ),
                blocking_flags=[
                    f"parse:{flag}"
                    for flag in parse_blockers
                ]
                or [
                    f"parse_status:"
                    f"{parsed_output.parse_status}"
                ],
                prompt_result=prompt_result,
                provider_bridge_result=bridge_result,
                parsed_output=parsed_output,
                called_live_provider=bool(
                    bridge_result.live_provider_used
                ),
                warning_flags=list(
                    parsed_output.warning_flags
                ),
            )

        parsed_metadata = dict(
            parsed_output.metadata or {}
        )
        candidate_canon_facts = [
            _clean_text(fact_text)
            for fact_text in list(
                parsed_metadata.get(
                    "v8_13_candidate_canon_facts",
                    [],
                )
                or []
            )
            if _clean_text(fact_text)
        ]
        canon_fact_write_results: list[
            dict[str, Any]
        ] = []

        if candidate_canon_facts:
            if canon_fact_origin_writer is None:
                return _blocked_handler_result(
                    reason=(
                        "Leaf proposed canon facts, but no "
                        "origin writer was supplied."
                    ),
                    blocking_flags=[
                        "v8_13_missing_canon_fact_origin_writer"
                    ],
                    prompt_result=prompt_result,
                    provider_bridge_result=bridge_result,
                    parsed_output=parsed_output,
                    called_live_provider=bool(
                        bridge_result.live_provider_used
                    ),
                    warning_flags=list(
                        parsed_output.warning_flags
                    ),
                    extra_metadata={
                        "v8_13_candidate_canon_facts": list(
                            candidate_canon_facts
                        ),
                        "v8_13_candidate_canon_fact_count": len(
                            candidate_canon_facts
                        ),
                        "v8_13_canon_fact_write_results": [],
                    },
                )

            raw_cycle = (
                dict(retrieval_packet or {}).get(
                    "runtime_cycle_count",
                    0,
                )
                or _step_metadata_text(
                    step,
                    "runtime_cycle_count",
                )
                or _step_metadata_text(
                    step,
                    "cycle",
                )
                or 0
            )

            try:
                canon_cycle = int(raw_cycle)
            except (TypeError, ValueError):
                canon_cycle = 0

            for fact_text in candidate_canon_facts:
                try:
                    write_result = (
                        canon_fact_origin_writer(
                            node_key=(
                                leaf_node.objective_node_id
                            ),
                            fact_text=fact_text,
                            depth=int(
                                getattr(
                                    leaf_node,
                                    "depth",
                                    0,
                                )
                                or 0
                            ),
                            cycle=canon_cycle,
                        )
                    )
                except Exception as exc:
                    return _blocked_handler_result(
                        reason=(
                            "Leaf canon fact origin write "
                            "raised an exception."
                        ),
                        blocking_flags=[
                            "v8_13_canon_fact_origin_write_"
                            f"exception:{exc}"
                        ],
                        prompt_result=prompt_result,
                        provider_bridge_result=bridge_result,
                        parsed_output=parsed_output,
                        called_live_provider=bool(
                            bridge_result.live_provider_used
                        ),
                        warning_flags=list(
                            parsed_output.warning_flags
                        ),
                        extra_metadata={
                            "v8_13_candidate_canon_facts": list(
                                candidate_canon_facts
                            ),
                            "v8_13_candidate_canon_fact_count": len(
                                candidate_canon_facts
                            ),
                            "v8_13_canon_fact_write_results": list(
                                canon_fact_write_results
                            ),
                            "v8_13_canon_fact_write_failed_text": (
                                fact_text
                            ),
                        },
                    )

                write_payload = _object_to_dict(
                    write_result
                )

                if not isinstance(
                    write_payload,
                    dict,
                ):
                    write_payload = {
                        "succeeded": False,
                        "blocking_flags": [
                            "v8_13_invalid_origin_write_result"
                        ],
                    }

                canon_fact_write_results.append(
                    dict(write_payload)
                )

                if not bool(
                    write_payload.get(
                        "succeeded",
                        False,
                    )
                ):
                    write_blockers = [
                        _clean_text(flag)
                        for flag in list(
                            write_payload.get(
                                "blocking_flags",
                                [],
                            )
                            or []
                        )
                        if _clean_text(flag)
                    ]

                    return _blocked_handler_result(
                        reason=(
                            "Leaf canon fact origin write "
                            "failed."
                        ),
                        blocking_flags=(
                            write_blockers
                            or [
                                "v8_13_canon_fact_origin_"
                                "write_failed"
                            ]
                        ),
                        prompt_result=prompt_result,
                        provider_bridge_result=bridge_result,
                        parsed_output=parsed_output,
                        called_live_provider=bool(
                            bridge_result.live_provider_used
                        ),
                        warning_flags=[
                            *list(
                                parsed_output.warning_flags
                            ),
                            *[
                                _clean_text(flag)
                                for flag in list(
                                    write_payload.get(
                                        "warning_flags",
                                        [],
                                    )
                                    or []
                                )
                                if _clean_text(flag)
                            ],
                        ],
                        extra_metadata={
                            "v8_13_candidate_canon_facts": list(
                                candidate_canon_facts
                            ),
                            "v8_13_candidate_canon_fact_count": len(
                                candidate_canon_facts
                            ),
                            "v8_13_canon_fact_write_results": list(
                                canon_fact_write_results
                            ),
                            "v8_13_canon_fact_write_failed_text": (
                                fact_text
                            ),
                        },
                    )

        return make_runtime_step_handler_result(
            handler_id=CRANKSHAFT_LIVE_LEAF_EXECUTION_HANDLER_ID,
            succeeded=True,
            result_ref=CRANKSHAFT_LIVE_LEAF_EXECUTION_RESULT_REF,
            result_summary=parsed_output.parsed_text,
            mutated_leaf_registry=True,
            called_live_provider=bool(bridge_result.live_provider_used),
            created_runtime_tasks=False,
            mutated_runtime_topology=False,
            mutated_objective_tree_structure=False,
            started_recursive_execution=False,
            routed_or_controlled_judgment=False,
            warning_flags=[
                *list(prompt_result.warning_flags),
                *list(bridge_result.warning_flags),
                *list(parsed_output.warning_flags),
            ],
            blocking_flags=[],
            metadata=_metadata_payload(
                prompt_result=prompt_result,
                provider_bridge_result=bridge_result,
                parsed_output=parsed_output,
                extra={
                    "live_leaf_execution_result_ref": CRANKSHAFT_LIVE_LEAF_EXECUTION_RESULT_REF,
                    "parsed_leaf_output": parsed_output.parsed_text,
                    "v6_2_artifact_type_received": bool(artifact_type),
                    "v6_2_artifact_type_value": artifact_type or "",
                    "v7_5_retrieval_packet": dict(retrieval_packet or {}),
                    "v7_5_retrieval_packet_present": bool(retrieval_packet),
                    "v7_5_retrieval_block_included": bool(
                        getattr(
                            prompt_result.prompt_record,
                            "metadata",
                            {},
                        ).get("v7_5_retrieval_block_included", False)
                    ),
                    "v7_5_retrieved_count": int(
                        getattr(
                            prompt_result.prompt_record,
                            "metadata",
                            {},
                        ).get(
                            "v7_5_retrieved_count",
                            0,
                        )
                        or 0
                    ),
                    "v8_13_candidate_canon_facts": list(
                        candidate_canon_facts
                    ),
                    "v8_13_candidate_canon_fact_count": len(
                        candidate_canon_facts
                    ),
                    "v8_13_canon_fact_origin_writer_present": (
                        canon_fact_origin_writer is not None
                    ),
                    "v8_13_canon_fact_write_results": list(
                        canon_fact_write_results
                    ),
                    "v8_13_canon_fact_write_count": len(
                        canon_fact_write_results
                    ),
                    "v8_13_canon_fact_write_succeeded": bool(
                        len(canon_fact_write_results)
                        == len(candidate_canon_facts)
                    ),
                },
            ),
        )

    return handler

def make_live_objective_interpretation_handler(
    *,
    config: Optional[CrankshaftOllamaConfig] = None,
    fallback_handler: Optional[LiveFallbackHandler] = None,
    transport: Optional[ProviderGenerateTransport] = None,
    model_check_transport: Optional[ProviderModelCheckTransport] = None,
) -> ObjectiveAgentRuntimeStepHandler:
    """
    Build an executor-compatible route_child_question pre-step handler.

    If config.enabled is false, this delegates to fallback_handler when present.
    That preserves the V5.40 deterministic route_child_question stub path.
    """

    active_config = config or make_default_ollama_config()

    def handler(step: Any) -> ObjectiveAgentRuntimeStepHandlerResult:
        if _clean_text(getattr(step, "step_type", "")) != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_BLOCKED_REF,
                result_summary=(
                    "Live objective interpretation handler received a "
                    "non-route_child_question step."
                ),
                called_live_provider=False,
                blocking_flags=["live_objective_interpretation_wrong_step_type"],
                metadata=_metadata_payload(
                    extra={
                        "v5_45_decision_point": "objective_interpretation",
                        "blocked_reason": "wrong_step_type",
                    },
                ),
            )

        if not active_config.enabled:
            if fallback_handler is not None:
                fallback_result = fallback_handler(step)

                metadata = dict(getattr(fallback_result, "metadata", {}) or {})
                metadata["v5_45_4_live_handler_delegated_to_stub"] = True
                metadata["live_provider_enabled"] = False
                metadata["objective_interpretation_deferred"] = True

                return make_runtime_step_handler_result(
                    handler_id=getattr(
                        fallback_result,
                        "handler_id",
                        "v5_45_4_fallback_route_child_question_stub_handler",
                    ),
                    succeeded=bool(getattr(fallback_result, "succeeded", False)),
                    result_ref=_clean_text(getattr(fallback_result, "result_ref", "")),
                    result_summary=_clean_text(
                        getattr(fallback_result, "result_summary", "")
                    ),
                    mutated_agent_registry=bool(
                        getattr(fallback_result, "mutated_agent_registry", False)
                    ),
                    mutated_leaf_registry=bool(
                        getattr(fallback_result, "mutated_leaf_registry", False)
                    ),
                    mutated_workflow=bool(
                        getattr(fallback_result, "mutated_workflow", False)
                    ),
                    mutated_node_metadata=bool(
                        getattr(fallback_result, "mutated_node_metadata", False)
                    ),
                    created_runtime_tasks=False,
                    mutated_runtime_topology=False,
                    mutated_objective_tree_structure=False,
                    started_recursive_execution=False,
                    called_live_provider=False,
                    routed_or_controlled_judgment=False,
                    warning_flags=list(getattr(fallback_result, "warning_flags", []) or []),
                    blocking_flags=list(getattr(fallback_result, "blocking_flags", []) or []),
                    metadata=metadata,
                )

            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_BLOCKED_REF,
                result_summary=(
                    "Live provider disabled and no fallback route handler was supplied."
                ),
                called_live_provider=False,
                blocking_flags=["live_provider_disabled_no_fallback_handler"],
                metadata=_metadata_payload(
                    extra={
                        "v5_45_decision_point": "objective_interpretation",
                        "blocked_reason": "live_provider_disabled_no_fallback_handler",
                    },
                ),
            )

        inferred_objective_node = _infer_objective_node_from_route_step(step)
        objective_node = _resolve_objective_interpretation_node_from_step_metadata(
            step=step,
            fallback_node=inferred_objective_node,
        )

        metadata_parent_node_id = _step_metadata_text(step, "parent_node_id")
        metadata_parent_label = _step_metadata_text(step, "parent_node_label")
        fallback_parent_node = None

        if metadata_parent_node_id or metadata_parent_label:
            fallback_parent_node = _LivePromptNode(
                objective_node_id=metadata_parent_node_id or "live_objective_parent_node",
                label=metadata_parent_label or metadata_parent_node_id or "Parent Objective",
                description=_step_metadata_text(step, "parent_node_description"),
                depth=max(int(getattr(objective_node, "depth", 0) or 0) - 1, 0),
                metadata={
                    "created_by": CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
                    "v6_15_3_parent_from_step_metadata": True,
                },
            )

        parent_node = _resolve_parent_node_from_route_step_tree(
            step=step,
            objective_node=objective_node,
            fallback_parent_node=fallback_parent_node,
        )

        objective_node_id = _clean_text(
            getattr(objective_node, "objective_node_id", "")
        )
        parent_node_id = _clean_text(
            getattr(parent_node, "objective_node_id", "")
        )

        if objective_node_id and parent_node_id == objective_node_id:
            parent_node = None

        parent_context = _infer_objective_interpretation_parent_context_from_step(
            step,
            objective_node=objective_node,
        )
        prior_synthesis = _step_metadata_text(step, "prior_synthesis") or ""
        artifact_type = _step_metadata_text(step, "artifact_type")
        episodic_index = _step_metadata_list(step, "episodic_index")
        child_contribution_index = _step_metadata_list(
            step,
            "child_contribution_index",
        )

        try:
            agent_cycle_index = int(
                _step_metadata_text(step, "cycle_index") or 0
            )
        except (TypeError, ValueError):
            agent_cycle_index = 0

        agent_last_assignment = (
            _step_metadata_text(step, "local_state_summary")
            or _step_metadata_text(step, "last_assignment")
        )
        agent_last_artifact_ref = _step_metadata_text(
            step,
            "latest_agent_artifact_ref",
        )
        child_nodes = _infer_child_nodes_from_route_step(step)
        sibling_nodes = _resolve_sibling_nodes_from_route_step_tree(
            step=step,
            objective_node=objective_node,
            parent_node=parent_node,
        )

        node_depth = getattr(objective_node, "depth", None)

        if node_depth is None:
            try:
                node_depth = int(_step_metadata_text(step, "node_depth") or 0)
            except (TypeError, ValueError):
                node_depth = 0

        try:
            node_depth = int(node_depth or 0)
        except (TypeError, ValueError):
            node_depth = 0

        objective_label = _clean_text(getattr(objective_node, "label", ""))
        parent_label = _clean_text(getattr(parent_node, "label", ""))

        objective_metadata = getattr(objective_node, "metadata", {}) or {}

        if not isinstance(objective_metadata, dict):
            objective_metadata = {}

        organic_growth_available = bool(
            getattr(objective_node, "organic_growth_enabled", False)
            or objective_metadata.get("organic_growth_enabled", False)
            or _step_metadata_bool(step, "organic_growth_enabled")
            or _step_metadata_bool(step, "v6_5_source_node_organic_growth_enabled")
        )

        same_label_parent = bool(
            objective_label
            and parent_label
            and objective_label == parent_label
        )

        is_root_like_interpretation_node = bool(
            node_depth == 0
            or same_label_parent
        )

        # V6.8.1: Leaf creation and child proposal are not mutually exclusive.
        # Any non-root node can request a leaf artifact regardless of whether
        # it also has organic growth authority.
        leaf_creation_available = bool(
            not is_root_like_interpretation_node
        )

        child_proposal_available = bool(organic_growth_available)

        prompt_result = build_objective_interpretation_prompt(
            node=objective_node,
            parent_node=parent_node,
            parent_context=parent_context,
            prior_synthesis=prior_synthesis,
            episodic_index=episodic_index,
            child_contribution_index=child_contribution_index,
            agent_cycle_index=agent_cycle_index,
            agent_last_assignment=agent_last_assignment,
            agent_last_artifact_ref=agent_last_artifact_ref,
            child_nodes=child_nodes,
            sibling_nodes=sibling_nodes,
            leaf_creation_available=leaf_creation_available,
            child_proposal_available=child_proposal_available,
            artifact_type=artifact_type,
        )
        prompt_blockers = validate_crankshaft_prompt_build_result(prompt_result)

        if prompt_blockers:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_BLOCKED_REF,
                result_summary="Live objective interpretation prompt build failed.",
                called_live_provider=False,
                blocking_flags=[f"prompt:{flag}" for flag in prompt_blockers],
                warning_flags=list(prompt_result.warning_flags),
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    extra={
                        "v5_45_decision_point": "objective_interpretation",
                        "blocked_reason": "prompt_build_failed",
                    },
                ),
            )

        bridge_result = call_provider_bridge(
            prompt=prompt_result.prompt_text,
            config=active_config,
            context={
                "v5_45_decision_point": "objective_interpretation",
                "step_type": OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
                "step_id": _clean_text(getattr(step, "step_id", "")),
                "node_id": objective_node.objective_node_id,
                "node_label": objective_node.label,
                "parent_node_id": getattr(parent_node, "objective_node_id", ""),
                "parent_node_label": getattr(parent_node, "label", ""),
                "episodic_index_count": len(episodic_index),
                "child_contribution_count": len(child_contribution_index),
            },
            prompt_ref=(
                f"{_clean_text(getattr(step, 'step_id', 'live_interpretation'))}"
                "_interpretation_prompt"
            ),
            output_ref=(
                f"{_clean_text(getattr(step, 'step_id', 'live_interpretation'))}"
                "_interpretation_output"
            ),
            transport=transport,
            model_check_transport=model_check_transport,
        )
        bridge_blockers = validate_provider_bridge_result(bridge_result)

        if bridge_blockers:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_BLOCKED_REF,
                result_summary="Provider bridge result failed validation.",
                called_live_provider=bool(bridge_result.live_provider_used),
                blocking_flags=[f"bridge_validation:{flag}" for flag in bridge_blockers],
                warning_flags=list(bridge_result.warning_flags),
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    provider_bridge_result=bridge_result,
                    extra={
                        "v5_45_decision_point": "objective_interpretation",
                        "blocked_reason": "provider_bridge_validation_failed",
                    },
                ),
            )

        if bridge_result.status != CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_BLOCKED_REF,
                result_summary=f"Provider bridge returned {bridge_result.status}.",
                called_live_provider=bool(bridge_result.live_provider_used),
                blocking_flags=[
                    f"provider_bridge_status:{bridge_result.status}",
                    *list(bridge_result.blocking_flags),
                ],
                warning_flags=list(bridge_result.warning_flags),
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    provider_bridge_result=bridge_result,
                    extra={
                        "v5_45_decision_point": "objective_interpretation",
                        "blocked_reason": "provider_bridge_non_success",
                    },
                ),
            )

        parsed_output = parse_agent_output(
            provider_result=bridge_result.provider_result,
            step_type=CRANKSHAFT_AGENT_OUTPUT_STEP_OBJECTIVE_INTERPRETATION,
            prompt_text=prompt_result.prompt_text,
        )
        parse_blockers = validate_parsed_agent_output(parsed_output)

        if (
            parse_blockers
            or parsed_output.parse_status != CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
            or not parsed_output.safe_for_backbone_candidate
        ):
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_BLOCKED_REF,
                result_summary=(
                    f"Live objective interpretation parse failed: "
                    f"{parsed_output.parse_status}."
                ),
                called_live_provider=bool(bridge_result.live_provider_used),
                blocking_flags=[f"parse:{flag}" for flag in parse_blockers]
                or [f"parse_status:{parsed_output.parse_status}"],
                warning_flags=list(parsed_output.warning_flags),
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    provider_bridge_result=bridge_result,
                    parsed_output=parsed_output,
                    extra={
                        "v5_45_decision_point": "objective_interpretation",
                        "blocked_reason": "parse_failed",
                    },
                ),
            )

        return make_runtime_step_handler_result(
            handler_id=CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_HANDLER_ID,
            succeeded=True,
            result_ref=CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_RESULT_REF,
            result_summary=parsed_output.parsed_text,
            mutated_workflow=True,
            called_live_provider=bool(bridge_result.live_provider_used),
            created_runtime_tasks=False,
            mutated_runtime_topology=False,
            mutated_objective_tree_structure=False,
            started_recursive_execution=False,
            routed_or_controlled_judgment=False,
            warning_flags=[
                *list(prompt_result.warning_flags),
                *list(bridge_result.warning_flags),
                *list(parsed_output.warning_flags),
            ],
            blocking_flags=[],
            metadata=_metadata_payload(
                prompt_result=prompt_result,
                provider_bridge_result=bridge_result,
                parsed_output=parsed_output,
                extra={
                    "v5_45_decision_point": "objective_interpretation",
                    "live_objective_interpretation_result_ref": (
                        CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_RESULT_REF
                    ),
                    "objective_interpretation": parsed_output.parsed_text,
                    "candidate_material_only": True,
                    "child_proposal_deferred_to_v5_45_5": True,
                    "no_new_backbone_stage": True,
                    "v5_72_1_coverage_map_supported": True,
                    "v5_72_1_coverage_map_included": bool(
                        (episodic_index or child_contribution_index)
                        and child_nodes
                    ),
                    "v5_72_1_child_count_in_coverage_map": len(child_nodes),
                    "v6_15_sibling_awareness_included": bool(sibling_nodes),
                    "v6_15_sibling_count": len(sibling_nodes),
                    "v6_15_3_objective_node_metadata_preferred": True,
                    "v6_15_3_route_plan_parent_ignored_for_interpretation": bool(
                        not metadata_parent_node_id
                    ),
                    "v6_15_3_resolved_interpretation_node_depth": node_depth,
                    "v5_73_child_contribution_index_supported": True,
                    "v5_73_child_contribution_index_used": bool(
                        child_contribution_index
                    ),
                    "v5_73_child_contribution_count": len(
                        child_contribution_index
                    ),
                    "v5_73_coverage_map_truthful": bool(
                        child_contribution_index
                    ),
                    "v6_8_1_resolved_node_depth": node_depth,
                    "v6_8_1_resolved_node_id": getattr(
                        objective_node,
                        "objective_node_id",
                        "",
                    ),
                    "v6_8_1_resolved_node_label": getattr(
                        objective_node,
                        "label",
                        "",
                    ),
                    "v6_4_leaf_creation_available": bool(
                        leaf_creation_available
                    ),
                    "v6_4_child_proposal_available": bool(
                        child_proposal_available
                    ),
                },
            ),
        )

    return handler

def make_live_child_proposal_handler(
    *,
    config: Optional[CrankshaftOllamaConfig] = None,
    fallback_handler: Optional[LiveFallbackHandler] = None,
    transport: Optional[ProviderGenerateTransport] = None,
    model_check_transport: Optional[ProviderModelCheckTransport] = None,
) -> ObjectiveAgentRuntimeStepHandler:
    """
    Build an executor-compatible route_child_question proposal handler.

    V5.45.5 expects an objective interpretation candidate to already be
    present in the step metadata. The parsed proposal is candidate material
    only; it does not create tasks or mutate tree structure.
    """

    active_config = config or make_default_ollama_config()

    def handler(step: Any) -> ObjectiveAgentRuntimeStepHandlerResult:
        if _clean_text(getattr(step, "step_type", "")) != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_CHILD_PROPOSAL_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_CHILD_PROPOSAL_BLOCKED_REF,
                result_summary=(
                    "Live child proposal handler received a non-route_child_question step."
                ),
                called_live_provider=False,
                blocking_flags=["live_child_proposal_wrong_step_type"],
                metadata=_metadata_payload(
                    extra={
                        "v5_45_decision_point": "child_proposal",
                        "blocked_reason": "wrong_step_type",
                    },
                ),
            )

        if not active_config.enabled:
            if fallback_handler is not None:
                fallback_result = fallback_handler(step)

                metadata = dict(getattr(fallback_result, "metadata", {}) or {})
                metadata["v5_45_5_live_handler_delegated_to_stub"] = True
                metadata["live_provider_enabled"] = False
                metadata["child_proposal_deferred"] = True

                return make_runtime_step_handler_result(
                    handler_id=getattr(
                        fallback_result,
                        "handler_id",
                        "v5_45_5_fallback_route_child_question_stub_handler",
                    ),
                    succeeded=bool(getattr(fallback_result, "succeeded", False)),
                    result_ref=_clean_text(getattr(fallback_result, "result_ref", "")),
                    result_summary=_clean_text(
                        getattr(fallback_result, "result_summary", "")
                    ),
                    mutated_agent_registry=bool(
                        getattr(fallback_result, "mutated_agent_registry", False)
                    ),
                    mutated_leaf_registry=bool(
                        getattr(fallback_result, "mutated_leaf_registry", False)
                    ),
                    mutated_workflow=bool(
                        getattr(fallback_result, "mutated_workflow", False)
                    ),
                    mutated_node_metadata=bool(
                        getattr(fallback_result, "mutated_node_metadata", False)
                    ),
                    created_runtime_tasks=False,
                    mutated_runtime_topology=False,
                    mutated_objective_tree_structure=False,
                    started_recursive_execution=False,
                    called_live_provider=False,
                    routed_or_controlled_judgment=False,
                    warning_flags=list(getattr(fallback_result, "warning_flags", []) or []),
                    blocking_flags=list(getattr(fallback_result, "blocking_flags", []) or []),
                    metadata=metadata,
                )

            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_CHILD_PROPOSAL_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_CHILD_PROPOSAL_BLOCKED_REF,
                result_summary=(
                    "Live provider disabled and no fallback route handler was supplied."
                ),
                called_live_provider=False,
                blocking_flags=["live_provider_disabled_no_fallback_handler"],
                metadata=_metadata_payload(
                    extra={
                        "v5_45_decision_point": "child_proposal",
                        "blocked_reason": "live_provider_disabled_no_fallback_handler",
                    },
                ),
            )

        objective_node = _infer_objective_node_from_route_step(step)
        parent_node = _infer_parent_node_from_route_step(step)
        parent_context = _infer_objective_parent_context_from_step(step)
        interpretation = _infer_objective_interpretation_from_step(step)
        child_nodes = _infer_child_nodes_from_route_step(step)
        prior_synthesis = _step_metadata_text(step, "prior_synthesis") or ""
        episodic_index = _step_metadata_list(step, "episodic_index")
        child_contribution_index = _step_metadata_list(
            step,
            "child_contribution_index",
        )

        # V5.68.3: Spread is eligible whenever the node has 2+ children.
        # Prior synthesis is NOT required — spread should work from cycle 1.
        # The point of spread is to build coherence on the first pass,
        # not only to extend prior work.
        spread_eligible = len(list(child_nodes or [])) >= 2

        objective_metadata = getattr(objective_node, "metadata", {}) or {}

        if not isinstance(objective_metadata, dict):
            objective_metadata = {}

        organic_growth_available = bool(
            getattr(objective_node, "organic_growth_enabled", False)
            or objective_metadata.get("organic_growth_enabled", False)
            or _step_metadata_bool(step, "organic_growth_enabled")
        )  # V6.5

        child_proposal_available = bool(organic_growth_available)

        if not interpretation:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_CHILD_PROPOSAL_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_CHILD_PROPOSAL_BLOCKED_REF,
                result_summary=(
                    "Live child proposal requires objective interpretation candidate."
                ),
                called_live_provider=False,
                blocking_flags=["missing_objective_interpretation_candidate"],
                metadata=_metadata_payload(
                    extra={
                        "v5_45_decision_point": "child_proposal",
                        "blocked_reason": "missing_objective_interpretation_candidate",
                        "candidate_material_only": True,
                        "no_new_backbone_stage": True,
                    },
                ),
            )

        prompt_result = build_child_proposal_prompt(
            node=objective_node,
            parent_node=parent_node,
            parent_context=parent_context,
            interpretation=interpretation,
            child_nodes=child_nodes,
            prior_synthesis=prior_synthesis,
            spread_eligible=spread_eligible,
            episodic_index=episodic_index,
            child_contribution_index=child_contribution_index,
            child_proposal_available=child_proposal_available,
        )
        prompt_blockers = validate_crankshaft_prompt_build_result(prompt_result)

        if prompt_blockers:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_CHILD_PROPOSAL_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_CHILD_PROPOSAL_BLOCKED_REF,
                result_summary="Live child proposal prompt build failed.",
                called_live_provider=False,
                blocking_flags=[f"prompt:{flag}" for flag in prompt_blockers],
                warning_flags=list(prompt_result.warning_flags),
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    extra={
                        "v5_45_decision_point": "child_proposal",
                        "blocked_reason": "prompt_build_failed",
                    },
                ),
            )

        bridge_result = call_provider_bridge(
            prompt=prompt_result.prompt_text,
            config=active_config,
            context={
                "v5_45_decision_point": "child_proposal",
                "step_type": OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
                "step_id": _clean_text(getattr(step, "step_id", "")),
                "node_id": objective_node.objective_node_id,
                "node_label": objective_node.label,
                "parent_node_id": getattr(parent_node, "objective_node_id", ""),
                "parent_node_label": getattr(parent_node, "label", ""),
                "child_node_count": len(child_nodes),
                "spread_eligible": spread_eligible,
                "episodic_index_count": len(episodic_index),
                "child_contribution_count": len(child_contribution_index),
            },
            prompt_ref=(
                f"{_clean_text(getattr(step, 'step_id', 'live_child_proposal'))}"
                "_proposal_prompt"
            ),
            output_ref=(
                f"{_clean_text(getattr(step, 'step_id', 'live_child_proposal'))}"
                "_proposal_output"
            ),
            transport=transport,
            model_check_transport=model_check_transport,
        )
        bridge_blockers = validate_provider_bridge_result(bridge_result)

        if bridge_blockers:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_CHILD_PROPOSAL_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_CHILD_PROPOSAL_BLOCKED_REF,
                result_summary="Provider bridge result failed validation.",
                called_live_provider=bool(bridge_result.live_provider_used),
                blocking_flags=[f"bridge_validation:{flag}" for flag in bridge_blockers],
                warning_flags=list(bridge_result.warning_flags),
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    provider_bridge_result=bridge_result,
                    extra={
                        "v5_45_decision_point": "child_proposal",
                        "candidate_material_only": True,
                        "blocked_reason": "provider_bridge_validation_failed",
                    },
                ),
            )

        if bridge_result.status != CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_CHILD_PROPOSAL_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_CHILD_PROPOSAL_BLOCKED_REF,
                result_summary=f"Provider bridge returned {bridge_result.status}.",
                called_live_provider=bool(bridge_result.live_provider_used),
                blocking_flags=[
                    f"provider_bridge_status:{bridge_result.status}",
                    *list(bridge_result.blocking_flags),
                ],
                warning_flags=list(bridge_result.warning_flags),
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    provider_bridge_result=bridge_result,
                    extra={
                        "v5_45_decision_point": "child_proposal",
                        "candidate_material_only": True,
                        "blocked_reason": "provider_bridge_non_success",
                    },
                ),
            )

        parsed_output = parse_agent_output(
            provider_result=bridge_result.provider_result,
            step_type=CRANKSHAFT_AGENT_OUTPUT_STEP_CHILD_PROPOSAL,
            prompt_text=prompt_result.prompt_text,
        )
        parse_blockers = validate_parsed_agent_output(parsed_output)

        if (
            parse_blockers
            or parsed_output.parse_status != CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
            or not parsed_output.safe_for_backbone_candidate
        ):
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_CHILD_PROPOSAL_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_CHILD_PROPOSAL_BLOCKED_REF,
                result_summary=f"Live child proposal parse failed: {parsed_output.parse_status}.",
                called_live_provider=bool(bridge_result.live_provider_used),
                blocking_flags=[f"parse:{flag}" for flag in parse_blockers]
                or [f"parse_status:{parsed_output.parse_status}"],
                warning_flags=list(parsed_output.warning_flags),
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    provider_bridge_result=bridge_result,
                    parsed_output=parsed_output,
                    extra={
                        "v5_45_decision_point": "child_proposal",
                        "candidate_material_only": True,
                        "blocked_reason": "parse_failed",
                    },
                ),
            )
        
        raw_child_proposal_response = (
            _provider_bridge_text(bridge_result)
            or _clean_text(getattr(parsed_output, "raw_text", ""))
            or parsed_output.parsed_text
        )
        routing_reason = _extract_prefixed_line_text(
            raw_child_proposal_response,
            "ROUTING_REASON:",
        )

        return make_runtime_step_handler_result(
            handler_id=CRANKSHAFT_LIVE_CHILD_PROPOSAL_HANDLER_ID,
            succeeded=True,
            result_ref=CRANKSHAFT_LIVE_CHILD_PROPOSAL_RESULT_REF,
            result_summary=parsed_output.parsed_text,
            mutated_workflow=True,
            called_live_provider=bool(bridge_result.live_provider_used),
            created_runtime_tasks=False,
            mutated_runtime_topology=False,
            mutated_objective_tree_structure=False,
            started_recursive_execution=False,
            routed_or_controlled_judgment=False,
            warning_flags=[
                *list(prompt_result.warning_flags),
                *list(bridge_result.warning_flags),
                *list(parsed_output.warning_flags),
            ],
            blocking_flags=[],
            metadata=_metadata_payload(
                prompt_result=prompt_result,
                provider_bridge_result=bridge_result,
                parsed_output=parsed_output,
                extra={
                    "v5_45_decision_point": "child_proposal",
                    "live_child_proposal_result_ref": CRANKSHAFT_LIVE_CHILD_PROPOSAL_RESULT_REF,
                    "objective_interpretation": interpretation,
                    "child_proposal": parsed_output.parsed_text,
                    "candidate_material_only": True,
                    "proposal_not_executed_yet": True,
                    "answer_synthesis_deferred_to_v5_45_6": True,
                    "no_new_backbone_stage": True,
                    "child_node_labels": [child.label for child in child_nodes],
                    "v5_68_spread_eligible": spread_eligible,
                    "v5_68_spread_mode": (
                        "sequential"
                        if spread_eligible
                        else ""
                    ),
                    "v5_72_independence_question_added": bool(spread_eligible),
                    "v5_72_parallel_routing_eligible": bool(spread_eligible),
                    "v5_69_routing_reason": routing_reason,
                    "v5_69_routing_reason_present": bool(routing_reason),
                    "v5_68_episodic_index_count": len(episodic_index),
                    "v5_72_1_coverage_map_supported": True,
                    "v5_72_1_coverage_map_included": bool(
                        (episodic_index or child_contribution_index)
                        and child_nodes
                    ),
                    "v5_72_1_child_count_in_coverage_map": len(child_nodes),
                    "v5_73_child_contribution_index_supported": True,
                    "v5_73_child_contribution_index_used": bool(
                        child_contribution_index
                    ),
                    "v5_73_child_contribution_count": len(
                        child_contribution_index
                    ),
                    "v5_73_coverage_map_truthful": bool(
                        child_contribution_index
                    ),
                    "v6_5_child_proposal_available": bool(
                        child_proposal_available
                    ),
                    "v6_5_organic_growth_prompt_requested": bool(
                        child_proposal_available
                    ),
                },
            ),
        )

    return handler

def make_live_answer_synthesis_handler(
    *,
    config: Optional[CrankshaftOllamaConfig] = None,
    fallback_handler: Optional[LiveFallbackHandler] = None,
    transport: Optional[ProviderGenerateTransport] = None,
    model_check_transport: Optional[ProviderModelCheckTransport] = None,
    synthesis_retrieval_packet_builder: Optional[
        SynthesisPacketBuilder
    ] = None,
    canon_fact_packet_builder: Optional[
        CanonFactCandidatePacketBuilder
    ] = None,
    canon_fact_reconciliation_writer: Optional[
        CanonFactReconciliationWriter
    ] = None,
) -> ObjectiveAgentRuntimeStepHandler:
    """
    Build an executor-compatible answer_uphill synthesis handler.

    V5.45.6 expects objective interpretation candidate material and child/leaf
    result summaries. The parsed SYNTHESIS output becomes candidate uphill
    answer material inside the existing handler result envelope.
    """

    active_config = config or make_default_ollama_config()

    def handler(step: Any) -> ObjectiveAgentRuntimeStepHandlerResult:
        if _clean_text(getattr(step, "step_type", "")) != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF,
                result_summary=(
                    "Live answer synthesis handler received a non-answer_uphill step."
                ),
                called_live_provider=False,
                blocking_flags=["live_answer_synthesis_wrong_step_type"],
                metadata=_metadata_payload(
                    extra={
                        "v5_45_decision_point": "answer_synthesis",
                        "blocked_reason": "wrong_step_type",
                    },
                ),
            )

        diagnostic_objective_node = _infer_objective_node_from_route_step(step)
        diagnostic_parent_node = _infer_parent_node_from_route_step(step)
        diagnostic_interpretation = _infer_objective_interpretation_from_step(step)
        diagnostic_child_results = _infer_child_results_from_answer_step(step)

        if not active_config.enabled:
            if fallback_handler is not None:
                fallback_result = fallback_handler(step)

                metadata = dict(getattr(fallback_result, "metadata", {}) or {})
                metadata["v5_45_6_live_handler_delegated_to_stub"] = True
                metadata["live_provider_enabled"] = False
                metadata["answer_synthesis_deferred"] = True

                return make_runtime_step_handler_result(
                    handler_id=getattr(
                        fallback_result,
                        "handler_id",
                        "v5_45_6_fallback_answer_uphill_stub_handler",
                    ),
                    succeeded=bool(getattr(fallback_result, "succeeded", False)),
                    result_ref=_clean_text(getattr(fallback_result, "result_ref", "")),
                    result_summary=_clean_text(
                        getattr(fallback_result, "result_summary", "")
                    ),
                    mutated_agent_registry=bool(
                        getattr(fallback_result, "mutated_agent_registry", False)
                    ),
                    mutated_leaf_registry=bool(
                        getattr(fallback_result, "mutated_leaf_registry", False)
                    ),
                    mutated_workflow=bool(
                        getattr(fallback_result, "mutated_workflow", False)
                    ),
                    mutated_node_metadata=bool(
                        getattr(fallback_result, "mutated_node_metadata", False)
                    ),
                    created_runtime_tasks=False,
                    mutated_runtime_topology=False,
                    mutated_objective_tree_structure=False,
                    started_recursive_execution=False,
                    called_live_provider=False,
                    routed_or_controlled_judgment=False,
                    warning_flags=list(getattr(fallback_result, "warning_flags", []) or []),
                    blocking_flags=list(getattr(fallback_result, "blocking_flags", []) or []),
                    metadata=metadata,
                )

            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF,
                result_summary=(
                    "Live provider disabled and no fallback answer_uphill handler was supplied."
                ),
                called_live_provider=False,
                blocking_flags=["live_provider_disabled_no_fallback_handler"],
                metadata=_metadata_payload(
                    extra={
                        "v5_45_decision_point": "answer_synthesis",
                        "blocked_reason": "live_provider_disabled_no_fallback_handler",
                    },
                ),
            )

        objective_node = diagnostic_objective_node
        parent_node = diagnostic_parent_node
        interpretation = diagnostic_interpretation
        child_results = diagnostic_child_results
        accumulated_output = _step_metadata_text(step, "prior_synthesis") or ""
        parallel_coherence_review = (
            _step_metadata_text(step, "coherence_judgment") or ""
        )
        child_nodes = _infer_child_nodes_from_answer_step(step)
        child_contribution_index = _step_metadata_list(
            step,
            "child_contribution_index",
        )
        if not interpretation:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF,
                result_summary=(
                    "Live answer synthesis requires objective interpretation candidate."
                ),
                called_live_provider=False,
                blocking_flags=["missing_objective_interpretation_candidate"],
                metadata=_metadata_payload(
                    extra={
                        "v5_45_decision_point": "answer_synthesis",
                        "blocked_reason": "missing_objective_interpretation_candidate",
                        "candidate_material_only": True,
                        "no_new_backbone_stage": True,
                    },
                ),
            )

        if not child_results:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF,
                result_summary="Live answer synthesis requires child or leaf results.",
                called_live_provider=False,
                blocking_flags=["missing_child_or_leaf_results"],
                metadata=_metadata_payload(
                    extra={
                        "v5_45_decision_point": "answer_synthesis",
                        "blocked_reason": "missing_child_or_leaf_results",
                        "candidate_material_only": True,
                        "no_new_backbone_stage": True,
                    },
                ),
            )

        node_depth = int(
            _step_metadata_text(step, "node_depth")
            or _clean_text(getattr(objective_node, "depth", 0))
            or 0
        )
        domain_label = _clean_text(getattr(objective_node, "label", ""))
        parent_node_id = _clean_text(getattr(parent_node, "objective_node_id", ""))
        interpretation_text = _clean_text(interpretation)

        child_node_ids = list(
            getattr(objective_node, "child_objective_node_ids", []) or []
        )

        # V5.70 Part B: In live answer_uphill seams, objective_node is often a
        # lightweight _LivePromptNode inferred from the step, so it may not carry
        # child_objective_node_ids.
        #
        # Root answer synthesis is represented by the bootstrap workflow parent.
        # Middle-node synthesis is represented by child workflow parents. Do not
        # use parent label equality here because this seam often reports the
        # workflow label as the same label as the current node.
        is_root_like_synthesis_node = parent_node_id.startswith(
            "v5_56_bootstrap_workflow_"
        )
        is_root_node = bool(is_root_like_synthesis_node or node_depth == 0)

        is_leaf_like_synthesis_node = (
            interpretation_text.upper().startswith("LEAF:")
        )

        is_middle_node = (
            node_depth > 0
            and bool(child_results)
            and not is_root_like_synthesis_node
            and not is_leaf_like_synthesis_node
        )

        # V6.9.1: Detect whether organic growth is active in this tree.
        # Prefer the scanner-propagated answer_uphill metadata flag. Fall back
        # to tree inspection only when the tree object is actually present.
        step_metadata = getattr(step, "metadata", {}) or {}

        if not isinstance(step_metadata, dict):
            step_metadata = {}

        objective_tree = (
            getattr(step, "tree", None)
            or getattr(step, "objective_tree", None)
            or step_metadata.get("tree")
            or step_metadata.get("objective_tree")
        )

        organic_growth_active = _step_metadata_bool(
            step,
            "v6_9_1_organic_growth_active",
        )
        organic_growth_active_source = ""

        if "v6_9_1_organic_growth_active" in step_metadata:
            organic_growth_active_source = "answer_uphill_step_metadata"

        if not organic_growth_active:
            organic_growth_active = _step_metadata_bool(
                step,
                "organic_growth_active",
            )

            if organic_growth_active:
                organic_growth_active_source = "answer_uphill_step_metadata_alias"

        if not organic_growth_active and objective_tree is not None:
            nodes_by_id = getattr(objective_tree, "nodes_by_id", {}) or {}

            if isinstance(nodes_by_id, dict):
                for node_obj in nodes_by_id.values():
                    node_meta = getattr(node_obj, "metadata", {}) or {}

                    if (
                        isinstance(node_meta, dict)
                        and node_meta.get("organic_growth_enabled")
                    ):
                        organic_growth_active = True
                        organic_growth_active_source = "objective_tree_metadata"
                        break

        if not organic_growth_active_source:
            organic_growth_active_source = "not_detected"

        resolved_synthesis_node = objective_node

        if objective_tree is not None:
            nodes_by_id = getattr(
                objective_tree,
                "nodes_by_id",
                {},
            ) or {}

            if isinstance(nodes_by_id, dict):
                resolved_synthesis_node = (
                    nodes_by_id.get(
                        objective_node.objective_node_id
                    )
                    or objective_node
                )

        synthesis_packet: Optional[
            dict[str, Any]
        ] = None

        if synthesis_retrieval_packet_builder is not None:
            try:
                synthesis_packet = (
                    synthesis_retrieval_packet_builder(
                        resolved_synthesis_node,
                        objective_tree,
                    )
                )
            except Exception as exc:
                synthesis_packet = {
                    "v7_8_synthesis_packet": True,
                    "query_node_key": _clean_text(
                        getattr(
                            objective_node,
                            "objective_node_id",
                            "",
                        )
                    ),
                    "scope_node_keys": [],
                    "children_commitments": [],
                    "sibling_commitments": [],
                    "children_count": 0,
                    "siblings_count": 0,
                    "commitment_count": 0,
                    "skipped_reason": (
                        "synthesis_packet_builder_exception"
                    ),
                    "failure": True,
                    "failure_message": str(exc),
                }

        canon_fact_packet: Any = None

        if canon_fact_packet_builder is not None:
            try:
                canon_fact_packet = (
                    canon_fact_packet_builder(
                        resolved_synthesis_node,
                        objective_tree,
                    )
                )
            except Exception as exc:
                canon_fact_packet = {
                    "built": False,
                    "parent_node_key": _clean_text(
                        getattr(
                            objective_node,
                            "objective_node_id",
                            "",
                        )
                    ),
                    "parent_depth": int(
                        node_depth or 0
                    ),
                    "direct_child_node_keys": [],
                    "candidates": [],
                    "candidate_count": 0,
                    "total_candidate_chars": 0,
                    "alias_to_commitment_id": {},
                    "scope_node_keys": [],
                    "reads_direct_children_only": True,
                    "sibling_fact_channel_used": False,
                    "uses_similarity_search": False,
                    "uses_embeddings": False,
                    "warning_flags": [],
                    "blocking_flags": [
                        "v8_13_canon_candidate_packet_"
                        f"builder_exception:{exc}"
                    ],
                }

        canon_fact_packet_payload = _object_to_dict(
            canon_fact_packet
        )

        if not isinstance(
            canon_fact_packet_payload,
            dict,
        ):
            canon_fact_packet_payload = {}

        prompt_result = build_answer_synthesis_prompt(
            node=objective_node,
            parent_node=parent_node,
            objective_interpretation=interpretation,
            child_results=child_results,
            accumulated_output=accumulated_output,
            is_middle_node=is_middle_node,
            is_root=is_root_node,
            domain_label=domain_label,
            parallel_coherence_review=parallel_coherence_review,
            child_nodes=child_nodes,
            child_contribution_index=child_contribution_index,
            synthesis_packet=synthesis_packet,
            canon_fact_packet=canon_fact_packet,
            organic_growth_active=organic_growth_active,
        )
        prompt_blockers = validate_crankshaft_prompt_build_result(prompt_result)

        if prompt_blockers:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF,
                result_summary="Live answer synthesis prompt build failed.",
                called_live_provider=False,
                blocking_flags=[f"prompt:{flag}" for flag in prompt_blockers],
                warning_flags=list(prompt_result.warning_flags),
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    extra={
                        "v5_45_decision_point": "answer_synthesis",
                        "blocked_reason": "prompt_build_failed",
                    },
                ),
            )

        bridge_result = call_provider_bridge(
            prompt=prompt_result.prompt_text,
            config=active_config,
            context={
                "v5_45_decision_point": "answer_synthesis",
                "step_type": OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
                "step_id": _clean_text(getattr(step, "step_id", "")),
                "node_id": objective_node.objective_node_id,
                "node_label": objective_node.label,
                "parent_node_id": getattr(parent_node, "objective_node_id", ""),
                "parent_node_label": getattr(parent_node, "label", ""),
                "child_result_count": len(child_results),
                "v7_8_synthesis_packet_present": bool(
                    synthesis_packet
                ),
                "v8_13_canon_fact_packet_present": bool(
                    canon_fact_packet_payload
                ),
                "v8_13_canon_candidate_count": int(
                    canon_fact_packet_payload.get(
                        "candidate_count",
                        0,
                    )
                    or 0
                ),
            },
            prompt_ref=(
                f"{_clean_text(getattr(step, 'step_id', 'live_answer_synthesis'))}"
                "_synthesis_prompt"
            ),
            output_ref=(
                f"{_clean_text(getattr(step, 'step_id', 'live_answer_synthesis'))}"
                "_synthesis_output"
            ),
            transport=transport,
            model_check_transport=model_check_transport,
        )
        bridge_blockers = validate_provider_bridge_result(bridge_result)

        if bridge_blockers:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF,
                result_summary="Provider bridge result failed validation.",
                called_live_provider=bool(bridge_result.live_provider_used),
                blocking_flags=[f"bridge_validation:{flag}" for flag in bridge_blockers],
                warning_flags=list(bridge_result.warning_flags),
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    provider_bridge_result=bridge_result,
                    extra={
                        "v5_45_decision_point": "answer_synthesis",
                        "blocked_reason": "provider_bridge_validation_failed",
                    },
                ),
            )

        if bridge_result.status != CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF,
                result_summary=f"Provider bridge returned {bridge_result.status}.",
                called_live_provider=bool(bridge_result.live_provider_used),
                blocking_flags=[
                    f"provider_bridge_status:{bridge_result.status}",
                    *list(bridge_result.blocking_flags),
                ],
                warning_flags=list(bridge_result.warning_flags),
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    provider_bridge_result=bridge_result,
                    extra={
                        "v5_45_decision_point": "answer_synthesis",
                        "blocked_reason": "provider_bridge_non_success",
                    },
                ),
            )

        try:
            canon_candidate_count = int(
                canon_fact_packet_payload.get(
                    "candidate_count",
                    0,
                )
                or 0
            )
        except (TypeError, ValueError):
            canon_candidate_count = 0

        try:
            canon_candidate_chars = int(
                canon_fact_packet_payload.get(
                    "total_candidate_chars",
                    0,
                )
                or 0
            )
        except (TypeError, ValueError):
            canon_candidate_chars = 0

        canon_synthesis_node_key = _clean_text(
            getattr(
                resolved_synthesis_node,
                "objective_node_id",
                "",
            )
            or getattr(
                objective_node,
                "objective_node_id",
                "",
            )
        )

        try:
            canon_synthesis_node_depth = int(
                getattr(
                    resolved_synthesis_node,
                    "depth",
                    node_depth,
                )
                or node_depth
                or 0
            )
        except (TypeError, ValueError):
            canon_synthesis_node_depth = int(
                node_depth or 0
            )

        synthesis_truncation_check = {
            "v8_12_prompt_truncation_check": True,
            "checked": False,
            "reason": "canon_candidate_block_absent",
            "prompt_chars": len(
                prompt_result.prompt_text
            ),
            "estimated_tokens": max(
                1,
                len(prompt_result.prompt_text) // 4,
            ),
            "prompt_eval_count": None,
            "shortfall_ratio": 0.7,
            "truncation_suspected": False,
        }
        synthesis_truncation_warning_flags: list[
            str
        ] = []

        # V8.13 Addendum A:
        # Truncation enforcement follows the actual canon
        # aggregation point. Synthesis without candidate facts
        # retains the pre-canon path.
        if canon_candidate_count > 0:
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

            if isinstance(provider_result, dict):
                structured_payload = (
                    provider_result.get(
                        "structured_payload",
                        structured_payload,
                    )
                )

            synthesis_truncation_check = (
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

            if synthesis_truncation_check.get(
                "truncation_suspected",
                False,
            ):
                prompt_eval_count = (
                    synthesis_truncation_check.get(
                        "prompt_eval_count"
                    )
                )
                estimated_tokens = (
                    synthesis_truncation_check.get(
                        "estimated_tokens"
                    )
                )

                if is_root_node:
                    return make_runtime_step_handler_result(
                        handler_id=(
                            CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID
                        ),
                        succeeded=False,
                        result_ref=(
                            CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF
                        ),
                        result_summary=(
                            "Root canon synthesis blocked "
                            "because provider prompt "
                            "truncation is suspected."
                        ),
                        called_live_provider=bool(
                            bridge_result.live_provider_used
                        ),
                        warning_flags=[
                            *list(
                                prompt_result.warning_flags
                            ),
                            *list(
                                bridge_result.warning_flags
                            ),
                        ],
                        blocking_flags=[
                            "v8_13_root_synthesis_prompt_"
                            "truncation_suspected"
                        ],
                        metadata=_metadata_payload(
                            prompt_result=prompt_result,
                            provider_bridge_result=(
                                bridge_result
                            ),
                            extra={
                                "v5_45_decision_point": (
                                    "answer_synthesis"
                                ),
                                "blocked_reason": (
                                    "root_synthesis_prompt_"
                                    "truncation_suspected"
                                ),
                                "v8_13_synthesis_prompt_"
                                "truncation_check": dict(
                                    synthesis_truncation_check
                                ),
                                "v8_13_canon_fact_packet": dict(
                                    canon_fact_packet_payload
                                ),
                                "v8_13_canon_candidate_count": (
                                    canon_candidate_count
                                ),
                                "v8_13_canon_candidate_chars": (
                                    canon_candidate_chars
                                ),
                                "v8_13_canon_synthesis_node_key": (
                                    canon_synthesis_node_key
                                ),
                                "v8_13_canon_synthesis_node_depth": (
                                    canon_synthesis_node_depth
                                ),
                                "v8_13_canon_synthesis_is_root": True,
                                "v8_13_canon_fact_write_results": [],
                                "v8_13_canon_fact_write_count": 0,
                                "v8_13_canon_fact_write_succeeded": False,
                                "v8_13_root_truncation_blocked_"
                                "before_parse": True,
                                "v8_13_root_truncation_blocked_"
                                "before_canon_write": True,
                            },
                        ),
                    )

                synthesis_truncation_warning_flags.append(
                    "v8_13_non_root_synthesis_prompt_"
                    "truncation_suspected:"
                    f"{prompt_eval_count}/"
                    f"{estimated_tokens}"
                )

        parsed_output = parse_agent_output(
            provider_result=bridge_result.provider_result,
            step_type=CRANKSHAFT_AGENT_OUTPUT_STEP_ANSWER_SYNTHESIS,
            prompt_text=prompt_result.prompt_text,
        )
        parse_blockers = validate_parsed_agent_output(parsed_output)

        if (
            parse_blockers
            or parsed_output.parse_status != CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
            or not parsed_output.safe_for_backbone_candidate
        ):
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF,
                result_summary=f"Live answer synthesis parse failed: {parsed_output.parse_status}.",
                called_live_provider=bool(bridge_result.live_provider_used),
                blocking_flags=[f"parse:{flag}" for flag in parse_blockers]
                or [f"parse_status:{parsed_output.parse_status}"],
                warning_flags=[
                    *list(
                        parsed_output.warning_flags
                    ),
                    *synthesis_truncation_warning_flags,
                ],
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    provider_bridge_result=bridge_result,
                    parsed_output=parsed_output,
                    extra={
                        "v5_45_decision_point": "answer_synthesis",
                        "blocked_reason": "parse_failed",
                    },
                ),
            )
        
        parsed_metadata = dict(
            parsed_output.metadata or {}
        )
        reconciled_canon_records = [
            dict(record)
            for record in list(
                parsed_metadata.get(
                    "v8_13_reconciled_canon_records",
                    [],
                )
                or []
            )
            if isinstance(record, dict)
        ]
        canon_fact_write_results: list[
            dict[str, Any]
        ] = []
        canon_fact_write_warning_flags: list[
            str
        ] = list(
            synthesis_truncation_warning_flags
        )

        if canon_candidate_count:
            if (
                canon_fact_reconciliation_writer
                is None
            ):
                return make_runtime_step_handler_result(
                    handler_id=(
                        CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID
                    ),
                    succeeded=False,
                    result_ref=(
                        CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF
                    ),
                    result_summary=(
                        "Synthesis produced canon "
                        "reconciliation records, but no "
                        "reconciliation writer was supplied."
                    ),
                    called_live_provider=bool(
                        bridge_result.live_provider_used
                    ),
                    warning_flags=[
                        *list(
                            parsed_output.warning_flags
                        ),
                        *synthesis_truncation_warning_flags,
                    ],
                    blocking_flags=[
                        "v8_13_missing_canon_fact_"
                        "reconciliation_writer"
                    ],
                    metadata=_metadata_payload(
                        prompt_result=prompt_result,
                        provider_bridge_result=(
                            bridge_result
                        ),
                        parsed_output=parsed_output,
                        extra={
                            "v5_45_decision_point": (
                                "answer_synthesis"
                            ),
                            "blocked_reason": (
                                "missing_canon_fact_"
                                "reconciliation_writer"
                            ),
                            "v8_13_canon_fact_packet": dict(
                                canon_fact_packet_payload
                            ),
                            "v8_13_reconciled_canon_records": list(
                                reconciled_canon_records
                            ),
                            "v8_13_canon_fact_write_results": [],
                        },
                    ),
                )

            if not reconciled_canon_records:
                return make_runtime_step_handler_result(
                    handler_id=(
                        CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID
                    ),
                    succeeded=False,
                    result_ref=(
                        CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF
                    ),
                    result_summary=(
                        "Canon candidates were present, but "
                        "no reconciliation records survived "
                        "parsing."
                    ),
                    called_live_provider=bool(
                        bridge_result.live_provider_used
                    ),
                    warning_flags=[
                        *list(
                            parsed_output.warning_flags
                        ),
                        *synthesis_truncation_warning_flags,
                    ],
                    blocking_flags=[
                        "v8_13_missing_parsed_canon_"
                        "reconciliation_records"
                    ],
                    metadata=_metadata_payload(
                        prompt_result=prompt_result,
                        provider_bridge_result=(
                            bridge_result
                        ),
                        parsed_output=parsed_output,
                        extra={
                            "v5_45_decision_point": (
                                "answer_synthesis"
                            ),
                            "blocked_reason": (
                                "missing_parsed_canon_"
                                "reconciliation_records"
                            ),
                            "v8_13_canon_fact_packet": dict(
                                canon_fact_packet_payload
                            ),
                        },
                    ),
                )

            alias_to_commitment_id = dict(
                canon_fact_packet_payload.get(
                    "alias_to_commitment_id",
                    {},
                )
                or {}
            )
            canon_scope_node_keys = list(
                canon_fact_packet_payload.get(
                    "scope_node_keys",
                    [],
                )
                or []
            )

            raw_canon_cycle = (
                _step_metadata_text(
                    step,
                    "runtime_cycle_count",
                )
                or _step_metadata_text(
                    step,
                    "cycle",
                )
                or _step_metadata_text(
                    step,
                    "cycle_index",
                )
                or 0
            )

            try:
                canon_cycle = int(
                    raw_canon_cycle
                )
            except (TypeError, ValueError):
                canon_cycle = 0

            synthesizing_node_key = _clean_text(
                getattr(
                    resolved_synthesis_node,
                    "objective_node_id",
                    "",
                )
                or getattr(
                    objective_node,
                    "objective_node_id",
                    "",
                )
            )
            synthesizing_node_depth = int(
                getattr(
                    resolved_synthesis_node,
                    "depth",
                    node_depth,
                )
                or node_depth
                or 0
            )

            for reconciliation_record in (
                reconciled_canon_records
            ):
                try:
                    write_result = (
                        canon_fact_reconciliation_writer(
                            parent_node_key=(
                                synthesizing_node_key
                            ),
                            parent_depth=(
                                synthesizing_node_depth
                            ),
                            cycle=canon_cycle,
                            reconciliation_record=dict(
                                reconciliation_record
                            ),
                            alias_to_commitment_id=dict(
                                alias_to_commitment_id
                            ),
                            scope_node_keys=list(
                                canon_scope_node_keys
                            ),
                        )
                    )
                except Exception as exc:
                    return make_runtime_step_handler_result(
                        handler_id=(
                            CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID
                        ),
                        succeeded=False,
                        result_ref=(
                            CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF
                        ),
                        result_summary=(
                            "Canon reconciliation write "
                            "raised an exception."
                        ),
                        called_live_provider=bool(
                            bridge_result.live_provider_used
                        ),
                        warning_flags=[
                            *list(
                                parsed_output.warning_flags
                            ),
                            *canon_fact_write_warning_flags,
                        ],
                        blocking_flags=[
                            "v8_13_canon_reconciliation_"
                            f"writer_exception:{exc}"
                        ],
                        metadata=_metadata_payload(
                            prompt_result=prompt_result,
                            provider_bridge_result=(
                                bridge_result
                            ),
                            parsed_output=parsed_output,
                            extra={
                                "v5_45_decision_point": (
                                    "answer_synthesis"
                                ),
                                "blocked_reason": (
                                    "canon_reconciliation_"
                                    "writer_exception"
                                ),
                                "v8_13_canon_fact_packet": dict(
                                    canon_fact_packet_payload
                                ),
                                "v8_13_reconciled_canon_records": list(
                                    reconciled_canon_records
                                ),
                                "v8_13_canon_fact_write_results": list(
                                    canon_fact_write_results
                                ),
                                "v8_13_canon_fact_write_failed_record": dict(
                                    reconciliation_record
                                ),
                            },
                        ),
                    )

                write_payload = _object_to_dict(
                    write_result
                )

                if not isinstance(
                    write_payload,
                    dict,
                ):
                    write_payload = {
                        "succeeded": False,
                        "written": False,
                        "skipped_idempotent": False,
                        "blocking_flags": [
                            "v8_13_invalid_canon_"
                            "reconciliation_write_result"
                        ],
                        "warning_flags": [],
                    }

                canon_fact_write_results.append(
                    dict(write_payload)
                )
                write_warning_flags = [
                    _clean_text(flag)
                    for flag in list(
                        write_payload.get(
                            "warning_flags",
                            [],
                        )
                        or []
                    )
                    if _clean_text(flag)
                ]
                canon_fact_write_warning_flags.extend(
                    write_warning_flags
                )

                if not bool(
                    write_payload.get(
                        "succeeded",
                        False,
                    )
                ):
                    write_blockers = [
                        _clean_text(flag)
                        for flag in list(
                            write_payload.get(
                                "blocking_flags",
                                [],
                            )
                            or []
                        )
                        if _clean_text(flag)
                    ]

                    return make_runtime_step_handler_result(
                        handler_id=(
                            CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID
                        ),
                        succeeded=False,
                        result_ref=(
                            CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF
                        ),
                        result_summary=(
                            "Canon reconciliation write "
                            "failed."
                        ),
                        called_live_provider=bool(
                            bridge_result.live_provider_used
                        ),
                        warning_flags=[
                            *list(
                                parsed_output.warning_flags
                            ),
                            *canon_fact_write_warning_flags,
                        ],
                        blocking_flags=(
                            write_blockers
                            or [
                                "v8_13_canon_"
                                "reconciliation_write_failed"
                            ]
                        ),
                        metadata=_metadata_payload(
                            prompt_result=prompt_result,
                            provider_bridge_result=(
                                bridge_result
                            ),
                            parsed_output=parsed_output,
                            extra={
                                "v5_45_decision_point": (
                                    "answer_synthesis"
                                ),
                                "blocked_reason": (
                                    "canon_reconciliation_"
                                    "write_failed"
                                ),
                                "v8_13_canon_fact_packet": dict(
                                    canon_fact_packet_payload
                                ),
                                "v8_13_reconciled_canon_records": list(
                                    reconciled_canon_records
                                ),
                                "v8_13_canon_fact_write_results": list(
                                    canon_fact_write_results
                                ),
                                "v8_13_canon_fact_write_failed_record": dict(
                                    reconciliation_record
                                ),
                            },
                        ),
                    )

        raw_answer_synthesis_response = (
            _provider_bridge_text(bridge_result)
            or _clean_text(getattr(parsed_output, "raw_text", ""))
            or parsed_output.parsed_text
        )
        domain_judgment_text = _extract_prefixed_line_text(
            raw_answer_synthesis_response,
            "JUDGMENT:",
        )
        synthesis_text = _extract_prefixed_line_text(
            raw_answer_synthesis_response,
            "SYNTHESIS:",
        )
        completion_text = _extract_prefixed_line_text(
            raw_answer_synthesis_response,
            "COMPLETE:",
        )
        completion_reason = _extract_prefixed_line_text(
            raw_answer_synthesis_response,
            "COMPLETION_REASON:",
        )
        loop_complete = bool(
            is_root_node
            and not organic_growth_active
            and completion_text.upper().startswith("YES")
        )

        answer_synthesis_text = (
            synthesis_text
            or parsed_output.parsed_text
            or _clean_text(raw_answer_synthesis_response)
        )

        return make_runtime_step_handler_result(
            handler_id=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID,
            succeeded=True,
            result_ref=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_RESULT_REF,
            result_summary=answer_synthesis_text,
            mutated_workflow=True,
            called_live_provider=bool(bridge_result.live_provider_used),
            created_runtime_tasks=False,
            mutated_runtime_topology=False,
            mutated_objective_tree_structure=False,
            started_recursive_execution=False,
            routed_or_controlled_judgment=False,
            warning_flags=[
                *list(prompt_result.warning_flags),
                *list(bridge_result.warning_flags),
                *list(parsed_output.warning_flags),
                *canon_fact_write_warning_flags,
            ],
            blocking_flags=[],
            metadata=_metadata_payload(
                prompt_result=prompt_result,
                provider_bridge_result=bridge_result,
                parsed_output=parsed_output,
                extra={
                    "v5_45_decision_point": "answer_synthesis",
                    "live_answer_synthesis_result_ref": CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_RESULT_REF,
                    "objective_interpretation": interpretation,
                    "child_results": list(child_results),
                    "answer_synthesis": answer_synthesis_text,
                    "domain_judgment_text": domain_judgment_text,
                    "v5_70_judgment_present": bool(domain_judgment_text),
                    "v5_70_is_middle_node": bool(is_middle_node),
                    "v5_70_domain_label": domain_label,
                    "v5_71_parallel_coherence_review": parallel_coherence_review,
                    "v5_71_parallel_coherence_review_present": bool(
                        parallel_coherence_review
                    ),
                    "v5_72_completion_evaluation_present": bool(
                        is_root_node and not organic_growth_active
                    ),
                    "v5_72_completion_text": completion_text,
                    "v5_72_1_completion_threshold_tightened": bool(
                        is_root_node and not organic_growth_active
                    ),
                    "v5_74_completion_semantics_updated": bool(
                        is_root_node and not organic_growth_active
                    ),
                    "v5_74_coverage_signal_used": bool(
                        getattr(
                            prompt_result.prompt_record,
                            "metadata",
                            {},
                        ).get("v5_74_coverage_signal_used")
                    ),
                    "v5_74_child_contribution_count_at_synthesis": len(
                        child_contribution_index
                    ),
                    "v6_9_1_organic_growth_active": bool(organic_growth_active),
                    "v6_9_1_organic_growth_active_source": (
                        organic_growth_active_source
                    ),
                    "v6_9_1_completion_suppressed": bool(
                        is_root_node and organic_growth_active
                    ),
                    "v6_9_1_completion_text_ignored": bool(
                        is_root_node
                        and organic_growth_active
                        and completion_text
                    ),
                    "v7_8_synthesis_packet": dict(synthesis_packet or {}),
                    "v7_8_synthesis_packet_present": bool(synthesis_packet),
                    "v7_8_children_block_included": bool(
                        getattr(
                            prompt_result.prompt_record,
                            "metadata",
                            {},
                        ).get("v7_8_children_block_included", False)
                    ),
                    "v7_8_siblings_block_included": bool(
                        getattr(
                            prompt_result.prompt_record,
                            "metadata",
                            {},
                        ).get("v7_8_siblings_block_included", False)
                    ),
                    "v7_8_children_count": int(
                        getattr(
                            prompt_result.prompt_record,
                            "metadata",
                            {},
                        ).get("v7_8_children_count", 0)
                        or 0
                    ),
                    "v7_8_siblings_count": int(
                        getattr(
                            prompt_result.prompt_record,
                            "metadata",
                            {},
                        ).get("v7_8_siblings_count", 0)
                        or 0
                    ),
                    "loop_complete": bool(loop_complete),
                    "loop_complete_reason": completion_reason,
                    "v8_13_canon_fact_packet": dict(
                        canon_fact_packet_payload
                    ),
                    "v8_13_canon_fact_packet_builder_present": (
                        canon_fact_packet_builder is not None
                    ),
                    "v8_13_canon_fact_reconciliation_writer_present": (
                        canon_fact_reconciliation_writer
                        is not None
                    ),
                    "v8_13_canon_candidate_count": (
                        canon_candidate_count
                    ),
                    "v8_13_canon_candidate_chars": (
                        canon_candidate_chars
                    ),
                    "v8_13_canon_synthesis_node_key": (
                        canon_synthesis_node_key
                    ),
                    "v8_13_canon_synthesis_node_depth": (
                        canon_synthesis_node_depth
                    ),
                    "v8_13_canon_synthesis_is_root": bool(
                        is_root_node
                    ),
                    "v8_13_synthesis_prompt_truncation_check": dict(
                        synthesis_truncation_check
                    ),
                    "v8_13_synthesis_prompt_truncation_checked": bool(
                        synthesis_truncation_check.get(
                            "checked",
                            False,
                        )
                    ),
                    "v8_13_synthesis_prompt_truncation_suspected": bool(
                        synthesis_truncation_check.get(
                            "truncation_suspected",
                            False,
                        )
                    ),
                    "v8_13_reconciled_canon_records": list(
                        reconciled_canon_records
                    ),
                    "v8_13_reconciled_canon_record_count": len(
                        reconciled_canon_records
                    ),
                    "v8_13_canon_fact_write_results": list(
                        canon_fact_write_results
                    ),
                    "v8_13_canon_fact_write_count": len(
                        canon_fact_write_results
                    ),
                    "v8_13_canon_fact_write_succeeded": bool(
                        len(canon_fact_write_results)
                        == len(reconciled_canon_records)
                    ),
                    "v8_13_canon_direct_children_only": True,
                    "v8_13_canon_sibling_fact_channel_used": False,
                    "v8_13_real_commitment_ids_model_visible": False,
                    "synthesis_ready_for_uphill_packet": True,
                },
            ),
        )

    return handler

def make_live_compound_artifact_handler(
    *,
    config: Optional[CrankshaftOllamaConfig] = None,
    fallback_handler: Optional[LiveFallbackHandler] = None,
    transport: Optional[ProviderGenerateTransport] = None,
    model_check_transport: Optional[ProviderModelCheckTransport] = None,
) -> ObjectiveAgentRuntimeStepHandler:
    """
    Build an executor-compatible compound_artifact handler.

    V5.68 sequential spread uses this after a child result returns so the
    parent can distill that result into the current compound artifact before
    routing to the next child.
    """

    active_config = config or make_default_ollama_config()

    def handler(step: Any) -> ObjectiveAgentRuntimeStepHandlerResult:
        if _clean_text(getattr(step, "step_type", "")) != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPOUND_ARTIFACT:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_BLOCKED_REF,
                result_summary=(
                    "Live compound artifact handler received a "
                    "non-compound_artifact step."
                ),
                called_live_provider=False,
                blocking_flags=["live_compound_artifact_wrong_step_type"],
                metadata=_metadata_payload(
                    extra={
                        "v5_45_decision_point": "compound_artifact",
                        "blocked_reason": "wrong_step_type",
                    },
                ),
            )

        if not active_config.enabled:
            if fallback_handler is not None:
                fallback_result = fallback_handler(step)

                metadata = dict(getattr(fallback_result, "metadata", {}) or {})
                metadata["v5_68_live_handler_delegated_to_stub"] = True
                metadata["live_provider_enabled"] = False
                metadata["compound_artifact_deferred"] = True

                return make_runtime_step_handler_result(
                    handler_id=getattr(
                        fallback_result,
                        "handler_id",
                        "v5_68_fallback_compound_artifact_stub_handler",
                    ),
                    succeeded=bool(getattr(fallback_result, "succeeded", False)),
                    result_ref=_clean_text(getattr(fallback_result, "result_ref", "")),
                    result_summary=_clean_text(
                        getattr(fallback_result, "result_summary", "")
                    ),
                    mutated_agent_registry=bool(
                        getattr(fallback_result, "mutated_agent_registry", False)
                    ),
                    mutated_leaf_registry=bool(
                        getattr(fallback_result, "mutated_leaf_registry", False)
                    ),
                    mutated_workflow=bool(
                        getattr(fallback_result, "mutated_workflow", False)
                    ),
                    mutated_node_metadata=bool(
                        getattr(fallback_result, "mutated_node_metadata", False)
                    ),
                    created_runtime_tasks=False,
                    mutated_runtime_topology=False,
                    mutated_objective_tree_structure=False,
                    started_recursive_execution=False,
                    called_live_provider=False,
                    routed_or_controlled_judgment=False,
                    warning_flags=list(getattr(fallback_result, "warning_flags", []) or []),
                    blocking_flags=list(getattr(fallback_result, "blocking_flags", []) or []),
                    metadata=metadata,
                )

            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_BLOCKED_REF,
                result_summary=(
                    "Live provider disabled and no fallback compound artifact "
                    "handler was supplied."
                ),
                called_live_provider=False,
                blocking_flags=["live_provider_disabled_no_fallback_handler"],
                metadata=_metadata_payload(
                    extra={
                        "v5_45_decision_point": "compound_artifact",
                        "blocked_reason": "live_provider_disabled_no_fallback_handler",
                    },
                ),
            )

        objective_node = _infer_objective_node_from_route_step(step)
        parent_node = _infer_parent_node_from_route_step(step)
        prior_compound = (
            _step_metadata_text(step, "spread_compound_artifact")
            or ""
        )
        child_result = (
            _step_metadata_text(step, "latest_child_result_text")
            or ""
        )
        child_label = (
            _step_metadata_text(step, "completed_child_label")
            or _step_metadata_text(step, "node_label")
            or "Child"
        )

        if not child_result:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_BLOCKED_REF,
                result_summary="Live compound artifact requires a child result.",
                called_live_provider=False,
                blocking_flags=["missing_child_result_for_compound_artifact"],
                metadata=_metadata_payload(
                    extra={
                        "v5_45_decision_point": "compound_artifact",
                        "blocked_reason": "missing_child_result_for_compound_artifact",
                        "step_metadata_keys": sorted(
                            list((getattr(step, "metadata", {}) or {}).keys())
                            if isinstance(getattr(step, "metadata", {}) or {}, dict)
                            else []
                        ),
                    },
                ),
            )

        prompt_result = build_compound_artifact_prompt(
            node=objective_node,
            parent_node=parent_node,
            prior_compound_artifact=prior_compound,
            new_child_result=child_result,
            child_label=child_label,
            distillation_cap=800,
        )
        prompt_blockers = validate_crankshaft_prompt_build_result(prompt_result)

        if prompt_blockers:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_BLOCKED_REF,
                result_summary="Live compound artifact prompt build failed.",
                called_live_provider=False,
                blocking_flags=[f"prompt:{flag}" for flag in prompt_blockers],
                warning_flags=list(prompt_result.warning_flags),
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    extra={
                        "v5_45_decision_point": "compound_artifact",
                        "blocked_reason": "prompt_build_failed",
                    },
                ),
            )

        bridge_result = call_provider_bridge(
            prompt=prompt_result.prompt_text,
            config=active_config,
            context={
                "v5_45_decision_point": "compound_artifact",
                "step_type": OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPOUND_ARTIFACT,
                "step_id": _clean_text(getattr(step, "step_id", "")),
                "node_id": objective_node.objective_node_id,
                "node_label": objective_node.label,
                "parent_node_id": getattr(parent_node, "objective_node_id", ""),
                "parent_node_label": getattr(parent_node, "label", ""),
                "prior_compound_artifact_len": len(prior_compound),
                "new_child_result_len": len(child_result),
                "distillation_cap": 800,
            },
            prompt_ref=(
                f"{_clean_text(getattr(step, 'step_id', 'live_compound_artifact'))}"
                "_compound_prompt"
            ),
            output_ref=(
                f"{_clean_text(getattr(step, 'step_id', 'live_compound_artifact'))}"
                "_compound_output"
            ),
            transport=transport,
            model_check_transport=model_check_transport,
        )
        bridge_blockers = validate_provider_bridge_result(bridge_result)

        if bridge_blockers:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_BLOCKED_REF,
                result_summary="Provider bridge result failed validation.",
                called_live_provider=bool(bridge_result.live_provider_used),
                blocking_flags=[
                    f"bridge_validation:{flag}"
                    for flag in bridge_blockers
                ],
                warning_flags=list(bridge_result.warning_flags),
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    provider_bridge_result=bridge_result,
                    extra={
                        "v5_45_decision_point": "compound_artifact",
                        "blocked_reason": "provider_bridge_validation_failed",
                    },
                ),
            )

        if bridge_result.status != CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_BLOCKED_REF,
                result_summary=f"Provider bridge returned {bridge_result.status}.",
                called_live_provider=bool(bridge_result.live_provider_used),
                blocking_flags=[
                    f"provider_bridge_status:{bridge_result.status}",
                    *list(bridge_result.blocking_flags),
                ],
                warning_flags=list(bridge_result.warning_flags),
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    provider_bridge_result=bridge_result,
                    extra={
                        "v5_45_decision_point": "compound_artifact",
                        "blocked_reason": "provider_bridge_non_success",
                    },
                ),
            )

        compound_text = _provider_bridge_text(bridge_result)[:800]

        if not compound_text:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_BLOCKED_REF,
                result_summary="Provider returned no compound artifact text.",
                called_live_provider=bool(bridge_result.live_provider_used),
                blocking_flags=["empty_compound_artifact_output"],
                warning_flags=list(bridge_result.warning_flags),
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    provider_bridge_result=bridge_result,
                    extra={
                        "v5_45_decision_point": "compound_artifact",
                        "blocked_reason": "empty_compound_artifact_output",
                    },
                ),
            )

        return make_runtime_step_handler_result(
            handler_id=CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_HANDLER_ID,
            succeeded=True,
            result_ref=CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_RESULT_REF,
            result_summary=compound_text,
            mutated_workflow=False,
            called_live_provider=bool(bridge_result.live_provider_used),
            created_runtime_tasks=False,
            mutated_runtime_topology=False,
            mutated_objective_tree_structure=False,
            started_recursive_execution=False,
            routed_or_controlled_judgment=False,
            warning_flags=[
                *list(prompt_result.warning_flags),
                *list(bridge_result.warning_flags),
            ],
            blocking_flags=[],
            metadata=_metadata_payload(
                prompt_result=prompt_result,
                provider_bridge_result=bridge_result,
                extra={
                    "v5_45_decision_point": "compound_artifact",
                    "live_compound_artifact_result_ref": (
                        CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_RESULT_REF
                    ),
                    "compound_artifact_text": compound_text,
                    "v5_68_compound_artifact_result": True,
                    "distillation_cap": 800,
                    "compound_artifact_len": len(compound_text),
                },
            ),
        )

    return handler

def make_live_coherence_review_handler(
    *,
    config: Optional[CrankshaftOllamaConfig] = None,
    fallback_handler: Optional[LiveFallbackHandler] = None,
    transport: Optional[ProviderGenerateTransport] = None,
    model_check_transport: Optional[ProviderModelCheckTransport] = None,
) -> ObjectiveAgentRuntimeStepHandler:
    """
    Build an executor-compatible coherence_review handler.

    V5.71 parallel spread uses this after all parallel children return so the
    parent can review their combined results before uphill synthesis.
    """
    active_config = config or make_default_ollama_config()

    def handler(step: Any) -> ObjectiveAgentRuntimeStepHandlerResult:
        if _clean_text(getattr(step, "step_type", "")) != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COHERENCE_REVIEW:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_COHERENCE_REVIEW_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_COHERENCE_REVIEW_BLOCKED_REF,
                result_summary=(
                    "Live coherence review handler received a "
                    "non-coherence_review step."
                ),
                called_live_provider=False,
                blocking_flags=["live_coherence_review_wrong_step_type"],
                metadata=_metadata_payload(
                    extra={
                        "v5_45_decision_point": "coherence_review",
                        "blocked_reason": "wrong_step_type",
                    },
                ),
            )

        if not active_config.enabled:
            if fallback_handler is not None:
                fallback_result = fallback_handler(step)

                metadata = dict(getattr(fallback_result, "metadata", {}) or {})
                metadata["v5_71_live_handler_delegated_to_stub"] = True
                metadata["live_provider_enabled"] = False
                metadata["coherence_review_deferred"] = True

                return make_runtime_step_handler_result(
                    handler_id=getattr(
                        fallback_result,
                        "handler_id",
                        "v5_71_fallback_coherence_review_stub_handler",
                    ),
                    succeeded=bool(getattr(fallback_result, "succeeded", False)),
                    result_ref=_clean_text(getattr(fallback_result, "result_ref", "")),
                    result_summary=_clean_text(
                        getattr(fallback_result, "result_summary", "")
                    ),
                    mutated_agent_registry=bool(
                        getattr(fallback_result, "mutated_agent_registry", False)
                    ),
                    mutated_leaf_registry=bool(
                        getattr(fallback_result, "mutated_leaf_registry", False)
                    ),
                    mutated_workflow=bool(
                        getattr(fallback_result, "mutated_workflow", False)
                    ),
                    mutated_node_metadata=bool(
                        getattr(fallback_result, "mutated_node_metadata", False)
                    ),
                    created_runtime_tasks=False,
                    mutated_runtime_topology=False,
                    mutated_objective_tree_structure=False,
                    started_recursive_execution=False,
                    called_live_provider=False,
                    routed_or_controlled_judgment=False,
                    warning_flags=list(getattr(fallback_result, "warning_flags", []) or []),
                    blocking_flags=list(getattr(fallback_result, "blocking_flags", []) or []),
                    metadata=metadata,
                )

            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_COHERENCE_REVIEW_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_COHERENCE_REVIEW_BLOCKED_REF,
                result_summary=(
                    "Live provider disabled and no fallback coherence review "
                    "handler was supplied."
                ),
                called_live_provider=False,
                blocking_flags=["live_provider_disabled_no_fallback_handler"],
                metadata=_metadata_payload(
                    extra={
                        "v5_45_decision_point": "coherence_review",
                        "blocked_reason": "live_provider_disabled_no_fallback_handler",
                    },
                ),
            )

        objective_node = _infer_objective_node_from_route_step(step)
        parent_node = _infer_parent_node_from_route_step(step)
        parallel_results_by_child = _step_metadata_dict(
            step,
            "parallel_results_by_child",
        )
        domain_label = (
            _step_metadata_text(step, "node_label")
            or _clean_text(getattr(objective_node, "label", ""))
        )

        prompt_result = build_coherence_review_prompt(
            node=objective_node,
            parent_node=parent_node,
            parallel_results_by_child=parallel_results_by_child,
            domain_label=domain_label,
        )
        prompt_blockers = validate_crankshaft_prompt_build_result(prompt_result)

        if prompt_blockers:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_COHERENCE_REVIEW_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_COHERENCE_REVIEW_BLOCKED_REF,
                result_summary="Live coherence review prompt build failed.",
                called_live_provider=False,
                blocking_flags=[f"prompt:{flag}" for flag in prompt_blockers],
                warning_flags=list(prompt_result.warning_flags),
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    extra={
                        "v5_45_decision_point": "coherence_review",
                        "blocked_reason": "prompt_build_failed",
                    },
                ),
            )

        bridge_result = call_provider_bridge(
            prompt=prompt_result.prompt_text,
            config=active_config,
            context={
                "v5_45_decision_point": "coherence_review",
                "step_type": OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COHERENCE_REVIEW,
                "step_id": _clean_text(getattr(step, "step_id", "")),
                "node_id": objective_node.objective_node_id,
                "node_label": objective_node.label,
                "parent_node_id": getattr(parent_node, "objective_node_id", ""),
                "parent_node_label": getattr(parent_node, "label", ""),
                "parallel_child_count": len(parallel_results_by_child),
            },
            prompt_ref=(
                f"{_clean_text(getattr(step, 'step_id', 'live_coherence_review'))}"
                "_coherence_review_prompt"
            ),
            output_ref=(
                f"{_clean_text(getattr(step, 'step_id', 'live_coherence_review'))}"
                "_coherence_review_output"
            ),
            transport=transport,
            model_check_transport=model_check_transport,
        )
        bridge_blockers = validate_provider_bridge_result(bridge_result)

        if bridge_blockers:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_COHERENCE_REVIEW_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_COHERENCE_REVIEW_BLOCKED_REF,
                result_summary="Provider bridge result failed validation.",
                called_live_provider=bool(bridge_result.live_provider_used),
                blocking_flags=[
                    f"bridge_validation:{flag}"
                    for flag in bridge_blockers
                ],
                warning_flags=list(bridge_result.warning_flags),
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    provider_bridge_result=bridge_result,
                    extra={
                        "v5_45_decision_point": "coherence_review",
                        "blocked_reason": "provider_bridge_validation_failed",
                    },
                ),
            )

        if bridge_result.status != CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_LIVE_COHERENCE_REVIEW_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_LIVE_COHERENCE_REVIEW_BLOCKED_REF,
                result_summary=f"Provider bridge returned {bridge_result.status}.",
                called_live_provider=bool(bridge_result.live_provider_used),
                blocking_flags=[
                    f"provider_bridge_status:{bridge_result.status}",
                    *list(bridge_result.blocking_flags),
                ],
                warning_flags=list(bridge_result.warning_flags),
                metadata=_metadata_payload(
                    prompt_result=prompt_result,
                    provider_bridge_result=bridge_result,
                    extra={
                        "v5_45_decision_point": "coherence_review",
                        "blocked_reason": "provider_bridge_non_success",
                    },
                ),
            )

        raw_response = _provider_bridge_text(bridge_result)
        coherence_status = _extract_prefixed_line_text(
            raw_response,
            "COHERENCE:",
        )
        conflicts_text = _extract_prefixed_line_text(
            raw_response,
            "CONFLICTS:",
        )
        gaps_text = _extract_prefixed_line_text(
            raw_response,
            "GAPS:",
        )
        judgment_text = _extract_prefixed_line_text(
            raw_response,
            "JUDGMENT:",
        )

        has_conflicts = bool(
            coherence_status.upper() == "CONFLICTS_DETECTED"
            or (
                conflicts_text
                and conflicts_text.upper() != "NONE"
            )
        )

        result_summary = (
            judgment_text
            or _clean_text(raw_response)
            or "Coherence review completed."
        )

        return make_runtime_step_handler_result(
            handler_id=CRANKSHAFT_LIVE_COHERENCE_REVIEW_HANDLER_ID,
            succeeded=True,
            result_ref=CRANKSHAFT_LIVE_COHERENCE_REVIEW_RESULT_REF,
            result_summary=result_summary,
            mutated_workflow=False,
            called_live_provider=bool(bridge_result.live_provider_used),
            created_runtime_tasks=False,
            mutated_runtime_topology=False,
            mutated_objective_tree_structure=False,
            started_recursive_execution=False,
            routed_or_controlled_judgment=False,
            warning_flags=[
                *list(prompt_result.warning_flags),
                *list(bridge_result.warning_flags),
            ],
            blocking_flags=[],
            metadata=_metadata_payload(
                prompt_result=prompt_result,
                provider_bridge_result=bridge_result,
                extra={
                    "v5_45_decision_point": "coherence_review",
                    "live_coherence_review_result_ref": (
                        CRANKSHAFT_LIVE_COHERENCE_REVIEW_RESULT_REF
                    ),
                    "coherence_status": coherence_status,
                    "conflicts_text": conflicts_text,
                    "gaps_text": gaps_text,
                    "coherence_judgment": result_summary,
                    "has_conflicts": has_conflicts,
                    "v5_71_coherence_review_result": True,
                    "v5_71_conflicts_detected": has_conflicts,
                    "parallel_child_count": len(parallel_results_by_child),
                },
            ),
        )

    return handler

def make_deterministic_consume_compound_artifact_handler() -> ObjectiveAgentRuntimeStepHandler:
    """
    Build an executor-compatible consume_compound_artifact handler.

    V5.68 carryforward performs the trusted spread-state update. This handler
    exists so the runtime executor/trace layer can mark the deterministic
    consume step as executed instead of blocking on a missing handler.
    """

    def handler(step: Any) -> ObjectiveAgentRuntimeStepHandlerResult:
        if _clean_text(getattr(step, "step_type", "")) != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COMPOUND_ARTIFACT:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_CONSUME_COMPOUND_ARTIFACT_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_CONSUME_COMPOUND_ARTIFACT_BLOCKED_REF,
                result_summary=(
                    "Consume compound artifact handler received a "
                    "non-consume_compound_artifact step."
                ),
                called_live_provider=False,
                blocking_flags=["consume_compound_artifact_wrong_step_type"],
                metadata={
                    "created_by": CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
                    "v5_68_decision_point": "consume_compound_artifact",
                    "blocked_reason": "wrong_step_type",
                },
            )

        return make_runtime_step_handler_result(
            handler_id=CRANKSHAFT_CONSUME_COMPOUND_ARTIFACT_HANDLER_ID,
            succeeded=True,
            result_ref=CRANKSHAFT_CONSUME_COMPOUND_ARTIFACT_RESULT_REF,
            result_summary=(
                "Deterministic stub consumed one compound artifact result "
                "into sequential spread carryforward state."
            ),
            mutated_agent_registry=False,
            mutated_leaf_registry=False,
            mutated_workflow=False,
            mutated_node_metadata=False,
            created_runtime_tasks=False,
            mutated_runtime_topology=False,
            mutated_objective_tree_structure=False,
            started_recursive_execution=False,
            called_live_provider=False,
            routed_or_controlled_judgment=False,
            warning_flags=[],
            blocking_flags=[],
            metadata={
                "created_by": CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
                "v5_68_decision_point": "consume_compound_artifact",
                "v5_68_consume_compound_artifact_result": True,
                "consumed": True,
                "compound_artifact_consumed": True,
                "candidate_material_only": False,
                "trusted_state_update_performed_by_carryforward": True,
            },
        )

    return handler

def make_deterministic_consume_coherence_review_handler() -> ObjectiveAgentRuntimeStepHandler:
    """
    Build an executor-compatible consume_coherence_review handler.

    V5.71 carryforward performs the trusted coherence-review consumption update.
    This handler exists so the runtime executor/trace layer can mark the
    deterministic consume step as executed instead of blocking on a missing
    handler.
    """
    def handler(step: Any) -> ObjectiveAgentRuntimeStepHandlerResult:
        if _clean_text(getattr(step, "step_type", "")) != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COHERENCE_REVIEW:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_CONSUME_COHERENCE_REVIEW_HANDLER_ID,
                succeeded=False,
                result_ref=CRANKSHAFT_CONSUME_COHERENCE_REVIEW_BLOCKED_REF,
                result_summary=(
                    "Consume coherence review handler received a "
                    "non-consume_coherence_review step."
                ),
                called_live_provider=False,
                blocking_flags=["consume_coherence_review_wrong_step_type"],
                metadata={
                    "created_by": CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
                    "v5_71_decision_point": "consume_coherence_review",
                    "blocked_reason": "wrong_step_type",
                },
            )

        return make_runtime_step_handler_result(
            handler_id=CRANKSHAFT_CONSUME_COHERENCE_REVIEW_HANDLER_ID,
            succeeded=True,
            result_ref=CRANKSHAFT_CONSUME_COHERENCE_REVIEW_RESULT_REF,
            result_summary=(
                "Deterministic stub consumed one coherence review result "
                "into parallel spread carryforward state."
            ),
            mutated_agent_registry=False,
            mutated_leaf_registry=False,
            mutated_workflow=False,
            mutated_node_metadata=False,
            created_runtime_tasks=False,
            mutated_runtime_topology=False,
            mutated_objective_tree_structure=False,
            started_recursive_execution=False,
            called_live_provider=False,
            routed_or_controlled_judgment=False,
            warning_flags=[],
            blocking_flags=[],
            metadata={
                "created_by": CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
                "v5_71_decision_point": "consume_coherence_review",
                "deterministic_consume_handler": True,
                "coherence_review_consumed": True,
            },
        )

    return handler

def build_live_leaf_execution_handler_report(
    *,
    config: Optional[CrankshaftOllamaConfig] = None,
    fallback_handler: Optional[LiveFallbackHandler] = None,
    transport: Optional[ProviderGenerateTransport] = None,
    model_check_transport: Optional[ProviderModelCheckTransport] = None,
) -> CrankshaftLiveLeafExecutionHandlerReport:
    active_config = config or make_default_ollama_config()

    return CrankshaftLiveLeafExecutionHandlerReport(
        version=CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
        report_kind="crankshaft_live_leaf_execution_handler_report",
        built=True,
        handler_id=CRANKSHAFT_LIVE_LEAF_EXECUTION_HANDLER_ID,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
        live_provider_enabled=bool(active_config.enabled),
        fallback_handler_present=fallback_handler is not None,
        generate_transport_injected=transport is not None,
        model_check_transport_injected=model_check_transport is not None,
        metadata={
            "v5_45_slice": "V5.45.3",
            "provider_bridge_entrypoint": "call_provider_bridge",
            "prompt_builder_entrypoint": "build_leaf_execution_prompt",
            "output_parser_entrypoint": "parse_agent_output",
        },
    )

def build_live_objective_interpretation_handler_report(
    *,
    config: Optional[CrankshaftOllamaConfig] = None,
    fallback_handler: Optional[LiveFallbackHandler] = None,
    transport: Optional[ProviderGenerateTransport] = None,
    model_check_transport: Optional[ProviderModelCheckTransport] = None,
) -> CrankshaftLiveObjectiveInterpretationHandlerReport:
    active_config = config or make_default_ollama_config()

    return CrankshaftLiveObjectiveInterpretationHandlerReport(
        version=CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
        report_kind="crankshaft_live_objective_interpretation_handler_report",
        built=True,
        handler_id=CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_HANDLER_ID,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        live_provider_enabled=bool(active_config.enabled),
        fallback_handler_present=fallback_handler is not None,
        generate_transport_injected=transport is not None,
        model_check_transport_injected=model_check_transport is not None,
        metadata={
            "v5_45_slice": "V5.45.4",
            "provider_bridge_entrypoint": "call_provider_bridge",
            "prompt_builder_entrypoint": "build_objective_interpretation_prompt",
            "output_parser_entrypoint": "parse_agent_output",
            "child_proposal_deferred_to": "V5.45.5",
        },
    )

def build_live_child_proposal_handler_report(
    *,
    config: Optional[CrankshaftOllamaConfig] = None,
    fallback_handler: Optional[LiveFallbackHandler] = None,
    transport: Optional[ProviderGenerateTransport] = None,
    model_check_transport: Optional[ProviderModelCheckTransport] = None,
) -> CrankshaftLiveChildProposalHandlerReport:
    active_config = config or make_default_ollama_config()

    return CrankshaftLiveChildProposalHandlerReport(
        version=CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
        report_kind="crankshaft_live_child_proposal_handler_report",
        built=True,
        handler_id=CRANKSHAFT_LIVE_CHILD_PROPOSAL_HANDLER_ID,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        live_provider_enabled=bool(active_config.enabled),
        fallback_handler_present=fallback_handler is not None,
        generate_transport_injected=transport is not None,
        model_check_transport_injected=model_check_transport is not None,
        metadata={
            "v5_45_slice": "V5.45.5",
            "provider_bridge_entrypoint": "call_provider_bridge",
            "prompt_builder_entrypoint": "build_child_proposal_prompt",
            "output_parser_entrypoint": "parse_agent_output",
            "answer_synthesis_deferred_to": "V5.45.6",
        },
    )

def build_live_answer_synthesis_handler_report(
    *,
    config: Optional[CrankshaftOllamaConfig] = None,
    fallback_handler: Optional[LiveFallbackHandler] = None,
    transport: Optional[ProviderGenerateTransport] = None,
    model_check_transport: Optional[ProviderModelCheckTransport] = None,
) -> CrankshaftLiveAnswerSynthesisHandlerReport:
    active_config = config or make_default_ollama_config()

    return CrankshaftLiveAnswerSynthesisHandlerReport(
        version=CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION,
        report_kind="crankshaft_live_answer_synthesis_handler_report",
        built=True,
        handler_id=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
        live_provider_enabled=bool(active_config.enabled),
        fallback_handler_present=fallback_handler is not None,
        generate_transport_injected=transport is not None,
        model_check_transport_injected=model_check_transport is not None,
        metadata={
            "v5_45_slice": "V5.45.6",
            "provider_bridge_entrypoint": "call_provider_bridge",
            "prompt_builder_entrypoint": "build_answer_synthesis_prompt",
            "output_parser_entrypoint": "parse_agent_output",
            "diagnostic_panel_live_call_section_deferred_to": "V5.45.7",
        },
    )


def validate_live_answer_synthesis_handler_report(
    report: Optional[CrankshaftLiveAnswerSynthesisHandlerReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_live_answer_synthesis_handler_report"]

    if report.version != CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION:
        blockers.append("invalid_live_agent_handler_version")

    if not report.built:
        blockers.append("live_answer_synthesis_handler_not_built")

    if report.handler_id != CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID:
        blockers.append("invalid_live_answer_synthesis_handler_id")

    if report.step_type != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL:
        blockers.append("live_answer_synthesis_must_target_answer_uphill")

    required_true_flags = {
        "handler_callable": report.handler_callable,
        "uses_prompt_builder": report.uses_prompt_builder,
        "uses_provider_bridge": report.uses_provider_bridge,
        "uses_output_parser": report.uses_output_parser,
        "falls_back_to_stub_when_disabled": report.falls_back_to_stub_when_disabled,
        "answer_synthesis_only": report.answer_synthesis_only,
        "requires_objective_interpretation_candidate": report.requires_objective_interpretation_candidate,
        "requires_child_or_leaf_results": report.requires_child_or_leaf_results,
        "leaf_execution_already_available": report.leaf_execution_already_available,
        "objective_interpretation_already_available": report.objective_interpretation_already_available,
        "child_proposal_already_available": report.child_proposal_already_available,
        "no_new_backbone_stage": report.no_new_backbone_stage,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"live_answer_synthesis_requires_{flag_name}")

    forbidden_true_flags = {
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"live_answer_synthesis_may_not_{flag_name}")

    blockers.extend(report.blocking_flags)

    return blockers

def validate_live_child_proposal_handler_report(
    report: Optional[CrankshaftLiveChildProposalHandlerReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_live_child_proposal_handler_report"]

    if report.version != CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION:
        blockers.append("invalid_live_agent_handler_version")

    if not report.built:
        blockers.append("live_child_proposal_handler_not_built")

    if report.handler_id != CRANKSHAFT_LIVE_CHILD_PROPOSAL_HANDLER_ID:
        blockers.append("invalid_live_child_proposal_handler_id")

    if report.step_type != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION:
        blockers.append("live_child_proposal_must_target_route_child_question")

    required_true_flags = {
        "handler_callable": report.handler_callable,
        "uses_prompt_builder": report.uses_prompt_builder,
        "uses_provider_bridge": report.uses_provider_bridge,
        "uses_output_parser": report.uses_output_parser,
        "falls_back_to_stub_when_disabled": report.falls_back_to_stub_when_disabled,
        "child_proposal_only": report.child_proposal_only,
        "requires_objective_interpretation_candidate": report.requires_objective_interpretation_candidate,
        "leaf_execution_already_available": report.leaf_execution_already_available,
        "objective_interpretation_already_available": report.objective_interpretation_already_available,
        "answer_synthesis_deferred": report.answer_synthesis_deferred,
        "no_new_backbone_stage": report.no_new_backbone_stage,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"live_child_proposal_requires_{flag_name}")

    forbidden_true_flags = {
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"live_child_proposal_may_not_{flag_name}")

    blockers.extend(report.blocking_flags)

    return blockers

def validate_live_objective_interpretation_handler_report(
    report: Optional[CrankshaftLiveObjectiveInterpretationHandlerReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_live_objective_interpretation_handler_report"]

    if report.version != CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION:
        blockers.append("invalid_live_agent_handler_version")

    if not report.built:
        blockers.append("live_objective_interpretation_handler_not_built")

    if report.handler_id != CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_HANDLER_ID:
        blockers.append("invalid_live_objective_interpretation_handler_id")

    if report.step_type != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION:
        blockers.append("live_objective_interpretation_must_target_route_child_question")

    required_true_flags = {
        "handler_callable": report.handler_callable,
        "uses_prompt_builder": report.uses_prompt_builder,
        "uses_provider_bridge": report.uses_provider_bridge,
        "uses_output_parser": report.uses_output_parser,
        "falls_back_to_stub_when_disabled": report.falls_back_to_stub_when_disabled,
        "objective_interpretation_only": report.objective_interpretation_only,
        "leaf_execution_already_available": report.leaf_execution_already_available,
        "child_proposal_deferred": report.child_proposal_deferred,
        "answer_synthesis_deferred": report.answer_synthesis_deferred,
        "no_new_backbone_stage": report.no_new_backbone_stage,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"live_objective_interpretation_requires_{flag_name}")

    forbidden_true_flags = {
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"live_objective_interpretation_may_not_{flag_name}")

    blockers.extend(report.blocking_flags)

    return blockers

def validate_live_leaf_execution_handler_report(
    report: Optional[CrankshaftLiveLeafExecutionHandlerReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_live_leaf_execution_handler_report"]

    if report.version != CRANKSHAFT_LIVE_AGENT_HANDLER_VERSION:
        blockers.append("invalid_live_agent_handler_version")

    if not report.built:
        blockers.append("live_leaf_execution_handler_not_built")

    if report.handler_id != CRANKSHAFT_LIVE_LEAF_EXECUTION_HANDLER_ID:
        blockers.append("invalid_live_leaf_execution_handler_id")

    if report.step_type != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF:
        blockers.append("live_leaf_handler_must_target_execute_leaf")

    required_true_flags = {
        "handler_callable": report.handler_callable,
        "uses_prompt_builder": report.uses_prompt_builder,
        "uses_provider_bridge": report.uses_provider_bridge,
        "uses_output_parser": report.uses_output_parser,
        "falls_back_to_stub_when_disabled": report.falls_back_to_stub_when_disabled,
        "leaf_execution_only": report.leaf_execution_only,
        "parent_interpretation_deferred": report.parent_interpretation_deferred,
        "child_proposal_deferred": report.child_proposal_deferred,
        "answer_synthesis_deferred": report.answer_synthesis_deferred,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"live_leaf_handler_requires_{flag_name}")

    forbidden_true_flags = {
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"live_leaf_handler_may_not_{flag_name}")

    blockers.extend(report.blocking_flags)

    return blockers