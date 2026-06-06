from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_agent_runtime_executor import make_runtime_step_handler_result
from objective_agent_runtime_one_step import (
    OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_COMPLETED,
    OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_PAUSED,
    OBJECTIVE_AGENT_RUNTIME_ONE_STEP_VERSION,
    format_runtime_one_step_result,
    objective_agent_runtime_one_step_boundary_summary,
    run_objective_agent_runtime_one_step,
    validate_runtime_one_step_result,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
)


# ============================================================
# PROJECT CRANKSHAFT V5.25.6
# RUNTIME ONE-STEP DRIVER TESTS
# ============================================================
#
# What this test proves:
# - The runtime can coordinate scan -> plan -> execute -> trace once.
# - It executes at most one planned step.
# - It pauses after that step.
# - It returns all intermediate artifacts for inspection.
#
# Boundary:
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


def test_runtime_one_step_contract_exists() -> None:
    import objective_agent_runtime_one_step

    source = inspect.getsource(objective_agent_runtime_one_step)

    assert OBJECTIVE_AGENT_RUNTIME_ONE_STEP_VERSION == "v5_25_6_runtime_one_step_driver"
    assert "class ObjectiveAgentRuntimeOneStepResult" in source
    assert "def run_objective_agent_runtime_one_step" in source
    assert "def validate_runtime_one_step_result" in source
    assert "def format_runtime_one_step_result" in source
    assert "def objective_agent_runtime_one_step_boundary_summary" in source

    print("PASS: runtime_one_step_contract_exists")
    print()


def test_runtime_one_step_boundary_summary_states_one_step_rules() -> None:
    summary = objective_agent_runtime_one_step_boundary_summary()
    text = "\n".join(summary)

    assert "one deterministic runtime step cycle" in text
    assert "scan" in text
    assert "plan" in text
    assert "execute" in text
    assert "trace" in text
    assert "executes at most one selected planned runtime step" in text
    assert "pauses after the selected step" in text
    assert "does not run a loop" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: runtime_one_step_boundary_summary_states_one_step_rules")
    print()


def test_runtime_one_step_executes_consume_child_answer_path() -> None:
    workflow = make_workflow()

    child_answer_result = SimpleNamespace(
        result_id="child_answer_result_1",
        built=True,
        built_answer_count=3,
        answer_context_count=3,
        asking_node_id="objective_node_character_system",
        asking_node_label="Character System",
    )

    handler_calls = []

    def consume_child_answer_handler(step):
        handler_calls.append(step.step_id)

        return make_runtime_step_handler_result(
            handler_id="v5_25_6_consume_child_answer_handler",
            succeeded=True,
            result_ref="child_answer_consumption_result_1",
            result_summary="Consumed three child answer packets at asking node.",
            mutated_agent_registry=True,
            mutated_node_metadata=True,
        )

    result = run_objective_agent_runtime_one_step(
        run_id="v5_25_6_consume_child_one_step",
        step_handlers={
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER: consume_child_answer_handler,
        },
        workflow=workflow,
        child_answer_result=child_answer_result,
    )

    blockers = validate_runtime_one_step_result(result)

    assert blockers == []
    assert result.version == OBJECTIVE_AGENT_RUNTIME_ONE_STEP_VERSION
    assert result.completed is True
    assert result.status == OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_COMPLETED
    assert result.run_id == "v5_25_6_consume_child_one_step"
    assert result.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER

    assert result.candidate_step_count == 1
    assert result.eligible_step_count == 1
    assert result.skipped_step_count == 0

    assert result.executed is True
    assert result.traced is True
    assert result.result_ref == "child_answer_consumption_result_1"
    assert result.result_summary == "Consumed three child answer packets at asking node."
    assert result.pause_after_step is True
    assert result.pause_only is False
    assert result.stop_reason == "Runtime paused after executing exactly one selected step."

    assert len(handler_calls) == 1

    assert result.scan_report is not None
    assert result.plan is not None
    assert result.execution_result is not None
    assert result.trace_report is not None

    assert result.mutated_agent_registry is True
    assert result.mutated_node_metadata is True
    assert result.mutated_leaf_registry is False
    assert result.mutated_workflow is False

    assert result.scans_runtime_state is True
    assert result.chooses_next_step is True
    assert result.executes_one_step is True
    assert result.records_trace is True
    assert result.pauses_after_step is True

    assert result.runs_loop is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False
    assert result.recursive_execution_started is False
    assert result.calls_live_provider is False
    assert result.judgment_control_enabled is False

    print("PASS: runtime_one_step_executes_consume_child_answer_path")
    print(format_runtime_one_step_result(result))
    print()


def test_runtime_one_step_executes_pause_when_no_eligible_step() -> None:
    result = run_objective_agent_runtime_one_step(
        run_id="v5_25_6_pause_one_step",
        step_handlers={},
    )

    assert validate_runtime_one_step_result(result) == []
    assert result.completed is True
    assert result.status == OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_PAUSED
    assert result.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
    assert result.executed is True
    assert result.traced is True
    assert result.pause_only is True
    assert result.pause_after_step is True
    assert result.stop_reason == "Runtime paused because the selected step was a pause report."
    assert result.runs_loop is False
    assert result.creates_runtime_tasks is False

    print("PASS: runtime_one_step_executes_pause_when_no_eligible_step")
    print()


def test_runtime_one_step_blocks_missing_handler() -> None:
    workflow = make_workflow()

    child_answer_result = SimpleNamespace(
        result_id="child_answer_result_1",
        built=True,
        built_answer_count=3,
        answer_context_count=3,
        asking_node_id="objective_node_character_system",
        asking_node_label="Character System",
    )

    result = run_objective_agent_runtime_one_step(
        run_id="v5_25_6_missing_handler_one_step",
        step_handlers={},
        workflow=workflow,
        child_answer_result=child_answer_result,
    )

    assert result.completed is False
    assert result.status == OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_BLOCKED
    assert result.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER
    assert result.executed is False
    assert result.traced is False
    assert "missing_step_handler:consume_child_answer" in result.blocking_flags
    assert result.runs_loop is False

    print("PASS: runtime_one_step_blocks_missing_handler")
    print()


def test_runtime_one_step_selects_only_highest_priority_candidate() -> None:
    workflow = make_workflow()

    child_question_plan = SimpleNamespace(
        plan_id="child_question_plan_1",
        planned_question_count=3,
        target_node_id="objective_node_character_system",
        target_node_label="Character System",
    )

    leaf_need_plan = SimpleNamespace(
        plan_id="leaf_need_plan_1",
        planned_leaf_need_count=1,
        target_node_id="objective_node_character_system",
        target_node_label="Character System",
    )

    handler_calls = []

    def route_handler(step):
        handler_calls.append(step.step_type)

        return make_runtime_step_handler_result(
            handler_id="v5_25_6_route_child_question_handler",
            succeeded=True,
            result_ref="child_route_execution_result_1",
            result_summary="Routed planned child questions one layer down.",
            mutated_agent_registry=True,
            mutated_node_metadata=True,
        )

    result = run_objective_agent_runtime_one_step(
        run_id="v5_25_6_multi_candidate_one_step",
        step_handlers={
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION: route_handler,
        },
        workflow=workflow,
        child_question_plan=child_question_plan,
        leaf_need_plan=leaf_need_plan,
    )

    assert validate_runtime_one_step_result(result) == []
    assert result.completed is True
    assert result.status == OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_COMPLETED
    assert result.candidate_step_count == 2
    assert result.eligible_step_count == 2
    assert result.skipped_step_count == 1
    assert result.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert handler_calls == [OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION]
    assert result.runs_loop is False

    print("PASS: runtime_one_step_selects_only_highest_priority_candidate")
    print()


def test_runtime_one_step_serializes_to_plain_dict() -> None:
    result = run_objective_agent_runtime_one_step(
        run_id="v5_25_6_serialization_one_step",
        step_handlers={},
    )

    payload = result.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_RUNTIME_ONE_STEP_VERSION
    assert payload["run_id"] == "v5_25_6_serialization_one_step"
    assert payload["selected_step_type"] == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
    assert payload["scan_report"]["scan_id"] == "v5_25_6_serialization_one_step_scan"
    assert payload["plan"]["plan_id"] == "v5_25_6_serialization_one_step_plan"
    assert payload["execution_result"]["execution_id"] == (
        "v5_25_6_serialization_one_step_execution"
    )
    assert payload["trace_report"]["trace_id"] == "v5_25_6_serialization_one_step_trace"
    assert payload["runs_loop"] is False
    assert payload["creates_runtime_tasks"] is False

    print("PASS: runtime_one_step_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_runtime_one_step_contract_exists()
    test_runtime_one_step_boundary_summary_states_one_step_rules()
    test_runtime_one_step_executes_consume_child_answer_path()
    test_runtime_one_step_executes_pause_when_no_eligible_step()
    test_runtime_one_step_blocks_missing_handler()
    test_runtime_one_step_selects_only_highest_priority_candidate()
    test_runtime_one_step_serializes_to_plain_dict()