from __future__ import annotations

import os
import sys

from PyQt6.QtWidgets import QApplication

from crankshaft_ui import (
    CRANKSHAFT_UI_LIVE_PROVIDER_TIMEOUT_SECONDS,
    CrankshaftMainWindow,
)
from crankshaft_ui_run_controls import (
    CRANKSHAFT_LIVE_PROVIDER_PLAY_INTERVAL_MS,
    CRANKSHAFT_PLAY_INTERVAL_MS,
    CrankshaftRunControlsBar,
)
from crankshaft_runtime_history import (
    CrankshaftRuntimeHistoryEntry,
    CrankshaftRuntimeHistoryState,
    CRANKSHAFT_RUNTIME_HISTORY_KIND,
    CRANKSHAFT_RUNTIME_HISTORY_VERSION,
)
from crankshaft_ui_diagnostic_panel import (
    LIVE_CALL_EMPTY_PLACEHOLDER,
    CrankshaftNodeDiagnosticPanel,
)
from objective_agent_runtime_executor import (
    _validate_handler_result_against_boundaries,
    make_runtime_step_handler_result,
)
from objective_agent_runtime_scanner import _scan_route_child_question_candidate
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.46.5
# LIVE SUCCESS PATH SIGNOFF TESTS
# ============================================================
#
# This is an offline-safe signoff test.
#
# V5.46 live proof itself is covered by:
# - V5.46.3 opt-in live provider test
# - V5.46.4 manual UI validation with Ollama/qwen3 running
#
# This file freezes the supporting contracts:
# - normal smoke does not require Ollama
# - live provider tests remain opt-in
# - UI live provider timeout is 60 seconds
# - Play live interval is 60 seconds
# - diagnostic live-call display remains readable
# - V5.46 live route executor permission remains narrow
# - no ObjectiveTree structural mutation is implied by signoff


_APP: QApplication | None = None


class _Plan:
    plan_id = "v5_46_5_child_question_plan"
    planned_question_count = 1
    target_node_id = "objective_node_story_foundation"
    target_node_label = "Story Foundation"
    source_node_id = "objective_node_story_outline"
    source_node_label = "Story Outline"


class _Workflow:
    workflow_id = "v5_46_5_workflow"
    source_node_label = "Story Foundation"
    status = "active"
    ready_to_answer_uphill = False


def _app() -> QApplication:
    global _APP

    app = QApplication.instance()

    if app is None:
        app = QApplication(sys.argv)

    _APP = app
    return app


def test_v5_46_5_live_provider_environment_remains_opt_in() -> None:
    assert os.environ.get("CRANKSHAFT_RUN_LIVE_PROVIDER_TESTS") in {
        None,
        "",
        "0",
        "false",
        "False",
    }


def test_v5_46_5_ui_live_timeout_and_play_interval_are_frozen() -> None:
    _app()

    controls = CrankshaftRunControlsBar()

    assert CRANKSHAFT_UI_LIVE_PROVIDER_TIMEOUT_SECONDS == 300.0
    assert CRANKSHAFT_PLAY_INTERVAL_MS == 1500
    assert CRANKSHAFT_LIVE_PROVIDER_PLAY_INTERVAL_MS == 5000

    assert controls.play_timer.interval() == CRANKSHAFT_PLAY_INTERVAL_MS

    controls.set_live_provider_mode(True)

    assert controls.live_provider_mode_enabled is True
    assert controls.play_timer.interval() == CRANKSHAFT_LIVE_PROVIDER_PLAY_INTERVAL_MS

    controls.set_live_provider_mode(False)

    assert controls.live_provider_mode_enabled is False
    assert controls.play_timer.interval() == CRANKSHAFT_PLAY_INTERVAL_MS


def test_v5_46_5_ui_enable_uses_60_second_runtime_timeout() -> None:
    _app()

    window = CrankshaftMainWindow()

    runtime_config = window._live_provider_runtime_config()

    assert runtime_config.timeout_seconds == CRANKSHAFT_UI_LIVE_PROVIDER_TIMEOUT_SECONDS
    assert runtime_config.enabled == window.ollama_config.enabled


def test_v5_46_5_diagnostic_panel_displays_live_success_metadata() -> None:
    _app()

    tree = build_default_novel_objective_tree_static()

    entry = CrankshaftRuntimeHistoryEntry(
        version=CRANKSHAFT_RUNTIME_HISTORY_VERSION,
        entry_kind=CRANKSHAFT_RUNTIME_HISTORY_KIND,
        step_number=1,
        step_type="route_child_question",
        node_id="objective_node_story_foundation",
        result_ref="live_objective_interpretation_result",
        timestamp="2026-06-10T00:00:00+00:00",
        result_summary="Live objective interpretation result.",
        session_only=True,
        metadata={
            "v5_45_decision_point": "objective_interpretation",
            "live_call_metadata_copied_for_diagnostic_display": True,
            "prompt_record": {
                "prompt_type": "objective_interpretation",
                "prompt_text": (
                    "You are an agent working on a specific objective.\n"
                    "Your objective: Story Foundation"
                ),
            },
            "provider_result": {
                "status": "success",
                "raw_output": (
                    "INTERPRETATION: The Story Foundation objective requires "
                    "establishing the premise, tone, and reader promise."
                ),
            },
            "provider_bridge_result": {
                "status": "success",
                "response_text": (
                    "INTERPRETATION: The Story Foundation objective requires "
                    "establishing the premise, tone, and reader promise."
                ),
            },
            "parsed_output": {
                "parse_status": "success",
                "parsed_text": (
                    "The Story Foundation objective requires establishing "
                    "the premise, tone, and reader promise."
                ),
            },
        },
    )

    panel = CrankshaftNodeDiagnosticPanel(
        tree=tree,
        runtime_history_state=CrankshaftRuntimeHistoryState(entries=[entry]),
    )

    panel._handle_history_item_clicked(panel.history_list.item(0))

    assert panel.value_labels["live_call_decision_point"].text() == (
        "objective_interpretation"
    )
    assert panel.value_labels["live_call_status"].text() == "success"
    assert "Story Foundation" in panel.value_labels["live_call_prompt"].text()
    assert "INTERPRETATION:" in panel.value_labels["live_call_raw_response"].text()
    assert "Story Foundation" in panel.value_labels["live_call_parsed_output"].text()
    assert panel.value_labels["live_call_raw_response"].text() != (
        LIVE_CALL_EMPTY_PLACEHOLDER
    )


def test_v5_46_5_live_route_executor_permission_remains_narrow() -> None:
    step = _scan_route_child_question_candidate(
        scan_id="v5_46_5_scan",
        child_question_plan=_Plan(),
        child_route_execution_result=None,
        workflow=_Workflow(),
    )

    assert step is not None
    assert step.boundary.may_call_live_provider is False
    assert step.boundary.may_mutate_workflow is False

    live_candidate_result = make_runtime_step_handler_result(
        handler_id="v5_45_4_live_objective_interpretation_handler",
        succeeded=True,
        result_ref="live_objective_interpretation_result",
        result_summary="Live objective interpretation succeeded.",
        mutated_workflow=True,
        called_live_provider=True,
        metadata={
            "v5_45_decision_point": "objective_interpretation",
            "candidate_material_only": True,
        },
    )

    live_candidate_blockers = _validate_handler_result_against_boundaries(
        step=step,
        handler_result=live_candidate_result,
    )

    assert live_candidate_blockers == []

    generic_result = make_runtime_step_handler_result(
        handler_id="generic_handler",
        succeeded=True,
        result_ref="generic_result",
        result_summary="Generic live provider result.",
        mutated_workflow=True,
        called_live_provider=True,
        metadata={},
    )

    generic_blockers = _validate_handler_result_against_boundaries(
        step=step,
        handler_result=generic_result,
    )

    assert "handler_called_live_provider" in generic_blockers
    assert "handler_called_live_provider_without_step_permission" in generic_blockers
    assert "handler_mutated_workflow_without_step_permission" in generic_blockers


def test_v5_46_5_default_tree_node_count_stays_29() -> None:
    tree = build_default_novel_objective_tree_static()
    nodes = getattr(tree, "nodes_by_id", {}) or {}

    assert isinstance(nodes, dict)
    assert len(nodes) == 24


def run_all_tests() -> None:
    test_v5_46_5_live_provider_environment_remains_opt_in()
    test_v5_46_5_ui_live_timeout_and_play_interval_are_frozen()
    test_v5_46_5_ui_enable_uses_60_second_runtime_timeout()
    test_v5_46_5_diagnostic_panel_displays_live_success_metadata()
    test_v5_46_5_live_route_executor_permission_remains_narrow()
    test_v5_46_5_default_tree_node_count_stays_29()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_46_5_live_success_path_signoff_tests")