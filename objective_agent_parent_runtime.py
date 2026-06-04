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
    validate_objective_agent_state,
)
from objective_agent_parent_bridge import (
    OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
    OBJECTIVE_AGENT_PARENT_INPUT_STATUS_READY,
    ObjectiveAgentChildOutputPacket,
    ObjectiveAgentParentInputReport,
    build_parent_agent_input_report,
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
# PROJECT CRANKSHAFT V5.16.10
# PARENT AGENT CHILD-PACKET CONSUMPTION CYCLE
# ============================================================
#
# Purpose:
# - Let one parent ObjectiveAgent consume immediate child-agent packets.
# - Build a parent-agent local context from V5.16.9 child output packets.
# - Run a deterministic parent-agent packet-consumption cycle.
# - Store a parent-agent artifact ref and local state summary.
# - Refresh lightweight ObjectiveTree node metadata from updated parent state.
#
# Boundary:
# - Backend parent-agent proof only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No old parent_synthesis.py / upward_synthesis.py artifact attachment.
# - No autonomous traversal.
# - No Judgment routing/control.


OBJECTIVE_AGENT_PARENT_RUNTIME_VERSION = (
    "v5_16_10_parent_agent_child_packet_consumption_cycle"
)

OBJECTIVE_AGENT_PARENT_PACKET_CONSUMER_DETERMINISTIC = (
    "v5_16_10_deterministic_parent_packet_consumer"
)

OBJECTIVE_AGENT_PARENT_ARTIFACT_KIND = "parent_agent_child_packet_synthesis"


@dataclass(frozen=True)
class ObjectiveAgentParentRuntimeContext:
    version: str

    tree_id: str
    parent_node_id: str
    parent_node_label: str
    parent_agent_id: str
    parent_agent_status: str
    parent_cycle_index: int

    child_packet_count: int
    child_packets: list[ObjectiveAgentChildOutputPacket] = field(default_factory=list)
    child_labels: list[str] = field(default_factory=list)
    child_artifact_refs: list[str] = field(default_factory=list)
    child_parent_ready_summaries: list[str] = field(default_factory=list)

    context_scope_note: str = (
        "Parent agent consumes immediate child-agent output packets only. "
        "It does not gather raw descendant leaf task internals."
    )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentParentCycleResult:
    version: str
    ran: bool

    parent_node_id: str
    parent_node_label: str
    parent_agent_id: str

    status_before: str = ""
    status_after: str = ""

    cycle_index: int = 0
    stop_reason: str = ""

    consumed_child_packet_count: int = 0
    consumed_child_labels: list[str] = field(default_factory=list)
    consumed_child_artifact_refs: list[str] = field(default_factory=list)

    artifact_ref: str = ""
    artifact_kind: str = OBJECTIVE_AGENT_PARENT_ARTIFACT_KIND
    parent_summary: str = ""
    cycle_note: str = ""

    context_built: bool = False
    node_metadata_refreshed: bool = False
    registry_state_count: int = 0

    updated_parent_state: Optional[ObjectiveAgentState] = None
    context: Optional[ObjectiveAgentParentRuntimeContext] = None

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.updated_parent_state is not None:
            payload["updated_parent_state"] = self.updated_parent_state.to_dict()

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


def _make_parent_artifact_ref(parent_node_id: str, cycle_index: int) -> str:
    cleaned_node_id = _clean_text(parent_node_id) or "missing_parent_node"

    return (
        f"parent_agent_artifact_{cleaned_node_id}_"
        f"cycle_{cycle_index}_{uuid4().hex[:8]}"
    )


def _blocked_result(
    *,
    tree: Any = None,
    parent_node_id: str = "",
    parent_agent_id: str = "",
    message: str,
    blocking_flags: list[str],
) -> ObjectiveAgentParentCycleResult:
    cleaned_parent_id = _clean_text(parent_node_id)

    return ObjectiveAgentParentCycleResult(
        version=OBJECTIVE_AGENT_PARENT_RUNTIME_VERSION,
        ran=False,
        parent_node_id=cleaned_parent_id,
        parent_node_label=_node_label(tree, cleaned_parent_id),
        parent_agent_id=parent_agent_id,
        message=message,
        blocking_flags=list(blocking_flags),
    )


def build_parent_agent_runtime_context(
    *,
    tree: Any,
    registry: ObjectiveAgentRegistry,
    parent_node_id: str,
    input_report: Optional[ObjectiveAgentParentInputReport] = None,
) -> ObjectiveAgentParentRuntimeContext:
    """
    Build parent-agent runtime context from immediate child-agent packets.

    This intentionally consumes V5.16.9 child packets only. It does not inspect
    or gather raw leaf task internals from descendant nodes.
    """

    cleaned_parent_id = _clean_text(parent_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        raise ValueError("missing_objective_tree")

    if cleaned_parent_id not in tree.nodes_by_id:
        raise ValueError("parent_node_missing")

    parent_state = get_objective_agent_state_for_node(
        registry,
        cleaned_parent_id,
    )

    if parent_state is None:
        raise ValueError("missing_parent_agent_state")

    if input_report is None:
        input_report = build_parent_agent_input_report(
            tree=tree,
            registry=registry,
            parent_node_id=cleaned_parent_id,
        )

    if not input_report.ready_for_parent_agent_cycle:
        raise ValueError("parent_input_report_not_ready")

    child_packets = list(input_report.child_packets)

    return ObjectiveAgentParentRuntimeContext(
        version=OBJECTIVE_AGENT_PARENT_RUNTIME_VERSION,
        tree_id=_tree_id(tree),
        parent_node_id=cleaned_parent_id,
        parent_node_label=input_report.parent_node_label,
        parent_agent_id=parent_state.agent_id,
        parent_agent_status=parent_state.status,
        parent_cycle_index=parent_state.cycle_index,
        child_packet_count=len(child_packets),
        child_packets=child_packets,
        child_labels=[packet.child_node_label for packet in child_packets],
        child_artifact_refs=[
            packet.latest_agent_artifact_ref
            for packet in child_packets
            if packet.latest_agent_artifact_ref
        ],
        child_parent_ready_summaries=[
            packet.parent_ready_summary
            for packet in child_packets
            if packet.parent_ready_summary
        ],
    )


def deterministic_parent_agent_packet_consumer(
    *,
    context: ObjectiveAgentParentRuntimeContext,
) -> tuple[str, str, list[str]]:
    """
    Deterministically synthesize a parent-agent summary from child packets.

    Returns: parent_summary, cycle_note, warning_flags.
    """

    warning_flags: list[str] = []

    if not context.child_packets:
        return "", "No child packets were available.", ["missing_child_packets"]

    child_lines = []

    for packet in context.child_packets:
        child_lines.append(
            f"- {packet.child_node_label}: {packet.parent_ready_summary}"
        )

        if packet.consumed_leaf_task_refs:
            child_lines.append(
                f"  Direct leaf refs consumed by child: "
                f"{', '.join(packet.consumed_leaf_task_refs)}"
            )

    parent_summary = (
        f"{context.parent_node_label} parent agent integrated "
        f"{context.child_packet_count} immediate child-agent packet(s).\n"
        + "\n".join(child_lines)
    )

    cycle_note = (
        f"{context.parent_node_label} consumed child-agent packets from "
        f"{', '.join(context.child_labels)}."
    )

    return parent_summary, cycle_note, warning_flags


def run_parent_agent_child_packet_cycle(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    parent_node_id: str,
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentParentCycleResult]:
    """
    Run one deterministic parent-agent cycle from immediate child-agent packets.

    This is the first parent-agent proof, not old parent synthesis.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_parent_id = _clean_text(parent_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            message="Cannot run parent agent: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_parent_id not in tree.nodes_by_id:
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            message="Cannot run parent agent: parent node missing.",
            blocking_flags=["parent_node_missing"],
        )

    actual_started_at = _clean_text(started_at) or _utc_now_iso()
    actual_completed_at = _clean_text(completed_at) or actual_started_at

    registry, binding_result = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_parent_id,
        bind_to_node_metadata=True,
        created_at=actual_started_at,
        bound_at=actual_started_at,
    )

    if not binding_result.bound:
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            message="Cannot run parent agent: parent agent binding failed.",
            blocking_flags=list(binding_result.blocking_flags),
        )

    parent_state_before = get_objective_agent_state_for_node(
        registry,
        cleaned_parent_id,
    )

    if parent_state_before is None:
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            message="Cannot run parent agent: parent agent state missing.",
            blocking_flags=["missing_parent_agent_state"],
        )

    state_validation = validate_objective_agent_state(parent_state_before)

    if not state_validation.is_valid:
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            parent_agent_id=parent_state_before.agent_id,
            message="Cannot run parent agent: parent agent state invalid.",
            blocking_flags=list(state_validation.blocking_flags),
        )

    input_report = build_parent_agent_input_report(
        tree=tree,
        registry=registry,
        parent_node_id=cleaned_parent_id,
    )

    if (
        not input_report.built
        or not input_report.ready_for_parent_agent_cycle
        or input_report.parent_input_status != OBJECTIVE_AGENT_PARENT_INPUT_STATUS_READY
    ):
        blocked_state = objective_agent_state_with_cycle_record(
            parent_state_before,
            status_after=OBJECTIVE_AGENT_STATUS_BLOCKED,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_BLOCKED,
            cycle_note="Parent agent blocked: immediate child-agent packets are not ready.",
            produced_artifact_refs=[],
            warning_flags=list(input_report.warning_flags),
            blocking_flags=list(input_report.blocking_flags or ["parent_input_not_ready"]),
            started_at=actual_started_at,
            completed_at=actual_completed_at,
        )

        blocked_state = replace(
            blocked_state,
            metadata={
                **dict(blocked_state.metadata),
                "parent_runtime_version": OBJECTIVE_AGENT_PARENT_RUNTIME_VERSION,
                "parent_bridge_version": OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
                "parent_input_ready": False,
                "parent_input_report": input_report.to_dict(),
            },
        )

        registry = update_objective_agent_state_in_registry(
            registry=registry,
            state=blocked_state,
        )

        refresh_result = refresh_objective_agent_node_metadata_from_registry(
            tree=tree,
            registry=registry,
            objective_node_id=cleaned_parent_id,
            bound_at=actual_completed_at,
        )

        return registry, ObjectiveAgentParentCycleResult(
            version=OBJECTIVE_AGENT_PARENT_RUNTIME_VERSION,
            ran=False,
            parent_node_id=cleaned_parent_id,
            parent_node_label=input_report.parent_node_label,
            parent_agent_id=blocked_state.agent_id,
            status_before=parent_state_before.status,
            status_after=blocked_state.status,
            cycle_index=blocked_state.cycle_index,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_BLOCKED,
            consumed_child_packet_count=input_report.ready_child_packet_count,
            consumed_child_labels=list(input_report.ready_child_labels),
            consumed_child_artifact_refs=[
                packet.latest_agent_artifact_ref
                for packet in input_report.child_packets
                if packet.latest_agent_artifact_ref
            ],
            context_built=False,
            node_metadata_refreshed=refresh_result.bound,
            registry_state_count=len(registry.states_by_node_id),
            updated_parent_state=blocked_state,
            message="Parent agent cycle blocked: child-agent packets are not all ready.",
            warning_flags=list(input_report.warning_flags),
            blocking_flags=list(input_report.blocking_flags or ["parent_input_not_ready"]),
        )

    context = build_parent_agent_runtime_context(
        tree=tree,
        registry=registry,
        parent_node_id=cleaned_parent_id,
        input_report=input_report,
    )

    parent_summary, cycle_note, consumer_warnings = (
        deterministic_parent_agent_packet_consumer(context=context)
    )

    if not parent_summary:
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            parent_agent_id=parent_state_before.agent_id,
            message="Cannot run parent agent: deterministic parent consumer produced no summary.",
            blocking_flags=["missing_parent_summary"],
        )

    next_cycle_index = int(parent_state_before.cycle_index or 0) + 1
    artifact_ref = _make_parent_artifact_ref(cleaned_parent_id, next_cycle_index)

    updated_parent_state = objective_agent_state_with_cycle_record(
        parent_state_before,
        status_after=OBJECTIVE_AGENT_STATUS_READY,
        stop_reason=OBJECTIVE_AGENT_STOP_REASON_READY,
        cycle_note=cycle_note,
        produced_artifact_refs=[artifact_ref],
        consumed_leaf_refs=[],
        created_leaf_refs=[],
        warning_flags=consumer_warnings,
        blocking_flags=[],
        started_at=actual_started_at,
        completed_at=actual_completed_at,
    )

    updated_parent_state = replace(
        updated_parent_state,
        local_state_summary=parent_summary,
        latest_agent_artifact_ref=artifact_ref,
        metadata={
            **dict(updated_parent_state.metadata),
            "parent_runtime_version": OBJECTIVE_AGENT_PARENT_RUNTIME_VERSION,
            "parent_bridge_version": OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
            "parent_packet_consumer": OBJECTIVE_AGENT_PARENT_PACKET_CONSUMER_DETERMINISTIC,
            "parent_artifact_kind": OBJECTIVE_AGENT_PARENT_ARTIFACT_KIND,
            "parent_input_ready": True,
            "parent_input_report": input_report.to_dict(),
            "consumed_child_packet_count": len(context.child_packets),
            "consumed_child_labels": list(context.child_labels),
            "consumed_child_artifact_refs": list(context.child_artifact_refs),
            "consumes_child_agent_packets_not_raw_leaf_internals": True,
            "does_not_call_old_parent_synthesis": True,
        },
    )

    registry = update_objective_agent_state_in_registry(
        registry=registry,
        state=updated_parent_state,
    )

    refresh_result = refresh_objective_agent_node_metadata_from_registry(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_parent_id,
        bound_at=actual_completed_at,
    )

    node = tree.get_node(cleaned_parent_id)
    metadata = getattr(node, "metadata", {}) or {}
    agent_metadata = metadata.get("v5_16_objective_agent", {})

    if isinstance(agent_metadata, dict):
        agent_metadata["parent_runtime_version"] = OBJECTIVE_AGENT_PARENT_RUNTIME_VERSION
        agent_metadata["parent_bridge_version"] = OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION
        agent_metadata["parent_input_ready"] = True
        agent_metadata["consumed_child_packet_count"] = len(context.child_packets)
        agent_metadata["consumed_child_labels"] = list(context.child_labels)
        agent_metadata["latest_parent_agent_artifact_ref"] = artifact_ref
        metadata["v5_16_objective_agent"] = agent_metadata
        node.metadata = metadata

    registry_validation = validate_objective_agent_registry(registry)

    ran = refresh_result.bound and registry_validation.is_valid

    return registry, ObjectiveAgentParentCycleResult(
        version=OBJECTIVE_AGENT_PARENT_RUNTIME_VERSION,
        ran=ran,
        parent_node_id=cleaned_parent_id,
        parent_node_label=context.parent_node_label,
        parent_agent_id=updated_parent_state.agent_id,
        status_before=parent_state_before.status,
        status_after=updated_parent_state.status,
        cycle_index=updated_parent_state.cycle_index,
        stop_reason=OBJECTIVE_AGENT_STOP_REASON_READY,
        consumed_child_packet_count=len(context.child_packets),
        consumed_child_labels=list(context.child_labels),
        consumed_child_artifact_refs=list(context.child_artifact_refs),
        artifact_ref=artifact_ref,
        artifact_kind=OBJECTIVE_AGENT_PARENT_ARTIFACT_KIND,
        parent_summary=parent_summary,
        cycle_note=cycle_note,
        context_built=True,
        node_metadata_refreshed=refresh_result.bound,
        registry_state_count=len(registry.states_by_node_id),
        updated_parent_state=updated_parent_state,
        context=context,
        message=(
            f"{context.parent_node_label} parent agent consumed "
            f"{len(context.child_packets)} child-agent packet(s)."
        ),
        warning_flags=[
            *consumer_warnings,
            *registry_validation.warning_flags,
        ],
        blocking_flags=list(registry_validation.blocking_flags),
    )


def format_parent_agent_runtime_context(
    context: ObjectiveAgentParentRuntimeContext,
) -> str:
    lines = [
        "PARENT AGENT RUNTIME CONTEXT",
        "============================",
        f"Version: {context.version}",
        f"Parent: {context.parent_node_label} [{context.parent_node_id}]",
        f"Parent agent: {context.parent_agent_id}",
        f"Parent status: {context.parent_agent_status}",
        f"Parent cycle index: {context.parent_cycle_index}",
        f"Child packet count: {context.child_packet_count}",
        "",
        "Scope:",
        context.context_scope_note,
    ]

    if context.child_labels:
        lines.extend(["", "Child packets:"])
        lines.extend(f"- {label}" for label in context.child_labels)

    if context.child_artifact_refs:
        lines.extend(["", "Child artifact refs:"])
        lines.extend(f"- {ref}" for ref in context.child_artifact_refs)

    return "\n".join(lines).strip()


def format_parent_agent_cycle_result(
    result: ObjectiveAgentParentCycleResult,
) -> str:
    lines = [
        "PARENT AGENT CHILD-PACKET CYCLE RESULT",
        "======================================",
        f"Version: {result.version}",
        f"Ran: {result.ran}",
        f"Parent: {result.parent_node_label} [{result.parent_node_id}]",
        f"Parent agent: {result.parent_agent_id}",
        f"Status: {result.status_before} -> {result.status_after}",
        f"Cycle index: {result.cycle_index}",
        f"Stop reason: {result.stop_reason}",
        f"Consumed child packets: {result.consumed_child_packet_count}",
        f"Artifact ref: {result.artifact_ref}",
        f"Artifact kind: {result.artifact_kind}",
        f"Context built: {result.context_built}",
        f"Node metadata refreshed: {result.node_metadata_refreshed}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.consumed_child_labels:
        lines.extend(["", "Consumed child labels:"])
        lines.extend(f"- {label}" for label in result.consumed_child_labels)

    if result.consumed_child_artifact_refs:
        lines.extend(["", "Consumed child artifact refs:"])
        lines.extend(f"- {ref}" for ref in result.consumed_child_artifact_refs)

    if result.parent_summary:
        lines.extend(["", "Parent summary:", result.parent_summary])

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()