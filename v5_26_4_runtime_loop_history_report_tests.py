from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_agent_runtime_executor import make_runtime_step_handler_result
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PAUSE_REPORT,
    make_runtime_loop_budget,
    make_runtime_loop_config,
)
from objective_agent_runtime_loop_history import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_STATUS_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_STATUS_BUILT,
    OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_VERSION,
    build_runtime_loop_history_report,
    format_runtime_loop_history_report,
    objective_agent_runtime_loop_history_boundary_summary,
    validate_runtime_loop_history_report,
)
from objective_agent_runtime_loop_runner import run_objective_agent_runtime_bounded_loop
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
)


# ============================================================
# PROJECT CRANKSHAFT V5.26.4
# RUNTIME LOOP HISTORY REPORT TESTS
# ============================================================
#
# What this test proves:
# - A V5.26.3 bounded loop run can be converted into a readable history log.
# - Each loop step becomes a normalized history record.
# - The report is suitable as a future UI/runtime history panel source.
#
# Boundary:
# - No loop execution inside history layer.
# - No one-step driver call inside history layer.
# - No stop evaluation inside history layer.
# - No scanner/planner/executor/trace behavior inside history layer.
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No Judgment routing/control.
# - No organic growth.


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


def build_two_step_loop_run():
    config = make_runtime_loop_config(
        loop_id="v5_26_4_two_step_loop",
        budget=make_runtime_loop_budget(max_steps=2),
    )

    def route_handler(step):
        return make_runtime_step_handler_result(
            handler_id="v5_26_4_route_handler",
            succeeded=True,
            result_ref="route_execution_result_1",
            result_summary="Routed planned child questions.",
            mutated_agent_registry=True,
            mutated_node_metadata=True,
        )

    def consume_handler(step):
        return make_runtime_step_handler_result(
            handler_id="v5_26_4_consume_handler",
            succeeded=True,
            result_ref="child_answer_consumption_result_1",
            result_summary="Consumed child answers.",
            mutated_agent_registry=True,
            mutated_node_metadata=True,
        )

    def provider(step_index, prior_records):
        workflow = make_workflow()

        if step_index == 1:
            return {
                "workflow": workflow,
                "child_question_plan": SimpleNamespace(
                    plan_id="child_question_plan_1",
                    planned_question_count=3,
                    target_node_id="objective_node_character_system",
                    target_node_label="Character System",
                ),
            }

        return {
            "workflow": workflow,
            "child_answer_result": SimpleNamespace(
                result_id="child_answer_result_1",
                built=True,
                built_answer_count=3,
                answer_context_count=3,
                asking_node_id="objective_node_character_system",
                asking_node_label="Character System",
            ),
        }

    return run_objective_agent_runtime_bounded_loop(
        config=config,
        run_id="v5_26_4_two_step_run",
        step_handlers={
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION: route_handler,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER: consume_handler,
        },
        step_input_provider=provider,
    )


def test_runtime_loop_history_contract_exists() -> None:
    import objective_agent_runtime_loop_history

    source = inspect.getsource(objective_agent_runtime_loop_history)

    assert (
        OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_VERSION
        == "v5_26_4_runtime_loop_history_report"
    )
    assert "class ObjectiveAgentRuntimeLoopHistoryRecord" in source
    assert "class ObjectiveAgentRuntimeLoopHistoryReport" in source
    assert "def build_runtime_loop_history_report" in source
    assert "def validate_runtime_loop_history_report" in source
    assert "def format_runtime_loop_history_report" in source
    assert "def objective_agent_runtime_loop_history_boundary_summary" in source

    print("PASS: runtime_loop_history_contract_exists")
    print()


def test_runtime_loop_history_boundary_summary_states_history_only_rules() -> None:
    summary = objective_agent_runtime_loop_history_boundary_summary()
    text = "\n".join(summary)

    assert "runtime loop history report" in text
    assert "bounded loop run" in text
    assert "one-step result" in text
    assert "stop evaluation" in text
    assert "history record" in text
    assert "selected step type" in text
    assert "execution status" in text
    assert "trace status" in text
    assert "future operator/UI history panels" in text
    assert "does not run a loop" in text
    assert "does not call the V5.25 one-step driver" in text
    assert "does not evaluate stop conditions" in text
    assert "does not scan runtime state" in text
    assert "does not plan a step" in text
    assert "does not execute a step" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text
    assert "No organic growth" in text

    print("PASS: runtime_loop_history_boundary_summary_states_history_only_rules")
    print()


def test_runtime_loop_history_builds_two_step_timeline() -> None:
    run_report = build_two_step_loop_run()

    history = build_runtime_loop_history_report(
        run_report=run_report,
        report_id="v5_26_4_two_step_history",
    )

    blockers = validate_runtime_loop_history_report(history)

    assert blockers == []
    assert history.version == OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_VERSION
    assert history.built is True
    assert history.status == OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_STATUS_BUILT
    assert history.report_id == "v5_26_4_two_step_history"
    assert history.loop_run_id == "v5_26_4_two_step_run"
    assert history.loop_id == "v5_26_4_two_step_loop"

    assert history.total_history_records == 2
    assert history.attempted_step_count == 2
    assert history.completed_step_count == 2
    assert history.failed_step_count == 0
    assert history.pause_step_count == 0
    assert history.final_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED

    first = history.history_records[0]
    second = history.history_records[1]

    assert first.record_index == 1
    assert first.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert first.executed is True
    assert first.traced is True
    assert first.result_ref == "route_execution_result_1"

    assert second.record_index == 2
    assert second.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER
    assert second.executed is True
    assert second.traced is True
    assert second.result_ref == "child_answer_consumption_result_1"

    assert len(history.timeline_summary) == 2
    assert "Step 1: route_child_question" in history.timeline_summary[0]
    assert "Step 2: consume_child_answer" in history.timeline_summary[1]

    assert history.builds_history_report is True
    assert history.reads_loop_run_report is True
    assert history.runs_loop is False
    assert history.calls_one_step_driver is False
    assert history.evaluates_stop_conditions is False
    assert history.scans_runtime_state is False
    assert history.plans_step is False
    assert history.executes_step is False
    assert history.traces_step is False
    assert history.creates_runtime_tasks is False
    assert history.mutates_runtime_topology is False
    assert history.mutates_objective_tree_structure is False
    assert history.calls_live_provider is False
    assert history.judgment_control_enabled is False
    assert history.organic_growth_enabled is False

    print("PASS: runtime_loop_history_builds_two_step_timeline")
    print(format_runtime_loop_history_report(history))
    print()


def test_runtime_loop_history_records_pause_run() -> None:
    config = make_runtime_loop_config(
        loop_id="v5_26_4_pause_loop",
        budget=make_runtime_loop_budget(max_steps=5),
    )

    run_report = run_objective_agent_runtime_bounded_loop(
        config=config,
        run_id="v5_26_4_pause_run",
        step_handlers={},
        step_input_provider=lambda step_index, prior_records: {},
    )

    history = build_runtime_loop_history_report(
        run_report=run_report,
        report_id="v5_26_4_pause_history",
    )

    assert validate_runtime_loop_history_report(history) == []
    assert history.built is True
    assert history.total_history_records == 1
    assert history.pause_step_count == 1
    assert history.final_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PAUSE_REPORT
    assert history.history_records[0].selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
    assert history.history_records[0].pause_only is True
    assert history.runs_loop is False
    assert history.calls_one_step_driver is False

    print("PASS: runtime_loop_history_records_pause_run")
    print()


def test_runtime_loop_history_blocks_missing_run_report() -> None:
    history = build_runtime_loop_history_report(
        run_report=None,
        report_id="v5_26_4_missing_run_history",
    )

    assert history.built is False
    assert history.status == OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_STATUS_BLOCKED
    assert "missing_runtime_loop_run_report" in history.blocking_flags
    assert history.runs_loop is False
    assert history.calls_one_step_driver is False

    print("PASS: runtime_loop_history_blocks_missing_run_report")
    print()


def test_runtime_loop_history_serializes_to_plain_dict() -> None:
    run_report = build_two_step_loop_run()

    history = build_runtime_loop_history_report(
        run_report=run_report,
        report_id="v5_26_4_serialization_history",
    )

    payload = history.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_VERSION
    assert payload["report_id"] == "v5_26_4_serialization_history"
    assert payload["total_history_records"] == 2
    assert payload["history_records"][0]["selected_step_type"] == (
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    )
    assert payload["history_records"][1]["selected_step_type"] == (
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER
    )
    assert payload["runs_loop"] is False
    assert payload["calls_one_step_driver"] is False
    assert payload["creates_runtime_tasks"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: runtime_loop_history_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_runtime_loop_history_contract_exists()
    test_runtime_loop_history_boundary_summary_states_history_only_rules()
    test_runtime_loop_history_builds_two_step_timeline()
    test_runtime_loop_history_records_pause_run()
    test_runtime_loop_history_blocks_missing_run_report()
    test_runtime_loop_history_serializes_to_plain_dict()