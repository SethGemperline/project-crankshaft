from __future__ import annotations

import inspect
from types import SimpleNamespace

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_READY,
    add_child_work_assignment,
    create_parent_orchestration_unit,
)

from runtime_task import (
    RUNTIME_TASK_STATE_REVIEW_PENDING,
    create_runtime_task,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.11.7.2
# RUNTIME CHECKPOINT CLARITY TESTS
# ============================================================
#
# Purpose:
# - Prove Runtime Task / Checkpoint window now starts with operator context.
# - Prove child RuntimeTasks show child number/name/status and next action.
# - Prove parent synthesis RuntimeTasks show synthesis-specific next action.
# - Prove the window title includes active task label.
#
# Boundary:
# - No backend behavior change.
# - No Tk window construction.
# - No RuntimeTask execution.
# - No ObjectiveTree or RuntimeTopology mutation.

def attach_runtime_clarity_helpers(shell):
    shell._find_parent_child_assignment_for_runtime_task = (
        lambda task: CrankshaftUIShell._find_parent_child_assignment_for_runtime_task(
            shell,
            task,
        )
    )

    shell._runtime_task_next_action_text = (
        lambda **kwargs: CrankshaftUIShell._runtime_task_next_action_text(
            shell,
            **kwargs,
        )
    )

    return shell

def make_child_shell_stub():
    parent = create_parent_orchestration_unit(
        label="Test Parent Unit",
        parent_objective_ref="objective_test_parent",
    )

    assignment = add_child_work_assignment(
        parent,
        label="Plot Spine / Act Structure",
        objective_ref="objective_plot_spine",
        runtime_target_ref="triad_001",
        instructions="Create plot spine.",
        scope_notes="Keep it compact.",
        status=CHILD_ASSIGNMENT_STATUS_READY,
    )

    task = create_runtime_task(
        label="Plot Spine / Act Structure",
        runtime_target_ref="triad_001",
        objective_ref="objective_plot_spine",
        instructions="Create plot spine.",
        metadata={
            "source": "v4_11_7_2_test",
        },
    )

    task.state = RUNTIME_TASK_STATE_REVIEW_PENDING
    assignment.runtime_task_ref = task.task_id
    assignment.status = "review_pending"

    return attach_runtime_clarity_helpers(
        SimpleNamespace(
            parent_orchestration_unit=parent,
            active_runtime_task=task,
        )
    )


def make_parent_synthesis_shell_stub():
    parent = create_parent_orchestration_unit(
        label="Test Parent Unit",
        parent_objective_ref="objective_test_parent",
    )

    task = create_runtime_task(
        label="Synthesize parent artifact: Test Parent Unit",
        runtime_target_ref="triad_001",
        objective_ref="objective_test_parent",
        instructions="Synthesize accepted child summaries.",
        created_by="parent_synthesis",
        metadata={
            "source": "v4_10_6_parent_synthesis_runtime_task",
            "parent_synthesis_bundle_ref": "parent_synthesis_bundle_test",
            "parent_unit_ref": parent.parent_unit_id,
        },
    )

    task.state = "idle"

    return attach_runtime_clarity_helpers(
        SimpleNamespace(
            parent_orchestration_unit=parent,
            active_runtime_task=task,
        )
    )


def test_runtime_task_operator_header_method_exists_and_is_used_first() -> None:
    assert hasattr(CrankshaftUIShell, "_format_runtime_task_operator_header")
    assert hasattr(CrankshaftUIShell, "_runtime_task_next_action_text")
    assert hasattr(CrankshaftUIShell, "_find_parent_child_assignment_for_runtime_task")

    source = inspect.getsource(CrankshaftUIShell._format_runtime_task_window_content)

    assert "V4.11.7.2 checkpoint clarity view." in source
    assert "_format_runtime_task_operator_header" in source
    assert source.index("_format_runtime_task_operator_header") < source.index("LIVE RUNTIME")

    print("PASS: runtime_task_operator_header_method_exists_and_is_used_first")
    print()


def test_child_runtime_task_header_shows_child_context_and_next_action() -> None:
    shell = make_child_shell_stub()

    header = CrankshaftUIShell._format_runtime_task_operator_header(shell)

    assert "Task Type: Parent Child RuntimeTask" in header
    assert "Child: 1 / 1 — Plot Spine / Act Structure" in header
    assert "Child Status: review_pending" in header
    assert "Task State: review_pending" in header
    assert "Next Action:" in header
    assert "Approve + Complete Child" in header
    assert "Parent Orchestration" in header

    print("PASS: child_runtime_task_header_shows_child_context_and_next_action")
    print(header)
    print()


def test_parent_synthesis_runtime_task_header_shows_synthesis_next_action() -> None:
    shell = make_parent_synthesis_shell_stub()

    header = CrankshaftUIShell._format_runtime_task_operator_header(shell)

    assert "Task Type: Parent Synthesis RuntimeTask" in header
    assert "Synthesize parent artifact: Test Parent Unit" in header
    assert "Task State: idle" in header
    assert "Run Parent Synthesis" in header

    print("PASS: parent_synthesis_runtime_task_header_shows_synthesis_next_action")
    print(header)
    print()


def test_runtime_task_window_title_includes_active_task_label() -> None:
    source = inspect.getsource(CrankshaftUIShell._refresh_runtime_task_window)

    assert "Runtime Task / Checkpoint — {task.label}" in source
    assert "self.runtime_task_window.title" in source

    print("PASS: runtime_task_window_title_includes_active_task_label")
    print()


def test_runtime_task_next_action_text_mentions_parent_specific_buttons() -> None:
    source = inspect.getsource(CrankshaftUIShell._runtime_task_next_action_text)

    assert "Run Parent Synthesis" in source
    assert "Approve + Save Parent Artifact" in source
    assert "Approve + Complete Child" in source
    assert "Run Next Ready Child" in source

    print("PASS: runtime_task_next_action_text_mentions_parent_specific_buttons")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.7.2 RUNTIME CHECKPOINT CLARITY TESTS")
    print("=" * 80)
    print()

    test_runtime_task_operator_header_method_exists_and_is_used_first()
    test_child_runtime_task_header_shows_child_context_and_next_action()
    test_parent_synthesis_runtime_task_header_shows_synthesis_next_action()
    test_runtime_task_window_title_includes_active_task_label()
    test_runtime_task_next_action_text_mentions_parent_specific_buttons()

    print("=" * 80)
    print("ALL V4.11.7.2 RUNTIME CHECKPOINT CLARITY TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()