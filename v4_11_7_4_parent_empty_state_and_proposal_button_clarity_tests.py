from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.11.7.4
# PARENT EMPTY-STATE + PROPOSAL BUTTON CLARITY TESTS
# ============================================================
#
# Purpose:
# - Prove stale Create Demo Parent empty-state guidance is gone.
# - Prove proposal review buttons use clearer wording.
# - Prove preview review is distinguished from forming parent assignments.
#
# Boundary:
# - No backend behavior change.
# - No Tk window construction.
# - No RuntimeTask execution.
# - No ObjectiveTree or RuntimeTopology mutation.


def test_parent_empty_state_no_longer_references_create_demo_parent() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._format_parent_orchestration_window_content
    )

    assert "Create Demo Parent" not in source
    assert "NO PARENT ORCHESTRATION UNIT" in source
    assert "File -> New Objective / Job..." in source
    assert "File -> Propose Child Assignments..." in source
    assert "View -> Decomposition Proposal" in source
    assert "Form Parent Assignments" in source
    assert "Run Next Ready Child" in source
    assert "Approve + Complete Child" in source

    print("PASS: parent_empty_state_no_longer_references_create_demo_parent")
    print()


def test_proposal_review_buttons_use_clearer_labels() -> None:
    source = inspect.getsource(CrankshaftUIShell.open_decomposition_proposal_window)

    # V4.11.7.4 originally clarified proposal-review button labels.
    # V5.3.2 further reframes Proposal Review as an editor/review surface,
    # with lifecycle actions owned by the main Workflow tab or routed through
    # the same safe workflow wrappers.
    assert 'text="Save Proposal Edits"' in source

    assert 'text="Mark Reviewed"' in source
    assert "command=self.approve_current_decomposition_proposal_preview" in source

    assert 'text="Reject Proposal"' in source
    assert 'text="Refresh"' in source

    assert "Proposal Review is an editor/review surface" in source
    assert "Use the main Workflow tab for lifecycle actions" in source
    assert "Workflow Shortcuts" in source

    assert 'text="Preview ObjectiveTree Nodes"' in source
    assert "command=self._main_workflow_preview_objective_tree_nodes" in source

    assert 'text="Apply Preview to ObjectiveTree"' in source
    assert "command=self._main_workflow_apply_preview_to_objective_tree" in source

    assert 'text="Form Parent Assignments"' in source
    assert "command=self._main_workflow_form_parent_assignments" in source

    assert 'text="Link ObjectiveTree to Parent Assignments"' in source
    assert "command=self._main_workflow_link_objective_tree_to_parent_assignments" in source

    # Old direct lifecycle wiring should not be the Proposal Review path anymore.
    forbidden_direct_commands = [
        "command=self.preview_current_decomposition_proposal_as_objective_tree",
        "command=self.apply_current_objective_tree_preview_to_objective_tree",
        "command=self.approve_current_decomposition_proposal_into_parent_assignments",
        "command=self.link_current_objective_tree_to_parent_assignments",
    ]

    for forbidden in forbidden_direct_commands:
        assert forbidden not in source, forbidden

    print("PASS: proposal_review_buttons_use_clearer_labels")
    print()


def test_proposal_review_text_distinguishes_preview_from_mutation() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    # V5.3.2 reframes Proposal Review as an editor/review surface.
    # The old "mark preview reviewed" wording became "Mark Reviewed".
    assert "proposal editor/review surface" in source.lower()
    assert "main workflow tab owns lifecycle actions" in source.lower()

    assert "preview tree nodes" in source.lower()
    assert "apply preview" in source.lower()
    assert "form parent assignments" in source.lower()
    assert "link tree + assignments" in source.lower()

    assert "mark reviewed" in source.lower()
    assert "mark reviewed records operator review status only" in source.lower()

    assert "does not create runtimetasks" in source.lower()
    assert "does not mutate runtimetopology" in source.lower()
    assert "does not execute proposed children" in source.lower()
    assert "does not approve child outputs" in source.lower()

    print("PASS: proposal_review_text_distinguishes_preview_from_mutation")
    print()


def test_preview_review_method_no_longer_claims_live_approval() -> None:
    source = inspect.getsource(
        CrankshaftUIShell.approve_current_decomposition_proposal_preview
    )

    assert "marked proposal preview reviewed" in source.lower()
    assert "No live parent/child mutation performed." in source
    assert "Approved proposal preview" not in source

    print("PASS: preview_review_method_no_longer_claims_live_approval")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.7.4 PARENT EMPTY-STATE + PROPOSAL BUTTON CLARITY TESTS")
    print("=" * 80)
    print()

    test_parent_empty_state_no_longer_references_create_demo_parent()
    test_proposal_review_buttons_use_clearer_labels()
    test_proposal_review_text_distinguishes_preview_from_mutation()
    test_preview_review_method_no_longer_claims_live_approval()

    print("=" * 80)
    print("ALL V4.11.7.4 PARENT EMPTY-STATE + PROPOSAL BUTTON CLARITY TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()