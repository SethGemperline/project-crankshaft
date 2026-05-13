from __future__ import annotations

import inspect
from types import SimpleNamespace

from microcycle import build_demo_microcycle
from ui_shell import CrankshaftUIShell
from objective_decomposer import validate_decomposition_proposal_model


# ============================================================
# PROJECT CRANKSHAFT V4.11.4+
# PROPOSAL REVIEW UI PREVIEW TESTS
# ============================================================
#
# Purpose:
# - Prove the UI can build and hold a decomposition proposal preview.
# - Prove the proposal review UI exposes proposal review controls.
# - Prove preview review/reject controls do not create live parent state.
# - Prove the current proposal review text includes children, dependency,
#   context, revision policy, and protected boundaries.
#
# Compatibility note:
# - V4.11.4 introduced the proposal review preview.
# - V4.11.5 added the approval bridge into parent assignments.
# - V4.11.7.4 renamed confusing buttons:
#     Approve Proposal Preview -> Mark Preview Reviewed
#     Approve Into Parent Assignments -> Form Parent Assignments
#
# Boundary:
# - No Tk window construction.
# - No ParentOrchestrationUnit creation from preview/reject controls.
# - No ChildWorkAssignment creation from preview/reject controls.
# - No RuntimeTask creation.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.


def make_shell_stub():
    return SimpleNamespace(
        cycle=build_demo_microcycle(),
        latest_decomposition_proposal=None,
        latest_decomposition_proposal_validation=None,
        latest_decomposition_parent_approval_result=None,
        decomposition_child_editor_widgets={},
        parent_orchestration_unit=None,
        runtime_tasks=[],
        active_runtime_task=None,
        drawer_lines=[],
        _append_drawer_line=lambda message: None,
        open_decomposition_proposal_window=lambda: None,
        refresh_decomposition_proposal_window=lambda: None,
        refresh_views=lambda message: None,
    )


def test_build_decomposition_proposal_preview_does_not_create_live_parent_state() -> None:
    shell = make_shell_stub()

    CrankshaftUIShell.build_decomposition_proposal_for_current_job(shell)

    proposal = shell.latest_decomposition_proposal
    validation = shell.latest_decomposition_proposal_validation

    assert proposal is not None
    assert validation is not None
    assert validation.is_valid
    assert proposal.proposed_children
    assert proposal.dependency_plan.records
    assert proposal.context_policy is not None
    assert proposal.revision_policy is not None

    assert shell.parent_orchestration_unit is None
    assert shell.runtime_tasks == []
    assert shell.active_runtime_task is None

    model_validation = validate_decomposition_proposal_model(proposal)
    assert model_validation.is_valid

    print("PASS: build_decomposition_proposal_preview_does_not_create_live_parent_state")
    print()


def test_mark_preview_reviewed_marks_status_without_live_mutation() -> None:
    shell = make_shell_stub()

    CrankshaftUIShell.build_decomposition_proposal_for_current_job(shell)
    proposal = shell.latest_decomposition_proposal

    assert proposal.proposal_status == "draft"

    CrankshaftUIShell.approve_current_decomposition_proposal_preview(shell)

    assert proposal.proposal_status == "approved_preview_only"
    assert shell.parent_orchestration_unit is None
    assert shell.runtime_tasks == []
    assert shell.active_runtime_task is None

    print("PASS: mark_preview_reviewed_marks_status_without_live_mutation")
    print()


def test_reject_preview_marks_status_without_live_mutation() -> None:
    shell = make_shell_stub()

    CrankshaftUIShell.build_decomposition_proposal_for_current_job(shell)
    proposal = shell.latest_decomposition_proposal

    CrankshaftUIShell.reject_current_decomposition_proposal(shell)

    assert proposal.proposal_status == "rejected"
    assert shell.parent_orchestration_unit is None
    assert shell.runtime_tasks == []
    assert shell.active_runtime_task is None

    print("PASS: reject_preview_marks_status_without_live_mutation")
    print()


def test_proposal_review_window_source_exposes_current_review_controls() -> None:
    source = inspect.getsource(CrankshaftUIShell.open_decomposition_proposal_window)

    assert 'text="Regenerate Proposal"' in source
    assert 'text="Save Proposal Edits"' in source

    # V5.3.2 renamed this from "Mark Preview Reviewed" because Proposal Review
    # is now framed as an editor/review surface, not the lifecycle cockpit.
    assert 'text="Mark Reviewed"' in source
    assert "command=self.approve_current_decomposition_proposal_preview" in source

    assert 'text="Reject Proposal"' in source
    assert 'text="Refresh"' in source

    # V5.3.2 keeps lifecycle shortcuts available, but routes them through the
    # same safe wrappers as the main Workflow tab.
    assert "Workflow Shortcuts" in source
    assert 'text="Preview ObjectiveTree Nodes"' in source
    assert "command=self._main_workflow_preview_objective_tree_nodes" in source
    assert 'text="Apply Preview to ObjectiveTree"' in source
    assert "command=self._main_workflow_apply_preview_to_objective_tree" in source
    assert 'text="Form Parent Assignments"' in source
    assert "command=self._main_workflow_form_parent_assignments" in source
    assert 'text="Link ObjectiveTree to Parent Assignments"' in source
    assert "command=self._main_workflow_link_objective_tree_to_parent_assignments" in source

    print("PASS: proposal_review_window_source_exposes_current_review_controls")
    print()


def test_proposal_review_text_describes_boundaries_and_current_flow() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    # V5.3.2 reframes Proposal Review as an editor/review surface.
    assert "V5.3.2 Proposal Review role cleanup." in source
    assert "This window is primarily a proposal editor/review surface." in source
    assert "CONTROL OWNERSHIP" in source
    assert "Main Workflow tab owns lifecycle actions:" in source

    assert "Preview Tree Nodes" in source
    assert "Apply Preview" in source
    assert "Form Parent Assignments" in source
    assert "Link Tree + Assignments" in source
    assert "Propose Subchildren" in source

    assert "Does not create RuntimeTasks." in source
    assert "Does not mutate RuntimeTopology." in source
    assert "Does not execute proposed children." in source
    assert "Does not approve child outputs." in source

    assert "Save Proposal Edits updates the in-memory proposal draft." in source
    assert "Mark Reviewed records operator review status only." in source

    assert "Use the main Workflow tab for Preview, Apply, Form Parent Assignments" in source

    print("PASS: proposal_review_text_describes_boundaries_and_current_flow")
    print()


def test_menu_has_decomposition_proposal_entry_points_without_left_rail_clutter() -> None:
    menu_source = inspect.getsource(CrankshaftUIShell._build_menu_strip)
    left_rail_source = inspect.getsource(CrankshaftUIShell._build_left_rail)

    # V4.11.4 originally moved proposal review into menu/window flow.
    # V5.2.6 later made "Propose Child Assignments" a primary ObjectiveTree
    # workflow button again, while demoting obsolete/prototype controls.
    assert "Propose Child Assignments" in menu_source
    assert "Decomposition Proposal" in menu_source or "Proposal" in menu_source

    assert "Primary Workflow" in left_rail_source
    assert 'text="Propose Child Assignments"' in left_rail_source
    assert 'text="Open Proposal Review"' in left_rail_source

    obsolete_direct_buttons = [
        'text="Add Triad"',
        'text="Add Agent Node"',
        'text="Link Selected"',
        'text="Assign Triad to Objective"',
        'text="New Scoped Task"',
        'text="Task / Checkpoint Window"',
        'text="Run Active Task"',
        'text="Approve Task"',
        'text="Revise Task"',
        'text="Block Task"',
    ]

    for obsolete in obsolete_direct_buttons:
        assert obsolete not in left_rail_source, (
            f"Default ObjectiveTree left rail should not directly expose {obsolete}"
        )

    assert "Legacy / Prototype Tools" in left_rail_source

    print("PASS: menu_has_decomposition_proposal_entry_points_without_left_rail_clutter")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.4+ PROPOSAL REVIEW UI PREVIEW TESTS")
    print("=" * 80)
    print()

    test_build_decomposition_proposal_preview_does_not_create_live_parent_state()
    test_mark_preview_reviewed_marks_status_without_live_mutation()
    test_reject_preview_marks_status_without_live_mutation()
    test_proposal_review_window_source_exposes_current_review_controls()
    test_proposal_review_text_describes_boundaries_and_current_flow()
    test_menu_has_decomposition_proposal_entry_points_without_left_rail_clutter()

    print("=" * 80)
    print("ALL V4.11.4+ PROPOSAL REVIEW UI PREVIEW TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()