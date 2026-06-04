from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4

from objective_agent import (
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_READY,
    OBJECTIVE_AGENT_STOP_REASON_BLOCKED,
    OBJECTIVE_AGENT_STOP_REASON_READY,
    ObjectiveAgentState,
    objective_agent_state_with_cycle_record,
)
from objective_agent_chainmail_context import (
    ObjectiveAgentChainmailContext,
    build_objective_agent_chainmail_context,
    build_objective_agent_provider_request_from_chainmail_context,
)
from objective_agent_provider_contract import (
    OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
    OBJECTIVE_AGENT_DECISION_BLOCKED,
    OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD,
    OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
    OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
    ObjectiveAgentProviderProfile,
    ObjectiveAgentProviderResponse,
    ObjectiveAgentStructuredResult,
    validate_objective_agent_provider_response,
    validate_objective_agent_structured_result,
)
from objective_agent_provider_runtime import (
    OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION,
    ObjectiveAgentProviderAdapter,
    execute_objective_agent_provider_request,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    refresh_objective_agent_node_metadata_from_registry,
    update_objective_agent_state_in_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.17.4
# OBJECTIVEAGENT BEHAVIOR CYCLE RESULT APPLICATION
# ============================================================
#
# Purpose:
# - Run one provider-backed ObjectiveAgent behavior cycle using the V5.17
#   provider abstraction.
# - Build chainmail context.
# - Build provider request.
# - Execute provider adapter.
# - Apply structured provider result to ObjectiveAgentState.
# - Refresh lightweight ObjectiveTree node metadata.
#
# Boundary:
# - Provider result application only.
# - Default adapter remains deterministic/local.
# - No live Ollama/provider call unless a caller explicitly passes such adapter later.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No parent/root synthesis generation.
# - No old parent_synthesis.py / upward_synthesis.py attachment.
# - No autonomous traversal.
# - No Judgment routing/control.


OBJECTIVE_AGENT_BEHAVIOR_CYCLE_VERSION = (
    "v5_17_4_objective_agent_behavior_cycle_result_application"
)

OBJECTIVE_AGENT_BEHAVIOR_ARTIFACT_KIND = "objective_agent_behavior_artifact"

OBJECTIVE_AGENT_BEHAVIOR_STATUS_RESULT_APPLIED = "provider_result_applied"


@dataclass(frozen=True)
class ObjectiveAgentBehaviorCycleResult:
    version: str
    ran: bool

    tree_id: str
    objective_node_id: str
    objective_node_label: str

    agent_id: str = ""
    status_before: str = ""
    status_after: str = ""
    stop_reason: str = ""

    cycle_index: int = 0

    provider_runtime_version: str = OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION
    provider_kind: str = ""
    provider_name: str = ""
    model_name: str = ""

    decision_type: str = ""
    next_recommended_action: str = ""
    confidence: float = 0.0

    artifact_ref: str = ""
    artifact_title: str = ""
    artifact_summary: str = ""
    packet_ready_summary: str = ""

    leaf_request_count: int = 0
    human_question_count: int = 0
    blocker_count: int = 0

    context_built: bool = False
    provider_request_built: bool = False
    provider_executed: bool = False
    structured_result_applied: bool = False
    node_metadata_refreshed: bool = False

    updated_state: Optional[ObjectiveAgentState] = None
    structured_result: Optional[ObjectiveAgentStructuredResult] = None
    provider_response: Optional[ObjectiveAgentProviderResponse] = None
    context: Optional[ObjectiveAgentChainmailContext] = None

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.updated_state is not None:
            payload["updated_state"] = self.updated_state.to_dict()

        if self.structured_result is not None:
            payload["structured_result"] = self.structured_result.to_dict()

        if self.provider_response is not None:
            payload["provider_response"] = self.provider_response.to_dict()

        if self.context is not None:
            payload["context"] = self.context.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _node_label(tree: Any, node_id: str) -> str:
    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ""

    if node_id not in tree.nodes_by_id:
        return ""

    node = tree.get_node(node_id)

    return _clean_text(getattr(node, "label", "")) or node_id


def _make_behavior_artifact_ref(
    *,
    objective_node_id: str,
    cycle_index: int,
) -> str:
    node_id = _clean_text(objective_node_id) or "missing_node"

    return (
        f"behavior_agent_artifact_{node_id}_"
        f"cycle_{cycle_index}_{uuid4().hex[:8]}"
    )


def _blocked_result(
    *,
    tree: Any = None,
    objective_node_id: str = "",
    objective_node_label: str = "",
    agent_id: str = "",
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentBehaviorCycleResult:
    cleaned_node_id = _clean_text(objective_node_id)

    return ObjectiveAgentBehaviorCycleResult(
        version=OBJECTIVE_AGENT_BEHAVIOR_CYCLE_VERSION,
        ran=False,
        tree_id=_tree_id(tree),
        objective_node_id=cleaned_node_id,
        objective_node_label=(
            _clean_text(objective_node_label)
            or _node_label(tree, cleaned_node_id)
        ),
        agent_id=agent_id,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def _artifact_text_from_structured_result(
    structured_result: ObjectiveAgentStructuredResult,
) -> str:
    lines = []

    if structured_result.artifact_title:
        lines.extend(["Title:", structured_result.artifact_title, ""])

    if structured_result.artifact_summary:
        lines.extend(["Summary:", structured_result.artifact_summary, ""])

    if structured_result.artifact_text:
        lines.extend(["Artifact:", structured_result.artifact_text, ""])

    if structured_result.packet_ready_summary:
        lines.extend(
            [
                "Packet-ready summary:",
                structured_result.packet_ready_summary,
                "",
            ]
        )

    if structured_result.notes_for_parent:
        lines.extend(["Notes for parent:", structured_result.notes_for_parent, ""])

    if structured_result.notes_for_siblings:
        lines.extend(["Notes for siblings:", structured_result.notes_for_siblings, ""])

    if structured_result.leaf_requests:
        lines.append("Leaf requests:")
        for request in structured_result.leaf_requests:
            lines.append(f"- {request.label}: {request.instruction}")
        lines.append("")

    if structured_result.questions_for_human:
        lines.append("Questions for human:")
        for question in structured_result.questions_for_human:
            lines.append(f"- {question.question}")
        lines.append("")

    if structured_result.blockers:
        lines.append("Blockers:")
        for blocker in structured_result.blockers:
            lines.append(f"- {blocker}")
        lines.append("")

    return "\n".join(lines).strip()


def _cycle_note_from_structured_result(
    *,
    node_label: str,
    structured_result: ObjectiveAgentStructuredResult,
) -> str:
    return (
        f"{node_label} applied provider structured result: "
        f"{structured_result.decision_type} -> "
        f"{structured_result.next_recommended_action}."
    )


def apply_structured_provider_result_to_agent_state(
    *,
    agent_state: ObjectiveAgentState,
    structured_result: ObjectiveAgentStructuredResult,
    objective_node_label: str,
    objective_node_id: str,
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> ObjectiveAgentState:
    """
    Apply one structured provider result to ObjectiveAgentState.

    This is state application only. It records artifacts, provider decisions,
    leaf request drafts, human questions, blockers, and self-check metadata.
    It does not create leaf tasks or ask the human directly.
    """

    result_validation = validate_objective_agent_structured_result(structured_result)

    actual_started_at = _clean_text(started_at) or _utc_now_iso()
    actual_completed_at = _clean_text(completed_at) or actual_started_at

    node_label = _clean_text(objective_node_label) or agent_state.node_label
    node_id = _clean_text(objective_node_id) or agent_state.node_id

    blocking_flags = list(result_validation.blocking_flags)
    warning_flags = list(result_validation.warning_flags)

    status_after = (
        OBJECTIVE_AGENT_STATUS_READY
        if result_validation.is_valid
        and structured_result.decision_type != OBJECTIVE_AGENT_DECISION_BLOCKED
        else OBJECTIVE_AGENT_STATUS_BLOCKED
    )

    stop_reason = (
        OBJECTIVE_AGENT_STOP_REASON_READY
        if status_after == OBJECTIVE_AGENT_STATUS_READY
        else OBJECTIVE_AGENT_STOP_REASON_BLOCKED
    )

    next_cycle_index = int(agent_state.cycle_index or 0) + 1
    artifact_ref = _make_behavior_artifact_ref(
        objective_node_id=node_id,
        cycle_index=next_cycle_index,
    )

    artifact_text = _artifact_text_from_structured_result(structured_result)
    cycle_note = _cycle_note_from_structured_result(
        node_label=node_label,
        structured_result=structured_result,
    )

    produced_refs: list[str] = []

    if artifact_text:
        produced_refs.append(artifact_ref)

    created_leaf_refs: list[str] = []

    for index, leaf_request in enumerate(structured_result.leaf_requests):
        label_slug = (
            _clean_text(leaf_request.label)
            .lower()
            .replace(" ", "_")
            .replace("/", "_")
            .replace("-", "_")
        )
        label_slug = label_slug or f"leaf_request_{index}"
        created_leaf_refs.append(
            f"draft_leaf_request_{node_id}_{label_slug}_{index}"
        )

    updated_state = objective_agent_state_with_cycle_record(
        agent_state,
        status_after=status_after,
        stop_reason=stop_reason,
        cycle_note=cycle_note,
        produced_artifact_refs=produced_refs,
        consumed_leaf_refs=[],
        created_leaf_refs=created_leaf_refs,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        started_at=actual_started_at,
        completed_at=actual_completed_at,
    )

    local_state_summary = (
        structured_result.artifact_summary
        or structured_result.packet_ready_summary
        or structured_result.notes_for_parent
        or cycle_note
    )

    updated_state = replace(
        updated_state,
        local_state_summary=local_state_summary,
        latest_agent_artifact_ref=(
            artifact_ref
            if artifact_text
            else updated_state.latest_agent_artifact_ref
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            **dict(updated_state.metadata),
            "behavior_cycle_version": OBJECTIVE_AGENT_BEHAVIOR_CYCLE_VERSION,
            "behavior_status": OBJECTIVE_AGENT_BEHAVIOR_STATUS_RESULT_APPLIED,
            "behavior_artifact_kind": OBJECTIVE_AGENT_BEHAVIOR_ARTIFACT_KIND,
            "provider_decision_type": structured_result.decision_type,
            "provider_next_recommended_action": (
                structured_result.next_recommended_action
            ),
            "provider_confidence": structured_result.confidence,
            "provider_artifact_title": structured_result.artifact_title,
            "provider_artifact_summary": structured_result.artifact_summary,
            "provider_artifact_text": structured_result.artifact_text,
            "provider_artifact_ref": artifact_ref if artifact_text else "",
            "provider_packet_ready_summary": (
                structured_result.packet_ready_summary
            ),
            "provider_notes_for_parent": structured_result.notes_for_parent,
            "provider_notes_for_siblings": structured_result.notes_for_siblings,
            "provider_leaf_request_count": len(structured_result.leaf_requests),
            "provider_leaf_request_drafts": [
                request.to_dict()
                for request in structured_result.leaf_requests
            ],
            "provider_human_question_count": len(
                structured_result.questions_for_human
            ),
            "provider_human_questions": [
                question.to_dict()
                for question in structured_result.questions_for_human
            ],
            "provider_blockers": list(structured_result.blockers),
            "provider_self_check": (
                structured_result.self_check.to_dict()
                if structured_result.self_check is not None
                else {}
            ),
            "provider_raw_model_text": structured_result.raw_model_text,
            "structured_result_payload": structured_result.to_dict(),
            "does_not_execute_leaf_task": True,
            "does_not_create_runtime_task": True,
            "does_not_mutate_runtime_topology": True,
        },
    )

    return updated_state


def run_objective_agent_behavior_cycle(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    objective_node_id: str,
    provider_profile: Optional[ObjectiveAgentProviderProfile] = None,
    adapter: Optional[ObjectiveAgentProviderAdapter] = None,
    allowed_decision_types: Optional[list[str]] = None,
    request_id: Optional[str] = None,
    request_note: str = "",
    max_calls: int = 1,
    max_steps: int = 1,
    max_tokens: int = 0,
    temperature: float = 0.2,
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentBehaviorCycleResult]:
    """
    Run one ObjectiveAgent behavior cycle through provider abstraction.

    Default execution path uses deterministic provider adapter from V5.17.3.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_node_id = _clean_text(objective_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, _blocked_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            message="Cannot run behavior cycle: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_node_id not in tree.nodes_by_id:
        return registry, _blocked_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            message="Cannot run behavior cycle: objective node missing.",
            blocking_flags=["objective_node_missing"],
        )

    node_label = _node_label(tree, cleaned_node_id)
    actual_started_at = _clean_text(started_at) or _utc_now_iso()
    actual_completed_at = _clean_text(completed_at) or actual_started_at

    registry, context_result = build_objective_agent_chainmail_context(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_node_id,
        allowed_decision_types=allowed_decision_types,
        bind_agent_if_missing=True,
        created_at=actual_started_at,
        bound_at=actual_started_at,
    )

    if not context_result.built or context_result.context is None:
        return registry, _blocked_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            agent_id=context_result.agent_id,
            message="Cannot run behavior cycle: chainmail context failed.",
            warning_flags=list(context_result.warning_flags),
            blocking_flags=list(context_result.blocking_flags),
        )

    state_before = get_objective_agent_state_for_node(registry, cleaned_node_id)

    if state_before is None:
        return registry, _blocked_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            message="Cannot run behavior cycle: agent state missing after context build.",
            blocking_flags=["missing_agent_state_after_context_build"],
        )

    provider_request = build_objective_agent_provider_request_from_chainmail_context(
        context=context_result.context,
        provider_profile=provider_profile,
        request_id=request_id,
        max_calls=max_calls,
        max_steps=max_steps,
        max_tokens=max_tokens,
        temperature=temperature,
    )

    if request_note:
        provider_request = replace(
            provider_request,
            request_note=request_note,
        )

    provider_execution = execute_objective_agent_provider_request(
        request=provider_request,
        adapter=adapter,
    )

    provider_response = provider_execution.response

    if provider_response is None:
        return registry, _blocked_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            agent_id=state_before.agent_id,
            message="Cannot run behavior cycle: provider returned no response.",
            warning_flags=list(provider_execution.warning_flags),
            blocking_flags=list(
                provider_execution.blocking_flags
                or ["missing_provider_response"]
            ),
        )

    response_validation = validate_objective_agent_provider_response(
        provider_response
    )

    if (
        not provider_execution.executed
        or not response_validation.is_valid
        or provider_response.structured_result is None
    ):
        blocked_state = objective_agent_state_with_cycle_record(
            state_before,
            status_after=OBJECTIVE_AGENT_STATUS_BLOCKED,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_BLOCKED,
            cycle_note="ObjectiveAgent behavior cycle blocked by provider response.",
            produced_artifact_refs=[],
            consumed_leaf_refs=[],
            created_leaf_refs=[],
            warning_flags=[
                *provider_execution.warning_flags,
                *response_validation.warning_flags,
            ],
            blocking_flags=[
                *provider_execution.blocking_flags,
                *response_validation.blocking_flags,
            ] or ["provider_response_not_applicable"],
            started_at=actual_started_at,
            completed_at=actual_completed_at,
        )

        blocked_state = replace(
            blocked_state,
            metadata={
                **dict(blocked_state.metadata),
                "behavior_cycle_version": OBJECTIVE_AGENT_BEHAVIOR_CYCLE_VERSION,
                "provider_runtime_version": provider_execution.version,
                "provider_execution_failed": True,
                "provider_response_payload": provider_response.to_dict(),
            },
        )

        registry = update_objective_agent_state_in_registry(
            registry=registry,
            state=blocked_state,
        )

        refresh_result = refresh_objective_agent_node_metadata_from_registry(
            tree=tree,
            registry=registry,
            objective_node_id=cleaned_node_id,
            bound_at=actual_completed_at,
        )

        return registry, ObjectiveAgentBehaviorCycleResult(
            version=OBJECTIVE_AGENT_BEHAVIOR_CYCLE_VERSION,
            ran=False,
            tree_id=_tree_id(tree),
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            agent_id=blocked_state.agent_id,
            status_before=state_before.status,
            status_after=blocked_state.status,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_BLOCKED,
            cycle_index=blocked_state.cycle_index,
            provider_kind=provider_response.provider_profile.provider_kind,
            provider_name=provider_response.provider_profile.provider_name,
            model_name=provider_response.provider_profile.model_name,
            context_built=True,
            provider_request_built=True,
            provider_executed=provider_execution.executed,
            structured_result_applied=False,
            node_metadata_refreshed=refresh_result.bound,
            updated_state=blocked_state,
            provider_response=provider_response,
            context=context_result.context,
            message="Behavior cycle blocked: provider response could not be applied.",
            warning_flags=[
                *provider_execution.warning_flags,
                *response_validation.warning_flags,
            ],
            blocking_flags=[
                *provider_execution.blocking_flags,
                *response_validation.blocking_flags,
            ] or ["provider_response_not_applicable"],
        )

    structured_result = provider_response.structured_result

    updated_state = apply_structured_provider_result_to_agent_state(
        agent_state=state_before,
        structured_result=structured_result,
        objective_node_label=node_label,
        objective_node_id=cleaned_node_id,
        started_at=actual_started_at,
        completed_at=actual_completed_at,
    )

    updated_state = replace(
        updated_state,
        metadata={
            **dict(updated_state.metadata),
            "provider_runtime_version": provider_execution.version,
            "provider_kind": provider_response.provider_profile.provider_kind,
            "provider_name": provider_response.provider_profile.provider_name,
            "provider_model_name": provider_response.provider_profile.model_name,
            "provider_response_payload": provider_response.to_dict(),
        },
    )

    registry = update_objective_agent_state_in_registry(
        registry=registry,
        state=updated_state,
    )

    refresh_result = refresh_objective_agent_node_metadata_from_registry(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_node_id,
        bound_at=actual_completed_at,
    )

    node = tree.get_node(cleaned_node_id)
    metadata = getattr(node, "metadata", {}) or {}
    agent_metadata = metadata.get("v5_16_objective_agent", {})

    if isinstance(agent_metadata, dict):
        agent_metadata["behavior_cycle_version"] = OBJECTIVE_AGENT_BEHAVIOR_CYCLE_VERSION
        agent_metadata["provider_decision_type"] = structured_result.decision_type
        agent_metadata["provider_next_recommended_action"] = (
            structured_result.next_recommended_action
        )
        agent_metadata["provider_confidence"] = structured_result.confidence
        agent_metadata["provider_leaf_request_count"] = len(
            structured_result.leaf_requests
        )
        agent_metadata["provider_human_question_count"] = len(
            structured_result.questions_for_human
        )
        agent_metadata["provider_packet_ready_summary"] = (
            structured_result.packet_ready_summary
        )
        metadata["v5_16_objective_agent"] = agent_metadata
        node.metadata = metadata

    registry_validation = validate_objective_agent_registry(registry)

    ran = (
        refresh_result.bound
        and registry_validation.is_valid
        and updated_state.status == OBJECTIVE_AGENT_STATUS_READY
    )

    artifact_ref = _clean_text(
        updated_state.metadata.get("provider_artifact_ref", "")
    )

    return registry, ObjectiveAgentBehaviorCycleResult(
        version=OBJECTIVE_AGENT_BEHAVIOR_CYCLE_VERSION,
        ran=ran,
        tree_id=_tree_id(tree),
        objective_node_id=cleaned_node_id,
        objective_node_label=node_label,
        agent_id=updated_state.agent_id,
        status_before=state_before.status,
        status_after=updated_state.status,
        stop_reason=(
            OBJECTIVE_AGENT_STOP_REASON_READY
            if updated_state.status == OBJECTIVE_AGENT_STATUS_READY
            else OBJECTIVE_AGENT_STOP_REASON_BLOCKED
        ),
        cycle_index=updated_state.cycle_index,
        provider_kind=provider_response.provider_profile.provider_kind,
        provider_name=provider_response.provider_profile.provider_name,
        model_name=provider_response.provider_profile.model_name,
        decision_type=structured_result.decision_type,
        next_recommended_action=structured_result.next_recommended_action,
        confidence=structured_result.confidence,
        artifact_ref=artifact_ref,
        artifact_title=structured_result.artifact_title,
        artifact_summary=structured_result.artifact_summary,
        packet_ready_summary=structured_result.packet_ready_summary,
        leaf_request_count=len(structured_result.leaf_requests),
        human_question_count=len(structured_result.questions_for_human),
        blocker_count=len(structured_result.blockers),
        context_built=True,
        provider_request_built=True,
        provider_executed=provider_execution.executed,
        structured_result_applied=True,
        node_metadata_refreshed=refresh_result.bound,
        updated_state=updated_state,
        structured_result=structured_result,
        provider_response=provider_response,
        context=context_result.context,
        message=(
            f"{node_label} behavior cycle applied provider result "
            f"{structured_result.decision_type}."
        ),
        warning_flags=[
            *provider_execution.warning_flags,
            *registry_validation.warning_flags,
        ],
        blocking_flags=list(registry_validation.blocking_flags),
    )


def format_objective_agent_behavior_cycle_result(
    result: ObjectiveAgentBehaviorCycleResult,
) -> str:
    lines = [
        "OBJECTIVE AGENT BEHAVIOR CYCLE RESULT",
        "=====================================",
        f"Version: {result.version}",
        f"Ran: {result.ran}",
        f"Node: {result.objective_node_label} [{result.objective_node_id}]",
        f"Agent: {result.agent_id}",
        f"Status: {result.status_before} -> {result.status_after}",
        f"Cycle index: {result.cycle_index}",
        f"Provider: {result.provider_kind} / {result.provider_name}",
        f"Model: {result.model_name}",
        f"Decision: {result.decision_type}",
        f"Next action: {result.next_recommended_action}",
        f"Confidence: {result.confidence}",
        f"Artifact ref: {result.artifact_ref}",
        f"Leaf requests: {result.leaf_request_count}",
        f"Human questions: {result.human_question_count}",
        f"Blockers: {result.blocker_count}",
        f"Context built: {result.context_built}",
        f"Provider request built: {result.provider_request_built}",
        f"Provider executed: {result.provider_executed}",
        f"Structured result applied: {result.structured_result_applied}",
        f"Node metadata refreshed: {result.node_metadata_refreshed}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.artifact_title:
        lines.extend(["", "Artifact title:", result.artifact_title])

    if result.artifact_summary:
        lines.extend(["", "Artifact summary:", result.artifact_summary])

    if result.packet_ready_summary:
        lines.extend(["", "Packet-ready summary:", result.packet_ready_summary])

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()