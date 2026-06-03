from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.6.8
# CARD SURFACE POLISH / STALE HEADER CLEANUP TESTS
# ============================================================
#
# Purpose:
# - Prove the actual Tk card surface no longer starts with redundant internal
#   Project Crankshaft / Selected / Path header text.
# - Prove the Selected-Path Map top label no longer says stale V5.5.1 wording.
# - Preserve Debug Map, ObjectiveTree fallback, and selection bridge.
#
# Boundary:
# - Source-level UI polish test only.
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


def test_selected_path_toolbar_uses_v5_6_card_surface_label() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_center_map)

    assert (
        "V5.6 Card Surface" in source
        or "Objective Agent Map" in source
    )
    assert "click cards to select" in source
    assert (
        "details stay in Selected Detail / Workflow / Debug Map" in source
        or "click cards to select; use card buttons to generate" in source
        or "Objective Agent Map" in source
    )

    assert "V5.5.1 Operator Map: clean selected path" not in source

    print("PASS: selected_path_toolbar_uses_v5_6_card_surface_label")
    print()


def test_card_surface_starts_with_bands_not_redundant_title_header() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_objective_tree_card_map_surface)

    assert (
        "V5.6.8 card surface polish" in source
        or "V5.15.10.3 stable card-map render surface" in source
        or "Objective Agent Map" in source
    )
    assert (
        "Band {band_index}/{len(model.bands)}" in source
        or "_v5_15_11_agent_map_band_label" in source
    )

    # The real card surface should not repeat global app/title/selected/path
    # header text inside the map. That information already exists elsewhere
    # or inside the selected card/right panels.
    assert "Project Crankshaft — Selected-Path Card Map" not in source
    assert 'text=f"Selected: {model.selected_label}"' not in source
    assert 'text=f"Path: {model.selected_path_summary}"' not in source

    print("PASS: card_surface_starts_with_bands_not_redundant_title_header")
    print()


def test_card_surface_still_uses_selected_path_model_and_cards() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_objective_tree_card_map_surface)

    assert "build_selected_path_visual_map" in source
    assert "_build_objective_tree_visual_card" in source
    assert "_objective_tree_card_band_purpose" in source
    assert (
        "band.nodes" in source
        or "rendered_band_nodes" in source
    )
    assert "No visible cards in this band." in source

    print("PASS: card_surface_still_uses_selected_path_model_and_cards")
    print()


def test_debug_and_fallback_tabs_remain_available() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_center_map)

    assert (
        'text="Selected-Path Map"' in source
        or 'text="Objective Agent Map"' in source
    )
    assert 'text="Debug Map"' in source
    assert 'text="ObjectiveTree"' in source
    assert 'text="Legacy Triad Map"' in source

    print("PASS: debug_and_fallback_tabs_remain_available")
    print()


def test_v5_6_8_preserves_display_only_runtime_boundary() -> None:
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

    print("PASS: v5_6_8_preserves_display_only_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.6.8 CARD SURFACE POLISH TESTS")
    print("=" * 80)
    print()

    test_selected_path_toolbar_uses_v5_6_card_surface_label()
    test_card_surface_starts_with_bands_not_redundant_title_header()
    test_card_surface_still_uses_selected_path_model_and_cards()
    test_debug_and_fallback_tabs_remain_available()
    test_v5_6_8_preserves_display_only_runtime_boundary()

    print("=" * 80)
    print("ALL V5.6.8 CARD SURFACE POLISH TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()