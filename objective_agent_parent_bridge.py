from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

from objective_agent import (
    ObjectiveAgentState,
    validate_objective_agent_state,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
)


# ============================================================
# PROJECT CRANKSHAFT V5.16.9
# CHILD AGENT OUTPUT PACKET / PARENT INPUT BRIDGE
# ============================================================
#
# Purpose:
# - Convert completed child ObjectiveAgent state into a parent-consumable packet.
# - Preserve direct child agent identity, latest artifact refs, consumed leaf refs,
#   local state summary, and cycle provenance.
# - Attach the packet to the existing child ObjectiveTree node metadata.
# - Let a selected parent gather immediate child-agent packets.
# - Preserve the V5.16 rule that a parent consumes child agent summaries/artifacts,
#   not raw descendant leaf task internals.
#
# Boundary:
# - Packet/metadata/readiness bridge only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No parent-agent synthesis.
# - No autonomous traversal.
# - No Judgment routing/control.


OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION = (
    "v5_16_9_child_agent_output_packet_parent_input_bridge"
)

OBJECTIVE_AGENT_CHILD_PACKET_METADATA_KEY = (
    "v5_16_child_agent_output_packet"
)

OBJECTIVE_AGENT_CHILD_PACKET_HISTORY_METADATA_KEY = (
    "v5_16_child_agent_output_packet_history"
)

OBJECTIVE_AGENT_PARENT_INPUT_STATUS_READY = "ready_for_parent_agent"
OBJECTIVE_AGENT_PARENT_INPUT_STATUS_MISSING = "missing_child_agent_packet"
OBJECTIVE_AGENT_PARENT_INPUT_STATUS_BLOCKED = "blocked"


@dataclass(frozen=True)
class ObjectiveAgentChildOutputPacket:
    version: str
    packet_id: str
    built: bool

    child_agent_id: str
    child_node_id: str
    child_node_label: str
    child_depth: int

    parent_node_id: str = ""

    cycle_index: int = 0
    agent_status: str = ""

    local_state_summary: str = ""
    latest_cycle_note: str = ""

    latest_agent_artifact_ref: str = ""
    owned_artifact_refs: list[str] = field(default_factory=list)
    direct_leaf_task_refs: list[str] = field(default_factory=list)
    consumed_leaf_task_refs: list[str] = field(default_factory=list)

    parent_ready_summary: str = ""
    parent_input_status: str = OBJECTIVE_AGENT_PARENT_INPUT_STATUS_READY

    created_at: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentChildPacketAttachmentResult:
    version: str
    attached: bool

    child_node_id: str
    child_node_label: str
    child_agent_id: str
    packet_id: str

    metadata_key: str = OBJECTIVE_AGENT_CHILD_PACKET_METADATA_KEY
    history_metadata_key: str = OBJECTIVE_AGENT_CHILD_PACKET_HISTORY_METADATA_KEY

    attached_packet_count: int = 0
    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentParentInputReport:
    version: str
    built: bool

    parent_node_id: str
    parent_node_label: str
    parent_agent_id: str = ""

    immediate_child_count: int = 0
    ready_child_packet_count: int = 0
    missing_child_packet_count: int = 0

    ready_for_parent_agent_cycle: bool = False

    child_packets: list[ObjectiveAgentChildOutputPacket] = field(default_factory=list)
    ready_child_labels: list[str] = field(default_factory=list)
    missing_child_labels: list[str] = field(default_factory=list)

    parent_input_status: str = OBJECTIVE_AGENT_PARENT_INPUT_STATUS_BLOCKED
    message: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _node_metadata(node: Any) -> dict[str, Any]:
    metadata = getattr(node, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        metadata = {}

    try:
        node.metadata = metadata
    except Exception:
        return {}

    return metadata


def _safe_node_label(node: Any) -> str:
    return _clean_text(getattr(node, "label", "")) or _clean_text(
        getattr(node, "objective_node_id", "")
    )


def _packet_id_for_state(state: ObjectiveAgentState) -> str:
    return f"child_agent_packet_{state.node_id}_cycle_{state.cycle_index}"


def build_child_agent_output_packet_from_state(
    *,
    agent_state: ObjectiveAgentState,
    created_at: Optional[str] = None,
) -> ObjectiveAgentChildOutputPacket:
    """
    Build a parent-consumable packet from a child ObjectiveAgent state.

    This packet is the parent's intended input. It can include refs to leaf
    results, but it does not expose or gather raw descendant leaf task internals.
    """

    validation = validate_objective_agent_state(agent_state)
    actual_created_at = _clean_text(created_at) or _utc_now_iso()

    blocking_flags = list(validation.blocking_flags)
    warning_flags = list(validation.warning_flags)

    if not _clean_text(agent_state.local_state_summary):
        blocking_flags.append("missing_local_state_summary")

    if not _clean_text(agent_state.latest_agent_artifact_ref):
        blocking_flags.append("missing_latest_agent_artifact_ref")

    if agent_state.cycle_index <= 0 and not agent_state.consumed_leaf_task_refs:
        blocking_flags.append("missing_agent_cycle_history")

    if agent_state.cycle_index <= 0 and agent_state.consumed_leaf_task_refs:
        warning_flags.append("packet_built_from_consumed_leaf_without_agent_cycle")
        
    built = not blocking_flags
    parent_status = (
        OBJECTIVE_AGENT_PARENT_INPUT_STATUS_READY
        if built
        else OBJECTIVE_AGENT_PARENT_INPUT_STATUS_BLOCKED
    )

    summary_parts = []

    if agent_state.local_state_summary:
        summary_parts.append(agent_state.local_state_summary)

    if agent_state.latest_agent_artifact_ref:
        summary_parts.append(
            f"Latest artifact: {agent_state.latest_agent_artifact_ref}."
        )

    if agent_state.consumed_leaf_task_refs:
        summary_parts.append(
            "Consumed direct leaf tasks: "
            + ", ".join(agent_state.consumed_leaf_task_refs)
            + "."
        )

    parent_ready_summary = " ".join(summary_parts).strip()

    return ObjectiveAgentChildOutputPacket(
        version=OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
        packet_id=_packet_id_for_state(agent_state),
        built=built,
        child_agent_id=agent_state.agent_id,
        child_node_id=agent_state.node_id,
        child_node_label=agent_state.node_label,
        child_depth=agent_state.depth,
        parent_node_id=agent_state.parent_node_id,
        cycle_index=agent_state.cycle_index,
        agent_status=agent_state.status,
        local_state_summary=agent_state.local_state_summary,
        latest_cycle_note=agent_state.latest_cycle_note,
        latest_agent_artifact_ref=agent_state.latest_agent_artifact_ref,
        owned_artifact_refs=list(agent_state.owned_artifact_refs),
        direct_leaf_task_refs=list(agent_state.leaf_task_refs),
        consumed_leaf_task_refs=list(agent_state.consumed_leaf_task_refs),
        parent_ready_summary=parent_ready_summary,
        parent_input_status=parent_status,
        created_at=actual_created_at,
        metadata={
            "created_by": OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
            "source_agent_state_ref": agent_state.agent_id,
            "source_cycle_index": agent_state.cycle_index,
            "parent_consumes_child_agent_packet_not_raw_leaf_tree": True,
            "does_not_mutate_objective_tree_structure": True,
            "does_not_execute_leaf_task": True,
        },
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def validate_child_agent_output_packet(
    packet: ObjectiveAgentChildOutputPacket,
) -> bool:
    if packet is None:
        return False

    if packet.version != OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION:
        return False

    if not packet.built:
        return False

    if packet.parent_input_status != OBJECTIVE_AGENT_PARENT_INPUT_STATUS_READY:
        return False

    if not _clean_text(packet.packet_id):
        return False

    if not _clean_text(packet.child_agent_id):
        return False

    if not _clean_text(packet.child_node_id):
        return False

    if not _clean_text(packet.parent_ready_summary):
        return False

    if not _clean_text(packet.latest_agent_artifact_ref):
        return False

    return True


def attach_child_agent_output_packet_to_node_metadata(
    *,
    tree: Any,
    child_node_id: str,
    packet: ObjectiveAgentChildOutputPacket,
    attached_at: Optional[str] = None,
) -> ObjectiveAgentChildPacketAttachmentResult:
    """
    Attach latest and history child-agent output packet metadata to the existing
    child ObjectiveTree node.

    This mutates node.metadata only. It does not change tree structure.
    """

    cleaned_child_id = _clean_text(child_node_id)
    actual_attached_at = _clean_text(attached_at) or _utc_now_iso()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ObjectiveAgentChildPacketAttachmentResult(
            version=OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
            attached=False,
            child_node_id=cleaned_child_id,
            child_node_label="",
            child_agent_id=_clean_text(getattr(packet, "child_agent_id", "")),
            packet_id=_clean_text(getattr(packet, "packet_id", "")),
            message="Cannot attach child-agent packet: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_child_id not in tree.nodes_by_id:
        return ObjectiveAgentChildPacketAttachmentResult(
            version=OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
            attached=False,
            child_node_id=cleaned_child_id,
            child_node_label="",
            child_agent_id=_clean_text(getattr(packet, "child_agent_id", "")),
            packet_id=_clean_text(getattr(packet, "packet_id", "")),
            message="Cannot attach child-agent packet: child node missing.",
            blocking_flags=["child_node_missing"],
        )

    node = tree.get_node(cleaned_child_id)

    if packet is None:
        return ObjectiveAgentChildPacketAttachmentResult(
            version=OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
            attached=False,
            child_node_id=cleaned_child_id,
            child_node_label=_safe_node_label(node),
            child_agent_id="",
            packet_id="",
            message="Cannot attach child-agent packet: packet is missing.",
            blocking_flags=["missing_child_agent_packet"],
        )

    if packet.child_node_id != cleaned_child_id:
        return ObjectiveAgentChildPacketAttachmentResult(
            version=OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
            attached=False,
            child_node_id=cleaned_child_id,
            child_node_label=_safe_node_label(node),
            child_agent_id=packet.child_agent_id,
            packet_id=packet.packet_id,
            message="Cannot attach child-agent packet: packet belongs to a different node.",
            blocking_flags=["child_packet_node_mismatch"],
        )

    if not validate_child_agent_output_packet(packet):
        return ObjectiveAgentChildPacketAttachmentResult(
            version=OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
            attached=False,
            child_node_id=cleaned_child_id,
            child_node_label=_safe_node_label(node),
            child_agent_id=packet.child_agent_id,
            packet_id=packet.packet_id,
            message="Cannot attach child-agent packet: packet is not parent-ready.",
            warning_flags=list(packet.warning_flags),
            blocking_flags=list(packet.blocking_flags or ["child_packet_not_ready"]),
        )

    metadata = _node_metadata(node)
    packet_payload = {
        **packet.to_dict(),
        "attached_at": actual_attached_at,
    }

    history = metadata.get(OBJECTIVE_AGENT_CHILD_PACKET_HISTORY_METADATA_KEY, [])

    if not isinstance(history, list):
        history = []

    history.append(packet_payload)

    metadata[OBJECTIVE_AGENT_CHILD_PACKET_METADATA_KEY] = packet_payload
    metadata[OBJECTIVE_AGENT_CHILD_PACKET_HISTORY_METADATA_KEY] = history
    node.metadata = metadata

    return ObjectiveAgentChildPacketAttachmentResult(
        version=OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
        attached=True,
        child_node_id=cleaned_child_id,
        child_node_label=_safe_node_label(node),
        child_agent_id=packet.child_agent_id,
        packet_id=packet.packet_id,
        attached_packet_count=len(history),
        message=(
            f"Child-agent output packet attached to {packet.child_node_label}."
        ),
        warning_flags=list(packet.warning_flags),
        blocking_flags=[],
    )


def latest_child_agent_output_packet_from_node(
    node: Any,
) -> Optional[ObjectiveAgentChildOutputPacket]:
    metadata = _node_metadata(node)
    payload = metadata.get(OBJECTIVE_AGENT_CHILD_PACKET_METADATA_KEY)

    if not isinstance(payload, dict):
        return None

    allowed_fields = {
        field_name
        for field_name in ObjectiveAgentChildOutputPacket.__dataclass_fields__
    }

    packet_payload = {
        key: value
        for key, value in payload.items()
        if key in allowed_fields
    }

    try:
        return ObjectiveAgentChildOutputPacket(**packet_payload)
    except TypeError:
        return None


def build_parent_agent_input_report(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    parent_node_id: str,
) -> ObjectiveAgentParentInputReport:
    """
    Gather immediate child-agent packets for one parent ObjectiveTree node.

    This intentionally gathers only immediate children. It does not walk down
    to descendant leaf internals.
    """

    cleaned_parent_id = _clean_text(parent_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ObjectiveAgentParentInputReport(
            version=OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
            built=False,
            parent_node_id=cleaned_parent_id,
            parent_node_label="",
            message="Cannot build parent-agent input report: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_parent_id not in tree.nodes_by_id:
        return ObjectiveAgentParentInputReport(
            version=OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
            built=False,
            parent_node_id=cleaned_parent_id,
            parent_node_label="",
            message="Cannot build parent-agent input report: parent node missing.",
            blocking_flags=["parent_node_missing"],
        )

    parent_node = tree.get_node(cleaned_parent_id)
    parent_label = _safe_node_label(parent_node)

    parent_agent_id = ""

    if registry is not None:
        parent_state = get_objective_agent_state_for_node(
            registry,
            cleaned_parent_id,
        )
        if parent_state is not None:
            parent_agent_id = parent_state.agent_id

    immediate_children = list(tree.get_children(cleaned_parent_id))
    child_packets: list[ObjectiveAgentChildOutputPacket] = []
    ready_child_labels: list[str] = []
    missing_child_labels: list[str] = []
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    for child in immediate_children:
        child_label = _safe_node_label(child)
        packet = latest_child_agent_output_packet_from_node(child)

        if packet is not None and validate_child_agent_output_packet(packet):
            child_packets.append(packet)
            ready_child_labels.append(child_label)
        else:
            missing_child_labels.append(child_label)

    if missing_child_labels:
        blocking_flags.append(
            "missing_child_agent_packets:" + ", ".join(missing_child_labels)
        )

    ready = bool(immediate_children) and not missing_child_labels

    status = (
        OBJECTIVE_AGENT_PARENT_INPUT_STATUS_READY
        if ready
        else OBJECTIVE_AGENT_PARENT_INPUT_STATUS_MISSING
    )

    return ObjectiveAgentParentInputReport(
        version=OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
        built=True,
        parent_node_id=cleaned_parent_id,
        parent_node_label=parent_label,
        parent_agent_id=parent_agent_id,
        immediate_child_count=len(immediate_children),
        ready_child_packet_count=len(child_packets),
        missing_child_packet_count=len(missing_child_labels),
        ready_for_parent_agent_cycle=ready,
        child_packets=child_packets,
        ready_child_labels=ready_child_labels,
        missing_child_labels=missing_child_labels,
        parent_input_status=status,
        message=(
            f"{parent_label} has {len(child_packets)}/{len(immediate_children)} "
            "immediate child-agent packet(s) ready."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def build_and_attach_child_agent_output_packet_from_registry(
    *,
    tree: Any,
    registry: ObjectiveAgentRegistry,
    child_node_id: str,
    created_at: Optional[str] = None,
    attached_at: Optional[str] = None,
) -> tuple[ObjectiveAgentChildOutputPacket, ObjectiveAgentChildPacketAttachmentResult]:
    state = get_objective_agent_state_for_node(registry, child_node_id)

    if state is None:
        packet = ObjectiveAgentChildOutputPacket(
            version=OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
            packet_id="",
            built=False,
            child_agent_id="",
            child_node_id=_clean_text(child_node_id),
            child_node_label="",
            child_depth=0,
            parent_input_status=OBJECTIVE_AGENT_PARENT_INPUT_STATUS_BLOCKED,
            created_at=_clean_text(created_at) or _utc_now_iso(),
            blocking_flags=["missing_agent_state_for_child_node"],
        )

        result = attach_child_agent_output_packet_to_node_metadata(
            tree=tree,
            child_node_id=child_node_id,
            packet=packet,
            attached_at=attached_at,
        )

        return packet, result

    packet = build_child_agent_output_packet_from_state(
        agent_state=state,
        created_at=created_at,
    )

    result = attach_child_agent_output_packet_to_node_metadata(
        tree=tree,
        child_node_id=child_node_id,
        packet=packet,
        attached_at=attached_at,
    )

    return packet, result


def format_child_agent_output_packet(packet: ObjectiveAgentChildOutputPacket) -> str:
    lines = [
        "CHILD AGENT OUTPUT PACKET",
        "=========================",
        f"Version: {packet.version}",
        f"Built: {packet.built}",
        f"Packet: {packet.packet_id}",
        f"Child: {packet.child_node_label} [{packet.child_node_id}]",
        f"Agent: {packet.child_agent_id}",
        f"Parent node: {packet.parent_node_id}",
        f"Cycle index: {packet.cycle_index}",
        f"Status: {packet.agent_status}",
        f"Latest artifact: {packet.latest_agent_artifact_ref}",
        f"Direct leaves: {len(packet.direct_leaf_task_refs)}",
        f"Consumed leaves: {len(packet.consumed_leaf_task_refs)}",
        f"Parent input status: {packet.parent_input_status}",
    ]

    if packet.parent_ready_summary:
        lines.extend(["", "Parent-ready summary:", packet.parent_ready_summary])

    if packet.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in packet.warning_flags)

    if packet.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in packet.blocking_flags)

    return "\n".join(lines).strip()


def format_parent_agent_input_report(report: ObjectiveAgentParentInputReport) -> str:
    lines = [
        "PARENT AGENT INPUT REPORT",
        "=========================",
        f"Version: {report.version}",
        f"Built: {report.built}",
        f"Parent: {report.parent_node_label} [{report.parent_node_id}]",
        f"Parent agent: {report.parent_agent_id}",
        f"Immediate children: {report.immediate_child_count}",
        f"Ready child packets: {report.ready_child_packet_count}",
        f"Missing child packets: {report.missing_child_packet_count}",
        f"Ready for parent agent cycle: {report.ready_for_parent_agent_cycle}",
        f"Status: {report.parent_input_status}",
    ]

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.ready_child_labels:
        lines.extend(["", "Ready children:"])
        lines.extend(f"- {label}" for label in report.ready_child_labels)

    if report.missing_child_labels:
        lines.extend(["", "Missing children:"])
        lines.extend(f"- {label}" for label in report.missing_child_labels)

    if report.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    return "\n".join(lines).strip()