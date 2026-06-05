from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY
from objective_agent_any_node_child_readiness import (
    OBJECTIVE_AGENT_ANY_NODE_CHILD_READINESS_VERSION,
)
from objective_agent_any_node_parent_consumption import (
    OBJECTIVE_AGENT_ANY_NODE_PARENT_CONSUMPTION_VERSION,
)
from objective_agent_any_node_upward_packet import (
    OBJECTIVE_AGENT_ANY_NODE_UPWARD_PACKET_VERSION,
)
from objective_agent_multi_role_transition import (
    OBJECTIVE_AGENT_MULTI_ROLE_TRANSITION_VERSION,
    ObjectiveAgentMultiRoleTransitionReport,
    run_multi_role_node_transition_validation_by_label,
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
# PROJECT CRANKSHAFT V5.19.6
# GENERIC HIERARCHY BEHAVIOR FREEZE
# ============================================================
#
# What this module does:
# - Freeze-validates the V5.19 generic hierarchy behavior layer.
# - Proves that node-family role resolution, any-node child readiness,
#   any-node parent consumption, any-node upward packet bridging, and
#   multi-role transition validation are all present and coherent.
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


OBJECTIVE_AGENT_V5_19_FREEZE_VERSION = (
    "v5_19_6_generic_hierarchy_behavior_freeze"
)


@dataclass(frozen=True)
class ObjectiveAgentV519ModuleRecord:
    slice_label: str
    module_name: str
    version: str
    purpose: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV519FreezeReport:
    version: str
    passed: bool

    tree_id: str
    selected_node_id: str
    selected_node_label: str

    node_family_resolver_present: bool = False
    any_node_child_readiness_present: bool = False
    any_node_parent_consumption_present: bool = False
    any_node_upward_packet_present: bool = False
    multi_role_transition_present: bool = False

    family_resolved: bool = False
    selected_depth: int = 0
    immediate_parent_node_id: str = ""
    immediate_child_count: int = 0
    sibling_count: int = 0

    resolved_as_parent: bool = False
    resolved_as_child: bool = False
    resolved_as_intermediate: bool = False
    resolved_as_workstream: bool = False

    can_consume_child_packets: bool = False
    can_packetize_upward: bool = False
    can_receive_downhill_questions: bool = False
    can_send_downhill_questions: bool = False

    multi_role_transition_passed: bool = False
    child_packets_prepared: bool = False
    trusted_child_packet_count: int = 0
    parent_consumption_ran: bool = False
    consumed_child_packet_count: int = 0
    upward_packet_bridged: bool = False
    upward_packet_id: str = ""
    upward_packet_visible_on_node: bool = False

    node_metadata_refreshed: bool = False

    registry_valid: bool = False
    registry_state_count: int = 0

    module_count: int = 0
    module_inventory: list[ObjectiveAgentV519ModuleRecord] = field(default_factory=list)

    family_resolution: Optional[ObjectiveAgentNodeFamilyResolution] = None
    multi_role_transition_report: Optional[ObjectiveAgentMultiRoleTransitionReport] = None

    boundary_summary: list[str] = field(default_factory=list)

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.family_resolution is not None:
            payload["family_resolution"] = self.family_resolution.to_dict()

        if self.multi_role_transition_report is not None:
            payload["multi_role_transition_report"] = (
                self.multi_role_transition_report.to_dict()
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


def build_objective_agent_v5_19_module_inventory() -> list[ObjectiveAgentV519ModuleRecord]:
    return [
        ObjectiveAgentV519ModuleRecord(
            slice_label="V5.19.1",
            module_name="objective_agent_node_family_resolver.py",
            version=OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION,
            purpose="Resolve any selected node's parent, children, siblings, depth, and role profile.",
        ),
        ObjectiveAgentV519ModuleRecord(
            slice_label="V5.19.2",
            module_name="objective_agent_any_node_child_readiness.py",
            version=OBJECTIVE_AGENT_ANY_NODE_CHILD_READINESS_VERSION,
            purpose="Scan immediate child packet readiness through generic node-family resolution.",
        ),
        ObjectiveAgentV519ModuleRecord(
            slice_label="V5.19.3",
            module_name="objective_agent_any_node_parent_consumption.py",
            version=OBJECTIVE_AGENT_ANY_NODE_PARENT_CONSUMPTION_VERSION,
            purpose="Run parent consumption for any selected node with ready immediate child packets.",
        ),
        ObjectiveAgentV519ModuleRecord(
            slice_label="V5.19.4",
            module_name="objective_agent_any_node_upward_packet.py",
            version=OBJECTIVE_AGENT_ANY_NODE_UPWARD_PACKET_VERSION,
            purpose="Bridge any consumed intermediate node upward as a workstream packet.",
        ),
        ObjectiveAgentV519ModuleRecord(
            slice_label="V5.19.5",
            module_name="objective_agent_multi_role_transition.py",
            version=OBJECTIVE_AGENT_MULTI_ROLE_TRANSITION_VERSION,
            purpose="Validate one node transitioning through parent and child/workstream roles.",
        ),
    ]


def objective_agent_v5_19_boundary_summary() -> list[str]:
    return [
        "V5.19 generalizes V5.18 local-family behavior to any eligible node.",
        "A node's role is relational, not permanent.",
        "A node can be parent relative to its immediate children.",
        "A node can be child/workstream relative to its immediate parent.",
        "Intermediate nodes can consume child packets and packetize upward.",
        "Generic hierarchy behavior uses immediate family only.",
        "Generic hierarchy behavior does not scrape grandchildren.",
        "Generic hierarchy behavior does not gather raw descendant leaf task internals.",
        "No higher/root consumption is performed in V5.19.",
        "No live AI/provider call is required by the V5.19 freeze path.",
        "No network call is required by the V5.19 freeze path.",
        "No RuntimeTask creation is performed.",
        "No RuntimeTopology mutation is performed.",
        "No ObjectiveTree structural mutation is performed.",
        "No UI changes are required.",
        "No Artificial Judgment routing/control is performed.",
    ]


def run_objective_agent_v5_19_freeze_validation(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry] = None,
    selected_node_label: str = "Character System",
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentV519FreezeReport]:
    inventory = build_objective_agent_v5_19_module_inventory()

    if registry is None:
        registry = make_objective_agent_registry()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return (
            registry,
            ObjectiveAgentV519FreezeReport(
                version=OBJECTIVE_AGENT_V5_19_FREEZE_VERSION,
                passed=False,
                tree_id="",
                selected_node_id="",
                selected_node_label=selected_node_label,
                module_count=len(inventory),
                module_inventory=inventory,
                boundary_summary=objective_agent_v5_19_boundary_summary(),
                message="V5.19 freeze validation blocked: ObjectiveTree is missing.",
                blocking_flags=["missing_objective_tree"],
            ),
        )

    try:
        selected_node = _find_node_by_label(tree, selected_node_label)
    except ValueError:
        return (
            registry,
            ObjectiveAgentV519FreezeReport(
                version=OBJECTIVE_AGENT_V5_19_FREEZE_VERSION,
                passed=False,
                tree_id=_tree_id(tree),
                selected_node_id="",
                selected_node_label=selected_node_label,
                module_count=len(inventory),
                module_inventory=inventory,
                boundary_summary=objective_agent_v5_19_boundary_summary(),
                message="V5.19 freeze validation blocked: selected node missing.",
                blocking_flags=["selected_node_missing"],
            ),
        )

    selected_node_id = selected_node.objective_node_id
    warnings: list[str] = []
    blockers: list[str] = []

    family_resolution = resolve_objective_agent_node_family(
        tree=tree,
        selected_node_id=selected_node_id,
    )

    warnings.extend(family_resolution.warning_flags)
    blockers.extend(family_resolution.blocking_flags)

    registry, multi_role_report = run_multi_role_node_transition_validation_by_label(
        tree=tree,
        registry=registry,
        selected_node_label=selected_node_label,
        request_id_prefix="v5_19_6_freeze",
        started_at="2026-06-05T09:20:00+00:00",
        completed_at="2026-06-05T09:21:00+00:00",
    )

    warnings.extend(multi_role_report.warning_flags)
    blockers.extend(multi_role_report.blocking_flags)

    latest_packet = latest_child_agent_output_packet_from_node(selected_node)

    upward_packet_visible = bool(
        latest_packet is not None
        and latest_packet.packet_id == multi_role_report.upward_packet_id
        and multi_role_report.upward_packet_id
    )

    registry_validation = validate_objective_agent_registry(registry)
    warnings.extend(registry_validation.warning_flags)
    blockers.extend(registry_validation.blocking_flags)

    metadata = getattr(selected_node, "metadata", {}) or {}
    node_payload = metadata.get(OBJECTIVE_AGENT_METADATA_KEY, {})

    if isinstance(node_payload, dict):
        node_payload["v5_19_freeze_version"] = OBJECTIVE_AGENT_V5_19_FREEZE_VERSION
        node_payload["v5_19_freeze_validated"] = True
        node_payload["node_family_resolver_version"] = (
            OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION
        )
        node_payload["any_node_child_readiness_version"] = (
            OBJECTIVE_AGENT_ANY_NODE_CHILD_READINESS_VERSION
        )
        node_payload["any_node_parent_consumption_version"] = (
            OBJECTIVE_AGENT_ANY_NODE_PARENT_CONSUMPTION_VERSION
        )
        node_payload["any_node_upward_packet_version"] = (
            OBJECTIVE_AGENT_ANY_NODE_UPWARD_PACKET_VERSION
        )
        node_payload["multi_role_transition_version"] = (
            OBJECTIVE_AGENT_MULTI_ROLE_TRANSITION_VERSION
        )
        node_payload["v5_19_family_resolved"] = family_resolution.resolved
        node_payload["v5_19_resolved_as_parent"] = (
            multi_role_report.resolved_as_parent
        )
        node_payload["v5_19_resolved_as_child"] = (
            multi_role_report.resolved_as_child
        )
        node_payload["v5_19_resolved_as_intermediate"] = (
            multi_role_report.resolved_as_intermediate
        )
        node_payload["v5_19_resolved_as_workstream"] = (
            multi_role_report.resolved_as_workstream
        )
        node_payload["v5_19_multi_role_transition_passed"] = (
            multi_role_report.passed
        )
        node_payload["v5_19_upward_packet_bridged"] = (
            multi_role_report.upward_packet_bridged
        )
        node_payload["v5_19_upward_packet_id"] = multi_role_report.upward_packet_id
        metadata[OBJECTIVE_AGENT_METADATA_KEY] = node_payload
        selected_node.metadata = metadata

    node_payload = getattr(selected_node, "metadata", {}).get(
        OBJECTIVE_AGENT_METADATA_KEY,
        {},
    )

    node_metadata_refreshed = (
        isinstance(node_payload, dict)
        and node_payload.get("v5_19_freeze_version")
        == OBJECTIVE_AGENT_V5_19_FREEZE_VERSION
        and node_payload.get("v5_19_freeze_validated") is True
        and node_payload.get("v5_19_multi_role_transition_passed") is True
        and node_payload.get("v5_19_upward_packet_bridged") is True
    )

    role_labels = []
    can_consume_child_packets = False
    can_packetize_upward = False
    can_receive_downhill_questions = False
    can_send_downhill_questions = False

    if family_resolution.role_profile is not None:
        role_labels = list(family_resolution.role_profile.role_labels)
        can_consume_child_packets = (
            family_resolution.role_profile.can_consume_child_packets
        )
        can_packetize_upward = family_resolution.role_profile.can_packetize_upward
        can_receive_downhill_questions = (
            family_resolution.role_profile.can_receive_downhill_questions
        )
        can_send_downhill_questions = (
            family_resolution.role_profile.can_send_downhill_questions
        )

    passed = (
        family_resolution.resolved
        and OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT in role_labels
        and OBJECTIVE_AGENT_NODE_FAMILY_ROLE_CHILD in role_labels
        and OBJECTIVE_AGENT_NODE_FAMILY_ROLE_INTERMEDIATE in role_labels
        and OBJECTIVE_AGENT_NODE_FAMILY_ROLE_WORKSTREAM in role_labels
        and multi_role_report.passed
        and multi_role_report.child_packets_prepared
        and multi_role_report.any_node_parent_consumption_ran
        and multi_role_report.upward_packet_bridged
        and upward_packet_visible
        and node_metadata_refreshed
        and registry_validation.is_valid
        and not blockers
    )

    return (
        registry,
        ObjectiveAgentV519FreezeReport(
            version=OBJECTIVE_AGENT_V5_19_FREEZE_VERSION,
            passed=passed,
            tree_id=_tree_id(tree),
            selected_node_id=selected_node_id,
            selected_node_label=_clean_text(getattr(selected_node, "label", "")),
            node_family_resolver_present=True,
            any_node_child_readiness_present=True,
            any_node_parent_consumption_present=True,
            any_node_upward_packet_present=True,
            multi_role_transition_present=True,
            family_resolved=family_resolution.resolved,
            selected_depth=family_resolution.selected_depth,
            immediate_parent_node_id=family_resolution.immediate_parent_node_id,
            immediate_child_count=family_resolution.immediate_child_count,
            sibling_count=family_resolution.sibling_count,
            resolved_as_parent=multi_role_report.resolved_as_parent,
            resolved_as_child=multi_role_report.resolved_as_child,
            resolved_as_intermediate=multi_role_report.resolved_as_intermediate,
            resolved_as_workstream=multi_role_report.resolved_as_workstream,
            can_consume_child_packets=can_consume_child_packets,
            can_packetize_upward=can_packetize_upward,
            can_receive_downhill_questions=can_receive_downhill_questions,
            can_send_downhill_questions=can_send_downhill_questions,
            multi_role_transition_passed=multi_role_report.passed,
            child_packets_prepared=multi_role_report.child_packets_prepared,
            trusted_child_packet_count=multi_role_report.trusted_child_packet_count,
            parent_consumption_ran=multi_role_report.any_node_parent_consumption_ran,
            consumed_child_packet_count=multi_role_report.consumed_child_packet_count,
            upward_packet_bridged=multi_role_report.upward_packet_bridged,
            upward_packet_id=multi_role_report.upward_packet_id,
            upward_packet_visible_on_node=upward_packet_visible,
            node_metadata_refreshed=node_metadata_refreshed,
            registry_valid=registry_validation.is_valid,
            registry_state_count=len(registry.states_by_node_id),
            module_count=len(inventory),
            module_inventory=inventory,
            family_resolution=family_resolution,
            multi_role_transition_report=multi_role_report,
            boundary_summary=objective_agent_v5_19_boundary_summary(),
            message=(
                "V5.19 generic hierarchy behavior freeze validation passed."
                if passed
                else "V5.19 generic hierarchy behavior freeze validation failed."
            ),
            warning_flags=warnings,
            blocking_flags=blockers,
        ),
    )


def format_objective_agent_v5_19_freeze_report(
    report: ObjectiveAgentV519FreezeReport,
) -> str:
    lines = [
        "V5.19 GENERIC HIERARCHY BEHAVIOR FREEZE REPORT",
        "================================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Tree: {report.tree_id}",
        f"Selected node: {report.selected_node_label} [{report.selected_node_id}]",
        "",
        "Core modules:",
        f"- Node family resolver: {report.node_family_resolver_present}",
        f"- Any-node child readiness: {report.any_node_child_readiness_present}",
        f"- Any-node parent consumption: {report.any_node_parent_consumption_present}",
        f"- Any-node upward packet: {report.any_node_upward_packet_present}",
        f"- Multi-role transition: {report.multi_role_transition_present}",
        "",
        "Generic hierarchy validation path:",
        f"- Family resolved: {report.family_resolved}",
        f"- Selected depth: {report.selected_depth}",
        f"- Immediate parent: {report.immediate_parent_node_id}",
        f"- Immediate children: {report.immediate_child_count}",
        f"- Siblings: {report.sibling_count}",
        f"- Resolved as parent: {report.resolved_as_parent}",
        f"- Resolved as child: {report.resolved_as_child}",
        f"- Resolved as intermediate: {report.resolved_as_intermediate}",
        f"- Resolved as workstream: {report.resolved_as_workstream}",
        f"- Can consume child packets: {report.can_consume_child_packets}",
        f"- Can packetize upward: {report.can_packetize_upward}",
        f"- Can receive downhill questions: {report.can_receive_downhill_questions}",
        f"- Can send downhill questions: {report.can_send_downhill_questions}",
        f"- Multi-role transition passed: {report.multi_role_transition_passed}",
        f"- Child packets prepared: {report.child_packets_prepared}",
        f"- Trusted child packet count: {report.trusted_child_packet_count}",
        f"- Parent consumption ran: {report.parent_consumption_ran}",
        f"- Consumed child packets: {report.consumed_child_packet_count}",
        f"- Upward packet bridged: {report.upward_packet_bridged}",
        f"- Upward packet id: {report.upward_packet_id}",
        f"- Upward packet visible on node: {report.upward_packet_visible_on_node}",
        f"- Node metadata refreshed: {report.node_metadata_refreshed}",
        f"- Registry valid: {report.registry_valid}",
        f"- Registry state count: {report.registry_state_count}",
        f"- Module count: {report.module_count}",
    ]

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.module_inventory:
        lines.extend(["", "V5.19 module inventory:"])
        for item in report.module_inventory:
            lines.append(
                f"- {item.slice_label}: {item.module_name} -> {item.version}"
            )

    if report.boundary_summary:
        lines.extend(["", "Boundary summary:"])
        lines.extend(f"- {item}" for item in report.boundary_summary)

    if report.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    return "\n".join(lines).strip()