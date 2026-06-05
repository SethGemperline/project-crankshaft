from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_READY,
    ObjectiveAgentState,
)
from objective_agent_downhill_question_intake import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONTEXT_KIND,
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION,
    ObjectiveAgentDownhillAnswerCycleContext,
    build_downhill_answer_cycle_context,
)
from objective_agent_downhill_question_router import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_METADATA_KEY,
    get_pending_downhill_questions_from_state,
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
# PROJECT CRANKSHAFT V5.21.4
# CHILD ANSWER PACKET
# ============================================================
#
# What this module does:
# - Builds a deterministic child/workstream answer packet from a prepared
#   downhill answer context.
# - Marks the matching pending downhill question as answered on the child state.
# - Saves the latest downhill answer packet on the child state metadata.
#
# What this module does NOT do:
# - It does not consume the answer at the parent.
# - It does not execute a provider/model.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION = (
    "v5_21_4_child_downhill_question_answer_packet"
)

OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT = "downhill_answer_packet_built"
OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BLOCKED = "downhill_answer_packet_blocked"

OBJECTIVE_AGENT_DOWNHILL_ANSWER_PACKET_KIND = "downhill_question_answer_packet"


@dataclass(frozen=True)
class ObjectiveAgentDownhillAnswerPacket:
    version: str
    answer_packet_id: str
    packet_kind: str
    status: str

    tree_id: str

    question_id: str
    question_kind: str
    question_text: str

    source_node_id: str
    source_node_label: str
    target_node_id: str
    target_node_label: str

    answer_text: str
    answer_summary: str

    source_question_direction: str = "downhill"
    answer_direction: str = "uphill"

    child_local_state_summary: str = ""
    child_latest_artifact_ref: str = ""

    confidence: float = 0.8
    created_at: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentDownhillAnswerBuildResult:
    version: str
    built: bool

    tree_id: str
    target_node_id: str
    target_node_label: str
    source_node_id: str
    source_node_label: str

    question_id: str = ""
    answer_packet_id: str = ""

    answer_context_built: bool = False
    answer_packet_built: bool = False
    target_state_updated: bool = False
    pending_question_marked_answered: bool = False
    node_metadata_refreshed: bool = False

    target_agent_id: str = ""
    target_status_before: str = ""
    target_status_after: str = ""

    answer_summary: str = ""
    answer_direction: str = "uphill"

    answer_context: Optional[ObjectiveAgentDownhillAnswerCycleContext] = None
    answer_packet: Optional[ObjectiveAgentDownhillAnswerPacket] = None
    updated_state: Optional[ObjectiveAgentState] = None

    registry_valid: bool = False
    registry_state_count: int = 0

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.answer_context is not None:
            payload["answer_context"] = self.answer_context.to_dict()

        if self.answer_packet is not None:
            payload["answer_packet"] = self.answer_packet.to_dict()

        if self.updated_state is not None:
            payload["updated_state"] = self.updated_state.to_dict()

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


def _blocked_result(
    *,
    tree: Any = None,
    target_node_id: str = "",
    target_node_label: str = "",
    source_node_id: str = "",
    source_node_label: str = "",
    question_id: str = "",
    target_agent_id: str = "",
    target_status_before: str = "",
    answer_context: Optional[ObjectiveAgentDownhillAnswerCycleContext] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentDownhillAnswerBuildResult:
    cleaned_target_id = _clean_text(target_node_id)

    if answer_context is not None:
        cleaned_target_id = _clean_text(answer_context.target_node_id)
        source_node_id = _clean_text(answer_context.source_node_id)
        question_id = _clean_text(answer_context.question_id)

    return ObjectiveAgentDownhillAnswerBuildResult(
        version=OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION,
        built=False,
        tree_id=_tree_id(tree),
        target_node_id=cleaned_target_id,
        target_node_label=(
            _clean_text(target_node_label)
            or _clean_text(getattr(answer_context, "target_node_label", ""))
            or _node_label(tree, cleaned_target_id)
        ),
        source_node_id=(
            _clean_text(source_node_id)
            or _clean_text(getattr(answer_context, "source_node_id", ""))
        ),
        source_node_label=(
            _clean_text(source_node_label)
            or _clean_text(getattr(answer_context, "source_node_label", ""))
        ),
        question_id=(
            _clean_text(question_id)
            or _clean_text(getattr(answer_context, "question_id", ""))
        ),
        answer_context_built=bool(answer_context.built) if answer_context else False,
        target_agent_id=target_agent_id,
        target_status_before=target_status_before,
        answer_context=answer_context,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def validate_downhill_answer_context_for_answer_packet(
    context: Optional[ObjectiveAgentDownhillAnswerCycleContext],
) -> list[str]:
    blockers: list[str] = []

    if context is None:
        return ["missing_downhill_answer_context"]

    if context.version != OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION:
        blockers.append("invalid_downhill_answer_context_version")

    if context.context_kind != OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONTEXT_KIND:
        blockers.append("invalid_downhill_answer_context_kind")

    if not context.built:
        blockers.append("downhill_answer_context_not_built")

    if not _clean_text(context.question_id):
        blockers.append("missing_question_id")

    if not _clean_text(context.question_text):
        blockers.append("missing_question_text")

    if not _clean_text(context.source_node_id):
        blockers.append("missing_source_node_id")

    if not _clean_text(context.target_node_id):
        blockers.append("missing_target_node_id")

    if context.expected_answer_direction != "uphill":
        blockers.append("expected_answer_direction_not_uphill")

    if context.answer_required is not True:
        blockers.append("answer_not_required")

    return blockers


def build_deterministic_downhill_answer_packet(
    *,
    context: ObjectiveAgentDownhillAnswerCycleContext,
    created_at: Optional[str] = None,
    answer_packet_id: Optional[str] = None,
) -> ObjectiveAgentDownhillAnswerPacket:
    actual_created_at = _clean_text(created_at) or _utc_now_iso()

    actual_answer_packet_id = _clean_text(answer_packet_id) or (
        f"downhill_answer_{context.question_id}_{uuid4().hex[:8]}"
    )

    local_state = _clean_text(context.child_local_state_summary)
    latest_artifact = _clean_text(context.child_latest_artifact_ref)

    answer_summary = (
        f"{context.target_node_label} answered question {context.question_id} "
        f"for {context.source_node_label}."
    )

    answer_text_parts = [
        f"Question: {context.question_text}",
        f"Answer from {context.target_node_label}:",
    ]

    if local_state:
        answer_text_parts.append(
            f"Based on my current local state: {local_state}"
        )
    else:
        answer_text_parts.append(
            "Based on my current local state, I can provide a bounded deterministic clarification."
        )

    if context.requested_output:
        answer_text_parts.append(f"Requested output: {context.requested_output}")

    if latest_artifact:
        answer_text_parts.append(f"Latest artifact reference: {latest_artifact}")

    answer_text_parts.append(
        "Deterministic answer: use the child/workstream node's current local "
        "state as the bounded answer source, then send this packet uphill for "
        "parent consumption."
    )

    return ObjectiveAgentDownhillAnswerPacket(
        version=OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION,
        answer_packet_id=actual_answer_packet_id,
        packet_kind=OBJECTIVE_AGENT_DOWNHILL_ANSWER_PACKET_KIND,
        status=OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT,
        tree_id=context.tree_id,
        question_id=context.question_id,
        question_kind=context.question_kind,
        question_text=context.question_text,
        source_node_id=context.source_node_id,
        source_node_label=context.source_node_label,
        target_node_id=context.target_node_id,
        target_node_label=context.target_node_label,
        answer_text="\n".join(answer_text_parts).strip(),
        answer_summary=answer_summary,
        source_question_direction="downhill",
        answer_direction="uphill",
        child_local_state_summary=context.child_local_state_summary,
        child_latest_artifact_ref=context.child_latest_artifact_ref,
        confidence=0.8,
        created_at=actual_created_at,
        warning_flags=list(context.warning_flags),
        blocking_flags=[],
    )


def mark_pending_downhill_question_answered(
    *,
    state: ObjectiveAgentState,
    answer_packet: ObjectiveAgentDownhillAnswerPacket,
    answered_at: Optional[str] = None,
) -> tuple[list[dict[str, Any]], bool]:
    actual_answered_at = _clean_text(answered_at) or _utc_now_iso()

    pending = get_pending_downhill_questions_from_state(state)
    marked = False
    updated_pending: list[dict[str, Any]] = []

    for payload in pending:
        updated_payload = dict(payload)

        if _clean_text(updated_payload.get("question_id", "")) == answer_packet.question_id:
            updated_payload["answer_status"] = "answered"
            updated_payload["answer_packet_id"] = answer_packet.answer_packet_id
            updated_payload["answer_packet_version"] = answer_packet.version
            updated_payload["answered_at"] = actual_answered_at
            marked = True

        updated_pending.append(updated_payload)

    return updated_pending, marked


def apply_downhill_answer_packet_to_child_state(
    *,
    state: ObjectiveAgentState,
    answer_packet: ObjectiveAgentDownhillAnswerPacket,
    answered_at: Optional[str] = None,
) -> tuple[ObjectiveAgentState, bool]:
    actual_answered_at = _clean_text(answered_at) or _utc_now_iso()

    updated_pending, marked_answered = mark_pending_downhill_question_answered(
        state=state,
        answer_packet=answer_packet,
        answered_at=actual_answered_at,
    )

    pending_unanswered_count = len(
        [
            payload
            for payload in updated_pending
            if _clean_text(payload.get("answer_status", "")) != "answered"
        ]
    )

    latest_answer_packets = list(
        dict(state.metadata).get("downhill_answer_packets", []) or []
    )
    latest_answer_packets.append(answer_packet.to_dict())

    metadata = {
        **dict(state.metadata),
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_METADATA_KEY: updated_pending,
        "downhill_answer_version": OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION,
        "downhill_answer_status": OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT,
        "latest_downhill_answer_packet_id": answer_packet.answer_packet_id,
        "latest_answered_downhill_question_id": answer_packet.question_id,
        "latest_downhill_answer_source_node_id": answer_packet.target_node_id,
        "latest_downhill_answer_target_parent_node_id": answer_packet.source_node_id,
        "latest_downhill_answer_summary": answer_packet.answer_summary,
        "latest_downhill_answer_text": answer_packet.answer_text,
        "latest_downhill_answer_packet_payload": answer_packet.to_dict(),
        "downhill_answer_packets": latest_answer_packets,
        "downhill_answer_packet_count": len(latest_answer_packets),
        "pending_downhill_answer_count": pending_unanswered_count,
        "needs_downhill_answer_cycle": pending_unanswered_count > 0,
        "answer_direction": "uphill",
        "does_not_consume_answer_at_parent_yet": True,
        "does_not_create_runtime_task": True,
        "does_not_mutate_runtime_topology": True,
        "updated_at": actual_answered_at,
    }

    return (
        replace(
            state,
            status=OBJECTIVE_AGENT_STATUS_READY,
            readiness="ready",
            warning_flags=list(state.warning_flags),
            blocking_flags=[],
            metadata=metadata,
        ),
        marked_answered,
    )


def build_downhill_answer_packet_for_target_agent(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    target_node_id: str,
    selected_question_id: Optional[str] = None,
    answer_packet_id: Optional[str] = None,
    built_at: Optional[str] = None,
    answered_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentDownhillAnswerBuildResult]:
    """
    Build an uphill answer packet for a target child/workstream agent's pending question.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_target_id = _clean_text(target_node_id)
    actual_built_at = _clean_text(built_at) or _utc_now_iso()
    actual_answered_at = _clean_text(answered_at) or actual_built_at

    answer_context = build_downhill_answer_cycle_context(
        tree=tree,
        registry=registry,
        target_node_id=cleaned_target_id,
        selected_question_id=selected_question_id,
        built_at=actual_built_at,
    )

    if not answer_context.built:
        return registry, _blocked_result(
            tree=tree,
            target_node_id=cleaned_target_id,
            answer_context=answer_context,
            message="Cannot build downhill answer packet: answer context was not built.",
            warning_flags=list(answer_context.warning_flags),
            blocking_flags=list(
                answer_context.blocking_flags
                or ["downhill_answer_context_not_built"]
            ),
        )

    blockers = validate_downhill_answer_context_for_answer_packet(answer_context)

    if blockers:
        return registry, _blocked_result(
            tree=tree,
            target_node_id=cleaned_target_id,
            answer_context=answer_context,
            message="Cannot build downhill answer packet: answer context is invalid.",
            warning_flags=list(answer_context.warning_flags),
            blocking_flags=blockers,
        )

    state = get_objective_agent_state_for_node(
        registry,
        cleaned_target_id,
    )

    if state is None:
        return registry, _blocked_result(
            tree=tree,
            target_node_id=cleaned_target_id,
            answer_context=answer_context,
            message="Cannot build downhill answer packet: target state missing.",
            blocking_flags=["missing_target_agent_state"],
        )

    status_before = _clean_text(state.status)

    answer_packet = build_deterministic_downhill_answer_packet(
        context=answer_context,
        created_at=actual_answered_at,
        answer_packet_id=answer_packet_id,
    )

    updated_state, marked_answered = apply_downhill_answer_packet_to_child_state(
        state=state,
        answer_packet=answer_packet,
        answered_at=actual_answered_at,
    )

    if not marked_answered:
        return registry, _blocked_result(
            tree=tree,
            target_node_id=cleaned_target_id,
            target_agent_id=state.agent_id,
            target_status_before=status_before,
            answer_context=answer_context,
            message="Cannot build downhill answer packet: pending question was not marked answered.",
            blocking_flags=["pending_question_not_marked_answered"],
        )

    registry = update_objective_agent_state_in_registry(
        registry=registry,
        state=updated_state,
    )

    refresh_result = refresh_objective_agent_node_metadata_from_registry(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_target_id,
        bound_at=actual_answered_at,
    )

    target_node = tree.get_node(cleaned_target_id)
    metadata = getattr(target_node, "metadata", {}) or {}
    agent_metadata = metadata.get(OBJECTIVE_AGENT_METADATA_KEY, {})

    if isinstance(agent_metadata, dict):
        agent_metadata["downhill_answer_version"] = OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION
        agent_metadata["downhill_answer_status"] = OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT
        agent_metadata["latest_downhill_answer_packet_id"] = answer_packet.answer_packet_id
        agent_metadata["latest_answered_downhill_question_id"] = answer_packet.question_id
        agent_metadata["downhill_answer_packet_count"] = updated_state.metadata.get(
            "downhill_answer_packet_count",
            0,
        )
        agent_metadata["pending_downhill_answer_count"] = updated_state.metadata.get(
            "pending_downhill_answer_count",
            0,
        )
        metadata[OBJECTIVE_AGENT_METADATA_KEY] = agent_metadata
        target_node.metadata = metadata

    registry_validation = validate_objective_agent_registry(registry)

    built = bool(
        answer_packet.answer_packet_id
        and marked_answered
        and refresh_result.bound
        and registry_validation.is_valid
    )

    return registry, ObjectiveAgentDownhillAnswerBuildResult(
        version=OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION,
        built=built,
        tree_id=_tree_id(tree),
        target_node_id=cleaned_target_id,
        target_node_label=answer_context.target_node_label,
        source_node_id=answer_context.source_node_id,
        source_node_label=answer_context.source_node_label,
        question_id=answer_context.question_id,
        answer_packet_id=answer_packet.answer_packet_id,
        answer_context_built=answer_context.built,
        answer_packet_built=bool(answer_packet.answer_packet_id),
        target_state_updated=True,
        pending_question_marked_answered=marked_answered,
        node_metadata_refreshed=refresh_result.bound,
        target_agent_id=updated_state.agent_id,
        target_status_before=status_before,
        target_status_after=updated_state.status,
        answer_summary=answer_packet.answer_summary,
        answer_direction=answer_packet.answer_direction,
        answer_context=answer_context,
        answer_packet=answer_packet,
        updated_state=updated_state,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        message=(
            f"{answer_context.target_node_label} built an uphill answer packet "
            f"for {answer_context.source_node_label}."
            if built
            else f"{answer_context.target_node_label} downhill answer packet did not complete."
        ),
        warning_flags=[
            *list(answer_context.warning_flags),
            *registry_validation.warning_flags,
        ],
        blocking_flags=list(registry_validation.blocking_flags),
    )


def format_downhill_answer_packet(packet: ObjectiveAgentDownhillAnswerPacket) -> str:
    lines = [
        "DOWNHILL QUESTION ANSWER PACKET",
        "===============================",
        f"Version: {packet.version}",
        f"Answer packet id: {packet.answer_packet_id}",
        f"Packet kind: {packet.packet_kind}",
        f"Status: {packet.status}",
        f"Question id: {packet.question_id}",
        f"Question kind: {packet.question_kind}",
        f"Source parent: {packet.source_node_label} [{packet.source_node_id}]",
        f"Answering child: {packet.target_node_label} [{packet.target_node_id}]",
        f"Question direction: {packet.source_question_direction}",
        f"Answer direction: {packet.answer_direction}",
        f"Confidence: {packet.confidence}",
        f"Created at: {packet.created_at}",
        "",
        "Answer summary:",
        packet.answer_summary,
        "",
        "Answer text:",
        packet.answer_text,
    ]

    if packet.child_local_state_summary:
        lines.extend(["", "Child local state summary:", packet.child_local_state_summary])

    if packet.child_latest_artifact_ref:
        lines.extend(["", "Child latest artifact ref:", packet.child_latest_artifact_ref])

    if packet.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in packet.warning_flags)

    if packet.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in packet.blocking_flags)

    return "\n".join(lines).strip()


def format_downhill_answer_build_result(
    result: ObjectiveAgentDownhillAnswerBuildResult,
) -> str:
    lines = [
        "DOWNHILL ANSWER BUILD RESULT",
        "============================",
        f"Version: {result.version}",
        f"Built: {result.built}",
        f"Question id: {result.question_id}",
        f"Answer packet id: {result.answer_packet_id}",
        f"Source parent: {result.source_node_label} [{result.source_node_id}]",
        f"Answering child: {result.target_node_label} [{result.target_node_id}]",
        f"Answer context built: {result.answer_context_built}",
        f"Answer packet built: {result.answer_packet_built}",
        f"Target state updated: {result.target_state_updated}",
        f"Pending question marked answered: {result.pending_question_marked_answered}",
        f"Node metadata refreshed: {result.node_metadata_refreshed}",
        f"Target agent: {result.target_agent_id}",
        f"Target status: {result.target_status_before} -> {result.target_status_after}",
        f"Answer direction: {result.answer_direction}",
        f"Registry valid: {result.registry_valid}",
        f"Registry state count: {result.registry_state_count}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.answer_summary:
        lines.extend(["", "Answer summary:", result.answer_summary])

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()