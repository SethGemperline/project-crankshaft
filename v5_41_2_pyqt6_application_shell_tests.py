from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication, QFrame, QPushButton, QStatusBar

from crankshaft_ui import (
    CRANKSHAFT_UI_VERSION,
    CRANKSHAFT_UI_WINDOW_TITLE,
    build_crankshaft_main_window,
    inspect_crankshaft_ui_shell,
    validate_crankshaft_ui_shell_report,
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


def test_v5_41_2_pyqt6_shell_builds():
    _app()
    window = build_crankshaft_main_window()
    report = inspect_crankshaft_ui_shell(window)
    blockers = validate_crankshaft_ui_shell_report(report)

    assert report.version == CRANKSHAFT_UI_VERSION
    assert report.built is True
    assert report.window_title == CRANKSHAFT_UI_WINDOW_TITLE
    assert blockers == []


def test_v5_41_2_three_region_layout_exists():
    _app()
    window = build_crankshaft_main_window()

    assert window.findChild(QFrame, "crankshaft_top_bar") is not None
    assert window.findChild(QFrame, "crankshaft_map_panel") is not None
    assert window.findChild(QFrame, "crankshaft_diagnostic_panel") is not None
    assert window.findChild(QStatusBar, "crankshaft_bottom_status_bar") is not None


def test_v5_41_2_run_control_placeholders_exist_but_are_disabled():
    _app()
    window = build_crankshaft_main_window()

    play_button = window.findChild(QPushButton, "crankshaft_play_button")
    pause_button = window.findChild(QPushButton, "crankshaft_pause_button")
    step_button = window.findChild(QPushButton, "crankshaft_step_button")
    refresh_button = window.findChild(QPushButton, "crankshaft_refresh_button")

    assert play_button is not None
    assert pause_button is not None
    assert step_button is not None
    assert refresh_button is not None

    assert play_button.isEnabled() is False
    assert pause_button.isEnabled() is False
    assert step_button.isEnabled() is False
    assert refresh_button.isEnabled() is False


def test_v5_41_2_shell_is_placeholder_only():
    _app()
    window = build_crankshaft_main_window()
    report = inspect_crankshaft_ui_shell(window)

    assert report.placeholder_only is True
    assert report.pyqt6_shell_created is True

    assert report.runtime_bridge_connected is False
    assert report.objective_tree_data_connected is False
    assert report.diagnostic_data_connected is False
    assert report.run_controls_connected is False


def test_v5_41_2_shell_preserves_boundaries():
    _app()
    window = build_crankshaft_main_window()
    report = inspect_crankshaft_ui_shell(window)

    assert report.calls_live_provider is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.creates_runtime_tasks is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False


def test_v5_41_2_shell_points_to_map_panel_next():
    _app()
    window = build_crankshaft_main_window()
    report = inspect_crankshaft_ui_shell(window)

    assert report.metadata["v5_41_slice"] == "V5.41.2"
    assert report.metadata["next_milestone"] == (
        "V5.41.3 Objective Agent Map Panel"
    )
    assert report.metadata["manual_verification_required"] is True


def run_all_tests():
    tests = [
        test_v5_41_2_pyqt6_shell_builds,
        test_v5_41_2_three_region_layout_exists,
        test_v5_41_2_run_control_placeholders_exist_but_are_disabled,
        test_v5_41_2_shell_is_placeholder_only,
        test_v5_41_2_shell_preserves_boundaries,
        test_v5_41_2_shell_points_to_map_panel_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.41.2 PyQt6 application shell")


if __name__ == "__main__":
    run_all_tests()