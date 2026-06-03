from __future__ import annotations

import inspect

from map_card_actions import (
    MAP_CARD_ACTION_GENERATE_NODE_OUTPUT,
    MAP_CARD_ACTION_GENERATE_PARENT_SYNTHESIS,
    MAP_CARD_ACTION_GENERATE_ROOT_DRAFT,
)
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.15.2
# MAP CARD ACTION BUTTONS / CARD-OWNED ACTION SURFACE TESTS
# ============================================================
#
# Purpose:
# - Put each node's next action on the ObjectiveTree map card that owns it.
# - Move away from the detached bottom workflow card as the primary action
#   surface.
# - Keep older bottom workflow surface available for now.
#
# Boundary:
# - UI rendering/routing only.
# - Does not implement true generated leaf-task architecture.
# - Does not remove older workflow surface yet.
# - Does not add autonomous traversal.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.


def test_v5_15_2_imports_map_card_action_model() -> None:
    import ui_shell

    source = inspect.getsource(ui_shell)

    assert "from map_card_actions import" in source
    assert "build_map_card_action_state" in source
    assert "MAP_CARD_ACTION_GENERATE_NODE_OUTPUT" in source
    assert "MAP_CARD_ACTION_GENERATE_PARENT_SYNTHESIS" in source
    assert "MAP_CARD_ACTION_GENERATE_ROOT_DRAFT" in source

    print("PASS: v5_15_2_imports_map_card_action_model")
    print()


def test_map_card_action_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "_v5_15_2_map_card_action_state_for_node_id" in source
    assert "_v5_15_2_run_map_card_action_for_node" in source
    assert "_v5_15_2_refresh_map_after_card_action" in source
    assert "_v5_15_2_status_message" in source

    print("PASS: map_card_action_helpers_exist")
    print()


def test_visual_card_uses_map_card_action_state_and_button() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_objective_tree_visual_card)

    assert "_v5_15_2_map_card_action_state_for_node_id" in source
    assert (
        "action_card_line" in source
        or "action_button_text" in source
        or "_v5_15_12_compact_card_action_detail" in source
    )
    assert "action_button_text" in source
    assert "tk.Button" in source
    assert "_v5_15_2_run_map_card_action_for_node" in source
    assert "isinstance(widget, tk.Button)" in source

    print("PASS: visual_card_uses_map_card_action_state_and_button")
    print()


def test_card_action_runner_routes_current_prototype_actions() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_15_2_run_map_card_action_for_node
    )

    assert "MAP_CARD_ACTION_GENERATE_NODE_OUTPUT" in source
    assert "_v5_15_3_generate_accept_write_node_output_for_card" in source

    assert "MAP_CARD_ACTION_GENERATE_PARENT_SYNTHESIS" in source
    assert "_v5_15_5_generate_attach_parent_artifact_for_card" in source

    assert "MAP_CARD_ACTION_GENERATE_ROOT_DRAFT" in source
    assert "_v5_15_6_generate_gated_root_draft_preview_for_card" in source

    print("PASS: card_action_runner_routes_current_prototype_actions")
    print()


def test_v5_15_2_preserves_older_bottom_workflow_surface_for_now() -> None:
    render_source = inspect.getsource(
        CrankshaftUIShell._render_objective_tree_card_map_surface
    )
    shell_source = inspect.getsource(CrankshaftUIShell)

    assert "_render_v5_10_center_workflow_surface" in shell_source

    # V5.15.8 preserves the old bottom workflow surface as a debug/fallback
    # renderer, but it is no longer always shown under the map.
    assert (
        "_render_v5_10_center_workflow_surface" in render_source
        or "_v5_15_8_legacy_bottom_workflow_enabled" in render_source
    )

    print("PASS: v5_15_2_preserves_older_bottom_workflow_surface_for_now")
    print()

def test_v5_15_2_does_not_claim_true_leaf_task_implementation() -> None:
    source = inspect.getsource(CrankshaftUIShell._v5_15_2_run_map_card_action_for_node)

    forbidden = [
        "create_leaf_task",
        "spawn_leaf",
        "LeafTask(",
        "leaf_execution",
        "execute_leaf",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_15_2_does_not_claim_true_leaf_task_implementation")
    print()


if __name__ == "__main__":
    test_v5_15_2_imports_map_card_action_model()
    test_map_card_action_helpers_exist()
    test_visual_card_uses_map_card_action_state_and_button()
    test_card_action_runner_routes_current_prototype_actions()
    test_v5_15_2_preserves_older_bottom_workflow_surface_for_now()
    test_v5_15_2_does_not_claim_true_leaf_task_implementation()

    print("ALL V5.15.2 MAP CARD ACTION BUTTONS TESTS PASSED")