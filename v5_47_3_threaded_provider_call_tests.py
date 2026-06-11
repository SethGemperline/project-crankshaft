from __future__ import annotations

import os
import sys

from PyQt6.QtCore import QCoreApplication, QEventLoop, QTimer
from PyQt6.QtWidgets import QApplication

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from crankshaft_runtime_bridge import CrankshaftRuntimeBridgeResult
from crankshaft_ui import CrankshaftLiveStepWorker, CrankshaftMainWindow
from crankshaft_ui_run_controls import CrankshaftRunControlsBar


# ============================================================
# PROJECT CRANKSHAFT V5.47.3
# THREADED PROVIDER CALL TESTS
# ============================================================


_APP: QApplication | None = None


def _app() -> QApplication:
    global _APP

    app = QApplication.instance()

    if app is None:
        app = QApplication(sys.argv)

    _APP = app
    return app


def test_v5_47_3_run_controls_show_live_call_running_state() -> None:
    _app()

    controls = CrankshaftRunControlsBar()

    controls.set_live_call_running(True)

    assert controls.play_button.isEnabled() is False
    assert controls.pause_button.isEnabled() is False
    assert controls.step_button.isEnabled() is False
    assert controls.refresh_button.isEnabled() is False
    assert controls.clock_label.text() == "State: live call running"

    controls.set_live_call_running(False)

    assert controls.play_button.isEnabled() is True
    assert controls.step_button.isEnabled() is True
    assert controls.refresh_button.isEnabled() is True
    assert controls.clock_label.text() == "State: ready"


def test_v5_47_3_worker_emits_bridge_result() -> None:
    _app()

    expected = CrankshaftRuntimeBridgeResult(
        version="test",
        ran=True,
        bridge_id="test_bridge",
        bridge_kind="crankshaft_runtime_bridge",
        status="crankshaft_runtime_bridge_ready",
    )

    worker = CrankshaftLiveStepWorker(
        run_callable=lambda **kwargs: expected,
        run_kwargs={"tree": object()},
    )

    received: list[object] = []

    worker.finished.connect(received.append)
    worker.run()

    assert received == [expected]


def test_v5_47_3_worker_emits_failure_message() -> None:
    _app()

    def _raise_error(**kwargs):
        raise RuntimeError("mock live failure")

    worker = CrankshaftLiveStepWorker(
        run_callable=_raise_error,
        run_kwargs={"tree": object()},
    )

    received: list[str] = []

    worker.failed.connect(received.append)
    worker.run()

    assert received == ["mock live failure"]


def test_v5_47_3_window_live_running_indicator_starts_and_stops() -> None:
    _app()

    window = CrankshaftMainWindow()

    window._set_live_call_running(True)

    assert window.live_call_running is True
    assert window.live_waiting_timer.isActive() is True
    assert window.top_bar.step_button.isEnabled() is False
    assert "Waiting for qwen3" in window.status_bar.last_action

    window._update_live_waiting_indicator()

    assert "Waiting for qwen3" in window.status_bar.last_action

    window._set_live_call_running(False)

    assert window.live_call_running is False
    assert window.live_waiting_timer.isActive() is False
    assert window.top_bar.step_button.isEnabled() is True


def test_v5_47_3_live_mode_step_uses_worker_path() -> None:
    _app()

    window = CrankshaftMainWindow()
    window.ollama_config = window._live_provider_runtime_config()
    window.ollama_config = window.ollama_config.__class__(
        **{
            **window.ollama_config.to_dict(),
            "enabled": True,
        }
    )

    started: list[bool] = []

    def _fake_start_worker() -> None:
        started.append(True)

    window._start_live_step_worker = _fake_start_worker

    window.handle_step_requested()

    assert started == [True]


def run_all_tests() -> None:
    test_v5_47_3_run_controls_show_live_call_running_state()
    test_v5_47_3_worker_emits_bridge_result()
    test_v5_47_3_worker_emits_failure_message()
    test_v5_47_3_window_live_running_indicator_starts_and_stops()
    test_v5_47_3_live_mode_step_uses_worker_path()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_47_3_threaded_provider_call_tests")