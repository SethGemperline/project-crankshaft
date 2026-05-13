from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    make_objective_tree,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.3.4
# STRUCTURAL ROLE / DEPTH UX TESTS
# ============================================================
#
# Purpose:
# - Make root / workstream / child / leaf structure readable.
# - Keep raw objective_node IDs available, but no longer make them the only
#   useful operator-facing structure language.
# - Prove this is display-only.
#
# Boundary:
# - No real tkinter window creation.
# - No ObjectiveTree mutation.
# - No ParentOrchestration mutation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.


def build_four_level_tree():
    tree = make_objective_tree(label="Four-Level Structural UX Demo")

    root = tree.add_root_node(
        label="Grandparent Demo Objective",
        objective_field_ref="field_root",
        description="Top-level objective.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    workstream = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Workstream Planning Branch",
        objective_field_ref="field_workstream",
        description="Depth-1 workstream.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    child_objective = tree.add_child_node(
        parent_objective_node_id=workstream.objective_node_id,
        label="Child Objective Package",
        objective_field_ref="field_child_objective",
        description="Depth-2 child objective.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    leaf = tree.add_child_node(
        parent_objective_node_id=child_objective.objective_node_id,
        label="Leaf Task Draft",
        objective_field_ref="field_leaf_task",
        description="Depth-3 leaf task.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    return tree, root, workstream, child_objective, leaf


def make_shell_stub(*, tree, selected_objective_node_id=None):
    return SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.3.4 structural role/depth UX fixture.",
        parent_orchestration_unit=None,
        latest_selected_node_decomposition_result=None,
        latest_selected_node_decomposition_message=(
            "No selected-node sub-decomposition proposal has been generated yet."
        ),
        latest_decomposition_parent_approval_result=None,
        latest_objective_tree_linkage_result=None,
    )


def test_structural_depth_label_helper_maps_four_level_model() -> None:
    shell = SimpleNamespace()

    assert (
        CrankshaftUIShell._objective_tree_structural_depth_label(
            shell,
            depth=0,
            child_count=1,
            role="root",
        )
        == "Root Objective"
    )
    assert (
        CrankshaftUIShell._objective_tree_structural_depth_label(
            shell,
            depth=1,
            child_count=1,
            role="workstream",
        )
        == "Workstream"
    )
    assert (
        CrankshaftUIShell._objective_tree_structural_depth_label(
            shell,
            depth=2,
            child_count=1,
            role="workstream",
        )
        == "Child Objective"
    )
    assert (
        CrankshaftUIShell._objective_tree_structural_depth_label(
            shell,
            depth=3,
            child_count=0,
            role="leaf",
        )
        == "Leaf Task"
    )

    print("PASS: structural_depth_label_helper_maps_four_level_model")
    print()


def test_main_view_shows_structural_depth_legend_and_node_labels() -> None:
    tree, root, workstream, child_objective, leaf = build_four_level_tree()
    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=child_objective.objective_node_id,
    )

    text = CrankshaftUIShell._format_objective_tree_main_view(shell)

    assert "V5.3.4 Structural role/depth UX." in text
    assert "STRUCTURAL DEPTH LEGEND" in text
    assert "Depth 0 = Root Objective" in text
    assert "Depth 1 = Workstream" in text
    assert "Depth 2 = Child Objective" in text
    assert "Depth 3+ = Leaf Task" in text

    assert "Grandparent Demo Objective" in text
    assert "[Root Objective]" in text

    assert "Workstream Planning Branch" in text
    assert "[Workstream]" in text

    assert "Child Objective Package" in text
    assert "[Child Objective]" in text

    assert "Leaf Task Draft" in text
    assert "[Leaf Task]" in text

    assert "structural_level=Root Objective" in text
    assert "structural_level=Workstream" in text
    assert "structural_level=Child Objective" in text
    assert "structural_level=Leaf Task" in text
    assert "operator_role_hint=" in text

    # Raw IDs stay available as secondary developer text.
    root_compact_id = CrankshaftUIShell._objective_tree_readable_node_id(shell, root)
    leaf_compact_id = CrankshaftUIShell._objective_tree_readable_node_id(shell, leaf)

    assert f"id={root_compact_id}" in text
    assert f"id={leaf_compact_id}" in text

    print("PASS: main_view_shows_structural_depth_legend_and_node_labels")
    print()


def test_selected_detail_panel_shows_structural_level_and_operator_hint() -> None:
    tree, root, workstream, child_objective, leaf = build_four_level_tree()
    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=workstream.objective_node_id,
    )

    text = CrankshaftUIShell._format_selected_objective_detail_panel(shell)

    assert "SELECTED OBJECTIVE DETAIL" in text
    assert "Selected: Workstream Planning Branch" in text
    assert "Depth: 1" in text
    assert "Structural Level: Workstream" in text
    assert "Operator Role Hint: Parent workstream with child objectives" in text
    assert "Position: Parent workstream with child objectives" in text
    assert "Children: 1" in text

    print("PASS: selected_detail_panel_shows_structural_level_and_operator_hint")
    print()


def test_leaf_selected_detail_panel_shows_leaf_task_language() -> None:
    tree, root, workstream, child_objective, leaf = build_four_level_tree()
    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=leaf.objective_node_id,
    )

    text = CrankshaftUIShell._format_selected_objective_detail_panel(shell)

    assert "Selected: Leaf Task Draft" in text
    assert "Depth: 3" in text
    assert "Structural Level: Leaf Task" in text
    assert "Operator Role Hint: Leaf task / terminal execution candidate" in text
    assert "Children: 0" in text

    print("PASS: leaf_selected_detail_panel_shows_leaf_task_language")
    print()


def test_v5_3_4_preserves_display_only_boundary() -> None:
    methods = [
        CrankshaftUIShell._objective_tree_structural_depth_label,
        CrankshaftUIShell._objective_tree_operator_role_hint,
        CrankshaftUIShell._format_objective_tree_structural_role_line,
        CrankshaftUIShell._format_objective_tree_main_view,
        CrankshaftUIShell._format_selected_objective_detail_panel,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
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
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_3_4_preserves_display_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.3.4 STRUCTURAL ROLE / DEPTH UX TESTS")
    print("=" * 80)
    print()

    test_structural_depth_label_helper_maps_four_level_model()
    test_main_view_shows_structural_depth_legend_and_node_labels()
    test_selected_detail_panel_shows_structural_level_and_operator_hint()
    test_leaf_selected_detail_panel_shows_leaf_task_language()
    test_v5_3_4_preserves_display_only_boundary()

    print("=" * 80)
    print("ALL V5.3.4 STRUCTURAL ROLE / DEPTH UX TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()
