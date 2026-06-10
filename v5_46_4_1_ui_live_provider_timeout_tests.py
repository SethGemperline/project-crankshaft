from __future__ import annotations

import sys

from PyQt6.QtWidgets import QApplication

from crankshaft_ui import (
    CRANKSHAFT_UI_LIVE_PROVIDER_TIMEOUT_SECONDS,
    CrankshaftMainWindow,
)


# ============================================================
# PROJECT CRANKSHAFT V5.46.4.1
# UI LIVE PROVIDER TIMEOUT ALIGNMENT TESTS
# ============================================================


_APP: QApplication | None = None


def _app() -> QApplication:
    global _APP

    app = QApplication.instance()

    if app is None:
        app = QApplication(sys.argv)

    _APP = app
    return app


def test_v5_46_4_1_live_provider_runtime_config_uses_60_second_timeout() -> None:
    _app()

    window = CrankshaftMainWindow()

    runtime_config = window._live_provider_runtime_config()

    assert runtime_config.timeout_seconds == CRANKSHAFT_UI_LIVE_PROVIDER_TIMEOUT_SECONDS
    assert runtime_config.enabled == window.ollama_config.enabled


def test_v5_46_4_1_enabling_live_provider_sets_60_second_runtime_timeout() -> None:
    _app()

    window = CrankshaftMainWindow()

    assert window.ollama_config.enabled is False

    window.handle_toggle_live_provider_requested()

    assert window.ollama_config.enabled is True
    assert window.ollama_config.timeout_seconds == CRANKSHAFT_UI_LIVE_PROVIDER_TIMEOUT_SECONDS
    assert window.top_bar.live_provider_mode_enabled is True


def test_v5_46_4_1_provider_status_check_stays_short() -> None:
    _app()

    window = CrankshaftMainWindow()

    window.handle_toggle_live_provider_requested()

    status_config = window._provider_status_check_config()

    assert status_config.timeout_seconds <= 2.0
    assert status_config.enabled is True
    assert window.ollama_config.timeout_seconds == CRANKSHAFT_UI_LIVE_PROVIDER_TIMEOUT_SECONDS


def run_all_tests() -> None:
    test_v5_46_4_1_live_provider_runtime_config_uses_60_second_timeout()
    test_v5_46_4_1_enabling_live_provider_sets_60_second_runtime_timeout()
    test_v5_46_4_1_provider_status_check_stays_short()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_46_4_1_ui_live_provider_timeout_tests")