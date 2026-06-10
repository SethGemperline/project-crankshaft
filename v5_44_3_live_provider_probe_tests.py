from __future__ import annotations

import os

from crankshaft_ollama_config import (
    check_ollama_connection,
    check_ollama_model_available,
    enable_ollama_provider,
    make_default_ollama_config,
    replace_ollama_config,
)
from crankshaft_provider_bridge import (
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS,
    call_provider_bridge,
    validate_provider_bridge_result,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
    validate_provider_result,
)


# ============================================================
# PROJECT CRANKSHAFT V5.44.3
# LIVE PROVIDER PROBE TEST
# ============================================================
#
# Boundary:
# - Opt-in live Ollama test only.
# - Skips gracefully unless CRANKSHAFT_RUN_OLLAMA_LIVE_TESTS=1.
# - Uses local Ollama through the V5.44 provider bridge.
# - Does not wire agents to Ollama.
# - Does not execute runtime steps.
# - Does not mutate ObjectiveTree, RuntimeTopology, RuntimeTasks, or Judgment.
#
# To run the real live test in PowerShell:
#
#   $env:CRANKSHAFT_RUN_OLLAMA_LIVE_TESTS="1"
#   python v5_44_3_live_provider_probe_tests.py
#
# To clear the opt-in flag:
#
#   Remove-Item Env:CRANKSHAFT_RUN_OLLAMA_LIVE_TESTS


LIVE_TEST_ENV_VAR = "CRANKSHAFT_RUN_OLLAMA_LIVE_TESTS"


def _live_tests_enabled() -> bool:
    value = str(os.environ.get(LIVE_TEST_ENV_VAR, "")).strip().lower()

    return value in {"1", "true", "yes", "y", "on"}


def _skip(message: str) -> None:
    print(f"SKIP: v5_44_3_live_provider_probe_tests — {message}")


def test_v5_44_3_live_provider_probe_is_opt_in() -> None:
    if _live_tests_enabled():
        return

    _skip(f"{LIVE_TEST_ENV_VAR}=1 not set")


def test_v5_44_3_live_ollama_connection_and_model_are_available() -> None:
    if not _live_tests_enabled():
        return

    config = replace_ollama_config(
        enable_ollama_provider(make_default_ollama_config()),
        timeout_seconds=120,
    )

    connection = check_ollama_connection(config)

    if not connection.connected:
        _skip(connection.message or "Ollama is not running or not reachable.")
        return

    model_check = check_ollama_model_available(config)

    assert model_check.connected is True
    assert model_check.model_available is True
    assert model_check.model == "qwen3"
    assert model_check.blocking_flags == []


def test_v5_44_3_live_provider_bridge_returns_valid_provider_result() -> None:
    if not _live_tests_enabled():
        return

    config = enable_ollama_provider(make_default_ollama_config())

    connection = check_ollama_connection(config)

    if not connection.connected:
        _skip(connection.message or "Ollama is not running or not reachable.")
        return

    model_check = check_ollama_model_available(config)

    if not model_check.model_available:
        _skip(model_check.message or "Configured Ollama model is unavailable.")
        return

    result = call_provider_bridge(
        prompt="Reply with exactly this text: V5.44.3 live provider bridge works.",
        config=config,
        context={
            "slice": "V5.44.3",
            "objective_tree_id": "v5_44_3_live_probe_tree",
            "node_id": "v5_44_3_live_probe_node",
            "node_label": "V5.44.3 Live Provider Probe",
            "context_summary": "Opt-in live Ollama provider bridge proof.",
        },
        prompt_ref="v5_44_3_live_provider_prompt",
        output_ref="v5_44_3_live_provider_output",
    )


    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert result.provider_result.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA
    assert result.provider_result.provider_name == "ollama"
    assert result.provider_result.model_name == "qwen3"
    assert result.provider_result.provider_was_called is True
    assert result.live_provider_used is True
    assert result.response_text.strip()
    assert result.provider_result.text.strip()

    provider_validation = validate_provider_result(result.provider_result)

    assert provider_validation.is_valid is True
    assert provider_validation.blocking_flags == []
    assert validate_provider_bridge_result(result) == []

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


def run_all_tests() -> None:
    test_v5_44_3_live_provider_probe_is_opt_in()
    test_v5_44_3_live_ollama_connection_and_model_are_available()
    test_v5_44_3_live_provider_bridge_returns_valid_provider_result()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_44_3_live_provider_probe_tests")