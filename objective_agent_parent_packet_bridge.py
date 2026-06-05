from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    ObjectiveAgentState,
)
from objective_agent_parent_bridge import (
    OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
    ObjectiveAgentChildOutputPacket,
    ObjectiveAgentChildPacketAttachmentResult,
    attach_child_agent_output_packet_to_node_metadata,
    build_child_agent_output_packet_from_state,
    latest_child_agent_output_packet_from_node,
)
from objective_agent_parent_consumption_cycle import (
    OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION,
    OBJECTIVE_AGENT_PARENT_CONSUMPTION_STATUS_CONSUMED,
    ObjectiveAgentParentConsumptionCycleResult,
    run_parent_agent_consumption_cycle,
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
# PROJECT CRANKSHAFT V5.18.5
# PARENT / WORKSTREAM PACKET BRIDGE
# ============================================================
#
# What this module does:
# - Given a parent ObjectiveAgent that has consumed immediate child packets,
#   convert that parent state into an upward-visible packet.
# - Attach that packet to the parent node metadata so a higher/root node can
#   consume it later as an immediate child/workstream packet.
#
# What this module does NOT do:
# - It does not run higher/root consumption.
# - It does not run live provider/model calls.
# - It does not scrape grandchildren.
# - It does not gather raw descendant leaf task internals.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION = (
    "v5_18_5_parent_workstream_packet_bridge"
)

OBJECTIVE_AGENT_PARENT_PACKET_STATUS_ATTACHED = "parent_workstream_packet_attached"
OBJECTIVE_AGENT_PARENT_PACKET_STATUS_BLOCKED = "parent_workstream_packet_blocked"


@dataclass(frozen=True)
class ObjectiveAgentParentPacketBridgeResult:
    version: str
    bridged: bool

    tree_id: str
    parent_node_id: str
    parent_node_label: str

    agent_id: str = ""
    agent_status: str = ""
    agent_cycle_index: int = 0

    parent_consumption_present: bool = False
    parent_consumption_status: str = ""

    packet_built: bool = False
    packet_attached: bool = False
    packet_id: str = ""
    parent_ready_summary: str = ""
    packet_artifact_ref: str = ""

    node_metadata_refreshed: bool = False

    consumption_cycle_result: Optional[ObjectiveAgentParentConsumptionCycleResult] = None
    packet: Optional[ObjectiveAgentChildOutputPacket] = None
    attach_result: Optional[ObjectiveAgentChildPacketAttachmentResult] = None
    updated_state: Optional[ObjectiveAgentState] = None

    registry_valid: bool = False
    registry_state_count: int = 0

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.consumption_cycle_result is not None:
            payload["consumption_cycle_result"] = (
                self.consumption_cycle_result.to_dict()
            )

        if self.packet is not None:
            payload["packet"] = self.packet.to_dict()

        if self.attach_result is not None:
            payload["attach_result"] = self.attach_result.to_dict()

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
    parent_node_id: str = "",
    parent_node_label: str = "",
    agent_id: str = "",
    agent_status: str = "",
    agent_cycle_index: int = 0,
    consumption_cycle_result: Optional[ObjectiveAgentParentConsumptionCycleResult] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentParentPacketBridgeResult:
    cleaned_parent_id = _clean_text(parent_node_id)

    return ObjectiveAgentParentPacketBridgeResult(
        version=OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION,
        bridged=False,
        tree_id=_tree_id(tree),
        parent_node_id=cleaned_parent_id,
        parent_node_label=(
            _clean_text(parent_node_label)
            or _node_label(tree, cleaned_parent_id)
        ),
        agent_id=agent_id,
        agent_status=agent_status,
        agent_cycle_index=agent_cycle_index,
        consumption_cycle_result=consumption_cycle_result,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def state_has_parent_consumption_ready_for_packet(
    state: Optional[ObjectiveAgentState],
) -> bool:
    if state is None:
        return False

    metadata = dict(getattr(state, "metadata", {}) or {})

    return bool(
        metadata.get("parent_consumption_cycle_version")
        == OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION
        and metadata.get("parent_consumption_status")
        == OBJECTIVE_AGENT_PARENT_CONSUMPTION_STATUS_CONSUMED
        and _clean_text(metadata.get("parent_consumption_artifact_ref", ""))
        and _clean_text(metadata.get("parent_packet_ready_summary", ""))
    )


def enrich_parent_state_for_upward_packet(
    *,
    state: ObjectiveAgentState,
    updated_at: Optional[str] = None,
) -> ObjectiveAgentState:
    """
    Mark a consumed parent state as ready to behave as an upward workstream packet.

    This is the bridge between:
    - node as parent of its immediate children
    - same node as child/workstream relative to its own parent
    """

    actual_updated_at = _clean_text(updated_at) or _utc_now_iso()
    metadata = dict(getattr(state, "metadata", {}) or {})

    parent_packet_ready_summary = _clean_text(
        metadata.get("parent_packet_ready_summary", "")
    )

    if not parent_packet_ready_summary:
        parent_packet_ready_summary = _clean_text(
            getattr(state, "local_state_summary", "")
        )

    return replace(
        state,
        metadata={
            **metadata,
            "parent_packet_bridge_version": OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION,
            "parent_packet_status": OBJECTIVE_AGENT_PARENT_PACKET_STATUS_ATTACHED,
            "parent_packet_ready_for_higher_consumption": True,
            "parent_packet_ready_summary": parent_packet_ready_summary,
            "parent_bridge_version": OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
            "node_can_now_act_as_workstream_child": True,
            "does_not_run_higher_consumption": True,
            "does_not_create_runtime_task": True,
            "does_not_mutate_runtime_topology": True,
            "does_not_scrape_grandchildren": True,
            "does_not_gather_raw_leaf_internals": True,
            "parent_packet_bridge_updated_at": actual_updated_at,
        },
    )


def bridge_parent_state_to_workstream_packet(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    parent_node_id: str,
    attached_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentParentPacketBridgeResult]:
    """
    Build and attach an upward-visible packet from an already-consumed parent state.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_parent_id = _clean_text(parent_node_id)
    actual_attached_at = _clean_text(attached_at) or _utc_now_iso()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            message="Cannot bridge parent packet: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_parent_id not in tree.nodes_by_id:
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            message="Cannot bridge parent packet: parent node missing.",
            blocking_flags=["parent_node_missing"],
        )

    parent_label = _node_label(tree, cleaned_parent_id)

    state = get_objective_agent_state_for_node(
        registry,
        cleaned_parent_id,
    )

    if state is None:
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            parent_node_label=parent_label,
            message="Cannot bridge parent packet: parent agent state missing.",
            blocking_flags=["missing_parent_agent_state"],
        )

    state_metadata = dict(getattr(state, "metadata", {}) or {})

    if not state_has_parent_consumption_ready_for_packet(state):
        blocked_state = replace(
            state,
            status=OBJECTIVE_AGENT_STATUS_BLOCKED,
            blocking_flags=[
                *list(getattr(state, "blocking_flags", []) or []),
                "parent_consumption_not_ready_for_packet",
            ],
            metadata={
                **state_metadata,
                "parent_packet_bridge_version": (
                    OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION
                ),
                "parent_packet_status": (
                    OBJECTIVE_AGENT_PARENT_PACKET_STATUS_BLOCKED
                ),
                "parent_packet_blocking_flags": [
                    "parent_consumption_not_ready_for_packet"
                ],
            },
        )

        registry = update_objective_agent_state_in_registry(
            registry=registry,
            state=blocked_state,
        )

        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            parent_node_label=parent_label,
            agent_id=state.agent_id,
            agent_status=state.status,
            agent_cycle_index=state.cycle_index,
            message="Cannot bridge parent packet: parent consumption state is not ready.",
            blocking_flags=["parent_consumption_not_ready_for_packet"],
        )

    enriched_state = enrich_parent_state_for_upward_packet(
        state=state,
        updated_at=actual_attached_at,
    )

    registry = update_objective_agent_state_in_registry(
        registry=registry,
        state=enriched_state,
    )

    packet = build_child_agent_output_packet_from_state(
        agent_state=enriched_state,
        created_at=actual_attached_at,
    )

    attach_result = attach_child_agent_output_packet_to_node_metadata(
        tree=tree,
        child_node_id=cleaned_parent_id,
        packet=packet,
        attached_at=actual_attached_at,
    )

    packet_blockers: list[str] = []

    if not packet.built:
        packet_blockers.append("parent_workstream_packet_not_built")

    if not attach_result.attached:
        packet_blockers.extend(
            attach_result.blocking_flags or ["parent_workstream_packet_not_attached"]
        )

    node_metadata_refreshed = False

    if not packet_blockers:
        enriched_state = replace(
            enriched_state,
            metadata={
                **dict(enriched_state.metadata),
                "parent_packet_status": (
                    OBJECTIVE_AGENT_PARENT_PACKET_STATUS_ATTACHED
                ),
                "parent_packet_id": packet.packet_id,
                "parent_packet_attached": True,
                "parent_packet_attached_at": actual_attached_at,
                "parent_packet_artifact_ref": packet.latest_agent_artifact_ref,
                "parent_packet_parent_ready_summary": packet.parent_ready_summary,
            },
        )

        registry = update_objective_agent_state_in_registry(
            registry=registry,
            state=enriched_state,
        )

        refresh_result = refresh_objective_agent_node_metadata_from_registry(
            tree=tree,
            registry=registry,
            objective_node_id=cleaned_parent_id,
            bound_at=actual_attached_at,
        )

        node_metadata_refreshed = refresh_result.bound

        parent_node = tree.get_node(cleaned_parent_id)
        metadata = getattr(parent_node, "metadata", {}) or {}
        agent_metadata = metadata.get(OBJECTIVE_AGENT_METADATA_KEY, {})

        if isinstance(agent_metadata, dict):
            agent_metadata["parent_packet_bridge_version"] = (
                OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION
            )
            agent_metadata["parent_packet_status"] = (
                OBJECTIVE_AGENT_PARENT_PACKET_STATUS_ATTACHED
            )
            agent_metadata["parent_packet_id"] = packet.packet_id
            agent_metadata["parent_packet_artifact_ref"] = (
                packet.latest_agent_artifact_ref
            )
            agent_metadata["parent_packet_parent_ready_summary"] = (
                packet.parent_ready_summary
            )
            agent_metadata["node_can_now_act_as_workstream_child"] = True
            metadata[OBJECTIVE_AGENT_METADATA_KEY] = agent_metadata
            parent_node.metadata = metadata

    registry_validation = validate_objective_agent_registry(registry)

    bridged = (
        not packet_blockers
        and packet.built
        and attach_result.attached
        and node_metadata_refreshed
        and registry_validation.is_valid
    )

    return registry, ObjectiveAgentParentPacketBridgeResult(
        version=OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION,
        bridged=bridged,
        tree_id=_tree_id(tree),
        parent_node_id=cleaned_parent_id,
        parent_node_label=parent_label,
        agent_id=enriched_state.agent_id,
        agent_status=enriched_state.status,
        agent_cycle_index=enriched_state.cycle_index,
        parent_consumption_present=True,
        parent_consumption_status=enriched_state.metadata.get(
            "parent_consumption_status",
            "",
        ),
        packet_built=packet.built,
        packet_attached=attach_result.attached,
        packet_id=packet.packet_id,
        parent_ready_summary=packet.parent_ready_summary,
        packet_artifact_ref=packet.latest_agent_artifact_ref,
        node_metadata_refreshed=node_metadata_refreshed,
        packet=packet,
        attach_result=attach_result,
        updated_state=enriched_state,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        message=(
            f"{parent_label} parent/workstream packet was attached for higher consumption."
            if bridged
            else f"{parent_label} parent/workstream packet bridge did not complete."
        ),
        warning_flags=[
            *attach_result.warning_flags,
            *registry_validation.warning_flags,
        ],
        blocking_flags=[
            *packet_blockers,
            *registry_validation.blocking_flags,
        ],
    )


def run_parent_workstream_packet_bridge(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    parent_node_id: str,
    run_consumption_if_missing: bool = False,
    prepare_missing_child_packets: bool = False,
    request_id: Optional[str] = None,
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentParentPacketBridgeResult]:
    """
    Bridge a parent state upward as a workstream packet.

    If run_consumption_if_missing is True, this can first run V5.18.4 parent
    consumption, optionally preparing child packets first.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_parent_id = _clean_text(parent_node_id)
    actual_started_at = _clean_text(started_at) or _utc_now_iso()
    actual_completed_at = _clean_text(completed_at) or actual_started_at

    consumption_result: Optional[ObjectiveAgentParentConsumptionCycleResult] = None

    state = get_objective_agent_state_for_node(registry, cleaned_parent_id)

    if run_consumption_if_missing and not state_has_parent_consumption_ready_for_packet(
        state
    ):
        registry, consumption_result = run_parent_agent_consumption_cycle(
            tree=tree,
            registry=registry,
            parent_node_id=cleaned_parent_id,
            request_id=request_id,
            prepare_missing_child_packets=prepare_missing_child_packets,
            started_at=actual_started_at,
            completed_at=actual_completed_at,
        )

        if not consumption_result.ran:
            return registry, _blocked_result(
                tree=tree,
                parent_node_id=cleaned_parent_id,
                parent_node_label=consumption_result.parent_node_label,
                agent_id=consumption_result.agent_id,
                agent_status=consumption_result.status_after,
                agent_cycle_index=consumption_result.cycle_index,
                consumption_cycle_result=consumption_result,
                message="Cannot bridge parent packet: parent consumption cycle did not run.",
                warning_flags=list(consumption_result.warning_flags),
                blocking_flags=list(
                    consumption_result.blocking_flags
                    or ["parent_consumption_cycle_not_ready"]
                ),
            )

    registry, bridge_result = bridge_parent_state_to_workstream_packet(
        tree=tree,
        registry=registry,
        parent_node_id=cleaned_parent_id,
        attached_at=actual_completed_at,
    )

    if consumption_result is not None:
        bridge_result = replace(
            bridge_result,
            consumption_cycle_result=consumption_result,
            warning_flags=[
                *consumption_result.warning_flags,
                *bridge_result.warning_flags,
            ],
            blocking_flags=[
                *consumption_result.blocking_flags,
                *bridge_result.blocking_flags,
            ],
        )

    return registry, bridge_result


def format_parent_packet_bridge_result(
    result: ObjectiveAgentParentPacketBridgeResult,
) -> str:
    lines = [
        "PARENT / WORKSTREAM PACKET BRIDGE RESULT",
        "========================================",
        f"Version: {result.version}",
        f"Bridged: {result.bridged}",
        f"Parent node: {result.parent_node_label} [{result.parent_node_id}]",
        f"Agent: {result.agent_id}",
        f"Agent status: {result.agent_status}",
        f"Agent cycle index: {result.agent_cycle_index}",
        f"Parent consumption present: {result.parent_consumption_present}",
        f"Parent consumption status: {result.parent_consumption_status}",
        f"Packet built: {result.packet_built}",
        f"Packet attached: {result.packet_attached}",
        f"Packet id: {result.packet_id}",
        f"Packet artifact ref: {result.packet_artifact_ref}",
        f"Node metadata refreshed: {result.node_metadata_refreshed}",
        f"Registry valid: {result.registry_valid}",
        f"Registry state count: {result.registry_state_count}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.parent_ready_summary:
        lines.extend(["", "Parent-ready summary:", result.parent_ready_summary])

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()