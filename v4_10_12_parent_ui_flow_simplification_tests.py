from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.10.12
# PARENT UI FLOW SIMPLIFICATION TESTS
# ============================================================
#
# Purpose:
# - Prove the parent orchestration window exposes the simplified operator flow.
# - Prove duplicate parent synthesis build buttons are not present.
# - Prove noisy checkpoint controls are removed from the primary RuntimeTask window.
# - Prove simplified child and parent approval helper methods exist.
#
# Boundary:
# - No Tk window construction.
# - No Microcycle execution.
# - No backend behavior changes.
# - No ObjectiveTree or RuntimeTopology mutation.
# - UI-source smoke test only.


def test_parent_orchestration_window_has_simplified_main_flow_buttons() -> None:
    source = inspect.getsource(CrankshaftUIShell.open_parent_orchestration_window)

    assert 'text="Run Next Ready Child"' in source
    assert 'text="Approve + Complete Child"' in source
    assert 'text="Build Parent Synthesis"' in source
    assert 'text="Run Parent Synthesis"' in source
    assert 'text="Approve + Save Parent Artifact"' in source

    assert 'text="Build Parent Synthesis Task"' not in source
    assert 'text="Build Child RuntimeTask"' not in source
    assert 'text="Complete Selected Child From Approved Task"' not in source
    assert 'text="Refresh Rollup"' not in source

    assert source.count("Build Parent Synthesis") == 1

    print("PASS: parent_orchestration_window_has_simplified_main_flow_buttons")
    print()


def test_runtime_task_window_hides_noisy_controls_from_primary_row() -> None:
    source = inspect.getsource(CrankshaftUIShell.open_runtime_task_window)

    assert 'text="Run Active Task"' in source
    assert 'text="Approve Standalone Task"' in source
    assert 'text="Save Output"' in source
    assert 'text="Refresh"' in source

    assert 'text="Approve Active Task"' not in source
    assert 'text="New Scoped Task"' not in source
    assert 'text="Revise"' not in source
    assert 'text="Block"' not in source
    assert 'text="Follow-Up"' not in source

    print("PASS: runtime_task_window_hides_noisy_controls_from_primary_row")
    print()


def test_simplified_operator_helper_methods_exist() -> None:
    assert hasattr(CrankshaftUIShell, "approve_and_complete_selected_parent_child")
    assert hasattr(CrankshaftUIShell, "approve_and_save_parent_synthesis_artifact")

    child_source = inspect.getsource(
        CrankshaftUIShell.approve_and_complete_selected_parent_child
    )
    parent_source = inspect.getsource(
        CrankshaftUIShell.approve_and_save_parent_synthesis_artifact
    )

    assert "apply_operator_review_decision" in child_source
    assert "complete_child_assignment_from_approved_runtime_task" in child_source
    assert "_save_runtime_task_output" in child_source

    assert "apply_operator_review_decision" in parent_source
    assert "_attach_parent_synthesis_artifact_result" in parent_source
    assert "_save_runtime_task_output" in parent_source

    print("PASS: simplified_operator_helper_methods_exist")
    print()


def test_parent_orchestration_text_describes_simplified_parent_flow() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._format_parent_orchestration_window_content
    )

    assert (
        "V4.10.12 simplified parent operator flow." in source
        or "V4.11.7.1 status-first parent operator flow." in source
    )

    assert "Run Next Ready Child -> Approve + Complete Child." in source
    assert (
        "Build Parent Synthesis -> Run Parent Synthesis -> "
        "Approve + Save Parent Artifact."
    ) in source

    assert "V4.10.4 minimal parent orchestration preview." not in source
    assert "book-writing parent unit" not in source

    print("PASS: parent_orchestration_text_describes_simplified_parent_flow")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.10.12 PARENT UI FLOW SIMPLIFICATION TESTS")
    print("=" * 80)
    print()

    test_parent_orchestration_window_has_simplified_main_flow_buttons()
    test_runtime_task_window_hides_noisy_controls_from_primary_row()
    test_simplified_operator_helper_methods_exist()
    test_parent_orchestration_text_describes_simplified_parent_flow()

    print("=" * 80)
    print("ALL V4.10.12 PARENT UI FLOW SIMPLIFICATION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()