from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.3.2
# PROPOSAL REVIEW WINDOW ROLE CLEANUP TESTS
# ============================================================
#
# Purpose:
# - Proposal Review is primarily an editor/review surface.
# - Main Workflow tab owns lifecycle actions.
# - Proposal Review lifecycle shortcuts route through safe main workflow wrappers.
# - Save Proposal Edits / Mark Reviewed / Reject remain available.
#
# Boundary:
# - UI role/command wiring test only.
# - Does not create Tk windows.
# - Does not mutate ObjectiveTree.
# - Does not create ParentOrchestrationUnit.
# - Does not create ChildWorkAssignment.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not execute work.


def test_proposal_review_window_declares_editor_review_role() -> None:
    source = inspect.getsource(CrankshaftUIShell.open_decomposition_proposal_window)

    assert "V5.3.2 Proposal Review role cleanup" in source
    assert "Proposal Review is an editor/review surface" in source
    assert "Use the main Workflow tab for lifecycle actions" in source
    assert "Workflow Shortcuts" in source
    assert "same handlers as main Workflow tab" in source

    print("PASS: proposal_review_window_declares_editor_review_role")
    print()


def test_proposal_review_keeps_editor_review_controls() -> None:
    source = inspect.getsource(CrankshaftUIShell.open_decomposition_proposal_window)

    assert 'text="Regenerate Proposal"' in source
    assert "command=self.build_decomposition_proposal_for_current_job" in source

    assert 'text="Save Proposal Edits"' in source
    assert "command=self.save_decomposition_proposal_editor_edits" in source

    assert 'text="Mark Reviewed"' in source
    assert "command=self.approve_current_decomposition_proposal_preview" in source

    assert 'text="Reject Proposal"' in source
    assert "command=self.reject_current_decomposition_proposal" in source

    print("PASS: proposal_review_keeps_editor_review_controls")
    print()


def test_proposal_review_lifecycle_shortcuts_use_main_workflow_wrappers() -> None:
    source = inspect.getsource(CrankshaftUIShell.open_decomposition_proposal_window)

    assert 'text="Preview ObjectiveTree Nodes"' in source
    assert "command=self._main_workflow_preview_objective_tree_nodes" in source

    assert 'text="Apply Preview to ObjectiveTree"' in source
    assert "command=self._main_workflow_apply_preview_to_objective_tree" in source

    assert 'text="Form Parent Assignments"' in source
    assert "command=self._main_workflow_form_parent_assignments" in source

    assert 'text="Link ObjectiveTree to Parent Assignments"' in source
    assert "command=self._main_workflow_link_objective_tree_to_parent_assignments" in source

    forbidden_direct_commands = [
        "command=self.preview_current_decomposition_proposal_as_objective_tree",
        "command=self.apply_current_objective_tree_preview_to_objective_tree",
        "command=self.approve_current_decomposition_proposal_into_parent_assignments",
        "command=self.link_current_objective_tree_to_parent_assignments",
    ]

    for forbidden in forbidden_direct_commands:
        assert forbidden not in source, forbidden

    print("PASS: proposal_review_lifecycle_shortcuts_use_main_workflow_wrappers")
    print()


def test_proposal_review_text_describes_workflow_tab_ownership() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "V5.3.2 Proposal Review role cleanup." in source
    assert "Main Workflow tab owns lifecycle actions:" in source
    assert "Proposal Review may expose workflow shortcuts" in source
    assert "Use the main Workflow tab for Preview, Apply, Form Parent Assignments" in source

    print("PASS: proposal_review_text_describes_workflow_tab_ownership")
    print()


def test_v5_3_2_preserves_no_backend_runtime_boundary() -> None:
    methods = [
        CrankshaftUIShell.open_decomposition_proposal_window,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_backend_calls = [
        "create_runtime_task(",
        "execute_runtime_task_with_microcycle(",
        "build_runtime_topology_from_cycle(",
        "apply_objective_tree_preview_to_tree(",
        "approve_decomposition_proposal_into_parent_assignments(",
        "link_parent_orchestration_to_objective_tree(",
        ".add_child_node(",
        ".add_root_node(",
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
    ]

    for forbidden in forbidden_backend_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_3_2_preserves_no_backend_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.3.2 PROPOSAL REVIEW WINDOW ROLE CLEANUP TESTS")
    print("=" * 80)
    print()

    test_proposal_review_window_declares_editor_review_role()
    test_proposal_review_keeps_editor_review_controls()
    test_proposal_review_lifecycle_shortcuts_use_main_workflow_wrappers()
    test_proposal_review_text_describes_workflow_tab_ownership()
    test_v5_3_2_preserves_no_backend_runtime_boundary()

    print("=" * 80)
    print("ALL V5.3.2 PROPOSAL REVIEW WINDOW ROLE CLEANUP TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()