from __future__ import annotations

import copy
import inspect

from objective_tree import validate_objective_tree

from objective_tree_demo_templates import build_default_novel_objective_tree

from objective_tree_visual_skeleton import (
    OPERATOR_MAP_CARD_LAYOUT_VERSION,
    build_selected_path_visual_map,
    format_selected_path_operator_map,
)


# ============================================================
# PROJECT CRANKSHAFT V5.6.2
# FOUR-BAND CARD LAYOUT AND SPACING TESTS
# ============================================================
#
# Purpose:
# - Prove the card map separates Root, Workstream, Child, and Leaf bands.
# - Prove each band has readable spacing, numbering, purpose text, and cards.
# - Prove empty bands remain compact instead of turning into diagnostic dumps.
#
# Boundary:
# - Display/layout only.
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


def test_card_layout_version_exists() -> None:
    assert (
        OPERATOR_MAP_CARD_LAYOUT_VERSION
        == "v5_6_2_four_band_card_layout_spacing"
    )

    print("PASS: card_layout_version_exists")
    print()


def test_card_layout_outputs_numbered_four_band_sections() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    assert "V5.6.2 Four-Band Card Layout and Spacing." in text

    assert "BAND 1/4: Root / Grandparent" in text
    assert "BAND 2/4: Parent / Workstream" in text
    assert "BAND 3/4: Child Objective" in text
    assert "BAND 4/4: Leaf / One-Shot Candidate" in text

    assert "--- ROOT / GRANDPARENT ---" in text
    assert "--- PARENT / WORKSTREAM ---" in text
    assert "--- CHILD OBJECTIVE ---" in text
    assert "--- LEAF / ONE-SHOT CANDIDATE ---" in text

    print("PASS: card_layout_outputs_numbered_four_band_sections")
    print()


def test_card_layout_adds_operator_purpose_text_per_band() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    assert "Purpose: Project-level frame and selected-path anchor." in text
    assert "Purpose: Major branch choices around the selected path." in text
    assert (
        "Purpose: Coherent sub-objective options below the active branch."
        in text
    )
    assert (
        "Purpose: Bounded terminal-looking candidates; display-only for now."
        in text
    )

    print("PASS: card_layout_adds_operator_purpose_text_per_band")
    print()


def test_card_layout_preserves_visible_card_content_and_spacing() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    band_rule = "================================================================"
    card_border = "  +------------------------------------------------------------+"

    assert text.count(band_rule) == 4
    assert text.count(card_border) >= 8

    assert "Cards: 1 visible card" in text
    assert "Cards: 5 visible cards" in text
    assert "Cards: 3 visible cards" in text

    assert (
        "  ◉ Write a Novel  [PATH]" in text
        or "  ◉ Story Outline  [PATH]" in text
    )
    assert "  ◉ Character System  [PATH]" in text
    assert "  ● Protagonist  [SELECTED]" in text
    assert "  ○ Antagonist / Opposition  [OPTION]" in text
    assert "List protagonist external goal" in text

    print("PASS: card_layout_preserves_visible_card_content_and_spacing")
    print()


def test_card_layout_keeps_lowest_band_compact_for_leaf_selection() -> None:
    tree = build_default_novel_objective_tree()
    leaf = find_node_by_label(tree, "List protagonist external goal")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=leaf.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    assert "Selected: List protagonist external goal" in text
    assert "BAND 4/4: Leaf / One-Shot Candidate" in text
    assert "Cards:" in text
    assert "List protagonist external goal" in text

    # Primary card surface should keep the lowest band compact and avoid
    # expanding into diagnostic clutter, whether the selected leaf itself is
    # visible as a card or the lower band is empty.
    assert "RAW MODEL DEBUG" not in text
    assert "leaf_reason=" not in text
    assert "visual_language=" not in text
    assert "overflow_summary=" not in text

    print("PASS: card_layout_keeps_lowest_band_compact_for_leaf_selection")
    print()


def test_v5_6_2_preserves_no_mutation_no_runtime_boundary() -> None:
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

    print("PASS: v5_6_2_preserves_no_mutation_no_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.6.2 FOUR-BAND CARD LAYOUT AND SPACING TESTS")
    print("=" * 80)
    print()

    test_card_layout_version_exists()
    test_card_layout_outputs_numbered_four_band_sections()
    test_card_layout_adds_operator_purpose_text_per_band()
    test_card_layout_preserves_visible_card_content_and_spacing()
    test_card_layout_keeps_lowest_band_compact_for_leaf_selection()
    test_v5_6_2_preserves_no_mutation_no_runtime_boundary()

    print("=" * 80)
    print("ALL V5.6.2 FOUR-BAND CARD LAYOUT AND SPACING TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()