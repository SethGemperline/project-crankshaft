from __future__ import annotations

import sys

from PyQt6.QtWidgets import QApplication

from crankshaft_ui import CrankshaftMainWindow
from crankshaft_ui_run_controls import (
    CRANKSHAFT_LIVE_PROVIDER_PLAY_INTERVAL_MS,
    CRANKSHAFT_PLAY_INTERVAL_MS,
    CrankshaftRunControlsBar,
    validate_crankshaft_run_controls_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.46.2
# PLAY TIMER LIVE MODE TESTS
# ============================================================


_APP: QApplication | None = None


def _app() -> QApplication:
    global _APP

    app = QApplication.instance()

    if app is None:
        app = QApplication(sys.argv)

    _APP = app
    return app


def test_v5_46_2_run_controls_default_to_stub_interval() -> None:
    _app()

    controls = CrankshaftRunControlsBar()

    assert controls.live_provider_mode_enabled is False
    assert controls.interval_ms == CRANKSHAFT_PLAY_INTERVAL_MS
    assert controls.play_timer.interval() == CRANKSHAFT_PLAY_INTERVAL_MS

    report = controls.inspect_controls()

    assert report.live_provider_mode_enabled is False
    assert report.interval_ms == CRANKSHAFT_PLAY_INTERVAL_MS
    assert report.live_provider_interval_ms == CRANKSHAFT_LIVE_PROVIDER_PLAY_INTERVAL_MS
    assert report.adaptive_live_provider_interval_enabled is True
    assert validate_crankshaft_run_controls_report(report) == []


def test_v5_46_2_run_controls_switch_to_live_interval() -> None:
    _app()

    controls = CrankshaftRunControlsBar()

    controls.set_live_provider_mode(True)

    assert controls.live_provider_mode_enabled is True
    assert controls.interval_ms == CRANKSHAFT_LIVE_PROVIDER_PLAY_INTERVAL_MS
    assert controls.play_timer.interval() == CRANKSHAFT_LIVE_PROVIDER_PLAY_INTERVAL_MS

    controls.set_live_provider_mode(False)

    assert controls.live_provider_mode_enabled is False
    assert controls.interval_ms == CRANKSHAFT_PLAY_INTERVAL_MS
    assert controls.play_timer.interval() == CRANKSHAFT_PLAY_INTERVAL_MS


def test_v5_46_2_ui_toggle_updates_play_timer_interval() -> None:
    _app()

    window = CrankshaftMainWindow()

    assert window.ollama_config.enabled is False
    assert window.top_bar.live_provider_mode_enabled is False
    assert window.top_bar.play_timer.interval() == CRANKSHAFT_PLAY_INTERVAL_MS

    window.handle_toggle_live_provider_requested()

    assert window.ollama_config.enabled is True
    assert window.top_bar.live_provider_mode_enabled is True
    assert window.top_bar.play_timer.interval() == CRANKSHAFT_LIVE_PROVIDER_PLAY_INTERVAL_MS

    window.handle_toggle_live_provider_requested()

    assert window.ollama_config.enabled is False
    assert window.top_bar.live_provider_mode_enabled is False
    assert window.top_bar.play_timer.interval() == CRANKSHAFT_PLAY_INTERVAL_MS


def run_all_tests() -> None:
    test_v5_46_2_run_controls_default_to_stub_interval()
    test_v5_46_2_run_controls_switch_to_live_interval()
    test_v5_46_2_ui_toggle_updates_play_timer_interval()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_46_2_play_timer_live_mode_tests")