from __future__ import annotations

import copy
import inspect

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    make_objective_tree,
)

from objective_tree_visual_skeleton import (
    BAND_CHILD_OBJECTIVE,
    BAND_LEAF_CANDIDATE,
    BAND_PARENT_WORKSTREAM,
    BAND_ROOT_GRANDPARENT,
    VISUAL_SKELETON_MODEL_VERSION,
    build_selected_path_visual_map,
    format_selected_path_visual_map,
    structural_level_for_depth,
)


# ============================================================
# PROJECT CRANKSHAFT V5.4.1
# SELECTED-PATH VISUAL MAP MODEL TESTS
# ============================================================
#
# Purpose:
# - Build a lightweight selected-path visual map model from ObjectiveTree.
# - Prove the model knows selected node, lineage, siblings, direct descendants,
#   four visual bands, structural labels, and display role hints.
#
# Boundary:
# - Model/helper only.
# - No ui_shell.py changes.
# - No ObjectiveTree mutation.
# - No ParentOrchestration mutation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No full graph-layout engine.


def build_four_level_tree():
    tree = make_objective_tree(label="V5.4 Selected-Path Visual Map Demo")

    root = tree.add_root_node(
        label="Root Demo Objective",
        objective_field_ref="field_root",
        description="Top-level project frame.",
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
        description="Child objective under Workstream A.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    child_a2 = tree.add_child_node(
        parent_objective_node_id=workstream_a.objective_node_id,
        label="Child Objective A2",
        objective_field_ref="field_child_a2",
        description="Second child objective under Workstream A.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    leaf_a1 = tree.add_child_node(
        parent_objective_node_id=child_a1.objective_node_id,
        label="Leaf Task A1 Draft",
        objective_field_ref="field_leaf_a1",
        description="Leaf-style bounded one-shot candidate.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    return tree, root, workstream_a, workstream_b, child_a1, child_a2, leaf_a1


def labels_for_band(model, band_id):
    band = model.get_band(band_id)
    assert band is not None

    return [node.label for node in band.nodes]


def selected_labels_for_band(model, band_id):
    band = model.get_band(band_id)
    assert band is not None

    return [node.label for node in band.nodes if node.is_selected]


def test_structural_level_for_depth_uses_four_band_display_language() -> None:
    assert structural_level_for_depth(0) == "Root / Grandparent"
    assert structural_level_for_depth(1) == "Parent / Workstream"
    assert structural_level_for_depth(2) == "Child Objective"
    assert structural_level_for_depth(3) == "Leaf / One-Shot Candidate"
    assert structural_level_for_depth(9) == "Leaf / One-Shot Candidate"

    print("PASS: structural_level_for_depth_uses_four_band_display_language")
    print()


def test_selected_path_model_for_depth_two_node_shows_lineage_siblings_and_leaf_band() -> None:
    tree, root, workstream_a, workstream_b, child_a1, child_a2, leaf_a1 = (
        build_four_level_tree()
    )

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=child_a1.objective_node_id,
    )

    assert model.model_version == VISUAL_SKELETON_MODEL_VERSION
    assert model.root_node_id == root.objective_node_id
    assert model.selected_node_id == child_a1.objective_node_id
    assert model.selected_label == "Child Objective A1"
    assert model.selected_depth == 2

    assert model.lineage_node_ids == [
        root.objective_node_id,
        workstream_a.objective_node_id,
        child_a1.objective_node_id,
    ]
    assert model.lineage_labels == [
        "Root Demo Objective",
        "Workstream A",
        "Child Objective A1",
    ]
    assert model.selected_path_summary == (
        "Root Demo Objective -> Workstream A -> Child Objective A1"
    )

    assert labels_for_band(model, BAND_ROOT_GRANDPARENT) == [
        "Root Demo Objective"
    ]
    assert labels_for_band(model, BAND_PARENT_WORKSTREAM) == [
        "Workstream A",
        "Workstream B",
    ]
    assert labels_for_band(model, BAND_CHILD_OBJECTIVE) == [
        "Child Objective A1",
        "Child Objective A2",
    ]
    assert labels_for_band(model, BAND_LEAF_CANDIDATE) == [
        "Leaf Task A1 Draft"
    ]

    assert selected_labels_for_band(model, BAND_CHILD_OBJECTIVE) == [
        "Child Objective A1"
    ]

    leaf_band = model.get_band(BAND_LEAF_CANDIDATE)
    assert leaf_band is not None
    assert leaf_band.nodes[0].is_direct_child_of_selected is True
    assert leaf_band.nodes[0].visual_shape == "triangle"
    assert leaf_band.nodes[0].structural_level == "Leaf / One-Shot Candidate"

    assert model.direct_descendant_node_ids == [leaf_a1.objective_node_id]

    print("PASS: selected_path_model_for_depth_two_node_shows_lineage_siblings_and_leaf_band")
    print()


def test_selected_path_model_for_root_shows_children_in_parent_band() -> None:
    tree, root, workstream_a, workstream_b, child_a1, child_a2, leaf_a1 = (
        build_four_level_tree()
    )

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
    )

    assert model.selected_node_id == root.objective_node_id
    assert model.selected_depth == 0
    assert model.lineage_labels == ["Root Demo Objective"]

    assert labels_for_band(model, BAND_ROOT_GRANDPARENT) == [
        "Root Demo Objective"
    ]
    assert labels_for_band(model, BAND_PARENT_WORKSTREAM) == [
        "Workstream A",
        "Workstream B",
    ]

    child_band = model.get_band(BAND_CHILD_OBJECTIVE)
    assert child_band is not None
    assert child_band.node_count == 0
    assert "No selected-path nodes" in child_band.empty_message

    print("PASS: selected_path_model_for_root_shows_children_in_parent_band")
    print()


def test_selected_path_model_falls_back_to_root_for_missing_selection() -> None:
    tree, root, workstream_a, workstream_b, child_a1, child_a2, leaf_a1 = (
        build_four_level_tree()
    )

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id="missing_node",
    )

    assert model.selected_node_id == root.objective_node_id
    assert model.selected_label == "Root Demo Objective"
    assert "selected_node_missing_fell_back_to_root" in model.notes

    text = format_selected_path_visual_map(model)

    assert "OBJECTIVETREE SELECTED-PATH VISUAL MAP" in text
    assert "Selected Label: Root Demo Objective" in text
    assert "Root / Grandparent" in text
    assert "Parent / Workstream" in text

    print("PASS: selected_path_model_falls_back_to_root_for_missing_selection")
    print()


def test_v5_4_1_visual_model_preserves_no_mutation_runtime_boundary() -> None:
    tree, root, workstream_a, workstream_b, child_a1, child_a2, leaf_a1 = (
        build_four_level_tree()
    )

    tree_before = copy.deepcopy(tree.to_dict())

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=child_a1.objective_node_id,
    )

    assert model.selected_node_id == child_a1.objective_node_id
    assert tree.to_dict() == tree_before

    source = inspect.getsource(build_selected_path_visual_map)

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
        assert forbidden not in source, forbidden

    print("PASS: v5_4_1_visual_model_preserves_no_mutation_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.4.1 SELECTED-PATH VISUAL MAP MODEL TESTS")
    print("=" * 80)
    print()

    test_structural_level_for_depth_uses_four_band_display_language()
    test_selected_path_model_for_depth_two_node_shows_lineage_siblings_and_leaf_band()
    test_selected_path_model_for_root_shows_children_in_parent_band()
    test_selected_path_model_falls_back_to_root_for_missing_selection()
    test_v5_4_1_visual_model_preserves_no_mutation_runtime_boundary()

    print("=" * 80)
    print("ALL V5.4.1 SELECTED-PATH VISUAL MAP MODEL TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()