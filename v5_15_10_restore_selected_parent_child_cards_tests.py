from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree
from objective_tree_visual_skeleton import (
    ObjectiveTreeVisualBand,
    build_selected_path_visual_map,
)
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.15.10
# RESTORE SELECTED PARENT CHILD CARDS TESTS
# ============================================================
#
# Purpose:
# - Repair manual UI issue where selecting Character System left Band 3 empty.
# - Ensure selected parent/workstream immediate children appear in the live map.
#
# Boundary:
# - UI display/model repair only.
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


def force_empty_child_band(model):
    bands = list(model.bands)

    for index, band in enumerate(bands):
        if band.label == "Child Objective":
            bands[index] = ObjectiveTreeVisualBand(
                band_id=band.band_id,
                label=band.label,
                depth=band.depth,
                nodes=[],
                selected_node_id=band.selected_node_id,
                path_node_id=band.path_node_id,
                empty_message="Forced empty for V5.15.10 regression test.",
            )
            break

    model.bands[:] = bands
    return model


def test_restore_selected_parent_child_cards_contract_exists() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "_v5_15_10_restore_selected_parent_child_band" in source
    assert "visual_node_from_objective_node" in source
    assert "ObjectiveTreeVisualBand" in source
    assert "Does not implement true generated leaf-task architecture" in source

    print("PASS: restore_selected_parent_child_cards_contract_exists")
    print()


def test_selected_character_system_child_band_restored_when_empty() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )
    model = force_empty_child_band(model)

    shell = SimpleNamespace()

    repaired = CrankshaftUIShell._v5_15_10_restore_selected_parent_child_band(
        shell,
        model=model,
        tree=tree,
        selected_id=character_system.objective_node_id,
    )

    child_band = repaired.get_band("child_objective")

    assert child_band is not None
    assert child_band.node_count == 3

    labels = [node.label for node in child_band.nodes]

    assert labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    assert all(node.is_direct_child_of_selected for node in child_band.nodes)

    print("PASS: selected_character_system_child_band_restored_when_empty")
    print(labels)
    print()


def test_restore_does_not_replace_existing_child_band() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    child_band_before = model.get_band("child_objective")
    assert child_band_before is not None

    original_labels = [node.label for node in child_band_before.nodes]

    shell = SimpleNamespace()

    repaired = CrankshaftUIShell._v5_15_10_restore_selected_parent_child_band(
        shell,
        model=model,
        tree=tree,
        selected_id=character_system.objective_node_id,
    )

    child_band_after = repaired.get_band("child_objective")
    assert child_band_after is not None

    repaired_labels = [node.label for node in child_band_after.nodes]

    assert repaired_labels == original_labels

    print("PASS: restore_does_not_replace_existing_child_band")
    print(repaired_labels)
    print()


def test_render_surface_calls_restore_helper_after_model_build() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_objective_tree_card_map_surface)

    assert "build_selected_path_visual_map" in source
    assert "_v5_15_10_restore_selected_parent_child_band" in source

    build_index = source.find("build_selected_path_visual_map")
    repair_index = source.find("_v5_15_10_restore_selected_parent_child_band")
    loop_index = source.find("for band_index, band in enumerate(model.bands")

    assert build_index != -1
    assert repair_index != -1
    assert loop_index != -1
    assert build_index < repair_index < loop_index

    print("PASS: render_surface_calls_restore_helper_after_model_build")
    print()


def test_v5_15_10_does_not_change_execution_boundaries() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_15_10_restore_selected_parent_child_band
    )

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

    print("PASS: v5_15_10_does_not_change_execution_boundaries")
    print()

def test_restore_does_not_duplicate_root_workstreams_into_child_band() -> None:
    tree = build_default_novel_objective_tree()
    root = find_node_by_label(tree, "Write a Novel")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
    )

    shell = SimpleNamespace()

    repaired = CrankshaftUIShell._v5_15_10_restore_selected_parent_child_band(
        shell,
        model=model,
        tree=tree,
        selected_id=root.objective_node_id,
    )

    parent_band = repaired.get_band("parent_workstream")
    child_band = repaired.get_band("child_objective")

    assert parent_band is not None
    assert child_band is not None

    parent_labels = [node.label for node in parent_band.nodes]
    child_labels = [node.label for node in child_band.nodes]

    assert parent_labels == [
        "Story Foundation",
        "Character System",
        "Plot and Chapter Structure",
        "Setting and World Context",
        "Draft and Review Pipeline",
    ]

    # Root's immediate children are workstreams. They must not be duplicated
    # into the Child Objective band.
    assert child_labels != parent_labels

    print("PASS: restore_does_not_duplicate_root_workstreams_into_child_band")
    print()

if __name__ == "__main__":
    test_restore_selected_parent_child_cards_contract_exists()
    test_selected_character_system_child_band_restored_when_empty()
    test_restore_does_not_replace_existing_child_band()
    test_render_surface_calls_restore_helper_after_model_build()
    test_v5_15_10_does_not_change_execution_boundaries()
    test_restore_does_not_duplicate_root_workstreams_into_child_band()

    print("ALL V5.15.10 RESTORE SELECTED PARENT CHILD CARDS TESTS PASSED")