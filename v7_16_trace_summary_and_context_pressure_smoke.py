from __future__ import annotations

import copy
from types import MethodType
from typing import Any

from crankshaft_compact_corpse import build_compact_diagnostic_corpse
from crankshaft_ui import (
    CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS,
    CrankshaftMainWindow,
)


class SyntheticWindow:
    def __init__(self, context_pressure_by_node_id: dict[str, Any]) -> None:
        self.context_pressure_by_node_id = context_pressure_by_node_id
        self._v7_16_context_pressure_report = MethodType(
            CrankshaftMainWindow._v7_16_context_pressure_report,
            self,
        )


def _full_capture_with_short_title_and_rich_parsed_text() -> dict[str, Any]:
    short_title = "**Title:** *The Garden of Fragmented Art*"
    rich_outline = """
**Title:** *The Garden of Fragmented Art*

## Act I — Confinement / The Labyrinth
Elara Voss lives inside the controlled geometry of her studio, obeying the
Muse and mistaking perfection for safety. Kael and Mira begin to disturb the
closed system.

## Act II — Destruction / The Flood
The flood destroys the studio and the unfinished masterpiece. Elara must face
that control cannot preserve art, memory, or connection.

## Act III — Integration / The Garden
The ruined studio becomes the Garden of Fragmented Art, where broken materials,
memory, grief, collaboration, and imperfect beauty become the final synthesis.
""".strip()

    return {
        "capture_id": "synthetic_v7_16_capture",
        "timestamp": "2026-07-05T00:00:00+00:00",
        "metadata": {
            "global_step_count": 14,
            "runtime_step_limit": 80,
            "runtime_step_limit_enabled": True,
            "v7_16_context_pressure_report": {
                "v7_16_context_pressure_report": True,
                "mechanism_changed_by_v7_16": False,
                "cap_setting": CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS,
                "formula": (
                    "percent = clamp(round(chars / cap_chars * 100), 0, 100)"
                ),
                "meaning": (
                    "Legacy bounded inline-context shelf pressure, not actual "
                    "qwen3 context-window utilization."
                ),
                "functional_status": "still functionally present",
                "overlaps_with_v7_retrieval": True,
                "records": [
                    {
                        "node_id": "story_root",
                        "chars": 2400,
                        "cap_chars": CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS,
                        "percent": 100,
                        "ratio": 1.2,
                        "source": "runtime_accumulated_output",
                        "text_chars": 2000,
                        "text_present": True,
                    }
                ],
                "record_count": 1,
                "max_percent": 100,
                "max_chars": 2400,
            },
        },
        "payload": {
            "global_session_history": [],
            "runtime_history_state": {
                "entries": [
                    {
                        "global_step": 14,
                        "step_number": 14,
                        "step_type": "answer_synthesis",
                        "node_id": "story_root",
                        "node_label": "Story Outline",
                        "result_ref": "live_answer_synthesis_result",
                        "result_summary": short_title,
                        "metadata": {
                            "answer_synthesis": short_title,
                            "parsed_output": {
                                "parsed_text": rich_outline,
                            },
                            "provider_result": {
                                "response_text": rich_outline,
                            },
                        },
                    }
                ],
            },
        },
    }


def test_compact_synthesis_uses_expanded_diagnostic_summary() -> None:
    full_capture = _full_capture_with_short_title_and_rich_parsed_text()
    before = copy.deepcopy(full_capture)

    compact = build_compact_diagnostic_corpse(full_capture)

    assert full_capture == before

    outputs = compact["late_synthesis_outputs"]["items"]
    assert len(outputs) == 1

    item = outputs[0]

    assert item["v7_16_trace_summary_fidelity"] is True
    assert item["v7_16_shared_result_summary_unchanged"] is True
    assert item["v7_16_short_summary_preserved"] == (
        "**Title:** *The Garden of Fragmented Art*"
    )
    assert item["v7_16_expanded_diagnostic_summary_source"] == (
        "metadata.parsed_output.parsed_text"
    )
    assert "Act I — Confinement / The Labyrinth" in item["text"]
    assert "Act III — Integration / The Garden" in item["text"]
    assert item["text"] != item["v7_16_short_summary_preserved"]

def test_late_synthesis_outputs_return_highest_steps_first() -> None:
    full_capture = _full_capture_with_short_title_and_rich_parsed_text()
    entries = full_capture["payload"]["runtime_history_state"]["entries"]

    entries.insert(
        0,
        {
            "global_step": 98,
            "step_number": 98,
            "step_type": "answer_synthesis",
            "node_id": "story_root",
            "node_label": "Story Outline",
            "result_ref": "live_answer_synthesis_result",
            "result_summary": "**Title:** *The Lament of the Fallen Star*",
            "metadata": {
                "answer_synthesis": "**Title:** *The Lament of the Fallen Star*",
                "parsed_output": {
                    "parsed_text": (
                        "**Title:** *The Lament of the Fallen Star*\n\n"
                        "## Act I\nA later synthesis should appear before older "
                        "synthesis entries in the compact corpse.\n\n"
                        "## Act II\nThe ordering test proves late means latest."
                    ),
                },
            },
        },
    )

    compact = build_compact_diagnostic_corpse(
        full_capture,
        late_synthesis_output_limit=1,
    )

    latest_packet = compact["v7_16_latest_synthesis_outputs"]
    outputs = latest_packet["items"]

    assert latest_packet["v7_16_latest_synthesis_outputs"] is True
    assert latest_packet["legacy_field_unchanged"] is True
    assert latest_packet["ordering"] == "highest_global_step_first"

    assert len(outputs) == 1
    assert outputs[0]["global_step"] == 98
    assert "The Lament of the Fallen Star" in outputs[0]["text"]

def test_context_pressure_report_explains_legacy_char_cap() -> None:
    window = SyntheticWindow(
        {
            "story_root": {
                "chars": 2400,
                "cap_chars": CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS,
                "percent": 100,
                "source": "runtime_accumulated_output",
                "text": "x" * CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS,
            }
        }
    )

    report = window._v7_16_context_pressure_report()

    assert report["v7_16_context_pressure_report"] is True
    assert report["mechanism_changed_by_v7_16"] is False
    assert report["cap_setting"] == CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS
    assert "chars / cap_chars" in report["formula"]
    assert "not qwen3 actual model context-window utilization" in report["meaning"]
    assert report["overlaps_with_v7_retrieval"] is True
    assert report["record_count"] == 1
    assert report["records"][0]["percent"] == 100
    assert report["records"][0]["cap_chars"] == (
        CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS
    )


def test_compact_corpse_preserves_context_pressure_report() -> None:
    full_capture = _full_capture_with_short_title_and_rich_parsed_text()
    compact = build_compact_diagnostic_corpse(full_capture)

    report = compact["context_pressure_report"]

    assert report["v7_16_context_pressure_report"] is True
    assert report["mechanism_changed_by_v7_16"] is False
    assert report["cap_setting"] == CRANKSHAFT_UI_CONTEXT_PRESSURE_CAP_CHARS
    assert report["records"][0]["node_id"] == "story_root"


def run_all() -> None:
    test_compact_synthesis_uses_expanded_diagnostic_summary()
    test_late_synthesis_outputs_return_highest_steps_first()
    test_context_pressure_report_explains_legacy_char_cap()
    test_compact_corpse_preserves_context_pressure_report()

    print("PASS: v7_16_trace_summary_and_context_pressure_smoke")

if __name__ == "__main__":
    run_all()