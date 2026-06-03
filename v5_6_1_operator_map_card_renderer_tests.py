from __future__ import annotations

import copy
import inspect

from objective_tree import validate_objective_tree

from objective_tree_demo_templates import build_default_novel_objective_tree

from objective_tree_visual_skeleton import (
    OPERATOR_MAP_CARD_RENDERER_VERSION,
    build_selected_path_visual_map,
    format_selected_path_operator_map,
)


# ============================================================
# PROJECT CRANKSHAFT V5.6.1
# OPERATOR MAP CARD RENDERER PROTOTYPE TESTS
# ============================================================
#
# Purpose:
# - Prove the primary operator map can render as a simple card-like surface.
# - Prove the card renderer still uses the existing selected-path visual model.
# - Prove the renderer keeps labels, selected/path/option state, structural
#   level, status, and child count visible.
#
# Boundary:
# - Display only.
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


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def test_card_renderer_version_exists() -> None:
    assert (
        OPERATOR_MAP_CARD_RENDERER_VERSION
        == "v5_6_1_operator_map_card_renderer_prototype"
    )

    print("PASS: card_renderer_version_exists")
    print()


def test_card_renderer_outputs_card_map_header_and_four_bands() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    assert "PROJECT CRANKSHAFT — SELECTED-PATH CARD MAP" in text
    assert "V5.6.1 Operator Map Card Renderer Prototype." in text
    assert "FOUR-BAND VISUAL SKELETON" in text

    assert "--- ROOT / GRANDPARENT ---" in text
    assert "--- PARENT / WORKSTREAM ---" in text
    assert "--- CHILD OBJECTIVE ---" in text
    assert "--- LEAF / ONE-SHOT CANDIDATE ---" in text

    print("PASS: card_renderer_outputs_card_map_header_and_four_bands")
    print()


def test_card_renderer_wraps_visible_nodes_in_neutral_cards() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    card_border = "  +------------------------------------------------------------+"

    assert card_border in text
    assert text.count(card_border) >= 8

    assert (
        "  ◉ Write a Novel  [PATH]" in text
        or "  ◉ Story Outline  [PATH]" in text
    )
    assert "  ◉ Character System  [PATH]" in text
    assert "  ● Protagonist  [SELECTED]" in text
    assert "  ○ Antagonist / Opposition  [OPTION]" in text
    assert "List protagonist external goal" in text

    assert "Root / Grandparent · active" in text
    assert "Parent / Workstream · proposed" in text
    assert "Child Objective · proposed" in text
    assert "Leaf / One-Shot Candidate · proposed" in text

    print("PASS: card_renderer_wraps_visible_nodes_in_neutral_cards")
    print()


def test_card_renderer_preserves_v5_5_operator_semantics() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    assert "Selected: Character System" in text
    assert (
        "Path: Write a Novel -> Character System" in text
        or "Path: Story Outline -> Character System" in text
    )

    assert "[SELECTED]" in text
    assert "[PATH]" in text
    assert "[OPTION]" in text

    assert "shown in Selected Detail" in text
    assert "select for detail" in text
    assert "children" in text

    print("PASS: card_renderer_preserves_v5_5_operator_semantics")
    print()


def test_card_renderer_keeps_debug_fields_out_of_primary_map() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    hidden_debug_fields = [
        "RAW MODEL DEBUG",
        "SYNC STATUS",
        "visual_language=",
        "leaf_reason=",
        "leaf_semantics=",
        "leaf_future_notes=",
        "shape=",
        "fill=",
        "emphasis=",
        "compact_id",
        "Selected Node ID:",
        "Root Node ID:",
        "Inspector Target Node ID:",
    ]

    for hidden in hidden_debug_fields:
        assert hidden not in text, hidden

    print("PASS: card_renderer_keeps_debug_fields_out_of_primary_map")
    print()


def test_v5_6_1_preserves_no_mutation_no_runtime_boundary() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")
    tree_before = copy.deepcopy(tree.to_dict())

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )
    format_selected_path_operator_map(model)

    assert tree.to_dict() == tree_before

    validation = validate_objective_tree(tree)
    assert validation.is_valid, validation.warning_flags

    methods = [
        format_selected_path_operator_map,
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

    print("PASS: v5_6_1_preserves_no_mutation_no_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.6.1 OPERATOR MAP CARD RENDERER PROTOTYPE TESTS")
    print("=" * 80)
    print()

    test_card_renderer_version_exists()
    test_card_renderer_outputs_card_map_header_and_four_bands()
    test_card_renderer_wraps_visible_nodes_in_neutral_cards()
    test_card_renderer_preserves_v5_5_operator_semantics()
    test_card_renderer_keeps_debug_fields_out_of_primary_map()
    test_v5_6_1_preserves_no_mutation_no_runtime_boundary()

    print("=" * 80)
    print("ALL V5.6.1 OPERATOR MAP CARD RENDERER PROTOTYPE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()