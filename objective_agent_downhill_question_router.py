from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_READY,
    ObjectiveAgentState,
)
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_STATUS_DRAFTED,
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_VERSION,
    ObjectiveAgentDownhillQuestionBuildResult,
    ObjectiveAgentDownhillQuestionPacket,
    build_downhill_question_packet,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    acquire_or_initialize_objective_agent_state_for_node,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    refresh_objective_agent_node_metadata_from_registry,
    update_objective_agent_state_in_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.21.2
# DOWNHILL QUESTION ROUTER
# ============================================================
#
# What this module does:
# - Routes a drafted downhill question packet into the target child/workstream
#   ObjectiveAgent state.
# - Stores pending downhill questions on the child state metadata.
# - Marks the child state as needing a downhill-answer cycle later.
#
# What this module does NOT do:
# - It does not answer the question.
# - It does not consume an answer.
# - It does not execute a provider/model.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION = (
    "v5_21_2_downhill_question_router"
)

OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTE_STATUS_ROUTED = (
    "downhill_question_routed"
)
OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTE_STATUS_BLOCKED = (
    "downhill_question_route_blocked"
)

OBJECTIVE_AGENT_DOWNHILL_QUESTION_METADATA_KEY = "pending_downhill_questions"


@dataclass(frozen=True)
class ObjectiveAgentDownhillQuestionRouteResult:
    version: str
    routed: bool

    tree_id: str
    source_node_id: str
    source_node_label: str
    target_node_id: str
    target_node_label: str

    question_id: str = ""
    question_kind: str = ""
    question_text: str = ""

    question_packet_valid: bool = False
    target_agent_id: str = ""
    target_status_before: str = ""
    target_status_after: str = ""

    pending_question_count: int = 0
    question_already_pending: bool = False

    target_state_updated: bool = False
    node_metadata_refreshed: bool = False

    packet: Optional[ObjectiveAgentDownhillQuestionPacket] = None
    updated_state: Optional[ObjectiveAgentState] = None

    registry_valid: bool = False
    registry_state_count: int = 0

    routed_at: str = ""

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.packet is not None:
            payload["packet"] = self.packet.to_dict()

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
    source_node_id: str = "",
    source_node_label: str = "",
    target_node_id: str = "",
    target_node_label: str = "",
    question_kind: str = "",
    question_text: str = "",
    packet: Optional[ObjectiveAgentDownhillQuestionPacket] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
    routed_at: Optional[str] = None,
) -> ObjectiveAgentDownhillQuestionRouteResult:
    cleaned_source_id = _clean_text(source_node_id)
    cleaned_target_id = _clean_text(target_node_id)

    if packet is not None:
        cleaned_source_id = _clean_text(packet.source_node_id)
        cleaned_target_id = _clean_text(packet.target_node_id)

    return ObjectiveAgentDownhillQuestionRouteResult(
        version=OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION,
        routed=False,
        tree_id=_tree_id(tree),
        source_node_id=cleaned_source_id,
        source_node_label=(
            _clean_text(source_node_label)
            or _clean_text(getattr(packet, "source_node_label", ""))
            or _node_label(tree, cleaned_source_id)
        ),
        target_node_id=cleaned_target_id,
        target_node_label=(
            _clean_text(target_node_label)
            or _clean_text(getattr(packet, "target_node_label", ""))
            or _node_label(tree, cleaned_target_id)
        ),
        question_id=_clean_text(getattr(packet, "question_id", "")) if packet else "",
        question_kind=(
            _clean_text(getattr(packet, "question_kind", ""))
            if packet
            else _clean_text(question_kind)
        ),
        question_text=(
            _clean_text(getattr(packet, "question_text", ""))
            if packet
            else _clean_text(question_text)
        ),
        packet=packet,
        routed_at=_clean_text(routed_at) or _utc_now_iso(),
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def validate_downhill_question_packet_for_routing(
    packet: Optional[ObjectiveAgentDownhillQuestionPacket],
) -> list[str]:
    blockers: list[str] = []

    if packet is None:
        return ["missing_downhill_question_packet"]

    if packet.version != OBJECTIVE_AGENT_DOWNHILL_QUESTION_VERSION:
        blockers.append("invalid_downhill_question_version")

    if packet.status != OBJECTIVE_AGENT_DOWNHILL_QUESTION_STATUS_DRAFTED:
        blockers.append("downhill_question_not_drafted")

    if not _clean_text(packet.question_id):
        blockers.append("missing_question_id")

    if not _clean_text(packet.source_node_id):
        blockers.append("missing_source_node_id")

    if not _clean_text(packet.target_node_id):
        blockers.append("missing_target_node_id")

    if not _clean_text(packet.question_text):
        blockers.append("missing_question_text")

    if packet.target_is_immediate_child is not True:
        blockers.append("target_not_immediate_child")

    if packet.expected_answer_direction != "uphill":
        blockers.append("expected_answer_direction_not_uphill")

    if packet.routing_required is not True:
        blockers.append("routing_not_required")

    if packet.answer_required is not True:
        blockers.append("answer_not_required")

    return blockers


def get_pending_downhill_questions_from_state(
    state: Optional[ObjectiveAgentState],
) -> list[dict[str, Any]]:
    if state is None:
        return []

    metadata = dict(getattr(state, "metadata", {}) or {})
    pending = metadata.get(OBJECTIVE_AGENT_DOWNHILL_QUESTION_METADATA_KEY, [])

    if not isinstance(pending, list):
        return []

    return [
        item
        for item in pending
        if isinstance(item, dict)
    ]


def apply_downhill_question_packet_to_target_state(
    *,
    state: ObjectiveAgentState,
    packet: ObjectiveAgentDownhillQuestionPacket,
    routed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentState, bool]:
    """
    Store a pending downhill question on the target child/workstream state.

    Returns:
    - updated state
    - whether the question was already pending
    """

    actual_routed_at = _clean_text(routed_at) or _utc_now_iso()

    pending = get_pending_downhill_questions_from_state(state)
    already_pending = any(
        _clean_text(item.get("question_id", "")) == packet.question_id
        for item in pending
    )

    question_payload = {
        **packet.to_dict(),
        "route_version": OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION,
        "route_status": OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTE_STATUS_ROUTED,
        "routed_at": actual_routed_at,
        "answer_status": "pending_answer",
    }

    updated_pending = list(pending)

    if not already_pending:
        updated_pending.append(question_payload)

    metadata = {
        **dict(state.metadata),
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_METADATA_KEY: updated_pending,
        "downhill_question_router_version": OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION,
        "downhill_question_route_status": OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTE_STATUS_ROUTED,
        "downhill_question_pending_count": len(updated_pending),
        "latest_downhill_question_id": packet.question_id,
        "latest_downhill_question_source_node_id": packet.source_node_id,
        "latest_downhill_question_source_node_label": packet.source_node_label,
        "latest_downhill_question_text": packet.question_text,
        "needs_downhill_answer_cycle": True,
        "expected_answer_direction": "uphill",
        "does_not_answer_question_yet": True,
        "does_not_create_runtime_task": True,
        "does_not_mutate_runtime_topology": True,
        "updated_at": actual_routed_at,
    }

    updated_state = replace(
        state,
        status=OBJECTIVE_AGENT_STATUS_READY,
        readiness="ready",
        warning_flags=list(state.warning_flags),
        blocking_flags=[],
        metadata=metadata,
    )

    return updated_state, already_pending


def route_downhill_question_packet_to_target_agent(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    packet: ObjectiveAgentDownhillQuestionPacket,
    routed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentDownhillQuestionRouteResult]:
    """
    Route a drafted downhill question packet into its target ObjectiveAgent state.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    actual_routed_at = _clean_text(routed_at) or _utc_now_iso()

    packet_blockers = validate_downhill_question_packet_for_routing(packet)

    if packet_blockers:
        return registry, _blocked_result(
            tree=tree,
            packet=packet,
            routed_at=actual_routed_at,
            message="Cannot route downhill question: packet is not valid for routing.",
            blocking_flags=packet_blockers,
        )

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, _blocked_result(
            tree=tree,
            packet=packet,
            routed_at=actual_routed_at,
            message="Cannot route downhill question: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if packet.source_node_id not in tree.nodes_by_id:
        return registry, _blocked_result(
            tree=tree,
            packet=packet,
            routed_at=actual_routed_at,
            message="Cannot route downhill question: source node missing.",
            blocking_flags=["source_node_missing"],
        )

    if packet.target_node_id not in tree.nodes_by_id:
        return registry, _blocked_result(
            tree=tree,
            packet=packet,
            routed_at=actual_routed_at,
            message="Cannot route downhill question: target node missing.",
            blocking_flags=["target_node_missing"],
        )

    source_node = tree.get_node(packet.source_node_id)

    if packet.target_node_id not in list(
        getattr(source_node, "child_objective_node_ids", []) or []
    ):
        return registry, _blocked_result(
            tree=tree,
            packet=packet,
            routed_at=actual_routed_at,
            message="Cannot route downhill question: target is no longer an immediate child.",
            blocking_flags=["target_not_current_immediate_child"],
        )

    registry, binding_result = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=registry,
        objective_node_id=packet.target_node_id,
        bind_to_node_metadata=True,
        created_at=actual_routed_at,
        bound_at=actual_routed_at,
    )

    state = get_objective_agent_state_for_node(
        registry,
        packet.target_node_id,
    )

    if state is None:
        return registry, _blocked_result(
            tree=tree,
            packet=packet,
            routed_at=actual_routed_at,
            message="Cannot route downhill question: target agent state missing.",
            blocking_flags=["missing_target_agent_state"],
        )

    status_before = _clean_text(getattr(state, "status", ""))

    updated_state, already_pending = apply_downhill_question_packet_to_target_state(
        state=state,
        packet=packet,
        routed_at=actual_routed_at,
    )

    registry = update_objective_agent_state_in_registry(
        registry=registry,
        state=updated_state,
    )

    refresh_result = refresh_objective_agent_node_metadata_from_registry(
        tree=tree,
        registry=registry,
        objective_node_id=packet.target_node_id,
        bound_at=actual_routed_at,
    )

    target_node = tree.get_node(packet.target_node_id)
    metadata = getattr(target_node, "metadata", {}) or {}
    agent_metadata = metadata.get(OBJECTIVE_AGENT_METADATA_KEY, {})

    if isinstance(agent_metadata, dict):
        agent_metadata["downhill_question_router_version"] = (
            OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION
        )
        agent_metadata["downhill_question_route_status"] = (
            OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTE_STATUS_ROUTED
        )
        agent_metadata["downhill_question_pending_count"] = len(
            get_pending_downhill_questions_from_state(updated_state)
        )
        agent_metadata["latest_downhill_question_id"] = packet.question_id
        agent_metadata["needs_downhill_answer_cycle"] = True
        metadata[OBJECTIVE_AGENT_METADATA_KEY] = agent_metadata
        target_node.metadata = metadata

    registry_validation = validate_objective_agent_registry(registry)

    pending_count = len(get_pending_downhill_questions_from_state(updated_state))

    routed = bool(
        refresh_result.bound
        and registry_validation.is_valid
        and pending_count >= 1
        and updated_state.metadata.get("needs_downhill_answer_cycle") is True
    )

    return registry, ObjectiveAgentDownhillQuestionRouteResult(
        version=OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION,
        routed=routed,
        tree_id=_tree_id(tree),
        source_node_id=packet.source_node_id,
        source_node_label=packet.source_node_label,
        target_node_id=packet.target_node_id,
        target_node_label=packet.target_node_label,
        question_id=packet.question_id,
        question_kind=packet.question_kind,
        question_text=packet.question_text,
        question_packet_valid=True,
        target_agent_id=updated_state.agent_id,
        target_status_before=status_before,
        target_status_after=updated_state.status,
        pending_question_count=pending_count,
        question_already_pending=already_pending,
        target_state_updated=True,
        node_metadata_refreshed=refresh_result.bound,
        packet=packet,
        updated_state=updated_state,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        routed_at=actual_routed_at,
        message=(
            f"Downhill question routed from {packet.source_node_label} "
            f"to {packet.target_node_label}."
            if routed
            else "Downhill question route did not complete."
        ),
        warning_flags=[
            *list(packet.warning_flags),
            *registry_validation.warning_flags,
        ],
        blocking_flags=list(registry_validation.blocking_flags),
    )


def build_and_route_downhill_question(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    source_node_id: str,
    target_node_id: str,
    question_text: str,
    question_kind: str = "clarification",
    reason: str = "",
    requested_output: str = "",
    context_summary: str = "",
    question_id: Optional[str] = None,
    created_at: Optional[str] = None,
    routed_at: Optional[str] = None,
) -> tuple[
    ObjectiveAgentRegistry,
    ObjectiveAgentDownhillQuestionBuildResult,
    ObjectiveAgentDownhillQuestionRouteResult,
]:
    """
    Convenience wrapper: build the V5.21.1 packet, then route it.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    build_result = build_downhill_question_packet(
        tree=tree,
        source_node_id=source_node_id,
        target_node_id=target_node_id,
        question_text=question_text,
        question_kind=question_kind,
        reason=reason,
        requested_output=requested_output,
        context_summary=context_summary,
        created_at=created_at,
        question_id=question_id,
    )

    if not build_result.built or build_result.packet is None:
        route_result = _blocked_result(
            tree=tree,
            source_node_id=source_node_id,
            target_node_id=target_node_id,
            question_kind=question_kind,
            question_text=question_text,
            message="Cannot route downhill question: packet build failed.",
            warning_flags=list(build_result.warning_flags),
            blocking_flags=list(
                build_result.blocking_flags
                or ["downhill_question_build_failed"]
            ),
            routed_at=routed_at,
        )
        return registry, build_result, route_result

    registry, route_result = route_downhill_question_packet_to_target_agent(
        tree=tree,
        registry=registry,
        packet=build_result.packet,
        routed_at=routed_at,
    )

    return registry, build_result, route_result


def format_downhill_question_route_result(
    result: ObjectiveAgentDownhillQuestionRouteResult,
) -> str:
    lines = [
        "DOWNHILL QUESTION ROUTE RESULT",
        "==============================",
        f"Version: {result.version}",
        f"Routed: {result.routed}",
        f"Question id: {result.question_id}",
        f"Question kind: {result.question_kind}",
        f"Source: {result.source_node_label} [{result.source_node_id}]",
        f"Target: {result.target_node_label} [{result.target_node_id}]",
        f"Question packet valid: {result.question_packet_valid}",
        f"Target agent: {result.target_agent_id}",
        f"Target status: {result.target_status_before} -> {result.target_status_after}",
        f"Pending question count: {result.pending_question_count}",
        f"Question already pending: {result.question_already_pending}",
        f"Target state updated: {result.target_state_updated}",
        f"Node metadata refreshed: {result.node_metadata_refreshed}",
        f"Registry valid: {result.registry_valid}",
        f"Registry state count: {result.registry_state_count}",
        f"Routed at: {result.routed_at}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.question_text:
        lines.extend(["", "Question:", result.question_text])

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()