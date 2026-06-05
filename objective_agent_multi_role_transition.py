from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY
from objective_agent_any_node_child_readiness import (
    OBJECTIVE_AGENT_ANY_NODE_CHILD_READINESS_VERSION,
    ObjectiveAgentAnyNodeChildReadinessReport,
    build_any_node_child_readiness_report,
)
from objective_agent_any_node_parent_consumption import (
    OBJECTIVE_AGENT_ANY_NODE_PARENT_CONSUMPTION_VERSION,
    ObjectiveAgentAnyNodeParentConsumptionReport,
    run_any_node_parent_consumption_cycle,
)
from objective_agent_any_node_upward_packet import (
    OBJECTIVE_AGENT_ANY_NODE_UPWARD_PACKET_VERSION,
    ObjectiveAgentAnyNodeUpwardPacketReport,
    run_any_node_upward_packet_bridge,
)
from objective_agent_multi_child_runner import (
    OBJECTIVE_AGENT_MULTI_CHILD_RUNNER_VERSION,
    ObjectiveAgentMultiChildPacketRunReport,
    run_trusted_packet_bridge_for_immediate_children,
)
from objective_agent_node_family_resolver import (
    OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_CHILD,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_INTERMEDIATE,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_WORKSTREAM,
    ObjectiveAgentNodeFamilyResolution,
    resolve_objective_agent_node_family,
)
from objective_agent_parent_bridge import latest_child_agent_output_packet_from_node
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.19.5
# MULTI-ROLE NODE TRANSITION VALIDATION
# ============================================================
#
# What this module does:
# - Validates that a selected intermediate node can act as:
#     1. parent relative to immediate children
#     2. child/workstream relative to its immediate parent
# - Runs the generic V5.19 sequence:
#     resolve family ->
#     prepare child packets ->
#     scan child readiness ->
#     consume child packets ->
#     bridge upward as a workstream packet.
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


OBJECTIVE_AGENT_MULTI_ROLE_TRANSITION_VERSION = (
    "v5_19_5_multi_role_node_transition_validation"
)


@dataclass(frozen=True)
class ObjectiveAgentMultiRoleTransitionReport:
    version: str
    passed: bool

    tree_id: str
    selected_node_id: str
    selected_node_label: str

    selected_depth: int = 0
    immediate_parent_node_id: str = ""
    immediate_child_count: int = 0
    sibling_count: int = 0

    role_labels: list[str] = field(default_factory=list)

    resolved_as_parent: bool = False
    resolved_as_child: bool = False
    resolved_as_intermediate: bool = False
    resolved_as_workstream: bool = False

    can_consume_child_packets: bool = False
    can_packetize_upward: bool = False

    child_packets_prepared: bool = False
    trusted_child_packet_count: int = 0

    any_node_readiness_built: bool = False
    any_node_parent_consumption_ready: bool = False

    any_node_parent_consumption_ran: bool = False
    consumed_child_packet_count: int = 0
    parent_artifact_ref: str = ""
    parent_packet_ready_summary: str = ""

    upward_packet_bridged: bool = False
    upward_packet_id: str = ""
    upward_packet_summary: str = ""
    upward_packet_visible_on_node: bool = False

    node_metadata_refreshed: bool = False

    node_family_resolver_version: str = OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION
    multi_child_runner_version: str = OBJECTIVE_AGENT_MULTI_CHILD_RUNNER_VERSION
    any_node_child_readiness_version: str = OBJECTIVE_AGENT_ANY_NODE_CHILD_READINESS_VERSION
    any_node_parent_consumption_version: str = (
        OBJECTIVE_AGENT_ANY_NODE_PARENT_CONSUMPTION_VERSION
    )
    any_node_upward_packet_version: str = OBJECTIVE_AGENT_ANY_NODE_UPWARD_PACKET_VERSION

    family_resolution: Optional[ObjectiveAgentNodeFamilyResolution] = None
    multi_child_report: Optional[ObjectiveAgentMultiChildPacketRunReport] = None
    any_node_readiness_report: Optional[ObjectiveAgentAnyNodeChildReadinessReport] = None
    any_node_parent_consumption_report: Optional[
        ObjectiveAgentAnyNodeParentConsumptionReport
    ] = None
    any_node_upward_packet_report: Optional[ObjectiveAgentAnyNodeUpwardPacketReport] = None

    registry_valid: bool = False
    registry_state_count: int = 0

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.family_resolution is not None:
            payload["family_resolution"] = self.family_resolution.to_dict()

        if self.multi_child_report is not None:
            payload["multi_child_report"] = self.multi_child_report.to_dict()

        if self.any_node_readiness_report is not None:
            payload["any_node_readiness_report"] = (
                self.any_node_readiness_report.to_dict()
            )

        if self.any_node_parent_consumption_report is not None:
            payload["any_node_parent_consumption_report"] = (
                self.any_node_parent_consumption_report.to_dict()
            )

        if self.any_node_upward_packet_report is not None:
            payload["any_node_upward_packet_report"] = (
                self.any_node_upward_packet_report.to_dict()
            )

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _find_node_by_label(tree: Any, label: str) -> Any:
    for node in tree.nodes_by_id.values():
        if _clean_text(getattr(node, "label", "")) == label:
            return node

    raise ValueError(f"missing_node_label:{label}")


def _blocked_report(
    *,
    tree: Any = None,
    selected_node_id: str = "",
    selected_node_label: str = "",
    family_resolution: Optional[ObjectiveAgentNodeFamilyResolution] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentMultiRoleTransitionReport:
    role_labels: list[str] = []
    selected_depth = 0
    immediate_parent_node_id = ""
    immediate_child_count = 0
    sibling_count = 0
    can_consume_child_packets = False
    can_packetize_upward = False

    if family_resolution is not None:
        selected_depth = family_resolution.selected_depth
        immediate_parent_node_id = family_resolution.immediate_parent_node_id
        immediate_child_count = family_resolution.immediate_child_count
        sibling_count = family_resolution.sibling_count

        if family_resolution.role_profile is not None:
            role_labels = list(family_resolution.role_profile.role_labels)
            can_consume_child_packets = (
                family_resolution.role_profile.can_consume_child_packets
            )
            can_packetize_upward = family_resolution.role_profile.can_packetize_upward

    return ObjectiveAgentMultiRoleTransitionReport(
        version=OBJECTIVE_AGENT_MULTI_ROLE_TRANSITION_VERSION,
        passed=False,
        tree_id=_tree_id(tree),
        selected_node_id=_clean_text(selected_node_id),
        selected_node_label=(
            _clean_text(selected_node_label)
            or _clean_text(getattr(family_resolution, "selected_node_label", ""))
        ),
        selected_depth=selected_depth,
        immediate_parent_node_id=immediate_parent_node_id,
        immediate_child_count=immediate_child_count,
        sibling_count=sibling_count,
        role_labels=role_labels,
        resolved_as_parent=OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT in role_labels,
        resolved_as_child=OBJECTIVE_AGENT_NODE_FAMILY_ROLE_CHILD in role_labels,
        resolved_as_intermediate=(
            OBJECTIVE_AGENT_NODE_FAMILY_ROLE_INTERMEDIATE in role_labels
        ),
        resolved_as_workstream=(
            OBJECTIVE_AGENT_NODE_FAMILY_ROLE_WORKSTREAM in role_labels
        ),
        can_consume_child_packets=can_consume_child_packets,
        can_packetize_upward=can_packetize_upward,
        family_resolution=family_resolution,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def run_multi_role_node_transition_validation(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    selected_node_id: str,
    request_id_prefix: str = "v5_19_5_multi_role",
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentMultiRoleTransitionReport]:
    """
    Validate that a selected node can transition through parent and child/workstream roles.

    This is the generic proof for intermediate nodes:
    parent-to-children first, then child/workstream-upward.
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
            message="Cannot run multi-role transition: node family did not resolve.",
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
            message="Cannot run multi-role transition: role profile missing.",
            blocking_flags=["missing_node_family_role_profile"],
        )

    role_labels = list(profile.role_labels)

    required_roles = {
        OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT,
        OBJECTIVE_AGENT_NODE_FAMILY_ROLE_CHILD,
        OBJECTIVE_AGENT_NODE_FAMILY_ROLE_INTERMEDIATE,
        OBJECTIVE_AGENT_NODE_FAMILY_ROLE_WORKSTREAM,
    }

    missing_roles = sorted(required_roles - set(role_labels))

    if missing_roles:
        return registry, _blocked_report(
            tree=tree,
            selected_node_id=cleaned_node_id,
            selected_node_label=family_resolution.selected_node_label,
            family_resolution=family_resolution,
            message="Cannot run multi-role transition: selected node is not an intermediate parent/child workstream node.",
            blocking_flags=[
                f"missing_required_role:{role_label}"
                for role_label in missing_roles
            ],
        )

    if not profile.can_consume_child_packets:
        return registry, _blocked_report(
            tree=tree,
            selected_node_id=cleaned_node_id,
            selected_node_label=family_resolution.selected_node_label,
            family_resolution=family_resolution,
            message="Cannot run multi-role transition: selected node cannot consume child packets.",
            blocking_flags=["selected_node_cannot_consume_child_packets"],
        )

    if not profile.can_packetize_upward:
        return registry, _blocked_report(
            tree=tree,
            selected_node_id=cleaned_node_id,
            selected_node_label=family_resolution.selected_node_label,
            family_resolution=family_resolution,
            message="Cannot run multi-role transition: selected node cannot packetize upward.",
            blocking_flags=["selected_node_cannot_packetize_upward"],
        )

    warnings: list[str] = list(family_resolution.warning_flags)
    blockers: list[str] = []

    registry, multi_child_report = run_trusted_packet_bridge_for_immediate_children(
        tree=tree,
        registry=registry,
        parent_node_id=cleaned_node_id,
        request_id_prefix=f"{request_id_prefix}_children",
        started_at=started_at,
        completed_at=completed_at,
    )

    warnings.extend(multi_child_report.warning_flags)
    blockers.extend(multi_child_report.blocking_flags)

    any_node_readiness_report = build_any_node_child_readiness_report(
        tree=tree,
        registry=registry,
        selected_node_id=cleaned_node_id,
        built_at=started_at,
    )

    warnings.extend(any_node_readiness_report.warning_flags)
    blockers.extend(any_node_readiness_report.blocking_flags)

    registry, any_node_parent_consumption_report = run_any_node_parent_consumption_cycle(
        tree=tree,
        registry=registry,
        selected_node_id=cleaned_node_id,
        request_id=f"{request_id_prefix}_parent_consumption",
        started_at=started_at,
        completed_at=completed_at,
    )

    warnings.extend(any_node_parent_consumption_report.warning_flags)
    blockers.extend(any_node_parent_consumption_report.blocking_flags)

    registry, any_node_upward_packet_report = run_any_node_upward_packet_bridge(
        tree=tree,
        registry=registry,
        selected_node_id=cleaned_node_id,
        request_id=f"{request_id_prefix}_upward_packet",
        started_at=started_at,
        completed_at=completed_at,
    )

    warnings.extend(any_node_upward_packet_report.warning_flags)
    blockers.extend(any_node_upward_packet_report.blocking_flags)

    selected_node = tree.get_node(cleaned_node_id)
    latest_packet = latest_child_agent_output_packet_from_node(selected_node)

    upward_packet_visible = bool(
        latest_packet is not None
        and latest_packet.packet_id == any_node_upward_packet_report.upward_packet_id
        and any_node_upward_packet_report.upward_packet_id
    )

    registry_validation = validate_objective_agent_registry(registry)
    warnings.extend(registry_validation.warning_flags)
    blockers.extend(registry_validation.blocking_flags)

    metadata = getattr(selected_node, "metadata", {}) or {}
    node_payload = metadata.get(OBJECTIVE_AGENT_METADATA_KEY, {})

    if isinstance(node_payload, dict):
        node_payload["multi_role_transition_version"] = (
            OBJECTIVE_AGENT_MULTI_ROLE_TRANSITION_VERSION
        )
        node_payload["multi_role_transition_validated"] = True
        node_payload["multi_role_resolved_as_parent"] = True
        node_payload["multi_role_resolved_as_child"] = True
        node_payload["multi_role_resolved_as_intermediate"] = True
        node_payload["multi_role_resolved_as_workstream"] = True
        node_payload["multi_role_child_packets_prepared"] = multi_child_report.ran
        node_payload["multi_role_parent_consumption_ran"] = (
            any_node_parent_consumption_report.ran
        )
        node_payload["multi_role_upward_packet_bridged"] = (
            any_node_upward_packet_report.bridged
        )
        node_payload["multi_role_upward_packet_id"] = (
            any_node_upward_packet_report.upward_packet_id
        )
        metadata[OBJECTIVE_AGENT_METADATA_KEY] = node_payload
        selected_node.metadata = metadata

    node_payload = getattr(selected_node, "metadata", {}).get(
        OBJECTIVE_AGENT_METADATA_KEY,
        {},
    )

    node_metadata_refreshed = (
        isinstance(node_payload, dict)
        and node_payload.get("multi_role_transition_version")
        == OBJECTIVE_AGENT_MULTI_ROLE_TRANSITION_VERSION
        and node_payload.get("multi_role_transition_validated") is True
        and node_payload.get("multi_role_upward_packet_bridged") is True
    )

    passed = (
        family_resolution.resolved
        and OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT in role_labels
        and OBJECTIVE_AGENT_NODE_FAMILY_ROLE_CHILD in role_labels
        and OBJECTIVE_AGENT_NODE_FAMILY_ROLE_INTERMEDIATE in role_labels
        and OBJECTIVE_AGENT_NODE_FAMILY_ROLE_WORKSTREAM in role_labels
        and multi_child_report.ran
        and any_node_readiness_report.any_node_parent_consumption_ready
        and any_node_parent_consumption_report.ran
        and any_node_upward_packet_report.bridged
        and upward_packet_visible
        and node_metadata_refreshed
        and registry_validation.is_valid
        and not blockers
    )

    return (
        registry,
        ObjectiveAgentMultiRoleTransitionReport(
            version=OBJECTIVE_AGENT_MULTI_ROLE_TRANSITION_VERSION,
            passed=passed,
            tree_id=_tree_id(tree),
            selected_node_id=cleaned_node_id,
            selected_node_label=family_resolution.selected_node_label,
            selected_depth=family_resolution.selected_depth,
            immediate_parent_node_id=family_resolution.immediate_parent_node_id,
            immediate_child_count=family_resolution.immediate_child_count,
            sibling_count=family_resolution.sibling_count,
            role_labels=role_labels,
            resolved_as_parent=OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT in role_labels,
            resolved_as_child=OBJECTIVE_AGENT_NODE_FAMILY_ROLE_CHILD in role_labels,
            resolved_as_intermediate=(
                OBJECTIVE_AGENT_NODE_FAMILY_ROLE_INTERMEDIATE in role_labels
            ),
            resolved_as_workstream=(
                OBJECTIVE_AGENT_NODE_FAMILY_ROLE_WORKSTREAM in role_labels
            ),
            can_consume_child_packets=profile.can_consume_child_packets,
            can_packetize_upward=profile.can_packetize_upward,
            child_packets_prepared=multi_child_report.ran,
            trusted_child_packet_count=multi_child_report.trusted_child_count,
            any_node_readiness_built=any_node_readiness_report.built,
            any_node_parent_consumption_ready=(
                any_node_readiness_report.any_node_parent_consumption_ready
            ),
            any_node_parent_consumption_ran=(
                any_node_parent_consumption_report.ran
            ),
            consumed_child_packet_count=(
                any_node_parent_consumption_report.consumed_child_packet_count
            ),
            parent_artifact_ref=(
                any_node_parent_consumption_report.latest_parent_artifact_ref
            ),
            parent_packet_ready_summary=(
                any_node_parent_consumption_report.parent_packet_ready_summary
            ),
            upward_packet_bridged=any_node_upward_packet_report.bridged,
            upward_packet_id=any_node_upward_packet_report.upward_packet_id,
            upward_packet_summary=any_node_upward_packet_report.upward_packet_summary,
            upward_packet_visible_on_node=upward_packet_visible,
            node_metadata_refreshed=node_metadata_refreshed,
            family_resolution=family_resolution,
            multi_child_report=multi_child_report,
            any_node_readiness_report=any_node_readiness_report,
            any_node_parent_consumption_report=any_node_parent_consumption_report,
            any_node_upward_packet_report=any_node_upward_packet_report,
            registry_valid=registry_validation.is_valid,
            registry_state_count=len(registry.states_by_node_id),
            message=(
                f"{family_resolution.selected_node_label} multi-role transition validation passed."
                if passed
                else f"{family_resolution.selected_node_label} multi-role transition validation failed."
            ),
            warning_flags=warnings,
            blocking_flags=blockers,
        ),
    )


def run_multi_role_node_transition_validation_by_label(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    selected_node_label: str,
    request_id_prefix: str = "v5_19_5_multi_role",
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentMultiRoleTransitionReport]:
    if registry is None:
        registry = make_objective_agent_registry()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, _blocked_report(
            tree=tree,
            selected_node_label=selected_node_label,
            message="Cannot run multi-role transition: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    try:
        selected_node = _find_node_by_label(tree, selected_node_label)
    except ValueError:
        return registry, _blocked_report(
            tree=tree,
            selected_node_label=selected_node_label,
            message="Cannot run multi-role transition: selected node label missing.",
            blocking_flags=["selected_node_label_missing"],
        )

    return run_multi_role_node_transition_validation(
        tree=tree,
        registry=registry,
        selected_node_id=selected_node.objective_node_id,
        request_id_prefix=request_id_prefix,
        started_at=started_at,
        completed_at=completed_at,
    )


def format_multi_role_transition_report(
    report: ObjectiveAgentMultiRoleTransitionReport,
) -> str:
    lines = [
        "MULTI-ROLE NODE TRANSITION REPORT",
        "=================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Selected: {report.selected_node_label} [{report.selected_node_id}]",
        f"Depth: {report.selected_depth}",
        f"Immediate parent: {report.immediate_parent_node_id}",
        f"Immediate children: {report.immediate_child_count}",
        f"Siblings: {report.sibling_count}",
        f"Resolved as parent: {report.resolved_as_parent}",
        f"Resolved as child: {report.resolved_as_child}",
        f"Resolved as intermediate: {report.resolved_as_intermediate}",
        f"Resolved as workstream: {report.resolved_as_workstream}",
        f"Can consume child packets: {report.can_consume_child_packets}",
        f"Can packetize upward: {report.can_packetize_upward}",
        f"Child packets prepared: {report.child_packets_prepared}",
        f"Trusted child packets: {report.trusted_child_packet_count}",
        f"Any-node readiness built: {report.any_node_readiness_built}",
        f"Parent consumption ready: {report.any_node_parent_consumption_ready}",
        f"Parent consumption ran: {report.any_node_parent_consumption_ran}",
        f"Consumed child packets: {report.consumed_child_packet_count}",
        f"Parent artifact ref: {report.parent_artifact_ref}",
        f"Upward packet bridged: {report.upward_packet_bridged}",
        f"Upward packet id: {report.upward_packet_id}",
        f"Upward packet visible on node: {report.upward_packet_visible_on_node}",
        f"Node metadata refreshed: {report.node_metadata_refreshed}",
        f"Registry valid: {report.registry_valid}",
        f"Registry state count: {report.registry_state_count}",
    ]

    if report.role_labels:
        lines.extend(["", "Role labels:"])
        lines.extend(f"- {label}" for label in report.role_labels)

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.parent_packet_ready_summary:
        lines.extend(
            [
                "",
                "Parent packet-ready summary:",
                report.parent_packet_ready_summary,
            ]
        )

    if report.upward_packet_summary:
        lines.extend(["", "Upward packet summary:", report.upward_packet_summary])

    if report.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    return "\n".join(lines).strip()