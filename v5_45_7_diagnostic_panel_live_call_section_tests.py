from __future__ import annotations

import sys

from PyQt6.QtWidgets import QApplication

from crankshaft_runtime_history import (
    CRANKSHAFT_RUNTIME_HISTORY_KIND,
    CRANKSHAFT_RUNTIME_HISTORY_VERSION,
    CrankshaftRuntimeHistoryEntry,
    CrankshaftRuntimeHistoryState,
)
from crankshaft_trace_registry import CrankshaftCanonicalTraceRecord
from crankshaft_ui_diagnostic_panel import (
    CrankshaftNodeDiagnosticPanel,
    validate_crankshaft_diagnostic_panel_report,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.45.7
# DIAGNOSTIC PANEL LIVE CALL SECTION TESTS
# ============================================================
#
# Boundary:
# - UI/read-only visibility only.
# - No provider calls.
# - No runtime bridge calls.
# - No runtime mutation.
# - No tree mutation.
# - No task creation.
# - No organic growth.


_APP: QApplication | None = None


def _app() -> QApplication:
    global _APP

    app = QApplication.instance()

    if app is None:
        app = QApplication(sys.argv)

    _APP = app
    return app


def _live_call_metadata() -> dict:
    return {
        "v5_45_decision_point": "answer_synthesis",
        "prompt_record": {
            "prompt_type": "answer_synthesis",
            "prompt_text": "SYNTHESIS prompt for Story Foundation.",
        },
        "provider_bridge_result": {
            "status": "success",
            "response_text": "SYNTHESIS: Raw provider bridge response.",
        },
        "provider_result": {
            "status": "success",
            "raw_output": "raw qwen3 output payload",
            "text": "SYNTHESIS: Raw qwen3 text.",
        },
        "parsed_output": {
            "parse_status": "success",
            "parsed_text": "Story Foundation synthesized answer.",
            "safe_for_backbone_candidate": True,
        },
    }


def _history_state_with_live_call() -> CrankshaftRuntimeHistoryState:
    entry = CrankshaftRuntimeHistoryEntry(
        version=CRANKSHAFT_RUNTIME_HISTORY_VERSION,
        entry_kind=CRANKSHAFT_RUNTIME_HISTORY_KIND,
        step_number=6,
        step_type="answer_uphill",
        node_id="story_foundation_node",
        result_ref="live_answer_synthesis_result",
        timestamp="2026-06-10T00:00:00+00:00",
        result_summary="Story Foundation synthesized answer.",
        session_only=True,
        metadata=_live_call_metadata(),
    )

    return CrankshaftRuntimeHistoryState(entries=[entry])


def test_v5_45_7_panel_renders_live_call_fields() -> None:
    _app()

    tree = build_default_novel_objective_tree_static()

    panel = CrankshaftNodeDiagnosticPanel(
        tree=tree,
        runtime_history_state=_history_state_with_live_call(),
    )

    for field_key in [
        "live_call_decision_point",
        "live_call_status",
        "live_call_prompt",
        "live_call_raw_response",
        "live_call_parsed_output",
    ]:
        assert field_key in panel.value_labels

    report = panel.inspect_panel()

    assert report.live_call_section_present is True
    assert report.live_call_fields_rendered is True
    assert report.reads_live_call_metadata_when_available is True
    assert validate_crankshaft_diagnostic_panel_report(report) == []


def test_v5_45_7_history_click_shows_live_call_metadata() -> None:
    _app()

    tree = build_default_novel_objective_tree_static()

    panel = CrankshaftNodeDiagnosticPanel(
        tree=tree,
        runtime_history_state=_history_state_with_live_call(),
    )

    item = panel.history_list.item(0)
    panel._handle_history_item_clicked(item)

    assert panel.value_labels["live_call_decision_point"].text() == "answer_synthesis"
    assert panel.value_labels["live_call_status"].text() == "success"
    assert (
        panel.value_labels["live_call_prompt"].text()
        == "SYNTHESIS prompt for Story Foundation."
    )
    assert panel.value_labels["live_call_raw_response"].text() == "raw qwen3 output payload"
    assert (
        panel.value_labels["live_call_parsed_output"].text()
        == "Story Foundation synthesized answer."
    )
    assert "live_call_metadata" in panel.value_labels["source_fields_present"].text()


def test_v5_45_7_selected_node_snapshot_reads_trace_live_call_metadata() -> None:
    _app()

    tree = build_default_novel_objective_tree_static()
    root = tree.get_root_node()
    assert root is not None

    trace = CrankshaftCanonicalTraceRecord(
        trace_id="v5_45_7_live_trace",
        node_id=root.objective_node_id,
        selected_step_type="answer_uphill",
        result_ref="live_answer_synthesis_result",
        result_summary="Story Foundation synthesized answer.",
        current_stage_name="answer_uphill",
        metadata=_live_call_metadata(),
    )

    panel = CrankshaftNodeDiagnosticPanel(
        tree=tree,
        latest_trace_by_node_id={
            root.objective_node_id: trace,
        },
    )

    panel.select_node(root.objective_node_id)

    assert panel.value_labels["live_call_decision_point"].text() == "answer_synthesis"
    assert panel.value_labels["live_call_status"].text() == "success"
    assert (
        panel.value_labels["live_call_parsed_output"].text()
        == "Story Foundation synthesized answer."
    )
    assert "live_call_metadata" in panel.value_labels["source_fields_present"].text()

    report = panel.inspect_panel()

    assert report.selected_node_found is True
    assert report.live_call_section_present is True
    assert validate_crankshaft_diagnostic_panel_report(report) == []


def test_v5_45_7_empty_history_keeps_live_call_section_read_only() -> None:
    _app()

    panel = CrankshaftNodeDiagnosticPanel()

    report = panel.inspect_panel()

    assert report.live_call_section_present is True
    assert report.live_call_fields_rendered is True
    assert report.calls_live_provider is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.creates_runtime_tasks is False
    assert report.organic_growth_enabled is False


def run_all_tests() -> None:
    test_v5_45_7_panel_renders_live_call_fields()
    test_v5_45_7_history_click_shows_live_call_metadata()
    test_v5_45_7_selected_node_snapshot_reads_trace_live_call_metadata()
    test_v5_45_7_empty_history_keeps_live_call_section_read_only()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_45_7_diagnostic_panel_live_call_section_tests")