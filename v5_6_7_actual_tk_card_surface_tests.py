from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.6.7
# ACTUAL TK CARD SURFACE PROTOTYPE TESTS
# ============================================================
#
# Purpose:
# - Prove Selected-Path Map has moved beyond ScrolledText-only rendering.
# - Prove ui_shell.py contains an actual Tk card surface path.
# - Prove card clicks still route through existing selection bridge.
#
# Boundary:
# - Source-level UI wiring test only.
# - Does not create a real Tk window.
# - No ObjectiveTree mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No Judgment routing.
# - No leaf execution semantics.
# - No semantic color coding.
# - No full graph engine.
# - No drag/drop.
# - No reparenting.


def test_center_map_builds_card_surface_in_selected_path_tab() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_center_map)

    assert "V5.6.7 Actual Tk Card Surface Prototype" in source
    assert "objective_tree_card_map_canvas" in source
    assert "objective_tree_card_map_frame" in source
    assert "objective_tree_card_map_window" in source
    assert "create_window" in source

    # The Debug Map and text fallback tabs remain available.
    assert 'text="Debug Map"' in source
    assert 'text="ObjectiveTree"' in source
    assert 'text="Legacy Triad Map"' in source

    print("PASS: center_map_builds_card_surface_in_selected_path_tab")
    print()


def test_card_surface_helpers_exist() -> None:
    assert hasattr(CrankshaftUIShell, "_render_objective_tree_card_map_surface")
    assert hasattr(CrankshaftUIShell, "_build_objective_tree_visual_card")
    assert hasattr(CrankshaftUIShell, "_clear_objective_tree_card_map_surface")
    assert hasattr(CrankshaftUIShell, "_card_map_border_width_for_visual_node")
    assert hasattr(CrankshaftUIShell, "_card_map_relief_for_visual_node")
    assert hasattr(CrankshaftUIShell, "_card_map_marker_for_visual_node")

    print("PASS: card_surface_helpers_exist")
    print()


def test_card_renderer_uses_existing_selected_path_model_and_selection_bridge() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_objective_tree_card_map_surface)
    card_source = inspect.getsource(CrankshaftUIShell._build_objective_tree_visual_card)

    assert "build_selected_path_visual_map" in source
    assert "_handle_objective_tree_visual_skeleton_node_click" in card_source
    assert "<Button-1>" in card_source
    assert "objective_tree_card_map_node_widgets" in card_source

    print("PASS: card_renderer_uses_existing_selected_path_model_and_selection_bridge")
    print()


def test_refresh_prefers_card_surface_but_keeps_text_fallback() -> None:
    source = inspect.getsource(CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface)

    assert "_render_objective_tree_card_map_surface" in source
    assert "rendered_cards" in source
    assert "objective_tree_visual_skeleton_text" in source
    assert "_format_objective_tree_operator_map_surface" in source
    assert "_bind_objective_tree_visual_skeleton_selection_tags" in source

    print("PASS: refresh_prefers_card_surface_but_keeps_text_fallback")
    print()


def test_v5_6_7_preserves_display_only_runtime_boundary() -> None:
    methods = [
        CrankshaftUIShell._render_objective_tree_card_map_surface,
        CrankshaftUIShell._build_objective_tree_visual_card,
        CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
        "request_ai_decomposition_proposal(",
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

    print("PASS: v5_6_7_preserves_display_only_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.6.7 ACTUAL TK CARD SURFACE PROTOTYPE TESTS")
    print("=" * 80)
    print()

    test_center_map_builds_card_surface_in_selected_path_tab()
    test_card_surface_helpers_exist()
    test_card_renderer_uses_existing_selected_path_model_and_selection_bridge()
    test_refresh_prefers_card_surface_but_keeps_text_fallback()
    test_v5_6_7_preserves_display_only_runtime_boundary()

    print("=" * 80)
    print("ALL V5.6.7 ACTUAL TK CARD SURFACE PROTOTYPE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()