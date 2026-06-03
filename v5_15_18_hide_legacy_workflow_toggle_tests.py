from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.15.18
# HIDE LEGACY WORKFLOW TOGGLE TESTS
# ============================================================
#
# Purpose:
# - Remove the visible Show Legacy Workflow / Hide Legacy Workflow button
#   from the Objective Agent Map default surface.
# - Preserve the old legacy workflow renderer behind its existing fallback gate.
#
# Boundary:
# - UI visibility cleanup only.
# - Does not delete legacy workflow methods.
# - Does not mutate ObjectiveTree.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not execute work.


def test_v5_15_18_legacy_toggle_cleanup_marker_exists() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_objective_tree_card_map_surface)

    assert "PROJECT CRANKSHAFT V5.15.18" in source
    assert "HIDE LEGACY WORKFLOW TOGGLE" in source
    assert "latest_v5_15_18_legacy_workflow_toggle_cleanup_message" in source

    print("PASS: v5_15_18_legacy_toggle_cleanup_marker_exists")
    print()


def test_v5_15_18_no_visible_legacy_toggle_button_is_created() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_objective_tree_card_map_surface)

    marker_index = source.find("PROJECT CRANKSHAFT V5.15.18")
    assert marker_index >= 0

    cleanup_region = source[marker_index: marker_index + 1800]

    assert "Show Legacy Workflow" in cleanup_region
    assert "Hide Legacy Workflow" in cleanup_region

    # The labels are preserved only as comments/source-history strings.
    assert "tk.Button(" not in cleanup_region
    assert "_v5_15_8_toggle_legacy_bottom_workflow_surface" not in cleanup_region

    print("PASS: v5_15_18_no_visible_legacy_toggle_button_is_created")
    print()


def test_v5_15_18_preserves_legacy_renderer_gate() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_objective_tree_card_map_surface)
    shell_source = inspect.getsource(CrankshaftUIShell)

    assert "def _render_v5_10_center_workflow_surface" in shell_source
    assert "_v5_15_8_legacy_bottom_workflow_enabled" in source
    assert "_render_v5_10_center_workflow_surface" in source

    gate_index = source.find("_v5_15_8_legacy_bottom_workflow_enabled")
    render_index = source.find("_render_v5_10_center_workflow_surface")

    assert gate_index != -1
    assert render_index != -1
    assert gate_index < render_index

    print("PASS: v5_15_18_preserves_legacy_renderer_gate")
    print()


def test_v5_15_18_preserves_execution_boundaries() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_objective_tree_card_map_surface)

    marker_index = source.find("PROJECT CRANKSHAFT V5.15.18")
    assert marker_index >= 0

    nearby_source = source[max(0, marker_index - 1000): marker_index + 2500]

    forbidden = [
        "create_runtime_task",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle",
        "create_leaf_task",
        "spawn_leaf",
        "LeafTask(",
        "execute_leaf",
    ]

    for text in forbidden:
        assert text not in nearby_source, text

    print("PASS: v5_15_18_preserves_execution_boundaries")
    print()


if __name__ == "__main__":
    test_v5_15_18_legacy_toggle_cleanup_marker_exists()
    test_v5_15_18_no_visible_legacy_toggle_button_is_created()
    test_v5_15_18_preserves_legacy_renderer_gate()
    test_v5_15_18_preserves_execution_boundaries()

    print("ALL V5.15.18 HIDE LEGACY WORKFLOW TOGGLE TESTS PASSED")