from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_HUMAN_INPUT_NEEDED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MISSING_HANDLER,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MISSING_OWNER,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_READY_FOR_REVIEW,
    make_runtime_loop_budget,
    make_runtime_loop_config,
)
from objective_agent_runtime_loop_stop import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATION_STATUS_CONTINUE,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATION_STATUS_STOP,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATOR_VERSION,
    evaluate_runtime_loop_stop_conditions,
    format_runtime_loop_stop_evaluation,
    make_loop_step_record_from_one_step_result,
    objective_agent_runtime_loop_stop_boundary_summary,
    validate_runtime_loop_stop_evaluation,
)
from objective_agent_runtime_one_step import (
    OBJECTIVE_AGENT_RUNTIME_ONE_STEP_KIND,
    OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_COMPLETED,
    OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_PAUSED,
    OBJECTIVE_AGENT_RUNTIME_ONE_STEP_VERSION,
    ObjectiveAgentRuntimeOneStepResult,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SURFACE_MISSING_OWNER,
)


# ============================================================
# PROJECT CRANKSHAFT V5.26.2
# RUNTIME LOOP STOP EVALUATOR TESTS
# ============================================================
#
# What this test proves:
# - V5.26 can evaluate whether a bounded loop should continue or stop.
# - The evaluator appends normalized loop step records.
# - Stop reasons are standardized and budget-based.
#
# Boundary:
# - No loop execution.
# - No one-step driver call.
# - No scanner.
# - No planner.
# - No executor.
# - No trace builder.
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No Judgment routing/control.
# - No organic growth.


def make_one_step_result(
    *,
    run_id: str = "one_step_1",
    selected_step_type: str = OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
    status: str = OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_COMPLETED,
    executed: bool = True,
    traced: bool = True,
    pause_only: bool = False,
    blocking_flags: list[str] | None = None,
):
    return ObjectiveAgentRuntimeOneStepResult(
        version=OBJECTIVE_AGENT_RUNTIME_ONE_STEP_VERSION,
        completed=bool(executed and not blocking_flags),
        run_id=run_id,
        run_kind=OBJECTIVE_AGENT_RUNTIME_ONE_STEP_KIND,
        status=status,
        selected_step_id=f"{run_id}_step",
        selected_step_type=selected_step_type,
        selected_step_priority=100,
        candidate_step_count=1,
        eligible_step_count=1,
        skipped_step_count=0,
        executed=executed,
        execution_status="runtime_step_executed" if executed else "runtime_step_execution_blocked",
        traced=traced,
        trace_status="runtime_step_trace_recorded" if traced else "runtime_step_trace_blocked",
        result_ref=f"{run_id}_result",
        result_summary=f"{selected_step_type} completed.",
        pause_after_step=True,
        pause_only=pause_only,
        stop_reason=(
            "Runtime paused because the selected step was a pause report."
            if pause_only
            else "Runtime paused after executing exactly one selected step."
        ),
        runs_loop=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
        blocking_flags=list(blocking_flags or []),
    )


def test_runtime_loop_stop_evaluator_contract_exists() -> None:
    import objective_agent_runtime_loop_stop

    source = inspect.getsource(objective_agent_runtime_loop_stop)

    assert (
        OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATOR_VERSION
        == "v5_26_2_runtime_loop_stop_evaluator"
    )
    assert "class ObjectiveAgentRuntimeLoopStopEvaluation" in source
    assert "def make_loop_step_record_from_one_step_result" in source
    assert "def infer_runtime_loop_stop_reason" in source
    assert "def evaluate_runtime_loop_stop_conditions" in source
    assert "def validate_runtime_loop_stop_evaluation" in source
    assert "def format_runtime_loop_stop_evaluation" in source
    assert "def objective_agent_runtime_loop_stop_boundary_summary" in source

    print("PASS: runtime_loop_stop_evaluator_contract_exists")
    print()


def test_runtime_loop_stop_boundary_summary_states_evaluator_only_rules() -> None:
    summary = objective_agent_runtime_loop_stop_boundary_summary()
    text = "\n".join(summary)

    assert "whether a bounded runtime loop should continue or stop" in text
    assert "loop config and budget" in text
    assert "prior loop step records" in text
    assert "latest V5.25 one-step result" in text
    assert "appends a normalized loop step record" in text
    assert "standard V5.26 stop reasons" in text
    assert "max steps" in text
    assert "missing handler" in text
    assert "missing owner" in text
    assert "human input needed" in text
    assert "completed target chain" in text
    assert "does not run a loop" in text
    assert "does not call the V5.25 one-step driver" in text
    assert "does not scan runtime state" in text
    assert "does not plan a step" in text
    assert "does not execute a step" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text
    assert "No organic growth" in text

    print("PASS: runtime_loop_stop_boundary_summary_states_evaluator_only_rules")
    print()


def test_runtime_loop_stop_evaluator_continues_before_budget_limit() -> None:
    config = make_runtime_loop_config(
        loop_id="v5_26_2_continue_loop",
        budget=make_runtime_loop_budget(max_steps=3),
    )

    latest = make_one_step_result(
        run_id="one_step_1",
        selected_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
    )

    evaluation = evaluate_runtime_loop_stop_conditions(
        config=config,
        prior_step_records=[],
        latest_result=latest,
        evaluation_id="v5_26_2_continue_evaluation",
    )

    blockers = validate_runtime_loop_stop_evaluation(evaluation)

    assert blockers == []
    assert evaluation.evaluated is True
    assert evaluation.status == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATION_STATUS_CONTINUE
    assert evaluation.should_continue is True
    assert evaluation.stop_reason == ""
    assert evaluation.configured_max_steps == 3
    assert evaluation.prior_step_count == 0
    assert evaluation.updated_step_count == 1
    assert evaluation.completed_step_count == 1
    assert evaluation.failed_step_count == 0
    assert evaluation.pause_step_count == 0
    assert evaluation.latest_step_record is not None
    assert evaluation.latest_selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION

    assert evaluation.evaluates_stop_conditions is True
    assert evaluation.appends_step_record is True
    assert evaluation.uses_loop_budget is True
    assert evaluation.normalizes_stop_reason is True

    assert evaluation.runs_loop is False
    assert evaluation.calls_one_step_driver is False
    assert evaluation.scans_runtime_state is False
    assert evaluation.plans_step is False
    assert evaluation.executes_step is False
    assert evaluation.traces_step is False
    assert evaluation.creates_runtime_tasks is False
    assert evaluation.mutates_runtime_topology is False
    assert evaluation.mutates_objective_tree_structure is False
    assert evaluation.calls_live_provider is False
    assert evaluation.judgment_control_enabled is False
    assert evaluation.organic_growth_enabled is False

    print("PASS: runtime_loop_stop_evaluator_continues_before_budget_limit")
    print(format_runtime_loop_stop_evaluation(evaluation))
    print()


def test_runtime_loop_stop_evaluator_stops_at_max_steps() -> None:
    config = make_runtime_loop_config(
        loop_id="v5_26_2_max_steps_loop",
        budget=make_runtime_loop_budget(max_steps=2),
    )

    first = make_loop_step_record_from_one_step_result(
        step_index=1,
        one_step_result=make_one_step_result(run_id="one_step_1"),
    )

    latest = make_one_step_result(
        run_id="one_step_2",
        selected_step_type="answer_child_question",
    )

    evaluation = evaluate_runtime_loop_stop_conditions(
        config=config,
        prior_step_records=[first],
        latest_result=latest,
        evaluation_id="v5_26_2_max_steps_evaluation",
    )

    assert validate_runtime_loop_stop_evaluation(evaluation) == []
    assert evaluation.should_continue is False
    assert evaluation.status == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATION_STATUS_STOP
    assert evaluation.stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED
    assert evaluation.updated_step_count == 2
    assert evaluation.completed_step_count == 2

    print("PASS: runtime_loop_stop_evaluator_stops_at_max_steps")
    print()


def test_runtime_loop_stop_evaluator_stops_on_pause_report() -> None:
    config = make_runtime_loop_config(
        loop_id="v5_26_2_pause_loop",
        budget=make_runtime_loop_budget(max_steps=5),
    )

    latest = make_one_step_result(
        run_id="pause_step",
        selected_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
        status=OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_PAUSED,
        pause_only=True,
    )

    evaluation = evaluate_runtime_loop_stop_conditions(
        config=config,
        prior_step_records=[],
        latest_result=latest,
        evaluation_id="v5_26_2_pause_evaluation",
    )

    assert validate_runtime_loop_stop_evaluation(evaluation) == []
    assert evaluation.should_continue is False
    assert evaluation.stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PAUSE_REPORT
    assert evaluation.pause_step_count == 1

    print("PASS: runtime_loop_stop_evaluator_stops_on_pause_report")
    print()


def test_runtime_loop_stop_evaluator_stops_on_missing_handler() -> None:
    config = make_runtime_loop_config(
        loop_id="v5_26_2_missing_handler_loop",
        budget=make_runtime_loop_budget(max_steps=5),
    )

    latest = make_one_step_result(
        run_id="missing_handler_step",
        selected_step_type="consume_child_answer",
        status=OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_BLOCKED,
        executed=False,
        traced=False,
        blocking_flags=["missing_step_handler:consume_child_answer"],
    )

    evaluation = evaluate_runtime_loop_stop_conditions(
        config=config,
        prior_step_records=[],
        latest_result=latest,
        evaluation_id="v5_26_2_missing_handler_evaluation",
    )

    assert evaluation.should_continue is False
    assert evaluation.stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MISSING_HANDLER
    assert evaluation.failed_step_count == 1

    print("PASS: runtime_loop_stop_evaluator_stops_on_missing_handler")
    print()


def test_runtime_loop_stop_evaluator_maps_special_stop_conditions() -> None:
    config = make_runtime_loop_config(
        loop_id="v5_26_2_special_stops_loop",
        budget=make_runtime_loop_budget(max_steps=5),
    )

    base = make_one_step_result(run_id="special_step")

    missing_owner = evaluate_runtime_loop_stop_conditions(
        config=config,
        prior_step_records=[],
        latest_result=make_one_step_result(
            run_id="missing_owner_step",
            selected_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SURFACE_MISSING_OWNER,
        ),
    )

    human_needed = evaluate_runtime_loop_stop_conditions(
        config=config,
        prior_step_records=[],
        latest_result=base,
        human_input_needed=True,
    )

    ready_review = evaluate_runtime_loop_stop_conditions(
        config=config,
        prior_step_records=[],
        latest_result=base,
        ready_for_review=True,
    )

    provider_disabled = evaluate_runtime_loop_stop_conditions(
        config=config,
        prior_step_records=[],
        latest_result=base,
        provider_needed=True,
    )

    completed_chain = evaluate_runtime_loop_stop_conditions(
        config=config,
        prior_step_records=[],
        latest_result=make_one_step_result(
            run_id="consume_uphill_step",
            selected_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
        ),
    )

    explicit_completed_chain = evaluate_runtime_loop_stop_conditions(
        config=config,
        prior_step_records=[],
        latest_result=base,
        target_chain_complete=True,
    )

    assert missing_owner.stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MISSING_OWNER
    assert human_needed.stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_HUMAN_INPUT_NEEDED
    assert ready_review.stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_READY_FOR_REVIEW
    assert provider_disabled.stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED
    assert completed_chain.stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN
    assert explicit_completed_chain.stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN

    for evaluation in [
        missing_owner,
        human_needed,
        ready_review,
        provider_disabled,
        completed_chain,
        explicit_completed_chain,
    ]:
        assert evaluation.should_continue is False
        assert evaluation.runs_loop is False
        assert evaluation.calls_one_step_driver is False

    print("PASS: runtime_loop_stop_evaluator_maps_special_stop_conditions")
    print()


def test_runtime_loop_stop_evaluator_blocks_missing_inputs() -> None:
    config = make_runtime_loop_config(
        loop_id="v5_26_2_missing_inputs_loop",
        budget=make_runtime_loop_budget(max_steps=5),
    )

    missing_config = evaluate_runtime_loop_stop_conditions(
        config=None,
        prior_step_records=[],
        latest_result=make_one_step_result(),
        evaluation_id="v5_26_2_missing_config_evaluation",
    )

    missing_result = evaluate_runtime_loop_stop_conditions(
        config=config,
        prior_step_records=[],
        latest_result=None,
        evaluation_id="v5_26_2_missing_result_evaluation",
    )

    assert missing_config.evaluated is False
    assert OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED == missing_config.stop_reason
    assert "missing_runtime_loop_config" in missing_config.blocking_flags

    assert missing_result.evaluated is False
    assert OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED == missing_result.stop_reason
    assert "missing_runtime_one_step_result" in missing_result.blocking_flags

    print("PASS: runtime_loop_stop_evaluator_blocks_missing_inputs")
    print()


def test_runtime_loop_stop_evaluation_serializes_to_plain_dict() -> None:
    config = make_runtime_loop_config(
        loop_id="v5_26_2_serialization_loop",
        budget=make_runtime_loop_budget(max_steps=3),
    )

    latest = make_one_step_result(
        run_id="serialization_step",
        selected_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
    )

    evaluation = evaluate_runtime_loop_stop_conditions(
        config=config,
        prior_step_records=[],
        latest_result=latest,
        evaluation_id="v5_26_2_serialization_evaluation",
    )

    payload = evaluation.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATOR_VERSION
    assert payload["evaluation_id"] == "v5_26_2_serialization_evaluation"
    assert payload["should_continue"] is True
    assert payload["latest_step_record"]["run_id"] == "serialization_step"
    assert payload["updated_step_records"][0]["selected_step_type"] == (
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    )
    assert payload["runs_loop"] is False
    assert payload["calls_one_step_driver"] is False
    assert payload["creates_runtime_tasks"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: runtime_loop_stop_evaluation_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_runtime_loop_stop_evaluator_contract_exists()
    test_runtime_loop_stop_boundary_summary_states_evaluator_only_rules()
    test_runtime_loop_stop_evaluator_continues_before_budget_limit()
    test_runtime_loop_stop_evaluator_stops_at_max_steps()
    test_runtime_loop_stop_evaluator_stops_on_pause_report()
    test_runtime_loop_stop_evaluator_stops_on_missing_handler()
    test_runtime_loop_stop_evaluator_maps_special_stop_conditions()
    test_runtime_loop_stop_evaluator_blocks_missing_inputs()
    test_runtime_loop_stop_evaluation_serializes_to_plain_dict()