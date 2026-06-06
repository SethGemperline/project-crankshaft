from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_agent_runtime_executor import (
    OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED,
    execute_planned_runtime_step,
    make_runtime_step_handler_result,
)
from objective_agent_runtime_planner import (
    plan_next_runtime_step,
)
from objective_agent_runtime_scanner import (
    scan_runtime_eligible_steps,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
)
from objective_agent_runtime_trace import (
    OBJECTIVE_AGENT_RUNTIME_TRACE_STATUS_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_TRACE_STATUS_PAUSED,
    OBJECTIVE_AGENT_RUNTIME_TRACE_STATUS_RECORDED,
    OBJECTIVE_AGENT_RUNTIME_TRACE_VERSION,
    build_runtime_step_trace_report,
    format_runtime_step_trace_report,
    objective_agent_runtime_trace_boundary_summary,
    validate_runtime_step_trace_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.25.5
# RUNTIME STEP TRACE REPORT TESTS
# ============================================================
#
# What this test proves:
# - The runtime can record a trace after scan -> plan -> execute.
# - The trace explains scanner, planner, executor, selected step, result, and
#   pause reason.
# - The trace does not scan, plan, execute, or loop.
#
# Boundary:
# - No scanner behavior inside trace.
# - No planner behavior inside trace.
# - No executor behavior inside trace.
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


def build_successful_one_step_runtime_artifacts():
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
        scan_id="v5_25_5_consume_child_scan",
        workflow=workflow,
        child_answer_result=child_answer_result,
    )

    plan = plan_next_runtime_step(
        scan_report=scan_report,
        plan_id="v5_25_5_consume_child_plan",
    )

    def consume_child_answer_handler(step):
        return make_runtime_step_handler_result(
            handler_id="v5_25_5_test_consume_child_answer_handler",
            succeeded=True,
            result_ref="child_answer_consumption_result_1",
            result_summary="Consumed three child answer packets at asking node.",
            mutated_agent_registry=True,
            mutated_node_metadata=True,
        )

    execution_result = execute_planned_runtime_step(
        plan=plan,
        step_handlers={
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER: consume_child_answer_handler,
        },
        execution_id="v5_25_5_consume_child_execution",
    )

    assert execution_result.executed is True
    assert execution_result.status == OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED

    return scan_report, plan, execution_result


def test_runtime_trace_contract_exists() -> None:
    import objective_agent_runtime_trace

    source = inspect.getsource(objective_agent_runtime_trace)

    assert OBJECTIVE_AGENT_RUNTIME_TRACE_VERSION == "v5_25_5_runtime_step_trace_report"
    assert "class ObjectiveAgentRuntimeTraceStageRecord" in source
    assert "class ObjectiveAgentRuntimeStepTraceReport" in source
    assert "def build_runtime_step_trace_report" in source
    assert "def validate_runtime_step_trace_report" in source
    assert "def format_runtime_step_trace_report" in source
    assert "def objective_agent_runtime_trace_boundary_summary" in source

    print("PASS: runtime_trace_contract_exists")
    print()


def test_runtime_trace_boundary_summary_states_trace_only_rules() -> None:
    summary = objective_agent_runtime_trace_boundary_summary()
    text = "\n".join(summary)

    assert "records a one-step runtime trace report" in text
    assert "scan report" in text
    assert "plan" in text
    assert "execution result" in text
    assert "why the runtime pauses" in text
    assert "mutation summaries" in text
    assert "one-step runtime semantics" in text
    assert "does not scan runtime state" in text
    assert "does not choose the next step" in text
    assert "does not execute any step" in text
    assert "does not run a loop" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: runtime_trace_boundary_summary_states_trace_only_rules")
    print()


def test_runtime_trace_records_successful_one_step_execution() -> None:
    scan_report, plan, execution_result = build_successful_one_step_runtime_artifacts()

    trace = build_runtime_step_trace_report(
        scan_report=scan_report,
        plan=plan,
        execution_result=execution_result,
        trace_id="v5_25_5_runtime_trace",
    )

    blockers = validate_runtime_step_trace_report(trace)

    assert blockers == []
    assert trace.version == OBJECTIVE_AGENT_RUNTIME_TRACE_VERSION
    assert trace.recorded is True
    assert trace.status == OBJECTIVE_AGENT_RUNTIME_TRACE_STATUS_RECORDED
    assert trace.trace_id == "v5_25_5_runtime_trace"
    assert trace.scan_id == "v5_25_5_consume_child_scan"
    assert trace.plan_id == "v5_25_5_consume_child_plan"
    assert trace.execution_id == "v5_25_5_consume_child_execution"

    assert trace.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER
    assert trace.candidate_step_count == 1
    assert trace.eligible_step_count == 1
    assert trace.skipped_step_count == 0

    assert trace.executed is True
    assert trace.execution_status == OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED
    assert trace.result_ref == "child_answer_consumption_result_1"
    assert trace.result_summary == "Consumed three child answer packets at asking node."
    assert trace.pause_after_step is True
    assert trace.pause_only is False
    assert trace.stop_reason == "Runtime paused after executing exactly one selected step."

    assert len(trace.stages) == 3
    assert [stage.stage_name for stage in trace.stages] == [
        "scan",
        "plan",
        "execute",
    ]

    assert trace.mutated_agent_registry is True
    assert trace.mutated_node_metadata is True
    assert trace.mutated_leaf_registry is False
    assert trace.mutated_workflow is False

    # V5.25.5 protected boundary.
    assert trace.scans_runtime_state is False
    assert trace.chooses_next_step is False
    assert trace.executes_step is False
    assert trace.runs_loop is False
    assert trace.creates_runtime_tasks is False
    assert trace.mutates_runtime_topology is False
    assert trace.mutates_objective_tree_structure is False
    assert trace.recursive_execution_started is False
    assert trace.calls_live_provider is False
    assert trace.judgment_control_enabled is False

    print("PASS: runtime_trace_records_successful_one_step_execution")
    print(format_runtime_step_trace_report(trace))
    print()


def test_runtime_trace_records_pause_execution() -> None:
    scan_report = scan_runtime_eligible_steps(
        scan_id="v5_25_5_no_eligible_scan",
    )

    plan = plan_next_runtime_step(
        scan_report=scan_report,
        plan_id="v5_25_5_pause_plan",
    )

    execution_result = execute_planned_runtime_step(
        plan=plan,
        step_handlers={},
        execution_id="v5_25_5_pause_execution",
    )

    trace = build_runtime_step_trace_report(
        scan_report=scan_report,
        plan=plan,
        execution_result=execution_result,
        trace_id="v5_25_5_pause_trace",
    )

    assert validate_runtime_step_trace_report(trace) == []
    assert trace.recorded is True
    assert trace.status == OBJECTIVE_AGENT_RUNTIME_TRACE_STATUS_PAUSED
    assert trace.pause_only is True
    assert trace.stop_reason == "Runtime paused because the selected step was a pause report."
    assert trace.mutated_agent_registry is False
    assert trace.mutated_leaf_registry is False
    assert trace.mutated_workflow is False
    assert trace.mutated_node_metadata is False
    assert trace.runs_loop is False

    print("PASS: runtime_trace_records_pause_execution")
    print()


def test_runtime_trace_records_blocked_execution() -> None:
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
        scan_id="v5_25_5_blocked_scan",
        workflow=workflow,
        child_answer_result=child_answer_result,
    )

    plan = plan_next_runtime_step(
        scan_report=scan_report,
        plan_id="v5_25_5_blocked_plan",
    )

    execution_result = execute_planned_runtime_step(
        plan=plan,
        step_handlers={},
        execution_id="v5_25_5_blocked_execution",
    )

    trace = build_runtime_step_trace_report(
        scan_report=scan_report,
        plan=plan,
        execution_result=execution_result,
        trace_id="v5_25_5_blocked_trace",
    )

    assert trace.recorded is False
    assert trace.status == OBJECTIVE_AGENT_RUNTIME_TRACE_STATUS_BLOCKED
    assert trace.executed is False
    assert "missing_step_handler:consume_child_answer" in trace.blocking_flags
    assert trace.stop_reason == "Runtime paused because execution was blocked or failed."
    assert trace.runs_loop is False

    print("PASS: runtime_trace_records_blocked_execution")
    print()


def test_runtime_trace_blocks_missing_execution_result() -> None:
    scan_report, plan, execution_result = build_successful_one_step_runtime_artifacts()

    trace = build_runtime_step_trace_report(
        scan_report=scan_report,
        plan=plan,
        execution_result=None,
        trace_id="v5_25_5_missing_execution_trace",
    )

    assert trace.recorded is False
    assert trace.status == OBJECTIVE_AGENT_RUNTIME_TRACE_STATUS_BLOCKED
    assert "execution:missing_runtime_step_execution_result" in trace.blocking_flags
    assert trace.stop_reason == "Runtime trace stopped because execution result is missing."
    assert trace.executes_step is False
    assert trace.runs_loop is False

    print("PASS: runtime_trace_blocks_missing_execution_result")
    print()


def test_runtime_trace_serializes_to_plain_dict() -> None:
    scan_report, plan, execution_result = build_successful_one_step_runtime_artifacts()

    trace = build_runtime_step_trace_report(
        scan_report=scan_report,
        plan=plan,
        execution_result=execution_result,
        trace_id="v5_25_5_serialization_trace",
    )

    payload = trace.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_RUNTIME_TRACE_VERSION
    assert payload["recorded"] is True
    assert payload["selected_step_type"] == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER
    assert payload["stages"][0]["stage_name"] == "scan"
    assert payload["stages"][1]["stage_name"] == "plan"
    assert payload["stages"][2]["stage_name"] == "execute"
    assert payload["runs_loop"] is False
    assert payload["creates_runtime_tasks"] is False

    print("PASS: runtime_trace_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_runtime_trace_contract_exists()
    test_runtime_trace_boundary_summary_states_trace_only_rules()
    test_runtime_trace_records_successful_one_step_execution()
    test_runtime_trace_records_pause_execution()
    test_runtime_trace_records_blocked_execution()
    test_runtime_trace_blocks_missing_execution_result()
    test_runtime_trace_serializes_to_plain_dict()