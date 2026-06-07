from __future__ import annotations

import inspect

from objective_agent_disabled_provider_probe_safety import (
    OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_STATUS_PASSED,
    OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_VERSION,
    format_disabled_provider_probe_safety_report,
    objective_agent_disabled_provider_probe_safety_boundary_summary,
    run_disabled_provider_probe_safety_proof,
)
from objective_agent_provider_probe import (
    OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_STATUS_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_DISABLED,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED,
)
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED,
)


# ============================================================
# PROJECT CRANKSHAFT V5.30.3
# DISABLED PROVIDER PROBE SAFETY TESTS
# ============================================================
#
# What this test proves:
# - provider_disabled mode creates a safe disabled probe outcome.
# - ProviderResult(disabled) is produced without provider call.
# - Provider safety maps to provider_disabled.
# - Runtime stop reason is provider_disabled.
# - Trusted state remains blocked.
#
# Boundary:
# - No live Ollama/provider call.
# - No runtime step execution.
# - No loop/scanner/planner integration.
# - No trusted state mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree mutation.
# - No recursive execution.
# - No Judgment routing/control.
# - No organic growth.


def test_disabled_provider_probe_safety_contract_exists() -> None:
    import objective_agent_disabled_provider_probe_safety

    source = inspect.getsource(objective_agent_disabled_provider_probe_safety)

    assert (
        OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_VERSION
        == "v5_30_3_disabled_provider_probe_safety"
    )

    assert "class ObjectiveAgentDisabledProviderProbeSafetyReport" in source
    assert "def objective_agent_disabled_provider_probe_safety_boundary_summary" in source
    assert "def run_disabled_provider_probe_safety_proof" in source
    assert "def format_disabled_provider_probe_safety_report" in source

    print("PASS: disabled_provider_probe_safety_contract_exists")
    print()


def test_disabled_provider_probe_safety_boundary_summary_states_disabled_rules() -> None:
    summary = objective_agent_disabled_provider_probe_safety_boundary_summary()
    text = "\n".join(summary)

    assert "disabled provider probe safety" in text
    assert "provider_disabled probe request" in text
    assert "ProviderResult disabled envelope" in text
    assert "without calling provider" in text
    assert "provider safety mapping" in text
    assert "runtime stop reason provider_disabled" in text
    assert "trusted state remains blocked" in text
    assert "provider budget trace" in text
    assert "deterministic smoke-safe" in text
    assert "does not call live Ollama/provider" in text
    assert "does not execute runtime steps" in text
    assert "does not scan, plan, or run the runtime loop" in text
    assert "does not mutate ObjectiveAgent state" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not route or control Artificial Judgment" in text
    assert "does not enable organic growth" in text
    assert "does not make provider output trusted state" in text

    print("PASS: disabled_provider_probe_safety_boundary_summary_states_disabled_rules")
    print()


def test_disabled_provider_probe_safety_proof_maps_disabled_to_safe_stop() -> None:
    report = run_disabled_provider_probe_safety_proof(
        report_id="v5_30_3_disabled_provider_probe_safety_report",
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_VERSION
    assert report.status == OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_STATUS_PASSED
    assert report.report_id == "v5_30_3_disabled_provider_probe_safety_report"

    assert report.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
    assert report.provider_mode_config_valid is True

    assert report.prompt_snapshot_valid is True
    assert report.prompt_snapshot_id == "v5_30_3_disabled_provider_prompt_snapshot"
    assert report.prompt_node_label == "Character System"
    assert report.prompt_node_depth == 2
    assert report.prompt_node_path_labels == [
        "Novel Project",
        "Story Outline",
        "Character System",
    ]
    assert report.prompt_token_estimate > 0

    assert report.probe_request_valid is True
    assert report.probe_request_id == "v5_30_3_disabled_provider_probe_request"
    assert report.probe_request_status == OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_DISABLED
    assert report.provider_disabled is True
    assert report.provider_calls_allowed is False
    assert report.live_provider_allowed is False
    assert report.provider_call_budget_available is False

    # Disabled provider results are stop-shaped, so the inner ProviderResult
    # validation is expected to be blocked/false.
    assert report.provider_result_validation_passed is False
    assert report.provider_result_id == "v5_30_3_disabled_provider_result"
    assert report.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED
    assert report.provider_was_called is False

    # Disabled provider safety mapping is also intentionally stop-shaped.
    assert report.provider_safety_validation_passed is False
    assert report.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED
    assert report.runtime_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED
    assert report.safe_to_continue is False
    assert report.should_stop_runtime is True
    assert report.should_block_trusted_state is True
    assert report.retryable is False

    assert report.budget_trace_valid is True
    assert report.budget_trace_provider_result_status == (
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED
    )
    assert report.budget_trace_provider_call_budget_available is False
    assert report.budget_trace_prompt_token_estimate == report.prompt_token_estimate

    assert report.probe_report_valid is True
    assert report.probe_report_id == "v5_30_3_disabled_provider_probe_report"
    assert report.probe_report_status == OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_STATUS_DISABLED

    assert report.proves_disabled_provider_safe_stop is True
    assert report.uses_provider_result_envelope is True
    assert report.maps_provider_safety is True
    assert report.builds_budget_trace is True
    assert report.provider_neutral_probe is True
    assert report.deterministic_smoke_safe is True

    assert report.calls_live_provider is False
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

    print("PASS: disabled_provider_probe_safety_proof_maps_disabled_to_safe_stop")
    print(format_disabled_provider_probe_safety_report(report))
    print()


def test_disabled_provider_probe_safety_report_serializes_to_plain_dict() -> None:
    report = run_disabled_provider_probe_safety_proof(
        report_id="v5_30_3_serialization_report",
    )

    payload = report.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_VERSION
    assert payload["report_id"] == "v5_30_3_serialization_report"
    assert payload["provider_mode"] == OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
    assert payload["provider_result_status"] == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED
    assert payload["provider_safety_reason"] == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED
    assert payload["runtime_stop_reason"] == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED
    assert payload["should_stop_runtime"] is True
    assert payload["should_block_trusted_state"] is True
    assert payload["calls_live_provider"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: disabled_provider_probe_safety_report_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_disabled_provider_probe_safety_contract_exists()
    test_disabled_provider_probe_safety_boundary_summary_states_disabled_rules()
    test_disabled_provider_probe_safety_proof_maps_disabled_to_safe_stop()
    test_disabled_provider_probe_safety_report_serializes_to_plain_dict()