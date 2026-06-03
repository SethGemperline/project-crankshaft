from __future__ import annotations

import inspect
from types import SimpleNamespace

from higher_synthesis import (
    HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_READY,
)
from map_card_actions import MAP_CARD_ACTION_OPEN_ROOT_PREVIEW
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.15.7
# ROOT PREVIEW DISPLAY / REVIEW SURFACE TESTS
# ============================================================
#
# Purpose:
# - Give the map-owned root draft flow a readable display/review surface.
# - After gated root preview generation, root card can expose Open Root Preview.
#
# Boundary:
# - Display/review only.
# - Does not attach root draft.
# - Does not call provider root generation.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not implement true generated leaf-task architecture.


def make_preview():
    return SimpleNamespace(
        version="test_preview_version",
        preview_id="preview_v5_15_7_fixture",
        built=True,
        status=HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_READY,
        root_node_id="root_node_fixture",
        root_label="Story Outline",
        ready_for_operator_review=True,
        question_interruption_required=False,
        workstream_sections=[
            {
                "workstream_label": "Story Foundation",
                "latest_artifact_id": "artifact_story",
                "integrated_summary": "Story foundation summary.",
            },
            {
                "workstream_label": "Character System",
                "latest_artifact_id": "artifact_character",
                "integrated_summary": "Character system summary.",
            },
        ],
        integrated_root_outline=[
            "Root draft line one.",
            "Root draft line two.",
        ],
        carried_forward_facts=[
            "Story Foundation: fact.",
            "Character System: fact.",
        ],
        created_at="2026-06-02T10:00:00+00:00",
        metadata={
            "v5_15_7_fixture": True,
        },
    )

def make_shell_stub(preview=None):
    return SimpleNamespace(
        latest_v5_15_6_gated_root_draft_preview=preview,
        latest_higher_synthesis_root_draft_preview=None,
        status_var=SimpleNamespace(set=lambda value: None),
        last_action_status_var=SimpleNamespace(set=lambda value: None),
        drawer_lines=[],
        _append_drawer_line=lambda message: None,
    )


def test_root_preview_display_contract_exists() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "_v5_15_7_latest_root_preview_for_display" in source
    assert "_v5_15_7_format_latest_root_preview_for_display" in source
    assert "_v5_15_7_open_root_preview_display_window" in source
    assert "Root Draft Preview" in source
    assert "Display/review only" in source or "display/review only" in source.lower()

    print("PASS: root_preview_display_contract_exists")
    print()


def test_map_card_action_constant_exists() -> None:
    assert MAP_CARD_ACTION_OPEN_ROOT_PREVIEW == "open_root_preview"

    print("PASS: map_card_action_constant_exists")
    print()


def test_latest_root_preview_selection_prefers_v5_15_6_preview() -> None:
    preview = make_preview()
    shell = make_shell_stub(preview=preview)

    selected = CrankshaftUIShell._v5_15_7_latest_root_preview_for_display(shell)

    assert selected is preview

    print("PASS: latest_root_preview_selection_prefers_v5_15_6_preview")
    print()


def test_format_latest_root_preview_for_display() -> None:
    preview = make_preview()
    shell = make_shell_stub(preview=preview)

    text = CrankshaftUIShell._v5_15_7_format_latest_root_preview_for_display(shell)

    assert (
        "Write a Novel" in text
        or "Story Outline" in text
    )
    assert "Story Foundation" in text
    assert "Character System" in text
    assert "Root draft line one." in text

    print("PASS: format_latest_root_preview_for_display")
    print(text[:400])
    print()


def test_format_latest_root_preview_handles_missing_preview() -> None:
    shell = make_shell_stub(preview=None)

    text = CrankshaftUIShell._v5_15_7_format_latest_root_preview_for_display(shell)

    assert "No gated root draft preview has been generated yet." in text

    print("PASS: format_latest_root_preview_handles_missing_preview")
    print()


def test_visual_card_switches_root_button_to_open_preview() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_objective_tree_visual_card)

    assert "_v5_15_7_latest_root_preview_for_display" in source
    assert "Open Root Preview" in source
    assert "_v5_15_7_open_root_preview_display_window" in source

    print("PASS: visual_card_switches_root_button_to_open_preview")
    print()


def test_v5_15_7_does_not_attach_root_or_create_leaf_tasks() -> None:
    source = inspect.getsource(CrankshaftUIShell._v5_15_7_open_root_preview_display_window)

    forbidden = [
        "attach_higher_synthesis_root_draft_to_objective_node",
        "attach_root",
        "create_leaf_task",
        "spawn_leaf",
        "LeafTask(",
        "execute_leaf",
        "create_runtime_task",
        "build_runtime_topology_from_cycle",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_15_7_does_not_attach_root_or_create_leaf_tasks")
    print()


if __name__ == "__main__":
    test_root_preview_display_contract_exists()
    test_map_card_action_constant_exists()
    test_latest_root_preview_selection_prefers_v5_15_6_preview()
    test_format_latest_root_preview_for_display()
    test_format_latest_root_preview_handles_missing_preview()
    test_visual_card_switches_root_button_to_open_preview()
    test_v5_15_7_does_not_attach_root_or_create_leaf_tasks()

    print("ALL V5.15.7 ROOT PREVIEW DISPLAY SURFACE TESTS PASSED")