from __future__ import annotations

import socket
import urllib.error

from crankshaft_ollama_config import (
    enable_ollama_provider,
    make_default_ollama_config,
)
from crankshaft_provider_bridge import (
    CRANKSHAFT_PROVIDER_BRIDGE_KIND,
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_DISABLED,
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_MALFORMED,
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS,
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_TIMEOUT,
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_UNAVAILABLE,
    CRANKSHAFT_PROVIDER_BRIDGE_VERSION,
    call_provider_bridge,
    validate_provider_bridge_result,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE,
)


# ============================================================
# PROJECT CRANKSHAFT V5.44.2
# PROVIDER BRIDGE TESTS
# ============================================================
#
# Boundary:
# - Uses mocked transports only.
# - Does not require Ollama to be running.
# - Does not wire agent decisions to Ollama.
# - Does not mutate runtime/tree/task state.


def _model_available_transport(url: str, timeout_seconds: float) -> dict:
    return {
        "models": [
            {
                "name": "qwen3:latest",
                "model": "qwen3:latest",
            }
        ]
    }


def _model_missing_transport(url: str, timeout_seconds: float) -> dict:
    return {
        "models": [
            {
                "name": "llama3:latest",
                "model": "llama3:latest",
            }
        ]
    }


def _model_offline_transport(url: str, timeout_seconds: float) -> dict:
    raise urllib.error.URLError("simulated offline")


def _success_generate_transport(payload: dict) -> dict:
    assert payload["model"] == "qwen3"
    assert payload["prompt"]

    return {
        "status": OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
        "response": "Project Crankshaft provider bridge response.",
        "raw_output": '{"response": "Project Crankshaft provider bridge response."}',
        "structured_payload": {
            "response": "Project Crankshaft provider bridge response.",
        },
        "elapsed_ms": 25,
        "validation_passed": True,
        "trusted_state_update_allowed": False,
        "fake_transport": True,
    }


def _timeout_generate_transport(payload: dict) -> dict:
    raise socket.timeout("simulated timeout")


def _unavailable_generate_transport(payload: dict) -> dict:
    raise urllib.error.URLError("simulated unavailable")


def _malformed_generate_transport(payload: dict):
    return ["not", "a", "dict"]


def _empty_generate_transport(payload: dict) -> dict:
    return {
        "status": OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
        "response": "",
        "raw_output": "",
        "elapsed_ms": 10,
        "fake_transport": True,
    }


def _transport_must_not_be_called(*args, **kwargs):
    raise AssertionError("transport should not have been called")


def test_v5_44_2_disabled_config_returns_disabled_without_live_call() -> None:
    config = make_default_ollama_config(enabled=False)

    result = call_provider_bridge(
        prompt="This should not call Ollama.",
        config=config,
        transport=_transport_must_not_be_called,
        model_check_transport=_transport_must_not_be_called,
    )

    assert result.version == CRANKSHAFT_PROVIDER_BRIDGE_VERSION
    assert result.result_kind == CRANKSHAFT_PROVIDER_BRIDGE_KIND
    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_DISABLED
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED
    assert result.provider_result.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
    assert result.provider_result.provider_was_called is False
    assert result.live_provider_used is False
    assert result.response_text == ""
    assert "ollama_provider_disabled" in result.blocking_flags
    assert validate_provider_bridge_result(result) == []


def test_v5_44_2_model_unavailable_blocks_before_generate_call() -> None:
    config = enable_ollama_provider(make_default_ollama_config())

    result = call_provider_bridge(
        prompt="Do not generate if model is unavailable.",
        config=config,
        transport=_transport_must_not_be_called,
        model_check_transport=_model_missing_transport,
    )

    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_UNAVAILABLE
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE
    assert result.provider_result.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA
    assert result.provider_result.provider_was_called is True
    assert result.live_provider_used is False
    assert result.model_check_connected is True
    assert result.model_available is False
    assert "ollama_model_check_failed" in result.blocking_flags
    assert validate_provider_bridge_result(result) == []


def test_v5_44_2_model_check_offline_returns_unavailable_without_generate_call() -> None:
    config = enable_ollama_provider(make_default_ollama_config())

    result = call_provider_bridge(
        prompt="Do not generate if Ollama is offline.",
        config=config,
        transport=_transport_must_not_be_called,
        model_check_transport=_model_offline_transport,
    )

    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_UNAVAILABLE
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE
    assert result.live_provider_used is False
    assert result.model_check_connected is False
    assert result.model_available is False
    assert "ollama_model_check_failed" in result.blocking_flags
    assert "ollama_offline" in result.blocking_flags
    assert validate_provider_bridge_result(result) == []


def test_v5_44_2_success_path_uses_existing_probe_and_returns_provider_result() -> None:
    config = enable_ollama_provider(make_default_ollama_config())

    result = call_provider_bridge(
        prompt="Return a short V5.44.2 provider bridge response.",
        config=config,
        context={"slice": "V5.44.2"},
        prompt_ref="v5_44_2_prompt_ref",
        output_ref="v5_44_2_output_ref",
        transport=_success_generate_transport,
        model_check_transport=_model_available_transport,
    )

    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert result.provider_result.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA
    assert result.provider_result.provider_name == "ollama"
    assert result.provider_result.model_name == "qwen3"
    assert result.provider_result.text == "Project Crankshaft provider bridge response."
    assert result.response_text == "Project Crankshaft provider bridge response."
    assert result.live_provider_used is True
    assert result.model_check_connected is True
    assert result.model_available is True
    assert result.provider_result_valid is True
    assert result.uses_existing_ollama_probe_infrastructure is True
    assert result.returns_provider_result_envelope is True
    assert result.single_future_entrypoint is True
    assert validate_provider_bridge_result(result) == []


def test_v5_44_2_timeout_path_returns_clean_timeout_result() -> None:
    config = enable_ollama_provider(make_default_ollama_config())

    result = call_provider_bridge(
        prompt="Simulate timeout.",
        config=config,
        transport=_timeout_generate_transport,
        model_check_transport=_model_available_transport,
    )

    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_TIMEOUT
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT
    assert result.live_provider_used is True
    assert result.response_text == ""
    assert result.handles_timeout_path is True
    assert validate_provider_bridge_result(result) == []


def test_v5_44_2_unavailable_path_returns_clean_unavailable_result() -> None:
    config = enable_ollama_provider(make_default_ollama_config())

    result = call_provider_bridge(
        prompt="Simulate unavailable provider.",
        config=config,
        transport=_unavailable_generate_transport,
        model_check_transport=_model_available_transport,
    )

    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_UNAVAILABLE
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE
    assert result.live_provider_used is True
    assert result.response_text == ""
    assert result.handles_unavailable_path is True
    assert validate_provider_bridge_result(result) == []


def test_v5_44_2_malformed_path_returns_clean_malformed_result() -> None:
    config = enable_ollama_provider(make_default_ollama_config())

    result = call_provider_bridge(
        prompt="Simulate malformed provider output.",
        config=config,
        transport=_malformed_generate_transport,
        model_check_transport=_model_available_transport,
    )

    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_MALFORMED
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED
    assert result.live_provider_used is True
    assert result.response_text == ""
    assert result.handles_malformed_path is True
    assert validate_provider_bridge_result(result) == []


def test_v5_44_2_empty_output_maps_to_provider_empty_status() -> None:
    config = enable_ollama_provider(make_default_ollama_config())

    result = call_provider_bridge(
        prompt="Simulate empty provider output.",
        config=config,
        transport=_empty_generate_transport,
        model_check_transport=_model_available_transport,
    )

    assert result.status == "empty"
    assert result.provider_result.status == "empty"
    assert result.live_provider_used is True
    assert result.response_text == ""
    assert validate_provider_bridge_result(result) == []


def test_v5_44_2_missing_prompt_returns_malformed_without_live_call() -> None:
    config = enable_ollama_provider(make_default_ollama_config())

    result = call_provider_bridge(
        prompt="",
        config=config,
        transport=_transport_must_not_be_called,
        model_check_transport=_transport_must_not_be_called,
    )

    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_MALFORMED
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED
    assert result.live_provider_used is False
    assert "missing_provider_bridge_prompt" in result.blocking_flags
    assert validate_provider_bridge_result(result) == []


def test_v5_44_2_bridge_boundaries_remain_closed() -> None:
    config = enable_ollama_provider(make_default_ollama_config())

    result = call_provider_bridge(
        prompt="Boundary check.",
        config=config,
        transport=_success_generate_transport,
        model_check_transport=_model_available_transport,
    )

    assert result.ui_dependency is False
    assert result.wires_agent_decision_points is False
    assert result.executes_runtime_step is False
    assert result.scans_runtime_state is False
    assert result.plans_runtime_step is False
    assert result.runs_runtime_loop is False
    assert result.mutates_trusted_state is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False
    assert result.recursive_execution_started is False
    assert result.routes_or_controls_judgment is False
    assert result.organic_growth_enabled is False
    assert validate_provider_bridge_result(result) == []


def run_all_tests() -> None:
    test_v5_44_2_disabled_config_returns_disabled_without_live_call()
    test_v5_44_2_model_unavailable_blocks_before_generate_call()
    test_v5_44_2_model_check_offline_returns_unavailable_without_generate_call()
    test_v5_44_2_success_path_uses_existing_probe_and_returns_provider_result()
    test_v5_44_2_timeout_path_returns_clean_timeout_result()
    test_v5_44_2_unavailable_path_returns_clean_unavailable_result()
    test_v5_44_2_malformed_path_returns_clean_malformed_result()
    test_v5_44_2_empty_output_maps_to_provider_empty_status()
    test_v5_44_2_missing_prompt_returns_malformed_without_live_call()
    test_v5_44_2_bridge_boundaries_remain_closed()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_44_2_provider_bridge_tests")