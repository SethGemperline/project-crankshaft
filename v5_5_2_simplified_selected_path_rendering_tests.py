from __future__ import annotations

import inspect

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    make_objective_tree,
)

from objective_tree_visual_skeleton import (
    OPERATOR_MAP_FORMAT_VERSION,
    build_selected_path_visual_map,
    format_selected_path_operator_map,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.5.2
# SIMPLIFIED SELECTED-PATH RENDERING TESTS
# ============================================================
#
# Purpose:
# - Prove the operator map renders like a simplified map, not a dense report.
# - Prove node labels remain the primary operator-facing information.
# - Prove only minimal node information is shown:
#   token, selected/path/option marker, structural level, status, child count.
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
# - No full graph engine.


def build_v5_5_2_tree():
    tree = make_objective_tree(label="V5.5.2 Simplified Map Demo")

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
        description="Main character objective.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    antagonist = tree.add_child_node(
        parent_objective_node_id=character_system.objective_node_id,
        label="Antagonist / Opposition",
        objective_field_ref="field_antagonist",
        description="Opposition objective.",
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


def test_operator_map_version_updates_to_v5_5_2() -> None:
    assert OPERATOR_MAP_FORMAT_VERSION == "v5_5_2_simplified_selected_path_rendering"

    print("PASS: operator_map_version_updates_to_v5_5_2")
    print()


def test_operator_map_uses_simplified_band_and_node_language() -> None:
    (
        tree,
        root,
        story_foundation,
        character_system,
        protagonist,
        antagonist,
        leaf,
    ) = build_v5_5_2_tree()

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    assert "V5.5.1 Operator Map / Debug Map Split." in text
    assert "V5.5.2 Simplified Selected-Path Rendering." in text
    assert "FOUR-BAND VISUAL SKELETON" in text

    assert "--- ROOT / GRANDPARENT ---" in text
    assert "--- PARENT / WORKSTREAM ---" in text
    assert "--- CHILD OBJECTIVE ---" in text
    assert "--- LEAF / ONE-SHOT CANDIDATE ---" in text

    assert "Write a Novel" in text
    assert "Story Foundation" in text
    assert "Character System" in text
    assert "Protagonist" in text
    assert "Antagonist / Opposition" in text
    assert "List protagonist external goal" in text

    assert "[SELECTED]" in text
    assert "[PATH]" in text
    assert "[OPTION]" in text

    assert "Root / Grandparent · active · 2 children" in text
    assert "Parent / Workstream · proposed · 2 children" in text
    assert "Child Objective · proposed · 1 child" in text

    print("PASS: operator_map_uses_simplified_band_and_node_language")
    print()


def test_operator_map_removes_report_style_explanation_text() -> None:
    (
        tree,
        root,
        story_foundation,
        character_system,
        protagonist,
        antagonist,
        leaf,
    ) = build_v5_5_2_tree()

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    removed_report_phrases = [
        "Operator Rule:",
        "Click a visible objective",
        "Details, IDs",
        "raw model data",
        "visible options than the soft display target",
        "Selected Node ID:",
        "Root Node ID:",
        "RAW MODEL DEBUG",
        "Sync Rule:",
    ]

    for phrase in removed_report_phrases:
        assert phrase not in text, phrase

    hidden_debug_fields = [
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
    ]

    for hidden in hidden_debug_fields:
        assert hidden not in text, hidden

    print("PASS: operator_map_removes_report_style_explanation_text")
    print()


def test_ui_operator_surface_still_uses_simplified_operator_formatter() -> None:
    source = inspect.getsource(CrankshaftUIShell._format_objective_tree_operator_map_surface)

    assert "format_selected_path_operator_map(model)" in source
    assert "build_selected_path_visual_map" in source
    assert "Does not mutate ObjectiveTree" in source

    print("PASS: ui_operator_surface_still_uses_simplified_operator_formatter")
    print()


def test_v5_5_2_preserves_no_mutation_no_runtime_boundary() -> None:
    methods = [
        format_selected_path_operator_map,
        CrankshaftUIShell._format_objective_tree_operator_map_surface,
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

    print("PASS: v5_5_2_preserves_no_mutation_no_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.5.2 SIMPLIFIED SELECTED-PATH RENDERING TESTS")
    print("=" * 80)
    print()

    test_operator_map_version_updates_to_v5_5_2()
    test_operator_map_uses_simplified_band_and_node_language()
    test_operator_map_removes_report_style_explanation_text()
    test_ui_operator_surface_still_uses_simplified_operator_formatter()
    test_v5_5_2_preserves_no_mutation_no_runtime_boundary()

    print("=" * 80)
    print("ALL V5.5.2 SIMPLIFIED SELECTED-PATH RENDERING TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()