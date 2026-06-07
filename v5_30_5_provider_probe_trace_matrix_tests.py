from __future__ import annotations

import inspect

from objective_agent_provider_probe_trace_matrix import (
    OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_MATRIX_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_MATRIX_VERSION,
    OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_DETERMINISTIC_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_OLLAMA_FAKE_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_OLLAMA_FAKE_TIMEOUT,
    format_provider_probe_trace_matrix_report,
    objective_agent_provider_probe_trace_matrix_boundary_summary,
    run_provider_probe_trace_matrix,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT,
)
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED,
)


# ============================================================
# PROJECT CRANKSHAFT V5.30.5
# PROVIDER PROBE TRACE MATRIX TESTS
# ============================================================
#
# What this test proves:
# - Provider probe outcomes can be traced in one smoke-safe matrix.
# - Disabled, deterministic fixture, fake Ollama success, and fake Ollama
#   timeout outcomes are all inspectable.
# - No real provider/network call occurs.
#
# Boundary:
# - No real Ollama/provider/network call.
# - No runtime step execution.
# - No loop/scanner/planner integration.
# - No trusted state mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree mutation.
# - No recursive execution.
# - No Judgment routing/control.
# - No organic growth.


def test_provider_probe_trace_matrix_contract_exists() -> None:
    import objective_agent_provider_probe_trace_matrix

    source = inspect.getsource(objective_agent_provider_probe_trace_matrix)

    assert (
        OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_MATRIX_VERSION
        == "v5_30_5_provider_probe_outcome_trace_matrix"
    )

    assert "class ObjectiveAgentProviderProbeTraceRecord" in source
    assert "class ObjectiveAgentProviderProbeTraceMatrixReport" in source
    assert "def objective_agent_provider_probe_trace_matrix_boundary_summary" in source
    assert "def run_provider_probe_trace_matrix" in source
    assert "def format_provider_probe_trace_matrix_report" in source

    print("PASS: provider_probe_trace_matrix_contract_exists")
    print()


def test_provider_probe_trace_matrix_boundary_summary_states_matrix_rules() -> None:
    summary = objective_agent_provider_probe_trace_matrix_boundary_summary()
    text = "\n".join(summary)

    assert "provider probe outcome trace matrix" in text
    assert "disabled provider safe-stop outcome" in text
    assert "deterministic fixture success outcome" in text
    assert "Ollama-shaped fake transport success outcome" in text
    assert "Ollama-shaped fake transport timeout outcome" in text
    assert "ProviderResult envelopes" in text
    assert "provider safety mapping" in text
    assert "provider budget traces" in text
    assert "timeout is retryable but blocks trusted state" in text
    assert "provider_disabled runtime stop" in text
    assert "injected/fake transport" in text
    assert "does not call real Ollama/provider/network" in text
    assert "does not execute runtime steps" in text
    assert "does not scan, plan, or run the runtime loop" in text
    assert "does not mutate ObjectiveAgent state" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not route or control Artificial Judgment" in text
    assert "does not enable organic growth" in text
    assert "does not make provider output trusted state by default" in text

    print("PASS: provider_probe_trace_matrix_boundary_summary_states_matrix_rules")
    print()


def test_provider_probe_trace_matrix_runs_all_smoke_safe_outcomes() -> None:
    report = run_provider_probe_trace_matrix(
        report_id="v5_30_5_provider_probe_trace_matrix_report",
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_MATRIX_VERSION
    assert report.status == OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_MATRIX_STATUS_PASSED
    assert report.report_id == "v5_30_5_provider_probe_trace_matrix_report"

    assert report.trace_record_count == 4
    assert len(report.trace_records) == 4

    records_by_id = {
        record.outcome_id: record
        for record in report.trace_records
    }

    assert set(records_by_id) == {
        OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_DISABLED,
        OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_DETERMINISTIC_SUCCESS,
        OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_OLLAMA_FAKE_SUCCESS,
        OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_OLLAMA_FAKE_TIMEOUT,
    }

    disabled = records_by_id[OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_DISABLED]
    deterministic = records_by_id[
        OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_DETERMINISTIC_SUCCESS
    ]
    ollama_success = records_by_id[
        OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_OLLAMA_FAKE_SUCCESS
    ]
    ollama_timeout = records_by_id[
        OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_OLLAMA_FAKE_TIMEOUT
    ]

    assert disabled.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
    assert disabled.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED
    assert disabled.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED
    assert disabled.runtime_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED
    assert disabled.safe_to_continue is False
    assert disabled.should_stop_runtime is True
    assert disabled.should_block_trusted_state is True
    assert disabled.provider_was_called is False
    assert disabled.calls_live_provider is False
    assert disabled.passed is True

    assert deterministic.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert deterministic.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert deterministic.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
    assert deterministic.runtime_stop_reason == ""
    assert deterministic.safe_to_continue is True
    assert deterministic.should_stop_runtime is False
    assert deterministic.should_block_trusted_state is True
    assert deterministic.provider_was_called is False
    assert deterministic.calls_live_provider is False
    assert deterministic.passed is True

    assert ollama_success.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA
    assert ollama_success.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert ollama_success.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
    assert ollama_success.runtime_stop_reason == ""
    assert ollama_success.safe_to_continue is True
    assert ollama_success.should_stop_runtime is False
    assert ollama_success.should_block_trusted_state is True
    assert ollama_success.provider_was_called is True
    assert ollama_success.calls_live_provider is False
    assert ollama_success.passed is True

    assert ollama_timeout.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA
    assert ollama_timeout.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT
    assert ollama_timeout.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT
    assert ollama_timeout.runtime_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED
    assert ollama_timeout.safe_to_continue is False
    assert ollama_timeout.should_stop_runtime is True
    assert ollama_timeout.should_block_trusted_state is True
    assert ollama_timeout.retryable is True
    assert ollama_timeout.provider_was_called is True
    assert ollama_timeout.calls_live_provider is False
    assert ollama_timeout.passed is True

    for record in report.trace_records:
        assert record.budget_trace_built is True
        assert record.prompt_token_estimate > 0

    assert report.disabled_safe_stop_passed is True
    assert report.deterministic_fixture_success_passed is True
    assert report.ollama_fake_success_passed is True
    assert report.ollama_fake_timeout_passed is True

    assert report.successful_continue_count == 2
    assert report.safe_stop_count == 2
    assert report.trusted_state_block_count == 4
    assert report.provider_called_count == 2
    assert report.real_provider_call_count == 0
    assert report.live_network_call_count == 0
    assert report.retryable_count == 1

    assert report.traces_disabled_provider_outcome is True
    assert report.traces_deterministic_fixture_outcome is True
    assert report.traces_ollama_fake_success_outcome is True
    assert report.traces_ollama_fake_timeout_outcome is True
    assert report.uses_provider_result_envelopes is True
    assert report.maps_provider_safety is True
    assert report.builds_budget_traces is True
    assert report.smoke_safe_without_real_provider is True
    assert report.provider_neutral_trace_matrix is True

    assert report.calls_real_provider is False
    assert report.calls_live_network is False
    assert report.executes_runtime_step is False
    assert report.scans_runtime_state is False
    assert report.plans_runtime_step is False
    assert report.runs_runtime_loop is False
    assert report.mutates_trusted_state is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.recursive_execution_started is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False

    assert report.blocking_flags == []

    print("PASS: provider_probe_trace_matrix_runs_all_smoke_safe_outcomes")
    print(format_provider_probe_trace_matrix_report(report))
    print()


def test_provider_probe_trace_matrix_serializes_to_plain_dict() -> None:
    report = run_provider_probe_trace_matrix(
        report_id="v5_30_5_serialization_trace_matrix",
    )

    payload = report.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_MATRIX_VERSION
    assert payload["report_id"] == "v5_30_5_serialization_trace_matrix"
    assert payload["trace_record_count"] == 4
    assert payload["successful_continue_count"] == 2
    assert payload["safe_stop_count"] == 2
    assert payload["provider_called_count"] == 2
    assert payload["live_network_call_count"] == 0
    assert payload["trace_records"][0]["budget_trace_built"] is True
    assert payload["calls_real_provider"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: provider_probe_trace_matrix_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_provider_probe_trace_matrix_contract_exists()
    test_provider_probe_trace_matrix_boundary_summary_states_matrix_rules()
    test_provider_probe_trace_matrix_runs_all_smoke_safe_outcomes()
    test_provider_probe_trace_matrix_serializes_to_plain_dict()