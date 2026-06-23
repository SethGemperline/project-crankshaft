from __future__ import annotations

import sys

from PyQt6.QtWidgets import QApplication

from crankshaft_runtime_history import (
    CRANKSHAFT_RUNTIME_HISTORY_KIND,
    CRANKSHAFT_RUNTIME_HISTORY_VERSION,
    CrankshaftRuntimeHistoryEntry,
    CrankshaftRuntimeHistoryState,
)
from crankshaft_ui_diagnostic_panel import (
    LIVE_CALL_EMPTY_PLACEHOLDER,
    LIVE_CALL_RAW_RESPONSE_MAX_CHARS,
    CrankshaftNodeDiagnosticPanel,
    validate_crankshaft_diagnostic_panel_report,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.46.1
# DIAGNOSTIC PANEL POLISH TESTS
# ============================================================


_APP: QApplication | None = None


def _app() -> QApplication:
    global _APP

    app = QApplication.instance()

    if app is None:
        app = QApplication(sys.argv)

    _APP = app
    return app


def _history_state_with_long_live_response() -> CrankshaftRuntimeHistoryState:
    long_raw_response = "INTERPRETATION: " + ("real qwen3 content " * 80)

    entry = CrankshaftRuntimeHistoryEntry(
        version=CRANKSHAFT_RUNTIME_HISTORY_VERSION,
        entry_kind=CRANKSHAFT_RUNTIME_HISTORY_KIND,
        step_number=1,
        step_type="route_child_question",
        node_id="objective_node_live_polish",
        result_ref="live_objective_interpretation_result",
        timestamp="2026-06-10T00:00:00+00:00",
        result_summary="Live interpretation completed.",
        session_only=True,
        metadata={
            "v5_45_decision_point": "objective_interpretation",
            "prompt_record": {
                "prompt_type": "objective_interpretation",
                "prompt_text": "Interpret the Story Foundation objective.",
            },
            "provider_result": {
                "status": "success",
                "raw_output": long_raw_response,
            },
            "parsed_output": {
                "parse_status": "success",
                "parsed_text": "Story Foundation means premise, tone, and reader promise.",
            },
        },
    )

    return CrankshaftRuntimeHistoryState(entries=[entry])


def test_v5_46_1_empty_live_call_placeholder_is_visible() -> None:
    _app()

    tree = build_default_novel_objective_tree_static()

    panel = CrankshaftNodeDiagnosticPanel(tree=tree)

    assert (
        panel.value_labels["live_call_decision_point"].text()
        == LIVE_CALL_EMPTY_PLACEHOLDER
    )
    assert panel.value_labels["live_call_status"].text() == LIVE_CALL_EMPTY_PLACEHOLDER
    assert panel.value_labels["live_call_prompt"].text() == LIVE_CALL_EMPTY_PLACEHOLDER
    assert (
        panel.value_labels["live_call_raw_response"].text()
        == LIVE_CALL_EMPTY_PLACEHOLDER
    )
    assert (
        panel.value_labels["live_call_parsed_output"].text()
        == LIVE_CALL_EMPTY_PLACEHOLDER
    )


def test_v5_46_1_long_raw_response_is_truncated() -> None:
    _app()

    tree = build_default_novel_objective_tree_static()

    panel = CrankshaftNodeDiagnosticPanel(
        tree=tree,
        runtime_history_state=_history_state_with_long_live_response(),
    )

    item = panel.history_list.item(0)
    panel._handle_history_item_clicked(item)

    raw_text = panel.value_labels["live_call_raw_response"].text()

    assert "INTERPRETATION:" in raw_text
    assert "[truncated after 500 characters]" in raw_text
    assert len(raw_text) <= LIVE_CALL_RAW_RESPONSE_MAX_CHARS + 80


def test_v5_46_1_diagnostic_labels_are_word_wrapped() -> None:
    _app()

    tree = build_default_novel_objective_tree_static()

    panel = CrankshaftNodeDiagnosticPanel(
        tree=tree,
        runtime_history_state=_history_state_with_long_live_response(),
    )

    for label in panel.value_labels.values():
        assert label.wordWrap() is True

    report = panel.inspect_panel()

    assert report.diagnostic_text_wrapping_enabled is True
    assert report.live_call_raw_response_truncates_long_text is True
    assert report.live_call_empty_placeholder_visible is True
    assert validate_crankshaft_diagnostic_panel_report(report) == []


def run_all_tests() -> None:
    test_v5_46_1_empty_live_call_placeholder_is_visible()
    test_v5_46_1_long_raw_response_is_truncated()
    test_v5_46_1_diagnostic_labels_are_word_wrapped()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_46_1_diagnostic_panel_polish_tests")