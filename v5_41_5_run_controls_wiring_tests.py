from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication

from crankshaft_ui import build_crankshaft_main_window
from crankshaft_ui_run_controls import (
    CRANKSHAFT_UI_RUN_CONTROLS_VERSION,
    CrankshaftRunControlsBar,
    validate_crankshaft_run_controls_report,
)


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


def test_v5_41_5_run_controls_bar_builds():
    _app()

    controls = CrankshaftRunControlsBar()
    report = controls.inspect_controls()
    blockers = validate_crankshaft_run_controls_report(report)

    assert report.version == CRANKSHAFT_UI_RUN_CONTROLS_VERSION
    assert report.built is True
    assert blockers == []

    assert report.play_button_present is True
    assert report.pause_button_present is True
    assert report.step_button_present is True
    assert report.refresh_button_present is True
    assert report.runtime_clock_present is True
    assert report.agent_count_present is True


def test_v5_41_5_run_controls_emit_step_and_refresh():
    _app()

    controls = CrankshaftRunControlsBar()
    emitted = {
        "step": 0,
        "refresh": 0,
    }

    controls.step_requested.connect(lambda: emitted.__setitem__("step", emitted["step"] + 1))
    controls.refresh_requested.connect(lambda: emitted.__setitem__("refresh", emitted["refresh"] + 1))

    controls.step_button.click()
    controls.refresh_button.click()

    assert emitted["step"] == 1
    assert emitted["refresh"] == 1


def test_v5_41_5_main_window_has_runtime_controls():
    _app()

    window = build_crankshaft_main_window()
    controls = window.findChild(CrankshaftRunControlsBar, "crankshaft_top_bar")

    assert controls is not None

    report = controls.inspect_controls()

    assert report.built is True
    assert report.buttons_enabled is True
    assert report.calls_runtime_bridge_directly is False


def test_v5_41_5_step_button_runs_runtime_bridge_once():
    _app()

    window = build_crankshaft_main_window()
    controls = window.findChild(CrankshaftRunControlsBar, "crankshaft_top_bar")

    assert window.latest_bridge_result is None

    controls.step_button.click()

    assert window.latest_bridge_result is not None
    assert window.latest_bridge_result.ran is True
    assert window.latest_bridge_result.selected_step_type == "route_child_question"
    assert window.latest_bridge_result.last_result_ref == "child_question_route_execution_result"


def test_v5_41_5_refresh_button_redraws_without_running_step():
    _app()

    window = build_crankshaft_main_window()
    controls = window.findChild(CrankshaftRunControlsBar, "crankshaft_top_bar")

    assert window.latest_bridge_result is None

    controls.refresh_button.click()

    assert window.latest_bridge_result is None


def test_v5_41_5_play_and_pause_timer_controls_work():
    _app()

    controls = CrankshaftRunControlsBar(interval_ms=250)

    assert controls.play_timer.isActive() is False

    controls.play_button.click()

    assert controls.play_timer.isActive() is True
    assert controls.play_button.isEnabled() is False
    assert controls.pause_button.isEnabled() is True

    controls.pause_button.click()

    assert controls.play_timer.isActive() is False
    assert controls.play_button.isEnabled() is True
    assert controls.pause_button.isEnabled() is False


def test_v5_41_5_run_controls_preserve_boundaries():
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


def test_v5_41_5_run_controls_point_to_status_bar_next():
    _app()

    controls = CrankshaftRunControlsBar()
    report = controls.inspect_controls()

    assert report.metadata["v5_41_slice"] == "V5.41.5"
    assert report.metadata["next_milestone"] == "V5.41.6 Status Bar and Polish"


def run_all_tests():
    tests = [
        test_v5_41_5_run_controls_bar_builds,
        test_v5_41_5_run_controls_emit_step_and_refresh,
        test_v5_41_5_main_window_has_runtime_controls,
        test_v5_41_5_step_button_runs_runtime_bridge_once,
        test_v5_41_5_refresh_button_redraws_without_running_step,
        test_v5_41_5_play_and_pause_timer_controls_work,
        test_v5_41_5_run_controls_preserve_boundaries,
        test_v5_41_5_run_controls_point_to_status_bar_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.41.5 Run Controls Wiring")


if __name__ == "__main__":
    run_all_tests()