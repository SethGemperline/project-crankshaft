from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.10.2
# RIGHT WORKFLOW PANEL DEMOTION TESTS
# ============================================================
#
# Purpose:
# - Continue the V5.10 center-map operator surface reset.
# - Demote the right Workflow tab from default operator cockpit.
# - Keep legacy workflow buttons available as fallback/debug while making
#   Selected Detail the default right-side support surface.
#
# Boundary:
# - UI/default-tab posture only.
# - Does not remove legacy workflow buttons yet.
# - Does not mutate ObjectiveTree.
# - Does not create ParentOrchestrationUnit.
# - Does not create ChildWorkAssignment.
# - Does not create RuntimeTask.
# - Does not mutate RuntimeTopology.
# - Does not execute work.
# - Does not route via Judgment.


def test_right_panel_marks_v5_10_2_demotion() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "V5.10.2 Right Workflow Panel Demotion" in source
    assert "center card map owns the operator workflow" in source
    assert "right Workflow tab remains available but is no longer the default cockpit" in source

    print("PASS: right_panel_marks_v5_10_2_demotion")
    print()


def test_right_panel_defaults_to_selected_detail_not_workflow() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert (
        "self.objective_tree_right_notebook.select(selected_detail_tab)" in source
        or "self.objective_tree_right_notebook.select(collaboration_tab)" in source
    )
    assert "self.objective_tree_right_notebook.select(workflow_tab)" not in source

    print("PASS: right_panel_defaults_to_selected_detail_not_workflow")
    print()


def test_workflow_tab_remains_available_as_fallback() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "workflow_tab = ttk.Frame" in source
    assert 'text="Workflow"' in source
    assert 'text="Main Workflow Actions — Grouped"' in source
    assert "workflow_actions_notebook = ttk.Notebook" in source

    print("PASS: workflow_tab_remains_available_as_fallback")
    print()


def test_selected_detail_explains_center_map_ownership() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "Selected Objective Detail — Primary Verification Panel" in source
    assert "V5.10.2 default right support; center map owns workflow" in source

    print("PASS: selected_detail_explains_center_map_ownership")
    print()


def main() -> None:
    test_right_panel_marks_v5_10_2_demotion()
    test_right_panel_defaults_to_selected_detail_not_workflow()
    test_workflow_tab_remains_available_as_fallback()
    test_selected_detail_explains_center_map_ownership()

    print("=" * 80)
    print("ALL V5.10.2 RIGHT WORKFLOW PANEL DEMOTION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()