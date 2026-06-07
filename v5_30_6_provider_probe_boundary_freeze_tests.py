from __future__ import annotations

import inspect

from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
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
from objective_agent_v5_30_provider_probe_freeze import (
    OBJECTIVE_AGENT_V5_30_PROVIDER_PROBE_FREEZE_STATUS_PASSED,
    OBJECTIVE_AGENT_V5_30_PROVIDER_PROBE_FREEZE_VERSION,
    build_objective_agent_v5_30_provider_probe_module_inventory,
    format_objective_agent_v5_30_provider_probe_freeze_report,
    objective_agent_v5_30_provider_probe_freeze_boundary_summary,
    run_objective_agent_v5_30_provider_probe_freeze_validation,
)


# ============================================================
# PROJECT CRANKSHAFT V5.30.6
# PROVIDER PROBE BOUNDARY FREEZE TESTS
# ============================================================
#
# What this test proves:
# - V5.30 provider probe layer is frozen.
# - Disabled provider safe stop, deterministic fixture success, fake Ollama
#   success, and fake Ollama timeout are all smoke-safe.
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


def test_v5_30_provider_probe_freeze_contract_exists() -> None:
    import objective_agent_v5_30_provider_probe_freeze

    source = inspect.getsource(objective_agent_v5_30_provider_probe_freeze)

    assert (
        OBJECTIVE_AGENT_V5_30_PROVIDER_PROBE_FREEZE_VERSION
        == "v5_30_6_provider_probe_boundary_freeze"
    )

    assert "class ObjectiveAgentV530ProviderProbeFreezeModuleRecord" in source
    assert "class ObjectiveAgentV530ProviderProbeFreezeReport" in source
    assert "def build_objective_agent_v5_30_provider_probe_module_inventory" in source
    assert "def objective_agent_v5_30_provider_probe_freeze_boundary_summary" in source
    assert "def run_objective_agent_v5_30_provider_probe_freeze_validation" in source
    assert "def format_objective_agent_v5_30_provider_probe_freeze_report" in source

    print("PASS: v5_30_provider_probe_freeze_contract_exists")
    print()


def test_v5_30_provider_probe_module_inventory_lists_probe_layers() -> None:
    inventory = build_objective_agent_v5_30_provider_probe_module_inventory()

    labels = [record.slice_label for record in inventory]
    modules = [record.module_name for record in inventory]
    versions = [record.version for record in inventory]

    assert len(inventory) == 5
    assert labels == [
        "V5.30.1",
        "V5.30.2",
        "V5.30.3",
        "V5.30.4",
        "V5.30.5",
    ]

    assert "objective_agent_provider_probe.py" in modules
    assert "objective_agent_deterministic_provider_probe.py" in modules
    assert "objective_agent_disabled_provider_probe_safety.py" in modules
    assert "objective_agent_ollama_provider_probe.py" in modules
    assert "objective_agent_provider_probe_trace_matrix.py" in modules

    assert "v5_30_1_provider_probe_contract" in versions
    assert "v5_30_2_deterministic_provider_probe_fixture" in versions
    assert "v5_30_3_disabled_provider_probe_safety" in versions
    assert "v5_30_4_ollama_provider_probe_adapter" in versions
    assert "v5_30_5_provider_probe_outcome_trace_matrix" in versions

    print("PASS: v5_30_provider_probe_module_inventory_lists_probe_layers")
    print()


def test_v5_30_provider_probe_freeze_boundary_summary_states_freeze_rules() -> None:
    summary = objective_agent_v5_30_provider_probe_freeze_boundary_summary()
    text = "\n".join(summary)

    assert "smoke-safe provider probe boundary" in text
    assert "provider probe request/report contract" in text
    assert "deterministic fixture provider probe succeeds" in text
    assert "disabled provider probe maps to provider_disabled safe stop" in text
    assert "Ollama-shaped fake transport success" in text
    assert "Ollama-shaped fake transport timeout" in text
    assert "retryable blocked stop" in text
    assert "provider probe trace matrix passes" in text
    assert "ProviderResult envelopes" in text
    assert "provider safety mapping" in text
    assert "provider budget traces" in text
    assert "provider-neutral" in text
    assert "smoke-safe without a real provider" in text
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

    print("PASS: v5_30_provider_probe_freeze_boundary_summary_states_freeze_rules")
    print()


def test_v5_30_provider_probe_freeze_validation_passes() -> None:
    report = run_objective_agent_v5_30_provider_probe_freeze_validation(
        report_id="v5_30_6_provider_probe_freeze_report",
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_V5_30_PROVIDER_PROBE_FREEZE_VERSION
    assert report.status == OBJECTIVE_AGENT_V5_30_PROVIDER_PROBE_FREEZE_STATUS_PASSED
    assert report.report_id == "v5_30_6_provider_probe_freeze_report"

    assert report.module_inventory_count == 5
    assert len(report.module_records) == 5

    assert report.disabled_probe_passed is True
    assert report.disabled_provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
    assert report.disabled_provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED
    assert report.disabled_provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED
    assert report.disabled_runtime_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED

    assert report.deterministic_probe_valid is True
    assert report.deterministic_probe_completed is True
    assert report.deterministic_provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert report.deterministic_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
    assert report.deterministic_provider_was_called is False

    assert report.ollama_fake_success_valid is True
    assert report.ollama_fake_success_completed is True
    assert report.ollama_fake_success_provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert report.ollama_fake_success_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
    assert report.ollama_fake_success_provider_was_called is True

    assert report.ollama_fake_timeout_valid is True
    assert report.ollama_fake_timeout_completed is False
    assert report.ollama_fake_timeout_provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT
    assert report.ollama_fake_timeout_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT
    assert report.ollama_fake_timeout_runtime_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED
    assert report.ollama_fake_timeout_retryable is True

    assert report.trace_matrix_passed is True
    assert report.trace_matrix_record_count == 4
    assert report.trace_matrix_successful_continue_count == 2
    assert report.trace_matrix_safe_stop_count == 2
    assert report.trace_matrix_trusted_state_block_count == 4
    assert report.trace_matrix_provider_called_count == 2
    assert report.trace_matrix_real_provider_call_count == 0
    assert report.trace_matrix_live_network_call_count == 0
    assert report.trace_matrix_retryable_count == 1

    assert report.freezes_provider_probe_contract is True
    assert report.freezes_deterministic_provider_probe is True
    assert report.freezes_disabled_provider_probe_safety is True
    assert report.freezes_ollama_probe_adapter is True
    assert report.freezes_provider_probe_trace_matrix is True

    assert report.supports_disabled_safe_stop is True
    assert report.supports_deterministic_fixture_success is True
    assert report.supports_ollama_fake_success is True
    assert report.supports_ollama_fake_timeout is True

    assert report.uses_provider_result_envelopes is True
    assert report.maps_provider_safety is True
    assert report.builds_budget_traces is True
    assert report.smoke_safe_without_real_provider is True
    assert report.provider_neutral_probe_layer is True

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

    print("PASS: v5_30_provider_probe_freeze_validation_passes")
    print(format_objective_agent_v5_30_provider_probe_freeze_report(report))
    print()


def test_v5_30_provider_probe_freeze_serializes_to_plain_dict() -> None:
    report = run_objective_agent_v5_30_provider_probe_freeze_validation(
        report_id="v5_30_6_serialization_report",
    )

    payload = report.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_V5_30_PROVIDER_PROBE_FREEZE_VERSION
    assert payload["report_id"] == "v5_30_6_serialization_report"
    assert payload["module_inventory_count"] == 5
    assert payload["trace_matrix_record_count"] == 4
    assert payload["trace_matrix_real_provider_call_count"] == 0
    assert payload["trace_matrix_live_network_call_count"] == 0
    assert payload["smoke_safe_without_real_provider"] is True
    assert payload["calls_real_provider"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: v5_30_provider_probe_freeze_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_v5_30_provider_probe_freeze_contract_exists()
    test_v5_30_provider_probe_module_inventory_lists_probe_layers()
    test_v5_30_provider_probe_freeze_boundary_summary_states_freeze_rules()
    test_v5_30_provider_probe_freeze_validation_passes()
    test_v5_30_provider_probe_freeze_serializes_to_plain_dict()