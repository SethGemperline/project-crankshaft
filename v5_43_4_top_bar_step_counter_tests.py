from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication, QLabel

from crankshaft_ui_run_controls import (
    CrankshaftRunControlsBar,
    validate_crankshaft_run_controls_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.43.4
# TOP BAR STEP COUNTER TESTS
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


def test_v5_43_4_run_controls_has_step_count_label() -> None:
    _app()

    controls = CrankshaftRunControlsBar()
    step_count_label = controls.findChild(QLabel, "crankshaft_step_count_label")

    assert step_count_label is not None
    assert step_count_label.text() == "Steps: 0"


def test_v5_43_4_set_step_count_updates_visible_label() -> None:
    _app()

    controls = CrankshaftRunControlsBar()

    controls.set_step_count(7)

    assert controls.step_count == 7
    assert controls.step_count_label.text() == "Steps: 7"


def test_v5_43_4_set_step_count_never_goes_negative() -> None:
    _app()

    controls = CrankshaftRunControlsBar()

    controls.set_step_count(-12)

    assert controls.step_count == 0
    assert controls.step_count_label.text() == "Steps: 0"


def test_v5_43_4_increment_step_count_updates_visible_label() -> None:
    _app()

    controls = CrankshaftRunControlsBar()

    controls.increment_step_count()
    controls.increment_step_count()

    assert controls.step_count == 2
    assert controls.step_count_label.text() == "Steps: 2"


def test_v5_43_4_inspect_controls_reports_step_counter() -> None:
    _app()

    controls = CrankshaftRunControlsBar()
    controls.set_step_count(5)

    report = controls.inspect_controls()
    blockers = validate_crankshaft_run_controls_report(report)

    assert report.built is True
    assert report.step_count_present is True
    assert report.current_step_count == 5
    assert report.shows_step_counter is True
    assert report.metadata["v5_43_slice"] in {"V5.43.4", "V5.43.5"}
    assert report.metadata["visible_step_count_label"] == "Steps: 5"
    assert blockers == []


def test_v5_43_4_step_counter_preserves_boundaries() -> None:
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
    test_v5_43_4_run_controls_has_step_count_label()
    test_v5_43_4_set_step_count_updates_visible_label()
    test_v5_43_4_set_step_count_never_goes_negative()
    test_v5_43_4_increment_step_count_updates_visible_label()
    test_v5_43_4_inspect_controls_reports_step_counter()
    test_v5_43_4_step_counter_preserves_boundaries()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_43_4_top_bar_step_counter_tests")