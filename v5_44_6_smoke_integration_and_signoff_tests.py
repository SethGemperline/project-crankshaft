from __future__ import annotations

import os
import socket
import urllib.error

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import QApplication, QLabel

import crankshaft_ui
from crankshaft_ollama_config import (
    CRANKSHAFT_OLLAMA_DEFAULT_MODEL,
    CRANKSHAFT_OLLAMA_STATUS_CONNECTED,
    CRANKSHAFT_OLLAMA_STATUS_OFFLINE,
    CrankshaftOllamaCheckResult,
    check_ollama_connection,
    check_ollama_model_available,
    enable_ollama_provider,
    make_default_ollama_config,
    replace_ollama_config,
    validate_ollama_check_result,
    validate_ollama_config,
)
from crankshaft_provider_bridge import (
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_DISABLED,
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_MALFORMED,
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS,
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_TIMEOUT,
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_UNAVAILABLE,
    call_provider_bridge,
    validate_provider_bridge_result,
)
from crankshaft_ui import (
    build_crankshaft_main_window,
    inspect_crankshaft_ui_shell,
    validate_crankshaft_ui_shell_report,
)
from crankshaft_ui_status_bar import (
    CRANKSHAFT_PROVIDER_STATUS_CONNECTED,
    CRANKSHAFT_PROVIDER_STATUS_DISABLED,
    CRANKSHAFT_PROVIDER_STATUS_OFFLINE,
    CrankshaftStatusBar,
    validate_crankshaft_status_bar_report,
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
# PROJECT CRANKSHAFT V5.44.6
# SMOKE INTEGRATION AND SIGNOFF TESTS
# ============================================================
#
# V5.44 signoff confirms:
# - Ollama config module exists.
# - Default model is qwen3.
# - Live provider remains disabled by default.
# - Provider bridge returns existing provider result envelopes.
# - Disabled, unavailable, timeout, and malformed paths are safe.
# - Live Ollama probe remains opt-in outside normal smoke.
# - UI status bar exposes Ollama connection status.
# - Registry menu exposes Enable/Disable Live Provider.
# - No V5.45 agent decision wiring is introduced.


_TEST_APP = None


def _app():
    global _TEST_APP

    app = QApplication.instance()

    if app is None:
        _TEST_APP = QApplication([])
        app = _TEST_APP
    else:
        _TEST_APP = app

    return app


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
        "response": "V5.44.6 provider bridge signoff response.",
        "raw_output": '{"response": "V5.44.6 provider bridge signoff response."}',
        "structured_payload": {
            "response": "V5.44.6 provider bridge signoff response.",
        },
        "elapsed_ms": 20,
        "validation_passed": True,
        "trusted_state_update_allowed": False,
        "fake_transport": True,
    }


def _timeout_generate_transport(payload: dict) -> dict:
    raise socket.timeout("simulated timeout")


def _malformed_generate_transport(payload: dict):
    return ["not", "a", "provider", "response"]


def _transport_must_not_be_called(*args, **kwargs):
    raise AssertionError("transport should not have been called")


def _connected_check(config):
    return CrankshaftOllamaCheckResult(
        version="v5_44_1_ollama_check",
        result_kind="crankshaft_ollama_check_result",
        status=CRANKSHAFT_OLLAMA_STATUS_CONNECTED,
        connected=True,
        model_available=True,
        host=config.host,
        model=config.model,
        endpoint="/api/tags",
        message=f"Ollama model available: {config.model}",
        available_models=[f"{config.model}:latest"],
        blocking_flags=[],
    )


def _offline_check(config):
    return CrankshaftOllamaCheckResult(
        version="v5_44_1_ollama_check",
        result_kind="crankshaft_ollama_check_result",
        status=CRANKSHAFT_OLLAMA_STATUS_OFFLINE,
        connected=False,
        model_available=False,
        host=config.host,
        model=config.model,
        endpoint="/api/tags",
        message="Ollama offline or unreachable.",
        available_models=[],
        blocking_flags=["ollama_offline"],
    )


class ProviderCheckStub:
    def __init__(self, result_builder):
        self.result_builder = result_builder
        self.calls = 0

    def __call__(self, config):
        self.calls += 1
        return self.result_builder(config)


def _assert_bridge_boundaries_closed(result) -> None:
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


def test_v5_44_6_config_defaults_and_model_check_are_safe() -> None:
    config = make_default_ollama_config()

    assert config.model == CRANKSHAFT_OLLAMA_DEFAULT_MODEL
    assert config.model == "qwen3"
    assert config.enabled is False
    assert config.timeout_ms == 180000
    assert config.local_only is True
    assert config.cloud_dependency is False
    assert config.external_api_calls_allowed is False
    assert validate_ollama_config(config) == []

    connection = check_ollama_connection(
        config,
        transport=_model_available_transport,
    )
    assert connection.connected is True
    assert connection.status == CRANKSHAFT_OLLAMA_STATUS_CONNECTED
    assert "qwen3:latest" in connection.available_models
    assert validate_ollama_check_result(connection) == []

    model_check = check_ollama_model_available(
        config,
        transport=_model_available_transport,
    )
    assert model_check.connected is True
    assert model_check.model_available is True
    assert model_check.model == "qwen3"
    assert validate_ollama_check_result(model_check) == []


def test_v5_44_6_provider_bridge_disabled_default_returns_disabled() -> None:
    result = call_provider_bridge(
        prompt="Disabled default path.",
        config=make_default_ollama_config(enabled=False),
        transport=_transport_must_not_be_called,
        model_check_transport=_transport_must_not_be_called,
    )

    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_DISABLED
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED
    assert result.provider_result.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
    assert result.live_provider_used is False
    assert result.provider_result.provider_was_called is False
    assert "ollama_provider_disabled" in result.blocking_flags
    assert validate_provider_bridge_result(result) == []
    _assert_bridge_boundaries_closed(result)


def test_v5_44_6_provider_bridge_success_path_uses_envelope() -> None:
    config = enable_ollama_provider(make_default_ollama_config())

    result = call_provider_bridge(
        prompt="Return one short V5.44.6 signoff response.",
        config=config,
        context={"slice": "V5.44.6"},
        prompt_ref="v5_44_6_prompt_ref",
        output_ref="v5_44_6_output_ref",
        transport=_success_generate_transport,
        model_check_transport=_model_available_transport,
    )

    assert result.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS
    assert result.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert result.provider_result.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA
    assert result.provider_result.provider_name == "ollama"
    assert result.provider_result.model_name == "qwen3"
    assert result.response_text == "V5.44.6 provider bridge signoff response."
    assert result.live_provider_used is True
    assert result.provider_result_valid is True
    assert result.uses_existing_ollama_probe_infrastructure is True
    assert result.returns_provider_result_envelope is True
    assert result.single_future_entrypoint is True
    assert validate_provider_bridge_result(result) == []
    _assert_bridge_boundaries_closed(result)


def test_v5_44_6_provider_bridge_safe_failure_paths_are_clean() -> None:
    config = enable_ollama_provider(make_default_ollama_config())

    missing_model = call_provider_bridge(
        prompt="Missing model path.",
        config=replace_ollama_config(config, model="missing-model"),
        transport=_transport_must_not_be_called,
        model_check_transport=_model_missing_transport,
    )
    assert missing_model.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_UNAVAILABLE
    assert missing_model.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE
    assert missing_model.live_provider_used is False
    assert "ollama_model_check_failed" in missing_model.blocking_flags
    assert validate_provider_bridge_result(missing_model) == []
    _assert_bridge_boundaries_closed(missing_model)

    offline = call_provider_bridge(
        prompt="Offline path.",
        config=config,
        transport=_transport_must_not_be_called,
        model_check_transport=_model_offline_transport,
    )
    assert offline.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_UNAVAILABLE
    assert offline.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE
    assert offline.live_provider_used is False
    assert "ollama_model_check_failed" in offline.blocking_flags
    assert validate_provider_bridge_result(offline) == []
    _assert_bridge_boundaries_closed(offline)

    timeout = call_provider_bridge(
        prompt="Timeout path.",
        config=config,
        transport=_timeout_generate_transport,
        model_check_transport=_model_available_transport,
    )
    assert timeout.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_TIMEOUT
    assert timeout.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT
    assert timeout.live_provider_used is True
    assert validate_provider_bridge_result(timeout) == []
    _assert_bridge_boundaries_closed(timeout)

    malformed = call_provider_bridge(
        prompt="Malformed path.",
        config=config,
        transport=_malformed_generate_transport,
        model_check_transport=_model_available_transport,
    )
    assert malformed.status == CRANKSHAFT_PROVIDER_BRIDGE_STATUS_MALFORMED
    assert malformed.provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED
    assert malformed.live_provider_used is True
    assert validate_provider_bridge_result(malformed) == []
    _assert_bridge_boundaries_closed(malformed)


def test_v5_44_6_status_bar_provider_indicator_signs_off() -> None:
    _app()

    status_bar = CrankshaftStatusBar()
    provider_label = status_bar.findChild(QLabel, "crankshaft_status_provider_label")

    assert provider_label is not None
    assert provider_label.text() == "Ollama: unknown"

    status_bar.show_ollama_connected(enabled=True, detail="signoff connected")
    assert status_bar.provider_status == CRANKSHAFT_PROVIDER_STATUS_CONNECTED
    assert status_bar.provider_enabled is True
    assert status_bar.provider_label.text() == "Ollama: connected enabled"

    status_bar.show_ollama_disabled(detail="signoff disabled")
    assert status_bar.provider_status == CRANKSHAFT_PROVIDER_STATUS_DISABLED
    assert status_bar.provider_enabled is False
    assert status_bar.provider_label.text() == "Ollama: disabled"

    report = status_bar.inspect_status_bar()
    blockers = validate_crankshaft_status_bar_report(report)

    assert report.provider_status_indicator_present is True
    assert report.provider_label_present is True
    assert report.calls_live_provider is False
    assert report.wires_agent_decision_points is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.creates_runtime_tasks is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False
    assert blockers == []


def test_v5_44_6_ui_provider_status_and_toggle_signoff() -> None:
    _app()

    original_check = crankshaft_ui.check_ollama_model_available
    stub = ProviderCheckStub(_connected_check)
    crankshaft_ui.check_ollama_model_available = stub

    try:
        window = build_crankshaft_main_window()

        assert stub.calls == 1
        assert window.ollama_config.enabled is False

        provider_label = window.findChild(QLabel, "crankshaft_status_provider_label")
        toggle_action = window.findChild(QAction, "crankshaft_toggle_live_provider_action")

        assert provider_label is not None
        assert provider_label.text() == "Ollama: connected"
        assert toggle_action is not None
        assert toggle_action.text() == "Enable Live Provider"

        window.handle_refresh_requested()
        assert stub.calls == 2
        assert "provider status" in window.status_bar.last_action.lower()

        window.handle_refresh_requested(check_provider_status=False)
        assert stub.calls == 2
        assert "provider status" not in window.status_bar.last_action.lower()

        window.handle_toggle_live_provider_requested()
        assert window.ollama_config.enabled is True
        assert window.toggle_live_provider_action.text() == "Disable Live Provider"
        assert window.status_bar.provider_status == CRANKSHAFT_PROVIDER_STATUS_CONNECTED
        assert window.status_bar.provider_enabled is True

        window.handle_toggle_live_provider_requested()
        assert window.ollama_config.enabled is False
        assert window.toggle_live_provider_action.text() == "Enable Live Provider"

        report = inspect_crankshaft_ui_shell(window)
        blockers = validate_crankshaft_ui_shell_report(report)

        assert report.provider_status_indicator_present is True
        assert report.live_provider_toggle_present is True
        assert report.provider_status_check_on_refresh is True
        assert report.provider_check_does_not_run_on_step is True
        assert report.calls_live_provider is False
        assert report.mutates_runtime_topology is False
        assert report.mutates_objective_tree_structure is False
        assert report.creates_runtime_tasks is False
        assert report.routes_or_controls_judgment is False
        assert report.organic_growth_enabled is False
        assert blockers == []
    finally:
        crankshaft_ui.check_ollama_model_available = original_check


def test_v5_44_6_ui_offline_status_blocks_enable_but_does_not_crash() -> None:
    _app()

    original_check = crankshaft_ui.check_ollama_model_available
    stub = ProviderCheckStub(_offline_check)
    crankshaft_ui.check_ollama_model_available = stub

    try:
        window = build_crankshaft_main_window()

        assert window.status_bar.provider_status == CRANKSHAFT_PROVIDER_STATUS_OFFLINE
        assert window.ollama_config.enabled is False

        window.handle_toggle_live_provider_requested()

        assert window.ollama_config.enabled is True
        assert window.status_bar.provider_status == CRANKSHAFT_PROVIDER_STATUS_OFFLINE
        assert window.status_bar.provider_enabled is True
        assert window.status_bar.system_status == "blocked"
        assert "not ready" in window.status_bar.last_action.lower()
    finally:
        crankshaft_ui.check_ollama_model_available = original_check


def test_v5_44_6_live_probe_test_remains_opt_in() -> None:
    assert os.environ.get("CRANKSHAFT_RUN_OLLAMA_LIVE_TESTS") in {None, "", "0"}


def run_all_tests() -> None:
    test_v5_44_6_config_defaults_and_model_check_are_safe()
    test_v5_44_6_provider_bridge_disabled_default_returns_disabled()
    test_v5_44_6_provider_bridge_success_path_uses_envelope()
    test_v5_44_6_provider_bridge_safe_failure_paths_are_clean()
    test_v5_44_6_status_bar_provider_indicator_signs_off()
    test_v5_44_6_ui_provider_status_and_toggle_signoff()
    test_v5_44_6_ui_offline_status_blocks_enable_but_does_not_crash()
    test_v5_44_6_live_probe_test_remains_opt_in()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_44_6_smoke_integration_and_signoff_tests")