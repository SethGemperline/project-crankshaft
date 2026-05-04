from __future__ import annotations

from pathlib import Path
import tempfile

from runtime_task import (
    OPERATOR_REVIEW_APPROVE,
    OPERATOR_REVIEW_REVISE,
    RUNTIME_TASK_STATE_ACTIVE,
    RUNTIME_TASK_STATE_COMPLETE,
    RUNTIME_TASK_STATE_REVIEW_PENDING,
    apply_operator_review_decision,
    create_runtime_checkpoint,
    create_runtime_task,
    record_runtime_execution_attempt,
    start_runtime_task,
)

from runtime_task_output_persistence import (
    build_runtime_task_output_artifact,
    format_runtime_task_output_save_result,
    format_runtime_task_output_validation_result,
    format_runtime_task_output_artifact_markdown,
    save_accepted_runtime_task_output,
    validate_runtime_task_output_artifact,
)


# ============================================================
# PROJECT CRANKSHAFT V4.9.1
# RUNTIME TASK OUTPUT PERSISTENCE TESTS
# ============================================================
#
# Purpose:
# - Prove accepted scoped task output can be saved to a lean markdown file.
# - Prove incomplete / unapproved task outputs are not saved.
# - Prove persistence stores the task output, not the whole project.
# - Prove output artifact is human-readable in VS Code.
#
# Boundary:
# - No full project save/load.
# - No RuntimeTopology persistence.
# - No ObjectiveTree persistence.
# - No Microcycle history persistence.
# - No database.


def build_approved_task():
    task = create_runtime_task(
        label="Create protagonist profile",
        runtime_target_ref="triad_001",
        objective_ref="objective_book_root",
        instructions=(
            "Create a protagonist profile with motivation, weakness, external goal, "
            "internal need, and first-scene pressure."
        ),
        scope_notes="Keep this to one character profile. Do not outline the whole book.",
    )

    start_runtime_task(task)

    record_runtime_execution_attempt(
        task,
        output_text=(
            "Protagonist Profile\n\n"
            "Name: Mara Venn\n"
            "External Goal: recover the stolen archive key.\n"
            "Internal Need: learn to trust other people with unfinished truths.\n"
            "Weakness: over-controls every plan because uncertainty feels unsafe.\n"
            "First-Scene Pressure: Mara must negotiate with a rival while hiding "
            "that she has already lost the map."
        ),
        output_summary="Accepted protagonist profile for the scoped book objective.",
    )

    create_runtime_checkpoint(task)

    apply_operator_review_decision(
        task,
        decision_type=OPERATOR_REVIEW_APPROVE,
        operator_note="Approved as a usable first protagonist profile.",
    )

    assert task.state == RUNTIME_TASK_STATE_COMPLETE
    assert task.accepted_output

    return task


def test_build_output_artifact_from_approved_task() -> None:
    task = build_approved_task()

    artifact = build_runtime_task_output_artifact(task)

    assert artifact.task_ref == task.task_id
    assert artifact.task_label == task.label
    assert artifact.task_state == RUNTIME_TASK_STATE_COMPLETE
    assert "Mara Venn" in artifact.accepted_output
    assert artifact.latest_review_decision_type == OPERATOR_REVIEW_APPROVE
    assert "usable first protagonist profile" in artifact.latest_operator_note

    validation = validate_runtime_task_output_artifact(artifact)

    assert validation.is_valid, (
        f"Expected artifact valid, warnings={validation.warning_flags}"
    )

    print("PASS: build_output_artifact_from_approved_task")
    print(format_runtime_task_output_validation_result(validation))
    print()


def test_format_output_artifact_markdown_is_human_readable() -> None:
    task = build_approved_task()
    artifact = build_runtime_task_output_artifact(task)

    markdown = format_runtime_task_output_artifact_markdown(artifact)

    assert "# Create protagonist profile" in markdown
    assert "## Accepted Output" in markdown
    assert "Mara Venn" in markdown
    assert "## Boundary Notes" in markdown
    assert "does not save the full project" in markdown

    print("PASS: format_output_artifact_markdown_is_human_readable")
    print(markdown[:1000])
    print()


def test_save_accepted_runtime_task_output_to_file() -> None:
    task = build_approved_task()

    with tempfile.TemporaryDirectory() as temp_dir:
        result = save_accepted_runtime_task_output(
            task,
            output_dir=temp_dir,
        )

        assert result.saved
        assert result.task_ref == task.task_id

        file_path = Path(result.file_path)

        assert file_path.exists()
        assert file_path.suffix == ".md"

        text = file_path.read_text(encoding="utf-8")

        assert "Create protagonist profile" in text
        assert "Mara Venn" in text
        assert "Accepted Output" in text
        assert "does not save the full project" in text

        print("PASS: save_accepted_runtime_task_output_to_file")
        print(format_runtime_task_output_save_result(result))
        print()


def test_cannot_save_active_task() -> None:
    task = create_runtime_task(
        label="Unapproved active task",
        runtime_target_ref="triad_001",
        objective_ref="objective_book_root",
        instructions="This task has not been approved yet.",
    )

    start_runtime_task(task)

    assert task.state == RUNTIME_TASK_STATE_ACTIVE

    with tempfile.TemporaryDirectory() as temp_dir:
        try:
            save_accepted_runtime_task_output(
                task,
                output_dir=temp_dir,
            )
        except ValueError as exc:
            assert "Only complete RuntimeTask outputs can be persisted" in str(exc)
            print("PASS: cannot_save_active_task")
            print(str(exc))
            print()
            return

    raise AssertionError("Expected active task save to fail.")


def test_cannot_save_review_pending_task() -> None:
    task = create_runtime_task(
        label="Unapproved review task",
        runtime_target_ref="triad_001",
        objective_ref="objective_book_root",
        instructions="This task has output but has not been approved yet.",
    )

    start_runtime_task(task)

    record_runtime_execution_attempt(
        task,
        output_text="Draft output exists, but the operator has not approved it.",
    )

    create_runtime_checkpoint(task)

    assert task.state == RUNTIME_TASK_STATE_REVIEW_PENDING

    with tempfile.TemporaryDirectory() as temp_dir:
        try:
            save_accepted_runtime_task_output(
                task,
                output_dir=temp_dir,
            )
        except ValueError as exc:
            assert "Only complete RuntimeTask outputs can be persisted" in str(exc)
            print("PASS: cannot_save_review_pending_task")
            print(str(exc))
            print()
            return

    raise AssertionError("Expected review_pending task save to fail.")


def test_revised_task_only_saves_after_later_approval() -> None:
    task = create_runtime_task(
        label="Revise protagonist profile",
        runtime_target_ref="triad_001",
        objective_ref="objective_book_root",
        instructions="Create and revise one protagonist profile.",
    )

    start_runtime_task(task)

    record_runtime_execution_attempt(
        task,
        output_text="First pass profile is too vague.",
    )

    create_runtime_checkpoint(task)

    apply_operator_review_decision(
        task,
        decision_type=OPERATOR_REVIEW_REVISE,
        operator_note="Needs a clearer weakness and first-scene pressure.",
    )

    assert task.state == RUNTIME_TASK_STATE_ACTIVE

    record_runtime_execution_attempt(
        task,
        output_text=(
            "Revised Profile: Mara Venn wants the stolen archive key, "
            "but her deeper need is learning to trust others with partial information."
        ),
    )

    create_runtime_checkpoint(task)

    apply_operator_review_decision(
        task,
        decision_type=OPERATOR_REVIEW_APPROVE,
        operator_note="Approved after revision.",
    )

    assert task.state == RUNTIME_TASK_STATE_COMPLETE

    with tempfile.TemporaryDirectory() as temp_dir:
        result = save_accepted_runtime_task_output(
            task,
            output_dir=temp_dir,
        )

        text = Path(result.file_path).read_text(encoding="utf-8")

        assert "Revised Profile" in text
        assert "Approved after revision" in text
        assert "First pass profile is too vague" not in text

        print("PASS: revised_task_only_saves_after_later_approval")
        print(format_runtime_task_output_save_result(result))
        print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.9.1 RUNTIME TASK OUTPUT PERSISTENCE TESTS")
    print("=" * 80)
    print()

    test_build_output_artifact_from_approved_task()
    test_format_output_artifact_markdown_is_human_readable()
    test_save_accepted_runtime_task_output_to_file()
    test_cannot_save_active_task()
    test_cannot_save_review_pending_task()
    test_revised_task_only_saves_after_later_approval()

    print("=" * 80)
    print("ALL V4.9.1 RUNTIME TASK OUTPUT PERSISTENCE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()