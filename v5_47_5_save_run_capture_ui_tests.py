from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import QApplication

from crankshaft_run_capture import (
    make_crankshaft_run_capture,
    save_crankshaft_run_capture_json,
)
from crankshaft_runtime_history import (
    CRANKSHAFT_RUNTIME_HISTORY_KIND,
    CRANKSHAFT_RUNTIME_HISTORY_VERSION,
    CrankshaftRuntimeHistoryEntry,
    CrankshaftRuntimeHistoryState,
)
from crankshaft_step_carryforward import CrankshaftStepCarryforwardState
from crankshaft_trace_registry import CrankshaftTraceRegistry
from crankshaft_ui import CrankshaftMainWindow, inspect_crankshaft_ui_shell


# ============================================================
# PROJECT CRANKSHAFT V5.47.5
# SAVE RUN CAPTURE UI ACTION TESTS
# ============================================================


_APP: QApplication | None = None


def _app() -> QApplication:
    global _APP

    app = QApplication.instance()

    if app is None:
        app = QApplication(sys.argv)

    _APP = app
    return app


@dataclass(frozen=True)
class _FakeBridgeResult:
    selected_step_type: str = "route_child_question"
    last_result_ref: str = "live_objective_interpretation_result"
    final_stop_reason: str = "budget_exhausted"
    status: str = "crankshaft_runtime_bridge_ready"

    def to_dict(self) -> dict:
        return {
            "selected_step_type": self.selected_step_type,
            "last_result_ref": self.last_result_ref,
            "final_stop_reason": self.final_stop_reason,
            "status": self.status,
        }


def _history_state() -> CrankshaftRuntimeHistoryState:
    return CrankshaftRuntimeHistoryState(
        entries=[
            CrankshaftRuntimeHistoryEntry(
                version=CRANKSHAFT_RUNTIME_HISTORY_VERSION,
                entry_kind=CRANKSHAFT_RUNTIME_HISTORY_KIND,
                step_number=1,
                step_type="route_child_question",
                node_id="objective_node_story_foundation",
                result_ref="live_objective_interpretation_result",
                timestamp="2026-06-10T00:00:00+00:00",
            )
        ]
    )


def _trace_registry() -> CrankshaftTraceRegistry:
    return CrankshaftTraceRegistry(
        latest_trace_by_node_id={
            "objective_node_story_foundation": {
                "trace_id": "trace_1",
                "node_id": "objective_node_story_foundation",
            }
        },
        latest_result_ref_by_node_id={
            "objective_node_story_foundation": "live_objective_interpretation_result"
        },
        update_count=1,
    )


def test_v5_47_5_save_capture_json_writes_file() -> None:
    packet = make_crankshaft_run_capture(
        runtime_history_state=_history_state(),
        trace_registry=_trace_registry(),
        step_carryforward_state=CrankshaftStepCarryforwardState(
            step_count=1,
            last_step_type="route_child_question",
            last_result_ref="live_objective_interpretation_result",
            last_owner_node_id="objective_node_story_foundation",
        ),
        latest_bridge_result=_FakeBridgeResult(),
        capture_id="v5_47_5_test_capture",
        timestamp="2026-06-10T00:00:01+00:00",
    )

    with TemporaryDirectory() as temp_dir:
        result = save_crankshaft_run_capture_json(
            packet=packet,
            output_directory=temp_dir,
            filename="saved_capture.json",
        )

        assert result.saved is True
        assert result.packet_valid is True
        assert result.json_written is True
        assert result.output_path.endswith("saved_capture.json")

        saved_path = Path(result.output_path)

        assert saved_path.exists()

        payload = json.loads(saved_path.read_text(encoding="utf-8"))

        assert payload["capture_id"] == "v5_47_5_test_capture"
        assert payload["payload"]["runtime_history_state"]["entries"][0]["step_type"] == (
            "route_child_question"
        )


def test_v5_47_5_window_has_save_run_capture_action() -> None:
    _app()

    window = CrankshaftMainWindow()

    action = window.findChild(QAction, "crankshaft_save_run_capture_action")

    assert action is not None
    assert action.text() == "Save Run Capture"

    report = inspect_crankshaft_ui_shell(window)

    assert report.metadata["save_run_capture_action_present"] is True
    assert report.metadata["v5_47_5_save_run_capture_ui"] is True


def test_v5_47_5_ui_save_action_reports_saved_path() -> None:
    _app()

    window = CrankshaftMainWindow()
    window.runtime_history_state = _history_state()
    window.trace_registry = _trace_registry()
    window.step_carryforward_state = CrankshaftStepCarryforwardState(
        step_count=1,
        last_step_type="route_child_question",
        last_result_ref="live_objective_interpretation_result",
        last_owner_node_id="objective_node_story_foundation",
    )
    window.latest_bridge_result = _FakeBridgeResult()

    with TemporaryDirectory() as temp_dir:
        original_save = save_crankshaft_run_capture_json

        def _save_to_temp(*, packet):
            return original_save(
                packet=packet,
                output_directory=temp_dir,
                filename="ui_capture.json",
            )

        import crankshaft_ui

        original_ui_save = crankshaft_ui.save_crankshaft_run_capture_json
        crankshaft_ui.save_crankshaft_run_capture_json = _save_to_temp

        try:
            window.handle_save_run_capture_requested()
        finally:
            crankshaft_ui.save_crankshaft_run_capture_json = original_ui_save

        assert window.latest_run_capture_save_result is not None
        assert window.latest_run_capture_save_result.saved is True
        assert "Run capture saved" in window.status_bar.last_action
        assert Path(window.latest_run_capture_save_result.output_path).exists()


def test_v5_47_5_save_capture_does_not_execute_runtime_or_provider() -> None:
    packet = make_crankshaft_run_capture(
        runtime_history_state=_history_state(),
        trace_registry=_trace_registry(),
        step_carryforward_state=CrankshaftStepCarryforwardState(step_count=1),
        latest_bridge_result=_FakeBridgeResult(),
        capture_id="v5_47_5_boundary_capture",
        timestamp="2026-06-10T00:00:01+00:00",
    )

    with TemporaryDirectory() as temp_dir:
        result = save_crankshaft_run_capture_json(
            packet=packet,
            output_directory=temp_dir,
            filename="boundary_capture.json",
        )

    assert result.saved is True
    assert result.calls_runtime_bridge is False
    assert result.scans_runtime_state is False
    assert result.executes_runtime_step is False
    assert result.calls_live_provider is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False
    assert result.creates_runtime_tasks is False
    assert result.routes_or_controls_judgment is False
    assert result.organic_growth_enabled is False


def run_all_tests() -> None:
    test_v5_47_5_save_capture_json_writes_file()
    test_v5_47_5_window_has_save_run_capture_action()
    test_v5_47_5_ui_save_action_reports_saved_path()
    test_v5_47_5_save_capture_does_not_execute_runtime_or_provider()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_47_5_save_run_capture_ui_tests")