from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication

from crankshaft_ui import build_crankshaft_main_window
from crankshaft_ui_run_controls import (
    CrankshaftRunControlsBar,
    validate_crankshaft_run_controls_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.43.5
# PLAY SEMANTICS TESTS
# ============================================================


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


def test_v5_43_5_run_controls_reports_play_as_repeated_step_timer() -> None:
    _app()

    controls = CrankshaftRunControlsBar()
    report = controls.inspect_controls()
    blockers = validate_crankshaft_run_controls_report(report)

    assert report.built is True
    assert report.play_timer_available is True
    assert report.emits_step_signal is True
    assert report.play_is_repeated_step_timer is True
    assert report.metadata["v5_43_slice"] == "V5.43.5"
    assert report.metadata["play_semantics"] == (
        "play_timer_emits_repeated_step_requests"
    )
    assert blockers == []


def test_v5_43_5_start_play_starts_timer_and_disables_manual_step() -> None:
    _app()

    controls = CrankshaftRunControlsBar(interval_ms=50)

    controls.start_play()

    assert controls.is_playing() is True
    assert controls.play_timer.isActive() is True
    assert controls.play_button.isEnabled() is False
    assert controls.pause_button.isEnabled() is True
    assert controls.step_button.isEnabled() is False
    assert controls.clock_label.text() == "State: playing"

    controls.stop_play_without_signal()


def test_v5_43_5_pause_play_stops_timer_only_through_pause_state() -> None:
    _app()

    controls = CrankshaftRunControlsBar(interval_ms=50)

    controls.start_play()
    controls.pause_play()

    assert controls.is_playing() is False
    assert controls.play_timer.isActive() is False
    assert controls.play_button.isEnabled() is True
    assert controls.pause_button.isEnabled() is False
    assert controls.step_button.isEnabled() is True
    assert controls.clock_label.text() == "State: paused"


def test_v5_43_5_runtime_stop_can_preserve_paused_terminal_state() -> None:
    _app()

    controls = CrankshaftRunControlsBar(interval_ms=50)

    controls.start_play()
    controls.stop_play_for_runtime_stop("paused")

    assert controls.is_playing() is False
    assert controls.play_timer.isActive() is False
    assert controls.play_button.isEnabled() is True
    assert controls.pause_button.isEnabled() is False
    assert controls.step_button.isEnabled() is True
    assert controls.clock_label.text() == "State: paused"


def test_v5_43_5_runtime_stop_can_preserve_blocked_terminal_state() -> None:
    _app()

    controls = CrankshaftRunControlsBar(interval_ms=50)

    controls.start_play()
    controls.stop_play_for_runtime_stop("blocked")

    assert controls.is_playing() is False
    assert controls.play_timer.isActive() is False
    assert controls.play_button.isEnabled() is True
    assert controls.pause_button.isEnabled() is False
    assert controls.step_button.isEnabled() is True
    assert controls.clock_label.text() == "State: blocked"


def test_v5_43_5_play_button_status_text_uses_started_language() -> None:
    _app()

    window = build_crankshaft_main_window()

    window.top_bar.start_play()

    assert window.top_bar.is_playing() is True
    assert window.top_bar.clock_label.text() == "State: playing"
    assert window.status_bar.system_status == "running"
    assert "Play started" in window.status_bar.last_action
    assert "repeated Step requests" in window.status_bar.last_action

    window.top_bar.stop_play_without_signal()


def test_v5_43_5_pause_button_status_text_stops_repeated_step_timer() -> None:
    _app()

    window = build_crankshaft_main_window()

    window.top_bar.start_play()
    window.top_bar.pause_play()

    assert window.top_bar.is_playing() is False
    assert window.top_bar.clock_label.text() == "State: paused"
    assert window.status_bar.system_status == "paused"
    assert "Paused by operator" in window.status_bar.last_action
    assert "repeated Step signals stopped" in window.status_bar.last_action


def test_v5_43_5_play_semantics_preserve_boundaries() -> None:
    _app()

    controls = CrankshaftRunControlsBar()
    report = controls.inspect_controls()

    assert report.calls_runtime_bridge_directly is False
    assert report.calls_live_provider is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.creates_runtime_tasks is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False


def run_all_tests() -> None:
    test_v5_43_5_run_controls_reports_play_as_repeated_step_timer()
    test_v5_43_5_start_play_starts_timer_and_disables_manual_step()
    test_v5_43_5_pause_play_stops_timer_only_through_pause_state()
    test_v5_43_5_runtime_stop_can_preserve_paused_terminal_state()
    test_v5_43_5_runtime_stop_can_preserve_blocked_terminal_state()
    test_v5_43_5_play_button_status_text_uses_started_language()
    test_v5_43_5_pause_button_status_text_stops_repeated_step_timer()
    test_v5_43_5_play_semantics_preserve_boundaries()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_43_5_play_semantics_tests")