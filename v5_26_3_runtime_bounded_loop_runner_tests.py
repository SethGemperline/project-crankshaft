from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_agent_runtime_executor import make_runtime_step_handler_result
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_COMPLETED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MISSING_HANDLER,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PAUSE_REPORT,
    make_runtime_loop_budget,
    make_runtime_loop_config,
)
from objective_agent_runtime_loop_runner import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_STATUS_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_STATUS_COMPLETED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION,
    format_runtime_loop_run_report,
    objective_agent_runtime_loop_runner_boundary_summary,
    run_objective_agent_runtime_bounded_loop,
    validate_runtime_loop_run_report,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
)


# ============================================================
# PROJECT CRANKSHAFT V5.26.3
# RUNTIME BOUNDED LOOP RUNNER TESTS
# ============================================================
#
# What this test proves:
# - V5.26 can run a bounded deterministic loop.
# - The loop repeatedly calls the V5.25 one-step driver.
# - The loop uses the V5.26.2 stop evaluator after each step.
# - The loop stops on budget, pause, missing handler, or configured stop.
#
# Boundary:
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


def test_runtime_loop_runner_contract_exists() -> None:
    import objective_agent_runtime_loop_runner

    source = inspect.getsource(objective_agent_runtime_loop_runner)

    assert (
        OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION
        == "v5_26_3_runtime_bounded_loop_runner"
    )
    assert "class ObjectiveAgentRuntimeLoopRunReport" in source
    assert "def run_objective_agent_runtime_bounded_loop" in source
    assert "def validate_runtime_loop_run_report" in source
    assert "def format_runtime_loop_run_report" in source
    assert "def objective_agent_runtime_loop_runner_boundary_summary" in source

    print("PASS: runtime_loop_runner_contract_exists")
    print()


def test_runtime_loop_runner_boundary_summary_states_bounded_loop_rules() -> None:
    summary = objective_agent_runtime_loop_runner_boundary_summary()
    text = "\n".join(summary)

    assert "deterministic bounded runtime loop" in text
    assert "V5.25 one-step driver" in text
    assert "explicit V5.26.1 loop budget" in text
    assert "V5.26.2 stop evaluator" in text
    assert "one-step results" in text
    assert "stop evaluations" in text
    assert "final loop result" in text
    assert "max steps" in text
    assert "missing handler" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text
    assert "No organic growth" in text

    print("PASS: runtime_loop_runner_boundary_summary_states_bounded_loop_rules")
    print()


def test_runtime_loop_runner_runs_two_steps_and_stops_at_budget() -> None:
    config = make_runtime_loop_config(
        loop_id="v5_26_3_two_step_loop",
        budget=make_runtime_loop_budget(max_steps=2),
    )

    handler_calls = []

    def route_handler(step):
        handler_calls.append(step.step_type)

        return make_runtime_step_handler_result(
            handler_id="v5_26_3_route_handler",
            succeeded=True,
            result_ref="route_execution_result_1",
            result_summary="Routed planned child questions.",
            mutated_agent_registry=True,
            mutated_node_metadata=True,
        )

    def consume_handler(step):
        handler_calls.append(step.step_type)

        return make_runtime_step_handler_result(
            handler_id="v5_26_3_consume_handler",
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

    report = run_objective_agent_runtime_bounded_loop(
        config=config,
        run_id="v5_26_3_two_step_run",
        step_handlers={
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION: route_handler,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER: consume_handler,
        },
        step_input_provider=provider,
    )

    blockers = validate_runtime_loop_run_report(report)

    assert blockers == []
    assert report.version == OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION
    assert report.ran is True
    assert report.status == OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_STATUS_COMPLETED
    assert report.final_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED
    assert report.attempted_step_count == 2
    assert report.completed_step_count == 2
    assert report.failed_step_count == 0
    assert report.pause_step_count == 0

    assert handler_calls == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    ]

    assert len(report.one_step_results) == 2
    assert len(report.stop_evaluations) == 2
    assert report.loop_result is not None
    assert report.loop_result.status == OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_COMPLETED
    assert report.loop_result.stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED
    assert report.loop_result.ran_bounded_loop is True
    assert report.loop_result.used_v5_25_one_step_driver is True

    assert report.runs_bounded_loop is True
    assert report.uses_v5_25_one_step_driver is True
    assert report.uses_v5_26_stop_evaluator is True
    assert report.deterministic_control_only is True

    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.recursive_execution_started is False
    assert report.calls_live_provider is False
    assert report.judgment_control_enabled is False
    assert report.organic_growth_enabled is False

    print("PASS: runtime_loop_runner_runs_two_steps_and_stops_at_budget")
    print(format_runtime_loop_run_report(report))
    print()


def test_runtime_loop_runner_stops_on_pause_report() -> None:
    config = make_runtime_loop_config(
        loop_id="v5_26_3_pause_loop",
        budget=make_runtime_loop_budget(max_steps=5),
    )

    report = run_objective_agent_runtime_bounded_loop(
        config=config,
        run_id="v5_26_3_pause_run",
        step_handlers={},
        step_input_provider=lambda step_index, prior_records: {},
    )

    assert validate_runtime_loop_run_report(report) == []
    assert report.ran is True
    assert report.final_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PAUSE_REPORT
    assert report.attempted_step_count == 1
    assert report.pause_step_count == 1
    assert report.one_step_results[0].selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
    assert report.creates_runtime_tasks is False
    assert report.organic_growth_enabled is False

    print("PASS: runtime_loop_runner_stops_on_pause_report")
    print()


def test_runtime_loop_runner_stops_on_missing_handler() -> None:
    config = make_runtime_loop_config(
        loop_id="v5_26_3_missing_handler_loop",
        budget=make_runtime_loop_budget(max_steps=5),
    )

    workflow = make_workflow()

    report = run_objective_agent_runtime_bounded_loop(
        config=config,
        run_id="v5_26_3_missing_handler_run",
        step_handlers={},
        step_input_provider=lambda step_index, prior_records: {
            "workflow": workflow,
            "child_answer_result": SimpleNamespace(
                result_id="child_answer_result_1",
                built=True,
                built_answer_count=3,
                answer_context_count=3,
                asking_node_id="objective_node_character_system",
                asking_node_label="Character System",
            ),
        },
    )

    assert report.ran is True
    assert report.status == OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_STATUS_BLOCKED
    assert report.final_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MISSING_HANDLER
    assert report.attempted_step_count == 1
    assert report.failed_step_count == 1
    assert "missing_step_handler:consume_child_answer" in report.blocking_flags
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False

    print("PASS: runtime_loop_runner_stops_on_missing_handler")
    print()


def test_runtime_loop_runner_blocks_invalid_config() -> None:
    bad_config = make_runtime_loop_config(
        loop_id="v5_26_3_bad_config_loop",
        budget=make_runtime_loop_budget(
            max_steps=0,
            provider_calls_allowed=True,
        ),
    )

    report = run_objective_agent_runtime_bounded_loop(
        config=bad_config,
        run_id="v5_26_3_bad_config_run",
        step_handlers={},
    )

    assert report.ran is False
    assert report.status == OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_STATUS_BLOCKED
    assert "runtime_loop_budget_max_steps_must_be_at_least_1" in report.blocking_flags
    assert "v5_26_1_loop_budget_may_not_allow_provider_calls" in report.blocking_flags
    assert report.creates_runtime_tasks is False
    assert report.calls_live_provider is False

    print("PASS: runtime_loop_runner_blocks_invalid_config")
    print()


def test_runtime_loop_runner_serializes_to_plain_dict() -> None:
    config = make_runtime_loop_config(
        loop_id="v5_26_3_serialization_loop",
        budget=make_runtime_loop_budget(max_steps=1),
    )

    report = run_objective_agent_runtime_bounded_loop(
        config=config,
        run_id="v5_26_3_serialization_run",
        step_handlers={},
        step_input_provider=lambda step_index, prior_records: {},
    )

    payload = report.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION
    assert payload["run_id"] == "v5_26_3_serialization_run"
    assert payload["loop_result"]["loop_id"] == "v5_26_3_serialization_loop"
    assert payload["one_step_results"][0]["selected_step_type"] == (
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
    )
    assert payload["stop_evaluations"][0]["stop_reason"] == (
        OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PAUSE_REPORT
    )
    assert payload["creates_runtime_tasks"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: runtime_loop_runner_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_runtime_loop_runner_contract_exists()
    test_runtime_loop_runner_boundary_summary_states_bounded_loop_rules()
    test_runtime_loop_runner_runs_two_steps_and_stops_at_budget()
    test_runtime_loop_runner_stops_on_pause_report()
    test_runtime_loop_runner_stops_on_missing_handler()
    test_runtime_loop_runner_blocks_invalid_config()
    test_runtime_loop_runner_serializes_to_plain_dict()