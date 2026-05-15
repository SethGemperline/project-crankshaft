from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.6.9
# CARD SURFACE MOUSEWHEEL / FINAL POLISH TESTS
# ============================================================
#
# Purpose:
# - Prove the actual Tk card map supports mousewheel scrolling.
# - Prove mousewheel support is bound to canvas/frame/cards/card labels.
# - Keep this as final usability polish, not new runtime behavior.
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


def test_card_map_mousewheel_helpers_exist() -> None:
    assert hasattr(CrankshaftUIShell, "_on_objective_tree_card_map_mousewheel")
    assert hasattr(CrankshaftUIShell, "_bind_objective_tree_card_map_mousewheel")

    print("PASS: card_map_mousewheel_helpers_exist")
    print()


def test_mousewheel_handler_scrolls_canvas_without_runtime_behavior() -> None:
    source = inspect.getsource(CrankshaftUIShell._on_objective_tree_card_map_mousewheel)

    assert "objective_tree_card_map_canvas" in source
    assert "yview_scroll" in source
    assert '"units"' in source
    assert "event_num == 4" in source
    assert "event_num == 5" in source
    assert "event_delta > 0" in source
    assert "event_delta < 0" in source
    assert 'return "break"' in source

    print("PASS: mousewheel_handler_scrolls_canvas_without_runtime_behavior")
    print()


def test_mousewheel_binding_supports_common_platform_events() -> None:
    source = inspect.getsource(CrankshaftUIShell._bind_objective_tree_card_map_mousewheel)

    assert '"<MouseWheel>"' in source
    assert '"<Button-4>"' in source
    assert '"<Button-5>"' in source
    assert "_on_objective_tree_card_map_mousewheel" in source

    print("PASS: mousewheel_binding_supports_common_platform_events")
    print()


def test_center_map_binds_mousewheel_to_canvas_and_frame() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_center_map)

    assert "_bind_objective_tree_card_map_mousewheel" in source
    assert "objective_tree_card_map_canvas" in source
    assert "objective_tree_card_map_frame" in source

    print("PASS: center_map_binds_mousewheel_to_canvas_and_frame")
    print()


def test_card_surface_binds_mousewheel_to_bands_cards_and_labels() -> None:
    render_source = inspect.getsource(CrankshaftUIShell._render_objective_tree_card_map_surface)
    card_source = inspect.getsource(CrankshaftUIShell._build_objective_tree_visual_card)

    assert "_bind_objective_tree_card_map_mousewheel" in render_source
    assert "band_frame" in render_source
    assert "cards_frame" in render_source

    assert "_bind_objective_tree_card_map_mousewheel" in card_source
    assert "card" in card_source
    assert "for child in card.winfo_children()" in card_source

    print("PASS: card_surface_binds_mousewheel_to_bands_cards_and_labels")
    print()


def test_v5_6_9_preserves_display_only_runtime_boundary() -> None:
    methods = [
        CrankshaftUIShell._on_objective_tree_card_map_mousewheel,
        CrankshaftUIShell._bind_objective_tree_card_map_mousewheel,
        CrankshaftUIShell._render_objective_tree_card_map_surface,
        CrankshaftUIShell._build_objective_tree_visual_card,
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

    print("PASS: v5_6_9_preserves_display_only_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.6.9 CARD SURFACE MOUSEWHEEL / FINAL POLISH TESTS")
    print("=" * 80)
    print()

    test_card_map_mousewheel_helpers_exist()
    test_mousewheel_handler_scrolls_canvas_without_runtime_behavior()
    test_mousewheel_binding_supports_common_platform_events()
    test_center_map_binds_mousewheel_to_canvas_and_frame()
    test_card_surface_binds_mousewheel_to_bands_cards_and_labels()
    test_v5_6_9_preserves_display_only_runtime_boundary()

    print("=" * 80)
    print("ALL V5.6.9 CARD SURFACE MOUSEWHEEL / FINAL POLISH TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()