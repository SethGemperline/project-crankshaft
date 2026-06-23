from __future__ import annotations

from dataclasses import asdict, dataclass, field
from types import SimpleNamespace
from typing import Any

from objective_agent_child_answer_consumption_runtime_handler import (
    OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION,
    make_child_answer_consumption_runtime_handler,
)
from objective_agent_child_answer_packet_runtime_handler import (
    OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_HANDLER_VERSION,
    make_child_answer_packet_runtime_handler,
)
from objective_agent_child_question_answer_context import (
    OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_STATUS_READY,
)
from objective_agent_child_question_prerequisite_completion_runtime_handler import (
    OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_RUNTIME_HANDLER_VERSION,
    make_child_question_prerequisite_completion_runtime_handler,
)
from objective_agent_child_question_route_execution import (
    execute_planned_child_question_routing_one_layer,
)
from objective_agent_downhill_propagation_plan import (
    build_downhill_propagation_plan_for_target_agent,
)
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_router import (
    build_and_route_downhill_question,
    get_pending_downhill_questions_from_state,
)
from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
    build_bidirectional_growth_workflow_unit_from_v522_plans,
)
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
    build_question_response_strategy_for_target_agent,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_agent_runtime_handler_registry import (
    OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_VERSION,
    export_executor_step_handler_map,
    make_v5_27_child_answer_chain_handler_registry,
    register_runtime_step_handler_direct,
    validate_runtime_handler_registry,
)
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED,
    make_runtime_loop_budget,
    make_runtime_loop_config,
)
from objective_agent_runtime_loop_history import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_VERSION,
    ObjectiveAgentRuntimeLoopHistoryReport,
    build_runtime_loop_history_report,
)
from objective_agent_runtime_loop_runner import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION,
    ObjectiveAgentRuntimeLoopRunReport,
    run_objective_agent_runtime_bounded_loop,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.27.6
# FIXED-TREE CHILD-ANSWER RUNTIME CHAIN PROOF
# ============================================================
#
# What this module does:
# - Proves the V5.26 bounded loop can run the V5.27 child-answer chain.
# - Uses the fixed demo ObjectiveTree.
# - Prepares routed child questions from Character System to its children.
# - Runs these runtime steps through the loop:
#     1. answer_child_question
#     2. consume_child_answer
#     3. complete_child_question_prerequisite
# - Uses V5.27.1 handler registry.
# - Uses V5.27.3, V5.27.4, and V5.27.5 runtime handler adapters.
# - Builds V5.26.4 runtime history from the loop run.
#
# Boundary:
# - Fixed-tree child-answer runtime chain proof only.
# - Does not build uphill answers.
# - Does not consume uphill answers.
# - Does not create leaf tasks.
# - Does not execute leaf tasks.
# - Does not consume leaf results.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_RUNTIME_PROOF_VERSION = (
    "v5_27_6_child_answer_chain_runtime_proof"
)

OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_RUNTIME_PROOF_KIND = (
    "objective_agent_v5_27_child_answer_chain_runtime_proof"
)

OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_RUNTIME_PROOF_STATUS_PASSED = (
    "v5_27_child_answer_chain_runtime_proof_passed"
)
OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_RUNTIME_PROOF_STATUS_BLOCKED = (
    "v5_27_child_answer_chain_runtime_proof_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentV527ChildAnswerChainRuntimeProofReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    parent_node_label: str
    asking_node_label: str

    handler_registry_version: str = ""
    packet_handler_version: str = ""
    consumption_handler_version: str = ""
    completion_handler_version: str = ""
    loop_runner_version: str = ""
    loop_history_version: str = ""

    loop_ran: bool = False
    loop_status: str = ""
    loop_stop_reason: str = ""
    attempted_step_count: int = 0
    completed_step_count: int = 0
    failed_step_count: int = 0
    pause_step_count: int = 0

    history_built: bool = False
    history_record_count: int = 0
    history_step_types: list[str] = field(default_factory=list)

    routed_child_question_count: int = 0
    answer_context_count: int = 0
    built_child_answer_count: int = 0
    consumed_child_answer_count: int = 0
    completed_child_question_prerequisite_count: int = 0

    workflow_id: str = ""
    workflow_status_before: str = ""
    workflow_status_after: str = ""
    workflow_ready_to_answer_uphill: bool = False
    workflow_complete_prerequisite_count: int = 0
    workflow_pending_prerequisite_count: int = 0

    child_nodes_with_answers: list[str] = field(default_factory=list)

    tree_structure_unchanged: bool = False
    registry_state_count_before: int = 0
    registry_state_count_after: int = 0

    # V5.27.6 intended behavior.
    runs_bounded_loop: bool = True
    uses_handler_registry: bool = True
    uses_child_answer_packet_handler: bool = True
    uses_child_answer_consumption_handler: bool = True
    uses_child_question_prerequisite_completion_handler: bool = True
    builds_runtime_history: bool = True
    deterministic_control_only: bool = True

    # Protected boundaries.
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    creates_leaf_tasks: bool = False
    executes_leaf_tasks: bool = False
    consumes_leaf_results: bool = False

    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    judgment_control_enabled: bool = False
    organic_growth_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _find_node_by_label(tree: Any, label: str) -> Any:
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    if not matches:
        raise AssertionError(f"Missing node label: {label}")

    return matches[0]


def _child_ids_snapshot(tree: Any) -> dict[str, list[str]]:
    return {
        node_id: list(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }


def _build_pending_child_question_answer_context_report(
    *,
    tree: Any,
    registry: ObjectiveAgentRegistry,
    route_execution: Any,
    asking_node: Any,
    child_nodes: list[Any],
    parent_question_id: str,
    report_id: str,
) -> Any:
    asking_state = get_objective_agent_state_for_node(
        registry,
        asking_node.objective_node_id,
    )

    contexts: list[Any] = []

    for index, child in enumerate(child_nodes, start=1):
        child_state = get_objective_agent_state_for_node(
            registry,
            child.objective_node_id,
        )

        pending_questions = get_pending_downhill_questions_from_state(child_state)

        if len(pending_questions) != 1:
            raise AssertionError(
                f"Expected one pending routed question for {child.label}, "
                f"found {len(pending_questions)}"
            )

        routed_question_id = pending_questions[0]["question_id"]

        contexts.append(
            SimpleNamespace(
                planned_question_id=(
                    f"planned_question_v5_27_6_{index}_{child.objective_node_id}"
                ),
                routed_question_id=routed_question_id,
                prerequisite_id=f"prereq_child_question_{routed_question_id}",
                completion_target_id=f"completion_target_{routed_question_id}",
                answer_context_id=f"answer_context_{routed_question_id}",
                asking_node_id=asking_node.objective_node_id,
                asking_node_label=asking_node.label,
                asking_agent_id=getattr(asking_state, "agent_id", ""),
                child_node_id=child.objective_node_id,
                child_node_label=child.label,
                child_agent_id=getattr(child_state, "agent_id", ""),
                expected_parent_consumption_ref=(
                    f"expected_parent_consumption_{routed_question_id}"
                ),
                expected_completion_event="asking_node_consumes_child_answer",
            )
        )

    return SimpleNamespace(
        version="v5_24_2_pending_child_question_answer_context",
        built=True,
        report_id=report_id,
        status=OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_STATUS_READY,
        tree_id=getattr(tree, "tree_id", ""),
        asking_node_id=asking_node.objective_node_id,
        asking_node_label=asking_node.label,
        asking_agent_id=getattr(asking_state, "agent_id", ""),
        source_route_execution_id=route_execution.execution_id,
        parent_question_id=parent_question_id,
        answer_context_count=len(contexts),
        ready_answer_context_count=len(contexts),
        answer_contexts=contexts,
    )


def objective_agent_v5_27_child_answer_chain_runtime_proof_boundary_summary() -> list[str]:
    return [
        "V5.27.6 proves the child-answer chain through the bounded runtime loop.",
        "It uses the fixed demo ObjectiveTree.",
        "It uses the V5.27.1 handler registry.",
        "It uses the V5.27.3 child answer packet runtime handler adapter.",
        "It uses the V5.27.4 child answer consumption runtime handler adapter.",
        "It uses the V5.27.5 child-question prerequisite completion runtime handler adapter.",
        "It runs answer_child_question, consume_child_answer, and complete_child_question_prerequisite through the loop.",
        "It proves child-question prerequisites become complete from consumed child answers.",
        "It proves the workflow becomes ready_to_answer_uphill.",
        "It builds V5.26.4 runtime history from the loop run.",
        "It does not build uphill answers.",
        "It does not consume uphill answers.",
        "It does not create, execute, or consume leaf work.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "It does not call a live provider.",
        "It does not route or control Artificial Judgment.",
        "It does not enable organic growth.",
    ]


def run_objective_agent_v5_27_child_answer_chain_runtime_proof(
    *,
    report_id: str = "v5_27_6_child_answer_chain_runtime_proof",
    parent_node_label: str = "Story Outline",
    asking_node_label: str = "Character System",
) -> tuple[
    Any,
    ObjectiveAgentRegistry,
    ObjectiveAgentRuntimeLoopRunReport,
    ObjectiveAgentRuntimeLoopHistoryReport,
    ObjectiveAgentV527ChildAnswerChainRuntimeProofReport,
]:
    tree = build_default_novel_objective_tree_static()

    parent_node = _find_node_by_label(tree, parent_node_label)
    asking_node = _find_node_by_label(tree, asking_node_label)

    child_nodes = [
        tree.get_node(child_id)
        for child_id in asking_node.child_objective_node_ids
    ]

    structure_before = _child_ids_snapshot(tree)

    registry = make_objective_agent_registry()
    registry_state_count_before = len(registry.states_by_node_id)

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    parent_question_id = "v5_27_6_parent_question"

    registry, build_result, route_result = build_and_route_downhill_question(
        tree=tree,
        registry=registry,
        source_node_id=parent_node.objective_node_id,
        target_node_id=asking_node.objective_node_id,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_text=(
            "Ask immediate child character nodes for deterministic local answers "
            "before Character System answers uphill."
        ),
        reason="V5.27.6 child-answer runtime chain proof.",
        requested_output="Run child answer packet, consumption, and prerequisite completion.",
        context_summary="Runtime should complete the fixed-tree child-answer chain.",
        question_id=parent_question_id,
        created_at="2026-06-06T16:20:00+00:00",
        routed_at="2026-06-06T16:21:00+00:00",
    )

    if not build_result.built:
        blocking_flags.append("initial_parent_question_build_failed")

    if not route_result.routed:
        blocking_flags.append("initial_parent_question_route_failed")

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=asking_node.objective_node_id,
        selected_question_id=parent_question_id,
        preferred_decision=(
            OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION
        ),
        built_at="2026-06-06T16:22:00+00:00",
    )

    if not strategy_result.built:
        blocking_flags.append("question_response_strategy_build_failed")

    plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=asking_node.objective_node_id,
        selected_question_id=parent_question_id,
        plan_id="v5_27_6_child_question_plan",
        built_at="2026-06-06T16:23:00+00:00",
    )

    if not plan_result.built or plan_result.plan is None:
        blocking_flags.append("child_question_plan_build_failed")

    workflow = build_bidirectional_growth_workflow_unit_from_v522_plans(
        child_question_plan=plan_result.plan,
        workflow_id="v5_27_6_character_system_workflow",
        created_at="2026-06-06T16:23:30+00:00",
    )

    registry, route_execution = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=plan_result.plan,
        execution_id="v5_27_6_route_child_question_execution",
        preview_report_id="v5_27_6_route_child_question_preview",
        routed_at="2026-06-06T16:24:00+00:00",
    )

    if not route_execution.executed:
        blocking_flags.append("route_child_question_execution_failed")

    answer_context_report = _build_pending_child_question_answer_context_report(
        tree=tree,
        registry=registry,
        route_execution=route_execution,
        asking_node=asking_node,
        child_nodes=child_nodes,
        parent_question_id=parent_question_id,
        report_id="v5_27_6_pending_child_question_answer_context_report",
    )

    holder: dict[str, Any] = {
        "registry": registry,
        "workflow": workflow,
        "answer_context_report": answer_context_report,
    }

    handler_registry = make_v5_27_child_answer_chain_handler_registry(
        registry_id="v5_27_6_child_answer_chain_handler_registry",
    )

    handler_registry = register_runtime_step_handler_direct(
        registry=handler_registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        handler_id="v5_27_6_child_answer_packet_handler",
        handler=make_child_answer_packet_runtime_handler(
            tree=tree,
            registry_holder=holder,
            result_id="v5_27_6_child_answer_packet_runtime_result",
            answer_packet_id_prefix="v5_27_6_child_answer_packet",
            built_at="2026-06-06T16:25:00+00:00",
            answered_at="2026-06-06T16:26:00+00:00",
        ),
        description="Build child answer packets through existing backend.",
        expected_result_ref="child_answer_packet_runtime_result",
        may_mutate_agent_registry=True,
        may_mutate_node_metadata=True,
    )

    handler_registry = register_runtime_step_handler_direct(
        registry=handler_registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
        handler_id="v5_27_6_child_answer_consumption_handler",
        handler=make_child_answer_consumption_runtime_handler(
            tree=tree,
            registry_holder=holder,
            result_id="v5_27_6_child_answer_consumption_runtime_result",
        ),
        description="Consume child answer packets through existing backend.",
        expected_result_ref="child_answer_consumption_runtime_result",
        may_mutate_agent_registry=True,
        may_mutate_node_metadata=True,
    )

    handler_registry = register_runtime_step_handler_direct(
        registry=handler_registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
        handler_id="v5_27_6_child_question_prerequisite_completion_handler",
        handler=make_child_question_prerequisite_completion_runtime_handler(
            registry_holder=holder,
            result_id="v5_27_6_child_question_prerequisite_completion_result",
        ),
        description="Complete child-question prerequisites through existing backend.",
        expected_result_ref="child_question_prerequisite_completion_result",
        may_mutate_workflow=True,
    )

    registry_blockers = validate_runtime_handler_registry(handler_registry)
    blocking_flags.extend(registry_blockers)

    step_handlers = export_executor_step_handler_map(registry=handler_registry)

    def step_input_provider(step_index: int, prior_records: list[Any]) -> dict[str, Any]:
        if step_index == 1:
            return {
                "workflow": holder.get("workflow"),
                "answer_context_report": holder.get("answer_context_report"),
                "child_answer_result": None,
                "child_answer_consumption_result": None,
                "child_question_completion_result": None,
            }

        if step_index == 2:
            return {
                "workflow": holder.get("workflow"),
                "answer_context_report": holder.get("answer_context_report"),
                "child_answer_result": holder.get("child_answer_result"),
                "child_answer_consumption_result": None,
                "child_question_completion_result": None,
            }

        return {
            "workflow": holder.get("workflow"),
            "answer_context_report": holder.get("answer_context_report"),
            "child_answer_result": holder.get("child_answer_result"),
            "child_answer_consumption_result": holder.get("child_answer_consumption_result"),
            "child_question_completion_result": None,
        }

    config = make_runtime_loop_config(
        loop_id="v5_27_6_child_answer_chain_runtime_loop",
        budget=make_runtime_loop_budget(max_steps=3),
        target_summary="Run fixed-tree child-answer runtime chain.",
        operator_goal="Prove child-answer chain reaches ready_to_answer_uphill.",
        created_at="2026-06-06T16:27:00+00:00",
    )

    loop_report = run_objective_agent_runtime_bounded_loop(
        config=config,
        run_id="v5_27_6_child_answer_chain_runtime_loop_run",
        step_handlers=step_handlers,
        step_input_provider=step_input_provider,
    )

    history_report = build_runtime_loop_history_report(
        run_report=loop_report,
        report_id="v5_27_6_child_answer_chain_runtime_history",
    )

    final_registry = holder["registry"]
    final_workflow = holder["workflow"]

    child_answer_result = holder.get("child_answer_result")
    child_answer_consumption_result = holder.get("child_answer_consumption_result")
    completion_result = holder.get("child_question_prerequisite_completion_result")

    history_step_types = [
        record.selected_step_type
        for record in history_report.history_records
    ]

    warning_flags.extend(loop_report.warning_flags)
    warning_flags.extend(history_report.warning_flags)

    blocking_flags.extend(loop_report.blocking_flags)
    blocking_flags.extend(history_report.blocking_flags)

    tree_structure_unchanged = _child_ids_snapshot(tree) == structure_before

    child_nodes_with_answers = [
        record.child_node_label
        for record in getattr(child_answer_result, "answer_records", []) or []
        if getattr(record, "answer_packet_built", False)
    ]

    passed = bool(
        not blocking_flags
        and loop_report.ran
        and loop_report.final_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED
        and loop_report.attempted_step_count == 3
        and loop_report.completed_step_count == 3
        and history_report.built
        and history_report.total_history_records == 3
        and history_step_types == [
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
        ]
        and getattr(child_answer_result, "built", False)
        and getattr(child_answer_result, "built_answer_count", 0) == 3
        and getattr(child_answer_consumption_result, "consumed", False)
        and getattr(child_answer_consumption_result, "consumed_answer_count", 0) == 3
        and getattr(completion_result, "completed", False)
        and getattr(completion_result, "completed_prerequisite_count", 0) == 3
        and final_workflow.ready_to_answer_uphill
        and final_workflow.status == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY
        and tree_structure_unchanged
        and not loop_report.creates_runtime_tasks
        and not loop_report.mutates_runtime_topology
        and not loop_report.mutates_objective_tree_structure
        and not loop_report.recursive_execution_started
        and not loop_report.calls_live_provider
        and not loop_report.judgment_control_enabled
        and not loop_report.organic_growth_enabled
    )

    report = ObjectiveAgentV527ChildAnswerChainRuntimeProofReport(
        version=OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_RUNTIME_PROOF_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_RUNTIME_PROOF_KIND,
        status=(
            OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_RUNTIME_PROOF_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_RUNTIME_PROOF_STATUS_BLOCKED
        ),
        parent_node_label=parent_node.label,
        asking_node_label=asking_node.label,
        handler_registry_version=OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_VERSION,
        packet_handler_version=OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_HANDLER_VERSION,
        consumption_handler_version=OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION,
        completion_handler_version=OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_RUNTIME_HANDLER_VERSION,
        loop_runner_version=OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION,
        loop_history_version=OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_VERSION,
        loop_ran=loop_report.ran,
        loop_status=loop_report.status,
        loop_stop_reason=loop_report.final_stop_reason,
        attempted_step_count=loop_report.attempted_step_count,
        completed_step_count=loop_report.completed_step_count,
        failed_step_count=loop_report.failed_step_count,
        pause_step_count=loop_report.pause_step_count,
        history_built=history_report.built,
        history_record_count=history_report.total_history_records,
        history_step_types=history_step_types,
        routed_child_question_count=route_execution.routed_route_count,
        answer_context_count=answer_context_report.answer_context_count,
        built_child_answer_count=int(
            getattr(child_answer_result, "built_answer_count", 0) or 0
        ),
        consumed_child_answer_count=int(
            getattr(child_answer_consumption_result, "consumed_answer_count", 0) or 0
        ),
        completed_child_question_prerequisite_count=int(
            getattr(completion_result, "completed_prerequisite_count", 0) or 0
        ),
        workflow_id=final_workflow.workflow_id,
        workflow_status_before=workflow.status,
        workflow_status_after=final_workflow.status,
        workflow_ready_to_answer_uphill=final_workflow.ready_to_answer_uphill,
        workflow_complete_prerequisite_count=final_workflow.complete_prerequisite_count,
        workflow_pending_prerequisite_count=final_workflow.pending_prerequisite_count,
        child_nodes_with_answers=child_nodes_with_answers,
        tree_structure_unchanged=tree_structure_unchanged,
        registry_state_count_before=registry_state_count_before,
        registry_state_count_after=len(final_registry.states_by_node_id),
        runs_bounded_loop=True,
        uses_handler_registry=True,
        uses_child_answer_packet_handler=True,
        uses_child_answer_consumption_handler=True,
        uses_child_question_prerequisite_completion_handler=True,
        builds_runtime_history=True,
        deterministic_control_only=True,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        creates_leaf_tasks=False,
        executes_leaf_tasks=False,
        consumes_leaf_results=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
        organic_growth_enabled=False,
        message=(
            "V5.27 child-answer runtime chain proof passed: child answers were built, consumed, prerequisites completed, and workflow became ready uphill."
            if passed
            else "V5.27 child-answer runtime chain proof was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )

    return tree, final_registry, loop_report, history_report, report


def format_objective_agent_v5_27_child_answer_chain_runtime_proof_report(
    report: ObjectiveAgentV527ChildAnswerChainRuntimeProofReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT V5.27 CHILD-ANSWER RUNTIME CHAIN PROOF",
        "======================================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Status: {report.status}",
        f"Parent node: {report.parent_node_label}",
        f"Asking node: {report.asking_node_label}",
        "",
        "Loop:",
        f"- Loop ran: {report.loop_ran}",
        f"- Loop status: {report.loop_status}",
        f"- Stop reason: {report.loop_stop_reason}",
        f"- Attempted steps: {report.attempted_step_count}",
        f"- Completed steps: {report.completed_step_count}",
        f"- Failed steps: {report.failed_step_count}",
        f"- Pause steps: {report.pause_step_count}",
        "",
        "Runtime history:",
        f"- Built: {report.history_built}",
        f"- Records: {report.history_record_count}",
        f"- Step types: {', '.join(report.history_step_types)}",
        "",
        "Child-answer chain:",
        f"- Routed child questions: {report.routed_child_question_count}",
        f"- Answer contexts: {report.answer_context_count}",
        f"- Built child answers: {report.built_child_answer_count}",
        f"- Consumed child answers: {report.consumed_child_answer_count}",
        f"- Completed child-question prerequisites: {report.completed_child_question_prerequisite_count}",
        f"- Child nodes with answers: {', '.join(report.child_nodes_with_answers)}",
        "",
        "Workflow:",
        f"- Workflow id: {report.workflow_id}",
        f"- Status: {report.workflow_status_before} -> {report.workflow_status_after}",
        f"- Ready uphill: {report.workflow_ready_to_answer_uphill}",
        f"- Complete prerequisites: {report.workflow_complete_prerequisite_count}",
        f"- Pending prerequisites: {report.workflow_pending_prerequisite_count}",
        "",
        "Runtime components:",
        f"- Handler registry version: {report.handler_registry_version}",
        f"- Packet handler version: {report.packet_handler_version}",
        f"- Consumption handler version: {report.consumption_handler_version}",
        f"- Completion handler version: {report.completion_handler_version}",
        f"- Loop runner version: {report.loop_runner_version}",
        f"- Loop history version: {report.loop_history_version}",
        "",
        "Runtime boundary:",
        f"- Runs bounded loop: {report.runs_bounded_loop}",
        f"- Uses handler registry: {report.uses_handler_registry}",
        f"- Uses child answer packet handler: {report.uses_child_answer_packet_handler}",
        f"- Uses child answer consumption handler: {report.uses_child_answer_consumption_handler}",
        f"- Uses child-question prerequisite completion handler: {report.uses_child_question_prerequisite_completion_handler}",
        f"- Builds runtime history: {report.builds_runtime_history}",
        f"- Deterministic control only: {report.deterministic_control_only}",
        f"- Builds uphill answers: {report.builds_uphill_answers}",
        f"- Consumes uphill answers: {report.consumes_uphill_answers}",
        f"- Creates leaf tasks: {report.creates_leaf_tasks}",
        f"- Executes leaf tasks: {report.executes_leaf_tasks}",
        f"- Consumes leaf results: {report.consumes_leaf_results}",
        f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {report.mutates_objective_tree_structure}",
        f"- Recursive execution started: {report.recursive_execution_started}",
        f"- Calls live provider: {report.calls_live_provider}",
        f"- Judgment control enabled: {report.judgment_control_enabled}",
        f"- Organic growth enabled: {report.organic_growth_enabled}",
        "",
        "Structure:",
        f"- Tree structure unchanged: {report.tree_structure_unchanged}",
        f"- Registry states: {report.registry_state_count_before} -> {report.registry_state_count_after}",
    ]

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()