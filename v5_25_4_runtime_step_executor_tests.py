from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_agent_runtime_executor import (
    OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED,
    OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_FAILED,
    OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_PAUSED,
    OBJECTIVE_AGENT_RUNTIME_EXECUTOR_VERSION,
    execute_planned_runtime_step,
    format_runtime_step_execution_result,
    make_runtime_step_handler_result,
    objective_agent_runtime_executor_boundary_summary,
    validate_runtime_step_execution_result,
)
from objective_agent_runtime_planner import (
    plan_next_runtime_step,
)
from objective_agent_runtime_scanner import (
    scan_runtime_eligible_steps,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_EXECUTED,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_VERSION,
)


# ============================================================
# PROJECT CRANKSHAFT V5.25.4
# RUNTIME STEP EXECUTOR TESTS
# ============================================================
#
# What this test proves:
# - A V5.25.3 planned runtime step can be executed exactly once.
# - The executor calls one explicit handler for one planned non-pause step.
# - The executor can execute pause reports without mutation.
# - The executor enforces protected boundaries.
#
# Boundary:
# - No scanner behavior inside executor.
# - No planner behavior inside executor.
# - No loop.
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No Judgment routing/control.


def make_workflow():
    return SimpleNamespace(
        workflow_id="workflow_character_system",
        status="pending_prerequisites",
        source_node_id="objective_node_character_system",
        source_node_label="Character System",
        source_agent_id="objective_agent_character_system",
        ready_to_answer_uphill=False,
        complete_prerequisite_count=0,
        required_prerequisite_count=3,
    )


def make_consume_child_answer_plan():
    workflow = make_workflow()

    child_answer_result = SimpleNamespace(
        result_id="child_answer_result_1",
        built=True,
        built_answer_count=3,
        answer_context_count=3,
        asking_node_id="objective_node_character_system",
        asking_node_label="Character System",
    )

    scan_report = scan_runtime_eligible_steps(
        scan_id="v5_25_4_consume_child_scan",
        workflow=workflow,
        child_answer_result=child_answer_result,
    )

    plan = plan_next_runtime_step(
        scan_report=scan_report,
        plan_id="v5_25_4_consume_child_plan",
    )

    assert plan.planned is True
    assert plan.selected_step is not None
    assert plan.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER

    return plan


def test_runtime_executor_contract_exists() -> None:
    import objective_agent_runtime_executor

    source = inspect.getsource(objective_agent_runtime_executor)

    assert OBJECTIVE_AGENT_RUNTIME_EXECUTOR_VERSION == "v5_25_4_runtime_step_executor"
    assert "class ObjectiveAgentRuntimeStepHandlerResult" in source
    assert "class ObjectiveAgentRuntimeStepExecutionResult" in source
    assert "def make_runtime_step_handler_result" in source
    assert "def execute_planned_runtime_step" in source
    assert "def validate_runtime_step_execution_result" in source
    assert "def format_runtime_step_execution_result" in source
    assert "def objective_agent_runtime_executor_boundary_summary" in source

    print("PASS: runtime_executor_contract_exists")
    print()


def test_runtime_executor_boundary_summary_states_one_step_rules() -> None:
    summary = objective_agent_runtime_executor_boundary_summary()
    text = "\n".join(summary)

    assert "executes exactly one planned runtime step" in text
    assert "reads a V5.25.3 runtime step plan" in text
    assert "calls one registered handler" in text
    assert "pause-report steps" in text
    assert "always stops after one selected step" in text
    assert "does not scan runtime state" in text
    assert "does not choose the next step" in text
    assert "does not run a loop" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not start recursive execution" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: runtime_executor_boundary_summary_states_one_step_rules")
    print()


def test_runtime_executor_executes_one_planned_step_with_handler() -> None:
    plan = make_consume_child_answer_plan()

    calls = []

    def consume_child_answer_handler(step):
        calls.append(step.step_id)

        return make_runtime_step_handler_result(
            handler_id="test_consume_child_answer_handler",
            succeeded=True,
            result_ref="child_answer_consumption_result_1",
            result_summary="Consumed three child answer packets at asking node.",
            mutated_agent_registry=True,
            mutated_node_metadata=True,
        )

    result = execute_planned_runtime_step(
        plan=plan,
        step_handlers={
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER: consume_child_answer_handler,
        },
        execution_id="v5_25_4_one_step_execution",
    )

    blockers = validate_runtime_step_execution_result(result)

    assert blockers == []
    assert result.version == OBJECTIVE_AGENT_RUNTIME_EXECUTOR_VERSION
    assert result.executed is True
    assert result.status == OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED
    assert result.execution_id == "v5_25_4_one_step_execution"
    assert result.plan_id == "v5_25_4_consume_child_plan"
    assert result.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER
    assert result.handler_id == "test_consume_child_answer_handler"
    assert result.result_ref == "child_answer_consumption_result_1"
    assert result.result_summary == "Consumed three child answer packets at asking node."
    assert result.pause_after_step is True
    assert result.pause_only is False

    assert result.executes_exactly_one_step is True
    assert result.selected_step_executed is True
    assert len(calls) == 1

    assert result.mutated_agent_registry is True
    assert result.mutated_node_metadata is True
    assert result.mutated_leaf_registry is False
    assert result.mutated_workflow is False

    assert result.scans_runtime_state is False
    assert result.chooses_next_step is False
    assert result.runs_loop is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False
    assert result.recursive_execution_started is False
    assert result.calls_live_provider is False
    assert result.judgment_control_enabled is False

    assert result.executed_step is not None
    assert result.executed_step.version == OBJECTIVE_AGENT_RUNTIME_STEP_VERSION
    assert result.executed_step.status == OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_EXECUTED
    assert result.executed_step.executor_id == "v5_25_4_one_step_execution"
    assert result.executed_step.metadata["executed_by"] == OBJECTIVE_AGENT_RUNTIME_EXECUTOR_VERSION

    print("PASS: runtime_executor_executes_one_planned_step_with_handler")
    print(format_runtime_step_execution_result(result))
    print()


def test_runtime_executor_executes_pause_report_without_handler_or_mutation() -> None:
    scan_report = scan_runtime_eligible_steps(
        scan_id="v5_25_4_no_eligible_scan",
    )

    plan = plan_next_runtime_step(
        scan_report=scan_report,
        plan_id="v5_25_4_pause_plan",
    )

    assert plan.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT

    result = execute_planned_runtime_step(
        plan=plan,
        step_handlers={},
        execution_id="v5_25_4_pause_execution",
    )

    assert validate_runtime_step_execution_result(result) == []
    assert result.executed is True
    assert result.status == OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_PAUSED
    assert result.pause_only is True
    assert result.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
    assert result.handler_id == "pause_report_builtin"
    assert result.result_summary == "Runtime pause report executed without mutation."
    assert result.executes_exactly_one_step is True
    assert result.selected_step_executed is True

    assert result.mutated_agent_registry is False
    assert result.mutated_leaf_registry is False
    assert result.mutated_workflow is False
    assert result.mutated_node_metadata is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False
    assert result.runs_loop is False

    print("PASS: runtime_executor_executes_pause_report_without_handler_or_mutation")
    print()


def test_runtime_executor_blocks_missing_handler() -> None:
    plan = make_consume_child_answer_plan()

    result = execute_planned_runtime_step(
        plan=plan,
        step_handlers={},
        execution_id="v5_25_4_missing_handler_execution",
    )

    assert result.executed is False
    assert result.status == OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_BLOCKED
    assert result.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER
    assert (
        "missing_step_handler:consume_child_answer"
        in result.blocking_flags
    )
    assert result.executes_exactly_one_step is False
    assert result.selected_step_executed is False
    assert result.runs_loop is False

    print("PASS: runtime_executor_blocks_missing_handler")
    print()


def test_runtime_executor_blocks_missing_plan() -> None:
    result = execute_planned_runtime_step(
        plan=None,
        step_handlers={},
        execution_id="v5_25_4_missing_plan_execution",
    )

    assert result.executed is False
    assert result.status == OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_BLOCKED
    assert "missing_runtime_step_plan" in result.blocking_flags
    assert result.scans_runtime_state is False
    assert result.chooses_next_step is False
    assert result.runs_loop is False

    print("PASS: runtime_executor_blocks_missing_plan")
    print()


def test_runtime_executor_blocks_handler_boundary_violation() -> None:
    workflow = make_workflow()

    child_question_plan = SimpleNamespace(
        plan_id="child_question_plan_1",
        planned_question_count=3,
        target_node_id="objective_node_character_system",
        target_node_label="Character System",
    )

    scan_report = scan_runtime_eligible_steps(
        scan_id="v5_25_4_route_scan",
        workflow=workflow,
        child_question_plan=child_question_plan,
    )

    plan = plan_next_runtime_step(
        scan_report=scan_report,
        plan_id="v5_25_4_route_plan",
    )

    assert plan.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION

    def bad_handler(step):
        return make_runtime_step_handler_result(
            handler_id="bad_boundary_handler",
            succeeded=True,
            result_ref="bad_result",
            result_summary="This handler violated protected boundaries.",
            mutated_agent_registry=True,
            mutated_node_metadata=True,
            created_runtime_tasks=True,
            mutated_runtime_topology=True,
            mutated_objective_tree_structure=True,
            started_recursive_execution=True,
            called_live_provider=True,
            routed_or_controlled_judgment=True,
        )

    result = execute_planned_runtime_step(
        plan=plan,
        step_handlers={
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION: bad_handler,
        },
        execution_id="v5_25_4_bad_boundary_execution",
    )

    assert result.executed is False
    assert result.status == OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_FAILED
    assert "handler_created_runtime_tasks" in result.blocking_flags
    assert "handler_mutated_runtime_topology" in result.blocking_flags
    assert "handler_mutated_objective_tree_structure" in result.blocking_flags
    assert "handler_started_recursive_execution" in result.blocking_flags
    assert "handler_called_live_provider" in result.blocking_flags
    assert "handler_routed_or_controlled_judgment" in result.blocking_flags

    print("PASS: runtime_executor_blocks_handler_boundary_violation")
    print()


def test_runtime_executor_blocks_handler_exception() -> None:
    plan = make_consume_child_answer_plan()

    def crashing_handler(step):
        raise RuntimeError("boom")

    result = execute_planned_runtime_step(
        plan=plan,
        step_handlers={
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER: crashing_handler,
        },
        execution_id="v5_25_4_handler_exception_execution",
    )

    assert result.executed is False
    assert result.status == OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_FAILED
    assert "step_handler_exception:consume_child_answer" in result.blocking_flags
    assert "Runtime step handler raised RuntimeError: boom" in result.message

    print("PASS: runtime_executor_blocks_handler_exception")
    print()


def test_runtime_executor_serializes_to_plain_dict() -> None:
    plan = make_consume_child_answer_plan()

    def consume_child_answer_handler(step):
        return make_runtime_step_handler_result(
            handler_id="test_handler",
            succeeded=True,
            result_ref="child_answer_consumption_result_1",
            result_summary="Executed for serialization test.",
            mutated_agent_registry=True,
            mutated_node_metadata=True,
        )

    result = execute_planned_runtime_step(
        plan=plan,
        step_handlers={
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER: consume_child_answer_handler,
        },
        execution_id="v5_25_4_serialization_execution",
    )

    payload = result.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_RUNTIME_EXECUTOR_VERSION
    assert payload["executed"] is True
    assert payload["selected_step_type"] == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER
    assert payload["executed_step"]["status"] == OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_EXECUTED
    assert payload["handler_result"]["handler_id"] == "test_handler"
    assert payload["runs_loop"] is False
    assert payload["creates_runtime_tasks"] is False

    print("PASS: runtime_executor_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_runtime_executor_contract_exists()
    test_runtime_executor_boundary_summary_states_one_step_rules()
    test_runtime_executor_executes_one_planned_step_with_handler()
    test_runtime_executor_executes_pause_report_without_handler_or_mutation()
    test_runtime_executor_blocks_missing_handler()
    test_runtime_executor_blocks_missing_plan()
    test_runtime_executor_blocks_handler_boundary_violation()
    test_runtime_executor_blocks_handler_exception()
    test_runtime_executor_serializes_to_plain_dict()