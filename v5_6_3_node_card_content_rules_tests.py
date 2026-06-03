from __future__ import annotations

import copy
import inspect

from objective_tree import validate_objective_tree

from objective_tree_demo_templates import build_default_novel_objective_tree

from objective_tree_visual_skeleton import (
    OPERATOR_MAP_CARD_CONTENT_VERSION,
    build_selected_path_visual_map,
    format_selected_path_operator_map,
)


# ============================================================
# PROJECT CRANKSHAFT V5.6.3
# NODE CARD CONTENT RULES TESTS
# ============================================================
#
# Purpose:
# - Prove card content stays minimal and operator-facing.
# - Prove cards prioritize readable labels, selected/path/option marker,
#   structural level, status, child count, and detail hint.
# - Prove raw IDs, descriptions, leaf reasons, future notes, visual-language
#   internals, and dense model/debug fields stay out of the primary card map.
#
# Boundary:
# - Display/content rules only.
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


def test_card_content_version_exists() -> None:
    assert (
        OPERATOR_MAP_CARD_CONTENT_VERSION
        == "v5_6_3_node_card_content_rules"
    )

    print("PASS: card_content_version_exists")
    print()


def test_card_map_declares_v5_6_3_content_rules() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    assert "PROJECT CRANKSHAFT — SELECTED-PATH CARD MAP" in text
    assert "V5.6.3 Node Card Content Rules." in text

    print("PASS: card_map_declares_v5_6_3_content_rules")
    print()


def test_card_content_prioritizes_minimal_operator_fields() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    # Human-readable labels remain primary.
    assert (
        "Write a Novel" in text
        or "Story Outline" in text
    )
    assert "Character System" in text
    assert "Protagonist" in text
    assert "Antagonist / Opposition" in text
    assert "List protagonist external goal" in text

    # Minimal selection/path/option state remains visible.
    assert "[PATH]" in text
    assert "[SELECTED]" in text
    assert "[OPTION]" in text

    # Minimal structural/status/child-count/detail hints remain visible.
    assert "Root / Grandparent · active" in text
    assert "Parent / Workstream · proposed" in text
    assert "Child Objective · proposed · 1 child · shown in Selected Detail" in text
    assert "Leaf / One-Shot Candidate · proposed · no children · select for detail" in text

    # Card borders and band layout remain visible.
    assert "+------------------------------------------------------------+" in text
    assert "BAND 1/4: Root / Grandparent" in text
    assert "BAND 2/4: Parent / Workstream" in text
    assert "BAND 3/4: Child Objective" in text
    assert "BAND 4/4: Leaf / One-Shot Candidate" in text

    print("PASS: card_content_prioritizes_minimal_operator_fields")
    print()


def test_card_content_hides_raw_ids_descriptions_and_debug_fields() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")
    leaf = find_node_by_label(tree, "List protagonist external goal")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    forbidden_primary_map_text = [
        # Raw IDs should not appear on the operator card surface.
        protagonist.objective_node_id,
        leaf.objective_node_id,
        protagonist.objective_field_ref,
        leaf.objective_field_ref,

        # Descriptions/details belong in Selected Detail / Debug Map.
        "Define the main character's goal",
        "Display-only candidate: identify the protagonist's external goal.",

        # Debug/internal model fields belong in Debug Map.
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
        "display_density=",
        "overflow_summary=",
        "Selected Node ID:",
        "Root Node ID:",
        "Inspector Target Node ID:",
        "Visual Map Selected Label:",
    ]

    for forbidden in forbidden_primary_map_text:
        assert forbidden not in text, forbidden

    print("PASS: card_content_hides_raw_ids_descriptions_and_debug_fields")
    print()


def test_card_content_keeps_detail_on_demand_language() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    assert "shown in Selected Detail" in text
    assert "select for detail" in text

    assert "Protagonist" in text
    assert "shown in Selected Detail" in text

    print("PASS: card_content_keeps_detail_on_demand_language")
    print()


def test_v5_6_3_preserves_no_mutation_no_runtime_boundary() -> None:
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

    print("PASS: v5_6_3_preserves_no_mutation_no_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.6.3 NODE CARD CONTENT RULES TESTS")
    print("=" * 80)
    print()

    test_card_content_version_exists()
    test_card_map_declares_v5_6_3_content_rules()
    test_card_content_prioritizes_minimal_operator_fields()
    test_card_content_hides_raw_ids_descriptions_and_debug_fields()
    test_card_content_keeps_detail_on_demand_language()
    test_v5_6_3_preserves_no_mutation_no_runtime_boundary()

    print("=" * 80)
    print("ALL V5.6.3 NODE CARD CONTENT RULES TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()