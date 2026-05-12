from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.2.6
# DEMOTE OBSOLETE / PROTOTYPE CONTROLS TESTS
# ============================================================
#
# Purpose:
# - Prove old manual structure/runtime controls are no longer dominant in the
#   default ObjectiveTree Mode left rail.
# - Prove legacy/prototype controls remain accessible through a dedicated
#   window instead of being deleted.
#
# Boundary:
# - No real tkinter window creation.
# - Layout/visibility cleanup only.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.
# - No RuntimeTask creation.
# - No execution.


def test_default_left_rail_focuses_on_objective_tree_workflow() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_left_rail)

    # V5.2.8 validation polish keeps the V5.2.6 demotion behavior,
    # but removes the old note block and tightens labels/padding so the
    # left rail fits better on laptop screens.
    assert "ObjectiveTree Controls" in source
    assert "Primary Workflow" in source
    assert "ObjectiveTree Views" in source
    assert "Mode / Legacy Access" in source

    assert "New Objective / Job" in source
    assert "Propose Child Assignments" in source
    assert "Open Proposal Review" in source
    assert "Refresh ObjectiveTree" in source
    assert "ObjectiveTree Inspector" in source
    assert "Legacy / Prototype Tools" in source

    print("PASS: default_left_rail_focuses_on_objective_tree_workflow")
    print()


def test_obsolete_controls_are_not_direct_default_left_rail_buttons() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_left_rail)

    obsolete_direct_buttons = [
        'text="Add Triad"',
        'text="Add Agent Node"',
        'text="Link Selected"',
        'text="Assign Triad to Objective"',
        'text="New Scoped Task"',
        'text="Task / Checkpoint Window"',
        'text="Run Active Task"',
        'text="Approve Task"',
        'text="Revise Task"',
        'text="Block Task"',
    ]

    for obsolete in obsolete_direct_buttons:
        assert obsolete not in source, (
            f"Default ObjectiveTree left rail should not directly expose {obsolete}"
        )

    print("PASS: obsolete_controls_are_not_direct_default_left_rail_buttons")
    print()


def test_legacy_prototype_tools_window_preserves_old_controls() -> None:
    assert hasattr(CrankshaftUIShell, "open_legacy_runtime_tools_window")

    source = inspect.getsource(CrankshaftUIShell.open_legacy_runtime_tools_window)

    assert "Legacy / Prototype Tools" in source
    assert "Legacy Manual Structure Tools" in source
    assert "Legacy Scoped Runtime Task Tools" in source
    assert "Diagnostics / Raw Views" in source

    preserved_labels = [
        "Add Objective Node",
        "Add Triad",
        "Add Agent Node",
        "Link Selected",
        "Assign Triad to Objective",
        "New Scoped Task",
        "Task / Checkpoint Window",
        "Run Active Task",
        "Approve Task",
        "Revise Task",
        "Block Task",
        "Parent Orchestration",
        "Judgment Diagnostics",
    ]

    for label in preserved_labels:
        assert label in source, f"Legacy window should preserve {label}"

    print("PASS: legacy_prototype_tools_window_preserves_old_controls")
    print()


def test_v5_2_6_preserves_demotion_only_no_backend_runtime_boundary() -> None:
    methods = [
        CrankshaftUIShell._build_left_rail,
        CrankshaftUIShell.open_legacy_runtime_tools_window,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_backend_calls = [
        "create_parent_orchestration_unit(",
        "add_child_work_assignment(",
        "approve_decomposition_proposal_into_parent_assignments(",
        "create_runtime_task(",
        "execute_runtime_task_with_microcycle(",
        "build_runtime_topology_from_cycle(",
        "apply_objective_tree_preview_to_tree(",
        "link_parent_orchestration_to_objective_tree(",
        ".add_child_node(",
        ".add_root_node(",
    ]

    for forbidden in forbidden_backend_calls:
        assert forbidden not in combined, (
            f"V5.2.6 demotion should not directly call backend/runtime logic: {forbidden}"
        )

    # Old runtime/control methods may remain as button commands inside the
    # legacy tools window. They should not be called during this test.
    assert "run_active_scoped_runtime_task" in combined
    assert "open_add_triad_dialog" in combined

    print("PASS: v5_2_6_preserves_demotion_only_no_backend_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.2.6 DEMOTE OBSOLETE / PROTOTYPE CONTROLS TESTS")
    print("=" * 80)
    print()

    test_default_left_rail_focuses_on_objective_tree_workflow()
    test_obsolete_controls_are_not_direct_default_left_rail_buttons()
    test_legacy_prototype_tools_window_preserves_old_controls()
    test_v5_2_6_preserves_demotion_only_no_backend_runtime_boundary()

    print("=" * 80)
    print("ALL V5.2.6 DEMOTE OBSOLETE / PROTOTYPE CONTROLS TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()