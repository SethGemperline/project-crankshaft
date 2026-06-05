from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_READY,
    ObjectiveAgentState,
)
from objective_agent_downhill_answer import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT,
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION,
    ObjectiveAgentDownhillAnswerPacket,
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
# PROJECT CRANKSHAFT V5.21.5
# PARENT ANSWER CONSUMPTION
# ============================================================
#
# What this module does:
# - Reads a child/workstream node's latest downhill answer packet.
# - Validates that the answer belongs to the selected parent/source node.
# - Applies the answer to the parent ObjectiveAgent state.
# - Marks the child answer packet as consumed by the parent.
#
# What this module does NOT do:
# - It does not ask a new question.
# - It does not generate an answer.
# - It does not execute a provider/model.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION = (
    "v5_21_5_parent_downhill_answer_consumption"
)

OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED = (
    "downhill_answer_consumed_by_parent"
)
OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_BLOCKED = (
    "downhill_answer_consumption_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentConsumedDownhillAnswerRecord:
    answer_packet_id: str
    question_id: str

    parent_node_id: str
    parent_node_label: str
    child_node_id: str
    child_node_label: str

    answer_summary: str
    answer_text: str

    consumed_at: str = ""
    source_question_direction: str = "downhill"
    answer_direction: str = "uphill"

    answer_packet_version: str = OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentDownhillAnswerConsumptionResult:
    version: str
    consumed: bool

    tree_id: str
    parent_node_id: str
    parent_node_label: str
    child_node_id: str
    child_node_label: str

    answer_packet_id: str = ""
    question_id: str = ""

    answer_packet_valid: bool = False
    child_is_immediate_child: bool = False

    parent_agent_id: str = ""
    parent_status_before: str = ""
    parent_status_after: str = ""
    parent_cycle_index: int = 0

    child_agent_id: str = ""
    child_state_updated: bool = False
    parent_state_updated: bool = False
    parent_node_metadata_refreshed: bool = False
    child_node_metadata_refreshed: bool = False

    consumed_answer_count: int = 0
    answer_summary: str = ""

    answer_packet: Optional[ObjectiveAgentDownhillAnswerPacket] = None
    consumed_record: Optional[ObjectiveAgentConsumedDownhillAnswerRecord] = None
    updated_parent_state: Optional[ObjectiveAgentState] = None
    updated_child_state: Optional[ObjectiveAgentState] = None

    registry_valid: bool = False
    registry_state_count: int = 0

    consumed_at: str = ""

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.answer_packet is not None:
            payload["answer_packet"] = self.answer_packet.to_dict()

        if self.consumed_record is not None:
            payload["consumed_record"] = self.consumed_record.to_dict()

        if self.updated_parent_state is not None:
            payload["updated_parent_state"] = self.updated_parent_state.to_dict()

        if self.updated_child_state is not None:
            payload["updated_child_state"] = self.updated_child_state.to_dict()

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


def _child_ids(node: Any) -> list[str]:
    return list(getattr(node, "child_objective_node_ids", []) or [])


def _blocked_result(
    *,
    tree: Any = None,
    parent_node_id: str = "",
    parent_node_label: str = "",
    child_node_id: str = "",
    child_node_label: str = "",
    answer_packet: Optional[ObjectiveAgentDownhillAnswerPacket] = None,
    parent_agent_id: str = "",
    child_agent_id: str = "",
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
    consumed_at: Optional[str] = None,
) -> ObjectiveAgentDownhillAnswerConsumptionResult:
    cleaned_parent_id = _clean_text(parent_node_id)
    cleaned_child_id = _clean_text(child_node_id)

    if answer_packet is not None:
        cleaned_parent_id = _clean_text(answer_packet.source_node_id) or cleaned_parent_id
        cleaned_child_id = _clean_text(answer_packet.target_node_id) or cleaned_child_id

    return ObjectiveAgentDownhillAnswerConsumptionResult(
        version=OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION,
        consumed=False,
        tree_id=_tree_id(tree),
        parent_node_id=cleaned_parent_id,
        parent_node_label=(
            _clean_text(parent_node_label)
            or _clean_text(getattr(answer_packet, "source_node_label", ""))
            or _node_label(tree, cleaned_parent_id)
        ),
        child_node_id=cleaned_child_id,
        child_node_label=(
            _clean_text(child_node_label)
            or _clean_text(getattr(answer_packet, "target_node_label", ""))
            or _node_label(tree, cleaned_child_id)
        ),
        answer_packet_id=(
            _clean_text(getattr(answer_packet, "answer_packet_id", ""))
            if answer_packet is not None
            else ""
        ),
        question_id=(
            _clean_text(getattr(answer_packet, "question_id", ""))
            if answer_packet is not None
            else ""
        ),
        parent_agent_id=parent_agent_id,
        child_agent_id=child_agent_id,
        answer_packet=answer_packet,
        consumed_at=_clean_text(consumed_at) or _utc_now_iso(),
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def answer_packet_from_child_state(
    state: Optional[ObjectiveAgentState],
) -> Optional[ObjectiveAgentDownhillAnswerPacket]:
    if state is None:
        return None

    metadata = dict(getattr(state, "metadata", {}) or {})
    payload = metadata.get("latest_downhill_answer_packet_payload")

    if not isinstance(payload, dict):
        return None

    try:
        return ObjectiveAgentDownhillAnswerPacket(**payload)
    except TypeError:
        return None


def validate_downhill_answer_packet_for_parent_consumption(
    *,
    tree: Any,
    parent_node_id: str,
    child_node_id: str,
    packet: Optional[ObjectiveAgentDownhillAnswerPacket],
) -> list[str]:
    blockers: list[str] = []

    cleaned_parent_id = _clean_text(parent_node_id)
    cleaned_child_id = _clean_text(child_node_id)

    if packet is None:
        return ["missing_downhill_answer_packet"]

    if packet.version != OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION:
        blockers.append("invalid_downhill_answer_packet_version")

    if packet.status != OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT:
        blockers.append("downhill_answer_packet_not_built")

    if not _clean_text(packet.answer_packet_id):
        blockers.append("missing_answer_packet_id")

    if not _clean_text(packet.question_id):
        blockers.append("missing_question_id")

    if packet.source_node_id != cleaned_parent_id:
        blockers.append("answer_source_parent_mismatch")

    if packet.target_node_id != cleaned_child_id:
        blockers.append("answer_child_target_mismatch")

    if packet.source_question_direction != "downhill":
        blockers.append("source_question_direction_not_downhill")

    if packet.answer_direction != "uphill":
        blockers.append("answer_direction_not_uphill")

    if not _clean_text(packet.answer_text):
        blockers.append("missing_answer_text")

    if not _clean_text(packet.answer_summary):
        blockers.append("missing_answer_summary")

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        blockers.append("missing_objective_tree")
        return blockers

    if cleaned_parent_id not in tree.nodes_by_id:
        blockers.append("parent_node_missing")
        return blockers

    if cleaned_child_id not in tree.nodes_by_id:
        blockers.append("child_node_missing")
        return blockers

    parent_node = tree.get_node(cleaned_parent_id)

    if cleaned_child_id not in _child_ids(parent_node):
        blockers.append("child_not_current_immediate_child")

    return blockers


def build_consumed_downhill_answer_record(
    *,
    packet: ObjectiveAgentDownhillAnswerPacket,
    consumed_at: Optional[str] = None,
) -> ObjectiveAgentConsumedDownhillAnswerRecord:
    actual_consumed_at = _clean_text(consumed_at) or _utc_now_iso()

    return ObjectiveAgentConsumedDownhillAnswerRecord(
        answer_packet_id=packet.answer_packet_id,
        question_id=packet.question_id,
        parent_node_id=packet.source_node_id,
        parent_node_label=packet.source_node_label,
        child_node_id=packet.target_node_id,
        child_node_label=packet.target_node_label,
        answer_summary=packet.answer_summary,
        answer_text=packet.answer_text,
        consumed_at=actual_consumed_at,
        source_question_direction=packet.source_question_direction,
        answer_direction=packet.answer_direction,
        answer_packet_version=packet.version,
    )


def apply_downhill_answer_to_parent_state(
    *,
    parent_state: ObjectiveAgentState,
    record: ObjectiveAgentConsumedDownhillAnswerRecord,
    consumed_at: Optional[str] = None,
) -> ObjectiveAgentState:
    actual_consumed_at = _clean_text(consumed_at) or _utc_now_iso()

    consumed_answers = list(
        dict(parent_state.metadata).get("consumed_downhill_answer_records", []) or []
    )

    already_consumed = any(
        _clean_text(item.get("answer_packet_id", "")) == record.answer_packet_id
        for item in consumed_answers
        if isinstance(item, dict)
    )

    if not already_consumed:
        consumed_answers.append(record.to_dict())

    cycle_record = {
        "version": OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION,
        "cycle_index": int(getattr(parent_state, "cycle_index", 0) or 0) + 1,
        "cycle_type": "parent_downhill_answer_consumption",
        "question_id": record.question_id,
        "answer_packet_id": record.answer_packet_id,
        "child_node_id": record.child_node_id,
        "child_node_label": record.child_node_label,
        "consumed_at": actual_consumed_at,
    }

    prior_history = list(getattr(parent_state, "cycle_history", []) or [])

    return replace(
        parent_state,
        status=OBJECTIVE_AGENT_STATUS_READY,
        readiness="ready",
        cycle_index=int(getattr(parent_state, "cycle_index", 0) or 0) + 1,
        cycle_history=[*prior_history, cycle_record],
        local_state_summary=(
            f"{record.parent_node_label} consumed downhill answer "
            f"{record.answer_packet_id} from {record.child_node_label}."
        ),
        warning_flags=list(parent_state.warning_flags),
        blocking_flags=[],
        metadata={
            **dict(parent_state.metadata),
            "downhill_answer_consumption_version": (
                OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION
            ),
            "downhill_answer_consumption_status": (
                OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
            ),
            "latest_consumed_downhill_answer_packet_id": record.answer_packet_id,
            "latest_consumed_downhill_question_id": record.question_id,
            "latest_consumed_downhill_answer_child_node_id": record.child_node_id,
            "latest_consumed_downhill_answer_child_node_label": record.child_node_label,
            "latest_consumed_downhill_answer_summary": record.answer_summary,
            "latest_consumed_downhill_answer_text": record.answer_text,
            "consumed_downhill_answer_records": consumed_answers,
            "consumed_downhill_answer_count": len(consumed_answers),
            "clarification_loop_answer_received": True,
            "answer_direction": "uphill",
            "does_not_generate_new_answer": True,
            "does_not_create_runtime_task": True,
            "does_not_mutate_runtime_topology": True,
            "updated_at": actual_consumed_at,
        },
    )


def mark_child_answer_packet_consumed_by_parent(
    *,
    child_state: ObjectiveAgentState,
    packet: ObjectiveAgentDownhillAnswerPacket,
    consumed_at: Optional[str] = None,
) -> ObjectiveAgentState:
    actual_consumed_at = _clean_text(consumed_at) or _utc_now_iso()

    metadata = dict(child_state.metadata)
    answer_packets = list(metadata.get("downhill_answer_packets", []) or [])

    updated_answer_packets: list[dict[str, Any]] = []

    for payload in answer_packets:
        updated_payload = dict(payload)

        if _clean_text(updated_payload.get("answer_packet_id", "")) == packet.answer_packet_id:
            updated_payload["parent_consumption_status"] = (
                OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
            )
            updated_payload["consumed_by_parent_node_id"] = packet.source_node_id
            updated_payload["consumed_by_parent_node_label"] = packet.source_node_label
            updated_payload["consumed_at"] = actual_consumed_at

        updated_answer_packets.append(updated_payload)

    return replace(
        child_state,
        status=OBJECTIVE_AGENT_STATUS_READY,
        readiness="ready",
        warning_flags=list(child_state.warning_flags),
        blocking_flags=[],
        metadata={
            **metadata,
            "downhill_answer_packets": updated_answer_packets,
            "latest_downhill_answer_parent_consumption_status": (
                OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
            ),
            "latest_downhill_answer_consumed_by_parent_node_id": packet.source_node_id,
            "latest_downhill_answer_consumed_by_parent_node_label": packet.source_node_label,
            "latest_downhill_answer_consumed_at": actual_consumed_at,
            "updated_at": actual_consumed_at,
        },
    )


def consume_downhill_answer_packet_at_parent(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    parent_node_id: str,
    child_node_id: str,
    consumed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentDownhillAnswerConsumptionResult]:
    """
    Consume a child/workstream uphill answer packet at its parent/source node.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_parent_id = _clean_text(parent_node_id)
    cleaned_child_id = _clean_text(child_node_id)
    actual_consumed_at = _clean_text(consumed_at) or _utc_now_iso()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            child_node_id=cleaned_child_id,
            consumed_at=actual_consumed_at,
            message="Cannot consume downhill answer: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_parent_id not in tree.nodes_by_id:
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            child_node_id=cleaned_child_id,
            consumed_at=actual_consumed_at,
            message="Cannot consume downhill answer: parent node missing.",
            blocking_flags=["parent_node_missing"],
        )

    if cleaned_child_id not in tree.nodes_by_id:
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            child_node_id=cleaned_child_id,
            consumed_at=actual_consumed_at,
            message="Cannot consume downhill answer: child node missing.",
            blocking_flags=["child_node_missing"],
        )

    child_state = get_objective_agent_state_for_node(
        registry,
        cleaned_child_id,
    )

    if child_state is None:
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            child_node_id=cleaned_child_id,
            consumed_at=actual_consumed_at,
            message="Cannot consume downhill answer: child agent state missing.",
            blocking_flags=["missing_child_agent_state"],
        )

    packet = answer_packet_from_child_state(child_state)

    blockers = validate_downhill_answer_packet_for_parent_consumption(
        tree=tree,
        parent_node_id=cleaned_parent_id,
        child_node_id=cleaned_child_id,
        packet=packet,
    )

    if blockers:
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            child_node_id=cleaned_child_id,
            answer_packet=packet,
            child_agent_id=child_state.agent_id,
            consumed_at=actual_consumed_at,
            message="Cannot consume downhill answer: answer packet is invalid for parent consumption.",
            blocking_flags=blockers,
        )

    registry, binding_result = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_parent_id,
        bind_to_node_metadata=True,
        created_at=actual_consumed_at,
        bound_at=actual_consumed_at,
    )

    parent_state = get_objective_agent_state_for_node(
        registry,
        cleaned_parent_id,
    )

    if parent_state is None:
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            child_node_id=cleaned_child_id,
            answer_packet=packet,
            child_agent_id=child_state.agent_id,
            consumed_at=actual_consumed_at,
            message="Cannot consume downhill answer: parent agent state missing.",
            blocking_flags=["missing_parent_agent_state"],
        )

    status_before = _clean_text(parent_state.status)

    record = build_consumed_downhill_answer_record(
        packet=packet,
        consumed_at=actual_consumed_at,
    )

    updated_parent_state = apply_downhill_answer_to_parent_state(
        parent_state=parent_state,
        record=record,
        consumed_at=actual_consumed_at,
    )

    updated_child_state = mark_child_answer_packet_consumed_by_parent(
        child_state=child_state,
        packet=packet,
        consumed_at=actual_consumed_at,
    )

    registry = update_objective_agent_state_in_registry(
        registry=registry,
        state=updated_parent_state,
    )
    registry = update_objective_agent_state_in_registry(
        registry=registry,
        state=updated_child_state,
    )

    parent_refresh = refresh_objective_agent_node_metadata_from_registry(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_parent_id,
        bound_at=actual_consumed_at,
    )
    child_refresh = refresh_objective_agent_node_metadata_from_registry(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_child_id,
        bound_at=actual_consumed_at,
    )

    parent_node = tree.get_node(cleaned_parent_id)
    parent_metadata = getattr(parent_node, "metadata", {}) or {}
    parent_agent_metadata = parent_metadata.get(OBJECTIVE_AGENT_METADATA_KEY, {})

    if isinstance(parent_agent_metadata, dict):
        parent_agent_metadata["downhill_answer_consumption_version"] = (
            OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION
        )
        parent_agent_metadata["downhill_answer_consumption_status"] = (
            OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
        )
        parent_agent_metadata["latest_consumed_downhill_answer_packet_id"] = (
            record.answer_packet_id
        )
        parent_agent_metadata["latest_consumed_downhill_question_id"] = (
            record.question_id
        )
        parent_agent_metadata["consumed_downhill_answer_count"] = (
            updated_parent_state.metadata.get("consumed_downhill_answer_count", 0)
        )
        parent_metadata[OBJECTIVE_AGENT_METADATA_KEY] = parent_agent_metadata
        parent_node.metadata = parent_metadata

    child_node = tree.get_node(cleaned_child_id)
    child_metadata = getattr(child_node, "metadata", {}) or {}
    child_agent_metadata = child_metadata.get(OBJECTIVE_AGENT_METADATA_KEY, {})

    if isinstance(child_agent_metadata, dict):
        child_agent_metadata["latest_downhill_answer_parent_consumption_status"] = (
            OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
        )
        child_agent_metadata["latest_downhill_answer_consumed_by_parent_node_id"] = (
            cleaned_parent_id
        )
        child_agent_metadata["latest_downhill_answer_consumed_at"] = actual_consumed_at
        child_metadata[OBJECTIVE_AGENT_METADATA_KEY] = child_agent_metadata
        child_node.metadata = child_metadata

    registry_validation = validate_objective_agent_registry(registry)

    consumed_count = int(
        updated_parent_state.metadata.get("consumed_downhill_answer_count", 0) or 0
    )

    consumed = bool(
        parent_refresh.bound
        and child_refresh.bound
        and registry_validation.is_valid
        and consumed_count >= 1
        and updated_parent_state.metadata.get("clarification_loop_answer_received")
        is True
    )

    return registry, ObjectiveAgentDownhillAnswerConsumptionResult(
        version=OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION,
        consumed=consumed,
        tree_id=_tree_id(tree),
        parent_node_id=cleaned_parent_id,
        parent_node_label=_node_label(tree, cleaned_parent_id),
        child_node_id=cleaned_child_id,
        child_node_label=_node_label(tree, cleaned_child_id),
        answer_packet_id=packet.answer_packet_id,
        question_id=packet.question_id,
        answer_packet_valid=True,
        child_is_immediate_child=True,
        parent_agent_id=updated_parent_state.agent_id,
        parent_status_before=status_before,
        parent_status_after=updated_parent_state.status,
        parent_cycle_index=updated_parent_state.cycle_index,
        child_agent_id=updated_child_state.agent_id,
        child_state_updated=True,
        parent_state_updated=True,
        parent_node_metadata_refreshed=parent_refresh.bound,
        child_node_metadata_refreshed=child_refresh.bound,
        consumed_answer_count=consumed_count,
        answer_summary=record.answer_summary,
        answer_packet=packet,
        consumed_record=record,
        updated_parent_state=updated_parent_state,
        updated_child_state=updated_child_state,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        consumed_at=actual_consumed_at,
        message=(
            f"{record.parent_node_label} consumed uphill answer "
            f"{record.answer_packet_id} from {record.child_node_label}."
            if consumed
            else "Downhill answer consumption did not complete."
        ),
        warning_flags=list(registry_validation.warning_flags),
        blocking_flags=list(registry_validation.blocking_flags),
    )


def format_downhill_answer_consumption_result(
    result: ObjectiveAgentDownhillAnswerConsumptionResult,
) -> str:
    lines = [
        "PARENT DOWNHILL ANSWER CONSUMPTION RESULT",
        "=========================================",
        f"Version: {result.version}",
        f"Consumed: {result.consumed}",
        f"Question id: {result.question_id}",
        f"Answer packet id: {result.answer_packet_id}",
        f"Parent: {result.parent_node_label} [{result.parent_node_id}]",
        f"Child: {result.child_node_label} [{result.child_node_id}]",
        f"Answer packet valid: {result.answer_packet_valid}",
        f"Child is immediate child: {result.child_is_immediate_child}",
        f"Parent agent: {result.parent_agent_id}",
        f"Parent status: {result.parent_status_before} -> {result.parent_status_after}",
        f"Parent cycle index: {result.parent_cycle_index}",
        f"Child agent: {result.child_agent_id}",
        f"Parent state updated: {result.parent_state_updated}",
        f"Child state updated: {result.child_state_updated}",
        f"Parent metadata refreshed: {result.parent_node_metadata_refreshed}",
        f"Child metadata refreshed: {result.child_node_metadata_refreshed}",
        f"Consumed answer count: {result.consumed_answer_count}",
        f"Registry valid: {result.registry_valid}",
        f"Registry state count: {result.registry_state_count}",
        f"Consumed at: {result.consumed_at}",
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