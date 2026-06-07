from __future__ import annotations

import inspect

from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT,
)
from objective_agent_v5_29_provider_readiness_freeze import (
    OBJECTIVE_AGENT_V5_29_PROVIDER_READINESS_FREEZE_STATUS_PASSED,
    OBJECTIVE_AGENT_V5_29_PROVIDER_READINESS_FREEZE_VERSION,
    build_objective_agent_v5_29_provider_readiness_module_inventory,
    format_objective_agent_v5_29_provider_readiness_freeze_report,
    objective_agent_v5_29_provider_readiness_freeze_boundary_summary,
    run_objective_agent_v5_29_provider_readiness_freeze_validation,
)


# ============================================================
# PROJECT CRANKSHAFT V5.29.6
# PROVIDER READINESS BOUNDARY FREEZE TESTS
# ============================================================
#
# What this test proves:
# - V5.29 provider readiness is frozen.
# - ProviderResult, provider modes, provider safety mapping,
#   prompt snapshots, and budget traces all exist and remain inspectable.
# - Provider-disabled remains the default.
# - Prompt snapshots include node depth/path.
# - Budget traces include rough token estimate.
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


def test_v5_29_provider_readiness_freeze_contract_exists() -> None:
    import objective_agent_v5_29_provider_readiness_freeze

    source = inspect.getsource(objective_agent_v5_29_provider_readiness_freeze)

    assert (
        OBJECTIVE_AGENT_V5_29_PROVIDER_READINESS_FREEZE_VERSION
        == "v5_29_6_provider_readiness_boundary_freeze"
    )

    assert "class ObjectiveAgentV529ProviderReadinessFreezeModuleRecord" in source
    assert "class ObjectiveAgentV529ProviderReadinessFreezeReport" in source
    assert "def build_objective_agent_v5_29_provider_readiness_module_inventory" in source
    assert "def objective_agent_v5_29_provider_readiness_freeze_boundary_summary" in source
    assert "def run_objective_agent_v5_29_provider_readiness_freeze_validation" in source
    assert "def format_objective_agent_v5_29_provider_readiness_freeze_report" in source

    print("PASS: v5_29_provider_readiness_freeze_contract_exists")
    print()


def test_v5_29_provider_readiness_module_inventory_lists_provider_layers() -> None:
    inventory = build_objective_agent_v5_29_provider_readiness_module_inventory()

    labels = [record.slice_label for record in inventory]
    modules = [record.module_name for record in inventory]
    versions = [record.version for record in inventory]

    assert len(inventory) == 5
    assert labels == [
        "V5.29.1",
        "V5.29.2",
        "V5.29.3",
        "V5.29.4",
        "V5.29.5",
    ]

    assert "objective_agent_provider_result.py" in modules
    assert "objective_agent_provider_modes.py" in modules
    assert "objective_agent_provider_safety.py" in modules
    assert "objective_agent_provider_prompt_snapshot.py" in modules
    assert "objective_agent_provider_budget_trace.py" in modules

    assert "v5_29_1_provider_result_envelope" in versions
    assert "v5_29_2_provider_mode_disabled_default" in versions
    assert "v5_29_3_provider_error_timeout_mapping" in versions
    assert "v5_29_4_provider_prompt_snapshot" in versions
    assert "v5_29_5_provider_budget_trace" in versions

    print("PASS: v5_29_provider_readiness_module_inventory_lists_provider_layers")
    print()


def test_v5_29_provider_readiness_freeze_boundary_summary_states_freeze_rules() -> None:
    summary = objective_agent_v5_29_provider_readiness_freeze_boundary_summary()
    text = "\n".join(summary)

    assert "provider-readiness boundary" in text
    assert "ProviderResult envelopes" in text
    assert "provider_disabled as the safe default" in text
    assert "deterministic fixture mode does not call live providers" in text
    assert "live provider mode is inspectable" in text
    assert "provider error/timeout mapping" in text
    assert "node id, label, depth, and path" in text
    assert "prompt chars, context chars, and rough token estimate" in text
    assert "timeout, output limits, and provider-call budget visibility" in text
    assert "provider-neutral" in text
    assert "normal smoke tests provider-disabled and deterministic" in text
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

    print("PASS: v5_29_provider_readiness_freeze_boundary_summary_states_freeze_rules")
    print()


def test_v5_29_provider_readiness_freeze_validation_passes() -> None:
    report = run_objective_agent_v5_29_provider_readiness_freeze_validation(
        report_id="v5_29_6_provider_readiness_freeze_report",
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_V5_29_PROVIDER_READINESS_FREEZE_VERSION
    assert report.status == OBJECTIVE_AGENT_V5_29_PROVIDER_READINESS_FREEZE_STATUS_PASSED
    assert report.report_id == "v5_29_6_provider_readiness_freeze_report"

    assert report.module_inventory_count == 5
    assert len(report.module_records) == 5

    assert report.provider_disabled_config_valid is True
    assert report.deterministic_config_valid is True
    assert report.live_config_inspectable_without_call is True

    assert report.provider_success_result_valid is True
    assert report.provider_success_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert report.provider_success_safe_to_continue is True
    assert report.provider_success_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE

    assert report.provider_timeout_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT
    assert report.provider_timeout_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT
    assert report.provider_timeout_retryable is True
    assert report.provider_timeout_blocks_trust is True

    assert report.prompt_snapshot_valid is True
    assert report.prompt_snapshot_id == "v5_29_6_character_system_prompt_snapshot"
    assert report.prompt_node_depth == 2
    assert report.prompt_node_path_labels == [
        "Novel Project",
        "Story Outline",
        "Character System",
    ]
    assert report.prompt_token_estimate > 0
    assert report.prompt_char_count > 0
    assert report.context_char_count > 0

    assert report.budget_trace_valid is True
    assert report.budget_trace_id == "v5_29_6_success_budget_trace"
    assert report.budget_provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert report.budget_prompt_token_estimate == report.prompt_token_estimate
    assert report.budget_max_output_chars == 2500
    assert report.budget_timeout_ms == 0
    assert report.budget_provider_call_budget_available is False

    assert report.live_budget_trace_valid is True
    assert report.live_budget_provider_call_budget_available is True
    assert report.live_budget_timeout_ms == 15000
    assert report.live_budget_max_output_chars == 1200

    assert report.freezes_provider_result_envelope is True
    assert report.freezes_provider_mode_config is True
    assert report.freezes_provider_safety_mapping is True
    assert report.freezes_provider_prompt_snapshot is True
    assert report.freezes_provider_budget_trace is True
    assert report.provider_disabled_by_default is True
    assert report.provider_neutral_runtime is True
    assert report.normal_smoke_requires_provider is False
    assert report.prompt_snapshots_record_node_depth_and_path is True
    assert report.budget_traces_record_token_estimate is True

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

    print("PASS: v5_29_provider_readiness_freeze_validation_passes")
    print(format_objective_agent_v5_29_provider_readiness_freeze_report(report))
    print()


if __name__ == "__main__":
    test_v5_29_provider_readiness_freeze_contract_exists()
    test_v5_29_provider_readiness_module_inventory_lists_provider_layers()
    test_v5_29_provider_readiness_freeze_boundary_summary_states_freeze_rules()
    test_v5_29_provider_readiness_freeze_validation_passes()