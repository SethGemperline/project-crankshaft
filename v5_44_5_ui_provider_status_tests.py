from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import QApplication, QLabel

import crankshaft_ui
from crankshaft_ollama_config import (
    CRANKSHAFT_OLLAMA_STATUS_CONNECTED,
    CRANKSHAFT_OLLAMA_STATUS_OFFLINE,
    CrankshaftOllamaCheckResult,
    make_default_ollama_config,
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
    CRANKSHAFT_STATUS_READY,
    CrankshaftStatusBar,
    validate_crankshaft_status_bar_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.44.5
# UI PROVIDER STATUS TESTS
# ============================================================
#
# Boundary:
# - UI status/check surface only.
# - No provider generation call.
# - No agent decision wiring.
# - No runtime step mutation introduced by provider status.
# - Provider status check occurs on startup and operator Refresh.
# - Step redraw does not run provider status check.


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


def test_v5_44_5_status_bar_has_provider_indicator() -> None:
    _app()

    status_bar = CrankshaftStatusBar()
    provider_label = status_bar.findChild(QLabel, "crankshaft_status_provider_label")

    assert provider_label is not None
    assert provider_label.text() == "Ollama: unknown"

    status_bar.show_ollama_connected(enabled=True, detail="connected detail")

    assert status_bar.provider_status == CRANKSHAFT_PROVIDER_STATUS_CONNECTED
    assert status_bar.provider_enabled is True
    assert status_bar.provider_label.text() == "Ollama: connected enabled"
    assert status_bar.provider_label.toolTip() == "connected detail"

    report = status_bar.inspect_status_bar()
    blockers = validate_crankshaft_status_bar_report(report)

    assert report.provider_status_indicator_present is True
    assert report.provider_label_present is True
    assert report.provider_status == CRANKSHAFT_PROVIDER_STATUS_CONNECTED
    assert report.provider_enabled is True
    assert report.calls_live_provider is False
    assert report.wires_agent_decision_points is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.creates_runtime_tasks is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False
    assert blockers == []


def test_v5_44_5_window_startup_checks_provider_status_without_enabling_live_provider() -> None:
    _app()

    original_check = crankshaft_ui.check_ollama_model_available
    stub = ProviderCheckStub(_connected_check)
    crankshaft_ui.check_ollama_model_available = stub

    try:
        window = build_crankshaft_main_window()

        assert stub.calls == 1
        assert window.ollama_config.enabled is False
        assert window.latest_ollama_check_result.connected is True

        provider_label = window.findChild(QLabel, "crankshaft_status_provider_label")
        toggle_action = window.findChild(QAction, "crankshaft_toggle_live_provider_action")

        assert provider_label is not None
        assert provider_label.text() == "Ollama: connected"
        assert toggle_action is not None
        assert toggle_action.text() == "Enable Live Provider"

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


def test_v5_44_5_refresh_checks_provider_status() -> None:
    _app()

    original_check = crankshaft_ui.check_ollama_model_available
    stub = ProviderCheckStub(_connected_check)
    crankshaft_ui.check_ollama_model_available = stub

    try:
        window = build_crankshaft_main_window()
        assert stub.calls == 1

        window.handle_refresh_requested()

        assert stub.calls == 2
        assert window.status_bar.provider_status == CRANKSHAFT_PROVIDER_STATUS_CONNECTED
        assert window.status_bar.system_status == CRANKSHAFT_STATUS_READY
        assert "provider status" in window.status_bar.last_action.lower()
    finally:
        crankshaft_ui.check_ollama_model_available = original_check


def test_v5_44_5_step_refresh_can_skip_provider_status_check() -> None:
    _app()

    original_check = crankshaft_ui.check_ollama_model_available
    stub = ProviderCheckStub(_connected_check)
    crankshaft_ui.check_ollama_model_available = stub

    try:
        window = build_crankshaft_main_window()
        assert stub.calls == 1

        # This is the redraw mode used by Step. It must not run the provider check.
        window.handle_refresh_requested(check_provider_status=False)

        assert stub.calls == 1
        assert "provider status" not in window.status_bar.last_action.lower()
    finally:
        crankshaft_ui.check_ollama_model_available = original_check


def test_v5_44_5_toggle_enable_disable_live_provider_updates_status_and_menu_text() -> None:
    _app()

    original_check = crankshaft_ui.check_ollama_model_available
    stub = ProviderCheckStub(_connected_check)
    crankshaft_ui.check_ollama_model_available = stub

    try:
        window = build_crankshaft_main_window()

        assert window.ollama_config.enabled is False
        assert window.toggle_live_provider_action.text() == "Enable Live Provider"

        window.handle_toggle_live_provider_requested()

        assert window.ollama_config.enabled is True
        assert window.toggle_live_provider_action.text() == "Disable Live Provider"
        assert window.status_bar.provider_status == CRANKSHAFT_PROVIDER_STATUS_CONNECTED
        assert window.status_bar.provider_enabled is True
        assert "live provider enabled" in window.status_bar.last_action.lower()

        window.handle_toggle_live_provider_requested()

        assert window.ollama_config.enabled is False
        assert window.toggle_live_provider_action.text() == "Enable Live Provider"
        assert window.status_bar.provider_enabled is False
        assert "live provider disabled" in window.status_bar.last_action.lower()
    finally:
        crankshaft_ui.check_ollama_model_available = original_check


def test_v5_44_5_toggle_enable_reports_blocked_when_ollama_offline() -> None:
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
        assert window.toggle_live_provider_action.text() == "Disable Live Provider"
        assert window.status_bar.provider_status == CRANKSHAFT_PROVIDER_STATUS_OFFLINE
        assert window.status_bar.provider_enabled is True
        assert window.status_bar.system_status == "blocked"
        assert "not ready" in window.status_bar.last_action.lower()
    finally:
        crankshaft_ui.check_ollama_model_available = original_check


def test_v5_44_5_status_bar_disabled_provider_state_is_available() -> None:
    _app()

    status_bar = CrankshaftStatusBar()
    status_bar.show_ollama_disabled(detail="disabled detail")

    assert status_bar.provider_status == CRANKSHAFT_PROVIDER_STATUS_DISABLED
    assert status_bar.provider_enabled is False
    assert status_bar.provider_label.text() == "Ollama: disabled"
    assert status_bar.provider_label.toolTip() == "disabled detail"

    report = status_bar.inspect_status_bar()
    assert validate_crankshaft_status_bar_report(report) == []


def run_all_tests() -> None:
    test_v5_44_5_status_bar_has_provider_indicator()
    test_v5_44_5_window_startup_checks_provider_status_without_enabling_live_provider()
    test_v5_44_5_refresh_checks_provider_status()
    test_v5_44_5_step_refresh_can_skip_provider_status_check()
    test_v5_44_5_toggle_enable_disable_live_provider_updates_status_and_menu_text()
    test_v5_44_5_toggle_enable_reports_blocked_when_ollama_offline()
    test_v5_44_5_status_bar_disabled_provider_state_is_available()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_44_5_ui_provider_status_tests")