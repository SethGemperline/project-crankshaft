from __future__ import annotations

import inspect
from types import SimpleNamespace

from microcycle import build_demo_microcycle
from ui_shell import CrankshaftUIShell
from objective_decomposer import validate_decomposition_proposal_model


# ============================================================
# PROJECT CRANKSHAFT V4.11.4
# PROPOSAL REVIEW UI PREVIEW TESTS
# ============================================================
#
# Purpose:
# - Prove the UI can build and hold a decomposition proposal preview.
# - Prove the proposal review UI exposes proposal review controls.
# - Prove approve/reject preview controls do not create live parent state.
# - Prove the proposal review text includes children, dependency, context,
#   revision policy, and protected boundaries.
#
# Boundary:
# - No Tk window construction.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.
# - No proposal approval bridge yet.


def make_shell_stub():
    return SimpleNamespace(
        cycle=build_demo_microcycle(),
        latest_decomposition_proposal=None,
        latest_decomposition_proposal_validation=None,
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


def test_approve_preview_marks_status_without_live_mutation() -> None:
    shell = make_shell_stub()

    CrankshaftUIShell.build_decomposition_proposal_for_current_job(shell)
    proposal = shell.latest_decomposition_proposal

    assert proposal.proposal_status == "draft"

    CrankshaftUIShell.approve_current_decomposition_proposal_preview(shell)

    assert proposal.proposal_status == "approved_preview_only"
    assert shell.parent_orchestration_unit is None
    assert shell.runtime_tasks == []
    assert shell.active_runtime_task is None

    print("PASS: approve_preview_marks_status_without_live_mutation")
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


def test_proposal_review_window_source_exposes_review_controls() -> None:
    source = inspect.getsource(CrankshaftUIShell.open_decomposition_proposal_window)

    assert 'text="Build / Refresh Proposal"' in source
    assert 'text="Approve Proposal Preview"' in source
    assert 'text="Reject Proposal"' in source
    assert 'text="Refresh"' in source

    assert "create_parent_orchestration_unit" not in source
    assert "add_child_work_assignment" not in source
    assert "create_runtime_task" not in source

    print("PASS: proposal_review_window_source_exposes_review_controls")
    print()


def test_proposal_review_text_describes_boundaries_and_sections() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._format_decomposition_proposal_window_content
    )

    assert "V4.11.5 proposal review and parent-assignment approval bridge." in source
    assert "approve a valid proposal into a ParentOrchestrationUnit" in source

    assert "Does not create RuntimeTasks." in source
    assert "Does not mutate ObjectiveTree." in source
    assert "Does not mutate RuntimeTopology." in source
    assert "Does not execute proposed children." in source
    assert "Does not redraw the center map." in source
    assert "Does not approve child outputs." in source

    assert "format_decomposition_proposal_validation_result" in source
    assert "format_decomposition_parent_approval_result" in source
    assert "format_objective_decomposition_proposal" in source
    assert "approve into parent assignments" in source
    assert "Parent Orchestration window" in source

    print("PASS: proposal_review_text_describes_boundaries_and_sections")
    print()


def test_menu_has_decomposition_proposal_entry_points_without_left_rail_clutter() -> None:
    left_rail_source = inspect.getsource(CrankshaftUIShell._build_left_rail)
    menu_source = inspect.getsource(CrankshaftUIShell._build_menu_strip)

    assert 'label="Propose Child Assignments..."' in menu_source
    assert 'label="Decomposition Proposal"' in menu_source

    assert 'text="Propose Child Assignments"' not in left_rail_source

    print("PASS: menu_has_decomposition_proposal_entry_points_without_left_rail_clutter")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.4 PROPOSAL REVIEW UI PREVIEW TESTS")
    print("=" * 80)
    print()

    test_build_decomposition_proposal_preview_does_not_create_live_parent_state()
    test_approve_preview_marks_status_without_live_mutation()
    test_reject_preview_marks_status_without_live_mutation()
    test_proposal_review_window_source_exposes_review_controls()
    test_proposal_review_text_describes_boundaries_and_sections()
    test_menu_has_decomposition_proposal_entry_points_without_left_rail_clutter()

    print("=" * 80)
    print("ALL V4.11.4 PROPOSAL REVIEW UI PREVIEW TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()