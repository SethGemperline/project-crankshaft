from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_child_readiness import (
    OBJECTIVE_AGENT_CHILD_READINESS_VERSION,
    ObjectiveAgentImmediateChildReadinessReport,
    build_immediate_child_packet_readiness_report,
)
from objective_agent_node_family_resolver import (
    OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION,
    ObjectiveAgentNodeFamilyResolution,
    resolve_objective_agent_node_family,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.19.2
# ANY-NODE CHILD READINESS SCANNER
# ============================================================
#
# What this module does:
# - Given any selected ObjectiveTree node, resolve its local family role.
# - If the node has immediate children, scan immediate child packet readiness.
# - Return a generic any-node readiness report for later any-node parent
#   consumption behavior.
#
# What this module does NOT do:
# - It does not create child packets.
# - It does not run child agents.
# - It does not run parent consumption.
# - It does not build upward packets.
# - It does not execute providers/models.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_ANY_NODE_CHILD_READINESS_VERSION = (
    "v5_19_2_any_node_child_readiness_scanner"
)


@dataclass(frozen=True)
class ObjectiveAgentAnyNodeChildReadinessReport:
    version: str
    built: bool

    tree_id: str
    selected_node_id: str
    selected_node_label: str

    family_resolved: bool = False
    node_has_children: bool = False
    node_can_consume_child_packets: bool = False
    node_can_packetize_upward: bool = False

    selected_depth: int = 0
    immediate_child_count: int = 0
    ready_child_count: int = 0
    missing_child_count: int = 0
    blocked_child_count: int = 0
    unknown_child_count: int = 0

    all_children_ready: bool = False
    any_node_parent_consumption_ready: bool = False

    ready_child_node_ids: list[str] = field(default_factory=list)
    missing_child_node_ids: list[str] = field(default_factory=list)
    blocked_child_node_ids: list[str] = field(default_factory=list)
    unknown_child_node_ids: list[str] = field(default_factory=list)

    role_labels: list[str] = field(default_factory=list)

    child_readiness_version: str = OBJECTIVE_AGENT_CHILD_READINESS_VERSION
    node_family_resolver_version: str = OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION

    family_resolution: Optional[ObjectiveAgentNodeFamilyResolution] = None
    child_readiness_report: Optional[ObjectiveAgentImmediateChildReadinessReport] = None

    registry_valid: bool = False
    registry_state_count: int = 0

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.family_resolution is not None:
            payload["family_resolution"] = self.family_resolution.to_dict()

        if self.child_readiness_report is not None:
            payload["child_readiness_report"] = self.child_readiness_report.to_dict()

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
    child_readiness_report: Optional[ObjectiveAgentImmediateChildReadinessReport] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentAnyNodeChildReadinessReport:
    role_labels: list[str] = []

    if (
        family_resolution is not None
        and family_resolution.role_profile is not None
    ):
        role_labels = list(family_resolution.role_profile.role_labels)

    return ObjectiveAgentAnyNodeChildReadinessReport(
        version=OBJECTIVE_AGENT_ANY_NODE_CHILD_READINESS_VERSION,
        built=False,
        tree_id=_tree_id(tree),
        selected_node_id=_clean_text(selected_node_id),
        selected_node_label=(
            _clean_text(selected_node_label)
            or _clean_text(getattr(family_resolution, "selected_node_label", ""))
        ),
        family_resolved=(
            bool(family_resolution.resolved)
            if family_resolution is not None
            else False
        ),
        node_has_children=(
            bool(family_resolution.immediate_child_count)
            if family_resolution is not None
            else False
        ),
        selected_depth=(
            int(getattr(family_resolution, "selected_depth", 0) or 0)
            if family_resolution is not None
            else 0
        ),
        immediate_child_count=(
            int(getattr(family_resolution, "immediate_child_count", 0) or 0)
            if family_resolution is not None
            else 0
        ),
        role_labels=role_labels,
        family_resolution=family_resolution,
        child_readiness_report=child_readiness_report,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def build_any_node_child_readiness_report(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    selected_node_id: str,
    built_at: Optional[str] = None,
) -> ObjectiveAgentAnyNodeChildReadinessReport:
    """
    Build generic child readiness for any selected node.

    This is read/scan only. It does not create packets or run agents.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_node_id = _clean_text(selected_node_id)

    family_resolution = resolve_objective_agent_node_family(
        tree=tree,
        selected_node_id=cleaned_node_id,
    )

    if not family_resolution.resolved:
        return _blocked_report(
            tree=tree,
            selected_node_id=cleaned_node_id,
            family_resolution=family_resolution,
            message="Cannot build any-node child readiness: node family did not resolve.",
            warning_flags=list(family_resolution.warning_flags),
            blocking_flags=list(
                family_resolution.blocking_flags
                or ["node_family_not_resolved"]
            ),
        )

    profile = family_resolution.role_profile

    if profile is None:
        return _blocked_report(
            tree=tree,
            selected_node_id=cleaned_node_id,
            selected_node_label=family_resolution.selected_node_label,
            family_resolution=family_resolution,
            message="Cannot build any-node child readiness: role profile missing.",
            warning_flags=list(family_resolution.warning_flags),
            blocking_flags=["missing_node_family_role_profile"],
        )

    if not profile.has_children:
        return _blocked_report(
            tree=tree,
            selected_node_id=cleaned_node_id,
            selected_node_label=family_resolution.selected_node_label,
            family_resolution=family_resolution,
            message="Cannot build any-node child readiness: selected node has no immediate children.",
            warning_flags=list(family_resolution.warning_flags),
            blocking_flags=["selected_node_has_no_immediate_children"],
        )

    child_readiness_report = build_immediate_child_packet_readiness_report(
        tree=tree,
        registry=registry,
        parent_node_id=cleaned_node_id,
        built_at=built_at,
    )

    registry_validation = validate_objective_agent_registry(registry)

    warning_flags = [
        *family_resolution.warning_flags,
        *child_readiness_report.warning_flags,
        *registry_validation.warning_flags,
    ]

    blocking_flags = [
        *child_readiness_report.blocking_flags,
        *registry_validation.blocking_flags,
    ]

    any_node_parent_consumption_ready = bool(
        family_resolution.resolved
        and profile.can_consume_child_packets
        and child_readiness_report.parent_consumption_ready
        and registry_validation.is_valid
        and not blocking_flags
    )

    built = bool(
        family_resolution.resolved
        and child_readiness_report.built
        and registry_validation.is_valid
    )

    return ObjectiveAgentAnyNodeChildReadinessReport(
        version=OBJECTIVE_AGENT_ANY_NODE_CHILD_READINESS_VERSION,
        built=built,
        tree_id=family_resolution.tree_id,
        selected_node_id=cleaned_node_id,
        selected_node_label=family_resolution.selected_node_label,
        family_resolved=family_resolution.resolved,
        node_has_children=profile.has_children,
        node_can_consume_child_packets=profile.can_consume_child_packets,
        node_can_packetize_upward=profile.can_packetize_upward,
        selected_depth=family_resolution.selected_depth,
        immediate_child_count=family_resolution.immediate_child_count,
        ready_child_count=child_readiness_report.ready_child_count,
        missing_child_count=child_readiness_report.missing_child_count,
        blocked_child_count=child_readiness_report.blocked_child_count,
        unknown_child_count=child_readiness_report.unknown_child_count,
        all_children_ready=child_readiness_report.all_children_ready,
        any_node_parent_consumption_ready=any_node_parent_consumption_ready,
        ready_child_node_ids=list(child_readiness_report.ready_child_node_ids),
        missing_child_node_ids=list(child_readiness_report.missing_child_node_ids),
        blocked_child_node_ids=list(child_readiness_report.blocked_child_node_ids),
        unknown_child_node_ids=list(child_readiness_report.unknown_child_node_ids),
        role_labels=list(profile.role_labels),
        family_resolution=family_resolution,
        child_readiness_report=child_readiness_report,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        message=(
            f"{family_resolution.selected_node_label} any-node child readiness is ready for parent consumption."
            if any_node_parent_consumption_ready
            else f"{family_resolution.selected_node_label} any-node child readiness is not ready for parent consumption."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_any_node_child_readiness_report(
    report: ObjectiveAgentAnyNodeChildReadinessReport,
) -> str:
    lines = [
        "ANY-NODE CHILD READINESS REPORT",
        "===============================",
        f"Version: {report.version}",
        f"Built: {report.built}",
        f"Selected: {report.selected_node_label} [{report.selected_node_id}]",
        f"Family resolved: {report.family_resolved}",
        f"Selected depth: {report.selected_depth}",
        f"Node has children: {report.node_has_children}",
        f"Can consume child packets: {report.node_can_consume_child_packets}",
        f"Can packetize upward: {report.node_can_packetize_upward}",
        f"Immediate children: {report.immediate_child_count}",
        f"Ready children: {report.ready_child_count}",
        f"Missing children: {report.missing_child_count}",
        f"Blocked children: {report.blocked_child_count}",
        f"Unknown children: {report.unknown_child_count}",
        f"All children ready: {report.all_children_ready}",
        f"Any-node parent consumption ready: {report.any_node_parent_consumption_ready}",
        f"Registry valid: {report.registry_valid}",
        f"Registry state count: {report.registry_state_count}",
    ]

    if report.role_labels:
        lines.extend(["", "Role labels:"])
        lines.extend(f"- {label}" for label in report.role_labels)

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.child_readiness_report is not None:
        lines.extend(
            [
                "",
                "Child readiness summary:",
                report.child_readiness_report.parent_consumption_summary,
            ]
        )

    if report.ready_child_node_ids:
        lines.extend(["", "Ready child node ids:"])
        lines.extend(f"- {node_id}" for node_id in report.ready_child_node_ids)

    if report.missing_child_node_ids:
        lines.extend(["", "Missing child node ids:"])
        lines.extend(f"- {node_id}" for node_id in report.missing_child_node_ids)

    if report.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    return "\n".join(lines).strip()