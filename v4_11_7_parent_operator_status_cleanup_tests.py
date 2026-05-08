from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.11.7
# PARENT OPERATOR STATUS CLEANUP TESTS
# ============================================================
#
# Purpose:
# - Prove Parent Orchestration now puts useful child status near the top.
# - Prove parent synthesis status is visible.
# - Prove stale/dev helper buttons are removed from the main parent flow.
# - Prove Approve + Complete Child no longer reopens Runtime Task window.
#
# Boundary:
# - No backend behavior change.
# - No Tk window construction.
# - No RuntimeTask execution.
# - No ObjectiveTree or RuntimeTopology mutation.


def test_parent_window_has_status_first_helpers() -> None:
    assert hasattr(CrankshaftUIShell, "_format_parent_child_status_snapshot")
    assert hasattr(CrankshaftUIShell, "_format_parent_synthesis_status_snapshot")

    source = inspect.getsource(
        CrankshaftUIShell._format_parent_orchestration_window_content
    )

    assert "V4.11.7.1 status-first parent operator flow." in source
    assert "_format_parent_child_status_snapshot" in source
    assert "_format_parent_synthesis_status_snapshot" in source

    print("PASS: parent_window_has_status_first_helpers")
    print()


def test_parent_child_status_snapshot_exposes_operator_useful_fields() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._format_parent_child_status_snapshot
    )

    assert "CHILD STATUS SNAPSHOT" in source
    assert "complete=" in source
    assert "review_pending=" in source
    assert "active=" in source
    assert "ready=" in source
    assert "proposed=" in source
    assert "blocked=" in source
    assert "NEXT CHILD ACTION" in source
    assert "Run Next Ready Child" in source
    assert "Approve + Complete Child" in source

    print("PASS: parent_child_status_snapshot_exposes_operator_useful_fields")
    print()


def test_parent_synthesis_status_snapshot_exposes_next_action() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._format_parent_synthesis_status_snapshot
    )

    assert "PARENT SYNTHESIS STATUS" in source
    assert "Run Parent Synthesis" in source
    assert "Approve + Save Parent Artifact" in source
    assert "idle" in source
    assert "review_pending" in source or "RUNTIME_TASK_STATE_REVIEW_PENDING" in source

    print("PASS: parent_synthesis_status_snapshot_exposes_next_action")
    print()


def test_parent_window_main_buttons_hide_stale_dev_helpers() -> None:
    source = inspect.getsource(CrankshaftUIShell.open_parent_orchestration_window)

    assert 'text="Run Next Ready Child"' in source
    assert 'text="Approve + Complete Child"' in source
    assert 'text="Build Parent Synthesis"' in source
    assert 'text="Run Parent Synthesis"' in source
    assert 'text="Approve + Save Parent Artifact"' in source

    assert 'text="Create Demo Parent"' not in source
    assert 'text="Seed Neutral Canon"' not in source
    assert 'text="Promote Ready Children"' not in source
    assert 'text="New Child Assignment"' not in source

    print("PASS: parent_window_main_buttons_hide_stale_dev_helpers")
    print()


def test_approve_complete_child_does_not_reopen_runtime_window() -> None:
    source = inspect.getsource(
        CrankshaftUIShell.approve_and_complete_selected_parent_child
    )

    assert "open_parent_orchestration_window" in source
    assert "open_runtime_task_window" not in source

    print("PASS: approve_complete_child_does_not_reopen_runtime_window")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.7 PARENT OPERATOR STATUS CLEANUP TESTS")
    print("=" * 80)
    print()

    test_parent_window_has_status_first_helpers()
    test_parent_child_status_snapshot_exposes_operator_useful_fields()
    test_parent_synthesis_status_snapshot_exposes_next_action()
    test_parent_window_main_buttons_hide_stale_dev_helpers()
    test_approve_complete_child_does_not_reopen_runtime_window()

    print("=" * 80)
    print("ALL V4.11.7 PARENT OPERATOR STATUS CLEANUP TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()