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
# PROJECT CRANKSHAFT V5.3.5
# MULTI-LEVEL TREE READABILITY CLEANUP TESTS
# ============================================================
#
# Purpose:
# - Make text ObjectiveTree shape readable across multiple levels.
# - Keep IDs available as secondary debug text.
# - Show branch markers, selected markers, depth summary, parent labels,
#   structural level labels, and role/status cues.
#
# Boundary:
# - Display only.
# - No ObjectiveTree mutation.
# - No ParentOrchestration mutation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.


def build_readability_tree():
    tree = make_objective_tree(label="V5.3.5 Readability Demo")

    root = tree.add_root_node(
        label="Root Demo Objective",
        objective_field_ref="field_root",
        description="Root objective.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    workstream_a = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Workstream A",
        objective_field_ref="field_workstream_a",
        description="First workstream.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    workstream_b = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Workstream B",
        objective_field_ref="field_workstream_b",
        description="Second workstream.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    child_a1 = tree.add_child_node(
        parent_objective_node_id=workstream_a.objective_node_id,
        label="Child Objective A1",
        objective_field_ref="field_child_a1",
        description="Child objective A1.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    leaf_a1 = tree.add_child_node(
        parent_objective_node_id=child_a1.objective_node_id,
        label="Leaf Task A1 Draft",
        objective_field_ref="field_leaf_a1",
        description="Leaf task A1.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    return tree, root, workstream_a, workstream_b, child_a1, leaf_a1


def make_shell_stub(*, tree, selected_objective_node_id=None):
    return SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.3.5 readability fixture.",
        parent_orchestration_unit=None,
        latest_selected_node_decomposition_result=None,
        latest_selected_node_decomposition_message=(
            "No selected-node sub-decomposition proposal has been generated yet."
        ),
        latest_decomposition_parent_approval_result=None,
        latest_objective_tree_linkage_result=None,
    )


def test_branch_marker_helper_marks_root_middle_and_final_siblings() -> None:
    tree, root, workstream_a, workstream_b, child_a1, leaf_a1 = build_readability_tree()
    shell = SimpleNamespace()

    assert (
        CrankshaftUIShell._objective_tree_branch_marker_for_node(shell, tree, root)
        == "*"
    )
    assert (
        CrankshaftUIShell._objective_tree_branch_marker_for_node(
            shell,
            tree,
            workstream_a,
        )
        == "+-"
    )
    assert (
        CrankshaftUIShell._objective_tree_branch_marker_for_node(
            shell,
            tree,
            workstream_b,
        )
        == "`-"
    )

    print("PASS: branch_marker_helper_marks_root_middle_and_final_siblings")
    print()


def test_main_view_shows_readability_legend_depth_summary_and_branch_markers() -> None:
    tree, root, workstream_a, workstream_b, child_a1, leaf_a1 = build_readability_tree()
    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=child_a1.objective_node_id,
    )

    text = CrankshaftUIShell._format_objective_tree_main_view(shell)

    assert "V5.3.5 Multi-level tree readability cleanup." in text
    assert "TEXT TREE LEGEND" in text
    assert "*  root objective" in text
    assert "+- branch node with siblings after it" in text
    assert "`- final sibling at this level" in text
    assert "IDs are kept as compact secondary debug text." in text

    assert "Depth Summary:" in text
    assert "depth 0: 1" in text
    assert "depth 1: 2" in text
    assert "depth 2: 1" in text
    assert "depth 3: 1" in text

    assert "   * Root Demo Objective" in text or "* Root Demo Objective" in text
    assert "+- Workstream A" in text
    assert "`- Workstream B" in text
    assert ">>" in text
    assert "Child Objective A1" in text
    assert "Leaf Task A1 Draft" in text

    print("PASS: main_view_shows_readability_legend_depth_summary_and_branch_markers")
    print()


def test_main_view_node_blocks_include_parent_children_role_and_compact_id() -> None:
    tree, root, workstream_a, workstream_b, child_a1, leaf_a1 = build_readability_tree()
    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=leaf_a1.objective_node_id,
    )

    text = CrankshaftUIShell._format_objective_tree_main_view(shell)

    assert "depth=0; children=2; parent=none" in text
    assert "depth=1; children=1; parent=Root Demo Objective" in text
    assert "depth=2; children=1; parent=Workstream A" in text
    assert "depth=3; children=0; parent=Child Objective A1" in text

    assert "structural_level=Root Objective" in text
    assert "structural_level=Workstream" in text
    assert "structural_level=Child Objective" in text
    assert "structural_level=Leaf Task" in text

    assert "role=" in text
    assert "role_label=" in text
    assert "role_source=" in text
    assert "id=" in text

    print("PASS: main_view_node_blocks_include_parent_children_role_and_compact_id")
    print()


def test_readable_node_id_helper_keeps_ids_secondary_and_compact() -> None:
    shell = SimpleNamespace()
    node = SimpleNamespace(objective_node_id="objective_node_1234567890abcdef_longtail")

    compact = CrankshaftUIShell._objective_tree_readable_node_id(shell, node)

    assert compact == "objective_node_123..."

    print("PASS: readable_node_id_helper_keeps_ids_secondary_and_compact")
    print()


def test_v5_3_5_preserves_display_only_boundary() -> None:
    methods = [
        CrankshaftUIShell._objective_tree_node_children_for_display,
        CrankshaftUIShell._objective_tree_node_parent_label_for_display,
        CrankshaftUIShell._objective_tree_readable_node_id,
        CrankshaftUIShell._objective_tree_branch_marker_for_node,
        CrankshaftUIShell._objective_tree_readable_indent_for_node,
        CrankshaftUIShell._objective_tree_node_line_for_main_view,
        CrankshaftUIShell._format_objective_tree_main_view,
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

    print("PASS: v5_3_5_preserves_display_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.3.5 MULTI-LEVEL TREE READABILITY CLEANUP TESTS")
    print("=" * 80)
    print()

    test_branch_marker_helper_marks_root_middle_and_final_siblings()
    test_main_view_shows_readability_legend_depth_summary_and_branch_markers()
    test_main_view_node_blocks_include_parent_children_role_and_compact_id()
    test_readable_node_id_helper_keeps_ids_secondary_and_compact()
    test_v5_3_5_preserves_display_only_boundary()

    print("=" * 80)
    print("ALL V5.3.5 MULTI-LEVEL TREE READABILITY CLEANUP TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()