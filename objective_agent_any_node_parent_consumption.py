from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_any_node_child_readiness import (
    OBJECTIVE_AGENT_ANY_NODE_CHILD_READINESS_VERSION,
    ObjectiveAgentAnyNodeChildReadinessReport,
    build_any_node_child_readiness_report,
)
from objective_agent_node_family_resolver import (
    OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION,
)
from objective_agent_parent_consumption_cycle import (
    OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION,
    ObjectiveAgentParentConsumptionCycleResult,
    run_parent_agent_consumption_cycle,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.19.3
# ANY-NODE PARENT CONSUMPTION CYCLE
# ============================================================
#
# What this module does:
# - Given any selected ObjectiveTree node, use generic node-family readiness
#   to decide whether it can consume immediate child packets.
# - If ready, run the existing parent consumption cycle against that selected
#   node.
# - Return a generic report proving the selected node consumed its immediate
#   child packets as a parent-like node.
#
# What this module does NOT do:
# - It does not build upward packets.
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


OBJECTIVE_AGENT_ANY_NODE_PARENT_CONSUMPTION_VERSION = (
    "v5_19_3_any_node_parent_consumption_cycle"
)


@dataclass(frozen=True)
class ObjectiveAgentAnyNodeParentConsumptionReport:
    version: str
    ran: bool

    tree_id: str
    selected_node_id: str
    selected_node_label: str

    family_resolved: bool = False
    selected_depth: int = 0
    role_labels: list[str] = field(default_factory=list)

    node_has_children: bool = False
    node_can_consume_child_packets: bool = False
    node_can_packetize_upward: bool = False

    readiness_built: bool = False
    any_node_parent_consumption_ready: bool = False

    immediate_child_count: int = 0
    ready_child_count: int = 0
    consumed_child_packet_count: int = 0
    consumed_child_packet_ids: list[str] = field(default_factory=list)
    consumed_child_node_ids: list[str] = field(default_factory=list)

    parent_consumption_cycle_ran: bool = False
    latest_parent_artifact_ref: str = ""
    parent_state_summary: str = ""
    parent_packet_ready_summary: str = ""

    node_family_resolver_version: str = OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION
    any_node_child_readiness_version: str = OBJECTIVE_AGENT_ANY_NODE_CHILD_READINESS_VERSION
    parent_consumption_cycle_version: str = OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION

    any_node_readiness_report: Optional[ObjectiveAgentAnyNodeChildReadinessReport] = None
    parent_consumption_result: Optional[ObjectiveAgentParentConsumptionCycleResult] = None

    registry_valid: bool = False
    registry_state_count: int = 0

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.any_node_readiness_report is not None:
            payload["any_node_readiness_report"] = (
                self.any_node_readiness_report.to_dict()
            )

        if self.parent_consumption_result is not None:
            payload["parent_consumption_result"] = (
                self.parent_consumption_result.to_dict()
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
    readiness_report: Optional[ObjectiveAgentAnyNodeChildReadinessReport] = None,
    consumption_result: Optional[ObjectiveAgentParentConsumptionCycleResult] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentAnyNodeParentConsumptionReport:
    role_labels: list[str] = []

    if readiness_report is not None:
        role_labels = list(readiness_report.role_labels)

    return ObjectiveAgentAnyNodeParentConsumptionReport(
        version=OBJECTIVE_AGENT_ANY_NODE_PARENT_CONSUMPTION_VERSION,
        ran=False,
        tree_id=_tree_id(tree),
        selected_node_id=_clean_text(selected_node_id),
        selected_node_label=(
            _clean_text(selected_node_label)
            or _clean_text(getattr(readiness_report, "selected_node_label", ""))
            or _clean_text(getattr(consumption_result, "parent_node_label", ""))
        ),
        family_resolved=(
            bool(readiness_report.family_resolved)
            if readiness_report is not None
            else False
        ),
        selected_depth=(
            int(getattr(readiness_report, "selected_depth", 0) or 0)
            if readiness_report is not None
            else 0
        ),
        role_labels=role_labels,
        node_has_children=(
            bool(readiness_report.node_has_children)
            if readiness_report is not None
            else False
        ),
        node_can_consume_child_packets=(
            bool(readiness_report.node_can_consume_child_packets)
            if readiness_report is not None
            else False
        ),
        node_can_packetize_upward=(
            bool(readiness_report.node_can_packetize_upward)
            if readiness_report is not None
            else False
        ),
        readiness_built=(
            bool(readiness_report.built)
            if readiness_report is not None
            else False
        ),
        any_node_parent_consumption_ready=(
            bool(readiness_report.any_node_parent_consumption_ready)
            if readiness_report is not None
            else False
        ),
        immediate_child_count=(
            int(getattr(readiness_report, "immediate_child_count", 0) or 0)
            if readiness_report is not None
            else 0
        ),
        ready_child_count=(
            int(getattr(readiness_report, "ready_child_count", 0) or 0)
            if readiness_report is not None
            else 0
        ),
        parent_consumption_cycle_ran=(
            bool(consumption_result.ran)
            if consumption_result is not None
            else False
        ),
        any_node_readiness_report=readiness_report,
        parent_consumption_result=consumption_result,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def run_any_node_parent_consumption_cycle(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    selected_node_id: str,
    request_id: Optional[str] = None,
    request_note: str = "",
    prepare_missing_child_packets: bool = False,
    max_calls: int = 1,
    max_steps: int = 1,
    max_tokens: int = 0,
    temperature: float = 0.2,
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentAnyNodeParentConsumptionReport]:
    """
    Run parent consumption for any selected node that has ready immediate children.

    This first uses V5.19.2 any-node child readiness. If the selected node is
    ready to consume children, it delegates to the V5.18.4 parent consumption
    cycle using the selected node as the parent node.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_node_id = _clean_text(selected_node_id)

    readiness_report = build_any_node_child_readiness_report(
        tree=tree,
        registry=registry,
        selected_node_id=cleaned_node_id,
        built_at=started_at,
    )

    if not readiness_report.built:
        return registry, _blocked_report(
            tree=tree,
            selected_node_id=cleaned_node_id,
            readiness_report=readiness_report,
            message="Cannot run any-node parent consumption: readiness report was not built.",
            warning_flags=list(readiness_report.warning_flags),
            blocking_flags=list(
                readiness_report.blocking_flags
                or ["any_node_readiness_not_built"]
            ),
        )

    if not readiness_report.any_node_parent_consumption_ready:
        if prepare_missing_child_packets:
            registry, consumption_result = run_parent_agent_consumption_cycle(
                tree=tree,
                registry=registry,
                parent_node_id=cleaned_node_id,
                request_id=request_id,
                request_note=request_note,
                prepare_missing_child_packets=True,
                max_calls=max_calls,
                max_steps=max_steps,
                max_tokens=max_tokens,
                temperature=temperature,
                started_at=started_at,
                completed_at=completed_at,
            )

            if not consumption_result.ran:
                return registry, _blocked_report(
                    tree=tree,
                    selected_node_id=cleaned_node_id,
                    selected_node_label=readiness_report.selected_node_label,
                    readiness_report=readiness_report,
                    consumption_result=consumption_result,
                    message="Cannot run any-node parent consumption: preparation path did not complete.",
                    warning_flags=[
                        *readiness_report.warning_flags,
                        *consumption_result.warning_flags,
                    ],
                    blocking_flags=list(
                        consumption_result.blocking_flags
                        or readiness_report.blocking_flags
                        or ["any_node_parent_consumption_not_ready"]
                    ),
                )

            registry_validation = validate_objective_agent_registry(registry)

            return registry, ObjectiveAgentAnyNodeParentConsumptionReport(
                version=OBJECTIVE_AGENT_ANY_NODE_PARENT_CONSUMPTION_VERSION,
                ran=True,
                tree_id=_tree_id(tree),
                selected_node_id=cleaned_node_id,
                selected_node_label=consumption_result.parent_node_label,
                family_resolved=readiness_report.family_resolved,
                selected_depth=readiness_report.selected_depth,
                role_labels=list(readiness_report.role_labels),
                node_has_children=readiness_report.node_has_children,
                node_can_consume_child_packets=(
                    readiness_report.node_can_consume_child_packets
                ),
                node_can_packetize_upward=readiness_report.node_can_packetize_upward,
                readiness_built=readiness_report.built,
                any_node_parent_consumption_ready=True,
                immediate_child_count=consumption_result.immediate_child_count,
                ready_child_count=consumption_result.immediate_child_count,
                consumed_child_packet_count=(
                    consumption_result.consumed_child_packet_count
                ),
                consumed_child_packet_ids=list(
                    consumption_result.consumed_child_packet_ids
                ),
                consumed_child_node_ids=list(
                    consumption_result.consumed_child_node_ids
                ),
                parent_consumption_cycle_ran=consumption_result.ran,
                latest_parent_artifact_ref=(
                    consumption_result.latest_parent_artifact_ref
                ),
                parent_state_summary=consumption_result.parent_state_summary,
                parent_packet_ready_summary=(
                    consumption_result.parent_packet_ready_summary
                ),
                any_node_readiness_report=readiness_report,
                parent_consumption_result=consumption_result,
                registry_valid=registry_validation.is_valid,
                registry_state_count=len(registry.states_by_node_id),
                message=(
                    f"{consumption_result.parent_node_label} ran any-node parent consumption after preparing child packets."
                ),
                warning_flags=[
                    *readiness_report.warning_flags,
                    *consumption_result.warning_flags,
                    *registry_validation.warning_flags,
                ],
                blocking_flags=[
                    *consumption_result.blocking_flags,
                    *registry_validation.blocking_flags,
                ],
            )

        return registry, _blocked_report(
            tree=tree,
            selected_node_id=cleaned_node_id,
            selected_node_label=readiness_report.selected_node_label,
            readiness_report=readiness_report,
            message="Cannot run any-node parent consumption: selected node is not ready to consume child packets.",
            warning_flags=list(readiness_report.warning_flags),
            blocking_flags=list(
                readiness_report.blocking_flags
                or ["any_node_parent_consumption_not_ready"]
            ),
        )

    registry, consumption_result = run_parent_agent_consumption_cycle(
        tree=tree,
        registry=registry,
        parent_node_id=cleaned_node_id,
        request_id=request_id,
        request_note=request_note,
        prepare_missing_child_packets=False,
        max_calls=max_calls,
        max_steps=max_steps,
        max_tokens=max_tokens,
        temperature=temperature,
        started_at=started_at,
        completed_at=completed_at,
    )

    if not consumption_result.ran:
        return registry, _blocked_report(
            tree=tree,
            selected_node_id=cleaned_node_id,
            selected_node_label=readiness_report.selected_node_label,
            readiness_report=readiness_report,
            consumption_result=consumption_result,
            message="Cannot run any-node parent consumption: parent consumption cycle did not run.",
            warning_flags=[
                *readiness_report.warning_flags,
                *consumption_result.warning_flags,
            ],
            blocking_flags=list(
                consumption_result.blocking_flags
                or ["parent_consumption_cycle_not_run"]
            ),
        )

    registry_validation = validate_objective_agent_registry(registry)

    ran = bool(
        readiness_report.built
        and readiness_report.any_node_parent_consumption_ready
        and consumption_result.ran
        and registry_validation.is_valid
    )

    return registry, ObjectiveAgentAnyNodeParentConsumptionReport(
        version=OBJECTIVE_AGENT_ANY_NODE_PARENT_CONSUMPTION_VERSION,
        ran=ran,
        tree_id=_tree_id(tree),
        selected_node_id=cleaned_node_id,
        selected_node_label=readiness_report.selected_node_label,
        family_resolved=readiness_report.family_resolved,
        selected_depth=readiness_report.selected_depth,
        role_labels=list(readiness_report.role_labels),
        node_has_children=readiness_report.node_has_children,
        node_can_consume_child_packets=readiness_report.node_can_consume_child_packets,
        node_can_packetize_upward=readiness_report.node_can_packetize_upward,
        readiness_built=readiness_report.built,
        any_node_parent_consumption_ready=(
            readiness_report.any_node_parent_consumption_ready
        ),
        immediate_child_count=readiness_report.immediate_child_count,
        ready_child_count=readiness_report.ready_child_count,
        consumed_child_packet_count=consumption_result.consumed_child_packet_count,
        consumed_child_packet_ids=list(consumption_result.consumed_child_packet_ids),
        consumed_child_node_ids=list(consumption_result.consumed_child_node_ids),
        parent_consumption_cycle_ran=consumption_result.ran,
        latest_parent_artifact_ref=consumption_result.latest_parent_artifact_ref,
        parent_state_summary=consumption_result.parent_state_summary,
        parent_packet_ready_summary=consumption_result.parent_packet_ready_summary,
        any_node_readiness_report=readiness_report,
        parent_consumption_result=consumption_result,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        message=(
            f"{readiness_report.selected_node_label} ran any-node parent consumption from ready immediate child packets."
            if ran
            else f"{readiness_report.selected_node_label} any-node parent consumption did not complete."
        ),
        warning_flags=[
            *readiness_report.warning_flags,
            *consumption_result.warning_flags,
            *registry_validation.warning_flags,
        ],
        blocking_flags=[
            *consumption_result.blocking_flags,
            *registry_validation.blocking_flags,
        ],
    )


def format_any_node_parent_consumption_report(
    report: ObjectiveAgentAnyNodeParentConsumptionReport,
) -> str:
    lines = [
        "ANY-NODE PARENT CONSUMPTION REPORT",
        "==================================",
        f"Version: {report.version}",
        f"Ran: {report.ran}",
        f"Selected: {report.selected_node_label} [{report.selected_node_id}]",
        f"Family resolved: {report.family_resolved}",
        f"Selected depth: {report.selected_depth}",
        f"Node has children: {report.node_has_children}",
        f"Can consume child packets: {report.node_can_consume_child_packets}",
        f"Can packetize upward: {report.node_can_packetize_upward}",
        f"Readiness built: {report.readiness_built}",
        f"Any-node parent consumption ready: {report.any_node_parent_consumption_ready}",
        f"Immediate children: {report.immediate_child_count}",
        f"Ready children: {report.ready_child_count}",
        f"Parent consumption cycle ran: {report.parent_consumption_cycle_ran}",
        f"Consumed child packets: {report.consumed_child_packet_count}",
        f"Latest parent artifact ref: {report.latest_parent_artifact_ref}",
        f"Registry valid: {report.registry_valid}",
        f"Registry state count: {report.registry_state_count}",
    ]

    if report.role_labels:
        lines.extend(["", "Role labels:"])
        lines.extend(f"- {label}" for label in report.role_labels)

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.parent_state_summary:
        lines.extend(["", "Parent state summary:", report.parent_state_summary])

    if report.parent_packet_ready_summary:
        lines.extend(
            [
                "",
                "Parent packet-ready summary:",
                report.parent_packet_ready_summary,
            ]
        )

    if report.consumed_child_packet_ids:
        lines.extend(["", "Consumed child packet ids:"])
        lines.extend(f"- {packet_id}" for packet_id in report.consumed_child_packet_ids)

    if report.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    return "\n".join(lines).strip()