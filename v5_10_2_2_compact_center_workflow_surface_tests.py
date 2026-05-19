from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.10.2.2
# COMPACT CENTER WORKFLOW SURFACE TESTS
# ============================================================
#
# Purpose:
# - Compact the center workflow surface after V5.10.2.1 expanded the map area.
# - Keep useful selected workstream / readiness / next-action information.
# - Reduce redundant panel-header text and vertical clutter.
#
# Boundary:
# - UI display/layout only.
# - Does not mutate ObjectiveTree.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not execute work.


def test_center_workflow_surface_marks_v5_10_2_2_compaction() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_v5_10_center_workflow_surface)

    assert "V5.10.2.2 Compact Center Workflow Surface" in source
    assert "one primary center workflow action" in source

    print("PASS: center_workflow_surface_marks_v5_10_2_2_compaction")
    print()


def test_center_workflow_surface_removes_bulky_header_label() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_v5_10_center_workflow_surface)

    assert 'text="V5.10.1.1 — Center Map Workflow"' not in source
    assert 'text="V5.10.1 — Center Map Workflow"' not in source
    assert 'text=snapshot["parent_label"]' in source
    assert 'text=snapshot["phase"]' in source

    print("PASS: center_workflow_surface_removes_bulky_header_label")
    print()


def test_center_workflow_surface_keeps_status_and_next_action() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_v5_10_center_workflow_surface)

    assert "generated_count" in source
    assert "accepted_count" in source
    assert "upward_ready_count" in source
    assert "Next: {snapshot['next_action']}" in source

    print("PASS: center_workflow_surface_keeps_status_and_next_action")
    print()


def test_center_workflow_cards_remain_wrapped() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_v5_10_center_workflow_surface)

    assert "max_columns = 3" in source
    assert "card_row = index // max_columns" in source
    assert "card_column = index % max_columns" in source

    print("PASS: center_workflow_cards_remain_wrapped")
    print()


def main() -> None:
    test_center_workflow_surface_marks_v5_10_2_2_compaction()
    test_center_workflow_surface_removes_bulky_header_label()
    test_center_workflow_surface_keeps_status_and_next_action()
    test_center_workflow_cards_remain_wrapped()

    print("=" * 80)
    print("ALL V5.10.2.2 COMPACT CENTER WORKFLOW SURFACE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()