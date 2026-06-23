from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Optional

from objective_agent_child_question_route_execution import (
    OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_VERSION,
    execute_planned_child_question_routing_one_layer,
)
from objective_agent_child_question_route_preview import (
    OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_VERSION,
    build_planned_child_question_route_preview_report,
)
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_router import build_and_route_downhill_question
from objective_agent_downhill_propagation_plan import (
    build_downhill_propagation_plan_for_target_agent,
)
from objective_agent_leaf_execution_runtime import (
    OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_VERSION,
    execute_owner_leaf_tasks_one_layer,
)
from objective_agent_leaf_need_plan import build_leaf_need_plan_for_target_agent
from objective_agent_leaf_need_preview import (
    OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_VERSION,
    build_leaf_need_preview_report,
)
from objective_agent_leaf_need_realization import (
    OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_VERSION,
    realize_planned_leaf_needs_one_layer,
)
from objective_agent_leaf_result_consumption import (
    OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_VERSION,
    consume_owner_leaf_results_one_layer,
)
from objective_agent_leaf_task import make_objective_agent_leaf_task_registry
from objective_agent_plan_inspector import (
    OBJECTIVE_AGENT_PLAN_INSPECTOR_VERSION,
    build_plan_inspection_report_from_v522_plans,
)
from objective_agent_prerequisite_readiness import (
    OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_READY,
    OBJECTIVE_AGENT_PREREQUISITE_READINESS_VERSION,
    roll_up_prerequisite_readiness_from_execution_results,
)
from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
    OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION,
    build_bidirectional_growth_workflow_unit_from_v522_plans,
)
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
    build_question_response_strategy_for_target_agent,
)
from objective_agent_ready_uphill_answer import (
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_STATUS_BUILT,
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_VERSION,
    build_ready_workflow_uphill_answer_packet,
)
from objective_agent_ready_uphill_answer_consumption import (
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED,
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_VERSION,
    consume_ready_uphill_answer_at_parent,
)
from objective_agent_registry import make_objective_agent_registry
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.23.12
# BIDIRECTIONAL GROWTH WORKFLOW FREEZE
# ============================================================
#
# What this module does:
# - Freezes the V5.23 planned prerequisite execution chain.
# - Validates the bounded one-layer bidirectional workflow path:
#     plan visibility
#     child-question preview/routing
#     leaf preview/realization/execution/consumption
#     prerequisite readiness rollup
#     uphill answer
#     parent answer consumption
#
# Boundary:
# - Freeze/report validation only.
# - No UI.
# - No live Ollama/provider call.
# - No uncontrolled recursive execution.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No Artificial Judgment routing/control.


OBJECTIVE_AGENT_V5_23_FREEZE_VERSION = (
    "v5_23_12_bidirectional_growth_workflow_freeze"
)


@dataclass(frozen=True)
class ObjectiveAgentV523ModuleRecord:
    slice_label: str
    module_name: str
    version: str
    purpose: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV523FreezeReport:
    version: str
    passed: bool

    parent_node_label: str
    target_node_label: str

    workflow_id: str = ""
    workflow_ready: bool = False
    workflow_status: str = ""

    plan_inspection_built: bool = False
    child_route_preview_built: bool = False
    child_routes_executed: bool = False

    leaf_preview_built: bool = False
    leaf_realized: bool = False
    leaf_executed: bool = False
    leaf_consumed: bool = False

    readiness_rolled_up: bool = False
    readiness_status: str = ""
    ready_answer_built: bool = False
    parent_consumed_answer: bool = False

    routed_child_question_count: int = 0
    realized_leaf_count: int = 0
    executed_leaf_count: int = 0
    consumed_leaf_count: int = 0
    consumed_parent_answer_count: int = 0

    tree_structure_unchanged: bool = False
    no_runtime_task_created: bool = True
    no_runtime_topology_mutated: bool = True
    no_objective_tree_structure_mutated: bool = True
    no_recursive_execution_started: bool = True
    no_live_provider_call: bool = True
    no_judgment_control: bool = True

    module_inventory_count: int = 0
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def _find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    if not matches:
        raise AssertionError(f"Missing node label: {label}")

    return matches[0]


def _child_ids_snapshot(tree) -> dict[str, list[str]]:
    return {
        node_id: list(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }


def build_objective_agent_v5_23_module_inventory() -> list[ObjectiveAgentV523ModuleRecord]:
    return [
        ObjectiveAgentV523ModuleRecord(
            slice_label="V5.23.1",
            module_name="objective_agent_prerequisite_runtime.py",
            version=OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION,
            purpose="Bidirectional workflow/prerequisite contract.",
        ),
        ObjectiveAgentV523ModuleRecord(
            slice_label="V5.23.2",
            module_name="objective_agent_plan_inspector.py",
            version=OBJECTIVE_AGENT_PLAN_INSPECTOR_VERSION,
            purpose="Plan inspection/report layer.",
        ),
        ObjectiveAgentV523ModuleRecord(
            slice_label="V5.23.3",
            module_name="objective_agent_child_question_route_preview.py",
            version=OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_VERSION,
            purpose="Preview planned child-question routes.",
        ),
        ObjectiveAgentV523ModuleRecord(
            slice_label="V5.23.4",
            module_name="objective_agent_child_question_route_execution.py",
            version=OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_VERSION,
            purpose="Execute planned child-question routing one layer down.",
        ),
        ObjectiveAgentV523ModuleRecord(
            slice_label="V5.23.5",
            module_name="objective_agent_leaf_need_preview.py",
            version=OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_VERSION,
            purpose="Preview planned leaf needs.",
        ),
        ObjectiveAgentV523ModuleRecord(
            slice_label="V5.23.6",
            module_name="objective_agent_leaf_need_realization.py",
            version=OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_VERSION,
            purpose="Realize planned leaf needs into direct leaf tasks.",
        ),
        ObjectiveAgentV523ModuleRecord(
            slice_label="V5.23.7",
            module_name="objective_agent_leaf_execution_runtime.py",
            version=OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_VERSION,
            purpose="Execute realized leaf tasks and capture results.",
        ),
        ObjectiveAgentV523ModuleRecord(
            slice_label="V5.23.8",
            module_name="objective_agent_leaf_result_consumption.py",
            version=OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_VERSION,
            purpose="Consume completed leaf results into the owning agent.",
        ),
        ObjectiveAgentV523ModuleRecord(
            slice_label="V5.23.9",
            module_name="objective_agent_prerequisite_readiness.py",
            version=OBJECTIVE_AGENT_PREREQUISITE_READINESS_VERSION,
            purpose="Roll prerequisite results back into workflow readiness.",
        ),
        ObjectiveAgentV523ModuleRecord(
            slice_label="V5.23.10",
            module_name="objective_agent_ready_uphill_answer.py",
            version=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_VERSION,
            purpose="Build uphill answer after prerequisite readiness.",
        ),
        ObjectiveAgentV523ModuleRecord(
            slice_label="V5.23.11",
            module_name="objective_agent_ready_uphill_answer_consumption.py",
            version=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_VERSION,
            purpose="Parent consumes ready uphill answer.",
        ),
    ]


def objective_agent_v5_23_boundary_summary() -> list[str]:
    return [
        "V5.23 freezes the bounded bidirectional growth workflow.",
        "It bridges V5.22 non-executing prerequisite plans into controlled one-layer prerequisite execution.",
        "It can inspect plans before execution.",
        "It can preview and route planned child questions one layer down.",
        "It can preview, realize, execute, and consume direct leaf work.",
        "It can roll completed prerequisite work back into workflow readiness.",
        "It can build an uphill answer once prerequisites are ready.",
        "It can let the parent consume the ready uphill answer.",
        "It does not perform uncontrolled recursive execution.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
    ]


def run_objective_agent_v5_23_freeze_validation(
    *,
    parent_node_label: str = "Story Outline",
    target_node_label: str = "Character System",
) -> tuple[object, object, object, ObjectiveAgentV523FreezeReport]:
    tree = build_default_novel_objective_tree_static()
    parent_node = _find_node_by_label(tree, parent_node_label)
    target_node = _find_node_by_label(tree, target_node_label)

    structure_before = _child_ids_snapshot(tree)

    registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    registry, build_result, route_result = build_and_route_downhill_question(
        tree=tree,
        registry=registry,
        source_node_id=parent_node.objective_node_id,
        target_node_id=target_node.objective_node_id,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_text=(
            "Execute bounded prerequisite work, answer uphill, and let the "
            "parent consume the answer."
        ),
        reason="V5.23.12 freezes the bidirectional growth workflow.",
        requested_output="Complete the bounded V5.23 workflow without recursion.",
        context_summary="Freeze validation for planned prerequisite execution.",
        question_id="v5_23_12_freeze_parent_question",
        created_at="2026-06-05T18:20:00+00:00",
        routed_at="2026-06-05T18:21:00+00:00",
    )

    if not build_result.built:
        blocking_flags.append("initial_question_build_failed")

    if not route_result.routed:
        blocking_flags.append("initial_question_route_failed")

    child_strategy = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=target_node.objective_node_id,
        selected_question_id="v5_23_12_freeze_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-05T18:22:00+00:00",
    )

    if not child_strategy.built:
        blocking_flags.append("child_question_strategy_failed")

    child_plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=target_node.objective_node_id,
        selected_question_id="v5_23_12_freeze_parent_question",
        plan_id="v5_23_12_child_question_plan",
        built_at="2026-06-05T18:23:00+00:00",
    )

    if not child_plan_result.built or child_plan_result.plan is None:
        blocking_flags.append("child_question_plan_failed")

    leaf_strategy = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=target_node.objective_node_id,
        selected_question_id="v5_23_12_freeze_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
        built_at="2026-06-05T18:24:00+00:00",
    )

    if not leaf_strategy.built:
        blocking_flags.append("leaf_strategy_failed")

    leaf_plan_result = build_leaf_need_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=target_node.objective_node_id,
        selected_question_id="v5_23_12_freeze_parent_question",
        plan_id="v5_23_12_leaf_need_plan",
        built_at="2026-06-05T18:25:00+00:00",
    )

    if not leaf_plan_result.built or leaf_plan_result.plan is None:
        blocking_flags.append("leaf_need_plan_failed")

    if blocking_flags:
        report = ObjectiveAgentV523FreezeReport(
            version=OBJECTIVE_AGENT_V5_23_FREEZE_VERSION,
            passed=False,
            parent_node_label=parent_node_label,
            target_node_label=target_node_label,
            tree_structure_unchanged=_child_ids_snapshot(tree) == structure_before,
            module_inventory_count=len(build_objective_agent_v5_23_module_inventory()),
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        )
        return tree, registry, leaf_registry, report

    workflow = build_bidirectional_growth_workflow_unit_from_v522_plans(
        child_question_plan=child_plan_result.plan,
        leaf_need_plan=leaf_plan_result.plan,
        workflow_id="v5_23_12_freeze_workflow",
        created_at="2026-06-05T18:26:00+00:00",
    )

    plan_inspection = build_plan_inspection_report_from_v522_plans(
        child_question_plan=child_plan_result.plan,
        leaf_need_plan=leaf_plan_result.plan,
        workflow_id="v5_23_12_freeze_workflow",
        created_at="2026-06-05T18:27:00+00:00",
    )

    child_preview = build_planned_child_question_route_preview_report(
        tree=tree,
        plan=child_plan_result.plan,
        preview_report_id="v5_23_12_child_route_preview",
    )

    registry, child_route_execution = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=child_plan_result.plan,
        execution_id="v5_23_12_child_route_execution",
        preview_report_id="v5_23_12_child_route_preview_for_execution",
        routed_at="2026-06-05T18:28:00+00:00",
    )

    leaf_preview = build_leaf_need_preview_report(
        tree=tree,
        plan=leaf_plan_result.plan,
        preview_report_id="v5_23_12_leaf_preview",
    )

    registry, leaf_registry, leaf_realization = realize_planned_leaf_needs_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        plan=leaf_plan_result.plan,
        realization_id="v5_23_12_leaf_realization",
        preview_report_id="v5_23_12_leaf_preview_for_realization",
        created_at="2026-06-05T18:29:00+00:00",
        refreshed_at="2026-06-05T18:30:00+00:00",
    )

    leaf_task_id = (
        leaf_realization.created_leaf_task_ids[0]
        if leaf_realization.created_leaf_task_ids
        else ""
    )

    registry, leaf_registry, leaf_execution = execute_owner_leaf_tasks_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=target_node.objective_node_id,
        leaf_task_ids=[leaf_task_id] if leaf_task_id else [],
        execution_id="v5_23_12_leaf_execution",
        executed_at="2026-06-05T18:31:00+00:00",
    )

    registry, leaf_registry, leaf_consumption = consume_owner_leaf_results_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=target_node.objective_node_id,
        leaf_task_ids=[leaf_task_id] if leaf_task_id else [],
        consumption_id="v5_23_12_leaf_consumption",
        consumed_at="2026-06-05T18:32:00+00:00",
        refreshed_at="2026-06-05T18:33:00+00:00",
    )

    readiness = roll_up_prerequisite_readiness_from_execution_results(
        workflow=workflow,
        child_route_result=child_route_execution,
        leaf_consumption_result=leaf_consumption,
        rollup_id="v5_23_12_readiness_rollup",
    )

    ready_workflow = readiness.updated_workflow

    registry, ready_answer = build_ready_workflow_uphill_answer_packet(
        tree=tree,
        registry=registry,
        workflow=ready_workflow,
        readiness_result=readiness,
        answer_id="v5_23_12_ready_uphill_answer",
        answer_packet_id="v5_23_12_ready_uphill_answer_packet",
        built_at="2026-06-05T18:34:00+00:00",
        answered_at="2026-06-05T18:35:00+00:00",
    )

    registry, parent_consumption = consume_ready_uphill_answer_at_parent(
        tree=tree,
        registry=registry,
        workflow=ready_workflow,
        ready_answer_result=ready_answer,
        consumption_id="v5_23_12_parent_consumes_ready_answer",
        consumed_at="2026-06-05T18:36:00+00:00",
    )

    tree_structure_unchanged = _child_ids_snapshot(tree) == structure_before

    checks = [
        plan_inspection.built,
        child_preview.built,
        child_route_execution.executed,
        leaf_preview.built,
        leaf_realization.realized,
        leaf_execution.executed,
        leaf_consumption.consumed,
        readiness.rolled_up,
        readiness.status == OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_READY,
        ready_workflow is not None,
        ready_workflow.status == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
        ready_answer.built,
        ready_answer.status == OBJECTIVE_AGENT_READY_UPHILL_ANSWER_STATUS_BUILT,
        parent_consumption.consumed,
        parent_consumption.status == (
            OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
        ),
        tree_structure_unchanged,
    ]

    boundary_checks = [
        not child_route_execution.creates_runtime_tasks,
        not child_route_execution.mutates_runtime_topology,
        not child_route_execution.mutates_objective_tree,
        not child_route_execution.recursively_executes_children,
        not leaf_realization.creates_runtime_tasks,
        not leaf_realization.mutates_runtime_topology,
        not leaf_realization.mutates_objective_tree_structure,
        not leaf_execution.creates_runtime_tasks,
        not leaf_execution.mutates_runtime_topology,
        not leaf_execution.mutates_objective_tree_structure,
        not leaf_execution.recursive_execution_started,
        not leaf_consumption.creates_runtime_tasks,
        not leaf_consumption.mutates_runtime_topology,
        not leaf_consumption.mutates_objective_tree_structure,
        not readiness.creates_runtime_tasks,
        not readiness.mutates_runtime_topology,
        not readiness.mutates_objective_tree_structure,
        not readiness.recursive_execution_started,
        not ready_answer.creates_runtime_tasks,
        not ready_answer.mutates_runtime_topology,
        not ready_answer.mutates_objective_tree_structure,
        not ready_answer.recursive_execution_started,
        not parent_consumption.creates_runtime_tasks,
        not parent_consumption.mutates_runtime_topology,
        not parent_consumption.mutates_objective_tree_structure,
        not parent_consumption.recursive_execution_started,
    ]

    if not all(checks):
        blocking_flags.append("v5_23_freeze_chain_check_failed")

    if not all(boundary_checks):
        blocking_flags.append("v5_23_freeze_boundary_check_failed")

    warning_flags.extend(plan_inspection.warning_flags)
    warning_flags.extend(child_preview.warning_flags)
    warning_flags.extend(child_route_execution.warning_flags)
    warning_flags.extend(leaf_preview.warning_flags)
    warning_flags.extend(leaf_realization.warning_flags)
    warning_flags.extend(leaf_execution.warning_flags)
    warning_flags.extend(leaf_consumption.warning_flags)
    warning_flags.extend(readiness.warning_flags)
    warning_flags.extend(ready_answer.warning_flags)
    warning_flags.extend(parent_consumption.warning_flags)

    blocking_flags.extend(plan_inspection.blocking_flags)
    blocking_flags.extend(child_preview.blocking_flags)
    blocking_flags.extend(child_route_execution.blocking_flags)
    blocking_flags.extend(leaf_preview.blocking_flags)
    blocking_flags.extend(leaf_realization.blocking_flags)
    blocking_flags.extend(leaf_execution.blocking_flags)
    blocking_flags.extend(leaf_consumption.blocking_flags)
    blocking_flags.extend(readiness.blocking_flags)
    blocking_flags.extend(ready_answer.blocking_flags)
    blocking_flags.extend(parent_consumption.blocking_flags)

    passed = bool(all(checks) and all(boundary_checks) and not blocking_flags)

    report = ObjectiveAgentV523FreezeReport(
        version=OBJECTIVE_AGENT_V5_23_FREEZE_VERSION,
        passed=passed,
        parent_node_label=parent_node.label,
        target_node_label=target_node.label,
        workflow_id=ready_workflow.workflow_id if ready_workflow is not None else "",
        workflow_ready=(
            bool(ready_workflow.ready_to_answer_uphill)
            if ready_workflow is not None
            else False
        ),
        workflow_status=ready_workflow.status if ready_workflow is not None else "",
        plan_inspection_built=plan_inspection.built,
        child_route_preview_built=child_preview.built,
        child_routes_executed=child_route_execution.executed,
        leaf_preview_built=leaf_preview.built,
        leaf_realized=leaf_realization.realized,
        leaf_executed=leaf_execution.executed,
        leaf_consumed=leaf_consumption.consumed,
        readiness_rolled_up=readiness.rolled_up,
        readiness_status=readiness.status,
        ready_answer_built=ready_answer.built,
        parent_consumed_answer=parent_consumption.consumed,
        routed_child_question_count=child_route_execution.routed_route_count,
        realized_leaf_count=leaf_realization.realized_leaf_count,
        executed_leaf_count=leaf_execution.executed_leaf_count,
        consumed_leaf_count=leaf_consumption.consumed_leaf_count,
        consumed_parent_answer_count=parent_consumption.consumed_answer_count,
        tree_structure_unchanged=tree_structure_unchanged,
        no_runtime_task_created=all(
            [
                not child_route_execution.creates_runtime_tasks,
                not leaf_realization.creates_runtime_tasks,
                not leaf_execution.creates_runtime_tasks,
                not leaf_consumption.creates_runtime_tasks,
                not readiness.creates_runtime_tasks,
                not ready_answer.creates_runtime_tasks,
                not parent_consumption.creates_runtime_tasks,
            ]
        ),
        no_runtime_topology_mutated=all(
            [
                not child_route_execution.mutates_runtime_topology,
                not leaf_realization.mutates_runtime_topology,
                not leaf_execution.mutates_runtime_topology,
                not leaf_consumption.mutates_runtime_topology,
                not readiness.mutates_runtime_topology,
                not ready_answer.mutates_runtime_topology,
                not parent_consumption.mutates_runtime_topology,
            ]
        ),
        no_objective_tree_structure_mutated=all(
            [
                tree_structure_unchanged,
                not child_route_execution.mutates_objective_tree,
                not leaf_realization.mutates_objective_tree_structure,
                not leaf_execution.mutates_objective_tree_structure,
                not leaf_consumption.mutates_objective_tree_structure,
                not readiness.mutates_objective_tree_structure,
                not ready_answer.mutates_objective_tree_structure,
                not parent_consumption.mutates_objective_tree_structure,
            ]
        ),
        no_recursive_execution_started=all(
            [
                not child_route_execution.recursively_executes_children,
                not leaf_realization.recursive_execution_started,
                not leaf_execution.recursive_execution_started,
                not leaf_consumption.recursive_execution_started,
                not readiness.recursive_execution_started,
                not ready_answer.recursive_execution_started,
                not parent_consumption.recursive_execution_started,
            ]
        ),
        no_live_provider_call=all(
            [
                not leaf_realization.calls_live_provider,
                not leaf_execution.calls_live_provider,
                not leaf_consumption.calls_live_provider,
                not readiness.calls_live_provider,
                not ready_answer.calls_live_provider,
                not parent_consumption.calls_live_provider,
            ]
        ),
        no_judgment_control=all(
            [
                not child_route_execution.judgment_control_enabled,
                not leaf_realization.judgment_control_enabled,
                not leaf_execution.judgment_control_enabled,
                not leaf_consumption.judgment_control_enabled,
                not readiness.judgment_control_enabled,
                not ready_answer.judgment_control_enabled,
                not parent_consumption.judgment_control_enabled,
            ]
        ),
        module_inventory_count=len(build_objective_agent_v5_23_module_inventory()),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )

    return tree, registry, leaf_registry, report


def format_objective_agent_v5_23_freeze_report(
    report: ObjectiveAgentV523FreezeReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT V5.23 FREEZE REPORT",
        "===================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Parent: {report.parent_node_label}",
        f"Target: {report.target_node_label}",
        f"Workflow: {report.workflow_id}",
        f"Workflow ready: {report.workflow_ready}",
        f"Workflow status: {report.workflow_status}",
        "",
        "Workflow chain:",
        f"- Plan inspection built: {report.plan_inspection_built}",
        f"- Child route preview built: {report.child_route_preview_built}",
        f"- Child routes executed: {report.child_routes_executed}",
        f"- Leaf preview built: {report.leaf_preview_built}",
        f"- Leaf realized: {report.leaf_realized}",
        f"- Leaf executed: {report.leaf_executed}",
        f"- Leaf consumed: {report.leaf_consumed}",
        f"- Readiness rolled up: {report.readiness_rolled_up}",
        f"- Readiness status: {report.readiness_status}",
        f"- Ready answer built: {report.ready_answer_built}",
        f"- Parent consumed answer: {report.parent_consumed_answer}",
        "",
        "Counts:",
        f"- Routed child questions: {report.routed_child_question_count}",
        f"- Realized leaves: {report.realized_leaf_count}",
        f"- Executed leaves: {report.executed_leaf_count}",
        f"- Consumed leaves: {report.consumed_leaf_count}",
        f"- Parent consumed answers: {report.consumed_parent_answer_count}",
        f"- V5.23 module inventory count: {report.module_inventory_count}",
        "",
        "Protected boundaries:",
        f"- Tree structure unchanged: {report.tree_structure_unchanged}",
        f"- No RuntimeTask created: {report.no_runtime_task_created}",
        f"- No RuntimeTopology mutation: {report.no_runtime_topology_mutated}",
        f"- No ObjectiveTree structural mutation: {report.no_objective_tree_structure_mutated}",
        f"- No recursive execution: {report.no_recursive_execution_started}",
        f"- No live provider call: {report.no_live_provider_call}",
        f"- No Judgment control: {report.no_judgment_control}",
    ]

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()