from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree
from objective_tree_visual_skeleton import (
    BAND_CHILD_OBJECTIVE,
    ObjectiveTreeVisualBand,
    build_selected_path_visual_map,
)
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.15.10.1
# DIRECT BAND 3 RENDER REPAIR TESTS
# ============================================================
#
# Purpose:
# - Fix live UI issue where selecting a parent/workstream still leaves
#   Band 3 empty.
# - Directly supplies render nodes for Band 3 when selected depth-1 node
#   has immediate children.
#
# Boundary:
# - UI render repair only.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No true generated leaf-task architecture.


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def make_empty_child_band(model):
    child_band = model.get_band(BAND_CHILD_OBJECTIVE)

    assert child_band is not None

    return ObjectiveTreeVisualBand(
        band_id=child_band.band_id,
        label=child_band.label,
        depth=child_band.depth,
        nodes=[],
        selected_node_id=child_band.selected_node_id,
        path_node_id=child_band.path_node_id,
        empty_message="Forced empty child band for V5.15.10.1 test.",
    )


def test_direct_band3_render_repair_contract_exists() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "_v5_15_10_1_render_nodes_for_band" in source
    assert "BAND_CHILD_OBJECTIVE" in source
    assert "visual_node_from_objective_node" in source
    assert "Does not implement true generated leaf-task architecture" in source

    print("PASS: direct_band3_render_repair_contract_exists")
    print()


def test_direct_band3_render_nodes_for_selected_character_system() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    empty_child_band = make_empty_child_band(model)

    shell = SimpleNamespace()

    rendered_nodes = CrankshaftUIShell._v5_15_10_1_render_nodes_for_band(
        shell,
        model=model,
        tree=tree,
        selected_id=character_system.objective_node_id,
        band=empty_child_band,
    )

    labels = [node.label for node in rendered_nodes]

    assert labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    assert all(node.depth == 2 for node in rendered_nodes)
    assert all(node.is_direct_child_of_selected for node in rendered_nodes)

    print("PASS: direct_band3_render_nodes_for_selected_character_system")
    print(labels)
    print()


def test_direct_band3_render_nodes_for_selected_story_foundation() -> None:
    tree = build_default_novel_objective_tree()
    story_foundation = find_node_by_label(tree, "Story Foundation")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=story_foundation.objective_node_id,
    )

    empty_child_band = make_empty_child_band(model)

    shell = SimpleNamespace()

    rendered_nodes = CrankshaftUIShell._v5_15_10_1_render_nodes_for_band(
        shell,
        model=model,
        tree=tree,
        selected_id=story_foundation.objective_node_id,
        band=empty_child_band,
    )

    labels = [node.label for node in rendered_nodes]

    assert labels == [
        "Premise and Genre",
        "Reader Promise and Tone",
        "Theme and Central Question",
    ]

    assert all(node.depth == 2 for node in rendered_nodes)
    assert all(node.is_direct_child_of_selected for node in rendered_nodes)

    print("PASS: direct_band3_render_nodes_for_selected_story_foundation")
    print(labels)
    print()


def test_direct_band3_does_not_duplicate_root_workstreams() -> None:
    tree = build_default_novel_objective_tree()
    root = find_node_by_label(tree, "Write a Novel")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
    )

    empty_child_band = make_empty_child_band(model)

    shell = SimpleNamespace()

    rendered_nodes = CrankshaftUIShell._v5_15_10_1_render_nodes_for_band(
        shell,
        model=model,
        tree=tree,
        selected_id=root.objective_node_id,
        band=empty_child_band,
    )

    assert rendered_nodes == []

    print("PASS: direct_band3_does_not_duplicate_root_workstreams")
    print()


def test_render_loop_uses_direct_band3_render_nodes() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_objective_tree_card_map_surface)

    assert "_v5_15_10_1_render_nodes_for_band" in source
    assert "rendered_band_nodes" in source
    assert "for card_index, visual_node in enumerate(rendered_band_nodes)" in source

    print("PASS: render_loop_uses_direct_band3_render_nodes")
    print()


def test_v5_15_10_1_preserves_execution_boundaries() -> None:
    source = inspect.getsource(CrankshaftUIShell._v5_15_10_1_render_nodes_for_band)

    forbidden = [
        "create_runtime_task",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle",
        "create_leaf_task",
        "spawn_leaf",
        "LeafTask(",
        "execute_leaf",
        "attach_parent_synthesis_artifact",
        "generate_child_output",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_15_10_1_preserves_execution_boundaries")
    print()


if __name__ == "__main__":
    test_direct_band3_render_repair_contract_exists()
    test_direct_band3_render_nodes_for_selected_character_system()
    test_direct_band3_render_nodes_for_selected_story_foundation()
    test_direct_band3_does_not_duplicate_root_workstreams()
    test_render_loop_uses_direct_band3_render_nodes()
    test_v5_15_10_1_preserves_execution_boundaries()

    print("ALL V5.15.10.1 DIRECT BAND 3 RENDER REPAIR TESTS PASSED")