from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.11.7.3
# RUNTIME CHECKPOINT PARENT-FLOW SAFETY TESTS
# ============================================================
#
# Purpose:
# - Prove Runtime Task / Checkpoint no longer exposes misleading
#   "Approve Active Task" wording.
# - Prove runtime checkpoint approval is routed through a safety wrapper.
# - Prove parent child tasks are redirected to Parent Orchestration.
# - Prove parent synthesis tasks are redirected to Parent Orchestration.
#
# Boundary:
# - No backend behavior change.
# - No Tk window construction.
# - No RuntimeTask execution.
# - No ObjectiveTree or RuntimeTopology mutation.


def test_runtime_window_uses_standalone_approval_label() -> None:
    source = inspect.getsource(CrankshaftUIShell.open_runtime_task_window)

    assert 'text="Approve Standalone Task"' in source
    assert 'text="Approve Active Task"' not in source
    assert "approve_active_task_from_runtime_checkpoint_window" in source

    print("PASS: runtime_window_uses_standalone_approval_label")
    print()


def test_runtime_checkpoint_approval_wrapper_exists() -> None:
    assert hasattr(
        CrankshaftUIShell,
        "approve_active_task_from_runtime_checkpoint_window",
    )

    source = inspect.getsource(
        CrankshaftUIShell.approve_active_task_from_runtime_checkpoint_window
    )

    assert "_find_parent_child_assignment_for_runtime_task" in source
    assert "is_parent_synthesis_runtime_task" in source
    assert "Approve + Complete Child" in source
    assert "Approve + Save Parent Artifact" in source
    assert "Use Parent Orchestration" in source
    assert "review_active_scoped_runtime_task(OPERATOR_REVIEW_APPROVE)" in source

    print("PASS: runtime_checkpoint_approval_wrapper_exists")
    print()


def test_runtime_checkpoint_content_explains_parent_approval_boundary() -> None:
    source = inspect.getsource(CrankshaftUIShell._format_runtime_task_window_content)

    assert (
        "Parent child and parent synthesis approval should happen in Parent Orchestration."
        in source
    )

    print("PASS: runtime_checkpoint_content_explains_parent_approval_boundary")
    print()


def test_runtime_next_action_uses_standalone_approval_wording() -> None:
    source = inspect.getsource(CrankshaftUIShell._runtime_task_next_action_text)

    assert "Approve Standalone Task" in source
    assert "Parent work should be approved from Parent Orchestration." in source
    assert "Approve Active Task" not in source

    print("PASS: runtime_next_action_uses_standalone_approval_wording")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.7.3 RUNTIME CHECKPOINT PARENT-FLOW SAFETY TESTS")
    print("=" * 80)
    print()

    test_runtime_window_uses_standalone_approval_label()
    test_runtime_checkpoint_approval_wrapper_exists()
    test_runtime_checkpoint_content_explains_parent_approval_boundary()
    test_runtime_next_action_uses_standalone_approval_wording()

    print("=" * 80)
    print("ALL V4.11.7.3 RUNTIME CHECKPOINT PARENT-FLOW SAFETY TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()
