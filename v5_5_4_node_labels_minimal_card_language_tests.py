from __future__ import annotations

import inspect

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    make_objective_tree,
)

from objective_tree_visual_skeleton import (
    OPERATOR_MAP_CARD_LANGUAGE_VERSION,
    build_selected_path_visual_map,
    format_selected_path_operator_map,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.5.4
# NODE LABELS / MINIMAL CARD LANGUAGE TESTS
# ============================================================
#
# Purpose:
# - Prove every visible operator-map node surfaces a readable title/label.
# - Prove minimal card language keeps the node label primary.
# - Prove details are pushed to Selected Detail instead of crowding the map.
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
# - No tooltip system yet.
# - No full graph engine.


def build_v5_5_4_tree():
    tree = make_objective_tree(label="V5.5.4 Minimal Card Demo")

    root = tree.add_root_node(
        label="Write a Novel",
        objective_field_ref="field_root_novel",
        description="Top-level writing objective.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    story_foundation = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Story Foundation",
        objective_field_ref="field_story_foundation",
        description="Premise, genre, promise, tone, and theme.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    character_system = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Character System",
        objective_field_ref="field_character_system",
        description="Characters and opposition.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    protagonist = tree.add_child_node(
        parent_objective_node_id=character_system.objective_node_id,
        label="Protagonist",
        objective_field_ref="field_protagonist",
        description="Define the protagonist's goal, pressure, and arc seed.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    antagonist = tree.add_child_node(
        parent_objective_node_id=character_system.objective_node_id,
        label="Antagonist / Opposition",
        objective_field_ref="field_antagonist",
        description="Define the opposing force.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    leaf = tree.add_child_node(
        parent_objective_node_id=protagonist.objective_node_id,
        label="List protagonist external goal",
        objective_field_ref="field_protagonist_goal",
        description="Display-only bounded candidate.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    return tree, root, story_foundation, character_system, protagonist, antagonist, leaf


def test_operator_map_card_language_version_exists() -> None:
    assert (
        OPERATOR_MAP_CARD_LANGUAGE_VERSION
        == "v5_5_4_node_labels_minimal_card_language"
    )

    print("PASS: operator_map_card_language_version_exists")
    print()


def test_operator_map_surfaces_readable_titles_for_every_visible_node() -> None:
    (
        tree,
        root,
        story_foundation,
        character_system,
        protagonist,
        antagonist,
        leaf,
    ) = build_v5_5_4_tree()

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    assert "V5.5.4 Node Labels / Minimal Card Language." in text

    visible_labels = [
        "Write a Novel",
        "Story Foundation",
        "Character System",
        "Protagonist",
        "Antagonist / Opposition",
        "List protagonist external goal",
    ]

    for label in visible_labels:
        assert label in text

    # V5.5.4 cares that the readable title/card language is present.
    # Do not over-lock token shape here because V5.4.6 allows no-child
    # non-root nodes to render as leaf/candidate triangles.
    assert "Write a Novel  [PATH]" in text
    assert "Story Foundation  [OPTION]" in text
    assert "Character System  [PATH]" in text
    assert "Protagonist  [SELECTED]" in text
    assert "Antagonist / Opposition  [OPTION]" in text
    assert "List protagonist external goal  [OPTION]" in text

    print("PASS: operator_map_surfaces_readable_titles_for_every_visible_node")
    print()


def test_operator_map_uses_minimal_card_detail_hints() -> None:
    (
        tree,
        root,
        story_foundation,
        character_system,
        protagonist,
        antagonist,
        leaf,
    ) = build_v5_5_4_tree()

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    assert "shown in Selected Detail" in text
    assert "select for detail" in text

    assert "Child Objective · proposed · 1 child · shown in Selected Detail" in text
    assert "Child Objective · proposed · no children · select for detail" in text
    assert "Leaf / One-Shot Candidate · proposed · no children · select for detail" in text

    print("PASS: operator_map_uses_minimal_card_detail_hints")
    print()


def test_operator_map_does_not_crowd_cards_with_description_or_debug_fields() -> None:
    (
        tree,
        root,
        story_foundation,
        character_system,
        protagonist,
        antagonist,
        leaf,
    ) = build_v5_5_4_tree()

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    crowded_or_debug_text = [
        "Define the protagonist's goal",
        "Display-only bounded candidate.",
        "visual_language=",
        "leaf_reason=",
        "leaf_semantics=",
        "leaf_future_notes=",
        "compact_id",
        "RAW MODEL DEBUG",
        "Selected Node ID:",
        "Root Node ID:",
    ]

    for phrase in crowded_or_debug_text:
        assert phrase not in text, phrase

    print("PASS: operator_map_does_not_crowd_cards_with_description_or_debug_fields")
    print()


def test_selected_detail_remains_side_detail_fallback_for_descriptions() -> None:
    tree = make_objective_tree(label="V5.5.4 Detail Fallback Demo")

    root = tree.add_root_node(
        label="Write a Novel",
        objective_field_ref="field_root_novel",
        description="Top-level writing objective.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    child = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Protagonist",
        objective_field_ref="field_protagonist",
        description="Define the protagonist's goal, pressure, and arc seed.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    shell = type(
        "ShellStub",
        (),
        {
            "objective_tree_state": tree,
            "selected_objective_node_id": child.objective_node_id,
            "objective_tree_selection_message": "Selected Protagonist.",
            "parent_orchestration_unit": None,
        },
    )()

    text = CrankshaftUIShell._format_selected_objective_detail_panel(shell)

    assert "SELECTED OBJECTIVE DETAIL" in text
    assert "Selected: Protagonist" in text
    assert "Protagonist" in text
    assert "Depth: 1" in text

    print("PASS: selected_detail_remains_side_detail_fallback_for_descriptions")
    print()


def test_v5_5_4_preserves_no_mutation_no_runtime_boundary() -> None:
    methods = [
        format_selected_path_operator_map,
        CrankshaftUIShell._format_objective_tree_operator_map_surface,
        CrankshaftUIShell._format_selected_objective_detail_panel,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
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

    print("PASS: v5_5_4_preserves_no_mutation_no_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.5.4 NODE LABELS / MINIMAL CARD LANGUAGE TESTS")
    print("=" * 80)
    print()

    test_operator_map_card_language_version_exists()
    test_operator_map_surfaces_readable_titles_for_every_visible_node()
    test_operator_map_uses_minimal_card_detail_hints()
    test_operator_map_does_not_crowd_cards_with_description_or_debug_fields()
    test_selected_detail_remains_side_detail_fallback_for_descriptions()
    test_v5_5_4_preserves_no_mutation_no_runtime_boundary()

    print("=" * 80)
    print("ALL V5.5.4 NODE LABELS / MINIMAL CARD LANGUAGE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()