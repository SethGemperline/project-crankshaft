from __future__ import annotations

from dataclasses import asdict, dataclass, field

from objective_agent_child_answer_consumption_runtime import (
    OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_VERSION,
    consume_child_answer_packets_at_asking_node,
)
from objective_agent_child_answer_packet_runtime import (
    OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_VERSION,
    build_child_answer_packets_for_pending_contexts,
)
from objective_agent_child_question_answer_context import (
    OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_VERSION,
    build_pending_child_question_answer_context_report,
)
from objective_agent_child_question_completion import (
    OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_VERSION,
    build_child_question_completion_contract_report,
)
from objective_agent_child_question_prerequisite_completion import (
    OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_STATUS_READY,
    OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_VERSION,
    complete_child_question_prerequisites_from_consumed_answers,
)
from objective_agent_child_question_route_execution import (
    OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_VERSION,
    execute_planned_child_question_routing_one_layer,
)
from objective_agent_downhill_propagation_plan import (
    build_downhill_propagation_plan_for_target_agent,
)
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_router import build_and_route_downhill_question
from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
    build_bidirectional_growth_workflow_unit_from_v522_plans,
)
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
    build_question_response_strategy_for_target_agent,
)
from objective_agent_registry import make_objective_agent_registry
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.24.6
# CHILD QUESTION COMPLETION FREEZE
# ============================================================
#
# What this module does:
# - Freezes the routed child-question prerequisite completion chain.
# - Proves that child-question prerequisites complete only after:
#     route planned child question
#     -> build completion target
#     -> load pending child answer context
#     -> child builds answer packet
#     -> asking node consumes child answer
#     -> prerequisite completion rollup
#
# Boundary:
# - Freeze/report validation only.
# - No UI.
# - No live Ollama/provider call.
# - No leaf task creation/execution/consumption.
# - No original parent uphill answer generation.
# - No original parent answer consumption.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No uncontrolled recursive execution.
# - No Artificial Judgment routing/control.


OBJECTIVE_AGENT_V5_24_CHILD_QUESTION_FREEZE_VERSION = (
    "v5_24_6_child_question_completion_freeze"
)


@dataclass(frozen=True)
class ObjectiveAgentV524ChildQuestionModuleRecord:
    slice_label: str
    module_name: str
    version: str
    purpose: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV524ChildQuestionFreezeReport:
    version: str
    passed: bool

    parent_node_label: str
    asking_node_label: str

    workflow_id: str = ""
    workflow_status: str = ""
    workflow_ready: bool = False

    child_route_executed: bool = False
    completion_contract_built: bool = False
    answer_contexts_built: bool = False
    child_answers_built: bool = False
    child_answers_consumed: bool = False
    child_prerequisites_completed: bool = False

    routed_child_question_count: int = 0
    completion_target_count: int = 0
    answer_context_count: int = 0
    child_answer_packet_count: int = 0
    consumed_child_answer_count: int = 0
    completed_child_prerequisite_count: int = 0

    ready_to_answer_uphill_before_completion: bool = False
    ready_to_answer_uphill_after_completion: bool = False

    tree_structure_unchanged: bool = False
    no_leaf_work: bool = True
    no_original_parent_uphill_answer: bool = True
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


def build_objective_agent_v5_24_child_question_module_inventory() -> list[
    ObjectiveAgentV524ChildQuestionModuleRecord
]:
    return [
        ObjectiveAgentV524ChildQuestionModuleRecord(
            slice_label="V5.24.1",
            module_name="objective_agent_child_question_completion.py",
            version=OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_VERSION,
            purpose="Define routed child-question completion targets.",
        ),
        ObjectiveAgentV524ChildQuestionModuleRecord(
            slice_label="V5.24.2",
            module_name="objective_agent_child_question_answer_context.py",
            version=OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_VERSION,
            purpose="Load pending routed child questions as answer contexts.",
        ),
        ObjectiveAgentV524ChildQuestionModuleRecord(
            slice_label="V5.24.3",
            module_name="objective_agent_child_answer_packet_runtime.py",
            version=OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_VERSION,
            purpose="Build child answer packets for routed questions.",
        ),
        ObjectiveAgentV524ChildQuestionModuleRecord(
            slice_label="V5.24.4",
            module_name="objective_agent_child_answer_consumption_runtime.py",
            version=OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_VERSION,
            purpose="Asking node consumes child answer packets.",
        ),
        ObjectiveAgentV524ChildQuestionModuleRecord(
            slice_label="V5.24.5",
            module_name="objective_agent_child_question_prerequisite_completion.py",
            version=OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_VERSION,
            purpose="Complete child-question prerequisites after answer consumption.",
        ),
    ]


def objective_agent_v5_24_child_question_boundary_summary() -> list[str]:
    return [
        "V5.24.6 freezes the routed child-question prerequisite completion chain.",
        "It proves planned child questions route to immediate children.",
        "It proves routed child questions become completion targets.",
        "It proves child pending questions become answer contexts.",
        "It proves children can build answer packets for routed questions.",
        "It proves the asking node can consume child answer packets.",
        "It proves child-question prerequisites complete after asking-node consumption.",
        "It proves the workflow can become ready_to_answer_uphill from consumed child answers.",
        "It does not create leaf tasks.",
        "It does not execute leaf tasks.",
        "It does not consume leaf results.",
        "It does not build the original parent uphill answer.",
        "It does not consume an original parent uphill answer.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start uncontrolled recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
    ]


def run_objective_agent_v5_24_child_question_freeze_validation(
    *,
    parent_node_label: str = "Story Outline",
    asking_node_label: str = "Character System",
) -> tuple[object, object, ObjectiveAgentV524ChildQuestionFreezeReport]:
    tree = build_default_novel_objective_tree_static()
    parent_node = _find_node_by_label(tree, parent_node_label)
    asking_node = _find_node_by_label(tree, asking_node_label)

    structure_before = _child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    registry, build_result, route_result = build_and_route_downhill_question(
        tree=tree,
        registry=registry,
        source_node_id=parent_node.objective_node_id,
        target_node_id=asking_node.objective_node_id,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_text=(
            "Ask child character nodes, consume their answers, and complete "
            "child-question prerequisites."
        ),
        reason="V5.24.6 freezes the child-question prerequisite completion workflow.",
        requested_output="Complete child-question prerequisites without leaf work or original parent answer.",
        context_summary="Child-question freeze validation.",
        question_id="v5_24_6_child_question_freeze_parent_question",
        created_at="2026-06-05T20:20:00+00:00",
        routed_at="2026-06-05T20:21:00+00:00",
    )

    if not build_result.built:
        blocking_flags.append("initial_question_build_failed")

    if not route_result.routed:
        blocking_flags.append("initial_question_route_failed")

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=asking_node.objective_node_id,
        selected_question_id="v5_24_6_child_question_freeze_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-05T20:22:00+00:00",
    )

    if not strategy_result.built:
        blocking_flags.append("child_question_strategy_failed")

    plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=asking_node.objective_node_id,
        selected_question_id="v5_24_6_child_question_freeze_parent_question",
        plan_id="v5_24_6_child_question_plan",
        built_at="2026-06-05T20:23:00+00:00",
    )

    if not plan_result.built or plan_result.plan is None:
        blocking_flags.append("child_question_plan_failed")

    if blocking_flags:
        report = ObjectiveAgentV524ChildQuestionFreezeReport(
            version=OBJECTIVE_AGENT_V5_24_CHILD_QUESTION_FREEZE_VERSION,
            passed=False,
            parent_node_label=parent_node_label,
            asking_node_label=asking_node_label,
            tree_structure_unchanged=_child_ids_snapshot(tree) == structure_before,
            module_inventory_count=len(
                build_objective_agent_v5_24_child_question_module_inventory()
            ),
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        )
        return tree, registry, report

    workflow = build_bidirectional_growth_workflow_unit_from_v522_plans(
        child_question_plan=plan_result.plan,
        workflow_id="v5_24_6_child_question_freeze_workflow",
        created_at="2026-06-05T20:24:00+00:00",
    )

    ready_before = workflow.ready_to_answer_uphill

    registry, route_execution = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=plan_result.plan,
        execution_id="v5_24_6_child_route_execution",
        preview_report_id="v5_24_6_child_route_preview",
        routed_at="2026-06-05T20:25:00+00:00",
    )

    completion_contract = build_child_question_completion_contract_report(
        tree=tree,
        registry=registry,
        route_execution_result=route_execution,
        report_id="v5_24_6_child_question_completion_contract",
    )

    answer_contexts = build_pending_child_question_answer_context_report(
        tree=tree,
        registry=registry,
        completion_report=completion_contract,
        report_id="v5_24_6_pending_child_question_answer_context",
    )

    registry, child_answers = build_child_answer_packets_for_pending_contexts(
        tree=tree,
        registry=registry,
        answer_context_report=answer_contexts,
        result_id="v5_24_6_child_answer_packet_runtime",
        answer_packet_id_prefix="v5_24_6_child_answer_packet",
        built_at="2026-06-05T20:26:00+00:00",
        answered_at="2026-06-05T20:27:00+00:00",
    )

    registry, child_answer_consumption = consume_child_answer_packets_at_asking_node(
        tree=tree,
        registry=registry,
        child_answer_result=child_answers,
        result_id="v5_24_6_child_answer_consumption_runtime",
    )

    prerequisite_completion = complete_child_question_prerequisites_from_consumed_answers(
        workflow=workflow,
        child_answer_consumption_result=child_answer_consumption,
        result_id="v5_24_6_child_question_prerequisite_completion",
    )

    updated_workflow = prerequisite_completion.updated_workflow

    checks = [
        route_execution.executed,
        completion_contract.built,
        answer_contexts.built,
        child_answers.built,
        child_answer_consumption.consumed,
        prerequisite_completion.completed,
        prerequisite_completion.status
        == OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_STATUS_READY,
        updated_workflow is not None,
        updated_workflow.status == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
        updated_workflow.ready_to_answer_uphill,
    ]

    tree_structure_unchanged = _child_ids_snapshot(tree) == structure_before

    boundary_checks = [
        not route_execution.creates_runtime_tasks,
        not route_execution.mutates_runtime_topology,
        not route_execution.mutates_objective_tree,
        not route_execution.recursively_executes_children,
        not completion_contract.creates_runtime_tasks,
        not completion_contract.mutates_runtime_topology,
        not completion_contract.mutates_objective_tree_structure,
        not completion_contract.recursive_execution_started,
        not answer_contexts.creates_runtime_tasks,
        not answer_contexts.mutates_runtime_topology,
        not answer_contexts.mutates_objective_tree_structure,
        not answer_contexts.recursive_execution_started,
        not child_answers.creates_runtime_tasks,
        not child_answers.mutates_runtime_topology,
        not child_answers.mutates_objective_tree_structure,
        not child_answers.recursive_execution_started,
        not child_answer_consumption.creates_runtime_tasks,
        not child_answer_consumption.mutates_runtime_topology,
        not child_answer_consumption.mutates_objective_tree_structure,
        not child_answer_consumption.recursive_execution_started,
        not prerequisite_completion.creates_runtime_tasks,
        not prerequisite_completion.mutates_runtime_topology,
        not prerequisite_completion.mutates_objective_tree_structure,
        not prerequisite_completion.recursive_execution_started,
    ]

    warning_flags.extend(route_execution.warning_flags)
    warning_flags.extend(completion_contract.warning_flags)
    warning_flags.extend(answer_contexts.warning_flags)
    warning_flags.extend(child_answers.warning_flags)
    warning_flags.extend(child_answer_consumption.warning_flags)
    warning_flags.extend(prerequisite_completion.warning_flags)

    blocking_flags.extend(route_execution.blocking_flags)
    blocking_flags.extend(completion_contract.blocking_flags)
    blocking_flags.extend(answer_contexts.blocking_flags)
    blocking_flags.extend(child_answers.blocking_flags)
    blocking_flags.extend(child_answer_consumption.blocking_flags)
    blocking_flags.extend(prerequisite_completion.blocking_flags)

    if not all(checks):
        blocking_flags.append("v5_24_child_question_freeze_chain_check_failed")

    if not all(boundary_checks):
        blocking_flags.append("v5_24_child_question_freeze_boundary_check_failed")

    passed = bool(all(checks) and all(boundary_checks) and not blocking_flags)

    report = ObjectiveAgentV524ChildQuestionFreezeReport(
        version=OBJECTIVE_AGENT_V5_24_CHILD_QUESTION_FREEZE_VERSION,
        passed=passed,
        parent_node_label=parent_node.label,
        asking_node_label=asking_node.label,
        workflow_id=updated_workflow.workflow_id if updated_workflow is not None else "",
        workflow_status=updated_workflow.status if updated_workflow is not None else "",
        workflow_ready=(
            bool(updated_workflow.ready_to_answer_uphill)
            if updated_workflow is not None
            else False
        ),
        child_route_executed=route_execution.executed,
        completion_contract_built=completion_contract.built,
        answer_contexts_built=answer_contexts.built,
        child_answers_built=child_answers.built,
        child_answers_consumed=child_answer_consumption.consumed,
        child_prerequisites_completed=prerequisite_completion.completed,
        routed_child_question_count=route_execution.routed_route_count,
        completion_target_count=completion_contract.completion_target_count,
        answer_context_count=answer_contexts.answer_context_count,
        child_answer_packet_count=child_answers.built_answer_count,
        consumed_child_answer_count=child_answer_consumption.consumed_answer_count,
        completed_child_prerequisite_count=(
            prerequisite_completion.completed_prerequisite_count
        ),
        ready_to_answer_uphill_before_completion=ready_before,
        ready_to_answer_uphill_after_completion=(
            prerequisite_completion.ready_to_answer_uphill_after
        ),
        tree_structure_unchanged=tree_structure_unchanged,
        no_leaf_work=all(
            [
                not completion_contract.creates_leaf_tasks,
                not answer_contexts.creates_leaf_tasks,
                not child_answers.creates_leaf_tasks,
                not child_answer_consumption.creates_leaf_tasks,
                not prerequisite_completion.creates_leaf_tasks,
                not prerequisite_completion.executes_leaf_tasks,
                not prerequisite_completion.consumes_leaf_results,
            ]
        ),
        no_original_parent_uphill_answer=all(
            [
                not completion_contract.builds_original_parent_uphill_answer,
                not answer_contexts.builds_original_parent_uphill_answer,
                not child_answers.builds_original_parent_uphill_answer,
                not child_answer_consumption.builds_original_parent_uphill_answer,
                not prerequisite_completion.builds_original_parent_uphill_answer,
                not prerequisite_completion.consumes_original_parent_uphill_answer,
            ]
        ),
        no_runtime_task_created=all(
            [
                not route_execution.creates_runtime_tasks,
                not completion_contract.creates_runtime_tasks,
                not answer_contexts.creates_runtime_tasks,
                not child_answers.creates_runtime_tasks,
                not child_answer_consumption.creates_runtime_tasks,
                not prerequisite_completion.creates_runtime_tasks,
            ]
        ),
        no_runtime_topology_mutated=all(
            [
                not route_execution.mutates_runtime_topology,
                not completion_contract.mutates_runtime_topology,
                not answer_contexts.mutates_runtime_topology,
                not child_answers.mutates_runtime_topology,
                not child_answer_consumption.mutates_runtime_topology,
                not prerequisite_completion.mutates_runtime_topology,
            ]
        ),
        no_objective_tree_structure_mutated=all(
            [
                tree_structure_unchanged,
                not route_execution.mutates_objective_tree,
                not completion_contract.mutates_objective_tree_structure,
                not answer_contexts.mutates_objective_tree_structure,
                not child_answers.mutates_objective_tree_structure,
                not child_answer_consumption.mutates_objective_tree_structure,
                not prerequisite_completion.mutates_objective_tree_structure,
            ]
        ),
        no_recursive_execution_started=all(
            [
                not route_execution.recursively_executes_children,
                not completion_contract.recursive_execution_started,
                not answer_contexts.recursive_execution_started,
                not child_answers.recursive_execution_started,
                not child_answer_consumption.recursive_execution_started,
                not prerequisite_completion.recursive_execution_started,
            ]
        ),
        no_live_provider_call=all(
            [
                not completion_contract.calls_live_provider,
                not answer_contexts.calls_live_provider,
                not child_answers.calls_live_provider,
                not child_answer_consumption.calls_live_provider,
                not prerequisite_completion.calls_live_provider,
            ]
        ),
        no_judgment_control=all(
            [
                not route_execution.judgment_control_enabled,
                not completion_contract.judgment_control_enabled,
                not answer_contexts.judgment_control_enabled,
                not child_answers.judgment_control_enabled,
                not child_answer_consumption.judgment_control_enabled,
                not prerequisite_completion.judgment_control_enabled,
            ]
        ),
        module_inventory_count=len(
            build_objective_agent_v5_24_child_question_module_inventory()
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )

    return tree, registry, report


def format_objective_agent_v5_24_child_question_freeze_report(
    report: ObjectiveAgentV524ChildQuestionFreezeReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT V5.24 CHILD QUESTION FREEZE REPORT",
        "==================================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Parent: {report.parent_node_label}",
        f"Asking node: {report.asking_node_label}",
        f"Workflow: {report.workflow_id}",
        f"Workflow status: {report.workflow_status}",
        f"Workflow ready: {report.workflow_ready}",
        "",
        "Child-question chain:",
        f"- Child route executed: {report.child_route_executed}",
        f"- Completion contract built: {report.completion_contract_built}",
        f"- Answer contexts built: {report.answer_contexts_built}",
        f"- Child answers built: {report.child_answers_built}",
        f"- Child answers consumed: {report.child_answers_consumed}",
        f"- Child prerequisites completed: {report.child_prerequisites_completed}",
        "",
        "Counts:",
        f"- Routed child questions: {report.routed_child_question_count}",
        f"- Completion targets: {report.completion_target_count}",
        f"- Answer contexts: {report.answer_context_count}",
        f"- Child answer packets: {report.child_answer_packet_count}",
        f"- Consumed child answers: {report.consumed_child_answer_count}",
        f"- Completed child prerequisites: {report.completed_child_prerequisite_count}",
        f"- V5.24 child-question module inventory count: {report.module_inventory_count}",
        "",
        "Readiness:",
        f"- Ready before completion: {report.ready_to_answer_uphill_before_completion}",
        f"- Ready after completion: {report.ready_to_answer_uphill_after_completion}",
        "",
        "Protected boundaries:",
        f"- Tree structure unchanged: {report.tree_structure_unchanged}",
        f"- No leaf work: {report.no_leaf_work}",
        f"- No original parent uphill answer: {report.no_original_parent_uphill_answer}",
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