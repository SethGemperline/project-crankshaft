from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_decomposer import (
    build_objective_decomposition_proposal,
    validate_decomposition_proposal_model,
)

from parent_dependency import (
    DEPENDENCY_METADATA_KEY,
    build_parent_dependency_plan,
    get_child_assignment_dependency_refs,
)

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_PROPOSED,
    CHILD_ASSIGNMENT_STATUS_READY,
    validate_parent_orchestration_unit,
)

from decomposition_parent_bridge import (
    DECOMPOSITION_PARENT_BRIDGE_VERSION,
    approve_decomposition_proposal_into_parent_assignments,
    format_decomposition_parent_approval_result,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.11.5
# APPROVE PROPOSAL INTO PARENT ASSIGNMENTS TESTS
# ============================================================
#
# Purpose:
# - Prove an approved proposal can create a ParentOrchestrationUnit.
# - Prove proposed children become ChildWorkAssignments.
# - Prove dependency refs transfer from proposed-child IDs to assignment IDs.
# - Prove context/revision policy metadata transfers to parent metadata.
# - Prove rejected proposals do not mutate parent state.
# - Prove no RuntimeTasks, ObjectiveTree mutation, or RuntimeTopology mutation
#   happen in this bridge.
#
# Boundary:
# - No child execution.
# - No RuntimeTask creation.
# - No parent synthesis.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.
# - No center map redraw.


def build_waterslide_proposal():
    proposal = build_objective_decomposition_proposal(
        objective_label="Build a Backyard Waterslide Concept",
        objective_description=(
            "Create a practical backyard waterslide concept for a family summer project. "
            "Include layout, safety, materials, setup steps, and review criteria."
        ),
        artifact_target="Backyard waterslide concept plan",
        constraints=(
            "Keep it realistic, temporary, low-cost, and safe. Do not design a "
            "commercial waterpark or unsafe ramp."
        ),
        notes="V4.11.5 approval bridge test proposal.",
    )

    validation = validate_decomposition_proposal_model(proposal)
    assert validation.is_valid, validation.warning_flags

    return proposal


def test_approved_proposal_creates_parent_and_child_assignments() -> None:
    proposal = build_waterslide_proposal()

    result = approve_decomposition_proposal_into_parent_assignments(
        proposal=proposal,
        runtime_target_ref="triad_001",
        operator_note="Operator approved waterslide proposal.",
    )

    parent = result.parent_unit

    assert parent is not None
    assert result.bridge_version == DECOMPOSITION_PARENT_BRIDGE_VERSION
    assert result.created_child_count == len(proposal.proposed_children)
    assert len(parent.child_assignments) == len(proposal.proposed_children)
    assert result.parent_validation_valid

    assert parent.metadata["proposal_id"] == proposal.proposal_id
    assert parent.metadata["context_policy"] is not None
    assert parent.metadata["revision_policy"] is not None
    assert parent.metadata["source"] == DECOMPOSITION_PARENT_BRIDGE_VERSION

    assert proposal.proposal_status == "approved_parent_assignments_created"

    for child in proposal.proposed_children:
        assignment_ref = result.child_ref_map[child.proposed_child_id]
        matching = [
            assignment
            for assignment in parent.child_assignments
            if assignment.assignment_id == assignment_ref
        ]

        assert len(matching) == 1

        assignment = matching[0]

        assert assignment.parent_unit_ref == parent.parent_unit_id
        assert assignment.label == child.label
        assert assignment.runtime_target_ref == "triad_001"
        assert assignment.instructions
        assert assignment.scope_notes
        assert assignment.runtime_task_ref is None
        assert not assignment.accepted_output_artifact_path
        assert assignment.metadata["proposal_id"] == proposal.proposal_id
        assert assignment.metadata["proposed_child_id"] == child.proposed_child_id

    validation = validate_parent_orchestration_unit(parent)

    assert validation.is_valid, validation.warning_flags

    print("PASS: approved_proposal_creates_parent_and_child_assignments")
    print(format_decomposition_parent_approval_result(result))
    print()


def test_dependency_refs_transfer_to_child_assignments() -> None:
    proposal = build_waterslide_proposal()

    result = approve_decomposition_proposal_into_parent_assignments(
        proposal=proposal,
        runtime_target_ref="triad_001",
    )

    parent = result.parent_unit
    plan = build_parent_dependency_plan(parent)

    assert parent is not None
    assert plan.dependency_cycles == []
    assert result.dependency_cycles == []
    assert result.dependency_record_count > 0
    assert result.child_ref_map

    proposed_ref_to_assignment_ref = result.child_ref_map

    for record in proposal.dependency_plan.records:
        assignment_ref = proposed_ref_to_assignment_ref[record.dependent_child_ref]
        assignment = next(
            candidate
            for candidate in parent.child_assignments
            if candidate.assignment_id == assignment_ref
        )

        actual_dependency_refs = get_child_assignment_dependency_refs(assignment)
        expected_dependency_refs = [
            proposed_ref_to_assignment_ref[dependency_ref]
            for dependency_ref in record.depends_on_child_refs
        ]

        assert actual_dependency_refs == expected_dependency_refs

    root_assignments = [
        assignment
        for assignment in parent.child_assignments
        if not assignment.metadata.get(DEPENDENCY_METADATA_KEY, [])
    ]

    assert root_assignments
    assert all(
        assignment.status == CHILD_ASSIGNMENT_STATUS_READY
        for assignment in root_assignments
    )

    dependent_assignments = [
        assignment
        for assignment in parent.child_assignments
        if assignment.metadata.get(DEPENDENCY_METADATA_KEY, [])
    ]

    assert dependent_assignments
    assert all(
        assignment.status == CHILD_ASSIGNMENT_STATUS_PROPOSED
        for assignment in dependent_assignments
    )

    print("PASS: dependency_refs_transfer_to_child_assignments")
    print()


def test_rejected_proposal_does_not_create_parent_state() -> None:
    proposal = build_waterslide_proposal()
    proposal.proposal_status = "rejected"

    try:
        approve_decomposition_proposal_into_parent_assignments(
            proposal=proposal,
            runtime_target_ref="triad_001",
        )
    except ValueError as exc:
        assert "rejected" in str(exc).lower()
        print("PASS: rejected_proposal_does_not_create_parent_state")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected rejected proposal approval to fail.")


def make_shell_stub_with_proposal():
    return SimpleNamespace(
        latest_decomposition_proposal=build_waterslide_proposal(),
        latest_decomposition_proposal_validation=None,
        latest_decomposition_parent_approval_result=None,
        decomposition_child_editor_widgets={},
        parent_orchestration_unit=None,
        latest_parent_rollup=None,
        latest_parent_dependency_plan=None,
        selected_child_assignment_ref=None,
        runtime_tasks=[],
        active_runtime_task=None,
        _append_drawer_line=lambda message: None,
        refresh_decomposition_proposal_window=lambda: None,
        open_parent_orchestration_window=lambda: None,
        refresh_views=lambda message: None,
    )


def test_ui_approval_bridge_creates_parent_without_runtime_tasks() -> None:
    shell = make_shell_stub_with_proposal()

    CrankshaftUIShell.approve_current_decomposition_proposal_into_parent_assignments(
        shell
    )

    assert shell.parent_orchestration_unit is not None
    assert shell.latest_decomposition_parent_approval_result is not None
    assert shell.latest_parent_rollup is not None
    assert shell.latest_parent_dependency_plan is not None
    assert shell.selected_child_assignment_ref is not None

    assert shell.runtime_tasks == []
    assert shell.active_runtime_task is None

    parent = shell.parent_orchestration_unit

    assert len(parent.child_assignments) == len(
        shell.latest_decomposition_proposal.proposed_children
    )

    print("PASS: ui_approval_bridge_creates_parent_without_runtime_tasks")
    print()


def test_ui_source_exposes_approve_into_parent_assignments_control() -> None:
    window_source = inspect.getsource(CrankshaftUIShell.open_decomposition_proposal_window)
    method_source = inspect.getsource(
        CrankshaftUIShell.approve_current_decomposition_proposal_into_parent_assignments
    )

    assert 'text="Form Parent Assignments"' in window_source
    assert "approve_decomposition_proposal_into_parent_assignments" in method_source
    assert "build_parent_orchestration_rollup" in method_source
    assert "select_next_dependency_ready_child_assignment" in method_source

    assert "create_runtime_task" not in method_source
    assert "execute_runtime_task_with_microcycle" not in method_source
    assert "build_runtime_topology_from_cycle" not in method_source
    assert "build_objective_tree_from_cycle" not in method_source

    print("PASS: ui_source_exposes_approve_into_parent_assignments_control")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.5 APPROVE PROPOSAL INTO PARENT ASSIGNMENTS TESTS")
    print("=" * 80)
    print()

    test_approved_proposal_creates_parent_and_child_assignments()
    test_dependency_refs_transfer_to_child_assignments()
    test_rejected_proposal_does_not_create_parent_state()
    test_ui_approval_bridge_creates_parent_without_runtime_tasks()
    test_ui_source_exposes_approve_into_parent_assignments_control()

    print("=" * 80)
    print("ALL V4.11.5 APPROVE PROPOSAL INTO PARENT ASSIGNMENTS TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()