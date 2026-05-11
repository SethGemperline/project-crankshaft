from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from microcycle import build_demo_microcycle

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    build_objective_tree_from_cycle,
    make_objective_tree,
    validate_objective_tree,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.13.2
# OBJECTIVETREE UI STATE + SELECTION BRIDGE TESTS
# ============================================================
#
# Purpose:
# - Prove UI can hold ObjectiveTree state.
# - Prove UI tracks selected_objective_node_id separately from map/runtime selection.
# - Prove inspector follows selected node when valid.
# - Prove missing/invalid selection safely falls back to root.
# - Prove refresh can rebuild ObjectiveTree state from current cycle/job.
#
# Boundary:
# - No real tkinter window creation in tests.
# - No manual tree editing.
# - No ObjectiveTree structural mutation from selection.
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

    grandchild = tree.add_child_node(
        parent_objective_node_id=child.objective_node_id,
        label="Arrival and Entry Flow",
        objective_field_ref="field_grandchild_entry_flow",
        description="Plan arrival and orientation flow.",
        status="proposed",
    )

    return tree, root, child, grandchild


def make_shell_stub(*, tree=None, selected_objective_node_id=None, cycle=None):
    return SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message=(
            "No ObjectiveTree node selected. Inspector will use the root node."
        ),
        parent_orchestration_unit=None,
        cycle=cycle,
        _refresh_objective_tree_inspector_window=lambda: None,
        _refresh_objective_hierarchy_window=lambda: None,
    )


def test_ui_state_helpers_exist_and_window_has_selection_controls() -> None:
    assert hasattr(CrankshaftUIShell, "set_objective_tree_state")
    assert hasattr(CrankshaftUIShell, "refresh_objective_tree_state")
    assert hasattr(CrankshaftUIShell, "set_selected_objective_node_id")
    assert hasattr(CrankshaftUIShell, "open_select_objective_tree_node_dialog")
    assert hasattr(CrankshaftUIShell, "_format_objective_tree_node_selection_list")
    assert hasattr(CrankshaftUIShell, "_format_objective_tree_selection_state")

    source = inspect.getsource(CrankshaftUIShell.open_objective_tree_inspector_window)

    assert 'text="Refresh Tree State"' in source
    assert 'text="Select Node..."' in source
    assert 'text="Inspect Root"' in source

    print("PASS: ui_state_helpers_exist_and_window_has_selection_controls")
    print()


def test_set_objective_tree_state_holds_tree_and_valid_selection() -> None:
    tree, root, child, grandchild = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub()

    CrankshaftUIShell.set_objective_tree_state(
        shell,
        tree,
        selected_objective_node_id=child.objective_node_id,
        message="Test selected child objective node.",
    )

    assert shell.objective_tree_state is tree
    assert shell.selected_objective_node_id == child.objective_node_id
    assert "Test selected child objective node." in (
        shell.objective_tree_selection_message
    )
    assert tree.to_dict() == tree_before

    print("PASS: set_objective_tree_state_holds_tree_and_valid_selection")
    print()


def test_inspector_target_follows_selected_node_when_valid() -> None:
    tree, root, child, grandchild = build_sample_tree()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=grandchild.objective_node_id,
    )

    target_node_id = CrankshaftUIShell._get_objective_tree_inspector_target_node_id(
        shell,
        tree,
    )

    assert target_node_id == grandchild.objective_node_id

    text = CrankshaftUIShell._format_objective_tree_inspector_window(shell)

    assert "V4.13.2 read-only UI state + selected-node bridge" in text
    assert "OBJECTIVETREE UI SELECTION STATE" in text
    assert f"Selected Node ID: {grandchild.objective_node_id}" in text
    assert "Arrival and Entry Flow" in text
    assert "Tiny Mobile Museum Exhibit -> Visitor Flow Planning -> Arrival and Entry Flow" in text

    print("PASS: inspector_target_follows_selected_node_when_valid")
    print()


def test_selection_change_does_not_mutate_tree_or_parent_state() -> None:
    tree, root, child, grandchild = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    parent_stub = SimpleNamespace(
        parent_unit_id="parent_unit_test",
        metadata={},
        child_assignments=[],
        to_dict=lambda: {
            "parent_unit_id": parent_stub.parent_unit_id,
            "metadata": dict(parent_stub.metadata),
            "child_assignments": [],
        },
    )
    parent_before = copy.deepcopy(parent_stub.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=None,
    )
    shell.parent_orchestration_unit = parent_stub

    selected = CrankshaftUIShell.set_selected_objective_node_id(
        shell,
        child.objective_node_id,
    )

    assert selected is True
    assert shell.selected_objective_node_id == child.objective_node_id
    assert "Selected ObjectiveTree node" in shell.objective_tree_selection_message
    assert tree.to_dict() == tree_before
    assert parent_stub.to_dict() == parent_before

    print("PASS: selection_change_does_not_mutate_tree_or_parent_state")
    print()


def test_invalid_selection_falls_back_to_root_without_mutation() -> None:
    tree, root, child, grandchild = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=child.objective_node_id,
    )

    selected = CrankshaftUIShell.set_selected_objective_node_id(
        shell,
        "missing_objective_node",
    )

    assert selected is False
    assert shell.selected_objective_node_id == child.objective_node_id
    assert "ObjectiveTree node not found" in shell.objective_tree_selection_message
    assert tree.to_dict() == tree_before

    target_node_id = CrankshaftUIShell._get_objective_tree_inspector_target_node_id(
        shell,
        tree,
    )

    assert target_node_id == child.objective_node_id

    # If the stored selection itself becomes invalid, target resolver falls back to root.
    shell.selected_objective_node_id = "missing_objective_node"

    fallback_target = CrankshaftUIShell._get_objective_tree_inspector_target_node_id(
        shell,
        tree,
    )

    assert fallback_target == root.objective_node_id

    print("PASS: invalid_selection_falls_back_to_root_without_mutation")
    print()


def test_clear_selection_inspects_root() -> None:
    tree, root, child, grandchild = build_sample_tree()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=grandchild.objective_node_id,
    )

    selected = CrankshaftUIShell.set_selected_objective_node_id(
        shell,
        "",
    )

    assert selected is True
    assert shell.selected_objective_node_id is None

    target_node_id = CrankshaftUIShell._get_objective_tree_inspector_target_node_id(
        shell,
        tree,
    )

    assert target_node_id == root.objective_node_id

    print("PASS: clear_selection_inspects_root")
    print()


def test_refresh_objective_tree_state_from_cycle_is_safe() -> None:
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="Design a Tiny Museum Exhibit",
        objective_description="Create a compact exhibit plan.",
        artifact_target="Tiny museum exhibit concept package",
        constraints="Keep it small, low-cost, and educational.",
    )

    shell = make_shell_stub(
        tree=None,
        selected_objective_node_id=None,
        cycle=cycle,
    )

    CrankshaftUIShell.refresh_objective_tree_state(shell)

    assert shell.objective_tree_state is not None

    tree = shell.objective_tree_state
    root = tree.get_root_node()

    assert root is not None
    assert root.label == "Design a Tiny Museum Exhibit"
    assert "ObjectiveTree state refreshed" in shell.objective_tree_selection_message

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: refresh_objective_tree_state_from_cycle_is_safe")
    print()


def test_selection_list_formats_available_nodes_without_mutation() -> None:
    tree, root, child, grandchild = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=child.objective_node_id,
    )

    text = CrankshaftUIShell._format_objective_tree_node_selection_list(
        shell,
        tree,
    )

    assert "AVAILABLE OBJECTIVE NODES" in text
    assert "Tiny Mobile Museum Exhibit" in text
    assert "Visitor Flow Planning" in text
    assert "Arrival and Entry Flow" in text
    assert child.objective_node_id in text
    assert "* Visitor Flow Planning" in text or "* " in text

    assert tree.to_dict() == tree_before

    print("PASS: selection_list_formats_available_nodes_without_mutation")
    print()


def test_v4_13_2_preserves_no_runtime_topology_or_tree_editing_boundary() -> None:
    methods = [
        CrankshaftUIShell.set_objective_tree_state,
        CrankshaftUIShell.refresh_objective_tree_state,
        CrankshaftUIShell.set_selected_objective_node_id,
        CrankshaftUIShell.open_select_objective_tree_node_dialog,
        CrankshaftUIShell._format_objective_tree_node_selection_list,
        CrankshaftUIShell._format_objective_tree_selection_state,
        CrankshaftUIShell._format_objective_tree_inspector_window,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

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
            f"V4.13.2 state/selection bridge should not call or mutate via {forbidden}"
        )

    print("PASS: v4_13_2_preserves_no_runtime_topology_or_tree_editing_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.13.2 OBJECTIVETREE UI STATE + SELECTION BRIDGE TESTS")
    print("=" * 80)
    print()

    test_ui_state_helpers_exist_and_window_has_selection_controls()
    test_set_objective_tree_state_holds_tree_and_valid_selection()
    test_inspector_target_follows_selected_node_when_valid()
    test_selection_change_does_not_mutate_tree_or_parent_state()
    test_invalid_selection_falls_back_to_root_without_mutation()
    test_clear_selection_inspects_root()
    test_refresh_objective_tree_state_from_cycle_is_safe()
    test_selection_list_formats_available_nodes_without_mutation()
    test_v4_13_2_preserves_no_runtime_topology_or_tree_editing_boundary()

    print("=" * 80)
    print("ALL V4.13.2 OBJECTIVETREE UI STATE + SELECTION BRIDGE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()