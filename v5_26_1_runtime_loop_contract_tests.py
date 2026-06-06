from __future__ import annotations

import inspect

from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_CONTRACT_VERSION,
    OBJECTIVE_AGENT_RUNTIME_LOOP_KIND,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_COMPLETED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_CONFIGURED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_NO_ELIGIBLE_STEP,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASONS,
    format_runtime_loop_config,
    format_runtime_loop_result,
    make_runtime_loop_budget,
    make_runtime_loop_config,
    make_runtime_loop_result,
    make_runtime_loop_step_record,
    objective_agent_runtime_loop_contract_boundary_summary,
    validate_runtime_loop_budget,
    validate_runtime_loop_config,
    validate_runtime_loop_result,
)


# ============================================================
# PROJECT CRANKSHAFT V5.26.1
# RUNTIME LOOP CONTRACT TESTS
# ============================================================
#
# What this test proves:
# - V5.26 now has a deterministic bounded loop contract.
# - Loop budgets are explicit.
# - Stop reasons are standardized.
# - Loop step records and final loop results are serializable.
#
# Boundary:
# - No scanner.
# - No planner.
# - No executor.
# - No trace builder.
# - No one-step driver call.
# - No loop execution.
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No Judgment routing/control.
# - No organic growth.


def test_runtime_loop_contract_exists() -> None:
    import objective_agent_runtime_loop_contract

    source = inspect.getsource(objective_agent_runtime_loop_contract)

    assert (
        OBJECTIVE_AGENT_RUNTIME_LOOP_CONTRACT_VERSION
        == "v5_26_1_runtime_loop_contract"
    )
    assert "class ObjectiveAgentRuntimeLoopBudget" in source
    assert "class ObjectiveAgentRuntimeLoopConfig" in source
    assert "class ObjectiveAgentRuntimeLoopStepRecord" in source
    assert "class ObjectiveAgentRuntimeLoopResult" in source
    assert "def make_runtime_loop_budget" in source
    assert "def make_runtime_loop_config" in source
    assert "def make_runtime_loop_step_record" in source
    assert "def make_runtime_loop_result" in source
    assert "def validate_runtime_loop_budget" in source
    assert "def validate_runtime_loop_config" in source
    assert "def validate_runtime_loop_result" in source
    assert "def format_runtime_loop_config" in source
    assert "def format_runtime_loop_result" in source
    assert "def objective_agent_runtime_loop_contract_boundary_summary" in source

    print("PASS: runtime_loop_contract_exists")
    print()


def test_runtime_loop_stop_reasons_cover_v5_26_guardrails() -> None:
    assert OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED in OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASONS
    assert OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_NO_ELIGIBLE_STEP in OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASONS
    assert "pause_report" in OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASONS
    assert "blocked" in OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASONS
    assert "error" in OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASONS
    assert "missing_handler" in OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASONS
    assert "missing_owner" in OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASONS
    assert "human_input_needed" in OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASONS
    assert "ready_for_review" in OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASONS
    assert OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN in OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASONS
    assert "provider_disabled" in OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASONS
    assert "judgment_required" in OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASONS

    assert len(OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASONS) == 13

    print("PASS: runtime_loop_stop_reasons_cover_v5_26_guardrails")
    print()


def test_runtime_loop_boundary_summary_states_contract_only_rules() -> None:
    summary = objective_agent_runtime_loop_contract_boundary_summary()
    text = "\n".join(summary)

    assert "deterministic bounded runtime loop contract" in text
    assert "explicit loop budgets" in text
    assert "standard stop reasons" in text
    assert "per-step loop records" in text
    assert "final loop result shape" in text
    assert "V5.25 one-step driver" in text
    assert "does not scan runtime state" in text
    assert "does not plan a step" in text
    assert "does not execute a step" in text
    assert "does not trace a step" in text
    assert "does not run a loop" in text
    assert "does not call the V5.25 one-step driver" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text
    assert "No organic growth" in text

    print("PASS: runtime_loop_boundary_summary_states_contract_only_rules")
    print()


def test_runtime_loop_budget_validates_safe_defaults() -> None:
    budget = make_runtime_loop_budget(
        max_steps=5,
        max_failures=1,
        max_pause_reports=1,
    )

    blockers = validate_runtime_loop_budget(budget)

    assert blockers == []
    assert budget.max_steps == 5
    assert budget.max_failures == 1
    assert budget.max_pause_reports == 1
    assert budget.require_trace_for_each_step is True
    assert budget.require_explicit_handlers is True
    assert budget.provider_calls_allowed is False
    assert budget.judgment_control_allowed is False
    assert budget.organic_growth_allowed is False

    print("PASS: runtime_loop_budget_validates_safe_defaults")
    print()


def test_runtime_loop_budget_blocks_unsafe_future_capabilities() -> None:
    budget = make_runtime_loop_budget(
        max_steps=0,
        max_failures=-1,
        max_pause_reports=-1,
        provider_calls_allowed=True,
        judgment_control_allowed=True,
        organic_growth_allowed=True,
    )

    blockers = validate_runtime_loop_budget(budget)

    assert "runtime_loop_budget_max_steps_must_be_at_least_1" in blockers
    assert "runtime_loop_budget_max_failures_must_not_be_negative" in blockers
    assert "runtime_loop_budget_max_pause_reports_must_not_be_negative" in blockers
    assert "v5_26_1_loop_budget_may_not_allow_provider_calls" in blockers
    assert "v5_26_1_loop_budget_may_not_allow_judgment_control" in blockers
    assert "v5_26_1_loop_budget_may_not_allow_organic_growth" in blockers

    print("PASS: runtime_loop_budget_blocks_unsafe_future_capabilities")
    print()


def test_runtime_loop_config_represents_bounded_deterministic_loop() -> None:
    config = make_runtime_loop_config(
        loop_id="v5_26_1_test_loop",
        budget=make_runtime_loop_budget(max_steps=4),
        target_summary="Run bounded runtime steps over fixed tree.",
        operator_goal="Keep moving until blocked or budget reached.",
        created_at="2026-06-06T13:00:00+00:00",
    )

    blockers = validate_runtime_loop_config(config)

    assert blockers == []
    assert config.version == OBJECTIVE_AGENT_RUNTIME_LOOP_CONTRACT_VERSION
    assert config.loop_id == "v5_26_1_test_loop"
    assert config.loop_kind == OBJECTIVE_AGENT_RUNTIME_LOOP_KIND
    assert config.status == OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_CONFIGURED
    assert config.budget.max_steps == 4
    assert config.may_run_multiple_steps is True
    assert config.uses_v5_25_one_step_driver is True
    assert config.deterministic_control_only is True
    assert config.creates_runtime_tasks is False
    assert config.mutates_runtime_topology is False
    assert config.mutates_objective_tree_structure is False
    assert config.calls_live_provider is False
    assert config.judgment_control_enabled is False
    assert config.organic_growth_enabled is False

    print("PASS: runtime_loop_config_represents_bounded_deterministic_loop")
    print(format_runtime_loop_config(config))
    print()


def test_runtime_loop_result_records_step_history_without_running_loop() -> None:
    step_1 = make_runtime_loop_step_record(
        step_index=1,
        run_id="runtime_step_1",
        selected_step_id="route_step",
        selected_step_type="route_child_question",
        status="runtime_one_step_completed",
        executed=True,
        traced=True,
        result_ref="route_execution_1",
        result_summary="Routed child questions.",
        stop_reason="Runtime paused after executing exactly one selected step.",
    )

    step_2 = make_runtime_loop_step_record(
        step_index=2,
        run_id="runtime_step_2",
        selected_step_id="answer_step",
        selected_step_type="answer_child_question",
        status="runtime_one_step_completed",
        executed=True,
        traced=True,
        result_ref="child_answer_packet_result_1",
        result_summary="Built child answer packets.",
        stop_reason="Runtime paused after executing exactly one selected step.",
    )

    result = make_runtime_loop_result(
        loop_id="v5_26_1_loop_result",
        completed=True,
        status=OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_COMPLETED,
        stop_reason=OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED,
        configured_max_steps=2,
        step_records=[step_1, step_2],
        used_v5_25_one_step_driver=True,
        ran_bounded_loop=False,
        message="Contract can represent a bounded loop result.",
    )

    blockers = validate_runtime_loop_result(result)

    assert blockers == []
    assert result.version == OBJECTIVE_AGENT_RUNTIME_LOOP_CONTRACT_VERSION
    assert result.completed is True
    assert result.loop_id == "v5_26_1_loop_result"
    assert result.stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED
    assert result.configured_max_steps == 2
    assert result.attempted_step_count == 2
    assert result.completed_step_count == 2
    assert result.failed_step_count == 0
    assert result.pause_step_count == 0
    assert result.last_selected_step_type == "answer_child_question"
    assert result.last_result_ref == "child_answer_packet_result_1"
    assert result.used_v5_25_one_step_driver is True
    assert result.deterministic_control_only is True
    assert result.ran_bounded_loop is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False
    assert result.calls_live_provider is False
    assert result.judgment_control_enabled is False
    assert result.organic_growth_enabled is False

    print("PASS: runtime_loop_result_records_step_history_without_running_loop")
    print(format_runtime_loop_result(result))
    print()


def test_runtime_loop_result_blocks_unknown_stop_reason_and_budget_overrun() -> None:
    step_1 = make_runtime_loop_step_record(
        step_index=1,
        run_id="runtime_step_1",
        selected_step_type="route_child_question",
        status="runtime_one_step_completed",
        executed=True,
        traced=True,
    )

    step_2 = make_runtime_loop_step_record(
        step_index=2,
        run_id="runtime_step_2",
        selected_step_type="answer_child_question",
        status="runtime_one_step_completed",
        executed=True,
        traced=True,
    )

    result = make_runtime_loop_result(
        loop_id="v5_26_1_bad_loop_result",
        completed=False,
        status="bad_status",
        stop_reason="invented_stop_reason",
        configured_max_steps=1,
        step_records=[step_1, step_2],
    )

    blockers = validate_runtime_loop_result(result)

    assert "unknown_runtime_loop_stop_reason:invented_stop_reason" in blockers
    assert "runtime_loop_attempted_steps_exceed_configured_max_steps" in blockers

    print("PASS: runtime_loop_result_blocks_unknown_stop_reason_and_budget_overrun")
    print()


def test_runtime_loop_contract_serializes_to_plain_dict() -> None:
    config = make_runtime_loop_config(
        loop_id="v5_26_1_serialization_loop",
        budget=make_runtime_loop_budget(max_steps=3),
    )

    step_record = make_runtime_loop_step_record(
        step_index=1,
        run_id="runtime_step_1",
        selected_step_type="pause_report",
        status="runtime_one_step_paused",
        executed=True,
        traced=True,
        pause_only=True,
        stop_reason="pause_report",
    )

    result = make_runtime_loop_result(
        loop_id="v5_26_1_serialization_result",
        completed=True,
        status=OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_COMPLETED,
        stop_reason=OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_NO_ELIGIBLE_STEP,
        configured_max_steps=3,
        step_records=[step_record],
        used_v5_25_one_step_driver=True,
    )

    config_payload = config.to_dict()
    result_payload = result.to_dict()

    assert config_payload["version"] == OBJECTIVE_AGENT_RUNTIME_LOOP_CONTRACT_VERSION
    assert config_payload["budget"]["max_steps"] == 3
    assert config_payload["calls_live_provider"] is False
    assert result_payload["version"] == OBJECTIVE_AGENT_RUNTIME_LOOP_CONTRACT_VERSION
    assert result_payload["step_records"][0]["selected_step_type"] == "pause_report"
    assert result_payload["creates_runtime_tasks"] is False
    assert result_payload["organic_growth_enabled"] is False

    print("PASS: runtime_loop_contract_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_runtime_loop_contract_exists()
    test_runtime_loop_stop_reasons_cover_v5_26_guardrails()
    test_runtime_loop_boundary_summary_states_contract_only_rules()
    test_runtime_loop_budget_validates_safe_defaults()
    test_runtime_loop_budget_blocks_unsafe_future_capabilities()
    test_runtime_loop_config_represents_bounded_deterministic_loop()
    test_runtime_loop_result_records_step_history_without_running_loop()
    test_runtime_loop_result_blocks_unknown_stop_reason_and_budget_overrun()
    test_runtime_loop_contract_serializes_to_plain_dict()