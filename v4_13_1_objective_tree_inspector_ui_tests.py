from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    make_objective_tree,
    validate_objective_tree,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.13.1
# OBJECTIVETREE INSPECTOR UI WINDOW TESTS
# ============================================================
#
# Purpose:
# - Prove ObjectiveTree Inspector is exposed through the UI.
# - Prove the inspector window uses V4.12 backend inspector helpers.
# - Prove root/selected node report formatting works.
# - Prove empty state is safe.
#
# Boundary:
# - No real tkinter window creation in tests.
# - No ObjectiveTree mutation.
# - No ParentOrchestration mutation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No map redraw.


def build_sample_tree():
    tree = make_objective_tree(label="Tiny Mobile Museum Exhibit")

    root = tree.add_root_node(
        label="Tiny Mobile Museum Exhibit",
        objective_field_ref="field_root_snack_museum",
        description="Create a tiny mobile exhibit about extinct snack foods.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    child = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Visitor Flow Planning",
        objective_field_ref="field_child_visitor_flow",
        description="Plan how visitors move through the tiny mobile museum exhibit.",
        status="proposed",
    )

    return tree, root, child


def make_shell_stub(*, tree=None, selected_objective_node_id=None):
    return SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        parent_orchestration_unit=None,
    )


def test_view_menu_exposes_objective_tree_inspector_entry() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_menu_strip)

    assert 'label="ObjectiveTree Inspector"' in source
    assert "open_objective_tree_inspector_window" in source

    print("PASS: view_menu_exposes_objective_tree_inspector_entry")
    print()


def test_objective_tree_inspector_window_methods_exist_and_are_read_only() -> None:
    assert hasattr(CrankshaftUIShell, "open_objective_tree_inspector_window")
    assert hasattr(CrankshaftUIShell, "_refresh_objective_tree_inspector_window")
    assert hasattr(CrankshaftUIShell, "_format_objective_tree_inspector_window")
    assert hasattr(CrankshaftUIShell, "_get_objective_tree_inspector_target_node_id")

    source = inspect.getsource(CrankshaftUIShell.open_objective_tree_inspector_window)

    assert "V4.13.1 ObjectiveTree Inspector UI Window" in source
    assert "format_objective_tree_node_inspection_with_metadata_detail" not in source
    assert "Does not mutate ObjectiveTree" in source
    assert "Does not create RuntimeTasks" in source
    assert "Does not mutate RuntimeTopology" in source
    assert "Does not redraw the map" in source

    print("PASS: objective_tree_inspector_window_methods_exist_and_are_read_only")
    print()


def test_inspector_formatter_uses_v4_12_backend_inspector_helper() -> None:
    source = inspect.getsource(CrankshaftUIShell._format_objective_tree_inspector_window)

    assert "format_objective_tree_node_inspection_with_metadata_detail" in source
    assert "PROJECT CRANKSHAFT — OBJECTIVETREE INSPECTOR" in source
    assert "V4.13.1 read-only UI surface" in source
    assert "Target Objective Node:" in source

    print("PASS: inspector_formatter_uses_v4_12_backend_inspector_helper")
    print()


def test_inspector_formats_root_node_without_tree_mutation() -> None:
    tree, root, child = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=None,
    )

    text = CrankshaftUIShell._format_objective_tree_inspector_window(shell)

    assert "PROJECT CRANKSHAFT — OBJECTIVETREE INSPECTOR" in text
    assert "OBJECTIVETREE NODE INSPECTOR" in text
    assert "Tiny Mobile Museum Exhibit" in text
    assert root.objective_node_id in text
    assert "Visitor Flow Planning" in text
    assert "FUTURE JUDGMENT METADATA" in text
    assert "Read-only" in text

    assert tree.to_dict() == tree_before

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: inspector_formats_root_node_without_tree_mutation")
    print()


def test_inspector_formats_selected_node_when_valid() -> None:
    tree, root, child = build_sample_tree()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=child.objective_node_id,
    )

    target_node_id = CrankshaftUIShell._get_objective_tree_inspector_target_node_id(
        shell,
        tree,
    )

    assert target_node_id == child.objective_node_id

    text = CrankshaftUIShell._format_objective_tree_inspector_window(shell)

    assert "Visitor Flow Planning" in text
    assert child.objective_node_id in text
    assert "LINEAGE" in text
    assert "Tiny Mobile Museum Exhibit -> Visitor Flow Planning" in text

    print("PASS: inspector_formats_selected_node_when_valid")
    print()


def test_inspector_falls_back_to_root_when_selected_node_missing() -> None:
    tree, root, child = build_sample_tree()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id="missing_objective_node",
    )

    target_node_id = CrankshaftUIShell._get_objective_tree_inspector_target_node_id(
        shell,
        tree,
    )

    assert target_node_id == root.objective_node_id

    text = CrankshaftUIShell._format_objective_tree_inspector_window(shell)

    assert root.objective_node_id in text
    assert "Tiny Mobile Museum Exhibit" in text

    print("PASS: inspector_falls_back_to_root_when_selected_node_missing")
    print()


def test_inspector_empty_state_is_safe() -> None:
    shell = make_shell_stub(
        tree=None,
        selected_objective_node_id=None,
    )

    text = CrankshaftUIShell._format_objective_tree_inspector_window(shell)

    assert "PROJECT CRANKSHAFT — OBJECTIVETREE INSPECTOR" in text
    assert "EMPTY STATE" in text
    assert "No ObjectiveTree state is currently available." in text
    assert "Does not mutate ObjectiveTree" in text
    assert "Does not create RuntimeTasks" in text

    print("PASS: inspector_empty_state_is_safe")
    print()


def test_v4_13_1_ui_pass_preserves_no_runtime_or_topology_boundary() -> None:
    open_source = inspect.getsource(CrankshaftUIShell.open_objective_tree_inspector_window)
    format_source = inspect.getsource(CrankshaftUIShell._format_objective_tree_inspector_window)

    combined = open_source + "\n" + format_source

    forbidden_calls = [
        "create_parent_orchestration_unit",
        "add_child_work_assignment",
        "approve_decomposition_proposal_into_parent_assignments",
        "create_runtime_task",
        "execute_runtime_task_with_microcycle",
        "build_runtime_topology_from_cycle",
        "assign_triad_to_objective_node",
        ".add_child_node(",
        ".add_root_node(",
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, (
            f"V4.13.1 inspector UI should not call or mutate via {forbidden}"
        )

    print("PASS: v4_13_1_ui_pass_preserves_no_runtime_or_topology_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.13.1 OBJECTIVETREE INSPECTOR UI WINDOW TESTS")
    print("=" * 80)
    print()

    test_view_menu_exposes_objective_tree_inspector_entry()
    test_objective_tree_inspector_window_methods_exist_and_are_read_only()
    test_inspector_formatter_uses_v4_12_backend_inspector_helper()
    test_inspector_formats_root_node_without_tree_mutation()
    test_inspector_formats_selected_node_when_valid()
    test_inspector_falls_back_to_root_when_selected_node_missing()
    test_inspector_empty_state_is_safe()
    test_v4_13_1_ui_pass_preserves_no_runtime_or_topology_boundary()

    print("=" * 80)
    print("ALL V4.13.1 OBJECTIVETREE INSPECTOR UI WINDOW TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()