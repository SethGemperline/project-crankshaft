from __future__ import annotations

import inspect
from types import SimpleNamespace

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
    build_selected_path_visual_map,
    display_badges_for_node,
    format_selected_path_visual_map,
    is_leaf_candidate_node,
    visual_language_for_node,
    visual_token_for_node,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.4.3
# NODE AND LEAF VISUAL LANGUAGE TESTS
# ============================================================
#
# Purpose:
# - Distinguish stable objective nodes from leaf/task candidates.
# - Add circle-like tokens for objective nodes and triangle-like tokens for
#   leaf candidates.
# - Add selected/path/option emphasis and compact display badges.
#
# Boundary:
# - Display/model only.
# - No ObjectiveTree mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No leaf execution semantics.


def build_visual_language_tree():
    tree = make_objective_tree(label="V5.4.3 Visual Language Demo")

    root = tree.add_root_node(
        label="Root Visual Language Objective",
        objective_field_ref="field_root",
        description="Root objective.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    workstream = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Display Workstream",
        objective_field_ref="field_workstream",
        description="Workstream with child objectives.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    child = tree.add_child_node(
        parent_objective_node_id=workstream.objective_node_id,
        label="Display Child Objective",
        objective_field_ref="field_child",
        description="Child objective with lower candidate.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    leaf = tree.add_child_node(
        parent_objective_node_id=child.objective_node_id,
        label="Display Leaf Candidate",
        objective_field_ref="field_leaf",
        description="Leaf-style bounded candidate.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    sibling_leaf_candidate = tree.add_child_node(
        parent_objective_node_id=workstream.objective_node_id,
        label="Sibling Leaf Candidate",
        objective_field_ref="field_sibling_leaf",
        description="Depth-2 no-child candidate.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    return tree, root, workstream, child, leaf, sibling_leaf_candidate


def test_leaf_candidate_inference_does_not_turn_root_into_leaf() -> None:
    tree = make_objective_tree(label="Root Only Demo")

    root = tree.add_root_node(
        label="Root Only Objective",
        objective_field_ref="field_root",
        description="Root only.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    assert is_leaf_candidate_node(root) is False
    assert visual_language_for_node(root) == "objective_node"

    print("PASS: leaf_candidate_inference_does_not_turn_root_into_leaf")
    print()


def test_visual_tokens_distinguish_selected_path_option_and_leaf_shapes() -> None:
    assert visual_token_for_node(
        visual_shape="circle",
        visual_emphasis="selected",
    ) == "●"
    assert visual_token_for_node(
        visual_shape="circle",
        visual_emphasis="path",
    ) == "◉"
    assert visual_token_for_node(
        visual_shape="circle",
        visual_emphasis="option",
    ) == "○"
    assert visual_token_for_node(
        visual_shape="triangle",
        visual_emphasis="selected",
    ) == "▲"
    assert visual_token_for_node(
        visual_shape="triangle",
        visual_emphasis="option",
    ) == "△"

    print("PASS: visual_tokens_distinguish_selected_path_option_and_leaf_shapes")
    print()


def test_selected_path_model_marks_objectives_and_leaf_candidates() -> None:
    tree, root, workstream, child, leaf, sibling_leaf_candidate = (
        build_visual_language_tree()
    )

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=child.objective_node_id,
    )

    root_band = model.get_band(BAND_ROOT_GRANDPARENT)
    parent_band = model.get_band(BAND_PARENT_WORKSTREAM)
    child_band = model.get_band(BAND_CHILD_OBJECTIVE)
    leaf_band = model.get_band(BAND_LEAF_CANDIDATE)

    assert root_band is not None
    assert parent_band is not None
    assert child_band is not None
    assert leaf_band is not None

    root_node = root_band.nodes[0]
    workstream_node = parent_band.nodes[0]
    selected_child_node = [
        node for node in child_band.nodes if node.objective_node_id == child.objective_node_id
    ][0]
    sibling_leaf_node = [
        node
        for node in child_band.nodes
        if node.objective_node_id == sibling_leaf_candidate.objective_node_id
    ][0]
    leaf_node = leaf_band.nodes[0]

    assert root_node.visual_shape == "circle"
    assert root_node.visual_token == "◉"
    assert root_node.visual_language == "objective_node"
    assert "[OBJECTIVE NODE]" in root_node.display_badges

    assert workstream_node.visual_shape == "circle"
    assert workstream_node.visual_token == "◉"
    assert workstream_node.visual_language == "objective_node"

    assert selected_child_node.visual_shape == "circle"
    assert selected_child_node.visual_token == "●"
    assert selected_child_node.visual_fill == "filled"
    assert selected_child_node.visual_emphasis == "selected"
    assert "[SELECTED]" in selected_child_node.display_badges

    assert sibling_leaf_node.visual_shape == "triangle"
    assert sibling_leaf_node.visual_token == "△"
    assert sibling_leaf_node.visual_language == "leaf_candidate"
    assert "[LEAF CANDIDATE]" in sibling_leaf_node.display_badges

    assert leaf_node.visual_shape == "triangle"
    assert leaf_node.visual_token == "△"
    assert leaf_node.is_direct_child_of_selected is True
    assert "[DIRECT CHILD]" in leaf_node.display_badges

    print("PASS: selected_path_model_marks_objectives_and_leaf_candidates")
    print()


def test_visual_map_formatter_includes_tokens_badges_and_language() -> None:
    tree, root, workstream, child, leaf, sibling_leaf_candidate = (
        build_visual_language_tree()
    )

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=child.objective_node_id,
    )

    text = format_selected_path_visual_map(model)

    assert "● Display Child Objective" in text
    assert "△ Display Leaf Candidate" in text
    assert "visual_language=objective_node" in text
    assert "visual_language=leaf_candidate" in text
    assert "[OBJECTIVE NODE]" in text
    assert "[LEAF CANDIDATE]" in text
    assert "[SELECTED]" in text
    assert "[DIRECT CHILD]" in text

    print("PASS: visual_map_formatter_includes_tokens_badges_and_language")
    print()


def test_ui_visual_skeleton_surface_exposes_node_leaf_visual_language() -> None:
    tree, root, workstream, child, leaf, sibling_leaf_candidate = (
        build_visual_language_tree()
    )

    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=child.objective_node_id,
        parent_orchestration_unit=None,
        latest_selected_node_decomposition_result=None,
        latest_selected_node_decomposition_message=(
            "No selected-node sub-decomposition proposal has been generated yet."
        ),
        latest_decomposition_parent_approval_result=None,
        latest_objective_tree_linkage_result=None,
    )

    text = CrankshaftUIShell._format_objective_tree_visual_skeleton_surface(shell)

    assert "V5.4.3 Node and Leaf Visual Language." in text
    assert "VISUAL LANGUAGE" in text

    assert "● selected objective node" in text
    assert "△ leaf / one-shot candidate option" in text
    assert "[OBJECTIVE NODE]" in text
    assert "[LEAF CANDIDATE]" in text

    assert "● Display Child Objective" in text
    assert "△ Display Leaf Candidate" in text
    assert "visual_language=objective_node" in text
    assert "visual_language=leaf_candidate" in text

    print("PASS: ui_visual_skeleton_surface_exposes_node_leaf_visual_language")
    print()


def test_v5_4_3_preserves_display_only_boundary() -> None:
    methods = [
        is_leaf_candidate_node,
        visual_language_for_node,
        visual_token_for_node,
        display_badges_for_node,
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
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_4_3_preserves_display_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.4.3 NODE AND LEAF VISUAL LANGUAGE TESTS")
    print("=" * 80)
    print()

    test_leaf_candidate_inference_does_not_turn_root_into_leaf()
    test_visual_tokens_distinguish_selected_path_option_and_leaf_shapes()
    test_selected_path_model_marks_objectives_and_leaf_candidates()
    test_visual_map_formatter_includes_tokens_badges_and_language()
    test_ui_visual_skeleton_surface_exposes_node_leaf_visual_language()
    test_v5_4_3_preserves_display_only_boundary()

    print("=" * 80)
    print("ALL V5.4.3 NODE AND LEAF VISUAL LANGUAGE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()