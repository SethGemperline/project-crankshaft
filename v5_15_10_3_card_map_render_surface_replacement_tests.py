from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.15.10.3
# CARD MAP RENDER SURFACE REPLACEMENT TESTS
# ============================================================
#
# Purpose:
# - Replace the full card-map render function with a stable V5.15 path.
# - Ensure visible card rendering uses rendered_band_nodes consistently.
# - Preserve legacy bottom workflow demotion.
#
# Boundary:
# - UI render/layout only.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No true generated leaf-task architecture.


def test_card_map_render_surface_uses_v5_15_rendered_band_nodes() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_objective_tree_card_map_surface)

    assert "V5.15.10.3 stable card-map render surface" in source
    assert "rendered_band_nodes" in source
    assert "_v5_15_10_1_render_nodes_for_band" in source
    assert "for card_index, visual_node in enumerate(rendered_band_nodes)" in source

    print("PASS: card_map_render_surface_uses_v5_15_rendered_band_nodes")
    print()


def test_card_map_render_surface_preserves_model_repair_and_legacy_gate() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_objective_tree_card_map_surface)

    assert "build_selected_path_visual_map" in source
    assert "_v5_15_10_restore_selected_parent_child_band" in source
    assert "_v5_15_8_legacy_bottom_workflow_enabled" in source
    assert "Show Legacy Workflow" in source
    assert "_render_v5_10_center_workflow_surface" in source

    build_index = source.find("build_selected_path_visual_map")
    repair_index = source.find("_v5_15_10_restore_selected_parent_child_band")
    render_index = source.find("_v5_15_10_1_render_nodes_for_band")
    legacy_index = source.find("_v5_15_8_legacy_bottom_workflow_enabled")

    assert build_index != -1
    assert repair_index != -1
    assert render_index != -1
    assert legacy_index != -1
    assert build_index < repair_index < render_index < legacy_index

    print("PASS: card_map_render_surface_preserves_model_repair_and_legacy_gate")
    print()


def test_card_map_render_surface_preserves_empty_tree_fallback() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_objective_tree_card_map_surface)

    assert "No ObjectiveTree state is available for the Objective Agent Map." in source
    assert "return True" in source

    print("PASS: card_map_render_surface_preserves_empty_tree_fallback")
    print()


def test_v5_15_10_3_preserves_execution_boundaries() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_objective_tree_card_map_surface)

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

    print("PASS: v5_15_10_3_preserves_execution_boundaries")
    print()


if __name__ == "__main__":
    test_card_map_render_surface_uses_v5_15_rendered_band_nodes()
    test_card_map_render_surface_preserves_model_repair_and_legacy_gate()
    test_card_map_render_surface_preserves_empty_tree_fallback()
    test_v5_15_10_3_preserves_execution_boundaries()

    print("ALL V5.15.10.3 CARD MAP RENDER SURFACE REPLACEMENT TESTS PASSED")