from __future__ import annotations

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_ACTIVE,
    CHILD_ASSIGNMENT_STATUS_BLOCKED,
    CHILD_ASSIGNMENT_STATUS_COMPLETE,
    CHILD_ASSIGNMENT_STATUS_READY,
    CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
    PARENT_ROLLUP_ACTION_MONITOR_ACTIVE_CHILDREN,
    PARENT_ROLLUP_ACTION_PARENT_REVIEW_READY,
    PARENT_ROLLUP_ACTION_PROMOTE_OR_START_NEXT_CHILD,
    PARENT_ROLLUP_ACTION_REVIEW_BLOCKED_CHILDREN,
    PARENT_ROLLUP_ACTION_REVIEW_PENDING_OUTPUTS,
    PARENT_ROLLUP_ACTION_START_READY_CHILD,
    add_child_work_assignment,
    attach_output_artifact_path_to_child_assignment,
    attach_runtime_task_ref_to_child_assignment,
    block_child_assignment,
    build_parent_orchestration_rollup,
    create_parent_orchestration_unit,
    format_child_result_summary,
    format_parent_orchestration_rollup,
    format_parent_orchestration_validation_result,
    record_child_result_summary,
    transition_child_assignment_status,
    validate_parent_orchestration_unit,
)


# ============================================================
# PROJECT CRANKSHAFT V4.10.1
# PARENT ORCHESTRATION ROLLUP SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove child result summaries can be recorded after accepted child work.
# - Prove parent rollups count child assignment states.
# - Prove parent rollups provide compact parent-facing summaries.
# - Prove recommended next operator actions are derived from child state.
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
    specs = [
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

    assignments = []

    for label, objective_ref, instructions in specs:
        assignment = add_child_work_assignment(
            parent,
            label=label,
            objective_ref=objective_ref,
            runtime_target_ref="triad_001",
            instructions=instructions,
            scope_notes=(
                "V4.10.1 rollup test: child assignment is still executed later "
                "through the existing scoped runtime path."
            ),
        )
        assignments.append(assignment)

    return assignments


def complete_assignment_with_summary(
    parent,
    assignment,
    *,
    summary_text: str,
    artifact_path: str,
):
    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_READY,
        reason="Operator marked assignment ready.",
    )

    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        reason="Assignment active.",
    )

    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
        reason="Output waiting for review.",
    )

    attach_runtime_task_ref_to_child_assignment(
        parent,
        assignment.assignment_id,
        runtime_task_ref=f"runtime_task_{assignment.assignment_id[-8:]}",
    )

    attach_output_artifact_path_to_child_assignment(
        parent,
        assignment.assignment_id,
        accepted_output_artifact_path=artifact_path,
    )

    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_COMPLETE,
        reason="Operator approved accepted output.",
    )

    return record_child_result_summary(
        parent,
        assignment.assignment_id,
        summary_text=summary_text,
        artifact_path=artifact_path,
        runtime_task_ref=assignment.runtime_task_ref,
        operator_decision_ref=f"operator_review_{assignment.assignment_id[-8:]}",
    )


def assert_parent_valid(parent, *, label: str) -> None:
    result = validate_parent_orchestration_unit(parent)

    assert result.is_valid, (
        f"{label}: expected parent orchestration valid, "
        f"warnings={result.warning_flags}"
    )

    print(f"PASS: {label}")
    print(format_parent_orchestration_validation_result(result))
    print()


def test_record_child_result_summary_for_complete_assignment() -> None:
    parent = build_book_parent_unit()
    assignments = add_book_child_assignments(parent)

    summary = complete_assignment_with_summary(
        parent,
        assignments[1],
        summary_text=(
            "Protagonist profile accepted: Mara Venn wants the archive key but "
            "must learn to trust others with partial truth."
        ),
        artifact_path="runtime_task_outputs/create_protagonist_profile.md",
    )

    assert summary.result_summary_id
    assert summary.assignment_ref == assignments[1].assignment_id
    assert summary.parent_unit_ref == parent.parent_unit_id
    assert "Mara Venn" in summary.summary_text
    assert assignments[1].result_summary_ref == summary.result_summary_id
    assert len(parent.child_result_summaries) == 1

    assert_parent_valid(
        parent,
        label="record_child_result_summary_for_complete_assignment",
    )

    print(format_child_result_summary(summary))
    print()


def test_rollup_counts_mixed_child_states() -> None:
    parent = build_book_parent_unit()
    assignments = add_book_child_assignments(parent)

    complete_assignment_with_summary(
        parent,
        assignments[0],
        summary_text="Premise accepted: cozy dark-fantasy archive mystery.",
        artifact_path="runtime_task_outputs/premise.md",
    )

    transition_child_assignment_status(
        parent,
        assignments[1].assignment_id,
        CHILD_ASSIGNMENT_STATUS_READY,
        reason="Protagonist assignment queued next.",
    )

    transition_child_assignment_status(
        parent,
        assignments[2].assignment_id,
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        reason="Antagonist assignment currently active.",
    )

    transition_child_assignment_status(
        parent,
        assignments[3].assignment_id,
        CHILD_ASSIGNMENT_STATUS_READY,
        reason="Setting assignment ready.",
    )
    transition_child_assignment_status(
        parent,
        assignments[3].assignment_id,
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        reason="Setting assignment active.",
    )
    transition_child_assignment_status(
        parent,
        assignments[3].assignment_id,
        CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
        reason="Setting output waiting for review.",
    )

    block_child_assignment(
        parent,
        assignments[4].assignment_id,
        blocked_reason="Need operator decision on act count.",
    )

    rollup = build_parent_orchestration_rollup(parent)

    assert rollup.total_child_count == 7
    assert rollup.complete_count == 1
    assert rollup.ready_count == 1
    assert rollup.active_count == 1
    assert rollup.review_pending_count == 1
    assert rollup.blocked_count == 1
    assert rollup.proposed_count == 2
    assert rollup.recommended_next_operator_action == (
        PARENT_ROLLUP_ACTION_REVIEW_BLOCKED_CHILDREN
    )

    print("PASS: rollup_counts_mixed_child_states")
    print(format_parent_orchestration_rollup(rollup))
    print()


def test_rollup_recommends_review_pending_before_active_work() -> None:
    parent = build_book_parent_unit()
    assignments = add_book_child_assignments(parent)

    transition_child_assignment_status(
        parent,
        assignments[0].assignment_id,
        CHILD_ASSIGNMENT_STATUS_READY,
        reason="Ready.",
    )
    transition_child_assignment_status(
        parent,
        assignments[0].assignment_id,
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        reason="Active.",
    )
    transition_child_assignment_status(
        parent,
        assignments[0].assignment_id,
        CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
        reason="Review pending.",
    )

    transition_child_assignment_status(
        parent,
        assignments[1].assignment_id,
        CHILD_ASSIGNMENT_STATUS_READY,
        reason="Ready.",
    )
    transition_child_assignment_status(
        parent,
        assignments[1].assignment_id,
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        reason="Active.",
    )

    rollup = build_parent_orchestration_rollup(parent)

    assert rollup.review_pending_count == 1
    assert rollup.active_count == 1
    assert rollup.recommended_next_operator_action == (
        PARENT_ROLLUP_ACTION_REVIEW_PENDING_OUTPUTS
    )

    print("PASS: rollup_recommends_review_pending_before_active_work")
    print(format_parent_orchestration_rollup(rollup))
    print()


def test_rollup_recommends_monitor_active_work() -> None:
    parent = build_book_parent_unit()
    assignments = add_book_child_assignments(parent)

    transition_child_assignment_status(
        parent,
        assignments[0].assignment_id,
        CHILD_ASSIGNMENT_STATUS_READY,
        reason="Ready.",
    )
    transition_child_assignment_status(
        parent,
        assignments[0].assignment_id,
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        reason="Active.",
    )

    rollup = build_parent_orchestration_rollup(parent)

    assert rollup.active_count == 1
    assert rollup.recommended_next_operator_action == (
        PARENT_ROLLUP_ACTION_MONITOR_ACTIVE_CHILDREN
    )

    print("PASS: rollup_recommends_monitor_active_work")
    print(format_parent_orchestration_rollup(rollup))
    print()


def test_rollup_recommends_start_ready_child() -> None:
    parent = build_book_parent_unit()
    assignments = add_book_child_assignments(parent)

    transition_child_assignment_status(
        parent,
        assignments[0].assignment_id,
        CHILD_ASSIGNMENT_STATUS_READY,
        reason="Ready.",
    )

    rollup = build_parent_orchestration_rollup(parent)

    assert rollup.ready_count == 1
    assert rollup.recommended_next_operator_action == (
        PARENT_ROLLUP_ACTION_START_READY_CHILD
    )

    print("PASS: rollup_recommends_start_ready_child")
    print(format_parent_orchestration_rollup(rollup))
    print()


def test_rollup_recommends_promote_or_start_for_all_proposed() -> None:
    parent = build_book_parent_unit()
    add_book_child_assignments(parent)

    rollup = build_parent_orchestration_rollup(parent)

    assert rollup.proposed_count == 7
    assert rollup.recommended_next_operator_action == (
        PARENT_ROLLUP_ACTION_PROMOTE_OR_START_NEXT_CHILD
    )

    print("PASS: rollup_recommends_promote_or_start_for_all_proposed")
    print(format_parent_orchestration_rollup(rollup))
    print()


def test_rollup_recommends_parent_review_when_all_complete() -> None:
    parent = build_book_parent_unit()
    assignments = add_book_child_assignments(parent)

    for index, assignment in enumerate(assignments, start=1):
        complete_assignment_with_summary(
            parent,
            assignment,
            summary_text=f"Accepted child result {index}: {assignment.label}.",
            artifact_path=f"runtime_task_outputs/child_{index}.md",
        )

    rollup = build_parent_orchestration_rollup(parent)

    assert rollup.total_child_count == 7
    assert rollup.complete_count == 7
    assert rollup.blocked_count == 0
    assert rollup.review_pending_count == 0
    assert rollup.recommended_next_operator_action == (
        PARENT_ROLLUP_ACTION_PARENT_REVIEW_READY
    )

    print("PASS: rollup_recommends_parent_review_when_all_complete")
    print(format_parent_orchestration_rollup(rollup))
    print()


def test_result_summary_requires_complete_child_assignment() -> None:
    parent = build_book_parent_unit()
    assignments = add_book_child_assignments(parent)

    try:
        record_child_result_summary(
            parent,
            assignments[0].assignment_id,
            summary_text="This should fail because child is only proposed.",
            artifact_path="runtime_task_outputs/not_allowed.md",
        )
    except ValueError as exc:
        assert "complete child assignments" in str(exc)
        print("PASS: result_summary_requires_complete_child_assignment")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected incomplete child result summary record to fail.")


def test_validation_catches_broken_result_summary() -> None:
    parent = build_book_parent_unit()
    assignments = add_book_child_assignments(parent)

    summary = complete_assignment_with_summary(
        parent,
        assignments[0],
        summary_text="Premise accepted.",
        artifact_path="runtime_task_outputs/premise.md",
    )

    summary.parent_unit_ref = "wrong_parent"
    summary.assignment_ref = "missing_assignment"
    summary.summary_text = ""
    summary.artifact_path = ""
    summary.status = "nonsense_status"

    result = validate_parent_orchestration_unit(parent)

    assert not result.is_valid
    assert "child_result_parent_ref_mismatch" in result.warning_flags
    assert "child_result_assignment_missing" in result.warning_flags
    assert "child_result_missing_summary_text" in result.warning_flags
    assert "child_result_missing_artifact_path" in result.warning_flags
    assert "unsupported_child_result_summary_status" in result.warning_flags

    print("PASS: validation_catches_broken_result_summary")
    print(format_parent_orchestration_validation_result(result))
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.10.1 PARENT ORCHESTRATION ROLLUP SMOKE TESTS")
    print("=" * 80)
    print()

    test_record_child_result_summary_for_complete_assignment()
    test_rollup_counts_mixed_child_states()
    test_rollup_recommends_review_pending_before_active_work()
    test_rollup_recommends_monitor_active_work()
    test_rollup_recommends_start_ready_child()
    test_rollup_recommends_promote_or_start_for_all_proposed()
    test_rollup_recommends_parent_review_when_all_complete()
    test_result_summary_requires_complete_child_assignment()
    test_validation_catches_broken_result_summary()

    print("=" * 80)
    print("ALL V4.10.1 PARENT ORCHESTRATION ROLLUP SMOKE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()