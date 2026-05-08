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

    assert 'text="Regenerate Proposal"' in source
    assert 'text="Save Proposal Edits"' in source
    assert 'text="Mark Preview Reviewed"' in source
    assert 'text="Form Parent Assignments"' in source
    assert 'text="Reject Proposal"' in source

    assert 'text="Build / Refresh Proposal"' not in source
    assert 'text="Approve Proposal Preview"' not in source
    assert 'text="Approve Into Parent Assignments"' not in source

    print("PASS: proposal_review_buttons_use_clearer_labels")
    print()


def test_proposal_review_text_distinguishes_preview_from_mutation() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._format_decomposition_proposal_window_content
    )

    assert "mark preview reviewed" in source.lower()
    assert "form parent assignments" in source.lower()
    assert "Form Parent Assignments explicitly converts a valid proposal" in source
    assert "ParentOrchestrationUnit with ChildWorkAssignments" in source
    assert "editable proposed child assignments" in source.lower()
    assert "Save Proposal Edits" in source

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