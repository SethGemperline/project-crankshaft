from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_decomposer import (
    build_objective_decomposition_proposal,
    validate_decomposition_proposal_model,
)

from decomposition_parent_bridge import (
    approve_decomposition_proposal_into_parent_assignments,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.11.10
# EDITABLE PROPOSAL REVIEW SURFACE TESTS
# ============================================================
#
# Purpose:
# - Prove the proposal review UI has editable child proposal blocks.
# - Prove editable child fields can update the in-memory proposal draft.
# - Prove edited proposal fields are used when forming parent assignments.
# - Prove preview/review still does not create live parent state.
#
# Boundary:
# - No Tk window construction.
# - No recursive ObjectiveTree editor.
# - No RuntimeTask creation.
# - No child execution.
# - No RuntimeTopology mutation.


def build_sample_proposal():
    return build_objective_decomposition_proposal(
        objective_label="Design a floating balcony garden system",
        objective_description=(
            "Create a practical concept for a renter-friendly modular balcony garden."
        ),
        artifact_target="Floating balcony garden concept plan",
        constraints="Keep it lightweight, safe, renter-friendly, and easy to remove.",
        notes="V4.11.10 editable proposal test.",
    )


def make_shell_stub_with_proposal():
    return attach_editable_proposal_helpers(
        SimpleNamespace(
            latest_decomposition_proposal=build_sample_proposal(),
            latest_decomposition_proposal_validation=None,
            decomposition_child_editor_widgets={},
            parent_orchestration_unit=None,
            runtime_tasks=[],
            active_runtime_task=None,
            _append_drawer_line=lambda message: None,
            refresh_decomposition_proposal_window=lambda: None,
            refresh_views=lambda message: None,
        )
    )

def attach_editable_proposal_helpers(shell):
    shell._split_dependency_editor_text = (
        lambda value: CrankshaftUIShell._split_dependency_editor_text(
            shell,
            value,
        )
    )

    return shell

def test_proposal_review_window_contains_editable_surface_controls() -> None:
    window_source = inspect.getsource(
        CrankshaftUIShell.open_decomposition_proposal_window
    )
    class_source = inspect.getsource(CrankshaftUIShell)

    assert "Editable Proposed Children" in window_source
    assert "decomposition_proposal_editor_canvas" in window_source
    assert "decomposition_proposal_editor_frame" in window_source

    # This field may be initialized/used outside the window-construction method,
    # so check the full class source rather than only open_decomposition_proposal_window.
    assert "decomposition_child_editor_widgets" in class_source

    assert 'text="Regenerate Proposal"' in window_source
    assert 'text="Save Proposal Edits"' in window_source

    # V5.3.2 renamed this from "Mark Preview Reviewed" because Proposal Review
    # is now an editor/review surface, not the main lifecycle cockpit.
    assert 'text="Mark Reviewed"' in window_source
    assert "command=self.approve_current_decomposition_proposal_preview" in window_source

    assert 'text="Reject Proposal"' in window_source
    assert 'text="Refresh"' in window_source

    # V5.3.2 keeps lifecycle shortcuts, but routes them through the same safe
    # main Workflow wrappers rather than direct fragile window paths.
    assert "Workflow Shortcuts" in window_source
    assert "command=self._main_workflow_preview_objective_tree_nodes" in window_source
    assert "command=self._main_workflow_apply_preview_to_objective_tree" in window_source
    assert "command=self._main_workflow_form_parent_assignments" in window_source
    assert (
        "command=self._main_workflow_link_objective_tree_to_parent_assignments"
        in window_source
    )

    print("PASS: proposal_review_window_contains_editable_surface_controls")
    print()

def test_editable_proposal_helper_methods_exist() -> None:
    assert hasattr(CrankshaftUIShell, "_apply_decomposition_proposal_editor_values")
    assert hasattr(CrankshaftUIShell, "_sync_decomposition_proposal_edits_from_widgets")
    assert hasattr(CrankshaftUIShell, "save_decomposition_proposal_editor_edits")
    assert hasattr(CrankshaftUIShell, "_render_decomposition_proposal_editor")
    assert hasattr(CrankshaftUIShell, "_dependency_text_for_child")

    print("PASS: editable_proposal_helper_methods_exist")
    print()


def test_apply_editor_values_updates_in_memory_proposal_child_fields() -> None:
    shell = make_shell_stub_with_proposal()
    proposal = shell.latest_decomposition_proposal
    child = proposal.proposed_children[0]

    CrankshaftUIShell._apply_decomposition_proposal_editor_values(
        shell,
        {
            child.proposed_child_id: {
                "label": "Edited Balcony Requirements",
                "description": "Edited description for balcony requirements.",
                "instructions": "Edited instructions for the first child.",
                "artifact_target": "Edited requirements artifact",
                "scope_notes": "Edited scope notes.",
                "context_policy_notes": "Edited context notes.",
                "dependencies": "",
            }
        },
    )

    edited_child = proposal.proposed_children[0]

    assert edited_child.label == "Edited Balcony Requirements"
    assert edited_child.description == "Edited description for balcony requirements."
    assert edited_child.instructions == "Edited instructions for the first child."
    assert edited_child.suggested_artifact_target == "Edited requirements artifact"
    assert edited_child.scope_notes == "Edited scope notes."
    assert edited_child.context_policy_notes == "Edited context notes."

    validation = validate_decomposition_proposal_model(proposal)

    assert validation.is_valid, validation.warning_flags

    print("PASS: apply_editor_values_updates_in_memory_proposal_child_fields")
    print()


def test_apply_editor_values_resolves_dependency_labels() -> None:
    shell = make_shell_stub_with_proposal()
    proposal = shell.latest_decomposition_proposal

    first_child = proposal.proposed_children[0]
    second_child = proposal.proposed_children[1]

    CrankshaftUIShell._apply_decomposition_proposal_editor_values(
        shell,
        {
            first_child.proposed_child_id: {
                "label": "Edited First Child",
                "dependencies": "",
            },
            second_child.proposed_child_id: {
                "label": "Edited Second Child",
                "dependencies": "Edited First Child",
            },
        },
    )

    assert proposal.proposed_children[1].suggested_dependency_refs == [
        proposal.proposed_children[0].proposed_child_id
    ]

    dependency_records = proposal.dependency_plan.records
    matching = [
        record
        for record in dependency_records
        if record.dependent_child_ref == proposal.proposed_children[1].proposed_child_id
    ]

    assert matching
    assert matching[0].depends_on_child_refs == [
        proposal.proposed_children[0].proposed_child_id
    ]

    validation = validate_decomposition_proposal_model(proposal)

    assert validation.is_valid, validation.warning_flags

    print("PASS: apply_editor_values_resolves_dependency_labels")
    print()


def test_form_parent_assignments_uses_edited_child_values() -> None:
    shell = make_shell_stub_with_proposal()
    proposal = shell.latest_decomposition_proposal
    child = proposal.proposed_children[0]

    CrankshaftUIShell._apply_decomposition_proposal_editor_values(
        shell,
        {
            child.proposed_child_id: {
                "label": "Edited Live Assignment Label",
                "description": "Edited description for live assignment.",
                "instructions": "Edited live assignment instructions.",
                "artifact_target": "Edited live artifact",
                "scope_notes": "Edited live scope notes.",
                "dependencies": "",
            }
        },
    )

    result = approve_decomposition_proposal_into_parent_assignments(
        proposal=proposal,
        runtime_target_ref="triad_001",
        operator_note="V4.11.10 edited proposal bridge test.",
    )

    parent = result.parent_unit

    assert parent is not None

    matching = [
        assignment
        for assignment in parent.child_assignments
        if assignment.label == "Edited Live Assignment Label"
    ]

    assert matching, "Expected edited child label to appear in live assignment."

    assignment = matching[0]

    assert assignment.instructions == "Edited live assignment instructions."
    assert assignment.scope_notes == "Edited live scope notes."
    assert assignment.metadata["suggested_artifact_target"] == "Edited live artifact"

    print("PASS: form_parent_assignments_uses_edited_child_values")
    print()


def test_mark_preview_reviewed_still_does_not_create_live_parent_state() -> None:
    shell = make_shell_stub_with_proposal()

    shell.latest_decomposition_proposal_validation = validate_decomposition_proposal_model(
        shell.latest_decomposition_proposal
    )

    CrankshaftUIShell.approve_current_decomposition_proposal_preview(shell)

    assert shell.latest_decomposition_proposal.proposal_status == "approved_preview_only"
    assert shell.parent_orchestration_unit is None
    assert shell.runtime_tasks == []
    assert shell.active_runtime_task is None

    print("PASS: mark_preview_reviewed_still_does_not_create_live_parent_state")
    print()


def test_proposal_review_text_mentions_editable_child_fields() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    # V5.3.2 reframes Proposal Review as an editor/review surface while
    # preserving editable proposed-child fields.
    assert "proposal editor/review surface" in source.lower()
    assert "editable proposed children" in source.lower()

    editable_field_terms = [
        "label",
        "description",
        "instructions",
        "artifact",
        "scope",
        "dependencies",
    ]

    for term in editable_field_terms:
        assert term in source.lower(), term

    assert "Save Proposal Edits" in source
    assert "Mark Reviewed" in source
    assert "Reject Proposal" in source

    print("PASS: proposal_review_text_mentions_editable_child_fields")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.10 EDITABLE PROPOSAL REVIEW SURFACE TESTS")
    print("=" * 80)
    print()

    test_proposal_review_window_contains_editable_surface_controls()
    test_editable_proposal_helper_methods_exist()
    test_apply_editor_values_updates_in_memory_proposal_child_fields()
    test_apply_editor_values_resolves_dependency_labels()
    test_form_parent_assignments_uses_edited_child_values()
    test_mark_preview_reviewed_still_does_not_create_live_parent_state()
    test_proposal_review_text_mentions_editable_child_fields()

    print("=" * 80)
    print("ALL V4.11.10 EDITABLE PROPOSAL REVIEW SURFACE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()