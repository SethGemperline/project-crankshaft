from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_READY,
    OBJECTIVE_AGENT_STOP_REASON_BLOCKED,
    OBJECTIVE_AGENT_STOP_REASON_READY,
    ObjectiveAgentState,
    objective_agent_state_with_cycle_record,
    validate_objective_agent_state,
)
from objective_agent_higher_bridge import (
    OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION,
    OBJECTIVE_AGENT_HIGHER_INPUT_STATUS_READY,
    ObjectiveAgentHigherInputReport,
    ObjectiveAgentParentOutputPacket,
    build_higher_agent_input_report,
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
# PROJECT CRANKSHAFT V5.16.12
# HIGHER / ROOT AGENT PARENT-PACKET CONSUMPTION CYCLE
# ============================================================
#
# Purpose:
# - Let one higher/root ObjectiveAgent consume immediate parent/workstream
#   agent output packets.
# - Build a higher/root-agent local context from V5.16.11 parent packets.
# - Run a deterministic higher/root packet-consumption cycle.
# - Store a higher/root agent artifact ref and local state summary.
# - Refresh lightweight ObjectiveTree node metadata from updated higher state.
#
# Boundary:
# - Backend higher/root-agent proof only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No old parent_synthesis.py / upward_synthesis.py artifact attachment.
# - No autonomous traversal.
# - No Judgment routing/control.


OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION = (
    "v5_16_12_higher_root_agent_parent_packet_consumption_cycle"
)

OBJECTIVE_AGENT_HIGHER_PACKET_CONSUMER_DETERMINISTIC = (
    "v5_16_12_deterministic_higher_parent_packet_consumer"
)

OBJECTIVE_AGENT_HIGHER_ARTIFACT_KIND = "higher_agent_parent_packet_synthesis"


@dataclass(frozen=True)
class ObjectiveAgentHigherRuntimeContext:
    version: str

    tree_id: str
    higher_node_id: str
    higher_node_label: str
    higher_agent_id: str
    higher_agent_status: str
    higher_cycle_index: int

    parent_packet_count: int
    parent_packets: list[ObjectiveAgentParentOutputPacket] = field(default_factory=list)
    parent_labels: list[str] = field(default_factory=list)
    parent_artifact_refs: list[str] = field(default_factory=list)
    parent_higher_ready_summaries: list[str] = field(default_factory=list)

    context_scope_note: str = (
        "Higher/root agent consumes immediate parent/workstream-agent output "
        "packets only. It does not gather raw grandchildren, raw child-agent "
        "packets, raw leaf task internals, or old synthesis artifacts."
    )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentHigherCycleResult:
    version: str
    ran: bool

    higher_node_id: str
    higher_node_label: str
    higher_agent_id: str

    status_before: str = ""
    status_after: str = ""

    cycle_index: int = 0
    stop_reason: str = ""

    consumed_parent_packet_count: int = 0
    consumed_parent_labels: list[str] = field(default_factory=list)
    consumed_parent_artifact_refs: list[str] = field(default_factory=list)

    artifact_ref: str = ""
    artifact_kind: str = OBJECTIVE_AGENT_HIGHER_ARTIFACT_KIND
    higher_summary: str = ""
    cycle_note: str = ""

    context_built: bool = False
    node_metadata_refreshed: bool = False
    registry_state_count: int = 0

    updated_higher_state: Optional[ObjectiveAgentState] = None
    context: Optional[ObjectiveAgentHigherRuntimeContext] = None

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.updated_higher_state is not None:
            payload["updated_higher_state"] = self.updated_higher_state.to_dict()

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


def _make_higher_artifact_ref(higher_node_id: str, cycle_index: int) -> str:
    cleaned_node_id = _clean_text(higher_node_id) or "missing_higher_node"

    return (
        f"higher_agent_artifact_{cleaned_node_id}_"
        f"cycle_{cycle_index}_{uuid4().hex[:8]}"
    )


def _blocked_result(
    *,
    tree: Any = None,
    higher_node_id: str = "",
    higher_agent_id: str = "",
    message: str,
    blocking_flags: list[str],
) -> ObjectiveAgentHigherCycleResult:
    cleaned_higher_id = _clean_text(higher_node_id)

    return ObjectiveAgentHigherCycleResult(
        version=OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION,
        ran=False,
        higher_node_id=cleaned_higher_id,
        higher_node_label=_node_label(tree, cleaned_higher_id),
        higher_agent_id=higher_agent_id,
        message=message,
        blocking_flags=list(blocking_flags),
    )


def build_higher_agent_runtime_context(
    *,
    tree: Any,
    registry: ObjectiveAgentRegistry,
    higher_node_id: str,
    input_report: Optional[ObjectiveAgentHigherInputReport] = None,
) -> ObjectiveAgentHigherRuntimeContext:
    """
    Build higher/root-agent runtime context from immediate parent/workstream
    packets.

    This consumes V5.16.11 parent packets only. It does not inspect or gather
    raw grandchildren, child packets, leaf tasks, or old synthesis artifacts.
    """

    cleaned_higher_id = _clean_text(higher_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        raise ValueError("missing_objective_tree")

    if cleaned_higher_id not in tree.nodes_by_id:
        raise ValueError("higher_node_missing")

    higher_state = get_objective_agent_state_for_node(
        registry,
        cleaned_higher_id,
    )

    if higher_state is None:
        raise ValueError("missing_higher_agent_state")

    if input_report is None:
        input_report = build_higher_agent_input_report(
            tree=tree,
            registry=registry,
            higher_node_id=cleaned_higher_id,
        )

    if not input_report.ready_for_higher_agent_cycle:
        raise ValueError("higher_input_report_not_ready")

    parent_packets = list(input_report.parent_packets)

    return ObjectiveAgentHigherRuntimeContext(
        version=OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION,
        tree_id=_tree_id(tree),
        higher_node_id=cleaned_higher_id,
        higher_node_label=input_report.higher_node_label,
        higher_agent_id=higher_state.agent_id,
        higher_agent_status=higher_state.status,
        higher_cycle_index=higher_state.cycle_index,
        parent_packet_count=len(parent_packets),
        parent_packets=parent_packets,
        parent_labels=[packet.parent_node_label for packet in parent_packets],
        parent_artifact_refs=[
            packet.latest_parent_agent_artifact_ref
            for packet in parent_packets
            if packet.latest_parent_agent_artifact_ref
        ],
        parent_higher_ready_summaries=[
            packet.higher_ready_summary
            for packet in parent_packets
            if packet.higher_ready_summary
        ],
    )


def deterministic_higher_agent_parent_packet_consumer(
    *,
    context: ObjectiveAgentHigherRuntimeContext,
) -> tuple[str, str, list[str]]:
    """
    Deterministically synthesize a higher/root-agent summary from immediate
    parent/workstream packets.

    Returns: higher_summary, cycle_note, warning_flags.
    """

    warning_flags: list[str] = []

    if not context.parent_packets:
        return "", "No parent packets were available.", ["missing_parent_packets"]

    parent_lines = []

    for packet in context.parent_packets:
        parent_lines.append(
            f"- {packet.parent_node_label}: {packet.higher_ready_summary}"
        )

        if packet.consumed_child_labels:
            parent_lines.append(
                "  Child-agent packets consumed by parent/workstream: "
                + ", ".join(packet.consumed_child_labels)
            )

    higher_summary = (
        f"{context.higher_node_label} higher/root agent integrated "
        f"{context.parent_packet_count} immediate parent/workstream-agent "
        f"packet(s).\n"
        + "\n".join(parent_lines)
    )

    cycle_note = (
        f"{context.higher_node_label} consumed parent/workstream-agent packets "
        f"from {', '.join(context.parent_labels)}."
    )

    return higher_summary, cycle_note, warning_flags


def run_higher_agent_parent_packet_cycle(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    higher_node_id: str,
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentHigherCycleResult]:
    """
    Run one deterministic higher/root-agent cycle from immediate parent packets.

    This is the first higher/root-agent proof, not old root synthesis.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_higher_id = _clean_text(higher_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, _blocked_result(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            message="Cannot run higher/root agent: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_higher_id not in tree.nodes_by_id:
        return registry, _blocked_result(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            message="Cannot run higher/root agent: higher/root node missing.",
            blocking_flags=["higher_node_missing"],
        )

    actual_started_at = _clean_text(started_at) or _utc_now_iso()
    actual_completed_at = _clean_text(completed_at) or actual_started_at

    registry, binding_result = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_higher_id,
        bind_to_node_metadata=True,
        created_at=actual_started_at,
        bound_at=actual_started_at,
    )

    if not binding_result.bound:
        return registry, _blocked_result(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            message="Cannot run higher/root agent: agent binding failed.",
            blocking_flags=list(binding_result.blocking_flags),
        )

    higher_state_before = get_objective_agent_state_for_node(
        registry,
        cleaned_higher_id,
    )

    if higher_state_before is None:
        return registry, _blocked_result(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            message="Cannot run higher/root agent: agent state missing.",
            blocking_flags=["missing_higher_agent_state"],
        )

    state_validation = validate_objective_agent_state(higher_state_before)

    if not state_validation.is_valid:
        return registry, _blocked_result(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            higher_agent_id=higher_state_before.agent_id,
            message="Cannot run higher/root agent: agent state invalid.",
            blocking_flags=list(state_validation.blocking_flags),
        )

    input_report = build_higher_agent_input_report(
        tree=tree,
        registry=registry,
        higher_node_id=cleaned_higher_id,
    )

    if (
        not input_report.built
        or not input_report.ready_for_higher_agent_cycle
        or input_report.higher_input_status != OBJECTIVE_AGENT_HIGHER_INPUT_STATUS_READY
    ):
        blocked_state = objective_agent_state_with_cycle_record(
            higher_state_before,
            status_after=OBJECTIVE_AGENT_STATUS_BLOCKED,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_BLOCKED,
            cycle_note=(
                "Higher/root agent blocked: immediate parent/workstream-agent "
                "packets are not ready."
            ),
            produced_artifact_refs=[],
            warning_flags=list(input_report.warning_flags),
            blocking_flags=list(
                input_report.blocking_flags or ["higher_input_not_ready"]
            ),
            started_at=actual_started_at,
            completed_at=actual_completed_at,
        )

        blocked_state = replace(
            blocked_state,
            metadata={
                **dict(blocked_state.metadata),
                "higher_runtime_version": OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION,
                "higher_bridge_version": OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION,
                "higher_input_ready": False,
                "higher_input_report": input_report.to_dict(),
            },
        )

        registry = update_objective_agent_state_in_registry(
            registry=registry,
            state=blocked_state,
        )

        refresh_result = refresh_objective_agent_node_metadata_from_registry(
            tree=tree,
            registry=registry,
            objective_node_id=cleaned_higher_id,
            bound_at=actual_completed_at,
        )

        return registry, ObjectiveAgentHigherCycleResult(
            version=OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION,
            ran=False,
            higher_node_id=cleaned_higher_id,
            higher_node_label=input_report.higher_node_label,
            higher_agent_id=blocked_state.agent_id,
            status_before=higher_state_before.status,
            status_after=blocked_state.status,
            cycle_index=blocked_state.cycle_index,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_BLOCKED,
            consumed_parent_packet_count=input_report.ready_parent_packet_count,
            consumed_parent_labels=list(input_report.ready_parent_labels),
            consumed_parent_artifact_refs=[
                packet.latest_parent_agent_artifact_ref
                for packet in input_report.parent_packets
                if packet.latest_parent_agent_artifact_ref
            ],
            context_built=False,
            node_metadata_refreshed=refresh_result.bound,
            registry_state_count=len(registry.states_by_node_id),
            updated_higher_state=blocked_state,
            message=(
                "Higher/root agent cycle blocked: parent/workstream-agent "
                "packets are not all ready."
            ),
            warning_flags=list(input_report.warning_flags),
            blocking_flags=list(
                input_report.blocking_flags or ["higher_input_not_ready"]
            ),
        )

    context = build_higher_agent_runtime_context(
        tree=tree,
        registry=registry,
        higher_node_id=cleaned_higher_id,
        input_report=input_report,
    )

    higher_summary, cycle_note, consumer_warnings = (
        deterministic_higher_agent_parent_packet_consumer(context=context)
    )

    if not higher_summary:
        return registry, _blocked_result(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            higher_agent_id=higher_state_before.agent_id,
            message=(
                "Cannot run higher/root agent: deterministic higher consumer "
                "produced no summary."
            ),
            blocking_flags=["missing_higher_summary"],
        )

    next_cycle_index = int(higher_state_before.cycle_index or 0) + 1
    artifact_ref = _make_higher_artifact_ref(cleaned_higher_id, next_cycle_index)

    updated_higher_state = objective_agent_state_with_cycle_record(
        higher_state_before,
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

    updated_higher_state = replace(
        updated_higher_state,
        local_state_summary=higher_summary,
        latest_agent_artifact_ref=artifact_ref,
        metadata={
            **dict(updated_higher_state.metadata),
            "higher_runtime_version": OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION,
            "higher_bridge_version": OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION,
            "higher_packet_consumer": (
                OBJECTIVE_AGENT_HIGHER_PACKET_CONSUMER_DETERMINISTIC
            ),
            "higher_artifact_kind": OBJECTIVE_AGENT_HIGHER_ARTIFACT_KIND,
            "higher_input_ready": True,
            "higher_input_report": input_report.to_dict(),
            "consumed_parent_packet_count": len(context.parent_packets),
            "consumed_parent_labels": list(context.parent_labels),
            "consumed_parent_artifact_refs": list(context.parent_artifact_refs),
            "consumes_parent_agent_packets_not_raw_descendants": True,
            "does_not_call_old_root_synthesis": True,
        },
    )

    registry = update_objective_agent_state_in_registry(
        registry=registry,
        state=updated_higher_state,
    )

    refresh_result = refresh_objective_agent_node_metadata_from_registry(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_higher_id,
        bound_at=actual_completed_at,
    )

    node = tree.get_node(cleaned_higher_id)
    metadata = getattr(node, "metadata", {}) or {}
    agent_metadata = metadata.get(OBJECTIVE_AGENT_METADATA_KEY, {})

    if isinstance(agent_metadata, dict):
        agent_metadata["higher_runtime_version"] = OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION
        agent_metadata["higher_bridge_version"] = OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION
        agent_metadata["higher_input_ready"] = True
        agent_metadata["consumed_parent_packet_count"] = len(context.parent_packets)
        agent_metadata["consumed_parent_labels"] = list(context.parent_labels)
        agent_metadata["latest_higher_agent_artifact_ref"] = artifact_ref
        metadata[OBJECTIVE_AGENT_METADATA_KEY] = agent_metadata
        node.metadata = metadata

    registry_validation = validate_objective_agent_registry(registry)

    ran = refresh_result.bound and registry_validation.is_valid

    return registry, ObjectiveAgentHigherCycleResult(
        version=OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION,
        ran=ran,
        higher_node_id=cleaned_higher_id,
        higher_node_label=context.higher_node_label,
        higher_agent_id=updated_higher_state.agent_id,
        status_before=higher_state_before.status,
        status_after=updated_higher_state.status,
        cycle_index=updated_higher_state.cycle_index,
        stop_reason=OBJECTIVE_AGENT_STOP_REASON_READY,
        consumed_parent_packet_count=len(context.parent_packets),
        consumed_parent_labels=list(context.parent_labels),
        consumed_parent_artifact_refs=list(context.parent_artifact_refs),
        artifact_ref=artifact_ref,
        artifact_kind=OBJECTIVE_AGENT_HIGHER_ARTIFACT_KIND,
        higher_summary=higher_summary,
        cycle_note=cycle_note,
        context_built=True,
        node_metadata_refreshed=refresh_result.bound,
        registry_state_count=len(registry.states_by_node_id),
        updated_higher_state=updated_higher_state,
        context=context,
        message=(
            f"{context.higher_node_label} higher/root agent consumed "
            f"{len(context.parent_packets)} parent/workstream-agent packet(s)."
        ),
        warning_flags=[
            *consumer_warnings,
            *registry_validation.warning_flags,
        ],
        blocking_flags=list(registry_validation.blocking_flags),
    )


def format_higher_agent_runtime_context(
    context: ObjectiveAgentHigherRuntimeContext,
) -> str:
    lines = [
        "HIGHER / ROOT AGENT RUNTIME CONTEXT",
        "===================================",
        f"Version: {context.version}",
        f"Higher/root: {context.higher_node_label} [{context.higher_node_id}]",
        f"Higher agent: {context.higher_agent_id}",
        f"Higher status: {context.higher_agent_status}",
        f"Higher cycle index: {context.higher_cycle_index}",
        f"Parent packet count: {context.parent_packet_count}",
        "",
        "Scope:",
        context.context_scope_note,
    ]

    if context.parent_labels:
        lines.extend(["", "Parent/workstream packets:"])
        lines.extend(f"- {label}" for label in context.parent_labels)

    if context.parent_artifact_refs:
        lines.extend(["", "Parent/workstream artifact refs:"])
        lines.extend(f"- {ref}" for ref in context.parent_artifact_refs)

    return "\n".join(lines).strip()


def format_higher_agent_cycle_result(
    result: ObjectiveAgentHigherCycleResult,
) -> str:
    lines = [
        "HIGHER / ROOT AGENT PARENT-PACKET CYCLE RESULT",
        "==============================================",
        f"Version: {result.version}",
        f"Ran: {result.ran}",
        f"Higher/root: {result.higher_node_label} [{result.higher_node_id}]",
        f"Higher agent: {result.higher_agent_id}",
        f"Status: {result.status_before} -> {result.status_after}",
        f"Cycle index: {result.cycle_index}",
        f"Stop reason: {result.stop_reason}",
        f"Consumed parent packets: {result.consumed_parent_packet_count}",
        f"Artifact ref: {result.artifact_ref}",
        f"Artifact kind: {result.artifact_kind}",
        f"Context built: {result.context_built}",
        f"Node metadata refreshed: {result.node_metadata_refreshed}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.consumed_parent_labels:
        lines.extend(["", "Consumed parent/workstream labels:"])
        lines.extend(f"- {label}" for label in result.consumed_parent_labels)

    if result.consumed_parent_artifact_refs:
        lines.extend(["", "Consumed parent/workstream artifact refs:"])
        lines.extend(f"- {ref}" for ref in result.consumed_parent_artifact_refs)

    if result.higher_summary:
        lines.extend(["", "Higher/root summary:", result.higher_summary])

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()