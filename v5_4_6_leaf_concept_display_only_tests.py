from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    make_objective_tree,
)

from objective_tree_visual_skeleton import (
    LEAF_CONCEPT_VERSION,
    LEAF_DISPLAY_SEMANTICS,
    build_selected_path_visual_map,
    format_leaf_concept_display_notes,
    format_selected_path_visual_map,
    is_leaf_candidate_node,
    leaf_candidate_reason_for_node,
    leaf_display_semantics_for_node,
    leaf_future_notes_for_node,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.4.6
# LEAF CONCEPT INTEGRATION — DISPLAY ONLY TESTS
# ============================================================
#
# Purpose:
# - Preserve the leaf concept in the visual skeleton.
# - Prove leaves are visual/structural markers only in V5.4.
# - Prove no leaf execution semantics, RuntimeTasks, Judgment routing, or
#   sibling circuits are introduced.
#
# Boundary:
# - Display/model only.
# - No ObjectiveTree mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No Judgment routing.
# - No leaf execution semantics.


def build_leaf_concept_tree():
    tree = make_objective_tree(label="V5.4.6 Leaf Concept Demo")

    root = tree.add_root_node(
        label="Root Leaf Demo Objective",
        objective_field_ref="field_root",
        description="Root objective.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    workstream_with_children = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Workstream With Children",
        objective_field_ref="field_workstream_with_children",
        description="Branch with children.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    workstream_leaf_candidate = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Workstream Leaf Candidate",
        objective_field_ref="field_workstream_leaf",
        description="No-child workstream-style leaf candidate.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    child_with_leaf = tree.add_child_node(
        parent_objective_node_id=workstream_with_children.objective_node_id,
        label="Child With Leaf",
        objective_field_ref="field_child_with_leaf",
        description="Child with lower leaf.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    depth_three_leaf = tree.add_child_node(
        parent_objective_node_id=child_with_leaf.objective_node_id,
        label="Depth Three Leaf Candidate",
        objective_field_ref="field_depth_three_leaf",
        description="Depth-3 leaf candidate.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    return (
        tree,
        root,
        workstream_with_children,
        workstream_leaf_candidate,
        child_with_leaf,
        depth_three_leaf,
    )


def test_leaf_candidate_reasoning_is_display_only_and_not_depth_locked() -> None:
    (
        tree,
        root,
        workstream_with_children,
        workstream_leaf_candidate,
        child_with_leaf,
        depth_three_leaf,
    ) = build_leaf_concept_tree()

    assert is_leaf_candidate_node(root) is False
    assert leaf_candidate_reason_for_node(root) == "root_not_leaf_candidate"

    assert is_leaf_candidate_node(workstream_with_children) is False
    assert (
        leaf_candidate_reason_for_node(workstream_with_children)
        == "has_visible_children_not_leaf_candidate"
    )

    # V5.4.6 preserves the idea that leaves are not permanently locked to
    # depth 3+. A non-root no-child node can be displayed as a leaf candidate.
    assert is_leaf_candidate_node(workstream_leaf_candidate) is True
    assert (
        leaf_candidate_reason_for_node(workstream_leaf_candidate)
        == "non_root_no_visible_children"
    )

    assert is_leaf_candidate_node(depth_three_leaf) is True
    assert (
        leaf_candidate_reason_for_node(depth_three_leaf)
        == "depth_3_plus_terminal_candidate"
    )

    print("PASS: leaf_candidate_reasoning_is_display_only_and_not_depth_locked")
    print()


def test_visual_model_carries_leaf_display_semantics_and_future_notes() -> None:
    (
        tree,
        root,
        workstream_with_children,
        workstream_leaf_candidate,
        child_with_leaf,
        depth_three_leaf,
    ) = build_leaf_concept_tree()

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=workstream_with_children.objective_node_id,
    )

    all_visual_nodes = [
        node
        for band in model.bands
        for node in band.nodes
    ]

    workstream_leaf_node = [
        node
        for node in all_visual_nodes
        if node.objective_node_id == workstream_leaf_candidate.objective_node_id
    ][0]

    assert workstream_leaf_node.is_leaf_candidate is True
    assert workstream_leaf_node.visual_shape == "triangle"
    assert workstream_leaf_node.leaf_candidate_reason == "non_root_no_visible_children"
    assert workstream_leaf_node.leaf_display_semantics == LEAF_DISPLAY_SEMANTICS
    assert "future_leaf_execution_semantics_not_implemented" in (
        workstream_leaf_node.leaf_future_notes
    )
    assert "no_runtime_behavior_added_in_v5_4_6" in (
        workstream_leaf_node.leaf_future_notes
    )

    text = format_selected_path_visual_map(model)

    assert "leaf_reason=non_root_no_visible_children" in text
    assert f"leaf_semantics={LEAF_DISPLAY_SEMANTICS}" in text
    assert "future_leaf_execution_semantics_not_implemented" in text

    print("PASS: visual_model_carries_leaf_display_semantics_and_future_notes")
    print()


def test_leaf_concept_display_notes_preserve_future_questions_without_runtime_behavior() -> None:
    text = format_leaf_concept_display_notes()

    assert "LEAF CONCEPT — DISPLAY ONLY" in text
    assert LEAF_CONCEPT_VERSION in text
    assert LEAF_DISPLAY_SEMANTICS in text
    assert "They do not create RuntimeTasks." in text
    assert "They do not execute work." in text
    assert "They do not route through Judgment." in text
    assert "They do not add Completion behavior." in text
    assert "They do not add sibling-circuit behavior." in text
    assert "When does an objective become a leaf?" in text
    assert "Can parent/workstream/child nodes all spawn leaves directly?" in text

    print("PASS: leaf_concept_display_notes_preserve_future_questions_without_runtime_behavior")
    print()


def test_ui_visual_skeleton_surface_includes_leaf_concept_display_only_block() -> None:
    (
        tree,
        root,
        workstream_with_children,
        workstream_leaf_candidate,
        child_with_leaf,
        depth_three_leaf,
    ) = build_leaf_concept_tree()

    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=workstream_with_children.objective_node_id,
        parent_orchestration_unit=None,
        latest_selected_node_decomposition_result=None,
        latest_selected_node_decomposition_message=(
            "No selected-node sub-decomposition proposal has been generated yet."
        ),
        latest_decomposition_parent_approval_result=None,
        latest_objective_tree_linkage_result=None,
    )

    text = CrankshaftUIShell._format_objective_tree_visual_skeleton_surface(shell)

    assert "V5.4.6 Leaf Concept Integration — Display Only." in text
    assert "LEAF CONCEPT — DISPLAY ONLY" in text
    assert "Display Semantics: display_only_no_execution_semantics" in text
    assert "Workstream Leaf Candidate" in text
    assert "leaf_reason=non_root_no_visible_children" in text
    assert "leaf_semantics=display_only_no_execution_semantics" in text
    assert "future_leaf_execution_semantics_not_implemented" in text
    assert "Does not add leaf execution semantics." in text

    print("PASS: ui_visual_skeleton_surface_includes_leaf_concept_display_only_block")
    print()


def test_v5_4_6_preserves_no_mutation_no_runtime_boundary() -> None:
    (
        tree,
        root,
        workstream_with_children,
        workstream_leaf_candidate,
        child_with_leaf,
        depth_three_leaf,
    ) = build_leaf_concept_tree()

    tree_before = copy.deepcopy(tree.to_dict())

    build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=workstream_with_children.objective_node_id,
    )

    assert tree.to_dict() == tree_before

    methods = [
        is_leaf_candidate_node,
        leaf_candidate_reason_for_node,
        leaf_display_semantics_for_node,
        leaf_future_notes_for_node,
        format_leaf_concept_display_notes,
        build_selected_path_visual_map,
        format_selected_path_visual_map,
        CrankshaftUIShell._format_objective_tree_visual_skeleton_surface,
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
        "assign_triad_to_objective_node(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_4_6_preserves_no_mutation_no_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.4.6 LEAF CONCEPT DISPLAY ONLY TESTS")
    print("=" * 80)
    print()

    test_leaf_candidate_reasoning_is_display_only_and_not_depth_locked()
    test_visual_model_carries_leaf_display_semantics_and_future_notes()
    test_leaf_concept_display_notes_preserve_future_questions_without_runtime_behavior()
    test_ui_visual_skeleton_surface_includes_leaf_concept_display_only_block()
    test_v5_4_6_preserves_no_mutation_no_runtime_boundary()

    print("=" * 80)
    print("ALL V5.4.6 LEAF CONCEPT DISPLAY ONLY TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()