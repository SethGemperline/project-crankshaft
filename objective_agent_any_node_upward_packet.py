from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_any_node_parent_consumption import (
    OBJECTIVE_AGENT_ANY_NODE_PARENT_CONSUMPTION_VERSION,
    ObjectiveAgentAnyNodeParentConsumptionReport,
    run_any_node_parent_consumption_cycle,
)
from objective_agent_node_family_resolver import (
    OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION,
    ObjectiveAgentNodeFamilyResolution,
    resolve_objective_agent_node_family,
)
from objective_agent_parent_packet_bridge import (
    OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION,
    ObjectiveAgentParentPacketBridgeResult,
    run_parent_workstream_packet_bridge,
    state_has_parent_consumption_ready_for_packet,
)
from objective_agent_parent_bridge import latest_child_agent_output_packet_from_node
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.19.4
# ANY-NODE UPWARD PACKET BRIDGE
# ============================================================
#
# What this module does:
# - Given any selected ObjectiveTree node, resolve its family role.
# - If the node has consumed immediate child packets, bridge its state upward
#   as a parent/workstream packet.
# - Optionally run any-node parent consumption first if the selected node has
#   ready child packets but has not consumed them yet.
#
# What this module does NOT do:
# - It does not run higher/root consumption.
# - It does not execute live providers/models.
# - It does not scrape grandchildren.
# - It does not gather raw descendant leaf task internals.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_ANY_NODE_UPWARD_PACKET_VERSION = (
    "v5_19_4_any_node_upward_packet_bridge"
)


@dataclass(frozen=True)
class ObjectiveAgentAnyNodeUpwardPacketReport:
    version: str
    bridged: bool

    tree_id: str
    selected_node_id: str
    selected_node_label: str

    family_resolved: bool = False
    selected_depth: int = 0
    role_labels: list[str] = field(default_factory=list)

    node_has_parent: bool = False
    node_has_children: bool = False
    node_can_packetize_upward: bool = False
    node_can_consume_child_packets: bool = False

    parent_consumption_ready_for_packet: bool = False
    any_node_consumption_ran: bool = False

    upward_packet_built: bool = False
    upward_packet_attached: bool = False
    upward_packet_id: str = ""
    upward_packet_summary: str = ""
    upward_packet_artifact_ref: str = ""
    upward_packet_visible_on_node: bool = False

    node_family_resolver_version: str = OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION
    any_node_parent_consumption_version: str = (
        OBJECTIVE_AGENT_ANY_NODE_PARENT_CONSUMPTION_VERSION
    )
    parent_packet_bridge_version: str = OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION

    family_resolution: Optional[ObjectiveAgentNodeFamilyResolution] = None
    any_node_consumption_report: Optional[ObjectiveAgentAnyNodeParentConsumptionReport] = None
    parent_packet_bridge_result: Optional[ObjectiveAgentParentPacketBridgeResult] = None

    registry_valid: bool = False
    registry_state_count: int = 0

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.family_resolution is not None:
            payload["family_resolution"] = self.family_resolution.to_dict()

        if self.any_node_consumption_report is not None:
            payload["any_node_consumption_report"] = (
                self.any_node_consumption_report.to_dict()
            )

        if self.parent_packet_bridge_result is not None:
            payload["parent_packet_bridge_result"] = (
                self.parent_packet_bridge_result.to_dict()
            )

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _blocked_report(
    *,
    tree: Any = None,
    selected_node_id: str = "",
    selected_node_label: str = "",
    family_resolution: Optional[ObjectiveAgentNodeFamilyResolution] = None,
    any_node_consumption_report: Optional[ObjectiveAgentAnyNodeParentConsumptionReport] = None,
    parent_packet_bridge_result: Optional[ObjectiveAgentParentPacketBridgeResult] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentAnyNodeUpwardPacketReport:
    role_labels: list[str] = []
    node_has_parent = False
    node_has_children = False
    node_can_packetize_upward = False
    node_can_consume_child_packets = False
    selected_depth = 0

    if family_resolution is not None:
        selected_depth = int(getattr(family_resolution, "selected_depth", 0) or 0)

        if family_resolution.role_profile is not None:
            profile = family_resolution.role_profile
            role_labels = list(profile.role_labels)
            node_has_parent = profile.has_parent
            node_has_children = profile.has_children
            node_can_packetize_upward = profile.can_packetize_upward
            node_can_consume_child_packets = profile.can_consume_child_packets

    return ObjectiveAgentAnyNodeUpwardPacketReport(
        version=OBJECTIVE_AGENT_ANY_NODE_UPWARD_PACKET_VERSION,
        bridged=False,
        tree_id=_tree_id(tree),
        selected_node_id=_clean_text(selected_node_id),
        selected_node_label=(
            _clean_text(selected_node_label)
            or _clean_text(getattr(family_resolution, "selected_node_label", ""))
            or _clean_text(getattr(parent_packet_bridge_result, "parent_node_label", ""))
        ),
        family_resolved=(
            bool(family_resolution.resolved)
            if family_resolution is not None
            else False
        ),
        selected_depth=selected_depth,
        role_labels=role_labels,
        node_has_parent=node_has_parent,
        node_has_children=node_has_children,
        node_can_packetize_upward=node_can_packetize_upward,
        node_can_consume_child_packets=node_can_consume_child_packets,
        any_node_consumption_ran=(
            bool(any_node_consumption_report.ran)
            if any_node_consumption_report is not None
            else False
        ),
        family_resolution=family_resolution,
        any_node_consumption_report=any_node_consumption_report,
        parent_packet_bridge_result=parent_packet_bridge_result,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def run_any_node_upward_packet_bridge(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    selected_node_id: str,
    run_consumption_if_missing: bool = False,
    prepare_missing_child_packets: bool = False,
    request_id: Optional[str] = None,
    request_note: str = "",
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentAnyNodeUpwardPacketReport]:
    """
    Bridge any selected node upward as a workstream packet.

    The selected node must have an immediate parent. If it already has a
    consumed parent-state, this function bridges it upward. If requested, it
    can first run any-node parent consumption.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_node_id = _clean_text(selected_node_id)

    family_resolution = resolve_objective_agent_node_family(
        tree=tree,
        selected_node_id=cleaned_node_id,
    )

    if not family_resolution.resolved:
        return registry, _blocked_report(
            tree=tree,
            selected_node_id=cleaned_node_id,
            family_resolution=family_resolution,
            message="Cannot bridge any-node upward packet: node family did not resolve.",
            warning_flags=list(family_resolution.warning_flags),
            blocking_flags=list(
                family_resolution.blocking_flags
                or ["node_family_not_resolved"]
            ),
        )

    profile = family_resolution.role_profile

    if profile is None:
        return registry, _blocked_report(
            tree=tree,
            selected_node_id=cleaned_node_id,
            selected_node_label=family_resolution.selected_node_label,
            family_resolution=family_resolution,
            message="Cannot bridge any-node upward packet: role profile missing.",
            blocking_flags=["missing_node_family_role_profile"],
        )

    if not profile.can_packetize_upward:
        return registry, _blocked_report(
            tree=tree,
            selected_node_id=cleaned_node_id,
            selected_node_label=family_resolution.selected_node_label,
            family_resolution=family_resolution,
            message="Cannot bridge any-node upward packet: selected node has no immediate parent.",
            blocking_flags=["selected_node_has_no_immediate_parent"],
        )

    state = get_objective_agent_state_for_node(
        registry,
        cleaned_node_id,
    )

    any_node_consumption_report: Optional[ObjectiveAgentAnyNodeParentConsumptionReport] = None

    if run_consumption_if_missing and not state_has_parent_consumption_ready_for_packet(
        state
    ):
        registry, any_node_consumption_report = run_any_node_parent_consumption_cycle(
            tree=tree,
            registry=registry,
            selected_node_id=cleaned_node_id,
            request_id=request_id,
            request_note=request_note,
            prepare_missing_child_packets=prepare_missing_child_packets,
            started_at=started_at,
            completed_at=completed_at,
        )

        if not any_node_consumption_report.ran:
            return registry, _blocked_report(
                tree=tree,
                selected_node_id=cleaned_node_id,
                selected_node_label=family_resolution.selected_node_label,
                family_resolution=family_resolution,
                any_node_consumption_report=any_node_consumption_report,
                message="Cannot bridge any-node upward packet: any-node parent consumption did not run.",
                warning_flags=[
                    *family_resolution.warning_flags,
                    *any_node_consumption_report.warning_flags,
                ],
                blocking_flags=list(
                    any_node_consumption_report.blocking_flags
                    or ["any_node_parent_consumption_not_ready"]
                ),
            )

    registry, bridge_result = run_parent_workstream_packet_bridge(
        tree=tree,
        registry=registry,
        parent_node_id=cleaned_node_id,
        run_consumption_if_missing=False,
        request_id=request_id,
        started_at=started_at,
        completed_at=completed_at,
    )

    if not bridge_result.bridged:
        return registry, _blocked_report(
            tree=tree,
            selected_node_id=cleaned_node_id,
            selected_node_label=family_resolution.selected_node_label,
            family_resolution=family_resolution,
            any_node_consumption_report=any_node_consumption_report,
            parent_packet_bridge_result=bridge_result,
            message="Cannot bridge any-node upward packet: parent/workstream packet bridge did not complete.",
            warning_flags=[
                *family_resolution.warning_flags,
                *bridge_result.warning_flags,
            ],
            blocking_flags=list(
                bridge_result.blocking_flags
                or ["parent_workstream_packet_bridge_not_complete"]
            ),
        )

    selected_node = tree.get_node(cleaned_node_id)
    latest_packet = latest_child_agent_output_packet_from_node(selected_node)

    upward_packet_visible = bool(
        latest_packet is not None
        and latest_packet.packet_id == bridge_result.packet_id
        and bridge_result.packet_id
    )

    registry_validation = validate_objective_agent_registry(registry)

    bridged = bool(
        family_resolution.resolved
        and profile.can_packetize_upward
        and bridge_result.bridged
        and upward_packet_visible
        and registry_validation.is_valid
    )

    return registry, ObjectiveAgentAnyNodeUpwardPacketReport(
        version=OBJECTIVE_AGENT_ANY_NODE_UPWARD_PACKET_VERSION,
        bridged=bridged,
        tree_id=_tree_id(tree),
        selected_node_id=cleaned_node_id,
        selected_node_label=family_resolution.selected_node_label,
        family_resolved=family_resolution.resolved,
        selected_depth=family_resolution.selected_depth,
        role_labels=list(profile.role_labels),
        node_has_parent=profile.has_parent,
        node_has_children=profile.has_children,
        node_can_packetize_upward=profile.can_packetize_upward,
        node_can_consume_child_packets=profile.can_consume_child_packets,
        parent_consumption_ready_for_packet=True,
        any_node_consumption_ran=(
            bool(any_node_consumption_report.ran)
            if any_node_consumption_report is not None
            else False
        ),
        upward_packet_built=bridge_result.packet_built,
        upward_packet_attached=bridge_result.packet_attached,
        upward_packet_id=bridge_result.packet_id,
        upward_packet_summary=bridge_result.parent_ready_summary,
        upward_packet_artifact_ref=bridge_result.packet_artifact_ref,
        upward_packet_visible_on_node=upward_packet_visible,
        family_resolution=family_resolution,
        any_node_consumption_report=any_node_consumption_report,
        parent_packet_bridge_result=bridge_result,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        message=(
            f"{family_resolution.selected_node_label} bridged upward as an any-node workstream packet."
            if bridged
            else f"{family_resolution.selected_node_label} any-node upward packet bridge did not complete."
        ),
        warning_flags=[
            *family_resolution.warning_flags,
            *bridge_result.warning_flags,
            *registry_validation.warning_flags,
        ],
        blocking_flags=[
            *bridge_result.blocking_flags,
            *registry_validation.blocking_flags,
        ],
    )


def format_any_node_upward_packet_report(
    report: ObjectiveAgentAnyNodeUpwardPacketReport,
) -> str:
    lines = [
        "ANY-NODE UPWARD PACKET BRIDGE REPORT",
        "====================================",
        f"Version: {report.version}",
        f"Bridged: {report.bridged}",
        f"Selected: {report.selected_node_label} [{report.selected_node_id}]",
        f"Family resolved: {report.family_resolved}",
        f"Selected depth: {report.selected_depth}",
        f"Node has parent: {report.node_has_parent}",
        f"Node has children: {report.node_has_children}",
        f"Can consume child packets: {report.node_can_consume_child_packets}",
        f"Can packetize upward: {report.node_can_packetize_upward}",
        f"Parent consumption ready for packet: {report.parent_consumption_ready_for_packet}",
        f"Any-node consumption ran: {report.any_node_consumption_ran}",
        f"Upward packet built: {report.upward_packet_built}",
        f"Upward packet attached: {report.upward_packet_attached}",
        f"Upward packet id: {report.upward_packet_id}",
        f"Upward packet artifact ref: {report.upward_packet_artifact_ref}",
        f"Upward packet visible on node: {report.upward_packet_visible_on_node}",
        f"Registry valid: {report.registry_valid}",
        f"Registry state count: {report.registry_state_count}",
    ]

    if report.role_labels:
        lines.extend(["", "Role labels:"])
        lines.extend(f"- {label}" for label in report.role_labels)

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.upward_packet_summary:
        lines.extend(["", "Upward packet summary:", report.upward_packet_summary])

    if report.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    return "\n".join(lines).strip()