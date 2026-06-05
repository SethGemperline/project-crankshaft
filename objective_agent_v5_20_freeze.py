from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY
from objective_agent_any_node_upward_packet import (
    OBJECTIVE_AGENT_ANY_NODE_UPWARD_PACKET_VERSION,
    ObjectiveAgentAnyNodeUpwardPacketReport,
    run_any_node_upward_packet_bridge,
)
from objective_agent_higher_consumption import (
    OBJECTIVE_AGENT_HIGHER_CONSUMPTION_VERSION,
    ObjectiveAgentHigherConsumptionContext,
    build_higher_consumption_context,
)
from objective_agent_higher_consumption_cycle import (
    OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION,
    ObjectiveAgentHigherConsumptionCycleResult,
    run_higher_root_workstream_consumption_cycle,
)
from objective_agent_parent_bridge import latest_child_agent_output_packet_from_node
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)
from objective_agent_root_output import (
    OBJECTIVE_AGENT_ROOT_OUTPUT_VERSION,
    ObjectiveAgentRootOutputBuildResult,
    build_root_output_artifact_for_higher_node,
)
from objective_agent_workstream_readiness import (
    OBJECTIVE_AGENT_WORKSTREAM_READINESS_VERSION,
    ObjectiveAgentWorkstreamReadinessReport,
    build_workstream_packet_readiness_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.20.5
# MULTI-LEVEL UPHILL FLOW FREEZE
# ============================================================
#
# What this module does:
# - Freeze-validates the V5.20 multi-level uphill flow:
#     lower child packets ->
#     intermediate workstream packet ->
#     higher/root workstream consumption ->
#     higher/root output artifact.
#
# What this module does NOT do:
# - It does not export a final file.
# - It does not execute live providers/models.
# - It does not scrape grandchildren.
# - It does not gather raw descendant leaf task internals.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_V5_20_FREEZE_VERSION = (
    "v5_20_5_multi_level_uphill_flow_freeze"
)


@dataclass(frozen=True)
class ObjectiveAgentV520ModuleRecord:
    slice_label: str
    module_name: str
    version: str
    purpose: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV520FreezeReport:
    version: str
    passed: bool

    tree_id: str
    higher_node_id: str
    higher_node_label: str
    workstream_node_id: str
    workstream_node_label: str

    workstream_readiness_present: bool = False
    higher_consumption_contract_present: bool = False
    higher_consumption_cycle_present: bool = False
    root_output_present: bool = False

    workstream_packet_bridged: bool = False
    workstream_packet_id: str = ""
    workstream_packet_visible_on_workstream_node: bool = False

    readiness_report_built: bool = False
    immediate_workstream_count: int = 0
    ready_workstream_count: int = 0
    missing_workstream_count: int = 0
    higher_consumption_ready: bool = False

    higher_context_built: bool = False
    higher_context_workstream_input_count: int = 0

    higher_consumption_ran: bool = False
    consumed_workstream_packet_count: int = 0
    consumed_workstream_packet_ids: list[str] = field(default_factory=list)
    higher_artifact_ref: str = ""
    higher_output_ready_summary: str = ""

    root_output_built: bool = False
    root_output_artifact_ref: str = ""
    root_output_summary: str = ""
    root_output_source_workstream_packet_count: int = 0
    root_output_source_workstream_labels: list[str] = field(default_factory=list)

    node_metadata_refreshed: bool = False

    registry_valid: bool = False
    registry_state_count: int = 0

    module_count: int = 0
    module_inventory: list[ObjectiveAgentV520ModuleRecord] = field(default_factory=list)

    workstream_packet_report: Optional[ObjectiveAgentAnyNodeUpwardPacketReport] = None
    workstream_readiness_report: Optional[ObjectiveAgentWorkstreamReadinessReport] = None
    higher_context: Optional[ObjectiveAgentHigherConsumptionContext] = None
    higher_consumption_result: Optional[ObjectiveAgentHigherConsumptionCycleResult] = None
    root_output_result: Optional[ObjectiveAgentRootOutputBuildResult] = None

    boundary_summary: list[str] = field(default_factory=list)

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.workstream_packet_report is not None:
            payload["workstream_packet_report"] = (
                self.workstream_packet_report.to_dict()
            )

        if self.workstream_readiness_report is not None:
            payload["workstream_readiness_report"] = (
                self.workstream_readiness_report.to_dict()
            )

        if self.higher_context is not None:
            payload["higher_context"] = self.higher_context.to_dict()

        if self.higher_consumption_result is not None:
            payload["higher_consumption_result"] = (
                self.higher_consumption_result.to_dict()
            )

        if self.root_output_result is not None:
            payload["root_output_result"] = self.root_output_result.to_dict()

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


def build_objective_agent_v5_20_module_inventory() -> list[ObjectiveAgentV520ModuleRecord]:
    return [
        ObjectiveAgentV520ModuleRecord(
            slice_label="V5.20.1",
            module_name="objective_agent_workstream_readiness.py",
            version=OBJECTIVE_AGENT_WORKSTREAM_READINESS_VERSION,
            purpose="Scan higher/root immediate workstream children for upward packet readiness.",
        ),
        ObjectiveAgentV520ModuleRecord(
            slice_label="V5.20.2",
            module_name="objective_agent_higher_consumption.py",
            version=OBJECTIVE_AGENT_HIGHER_CONSUMPTION_VERSION,
            purpose="Build higher/root workstream consumption context and provider request contract.",
        ),
        ObjectiveAgentV520ModuleRecord(
            slice_label="V5.20.3",
            module_name="objective_agent_higher_consumption_cycle.py",
            version=OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION,
            purpose="Run deterministic higher/root workstream consumption cycle.",
        ),
        ObjectiveAgentV520ModuleRecord(
            slice_label="V5.20.4",
            module_name="objective_agent_root_output.py",
            version=OBJECTIVE_AGENT_ROOT_OUTPUT_VERSION,
            purpose="Build deterministic higher/root output artifact from consumed higher/root state.",
        ),
    ]


def objective_agent_v5_20_boundary_summary() -> list[str]:
    return [
        "V5.20 validates multi-level information uphill.",
        "Lower child agents feed an intermediate workstream node.",
        "The intermediate node packetizes upward for its immediate parent.",
        "The higher/root node consumes immediate workstream packets only.",
        "The higher/root node can produce a deterministic root output artifact.",
        "The flow does not scrape grandchildren.",
        "The flow does not gather raw descendant leaf task internals.",
        "The flow does not globally flood context.",
        "No final file export is performed in V5.20.",
        "No live AI/provider call is required by the V5.20 freeze path.",
        "No network call is required by the V5.20 freeze path.",
        "No RuntimeTask creation is performed.",
        "No RuntimeTopology mutation is performed.",
        "No ObjectiveTree structural mutation is performed.",
        "No UI changes are required.",
        "No Artificial Judgment routing/control is performed.",
    ]


def run_objective_agent_v5_20_freeze_validation(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry] = None,
    higher_node_label: str = "Story Outline",
    workstream_node_label: str = "Character System",
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentV520FreezeReport]:
    inventory = build_objective_agent_v5_20_module_inventory()

    if registry is None:
        registry = make_objective_agent_registry()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return (
            registry,
            ObjectiveAgentV520FreezeReport(
                version=OBJECTIVE_AGENT_V5_20_FREEZE_VERSION,
                passed=False,
                tree_id="",
                higher_node_id="",
                higher_node_label=higher_node_label,
                workstream_node_id="",
                workstream_node_label=workstream_node_label,
                module_count=len(inventory),
                module_inventory=inventory,
                boundary_summary=objective_agent_v5_20_boundary_summary(),
                message="V5.20 freeze validation blocked: ObjectiveTree is missing.",
                blocking_flags=["missing_objective_tree"],
            ),
        )

    try:
        higher_node = _find_node_by_label(tree, higher_node_label)
    except ValueError:
        return (
            registry,
            ObjectiveAgentV520FreezeReport(
                version=OBJECTIVE_AGENT_V5_20_FREEZE_VERSION,
                passed=False,
                tree_id=_tree_id(tree),
                higher_node_id="",
                higher_node_label=higher_node_label,
                workstream_node_id="",
                workstream_node_label=workstream_node_label,
                module_count=len(inventory),
                module_inventory=inventory,
                boundary_summary=objective_agent_v5_20_boundary_summary(),
                message="V5.20 freeze validation blocked: higher/root node missing.",
                blocking_flags=["higher_node_label_missing"],
            ),
        )

    try:
        workstream_node = _find_node_by_label(tree, workstream_node_label)
    except ValueError:
        return (
            registry,
            ObjectiveAgentV520FreezeReport(
                version=OBJECTIVE_AGENT_V5_20_FREEZE_VERSION,
                passed=False,
                tree_id=_tree_id(tree),
                higher_node_id=higher_node.objective_node_id,
                higher_node_label=higher_node_label,
                workstream_node_id="",
                workstream_node_label=workstream_node_label,
                module_count=len(inventory),
                module_inventory=inventory,
                boundary_summary=objective_agent_v5_20_boundary_summary(),
                message="V5.20 freeze validation blocked: workstream node missing.",
                blocking_flags=["workstream_node_label_missing"],
            ),
        )

    higher_node_id = higher_node.objective_node_id
    workstream_node_id = workstream_node.objective_node_id

    warnings: list[str] = []
    blockers: list[str] = []

    registry, workstream_packet_report = run_any_node_upward_packet_bridge(
        tree=tree,
        registry=registry,
        selected_node_id=workstream_node_id,
        run_consumption_if_missing=True,
        prepare_missing_child_packets=True,
        request_id="v5_20_5_workstream_packet",
        started_at="2026-06-05T11:00:00+00:00",
        completed_at="2026-06-05T11:01:00+00:00",
    )

    warnings.extend(workstream_packet_report.warning_flags)
    blockers.extend(workstream_packet_report.blocking_flags)

    workstream_packet = latest_child_agent_output_packet_from_node(workstream_node)

    workstream_packet_visible = bool(
        workstream_packet is not None
        and workstream_packet.packet_id == workstream_packet_report.upward_packet_id
        and workstream_packet_report.upward_packet_id
    )

    workstream_readiness_report = build_workstream_packet_readiness_report(
        tree=tree,
        registry=registry,
        higher_node_id=higher_node_id,
        built_at="2026-06-05T11:02:00+00:00",
    )

    warnings.extend(workstream_readiness_report.warning_flags)
    blockers.extend(workstream_readiness_report.blocking_flags)

    higher_context = build_higher_consumption_context(
        tree=tree,
        registry=registry,
        higher_node_id=higher_node_id,
        request_id="v5_20_5_higher_context",
        built_at="2026-06-05T11:03:00+00:00",
    )

    warnings.extend(higher_context.warning_flags)
    blockers.extend(higher_context.blocking_flags)

    registry, higher_consumption_result = run_higher_root_workstream_consumption_cycle(
        tree=tree,
        registry=registry,
        higher_node_id=higher_node_id,
        request_id="v5_20_5_higher_consumption",
        started_at="2026-06-05T11:04:00+00:00",
        completed_at="2026-06-05T11:05:00+00:00",
    )

    warnings.extend(higher_consumption_result.warning_flags)
    blockers.extend(higher_consumption_result.blocking_flags)

    registry, root_output_result = build_root_output_artifact_for_higher_node(
        tree=tree,
        registry=registry,
        root_node_id=higher_node_id,
        request_id="v5_20_5_root_output",
        started_at="2026-06-05T11:06:00+00:00",
        completed_at="2026-06-05T11:07:00+00:00",
    )

    warnings.extend(root_output_result.warning_flags)
    blockers.extend(root_output_result.blocking_flags)

    registry_validation = validate_objective_agent_registry(registry)
    warnings.extend(registry_validation.warning_flags)
    blockers.extend(registry_validation.blocking_flags)

    metadata = getattr(higher_node, "metadata", {}) or {}
    node_payload = metadata.get(OBJECTIVE_AGENT_METADATA_KEY, {})

    if isinstance(node_payload, dict):
        node_payload["v5_20_freeze_version"] = OBJECTIVE_AGENT_V5_20_FREEZE_VERSION
        node_payload["v5_20_freeze_validated"] = True
        node_payload["workstream_readiness_version"] = (
            OBJECTIVE_AGENT_WORKSTREAM_READINESS_VERSION
        )
        node_payload["higher_consumption_version"] = (
            OBJECTIVE_AGENT_HIGHER_CONSUMPTION_VERSION
        )
        node_payload["higher_consumption_cycle_version"] = (
            OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION
        )
        node_payload["root_output_version"] = OBJECTIVE_AGENT_ROOT_OUTPUT_VERSION
        node_payload["v5_20_workstream_packet_bridged"] = (
            workstream_packet_report.bridged
        )
        node_payload["v5_20_workstream_packet_id"] = (
            workstream_packet_report.upward_packet_id
        )
        node_payload["v5_20_readiness_report_built"] = (
            workstream_readiness_report.built
        )
        node_payload["v5_20_higher_context_built"] = higher_context.built
        node_payload["v5_20_higher_consumption_ran"] = (
            higher_consumption_result.ran
        )
        node_payload["v5_20_root_output_built"] = root_output_result.built
        node_payload["v5_20_root_output_artifact_ref"] = (
            root_output_result.output_artifact_ref
        )
        metadata[OBJECTIVE_AGENT_METADATA_KEY] = node_payload
        higher_node.metadata = metadata

    node_payload = getattr(higher_node, "metadata", {}).get(
        OBJECTIVE_AGENT_METADATA_KEY,
        {},
    )

    node_metadata_refreshed = (
        isinstance(node_payload, dict)
        and node_payload.get("v5_20_freeze_version")
        == OBJECTIVE_AGENT_V5_20_FREEZE_VERSION
        and node_payload.get("v5_20_freeze_validated") is True
        and node_payload.get("v5_20_root_output_built") is True
    )

    passed = (
        workstream_packet_report.bridged
        and workstream_packet_visible
        and workstream_readiness_report.built
        and workstream_readiness_report.higher_consumption_ready
        and higher_context.built
        and len(higher_context.workstream_packet_inputs) >= 1
        and higher_consumption_result.ran
        and root_output_result.built
        and node_metadata_refreshed
        and registry_validation.is_valid
        and not blockers
    )

    return (
        registry,
        ObjectiveAgentV520FreezeReport(
            version=OBJECTIVE_AGENT_V5_20_FREEZE_VERSION,
            passed=passed,
            tree_id=_tree_id(tree),
            higher_node_id=higher_node_id,
            higher_node_label=_clean_text(getattr(higher_node, "label", "")),
            workstream_node_id=workstream_node_id,
            workstream_node_label=_clean_text(getattr(workstream_node, "label", "")),
            workstream_readiness_present=True,
            higher_consumption_contract_present=True,
            higher_consumption_cycle_present=True,
            root_output_present=True,
            workstream_packet_bridged=workstream_packet_report.bridged,
            workstream_packet_id=workstream_packet_report.upward_packet_id,
            workstream_packet_visible_on_workstream_node=workstream_packet_visible,
            readiness_report_built=workstream_readiness_report.built,
            immediate_workstream_count=(
                workstream_readiness_report.immediate_workstream_count
            ),
            ready_workstream_count=workstream_readiness_report.ready_workstream_count,
            missing_workstream_count=(
                workstream_readiness_report.missing_workstream_count
            ),
            higher_consumption_ready=(
                workstream_readiness_report.higher_consumption_ready
            ),
            higher_context_built=higher_context.built,
            higher_context_workstream_input_count=len(
                higher_context.workstream_packet_inputs
            ),
            higher_consumption_ran=higher_consumption_result.ran,
            consumed_workstream_packet_count=(
                higher_consumption_result.consumed_workstream_packet_count
            ),
            consumed_workstream_packet_ids=list(
                higher_consumption_result.consumed_workstream_packet_ids
            ),
            higher_artifact_ref=higher_consumption_result.latest_higher_artifact_ref,
            higher_output_ready_summary=(
                higher_consumption_result.higher_output_ready_summary
            ),
            root_output_built=root_output_result.built,
            root_output_artifact_ref=root_output_result.output_artifact_ref,
            root_output_summary=root_output_result.output_summary,
            root_output_source_workstream_packet_count=(
                root_output_result.source_workstream_packet_count
            ),
            root_output_source_workstream_labels=list(
                root_output_result.source_workstream_labels
            ),
            node_metadata_refreshed=node_metadata_refreshed,
            registry_valid=registry_validation.is_valid,
            registry_state_count=len(registry.states_by_node_id),
            module_count=len(inventory),
            module_inventory=inventory,
            workstream_packet_report=workstream_packet_report,
            workstream_readiness_report=workstream_readiness_report,
            higher_context=higher_context,
            higher_consumption_result=higher_consumption_result,
            root_output_result=root_output_result,
            boundary_summary=objective_agent_v5_20_boundary_summary(),
            message=(
                "V5.20 multi-level uphill flow freeze validation passed."
                if passed
                else "V5.20 multi-level uphill flow freeze validation failed."
            ),
            warning_flags=warnings,
            blocking_flags=blockers,
        ),
    )


def format_objective_agent_v5_20_freeze_report(
    report: ObjectiveAgentV520FreezeReport,
) -> str:
    lines = [
        "V5.20 MULTI-LEVEL UPHILL FLOW FREEZE REPORT",
        "===========================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Tree: {report.tree_id}",
        f"Higher/root node: {report.higher_node_label} [{report.higher_node_id}]",
        f"Workstream node: {report.workstream_node_label} [{report.workstream_node_id}]",
        "",
        "Core modules:",
        f"- Workstream readiness: {report.workstream_readiness_present}",
        f"- Higher/root consumption contract: {report.higher_consumption_contract_present}",
        f"- Higher/root consumption cycle: {report.higher_consumption_cycle_present}",
        f"- Root output artifact: {report.root_output_present}",
        "",
        "Multi-level uphill validation path:",
        f"- Workstream packet bridged: {report.workstream_packet_bridged}",
        f"- Workstream packet id: {report.workstream_packet_id}",
        f"- Workstream packet visible on workstream node: {report.workstream_packet_visible_on_workstream_node}",
        f"- Readiness report built: {report.readiness_report_built}",
        f"- Immediate workstreams: {report.immediate_workstream_count}",
        f"- Ready workstreams: {report.ready_workstream_count}",
        f"- Missing workstreams: {report.missing_workstream_count}",
        f"- Higher/root consumption ready: {report.higher_consumption_ready}",
        f"- Higher context built: {report.higher_context_built}",
        f"- Higher context workstream inputs: {report.higher_context_workstream_input_count}",
        f"- Higher/root consumption ran: {report.higher_consumption_ran}",
        f"- Consumed workstream packets: {report.consumed_workstream_packet_count}",
        f"- Higher artifact ref: {report.higher_artifact_ref}",
        f"- Root output built: {report.root_output_built}",
        f"- Root output artifact ref: {report.root_output_artifact_ref}",
        f"- Root output source workstream packets: {report.root_output_source_workstream_packet_count}",
        f"- Node metadata refreshed: {report.node_metadata_refreshed}",
        f"- Registry valid: {report.registry_valid}",
        f"- Registry state count: {report.registry_state_count}",
        f"- Module count: {report.module_count}",
    ]

    if report.higher_output_ready_summary:
        lines.extend(
            [
                "",
                "Higher/root output-ready summary:",
                report.higher_output_ready_summary,
            ]
        )

    if report.root_output_summary:
        lines.extend(["", "Root output summary:", report.root_output_summary])

    if report.root_output_source_workstream_labels:
        lines.extend(["", "Root output source workstreams:"])
        lines.extend(f"- {label}" for label in report.root_output_source_workstream_labels)

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.module_inventory:
        lines.extend(["", "V5.20 module inventory:"])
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