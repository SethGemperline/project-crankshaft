from __future__ import annotations

import inspect
from types import SimpleNamespace

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.15.8
# DEMOTE BOTTOM WORKFLOW CARD / MAP-ONLY PRIMARY FLOW TESTS
# ============================================================
#
# Purpose:
# - Make ObjectiveTree map cards the primary operator control surface.
# - Hide the old detached bottom workflow card by default.
# - Preserve old bottom workflow surface as debug/fallback.
#
# Boundary:
# - UI layout/control-surface policy only.
# - Does not remove legacy workflow code.
# - Does not change generation, parent synthesis, or root preview plumbing.
# - Does not implement true generated leaf-task architecture.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.


class DummyStatusVar:
    def __init__(self):
        self.value = ""

    def set(self, value):
        self.value = value


def make_shell_stub():
    shell = SimpleNamespace(
        v5_15_8_show_legacy_bottom_workflow_surface=False,
        latest_v5_15_8_map_primary_flow_message="",
        status_var=DummyStatusVar(),
        last_action_status_var=DummyStatusVar(),
        drawer_lines=[],
    )

    shell._append_drawer_line = lambda message: shell.drawer_lines.append(message)

    return shell


def patch_visual_refresh():
    original = CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface

    CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface = (
        lambda self: None
    )

    return original


def restore_visual_refresh(original):
    CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface = original


def test_v5_15_8_demotion_contract_exists() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "v5_15_8_show_legacy_bottom_workflow_surface" in source
    assert "_v5_15_8_legacy_bottom_workflow_enabled" in source
    assert "_v5_15_8_set_legacy_bottom_workflow_enabled" in source
    assert "_v5_15_8_toggle_legacy_bottom_workflow_surface" in source
    assert (
        "_v5_15_8_map_primary_flow_banner_text" in source
        or "latest_v5_15_18_legacy_workflow_toggle_cleanup_message" in source
    )
    assert "Map cards remain the primary production controls" in source

    print("PASS: v5_15_8_demotion_contract_exists")
    print()


def test_legacy_bottom_workflow_disabled_by_default() -> None:
    shell = make_shell_stub()

    assert (
        CrankshaftUIShell._v5_15_8_legacy_bottom_workflow_enabled(shell)
        is False
    )

    banner = CrankshaftUIShell._v5_15_8_map_primary_flow_banner_text(shell)

    assert "Map-owned production flow active" in banner
    assert "Use buttons directly on the ObjectiveTree cards" in banner

    print("PASS: legacy_bottom_workflow_disabled_by_default")
    print(banner)
    print()


def test_legacy_bottom_workflow_can_be_toggled_for_debug() -> None:
    shell = make_shell_stub()
    original_refresh = patch_visual_refresh()

    try:
        CrankshaftUIShell._v5_15_8_toggle_legacy_bottom_workflow_surface(shell)

        assert (
            CrankshaftUIShell._v5_15_8_legacy_bottom_workflow_enabled(shell)
            is True
        )
        assert "legacy bottom workflow surface is now shown" in (
            shell.latest_v5_15_8_map_primary_flow_message
        )
        assert "shown" in shell.status_var.value

        CrankshaftUIShell._v5_15_8_toggle_legacy_bottom_workflow_surface(shell)

        assert (
            CrankshaftUIShell._v5_15_8_legacy_bottom_workflow_enabled(shell)
            is False
        )
        assert "legacy bottom workflow surface is now hidden" in (
            shell.latest_v5_15_8_map_primary_flow_message
        )
        assert "hidden" in shell.status_var.value

    finally:
        restore_visual_refresh(original_refresh)

    print("PASS: legacy_bottom_workflow_can_be_toggled_for_debug")
    print()


def test_card_map_surface_gates_legacy_bottom_workflow_rendering() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_objective_tree_card_map_surface)

    assert (
        "_v5_15_8_map_primary_flow_banner_text" in source
        or "latest_v5_15_18_legacy_workflow_toggle_cleanup_message" in source
    )
    assert "Show Legacy Workflow" in source
    assert "Hide Legacy Workflow" in source
    assert (
        "_v5_15_8_toggle_legacy_bottom_workflow_surface" in source
        or "latest_v5_15_18_legacy_workflow_toggle_cleanup_message" in source
    )
    assert "_v5_15_8_legacy_bottom_workflow_enabled" in source
    assert "_render_v5_10_center_workflow_surface" in source

    # The old renderer should now be gated behind the V5.15.8 flag rather
    # than always rendering underneath the map.
    render_call_index = source.find("_render_v5_10_center_workflow_surface")
    gate_index = source.find("_v5_15_8_legacy_bottom_workflow_enabled")

    assert gate_index != -1
    assert render_call_index != -1
    assert gate_index < render_call_index

    print("PASS: card_map_surface_gates_legacy_bottom_workflow_rendering")
    print()


def test_v5_15_8_preserves_legacy_renderer_for_fallback() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "def _render_v5_10_center_workflow_surface" in source

    print("PASS: v5_15_8_preserves_legacy_renderer_for_fallback")
    print()


def test_v5_15_8_does_not_change_execution_or_leaf_boundaries() -> None:
    source = inspect.getsource(CrankshaftUIShell._v5_15_8_toggle_legacy_bottom_workflow_surface)

    forbidden = [
        "generate_child_output",
        "attach_parent_synthesis_artifact",
        "build_higher_synthesis",
        "create_leaf_task",
        "spawn_leaf",
        "LeafTask(",
        "execute_leaf",
        "create_runtime_task",
        "build_runtime_topology_from_cycle",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_15_8_does_not_change_execution_or_leaf_boundaries")
    print()


if __name__ == "__main__":
    test_v5_15_8_demotion_contract_exists()
    test_legacy_bottom_workflow_disabled_by_default()
    test_legacy_bottom_workflow_can_be_toggled_for_debug()
    test_card_map_surface_gates_legacy_bottom_workflow_rendering()
    test_v5_15_8_preserves_legacy_renderer_for_fallback()
    test_v5_15_8_does_not_change_execution_or_leaf_boundaries()

    print("ALL V5.15.8 DEMOTE BOTTOM WORKFLOW CARD TESTS PASSED")