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
# PROJECT CRANKSHAFT V5.16.11
# PARENT-AGENT OUTPUT PACKET / HIGHER-AGENT INPUT BRIDGE
# ============================================================
#
# Purpose:
# - Convert completed parent/workstream ObjectiveAgent state into a higher/root
#   consumable packet.
# - Preserve parent agent identity, direct child-packet consumption refs,
#   parent artifact refs, local state summary, and cycle provenance.
# - Attach the packet to the existing parent/workstream ObjectiveTree node
#   metadata.
# - Let a selected higher/root node gather immediate parent-agent packets.
# - Preserve the V5.16 rule:
#     higher/root agents consume immediate parent/workstream agent packets,
#     not raw grandchildren, not raw leaf tasks, and not old synthesis artifacts.
#
# Boundary:
# - Packet/metadata/readiness bridge only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No parent/root synthesis generation.
# - No old parent_synthesis.py / upward_synthesis.py attachment.
# - No autonomous traversal.
# - No Judgment routing/control.


OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION = (
    "v5_16_11_parent_agent_output_packet_higher_input_bridge"
)

OBJECTIVE_AGENT_PARENT_PACKET_METADATA_KEY = (
    "v5_16_parent_agent_output_packet"
)

OBJECTIVE_AGENT_PARENT_PACKET_HISTORY_METADATA_KEY = (
    "v5_16_parent_agent_output_packet_history"
)

OBJECTIVE_AGENT_HIGHER_INPUT_STATUS_READY = "ready_for_higher_agent"
OBJECTIVE_AGENT_HIGHER_INPUT_STATUS_MISSING = "missing_parent_agent_packet"
OBJECTIVE_AGENT_HIGHER_INPUT_STATUS_BLOCKED = "blocked"


@dataclass(frozen=True)
class ObjectiveAgentParentOutputPacket:
    version: str
    packet_id: str
    built: bool

    parent_agent_id: str
    parent_node_id: str
    parent_node_label: str
    parent_depth: int

    higher_node_id: str = ""

    cycle_index: int = 0
    agent_status: str = ""

    local_state_summary: str = ""
    latest_cycle_note: str = ""

    latest_parent_agent_artifact_ref: str = ""
    owned_artifact_refs: list[str] = field(default_factory=list)

    consumed_child_packet_count: int = 0
    consumed_child_labels: list[str] = field(default_factory=list)
    consumed_child_artifact_refs: list[str] = field(default_factory=list)

    higher_ready_summary: str = ""
    higher_input_status: str = OBJECTIVE_AGENT_HIGHER_INPUT_STATUS_READY

    created_at: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentParentPacketAttachmentResult:
    version: str
    attached: bool

    parent_node_id: str
    parent_node_label: str
    parent_agent_id: str
    packet_id: str

    metadata_key: str = OBJECTIVE_AGENT_PARENT_PACKET_METADATA_KEY
    history_metadata_key: str = OBJECTIVE_AGENT_PARENT_PACKET_HISTORY_METADATA_KEY

    attached_packet_count: int = 0
    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentHigherInputReport:
    version: str
    built: bool

    higher_node_id: str
    higher_node_label: str
    higher_agent_id: str = ""

    immediate_parent_count: int = 0
    ready_parent_packet_count: int = 0
    missing_parent_packet_count: int = 0

    ready_for_higher_agent_cycle: bool = False

    parent_packets: list[ObjectiveAgentParentOutputPacket] = field(default_factory=list)
    ready_parent_labels: list[str] = field(default_factory=list)
    missing_parent_labels: list[str] = field(default_factory=list)

    higher_input_status: str = OBJECTIVE_AGENT_HIGHER_INPUT_STATUS_BLOCKED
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
    return f"parent_agent_packet_{state.node_id}_cycle_{state.cycle_index}"


def _metadata_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [_clean_text(item) for item in value if _clean_text(item)]

    return []


def build_parent_agent_output_packet_from_state(
    *,
    agent_state: ObjectiveAgentState,
    created_at: Optional[str] = None,
) -> ObjectiveAgentParentOutputPacket:
    """
    Build a higher/root-consumable packet from parent/workstream agent state.

    This packet is the higher/root agent's intended input. It can reference
    child-agent artifacts already consumed by the parent, but it does not
    gather raw grandchildren or leaf task internals.
    """

    validation = validate_objective_agent_state(agent_state)
    actual_created_at = _clean_text(created_at) or _utc_now_iso()

    blocking_flags = list(validation.blocking_flags)
    warning_flags = list(validation.warning_flags)

    metadata = dict(agent_state.metadata or {})

    consumed_child_packet_count = int(
        metadata.get("consumed_child_packet_count", 0) or 0
    )
    consumed_child_labels = _metadata_list(
        metadata.get("consumed_child_labels", [])
    )
    consumed_child_artifact_refs = _metadata_list(
        metadata.get("consumed_child_artifact_refs", [])
    )

    if not _clean_text(agent_state.local_state_summary):
        blocking_flags.append("missing_parent_local_state_summary")

    if not _clean_text(agent_state.latest_agent_artifact_ref):
        blocking_flags.append("missing_latest_parent_agent_artifact_ref")

    if agent_state.cycle_index <= 0:
        blocking_flags.append("missing_parent_agent_cycle_history")

    if consumed_child_packet_count <= 0:
        blocking_flags.append("missing_consumed_child_packet_count")

    built = not blocking_flags
    higher_status = (
        OBJECTIVE_AGENT_HIGHER_INPUT_STATUS_READY
        if built
        else OBJECTIVE_AGENT_HIGHER_INPUT_STATUS_BLOCKED
    )

    summary_parts = []

    if agent_state.local_state_summary:
        summary_parts.append(agent_state.local_state_summary)

    if agent_state.latest_agent_artifact_ref:
        summary_parts.append(
            f"Latest parent-agent artifact: {agent_state.latest_agent_artifact_ref}."
        )

    if consumed_child_labels:
        summary_parts.append(
            "Consumed child-agent packets from: "
            + ", ".join(consumed_child_labels)
            + "."
        )

    higher_ready_summary = " ".join(summary_parts).strip()

    return ObjectiveAgentParentOutputPacket(
        version=OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION,
        packet_id=_packet_id_for_state(agent_state),
        built=built,
        parent_agent_id=agent_state.agent_id,
        parent_node_id=agent_state.node_id,
        parent_node_label=agent_state.node_label,
        parent_depth=agent_state.depth,
        higher_node_id=agent_state.parent_node_id,
        cycle_index=agent_state.cycle_index,
        agent_status=agent_state.status,
        local_state_summary=agent_state.local_state_summary,
        latest_cycle_note=agent_state.latest_cycle_note,
        latest_parent_agent_artifact_ref=agent_state.latest_agent_artifact_ref,
        owned_artifact_refs=list(agent_state.owned_artifact_refs),
        consumed_child_packet_count=consumed_child_packet_count,
        consumed_child_labels=consumed_child_labels,
        consumed_child_artifact_refs=consumed_child_artifact_refs,
        higher_ready_summary=higher_ready_summary,
        higher_input_status=higher_status,
        created_at=actual_created_at,
        metadata={
            "created_by": OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION,
            "source_parent_agent_state_ref": agent_state.agent_id,
            "source_cycle_index": agent_state.cycle_index,
            "higher_consumes_parent_agent_packet_not_raw_grandchildren": True,
            "does_not_mutate_objective_tree_structure": True,
            "does_not_execute_leaf_task": True,
            "does_not_call_old_parent_synthesis": True,
        },
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def validate_parent_agent_output_packet(
    packet: ObjectiveAgentParentOutputPacket,
) -> bool:
    if packet is None:
        return False

    if packet.version != OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION:
        return False

    if not packet.built:
        return False

    if packet.higher_input_status != OBJECTIVE_AGENT_HIGHER_INPUT_STATUS_READY:
        return False

    if not _clean_text(packet.packet_id):
        return False

    if not _clean_text(packet.parent_agent_id):
        return False

    if not _clean_text(packet.parent_node_id):
        return False

    if not _clean_text(packet.higher_ready_summary):
        return False

    if not _clean_text(packet.latest_parent_agent_artifact_ref):
        return False

    if packet.consumed_child_packet_count <= 0:
        return False

    return True


def attach_parent_agent_output_packet_to_node_metadata(
    *,
    tree: Any,
    parent_node_id: str,
    packet: ObjectiveAgentParentOutputPacket,
    attached_at: Optional[str] = None,
) -> ObjectiveAgentParentPacketAttachmentResult:
    """
    Attach latest and history parent-agent output packet metadata to an existing
    parent/workstream ObjectiveTree node.

    This mutates node.metadata only. It does not change tree structure.
    """

    cleaned_parent_id = _clean_text(parent_node_id)
    actual_attached_at = _clean_text(attached_at) or _utc_now_iso()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ObjectiveAgentParentPacketAttachmentResult(
            version=OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION,
            attached=False,
            parent_node_id=cleaned_parent_id,
            parent_node_label="",
            parent_agent_id=_clean_text(getattr(packet, "parent_agent_id", "")),
            packet_id=_clean_text(getattr(packet, "packet_id", "")),
            message="Cannot attach parent-agent packet: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_parent_id not in tree.nodes_by_id:
        return ObjectiveAgentParentPacketAttachmentResult(
            version=OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION,
            attached=False,
            parent_node_id=cleaned_parent_id,
            parent_node_label="",
            parent_agent_id=_clean_text(getattr(packet, "parent_agent_id", "")),
            packet_id=_clean_text(getattr(packet, "packet_id", "")),
            message="Cannot attach parent-agent packet: parent node missing.",
            blocking_flags=["parent_node_missing"],
        )

    node = tree.get_node(cleaned_parent_id)

    if packet is None:
        return ObjectiveAgentParentPacketAttachmentResult(
            version=OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION,
            attached=False,
            parent_node_id=cleaned_parent_id,
            parent_node_label=_safe_node_label(node),
            parent_agent_id="",
            packet_id="",
            message="Cannot attach parent-agent packet: packet is missing.",
            blocking_flags=["missing_parent_agent_packet"],
        )

    if packet.parent_node_id != cleaned_parent_id:
        return ObjectiveAgentParentPacketAttachmentResult(
            version=OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION,
            attached=False,
            parent_node_id=cleaned_parent_id,
            parent_node_label=_safe_node_label(node),
            parent_agent_id=packet.parent_agent_id,
            packet_id=packet.packet_id,
            message="Cannot attach parent-agent packet: packet belongs to a different node.",
            blocking_flags=["parent_packet_node_mismatch"],
        )

    if not validate_parent_agent_output_packet(packet):
        return ObjectiveAgentParentPacketAttachmentResult(
            version=OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION,
            attached=False,
            parent_node_id=cleaned_parent_id,
            parent_node_label=_safe_node_label(node),
            parent_agent_id=packet.parent_agent_id,
            packet_id=packet.packet_id,
            message="Cannot attach parent-agent packet: packet is not higher-ready.",
            warning_flags=list(packet.warning_flags),
            blocking_flags=list(packet.blocking_flags or ["parent_packet_not_ready"]),
        )

    metadata = _node_metadata(node)
    packet_payload = {
        **packet.to_dict(),
        "attached_at": actual_attached_at,
    }

    history = metadata.get(OBJECTIVE_AGENT_PARENT_PACKET_HISTORY_METADATA_KEY, [])

    if not isinstance(history, list):
        history = []

    history.append(packet_payload)

    metadata[OBJECTIVE_AGENT_PARENT_PACKET_METADATA_KEY] = packet_payload
    metadata[OBJECTIVE_AGENT_PARENT_PACKET_HISTORY_METADATA_KEY] = history
    node.metadata = metadata

    return ObjectiveAgentParentPacketAttachmentResult(
        version=OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION,
        attached=True,
        parent_node_id=cleaned_parent_id,
        parent_node_label=_safe_node_label(node),
        parent_agent_id=packet.parent_agent_id,
        packet_id=packet.packet_id,
        attached_packet_count=len(history),
        message=(
            f"Parent-agent output packet attached to {packet.parent_node_label}."
        ),
        warning_flags=list(packet.warning_flags),
        blocking_flags=[],
    )


def latest_parent_agent_output_packet_from_node(
    node: Any,
) -> Optional[ObjectiveAgentParentOutputPacket]:
    metadata = _node_metadata(node)
    payload = metadata.get(OBJECTIVE_AGENT_PARENT_PACKET_METADATA_KEY)

    if not isinstance(payload, dict):
        return None

    allowed_fields = {
        field_name
        for field_name in ObjectiveAgentParentOutputPacket.__dataclass_fields__
    }

    packet_payload = {
        key: value
        for key, value in payload.items()
        if key in allowed_fields
    }

    try:
        return ObjectiveAgentParentOutputPacket(**packet_payload)
    except TypeError:
        return None


def build_higher_agent_input_report(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    higher_node_id: str,
) -> ObjectiveAgentHigherInputReport:
    """
    Gather immediate parent/workstream-agent packets for one higher/root node.

    This intentionally gathers only immediate children. It does not walk down
    to grandchildren, child-agent packet internals, or leaf task internals.
    """

    cleaned_higher_id = _clean_text(higher_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ObjectiveAgentHigherInputReport(
            version=OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION,
            built=False,
            higher_node_id=cleaned_higher_id,
            higher_node_label="",
            message="Cannot build higher-agent input report: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_higher_id not in tree.nodes_by_id:
        return ObjectiveAgentHigherInputReport(
            version=OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION,
            built=False,
            higher_node_id=cleaned_higher_id,
            higher_node_label="",
            message="Cannot build higher-agent input report: higher/root node missing.",
            blocking_flags=["higher_node_missing"],
        )

    higher_node = tree.get_node(cleaned_higher_id)
    higher_label = _safe_node_label(higher_node)

    higher_agent_id = ""

    if registry is not None:
        higher_state = get_objective_agent_state_for_node(
            registry,
            cleaned_higher_id,
        )
        if higher_state is not None:
            higher_agent_id = higher_state.agent_id

    immediate_children = list(tree.get_children(cleaned_higher_id))
    parent_packets: list[ObjectiveAgentParentOutputPacket] = []
    ready_parent_labels: list[str] = []
    missing_parent_labels: list[str] = []
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    for child in immediate_children:
        child_label = _safe_node_label(child)
        packet = latest_parent_agent_output_packet_from_node(child)

        if packet is not None and validate_parent_agent_output_packet(packet):
            parent_packets.append(packet)
            ready_parent_labels.append(child_label)
        else:
            missing_parent_labels.append(child_label)

    if missing_parent_labels:
        blocking_flags.append(
            "missing_parent_agent_packets:" + ", ".join(missing_parent_labels)
        )

    ready = bool(immediate_children) and not missing_parent_labels

    status = (
        OBJECTIVE_AGENT_HIGHER_INPUT_STATUS_READY
        if ready
        else OBJECTIVE_AGENT_HIGHER_INPUT_STATUS_MISSING
    )

    return ObjectiveAgentHigherInputReport(
        version=OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION,
        built=True,
        higher_node_id=cleaned_higher_id,
        higher_node_label=higher_label,
        higher_agent_id=higher_agent_id,
        immediate_parent_count=len(immediate_children),
        ready_parent_packet_count=len(parent_packets),
        missing_parent_packet_count=len(missing_parent_labels),
        ready_for_higher_agent_cycle=ready,
        parent_packets=parent_packets,
        ready_parent_labels=ready_parent_labels,
        missing_parent_labels=missing_parent_labels,
        higher_input_status=status,
        message=(
            f"{higher_label} has {len(parent_packets)}/{len(immediate_children)} "
            "immediate parent/workstream-agent packet(s) ready."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def build_and_attach_parent_agent_output_packet_from_registry(
    *,
    tree: Any,
    registry: ObjectiveAgentRegistry,
    parent_node_id: str,
    created_at: Optional[str] = None,
    attached_at: Optional[str] = None,
) -> tuple[
    ObjectiveAgentParentOutputPacket,
    ObjectiveAgentParentPacketAttachmentResult,
]:
    state = get_objective_agent_state_for_node(registry, parent_node_id)

    if state is None:
        packet = ObjectiveAgentParentOutputPacket(
            version=OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION,
            packet_id="",
            built=False,
            parent_agent_id="",
            parent_node_id=_clean_text(parent_node_id),
            parent_node_label="",
            parent_depth=0,
            higher_input_status=OBJECTIVE_AGENT_HIGHER_INPUT_STATUS_BLOCKED,
            created_at=_clean_text(created_at) or _utc_now_iso(),
            blocking_flags=["missing_agent_state_for_parent_node"],
        )

        result = attach_parent_agent_output_packet_to_node_metadata(
            tree=tree,
            parent_node_id=parent_node_id,
            packet=packet,
            attached_at=attached_at,
        )

        return packet, result

    packet = build_parent_agent_output_packet_from_state(
        agent_state=state,
        created_at=created_at,
    )

    result = attach_parent_agent_output_packet_to_node_metadata(
        tree=tree,
        parent_node_id=parent_node_id,
        packet=packet,
        attached_at=attached_at,
    )

    return packet, result


def format_parent_agent_output_packet(
    packet: ObjectiveAgentParentOutputPacket,
) -> str:
    lines = [
        "PARENT AGENT OUTPUT PACKET",
        "==========================",
        f"Version: {packet.version}",
        f"Built: {packet.built}",
        f"Packet: {packet.packet_id}",
        f"Parent/workstream: {packet.parent_node_label} [{packet.parent_node_id}]",
        f"Agent: {packet.parent_agent_id}",
        f"Higher/root node: {packet.higher_node_id}",
        f"Cycle index: {packet.cycle_index}",
        f"Status: {packet.agent_status}",
        f"Latest parent artifact: {packet.latest_parent_agent_artifact_ref}",
        f"Consumed child packet count: {packet.consumed_child_packet_count}",
        f"Higher input status: {packet.higher_input_status}",
    ]

    if packet.consumed_child_labels:
        lines.extend(["", "Consumed child labels:"])
        lines.extend(f"- {label}" for label in packet.consumed_child_labels)

    if packet.higher_ready_summary:
        lines.extend(["", "Higher-ready summary:", packet.higher_ready_summary])

    if packet.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in packet.warning_flags)

    if packet.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in packet.blocking_flags)

    return "\n".join(lines).strip()


def format_higher_agent_input_report(
    report: ObjectiveAgentHigherInputReport,
) -> str:
    lines = [
        "HIGHER AGENT INPUT REPORT",
        "=========================",
        f"Version: {report.version}",
        f"Built: {report.built}",
        f"Higher/root: {report.higher_node_label} [{report.higher_node_id}]",
        f"Higher agent: {report.higher_agent_id}",
        f"Immediate parent/workstream nodes: {report.immediate_parent_count}",
        f"Ready parent packets: {report.ready_parent_packet_count}",
        f"Missing parent packets: {report.missing_parent_packet_count}",
        f"Ready for higher agent cycle: {report.ready_for_higher_agent_cycle}",
        f"Status: {report.higher_input_status}",
    ]

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.ready_parent_labels:
        lines.extend(["", "Ready parent/workstream packets:"])
        lines.extend(f"- {label}" for label in report.ready_parent_labels)

    if report.missing_parent_labels:
        lines.extend(["", "Missing parent/workstream packets:"])
        lines.extend(f"- {label}" for label in report.missing_parent_labels)

    if report.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    return "\n".join(lines).strip()