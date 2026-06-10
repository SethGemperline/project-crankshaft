from __future__ import annotations

import socket
import urllib.error

from crankshaft_ollama_config import (
    enable_ollama_provider,
    make_default_ollama_config,
    replace_ollama_config,
)
from crankshaft_provider_bridge import (
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_MALFORMED,
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_TIMEOUT,
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_UNAVAILABLE,
    call_provider_bridge,
    validate_provider_bridge_result,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE,
    validate_provider_result,
)


# ============================================================
# PROJECT CRANKSHAFT V5.44.4
# SAFE FAILURE TESTS
# ============================================================
#
# Boundary:
# - Mocked transport only.
# - Does not require Ollama to be running.
# - Proves unavailable, wrong model, timeout, and malformed paths.
# - Does not wire agent decisions to Ollama.
# - Does not execute runtime steps.
# - Does not mutate ObjectiveTree, RuntimeTopology, RuntimeTasks, or Judgment.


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
                "name": "qwen3:latest",
                "model": "qwen3:latest",
            }
        ]
    }


def _ollama_offline_transport(url: str, timeout_seconds: float) -> dict:
    raise urllib.error.URLError("simulated Ollama offline")


def _model_check_timeout_transport(url: str, timeout_seconds: float) -> dict:
    raise socket.timeout("simulated model check timeout")


def _malformed_model_check_transport(url: str, timeout_seconds: float):
    return ["not", "a", "tags", "payload"]


def _generate_timeout_transport(payload: dict) -> dict:
    raise socket.timeout("simulated generate timeout")


def _generate_unavailable_transport(payload: dict) -> dict:
    raise urllib.error.URLError("simulated generate unavailable")


def _generate_malformed_transport(payload: dict):
    return ["not", "a", "provider", "response"]


def _generate_malformed_status_transport(payload: dict) -> dict:
    return {
        "status": OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED,
        "raw_output": "{bad-json",
        "elapsed_ms": 15,
    }


def _generate_empty_success_transport(payload: dict) -> dict:
    return {
        "status": "success",
        "response": "",
        "raw_output": "",
        "elapsed_ms": 15,
        "fake_transport": True,
    }


def _transport_must_not_be_called(*args, **kwargs):
    raise AssertionError("generate transport should not have been called")


def _enabled_config():
    return enable_ollama_provider(make_default_ollama_config())


def _assert_boundaries_closed(result) -> None:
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

    assert result.provider_result.mutates_trusted_state is False
    assert result.provider_result.creates_runtime_tasks is False
    assert result.provider_result.mutates_runtime_topology is False
    assert result.provider_result.mutates_objective_tree_structure is False
    assert result.provider_result.recursive_execution_started is False
    assert result.provider_result.routes_or_controls_judgment is False
    assert result.provider_result.organic_growth_enabled is False


def test_v5_44_4_ollama_offline_returns_unavailable_without_crash() -> None:
    result = call_provider_bridge(
        prompt="Offline failure path.",
        config=_enabled_config(),
        transport=_transport_must_not_be_called,
        model_check_transport=_ollama_offline_transport,
    )

    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_UNAVAILABLE
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE
    assert result.live_provider_used is False
    assert result.model_check_connected is False
    assert result.model_available is False
    assert "ollama_model_check_failed" in result.blocking_flags
    assert "ollama_offline" in result.blocking_flags
    provider_validation = validate_provider_result(result.provider_result)
    assert provider_validation.is_valid is False
    assert provider_validation.blocking_flags
    assert validate_provider_bridge_result(result) == []
    _assert_boundaries_closed(result)


def test_v5_44_4_wrong_model_returns_unavailable_before_generate_call() -> None:
    config = replace_ollama_config(
        _enabled_config(),
        model="definitely-not-installed-model",
    )

    result = call_provider_bridge(
        prompt="Wrong model failure path.",
        config=config,
        transport=_transport_must_not_be_called,
        model_check_transport=_model_missing_transport,
    )

    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_UNAVAILABLE
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE
    assert result.live_provider_used is False
    assert result.model_check_connected is True
    assert result.model_available is False
    assert "ollama_model_check_failed" in result.blocking_flags
    assert "ollama_model_unavailable" in result.blocking_flags
    assert "configured model is unavailable" in result.provider_result.error_message.lower()
    provider_validation = validate_provider_result(result.provider_result)
    assert provider_validation.is_valid is False
    assert provider_validation.blocking_flags
    assert validate_provider_bridge_result(result) == []
    _assert_boundaries_closed(result)


def test_v5_44_4_model_check_timeout_returns_unavailable_without_generate_call() -> None:
    result = call_provider_bridge(
        prompt="Model check timeout path.",
        config=_enabled_config(),
        transport=_transport_must_not_be_called,
        model_check_transport=_model_check_timeout_transport,
    )

    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_UNAVAILABLE
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE
    assert result.live_provider_used is False
    assert result.model_check_connected is False
    assert result.model_available is False
    assert "ollama_model_check_failed" in result.blocking_flags
    assert "ollama_connection_timeout" in result.blocking_flags
    provider_validation = validate_provider_result(result.provider_result)
    assert provider_validation.is_valid is False
    assert provider_validation.blocking_flags
    assert validate_provider_bridge_result(result) == []
    _assert_boundaries_closed(result)


def test_v5_44_4_malformed_model_check_returns_unavailable_without_generate_call() -> None:
    result = call_provider_bridge(
        prompt="Malformed model check path.",
        config=_enabled_config(),
        transport=_transport_must_not_be_called,
        model_check_transport=_malformed_model_check_transport,
    )

    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_UNAVAILABLE
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE
    assert result.live_provider_used is False
    assert result.model_check_connected is False
    assert result.model_available is False
    assert "ollama_model_check_failed" in result.blocking_flags
    assert "ollama_tags_response_malformed" in result.blocking_flags
    provider_validation = validate_provider_result(result.provider_result)
    assert provider_validation.is_valid is False
    assert provider_validation.blocking_flags
    assert validate_provider_bridge_result(result) == []
    _assert_boundaries_closed(result)


def test_v5_44_4_generate_timeout_returns_timeout_without_crash() -> None:
    result = call_provider_bridge(
        prompt="Generate timeout path.",
        config=_enabled_config(),
        transport=_generate_timeout_transport,
        model_check_transport=_model_available_transport,
    )

    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_TIMEOUT
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT
    assert result.live_provider_used is True
    assert result.response_text == ""
    assert "provider_result_status:timeout" in result.blocking_flags
    provider_validation = validate_provider_result(result.provider_result)
    assert provider_validation.is_valid is False
    assert provider_validation.blocking_flags
    assert validate_provider_bridge_result(result) == []
    _assert_boundaries_closed(result)


def test_v5_44_4_generate_unavailable_returns_unavailable_without_crash() -> None:
    result = call_provider_bridge(
        prompt="Generate unavailable path.",
        config=_enabled_config(),
        transport=_generate_unavailable_transport,
        model_check_transport=_model_available_transport,
    )

    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_UNAVAILABLE
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE
    assert result.live_provider_used is True
    assert result.response_text == ""
    assert "provider_result_status:unavailable" in result.blocking_flags
    provider_validation = validate_provider_result(result.provider_result)
    assert provider_validation.is_valid is False
    assert provider_validation.blocking_flags
    assert validate_provider_bridge_result(result) == []
    _assert_boundaries_closed(result)


def test_v5_44_4_generate_non_dict_response_returns_malformed_without_crash() -> None:
    result = call_provider_bridge(
        prompt="Generate malformed non-dict path.",
        config=_enabled_config(),
        transport=_generate_malformed_transport,
        model_check_transport=_model_available_transport,
    )

    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_MALFORMED
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED
    assert result.live_provider_used is True
    assert result.response_text == ""
    assert "provider_result_status:malformed" in result.blocking_flags
    provider_validation = validate_provider_result(result.provider_result)
    assert provider_validation.is_valid is False
    assert provider_validation.blocking_flags
    assert validate_provider_bridge_result(result) == []
    _assert_boundaries_closed(result)


def test_v5_44_4_generate_malformed_status_returns_malformed_without_crash() -> None:
    result = call_provider_bridge(
        prompt="Generate malformed status path.",
        config=_enabled_config(),
        transport=_generate_malformed_status_transport,
        model_check_transport=_model_available_transport,
    )

    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_MALFORMED
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED
    assert result.live_provider_used is True
    assert result.response_text == ""
    assert "provider_result_status:malformed" in result.blocking_flags
    provider_validation = validate_provider_result(result.provider_result)
    assert provider_validation.is_valid is False
    assert provider_validation.blocking_flags
    assert validate_provider_bridge_result(result) == []
    _assert_boundaries_closed(result)


def test_v5_44_4_empty_success_response_returns_clean_empty_status() -> None:
    result = call_provider_bridge(
        prompt="Generate empty output path.",
        config=_enabled_config(),
        transport=_generate_empty_success_transport,
        model_check_transport=_model_available_transport,
    )

    assert result.status == "empty"
    assert result.provider_result.status == "empty"
    assert result.live_provider_used is True
    assert result.response_text == ""
    assert "provider_result_status:empty" in result.blocking_flags
    provider_validation = validate_provider_result(result.provider_result)
    assert provider_validation.is_valid is False
    assert provider_validation.blocking_flags
    assert validate_provider_bridge_result(result) == []
    _assert_boundaries_closed(result)


def run_all_tests() -> None:
    test_v5_44_4_ollama_offline_returns_unavailable_without_crash()
    test_v5_44_4_wrong_model_returns_unavailable_before_generate_call()
    test_v5_44_4_model_check_timeout_returns_unavailable_without_generate_call()
    test_v5_44_4_malformed_model_check_returns_unavailable_without_generate_call()
    test_v5_44_4_generate_timeout_returns_timeout_without_crash()
    test_v5_44_4_generate_unavailable_returns_unavailable_without_crash()
    test_v5_44_4_generate_non_dict_response_returns_malformed_without_crash()
    test_v5_44_4_generate_malformed_status_returns_malformed_without_crash()
    test_v5_44_4_empty_success_response_returns_clean_empty_status()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_44_4_safe_failure_tests")