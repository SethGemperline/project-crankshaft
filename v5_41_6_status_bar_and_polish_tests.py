from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication

from crankshaft_ui import CRANKSHAFT_UI_WINDOW_TITLE, build_crankshaft_main_window
from crankshaft_ui_run_controls import CrankshaftRunControlsBar
from crankshaft_ui_status_bar import (
    CRANKSHAFT_STATUS_BLOCKED,
    CRANKSHAFT_STATUS_PAUSED,
    CRANKSHAFT_STATUS_READY,
    CRANKSHAFT_STATUS_RUNNING,
    CRANKSHAFT_UI_STATUS_BAR_VERSION,
    CrankshaftStatusBar,
    validate_crankshaft_status_bar_report,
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


def test_v5_41_6_status_bar_builds():
    _app()

    status_bar = CrankshaftStatusBar()
    report = status_bar.inspect_status_bar()
    blockers = validate_crankshaft_status_bar_report(report)

    assert report.version == CRANKSHAFT_UI_STATUS_BAR_VERSION
    assert report.built is True
    assert blockers == []

    assert report.system_label_present is True
    assert report.action_label_present is True
    assert report.timestamp_label_present is True


def test_v5_41_6_status_bar_updates_ready_running_paused_blocked():
    _app()

    status_bar = CrankshaftStatusBar()

    status_bar.show_ready("Ready action")
    assert status_bar.system_status == CRANKSHAFT_STATUS_READY
    assert status_bar.last_action == "Ready action"

    status_bar.show_running("Running action")
    assert status_bar.system_status == CRANKSHAFT_STATUS_RUNNING
    assert status_bar.last_action == "Running action"

    status_bar.show_paused("Paused action")
    assert status_bar.system_status == CRANKSHAFT_STATUS_PAUSED
    assert status_bar.last_action == "Paused action"

    status_bar.show_blocked("Blocked action")
    assert status_bar.system_status == CRANKSHAFT_STATUS_BLOCKED
    assert status_bar.last_action == "Blocked action"


def test_v5_41_6_main_window_uses_status_bar():
    _app()

    window = build_crankshaft_main_window()
    status_bar = window.findChild(CrankshaftStatusBar, "crankshaft_bottom_status_bar")

    assert status_bar is not None
    assert window.windowTitle() == CRANKSHAFT_UI_WINDOW_TITLE
    assert "V5.41.6" in window.windowTitle()

    report = status_bar.inspect_status_bar()

    assert report.built is True
    assert report.system_status == CRANKSHAFT_STATUS_READY
    assert "ready for Step" in report.last_action


def test_v5_41_6_status_bar_receives_refresh_action():
    _app()

    window = build_crankshaft_main_window()
    status_bar = window.findChild(CrankshaftStatusBar, "crankshaft_bottom_status_bar")
    controls = window.findChild(CrankshaftRunControlsBar, "crankshaft_top_bar")

    controls.refresh_button.click()

    assert status_bar.system_status == CRANKSHAFT_STATUS_READY
    assert "Refresh complete" in status_bar.last_action, status_bar.last_action


def test_v5_41_6_status_bar_receives_step_action():
    _app()

    window = build_crankshaft_main_window()
    status_bar = window.findChild(CrankshaftStatusBar, "crankshaft_bottom_status_bar")
    controls = window.findChild(CrankshaftRunControlsBar, "crankshaft_top_bar")

    controls.step_button.click()

    assert status_bar.system_status in {
        CRANKSHAFT_STATUS_READY,
        CRANKSHAFT_STATUS_BLOCKED,
    }
    assert "Step" in status_bar.last_action


def test_v5_41_6_status_bar_receives_play_pause_actions():
    _app()

    window = build_crankshaft_main_window()
    status_bar = window.findChild(CrankshaftStatusBar, "crankshaft_bottom_status_bar")
    controls = window.findChild(CrankshaftRunControlsBar, "crankshaft_top_bar")

    controls.play_button.click()

    assert status_bar.system_status == CRANKSHAFT_STATUS_RUNNING
    assert "Play started" in status_bar.last_action

    controls.pause_button.click()

    assert status_bar.system_status == CRANKSHAFT_STATUS_PAUSED
    assert "Paused by operator" in status_bar.last_action


def test_v5_41_6_status_bar_preserves_boundaries():
    _app()

    status_bar = CrankshaftStatusBar()
    report = status_bar.inspect_status_bar()

    assert report.status_surface_only is True
    assert report.runtime_bridge_connected_directly is False
    assert report.calls_live_provider is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.creates_runtime_tasks is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False


def test_v5_41_6_status_bar_points_to_smoke_integration_next():
    _app()

    status_bar = CrankshaftStatusBar()
    report = status_bar.inspect_status_bar()

    assert report.metadata["v5_41_slice"] == "V5.41.6"
    assert report.metadata["next_milestone"] == "V5.41.7 Smoke Integration"


def run_all_tests():
    tests = [
        test_v5_41_6_status_bar_builds,
        test_v5_41_6_status_bar_updates_ready_running_paused_blocked,
        test_v5_41_6_main_window_uses_status_bar,
        test_v5_41_6_status_bar_receives_refresh_action,
        test_v5_41_6_status_bar_receives_step_action,
        test_v5_41_6_status_bar_receives_play_pause_actions,
        test_v5_41_6_status_bar_preserves_boundaries,
        test_v5_41_6_status_bar_points_to_smoke_integration_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.41.6 Status Bar and Polish")


if __name__ == "__main__":
    run_all_tests()