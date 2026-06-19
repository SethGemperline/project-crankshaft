from __future__ import annotations

import socket
import urllib.error

from crankshaft_ollama_config import (
    CRANKSHAFT_OLLAMA_CONFIG_KIND,
    CRANKSHAFT_OLLAMA_CONFIG_VERSION,
    CRANKSHAFT_OLLAMA_DEFAULT_HOST,
    CRANKSHAFT_OLLAMA_DEFAULT_MODEL,
    CRANKSHAFT_OLLAMA_STATUS_CONNECTED,
    CRANKSHAFT_OLLAMA_STATUS_MALFORMED,
    CRANKSHAFT_OLLAMA_STATUS_OFFLINE,
    CRANKSHAFT_OLLAMA_STATUS_TIMEOUT,
    CRANKSHAFT_OLLAMA_STATUS_UNAVAILABLE,
    check_ollama_connection,
    check_ollama_model_available,
    disable_ollama_provider,
    enable_ollama_provider,
    make_default_ollama_config,
    replace_ollama_config,
    validate_ollama_check_result,
    validate_ollama_config,
)


# ============================================================
# PROJECT CRANKSHAFT V5.44.1
# OLLAMA CONFIG MODULE TESTS
# ============================================================


def _successful_tags_transport(url: str, timeout_seconds: float) -> dict:
    return {
        "models": [
            {"name": "qwen3:latest", "model": "qwen3:latest"},
            {"name": "llama3:latest", "model": "llama3:latest"},
        ]
    }


def _missing_model_tags_transport(url: str, timeout_seconds: float) -> dict:
    return {
        "models": [
            {"name": "llama3:latest", "model": "llama3:latest"},
        ]
    }


def _malformed_tags_transport(url: str, timeout_seconds: float):
    return ["not", "a", "dict"]


def _timeout_transport(url: str, timeout_seconds: float) -> dict:
    raise socket.timeout("simulated timeout")


def _offline_transport(url: str, timeout_seconds: float) -> dict:
    raise urllib.error.URLError("simulated offline")


def _unavailable_transport(url: str, timeout_seconds: float) -> dict:
    raise RuntimeError("simulated unavailable")


def test_v5_44_1_default_config_uses_qwen3_and_is_disabled() -> None:
    config = make_default_ollama_config()

    assert config.version == CRANKSHAFT_OLLAMA_CONFIG_VERSION
    assert config.config_kind == CRANKSHAFT_OLLAMA_CONFIG_KIND
    assert config.host == CRANKSHAFT_OLLAMA_DEFAULT_HOST
    assert config.model == CRANKSHAFT_OLLAMA_DEFAULT_MODEL
    assert config.model == "qwen3"
    assert config.timeout_seconds == 300.0
    assert config.timeout_ms == 300000
    assert config.enabled is False

    assert config.local_only is True
    assert config.cloud_dependency is False
    assert config.external_api_calls_allowed is False
    assert config.configurable_model is True
    assert config.enabled_flag_is_master_switch is True
    assert config.safe_default_disabled is True

    assert validate_ollama_config(config) == []


def test_v5_44_1_config_can_be_replaced_and_toggled() -> None:
    config = make_default_ollama_config()

    enabled = enable_ollama_provider(config)
    assert enabled.enabled is True
    assert enabled.model == "qwen3"

    disabled = disable_ollama_provider(enabled)
    assert disabled.enabled is False
    assert disabled.model == "qwen3"

    replaced = replace_ollama_config(
        disabled,
        host="http://localhost:11434/",
        model="custom-model",
        timeout_seconds=12,
        enabled=True,
    )

    assert replaced.host == "http://localhost:11434"
    assert replaced.model == "custom-model"
    assert replaced.timeout_seconds == 12.0
    assert replaced.timeout_ms == 12000
    assert replaced.enabled is True
    assert validate_ollama_config(replaced) == []


def test_v5_44_1_connection_check_success_uses_tags_transport() -> None:
    config = make_default_ollama_config()

    result = check_ollama_connection(
        config,
        transport=_successful_tags_transport,
    )

    assert result.status == CRANKSHAFT_OLLAMA_STATUS_CONNECTED
    assert result.connected is True
    assert result.model_available is False
    assert result.host == "http://localhost:11434"
    assert result.model == "qwen3"
    assert result.endpoint == "/api/tags"
    assert "qwen3:latest" in result.available_models
    assert validate_ollama_check_result(result) == []


def test_v5_44_1_model_available_accepts_latest_tag_suffix() -> None:
    config = make_default_ollama_config(model="qwen3")

    result = check_ollama_model_available(
        config,
        transport=_successful_tags_transport,
    )

    assert result.status == CRANKSHAFT_OLLAMA_STATUS_CONNECTED
    assert result.connected is True
    assert result.model_available is True
    assert result.model == "qwen3"
    assert result.blocking_flags == []
    assert "model available" in result.message.lower()
    assert validate_ollama_check_result(result) == []


def test_v5_44_1_missing_model_returns_unavailable_without_crash() -> None:
    config = make_default_ollama_config(model="qwen3")

    result = check_ollama_model_available(
        config,
        transport=_missing_model_tags_transport,
    )

    assert result.status == CRANKSHAFT_OLLAMA_STATUS_UNAVAILABLE
    assert result.connected is True
    assert result.model_available is False
    assert "ollama_model_unavailable" in result.blocking_flags
    assert "configured model is unavailable" in result.message
    assert validate_ollama_check_result(result) == []


def test_v5_44_1_malformed_tags_response_returns_clean_result() -> None:
    config = make_default_ollama_config()

    result = check_ollama_connection(
        config,
        transport=_malformed_tags_transport,
    )

    assert result.status == CRANKSHAFT_OLLAMA_STATUS_MALFORMED
    assert result.connected is False
    assert "ollama_tags_response_malformed" in result.blocking_flags
    assert validate_ollama_check_result(result) == []


def test_v5_44_1_timeout_returns_clean_result() -> None:
    config = make_default_ollama_config()

    result = check_ollama_connection(
        config,
        transport=_timeout_transport,
    )

    assert result.status == CRANKSHAFT_OLLAMA_STATUS_TIMEOUT
    assert result.connected is False
    assert "ollama_connection_timeout" in result.blocking_flags
    assert validate_ollama_check_result(result) == []


def test_v5_44_1_offline_returns_clean_result() -> None:
    config = make_default_ollama_config()

    result = check_ollama_connection(
        config,
        transport=_offline_transport,
    )

    assert result.status == CRANKSHAFT_OLLAMA_STATUS_OFFLINE
    assert result.connected is False
    assert "ollama_offline" in result.blocking_flags
    assert validate_ollama_check_result(result) == []


def test_v5_44_1_unavailable_returns_clean_result() -> None:
    config = make_default_ollama_config()

    result = check_ollama_connection(
        config,
        transport=_unavailable_transport,
    )

    assert result.status == CRANKSHAFT_OLLAMA_STATUS_UNAVAILABLE
    assert result.connected is False
    assert "ollama_connection_unavailable" in result.blocking_flags
    assert validate_ollama_check_result(result) == []


def test_v5_44_1_config_boundaries_remain_protected() -> None:
    config = make_default_ollama_config()

    assert config.calls_agent_decision_points is False
    assert config.executes_runtime_step is False
    assert config.scans_runtime_state is False
    assert config.plans_runtime_step is False
    assert config.runs_runtime_loop is False
    assert config.mutates_trusted_state is False
    assert config.creates_runtime_tasks is False
    assert config.mutates_runtime_topology is False
    assert config.mutates_objective_tree_structure is False
    assert config.recursive_execution_started is False
    assert config.routes_or_controls_judgment is False
    assert config.organic_growth_enabled is False


def test_v5_44_1_check_result_boundaries_remain_protected() -> None:
    result = check_ollama_connection(
        make_default_ollama_config(),
        transport=_successful_tags_transport,
    )

    assert result.calls_agent_decision_points is False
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


def run_all_tests() -> None:
    test_v5_44_1_default_config_uses_qwen3_and_is_disabled()
    test_v5_44_1_config_can_be_replaced_and_toggled()
    test_v5_44_1_connection_check_success_uses_tags_transport()
    test_v5_44_1_model_available_accepts_latest_tag_suffix()
    test_v5_44_1_missing_model_returns_unavailable_without_crash()
    test_v5_44_1_malformed_tags_response_returns_clean_result()
    test_v5_44_1_timeout_returns_clean_result()
    test_v5_44_1_offline_returns_clean_result()
    test_v5_44_1_unavailable_returns_clean_result()
    test_v5_44_1_config_boundaries_remain_protected()
    test_v5_44_1_check_result_boundaries_remain_protected()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_44_1_ollama_config_tests")