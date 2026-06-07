from __future__ import annotations

import inspect

from objective_agent_provider_modes import (
    make_deterministic_provider_mode_config,
    make_live_ollama_provider_mode_config,
    make_provider_disabled_mode_config,
)
from objective_agent_provider_probe import (
    OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_READY,
    OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_STATUS_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION,
    build_disabled_provider_probe_report,
    build_provider_probe_request,
    format_provider_probe_report,
    format_provider_probe_request,
    objective_agent_provider_probe_boundary_summary,
    validate_provider_probe_report,
    validate_provider_probe_request,
)
from objective_agent_provider_prompt_snapshot import (
    build_provider_prompt_snapshot,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED,
)
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED,
)


# ============================================================
# PROJECT CRANKSHAFT V5.30.1
# PROVIDER PROBE CONTRACT TESTS
# ============================================================
#
# What this test proves:
# - V5.30.1 defines a provider-neutral probe request/report contract.
# - Provider probes use V5.29 provider mode config and prompt snapshots.
# - Disabled provider mode produces a safe disabled probe report.
# - Live provider probes require explicit opt-in.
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


def make_test_prompt_snapshot(config):
    return build_provider_prompt_snapshot(
        snapshot_id="v5_30_1_character_system_prompt_snapshot",
        prompt_text=(
            "You are answering as Character System. Summarize how child "
            "character answers support the Story Outline."
        ),
        prompt_purpose="Provider probe contract prompt.",
        provider_mode_config=config,
        objective_tree_id="objective_tree_novel_demo",
        node_id="character_system_node",
        node_label="Character System",
        node_depth=2,
        node_path=[
            "root_novel",
            "story_outline_node",
            "character_system_node",
        ],
        node_path_labels=[
            "Novel Project",
            "Story Outline",
            "Character System",
        ],
        context_summary="Consumed child answers are available as context.",
        constraints_summary="Stay within Character System scope.",
        expected_output_shape="Plain text answer packet summary.",
        validation_contract_ref="v5_30_1_probe_validation_ref",
        trace_id="trace_v5_30_1_character_system",
        runtime_step_id="runtime_step_answer_uphill",
        loop_id="loop_v5_30_1_probe_contract",
    )


def test_provider_probe_contract_exists() -> None:
    import objective_agent_provider_probe

    source = inspect.getsource(objective_agent_provider_probe)

    assert OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION == "v5_30_1_provider_probe_contract"

    assert "class ObjectiveAgentProviderProbeRequest" in source
    assert "class ObjectiveAgentProviderProbeReport" in source
    assert "class ObjectiveAgentProviderProbeValidation" in source
    assert "def build_provider_probe_request" in source
    assert "def build_disabled_provider_probe_report" in source
    assert "def validate_provider_probe_request" in source
    assert "def validate_provider_probe_report" in source
    assert "def objective_agent_provider_probe_boundary_summary" in source

    print("PASS: provider_probe_contract_exists")
    print()


def test_provider_probe_boundary_summary_states_contract_only_rules() -> None:
    summary = objective_agent_provider_probe_boundary_summary()
    text = "\n".join(summary)

    assert "provider-neutral probe request/report contract" in text
    assert "provider mode config and prompt snapshot" in text
    assert "provider_disabled, deterministic, live_ollama, and external provider modes" in text
    assert "explicit live opt-in" in text
    assert "provider call budget" in text
    assert "rough token estimate" in text
    assert "ObjectiveTree node id, label, depth, and path labels" in text
    assert "disabled provider probe report without making a provider call" in text
    assert "ProviderResult envelopes" in text
    assert "provider safety mapping" in text
    assert "provider budget trace" in text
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

    print("PASS: provider_probe_boundary_summary_states_contract_only_rules")
    print()


def test_provider_probe_request_supports_disabled_default_without_calling_provider() -> None:
    config = make_provider_disabled_mode_config(
        config_id="v5_30_1_disabled_probe_config",
    )
    snapshot = make_test_prompt_snapshot(config)

    request = build_provider_probe_request(
        request_id="v5_30_1_disabled_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    validation = validate_provider_probe_request(request)

    assert validation.is_valid is True

    assert request.version == OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION
    assert request.built is True
    assert request.status == OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_DISABLED
    assert request.request_id == "v5_30_1_disabled_probe_request"

    assert request.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
    assert request.provider_disabled is True
    assert request.ready_for_deterministic_probe is False
    assert request.ready_for_live_probe is False
    assert request.provider_calls_allowed is False
    assert request.live_provider_allowed is False
    assert request.provider_call_budget_available is False

    assert request.prompt_snapshot_id == "v5_30_1_character_system_prompt_snapshot"
    assert request.node_label == "Character System"
    assert request.node_depth == 2
    assert request.node_path_labels == [
        "Novel Project",
        "Story Outline",
        "Character System",
    ]
    assert request.prompt_token_estimate > 0

    assert request.calls_live_provider is False
    assert request.executes_runtime_step is False
    assert request.runs_runtime_loop is False
    assert request.mutates_trusted_state is False
    assert request.creates_runtime_tasks is False
    assert request.mutates_runtime_topology is False
    assert request.mutates_objective_tree_structure is False
    assert request.routes_or_controls_judgment is False
    assert request.organic_growth_enabled is False

    print("PASS: provider_probe_request_supports_disabled_default_without_calling_provider")
    print(format_provider_probe_request(request))
    print()


def test_disabled_provider_probe_report_maps_to_safe_provider_disabled_stop() -> None:
    config = make_provider_disabled_mode_config(
        config_id="v5_30_1_disabled_probe_config",
    )
    snapshot = make_test_prompt_snapshot(config)

    request = build_provider_probe_request(
        request_id="v5_30_1_disabled_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    report = build_disabled_provider_probe_report(
        report_id="v5_30_1_disabled_probe_report",
        request=request,
    )

    validation = validate_provider_probe_report(report)

    assert validation.is_valid is True

    assert report.version == OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION
    assert report.completed is True
    assert report.status == OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_STATUS_DISABLED
    assert report.report_id == "v5_30_1_disabled_probe_report"
    assert report.request_id == request.request_id

    assert report.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
    assert report.provider_disabled is True
    assert report.provider_was_called is False
    assert report.calls_live_provider is False

    assert report.provider_result is not None
    assert report.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED

    assert report.provider_safety_mapping is not None
    assert report.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED
    assert report.runtime_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED
    assert report.safe_to_continue is False
    assert report.should_stop_runtime is True
    assert report.should_block_trusted_state is True

    assert report.provider_budget_trace is not None
    assert report.provider_budget_trace.provider_result_status == (
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED
    )

    assert report.uses_provider_result_envelope is True
    assert report.maps_provider_safety is True
    assert report.builds_budget_trace is True
    assert report.provider_neutral_probe is True

    assert report.executes_runtime_step is False
    assert report.runs_runtime_loop is False
    assert report.mutates_trusted_state is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False

    print("PASS: disabled_provider_probe_report_maps_to_safe_provider_disabled_stop")
    print(format_provider_probe_report(report))
    print()


def test_provider_probe_request_supports_deterministic_fixture_ready_state() -> None:
    config = make_deterministic_provider_mode_config(
        config_id="v5_30_1_deterministic_probe_config",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        max_output_chars=2500,
    )
    snapshot = make_test_prompt_snapshot(config)

    request = build_provider_probe_request(
        request_id="v5_30_1_deterministic_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    validation = validate_provider_probe_request(request)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert request.status == OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_READY
    assert request.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert request.provider_name == "deterministic_fixture"
    assert request.model_name == "fixture_model"
    assert request.provider_disabled is False
    assert request.ready_for_deterministic_probe is True
    assert request.ready_for_live_probe is False
    assert request.provider_calls_allowed is False
    assert request.live_provider_allowed is False
    assert request.deterministic_fixture_allowed is True
    assert request.max_output_chars == 2500

    assert request.calls_live_provider is False
    assert request.mutates_trusted_state is False

    print("PASS: provider_probe_request_supports_deterministic_fixture_ready_state")
    print()


def test_live_provider_probe_requires_explicit_opt_in() -> None:
    config = make_live_ollama_provider_mode_config(
        config_id="v5_30_1_live_probe_config",
        model_name="llama_fixture",
        max_provider_calls_per_step=1,
        max_provider_calls_per_loop=1,
        timeout_ms=15000,
        max_output_chars=1200,
        explicit_live_opt_in=True,
    )
    snapshot = make_test_prompt_snapshot(config)

    blocked_request = build_provider_probe_request(
        request_id="v5_30_1_live_probe_without_opt_in",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        live_probe_opt_in=False,
    )

    blocked_validation = validate_provider_probe_request(blocked_request)

    assert blocked_request.status == OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_BLOCKED
    assert blocked_request.ready_for_live_probe is False
    assert blocked_validation.is_valid is False
    assert "provider_probe_live_mode_requires_explicit_opt_in" in (
        blocked_validation.blocking_flags
    )

    ready_request = build_provider_probe_request(
        request_id="v5_30_1_live_probe_with_opt_in",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        live_probe_opt_in=True,
    )

    ready_validation = validate_provider_probe_request(ready_request)

    assert ready_validation.is_valid is True
    assert ready_validation.blocking_flags == []

    assert ready_request.status == OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_READY
    assert ready_request.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA
    assert ready_request.provider_name == "ollama"
    assert ready_request.model_name == "llama_fixture"
    assert ready_request.live_probe_opt_in is True
    assert ready_request.provider_calls_allowed is True
    assert ready_request.live_provider_allowed is True
    assert ready_request.provider_call_budget_available is True
    assert ready_request.ready_for_live_probe is True

    # V5.30.1 still does not perform the call.
    assert ready_request.calls_live_provider is False
    assert ready_request.executes_runtime_step is False
    assert ready_request.runs_runtime_loop is False
    assert ready_request.mutates_trusted_state is False

    print("PASS: live_provider_probe_requires_explicit_opt_in")
    print()


def test_provider_probe_request_blocks_missing_required_inputs() -> None:
    config = make_provider_disabled_mode_config()
    snapshot = build_provider_prompt_snapshot(
        snapshot_id="",
        prompt_text="",
        provider_mode_config=config,
        node_id="",
        node_label="",
    )

    request = build_provider_probe_request(
        request_id="",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    validation = validate_provider_probe_request(request)

    assert request.status in [
        OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_DISABLED,
        OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_BLOCKED,
    ]
    assert validation.is_valid is True  # safe disabled request remains valid
    assert "missing_provider_probe_request_id" in validation.blocking_flags
    assert any(
        "missing_provider_prompt_text" in flag
        for flag in validation.blocking_flags
    )

    print("PASS: provider_probe_request_blocks_missing_required_inputs")
    print()


def test_provider_probe_request_serializes_to_plain_dict() -> None:
    config = make_deterministic_provider_mode_config(
        config_id="v5_30_1_serialization_probe_config",
    )
    snapshot = make_test_prompt_snapshot(config)

    request = build_provider_probe_request(
        request_id="v5_30_1_serialization_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        metadata={"serializable": True},
    )

    payload = request.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION
    assert payload["request_id"] == "v5_30_1_serialization_probe_request"
    assert payload["provider_mode"] == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert payload["node_label"] == "Character System"
    assert payload["node_depth"] == 2
    assert payload["prompt_token_estimate"] > 0
    assert payload["metadata"]["serializable"] is True
    assert payload["calls_live_provider"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: provider_probe_request_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_provider_probe_contract_exists()
    test_provider_probe_boundary_summary_states_contract_only_rules()
    test_provider_probe_request_supports_disabled_default_without_calling_provider()
    test_disabled_provider_probe_report_maps_to_safe_provider_disabled_stop()
    test_provider_probe_request_supports_deterministic_fixture_ready_state()
    test_live_provider_probe_requires_explicit_opt_in()
    test_provider_probe_request_blocks_missing_required_inputs()
    test_provider_probe_request_serializes_to_plain_dict()