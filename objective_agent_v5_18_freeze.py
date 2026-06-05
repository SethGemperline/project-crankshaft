from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY
from objective_agent_child_readiness import (
    OBJECTIVE_AGENT_CHILD_READINESS_VERSION,
    ObjectiveAgentImmediateChildReadinessReport,
    build_immediate_child_packet_readiness_report,
)
from objective_agent_multi_child_runner import (
    OBJECTIVE_AGENT_MULTI_CHILD_RUNNER_VERSION,
    ObjectiveAgentMultiChildPacketRunReport,
    run_trusted_packet_bridge_for_immediate_children,
)
from objective_agent_parent_consumption import (
    OBJECTIVE_AGENT_PARENT_CONSUMPTION_VERSION,
    ObjectiveAgentParentConsumptionContext,
    build_parent_consumption_context,
)
from objective_agent_parent_consumption_cycle import (
    OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION,
    ObjectiveAgentParentConsumptionCycleResult,
    run_parent_agent_consumption_cycle,
)
from objective_agent_parent_packet_bridge import (
    OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION,
    ObjectiveAgentParentPacketBridgeResult,
    run_parent_workstream_packet_bridge,
)
from objective_agent_parent_bridge import latest_child_agent_output_packet_from_node
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.18.6
# LOCAL FAMILY FLOW FREEZE VALIDATION
# ============================================================
#
# What this module does:
# - Freeze-validates the complete V5.18 local-family flow:
#     immediate children produce trusted packets ->
#     parent scans child readiness ->
#     parent builds consumption context ->
#     parent consumes child packets ->
#     parent/workstream packet attaches upward.
#
# What this module does NOT do:
# - It does not run higher/root consumption.
# - It does not execute live provider/model calls.
# - It does not scrape grandchildren.
# - It does not gather raw descendant leaf task internals.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_V5_18_FREEZE_VERSION = (
    "v5_18_6_local_family_flow_freeze_validation"
)


@dataclass(frozen=True)
class ObjectiveAgentV518ModuleRecord:
    slice_label: str
    module_name: str
    version: str
    purpose: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV518FreezeReport:
    version: str
    passed: bool

    tree_id: str
    parent_node_id: str
    parent_node_label: str

    multi_child_runner_present: bool = False
    child_readiness_present: bool = False
    parent_consumption_contract_present: bool = False
    parent_consumption_cycle_present: bool = False
    parent_packet_bridge_present: bool = False

    immediate_child_count: int = 0
    child_packets_ready: bool = False
    trusted_child_packet_count: int = 0

    readiness_report_built: bool = False
    parent_consumption_ready: bool = False

    parent_context_built: bool = False
    parent_context_child_input_count: int = 0

    parent_consumption_ran: bool = False
    parent_consumed_child_packet_count: int = 0
    parent_artifact_ref: str = ""
    parent_packet_ready_summary: str = ""

    parent_workstream_packet_bridged: bool = False
    parent_workstream_packet_id: str = ""
    parent_workstream_packet_summary: str = ""
    parent_workstream_packet_visible_on_node: bool = False

    node_metadata_refreshed: bool = False

    registry_valid: bool = False
    registry_state_count: int = 0

    module_count: int = 0
    module_inventory: list[ObjectiveAgentV518ModuleRecord] = field(
        default_factory=list
    )

    multi_child_report: Optional[ObjectiveAgentMultiChildPacketRunReport] = None
    readiness_report: Optional[ObjectiveAgentImmediateChildReadinessReport] = None
    parent_context: Optional[ObjectiveAgentParentConsumptionContext] = None
    parent_consumption_result: Optional[ObjectiveAgentParentConsumptionCycleResult] = None
    parent_packet_bridge_result: Optional[ObjectiveAgentParentPacketBridgeResult] = None

    boundary_summary: list[str] = field(default_factory=list)

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.multi_child_report is not None:
            payload["multi_child_report"] = self.multi_child_report.to_dict()

        if self.readiness_report is not None:
            payload["readiness_report"] = self.readiness_report.to_dict()

        if self.parent_context is not None:
            payload["parent_context"] = self.parent_context.to_dict()

        if self.parent_consumption_result is not None:
            payload["parent_consumption_result"] = (
                self.parent_consumption_result.to_dict()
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


def _find_node_by_label(tree: Any, label: str) -> Any:
    for node in tree.nodes_by_id.values():
        if _clean_text(getattr(node, "label", "")) == label:
            return node

    raise ValueError(f"missing_node_label:{label}")


def build_objective_agent_v5_18_module_inventory() -> list[ObjectiveAgentV518ModuleRecord]:
    return [
        ObjectiveAgentV518ModuleRecord(
            slice_label="V5.18.1",
            module_name="objective_agent_multi_child_runner.py",
            version=OBJECTIVE_AGENT_MULTI_CHILD_RUNNER_VERSION,
            purpose="Run trusted child packet generation across all immediate children.",
        ),
        ObjectiveAgentV518ModuleRecord(
            slice_label="V5.18.2",
            module_name="objective_agent_child_readiness.py",
            version=OBJECTIVE_AGENT_CHILD_READINESS_VERSION,
            purpose="Scan immediate child packet readiness for parent consumption.",
        ),
        ObjectiveAgentV518ModuleRecord(
            slice_label="V5.18.3",
            module_name="objective_agent_parent_consumption.py",
            version=OBJECTIVE_AGENT_PARENT_CONSUMPTION_VERSION,
            purpose="Build parent child-packet consumption context and provider request contract.",
        ),
        ObjectiveAgentV518ModuleRecord(
            slice_label="V5.18.4",
            module_name="objective_agent_parent_consumption_cycle.py",
            version=OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION,
            purpose="Run deterministic parent consumption cycle from immediate child packets.",
        ),
        ObjectiveAgentV518ModuleRecord(
            slice_label="V5.18.5",
            module_name="objective_agent_parent_packet_bridge.py",
            version=OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION,
            purpose="Bridge consumed parent state upward as a workstream packet.",
        ),
    ]


def objective_agent_v5_18_boundary_summary() -> list[str]:
    return [
        "V5.18 validates one complete local family unit.",
        "Immediate children produce trusted packets before parent consumption.",
        "The parent consumes immediate child packets only.",
        "The parent does not scrape grandchildren.",
        "The parent does not gather raw descendant leaf task internals.",
        "The parent can become an upward-visible workstream child after consumption.",
        "No higher/root consumption is performed in V5.18.",
        "No live AI/provider call is required by the V5.18 freeze path.",
        "No network call is required by the V5.18 freeze path.",
        "No RuntimeTask creation is performed.",
        "No RuntimeTopology mutation is performed.",
        "No ObjectiveTree structural mutation is performed.",
        "No UI changes are required.",
        "No Artificial Judgment routing/control is performed.",
    ]


def run_objective_agent_v5_18_freeze_validation(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry] = None,
    parent_node_label: str = "Character System",
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentV518FreezeReport]:
    inventory = build_objective_agent_v5_18_module_inventory()

    if registry is None:
        registry = make_objective_agent_registry()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return (
            registry,
            ObjectiveAgentV518FreezeReport(
                version=OBJECTIVE_AGENT_V5_18_FREEZE_VERSION,
                passed=False,
                tree_id="",
                parent_node_id="",
                parent_node_label=parent_node_label,
                module_count=len(inventory),
                module_inventory=inventory,
                boundary_summary=objective_agent_v5_18_boundary_summary(),
                message="V5.18 freeze validation blocked: ObjectiveTree is missing.",
                blocking_flags=["missing_objective_tree"],
            ),
        )

    try:
        parent_node = _find_node_by_label(tree, parent_node_label)
    except ValueError:
        return (
            registry,
            ObjectiveAgentV518FreezeReport(
                version=OBJECTIVE_AGENT_V5_18_FREEZE_VERSION,
                passed=False,
                tree_id=_tree_id(tree),
                parent_node_id="",
                parent_node_label=parent_node_label,
                module_count=len(inventory),
                module_inventory=inventory,
                boundary_summary=objective_agent_v5_18_boundary_summary(),
                message="V5.18 freeze validation blocked: parent node missing.",
                blocking_flags=["parent_node_missing"],
            ),
        )

    parent_node_id = parent_node.objective_node_id
    warnings: list[str] = []
    blockers: list[str] = []

    registry, multi_child_report = run_trusted_packet_bridge_for_immediate_children(
        tree=tree,
        registry=registry,
        parent_node_id=parent_node_id,
        request_id_prefix="v5_18_6_multi_child",
        started_at="2026-06-05T07:40:00+00:00",
        completed_at="2026-06-05T07:41:00+00:00",
    )

    warnings.extend(multi_child_report.warning_flags)
    blockers.extend(multi_child_report.blocking_flags)

    readiness_report = build_immediate_child_packet_readiness_report(
        tree=tree,
        registry=registry,
        parent_node_id=parent_node_id,
        built_at="2026-06-05T07:42:00+00:00",
    )

    warnings.extend(readiness_report.warning_flags)
    blockers.extend(readiness_report.blocking_flags)

    parent_context = build_parent_consumption_context(
        tree=tree,
        registry=registry,
        parent_node_id=parent_node_id,
        request_id="v5_18_6_parent_context",
        built_at="2026-06-05T07:43:00+00:00",
    )

    warnings.extend(parent_context.warning_flags)
    blockers.extend(parent_context.blocking_flags)

    registry, parent_consumption_result = run_parent_agent_consumption_cycle(
        tree=tree,
        registry=registry,
        parent_node_id=parent_node_id,
        request_id="v5_18_6_parent_consumption",
        started_at="2026-06-05T07:44:00+00:00",
        completed_at="2026-06-05T07:45:00+00:00",
    )

    warnings.extend(parent_consumption_result.warning_flags)
    blockers.extend(parent_consumption_result.blocking_flags)

    registry, parent_packet_bridge_result = run_parent_workstream_packet_bridge(
        tree=tree,
        registry=registry,
        parent_node_id=parent_node_id,
        request_id="v5_18_6_parent_packet",
        started_at="2026-06-05T07:46:00+00:00",
        completed_at="2026-06-05T07:47:00+00:00",
    )

    warnings.extend(parent_packet_bridge_result.warning_flags)
    blockers.extend(parent_packet_bridge_result.blocking_flags)

    latest_packet = latest_child_agent_output_packet_from_node(parent_node)

    latest_packet_visible = bool(
        latest_packet is not None
        and latest_packet.packet_id == parent_packet_bridge_result.packet_id
        and parent_packet_bridge_result.packet_id
    )

    registry_validation = validate_objective_agent_registry(registry)
    warnings.extend(registry_validation.warning_flags)
    blockers.extend(registry_validation.blocking_flags)

    metadata = getattr(parent_node, "metadata", {}) or {}
    node_payload = metadata.get(OBJECTIVE_AGENT_METADATA_KEY, {})

    if isinstance(node_payload, dict):
        node_payload["v5_18_freeze_version"] = OBJECTIVE_AGENT_V5_18_FREEZE_VERSION
        node_payload["v5_18_freeze_validated"] = True
        node_payload["multi_child_runner_version"] = (
            OBJECTIVE_AGENT_MULTI_CHILD_RUNNER_VERSION
        )
        node_payload["child_readiness_version"] = OBJECTIVE_AGENT_CHILD_READINESS_VERSION
        node_payload["parent_consumption_version"] = (
            OBJECTIVE_AGENT_PARENT_CONSUMPTION_VERSION
        )
        node_payload["parent_consumption_cycle_version"] = (
            OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION
        )
        node_payload["parent_packet_bridge_version"] = (
            OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION
        )
        node_payload["v5_18_child_packets_ready"] = multi_child_report.ran
        node_payload["v5_18_parent_consumption_ready"] = (
            readiness_report.parent_consumption_ready
        )
        node_payload["v5_18_parent_context_built"] = parent_context.built
        node_payload["v5_18_parent_consumption_ran"] = (
            parent_consumption_result.ran
        )
        node_payload["v5_18_parent_packet_bridged"] = (
            parent_packet_bridge_result.bridged
        )
        node_payload["v5_18_parent_workstream_packet_id"] = (
            parent_packet_bridge_result.packet_id
        )
        metadata[OBJECTIVE_AGENT_METADATA_KEY] = node_payload
        parent_node.metadata = metadata

    node_payload = getattr(parent_node, "metadata", {}).get(
        OBJECTIVE_AGENT_METADATA_KEY,
        {},
    )

    node_metadata_refreshed = (
        isinstance(node_payload, dict)
        and node_payload.get("v5_18_freeze_version")
        == OBJECTIVE_AGENT_V5_18_FREEZE_VERSION
        and node_payload.get("parent_packet_bridge_version")
        == OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION
        and node_payload.get("v5_18_parent_packet_bridged") is True
    )

    passed = (
        multi_child_report.ran
        and readiness_report.parent_consumption_ready
        and parent_context.built
        and parent_consumption_result.ran
        and parent_packet_bridge_result.bridged
        and latest_packet_visible
        and node_metadata_refreshed
        and registry_validation.is_valid
        and not blockers
    )

    return (
        registry,
        ObjectiveAgentV518FreezeReport(
            version=OBJECTIVE_AGENT_V5_18_FREEZE_VERSION,
            passed=passed,
            tree_id=_tree_id(tree),
            parent_node_id=parent_node_id,
            parent_node_label=_clean_text(getattr(parent_node, "label", "")),
            multi_child_runner_present=True,
            child_readiness_present=True,
            parent_consumption_contract_present=True,
            parent_consumption_cycle_present=True,
            parent_packet_bridge_present=True,
            immediate_child_count=multi_child_report.immediate_child_count,
            child_packets_ready=multi_child_report.ran,
            trusted_child_packet_count=multi_child_report.trusted_child_count,
            readiness_report_built=readiness_report.built,
            parent_consumption_ready=readiness_report.parent_consumption_ready,
            parent_context_built=parent_context.built,
            parent_context_child_input_count=len(parent_context.child_packet_inputs),
            parent_consumption_ran=parent_consumption_result.ran,
            parent_consumed_child_packet_count=(
                parent_consumption_result.consumed_child_packet_count
            ),
            parent_artifact_ref=parent_consumption_result.latest_parent_artifact_ref,
            parent_packet_ready_summary=(
                parent_consumption_result.parent_packet_ready_summary
            ),
            parent_workstream_packet_bridged=parent_packet_bridge_result.bridged,
            parent_workstream_packet_id=parent_packet_bridge_result.packet_id,
            parent_workstream_packet_summary=(
                parent_packet_bridge_result.parent_ready_summary
            ),
            parent_workstream_packet_visible_on_node=latest_packet_visible,
            node_metadata_refreshed=node_metadata_refreshed,
            registry_valid=registry_validation.is_valid,
            registry_state_count=len(registry.states_by_node_id),
            module_count=len(inventory),
            module_inventory=inventory,
            multi_child_report=multi_child_report,
            readiness_report=readiness_report,
            parent_context=parent_context,
            parent_consumption_result=parent_consumption_result,
            parent_packet_bridge_result=parent_packet_bridge_result,
            boundary_summary=objective_agent_v5_18_boundary_summary(),
            message=(
                "V5.18 local family flow freeze validation passed."
                if passed
                else "V5.18 local family flow freeze validation failed."
            ),
            warning_flags=warnings,
            blocking_flags=blockers,
        ),
    )


def format_objective_agent_v5_18_freeze_report(
    report: ObjectiveAgentV518FreezeReport,
) -> str:
    lines = [
        "V5.18 LOCAL FAMILY FLOW FREEZE REPORT",
        "=====================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Tree: {report.tree_id}",
        f"Parent node: {report.parent_node_label} [{report.parent_node_id}]",
        "",
        "Core modules:",
        f"- Multi-child runner: {report.multi_child_runner_present}",
        f"- Child readiness: {report.child_readiness_present}",
        f"- Parent consumption contract: {report.parent_consumption_contract_present}",
        f"- Parent consumption cycle: {report.parent_consumption_cycle_present}",
        f"- Parent packet bridge: {report.parent_packet_bridge_present}",
        "",
        "Validation path:",
        f"- Immediate child count: {report.immediate_child_count}",
        f"- Child packets ready: {report.child_packets_ready}",
        f"- Trusted child packet count: {report.trusted_child_packet_count}",
        f"- Readiness report built: {report.readiness_report_built}",
        f"- Parent consumption ready: {report.parent_consumption_ready}",
        f"- Parent context built: {report.parent_context_built}",
        f"- Parent context child inputs: {report.parent_context_child_input_count}",
        f"- Parent consumption ran: {report.parent_consumption_ran}",
        f"- Parent consumed child packets: {report.parent_consumed_child_packet_count}",
        f"- Parent artifact ref: {report.parent_artifact_ref}",
        f"- Parent workstream packet bridged: {report.parent_workstream_packet_bridged}",
        f"- Parent workstream packet id: {report.parent_workstream_packet_id}",
        f"- Parent workstream packet visible on node: {report.parent_workstream_packet_visible_on_node}",
        f"- Node metadata refreshed: {report.node_metadata_refreshed}",
        f"- Registry valid: {report.registry_valid}",
        f"- Registry state count: {report.registry_state_count}",
        f"- Module count: {report.module_count}",
    ]

    if report.parent_packet_ready_summary:
        lines.extend(
            [
                "",
                "Parent packet-ready summary:",
                report.parent_packet_ready_summary,
            ]
        )

    if report.parent_workstream_packet_summary:
        lines.extend(
            [
                "",
                "Parent workstream packet summary:",
                report.parent_workstream_packet_summary,
            ]
        )

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.module_inventory:
        lines.extend(["", "V5.18 module inventory:"])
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
