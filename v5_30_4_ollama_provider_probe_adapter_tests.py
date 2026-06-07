from __future__ import annotations

import inspect

from objective_agent_ollama_provider_probe import (
    OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_STATUS_BLOCKED,
    OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_STATUS_COMPLETED,
    OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_VERSION,
    build_ollama_generate_payload,
    make_ollama_provider_probe_adapter_config,
    objective_agent_ollama_provider_probe_boundary_summary,
    run_ollama_provider_probe_with_transport,
    validate_ollama_provider_probe_adapter_config,
    validate_ollama_provider_probe_report,
)
from objective_agent_provider_modes import (
    make_live_ollama_provider_mode_config,
)
from objective_agent_provider_probe import (
    build_provider_probe_request,
    format_provider_probe_report,
)
from objective_agent_provider_prompt_snapshot import (
    build_provider_prompt_snapshot,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT,
)
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
)


# ============================================================
# PROJECT CRANKSHAFT V5.30.4
# OLLAMA PROVIDER PROBE ADAPTER TESTS
# ============================================================
#
# What this test proves:
# - Ollama-shaped probe adapter exists.
# - It builds /api/generate-style payloads.
# - It uses injected fake transport for smoke-safe probe tests.
# - Fake success maps into ProviderResult success + safety + budget trace.
# - Fake timeout maps into ProviderResult timeout + blocked stop.
#
# Boundary:
# - No real Ollama/network call.
# - No runtime step execution.
# - No loop/scanner/planner integration.
# - No trusted state mutation by default.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree mutation.
# - No recursive execution.
# - No Judgment routing/control.
# - No organic growth.


def make_live_config():
    return make_live_ollama_provider_mode_config(
        config_id="v5_30_4_live_ollama_provider_mode_config",
        model_name="llama_fixture",
        max_provider_calls_per_step=1,
        max_provider_calls_per_loop=1,
        timeout_ms=15000,
        max_output_chars=1200,
        explicit_live_opt_in=True,
    )


def make_snapshot(config):
    return build_provider_prompt_snapshot(
        snapshot_id="v5_30_4_ollama_prompt_snapshot",
        prompt_text=(
            "You are answering as Character System. Summarize the child "
            "character answers for the Story Outline."
        ),
        prompt_purpose="Ollama provider probe adapter prompt.",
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
        context_summary="Consumed child answers are available as prompt context.",
        constraints_summary="Stay within Character System scope.",
        expected_output_shape="Plain text answer packet summary.",
        validation_contract_ref="v5_30_4_ollama_probe_validation_ref",
        trace_id="trace_v5_30_4_ollama_probe",
        runtime_step_id="runtime_step_answer_uphill",
        loop_id="loop_v5_30_4_ollama_probe",
    )


def make_live_request(config, snapshot):
    return build_provider_probe_request(
        request_id="v5_30_4_ollama_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        live_probe_opt_in=True,
    )


def test_ollama_provider_probe_adapter_contract_exists() -> None:
    import objective_agent_ollama_provider_probe

    source = inspect.getsource(objective_agent_ollama_provider_probe)

    assert (
        OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_VERSION
        == "v5_30_4_ollama_provider_probe_adapter"
    )

    assert "class ObjectiveAgentOllamaProviderProbeAdapterConfig" in source
    assert "def make_ollama_provider_probe_adapter_config" in source
    assert "def validate_ollama_provider_probe_adapter_config" in source
    assert "def build_ollama_generate_payload" in source
    assert "def run_ollama_provider_probe_with_transport" in source
    assert "def validate_ollama_provider_probe_report" in source
    assert "def objective_agent_ollama_provider_probe_boundary_summary" in source

    print("PASS: ollama_provider_probe_adapter_contract_exists")
    print()


def test_ollama_provider_probe_boundary_summary_states_adapter_rules() -> None:
    summary = objective_agent_ollama_provider_probe_boundary_summary()
    text = "\n".join(summary)

    assert "Ollama-shaped provider probe adapter" in text
    assert "injected transport callable" in text
    assert "smoke tests do not perform real network I/O" in text
    assert "/api/generate style payload" in text
    assert "ProviderResult success envelope" in text
    assert "timeout, unavailable, empty, and malformed" in text
    assert "provider safety mapping" in text
    assert "provider budget trace" in text
    assert "provider-neutral ProviderProbeReport" in text
    assert "explicit live opt-in" in text
    assert "does not execute runtime steps" in text
    assert "does not scan, plan, or run the runtime loop" in text
    assert "does not mutate ObjectiveAgent state" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not route or control Artificial Judgment" in text
    assert "does not enable organic growth" in text
    assert "does not make provider output trusted state by default" in text

    print("PASS: ollama_provider_probe_boundary_summary_states_adapter_rules")
    print()


def test_ollama_provider_probe_adapter_config_requires_explicit_opt_in() -> None:
    blocked_config = make_ollama_provider_probe_adapter_config(
        config_id="v5_30_4_blocked_adapter_config",
        model_name="llama_fixture",
        explicit_live_opt_in=False,
    )

    blocked_validation = validate_ollama_provider_probe_adapter_config(blocked_config)

    assert blocked_validation.is_valid is False
    assert "ollama_provider_probe_requires_explicit_live_opt_in" in (
        blocked_validation.blocking_flags
    )

    ready_config = make_ollama_provider_probe_adapter_config(
        config_id="v5_30_4_ready_adapter_config",
        model_name="llama_fixture",
        timeout_ms=15000,
        max_output_chars=1200,
        explicit_live_opt_in=True,
    )

    ready_validation = validate_ollama_provider_probe_adapter_config(ready_config)

    assert ready_validation.is_valid is True
    assert ready_validation.blocking_flags == []
    assert ready_config.base_url == "http://localhost:11434"
    assert ready_config.endpoint == "/api/generate"
    assert ready_config.model_name == "llama_fixture"
    assert ready_config.timeout_ms == 15000
    assert ready_config.max_output_chars == 1200
    assert ready_config.stream is False
    assert ready_config.requires_injected_transport is True

    print("PASS: ollama_provider_probe_adapter_config_requires_explicit_opt_in")
    print()


def test_ollama_generate_payload_uses_model_prompt_stream_false() -> None:
    config = make_live_config()
    snapshot = make_snapshot(config)
    request = make_live_request(config, snapshot)

    adapter_config = make_ollama_provider_probe_adapter_config(
        config_id="v5_30_4_payload_adapter_config",
        model_name="llama_fixture",
        request_format="json",
        explicit_live_opt_in=True,
    )

    payload = build_ollama_generate_payload(
        request=request,
        adapter_config=adapter_config,
    )

    assert payload["model"] == "llama_fixture"
    assert payload["prompt"] == request.prompt_text
    assert payload["stream"] is False
    assert payload["format"] == "json"

    print("PASS: ollama_generate_payload_uses_model_prompt_stream_false")
    print()


def test_ollama_probe_fake_transport_success_returns_provider_probe_report() -> None:
    config = make_live_config()
    snapshot = make_snapshot(config)
    request = make_live_request(config, snapshot)

    adapter_config = make_ollama_provider_probe_adapter_config(
        config_id="v5_30_4_success_adapter_config",
        model_name="llama_fixture",
        timeout_ms=15000,
        max_output_chars=1200,
        explicit_live_opt_in=True,
    )

    def fake_transport(payload):
        assert payload["model"] == "llama_fixture"
        assert payload["stream"] is False
        assert "Character System" in payload["prompt"]

        return {
            "status": OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
            "text": "Ollama fake transport answer for Character System.",
            "raw_output": "Ollama fake transport answer for Character System.",
            "elapsed_ms": 11,
            "validation_passed": True,
            "trusted_state_update_allowed": False,
            "fake_transport": True,
        }

    report = run_ollama_provider_probe_with_transport(
        report_id="v5_30_4_ollama_success_probe_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        adapter_config=adapter_config,
        transport=fake_transport,
    )

    validation = validate_ollama_provider_probe_report(report)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert report.version == "v5_30_1_provider_probe_contract"
    assert report.completed is True
    assert report.status == OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_STATUS_COMPLETED
    assert report.report_id == "v5_30_4_ollama_success_probe_report"

    assert report.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA
    assert report.provider_name == "ollama"
    assert report.model_name == "llama_fixture"

    assert report.provider_result is not None
    assert report.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert report.provider_result.text == "Ollama fake transport answer for Character System."
    assert report.provider_result.provider_was_called is True
    assert report.provider_result.trusted_state_update_allowed is False

    assert report.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
    assert report.runtime_stop_reason == ""
    assert report.safe_to_continue is True
    assert report.should_stop_runtime is False
    assert report.should_block_trusted_state is True

    assert report.provider_budget_trace is not None
    assert report.provider_budget_trace.provider_was_called is True
    assert report.provider_budget_trace.prompt_token_estimate == snapshot.prompt_token_estimate
    assert report.provider_budget_trace.provider_call_budget_available is True

    # The probe adapter did not run a runtime step or mutate state.
    assert report.calls_live_provider is False
    assert report.executes_runtime_step is False
    assert report.runs_runtime_loop is False
    assert report.mutates_trusted_state is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False

    print("PASS: ollama_probe_fake_transport_success_returns_provider_probe_report")
    print(format_provider_probe_report(report))
    print()


def test_ollama_probe_fake_timeout_maps_to_safe_blocked_stop() -> None:
    config = make_live_config()
    snapshot = make_snapshot(config)
    request = make_live_request(config, snapshot)

    adapter_config = make_ollama_provider_probe_adapter_config(
        config_id="v5_30_4_timeout_adapter_config",
        model_name="llama_fixture",
        timeout_ms=15000,
        max_output_chars=1200,
        explicit_live_opt_in=True,
    )

    def fake_timeout_transport(payload):
        raise TimeoutError("fake timeout")

    report = run_ollama_provider_probe_with_transport(
        report_id="v5_30_4_ollama_timeout_probe_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        adapter_config=adapter_config,
        transport=fake_timeout_transport,
    )

    validation = validate_ollama_provider_probe_report(report)

    # Timeout is a valid safe probe outcome.
    assert validation.is_valid is True
    assert report.completed is False
    assert report.status == OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_STATUS_BLOCKED

    assert report.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT
    assert report.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT
    assert report.runtime_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED
    assert report.safe_to_continue is False
    assert report.should_stop_runtime is True
    assert report.should_block_trusted_state is True
    assert report.retryable is True

    assert report.provider_was_called is True
    assert report.calls_live_provider is False
    assert report.mutates_trusted_state is False

    print("PASS: ollama_probe_fake_timeout_maps_to_safe_blocked_stop")
    print()


def test_ollama_probe_blocks_missing_transport_without_network_call() -> None:
    config = make_live_config()
    snapshot = make_snapshot(config)
    request = make_live_request(config, snapshot)

    adapter_config = make_ollama_provider_probe_adapter_config(
        config_id="v5_30_4_missing_transport_adapter_config",
        model_name="llama_fixture",
        explicit_live_opt_in=True,
    )

    report = run_ollama_provider_probe_with_transport(
        report_id="v5_30_4_missing_transport_probe_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        adapter_config=adapter_config,
        transport=None,
    )

    validation = validate_ollama_provider_probe_report(report)

    assert report.completed is False
    assert validation.is_valid is False
    assert "ollama_provider_probe_missing_transport" in validation.blocking_flags
    assert report.provider_was_called is True
    assert report.calls_live_provider is False

    print("PASS: ollama_probe_blocks_missing_transport_without_network_call")
    print()


def test_ollama_provider_probe_report_serializes_to_plain_dict() -> None:
    config = make_live_config()
    snapshot = make_snapshot(config)
    request = make_live_request(config, snapshot)

    adapter_config = make_ollama_provider_probe_adapter_config(
        config_id="v5_30_4_serialization_adapter_config",
        model_name="llama_fixture",
        explicit_live_opt_in=True,
    )

    def fake_transport(payload):
        return {
            "status": OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
            "text": "Serializable fake Ollama response.",
            "elapsed_ms": 5,
            "validation_passed": True,
            "trusted_state_update_allowed": False,
            "fake_transport": True,
        }

    report = run_ollama_provider_probe_with_transport(
        report_id="v5_30_4_serialization_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        adapter_config=adapter_config,
        transport=fake_transport,
    )

    payload = report.to_dict()

    assert payload["version"] == "v5_30_1_provider_probe_contract"
    assert payload["report_id"] == "v5_30_4_serialization_report"
    assert payload["provider_mode"] == OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA
    assert payload["provider_result"]["text"] == "Serializable fake Ollama response."
    assert payload["provider_budget_trace"]["provider_call_budget_available"] is True
    assert payload["calls_live_provider"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: ollama_provider_probe_report_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_ollama_provider_probe_adapter_contract_exists()
    test_ollama_provider_probe_boundary_summary_states_adapter_rules()
    test_ollama_provider_probe_adapter_config_requires_explicit_opt_in()
    test_ollama_generate_payload_uses_model_prompt_stream_false()
    test_ollama_probe_fake_transport_success_returns_provider_probe_report()
    test_ollama_probe_fake_timeout_maps_to_safe_blocked_stop()
    test_ollama_probe_blocks_missing_transport_without_network_call()
    test_ollama_provider_probe_report_serializes_to_plain_dict()