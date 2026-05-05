from __future__ import annotations

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_ACTIVE,
    CHILD_ASSIGNMENT_STATUS_BLOCKED,
    CHILD_ASSIGNMENT_STATUS_COMPLETE,
    CHILD_ASSIGNMENT_STATUS_PROPOSED,
    CHILD_ASSIGNMENT_STATUS_READY,
    CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
    PARENT_ORCHESTRATION_STATUS_ACTIVE,
    PARENT_ORCHESTRATION_STATUS_BLOCKED,
    PARENT_ORCHESTRATION_STATUS_COMPLETE,
    PARENT_ORCHESTRATION_STATUS_DRAFT,
    add_child_work_assignment,
    attach_output_artifact_path_to_child_assignment,
    attach_runtime_task_ref_to_child_assignment,
    block_child_assignment,
    create_parent_orchestration_unit,
    format_child_work_assignment,
    format_parent_orchestration_unit,
    format_parent_orchestration_validation_result,
    get_child_assignment,
    get_child_assignment_refs,
    get_child_assignments_by_status,
    transition_child_assignment_status,
    transition_parent_orchestration_status,
    validate_parent_orchestration_unit,
)


# ============================================================
# PROJECT CRANKSHAFT V4.10
# PARENT ORCHESTRATION SKELETON SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove a parent orchestration unit can exist above the current worker triad.
# - Prove child assignments can be created under the parent.
# - Prove child assignment state transitions work.
# - Prove validation catches broken child assignment structure.
# - Prove runtime task refs and output artifact paths can be attached later.
#
# Boundary:
# - No Microcycle execution.
# - No RuntimeTask bridge yet.
# - No multi-triad runtime.
# - No autonomous routing.
# - No topology mutation.
# - No objective tree mutation.
# - No UI wiring.


def build_book_parent_unit():
    parent = create_parent_orchestration_unit(
        label="Novel Concept Parent Unit",
        parent_objective_ref="objective_write_short_fantasy_novel_concept_package",
        notes=(
            "Coordinate child assignments for a short fantasy novel concept package. "
            "Current live triad remains the child worker unit."
        ),
    )

    return parent


def add_book_child_assignments(parent):
    assignments = [
        (
            "Create premise and genre definition",
            "objective_premise_genre",
            "Define the premise, genre, audience promise, and tonal lane.",
        ),
        (
            "Create protagonist profile",
            "objective_protagonist_profile",
            "Create one protagonist profile with motivation, weakness, and arc seed.",
        ),
        (
            "Create antagonist profile",
            "objective_antagonist_profile",
            "Create one antagonist profile with pressure, goal, and thematic opposition.",
        ),
        (
            "Create setting seed",
            "objective_setting_seed",
            "Create a compact world/setting seed with constraints and story pressure.",
        ),
        (
            "Create act structure",
            "objective_act_structure",
            "Outline the major act movements without drafting the whole book.",
        ),
        (
            "Draft first scene outline",
            "objective_first_scene_outline",
            "Draft one first-scene outline with goal, conflict, and handoff notes.",
        ),
        (
            "Review continuity across accepted outputs",
            "objective_continuity_review",
            "Review accepted child outputs for consistency and contradictions.",
        ),
    ]

    created = []

    for label, objective_ref, instructions in assignments:
        assignment = add_child_work_assignment(
            parent,
            label=label,
            objective_ref=objective_ref,
            runtime_target_ref="triad_001",
            instructions=instructions,
            scope_notes=(
                "V4.10 first pass: this child assignment is structure-only until "
                "the RuntimeTask bridge is added."
            ),
        )
        created.append(assignment)

    return created


def assert_parent_valid(parent, *, label: str) -> None:
    result = validate_parent_orchestration_unit(parent)

    assert result.is_valid, (
        f"{label}: expected parent orchestration valid, "
        f"warnings={result.warning_flags}"
    )

    print(f"PASS: {label}")
    print(format_parent_orchestration_unit(parent))
    print()
    print(format_parent_orchestration_validation_result(result))
    print()


def test_create_parent_orchestration_unit() -> None:
    parent = build_book_parent_unit()

    assert parent.parent_unit_id
    assert parent.label == "Novel Concept Parent Unit"
    assert parent.parent_objective_ref == (
        "objective_write_short_fantasy_novel_concept_package"
    )
    assert parent.status == PARENT_ORCHESTRATION_STATUS_DRAFT
    assert parent.child_assignments == []

    assert_parent_valid(parent, label="create_parent_orchestration_unit")


def test_add_child_work_assignments_under_parent() -> None:
    parent = build_book_parent_unit()
    assignments = add_book_child_assignments(parent)

    assert len(assignments) == 7
    assert len(parent.child_assignments) == 7

    refs = get_child_assignment_refs(parent)

    assert len(refs) == 7
    assert assignments[0].assignment_id in refs

    protagonist_assignments = [
        assignment
        for assignment in parent.child_assignments
        if assignment.label == "Create protagonist profile"
    ]

    assert len(protagonist_assignments) == 1
    assert protagonist_assignments[0].runtime_target_ref == "triad_001"
    assert protagonist_assignments[0].status == CHILD_ASSIGNMENT_STATUS_PROPOSED

    assert_parent_valid(parent, label="add_child_work_assignments_under_parent")


def test_child_assignment_lookup_and_status_filtering() -> None:
    parent = build_book_parent_unit()
    assignments = add_book_child_assignments(parent)

    first = assignments[0]

    found = get_child_assignment(parent, first.assignment_id)

    assert found is first

    proposed = get_child_assignments_by_status(
        parent,
        CHILD_ASSIGNMENT_STATUS_PROPOSED,
    )

    assert len(proposed) == 7

    transition_child_assignment_status(
        parent,
        first.assignment_id,
        CHILD_ASSIGNMENT_STATUS_READY,
        reason="Operator marked first child assignment ready.",
    )

    ready = get_child_assignments_by_status(
        parent,
        CHILD_ASSIGNMENT_STATUS_READY,
    )

    proposed_after = get_child_assignments_by_status(
        parent,
        CHILD_ASSIGNMENT_STATUS_PROPOSED,
    )

    assert ready == [first]
    assert len(proposed_after) == 6

    assert_parent_valid(parent, label="child_assignment_lookup_and_status_filtering")


def test_child_assignment_lifecycle_to_complete() -> None:
    parent = build_book_parent_unit()
    assignments = add_book_child_assignments(parent)

    assignment = assignments[1]

    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_READY,
        reason="Operator selected protagonist profile as next child work.",
    )

    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        reason="Child assignment is now active.",
    )

    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
        reason="Child output is waiting for operator review.",
    )

    attach_runtime_task_ref_to_child_assignment(
        parent,
        assignment.assignment_id,
        runtime_task_ref="runtime_task_fake_protagonist_profile",
    )

    attach_output_artifact_path_to_child_assignment(
        parent,
        assignment.assignment_id,
        accepted_output_artifact_path=(
            "runtime_task_outputs/create_protagonist_profile__runtime_task_fake.md"
        ),
    )

    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_COMPLETE,
        reason="Operator approved accepted output.",
    )

    assert assignment.status == CHILD_ASSIGNMENT_STATUS_COMPLETE
    assert assignment.runtime_task_ref == "runtime_task_fake_protagonist_profile"
    assert "create_protagonist_profile" in assignment.accepted_output_artifact_path
    assert len(assignment.state_history) == 4

    assert_parent_valid(parent, label="child_assignment_lifecycle_to_complete")

    print(format_child_work_assignment(assignment))
    print()


def test_invalid_child_transition_is_rejected() -> None:
    parent = build_book_parent_unit()
    assignments = add_book_child_assignments(parent)

    assignment = assignments[0]

    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_READY,
        reason="Ready.",
    )

    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        reason="Active.",
    )

    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
        reason="Review pending.",
    )

    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_COMPLETE,
        reason="Complete.",
    )

    try:
        transition_child_assignment_status(
            parent,
            assignment.assignment_id,
            CHILD_ASSIGNMENT_STATUS_ACTIVE,
            reason="This should fail.",
        )
    except ValueError as exc:
        assert "Invalid child assignment transition" in str(exc)
        print("PASS: invalid_child_transition_is_rejected")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected complete -> active child transition to fail.")


def test_blocked_child_assignment_can_be_reopened() -> None:
    parent = build_book_parent_unit()
    assignments = add_book_child_assignments(parent)

    assignment = assignments[2]

    block_child_assignment(
        parent,
        assignment.assignment_id,
        blocked_reason="Need operator clarification on antagonist pressure.",
    )

    assert assignment.status == CHILD_ASSIGNMENT_STATUS_BLOCKED
    assert "antagonist pressure" in assignment.blocked_reason

    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_READY,
        reason="Operator clarified the antagonist pressure.",
    )

    assert assignment.status == CHILD_ASSIGNMENT_STATUS_READY

    assert_parent_valid(parent, label="blocked_child_assignment_can_be_reopened")


def test_parent_status_lifecycle() -> None:
    parent = build_book_parent_unit()

    assert parent.status == PARENT_ORCHESTRATION_STATUS_DRAFT

    transition_parent_orchestration_status(
        parent,
        PARENT_ORCHESTRATION_STATUS_ACTIVE,
        reason="Operator activates parent orchestration unit.",
    )

    assert parent.status == PARENT_ORCHESTRATION_STATUS_ACTIVE

    transition_parent_orchestration_status(
        parent,
        PARENT_ORCHESTRATION_STATUS_COMPLETE,
        reason="All child work accepted for this first pass.",
    )

    assert parent.status == PARENT_ORCHESTRATION_STATUS_COMPLETE

    try:
        transition_parent_orchestration_status(
            parent,
            PARENT_ORCHESTRATION_STATUS_ACTIVE,
            reason="This should fail.",
        )
    except ValueError as exc:
        assert "Invalid parent orchestration transition" in str(exc)
        print("PASS: parent_status_lifecycle")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected complete -> active parent transition to fail.")


def test_parent_can_be_blocked_and_reopened() -> None:
    parent = build_book_parent_unit()

    transition_parent_orchestration_status(
        parent,
        PARENT_ORCHESTRATION_STATUS_BLOCKED,
        reason="Parent objective is missing operator constraints.",
    )

    assert parent.status == PARENT_ORCHESTRATION_STATUS_BLOCKED

    transition_parent_orchestration_status(
        parent,
        PARENT_ORCHESTRATION_STATUS_ACTIVE,
        reason="Operator added constraints.",
    )

    assert parent.status == PARENT_ORCHESTRATION_STATUS_ACTIVE

    assert_parent_valid(parent, label="parent_can_be_blocked_and_reopened")


def test_validation_catches_broken_child_assignment() -> None:
    parent = build_book_parent_unit()
    assignments = add_book_child_assignments(parent)

    broken = assignments[0]
    broken.parent_unit_ref = "wrong_parent"
    broken.objective_ref = ""
    broken.runtime_target_ref = ""
    broken.instructions = ""
    broken.status = "nonsense_status"

    result = validate_parent_orchestration_unit(parent)

    assert not result.is_valid
    assert "child_parent_ref_mismatch" in result.warning_flags
    assert "child_missing_objective_ref" in result.warning_flags
    assert "child_missing_runtime_target_ref" in result.warning_flags
    assert "child_missing_instructions" in result.warning_flags
    assert "unsupported_child_assignment_status" in result.warning_flags

    print("PASS: validation_catches_broken_child_assignment")
    print(format_parent_orchestration_validation_result(result))
    print()


def test_validation_catches_duplicate_assignment_ids() -> None:
    parent = build_book_parent_unit()
    assignments = add_book_child_assignments(parent)

    assignments[1].assignment_id = assignments[0].assignment_id

    result = validate_parent_orchestration_unit(parent)

    assert not result.is_valid
    assert "duplicate_child_assignment_ids" in result.warning_flags

    print("PASS: validation_catches_duplicate_assignment_ids")
    print(format_parent_orchestration_validation_result(result))
    print()


def test_formatter_shows_book_branching_structure() -> None:
    parent = build_book_parent_unit()
    add_book_child_assignments(parent)

    text = format_parent_orchestration_unit(parent)

    assert "Novel Concept Parent Unit" in text
    assert "Total Children: 7" in text
    assert "Create protagonist profile" in text
    assert "Review continuity across accepted outputs" in text
    assert "triad_001" in text

    print("PASS: formatter_shows_book_branching_structure")
    print(text)
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.10 PARENT ORCHESTRATION SKELETON SMOKE TESTS")
    print("=" * 80)
    print()

    test_create_parent_orchestration_unit()
    test_add_child_work_assignments_under_parent()
    test_child_assignment_lookup_and_status_filtering()
    test_child_assignment_lifecycle_to_complete()
    test_invalid_child_transition_is_rejected()
    test_blocked_child_assignment_can_be_reopened()
    test_parent_status_lifecycle()
    test_parent_can_be_blocked_and_reopened()
    test_validation_catches_broken_child_assignment()
    test_validation_catches_duplicate_assignment_ids()
    test_formatter_shows_book_branching_structure()

    print("=" * 80)
    print("ALL V4.10 PARENT ORCHESTRATION SKELETON SMOKE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()