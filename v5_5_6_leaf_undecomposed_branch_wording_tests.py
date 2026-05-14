from __future__ import annotations

import copy
import inspect

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    make_objective_tree,
    validate_objective_tree,
)

from objective_tree_visual_skeleton import (
    OPERATOR_MAP_UNDECOMPOSED_WORDING_VERSION,
    build_selected_path_visual_map,
    format_selected_path_operator_map,
)


# ============================================================
# PROJECT CRANKSHAFT V5.5.6
# LEAF / UNDECOMPOSED BRANCH WORDING CLEANUP TESTS
# ============================================================
#
# Purpose:
# - Prove shallow no-child workstreams do not read like true leaf tasks.
# - Prove operator map uses clearer wording for undecomposed workstreams.
# - Preserve real leaf/candidate wording for deeper bounded terminal-looking
#   task candidates.
#
# Boundary:
# - Display wording only.
# - No ObjectiveTree mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No Judgment routing.
# - No leaf execution semantics.
# - No drag/drop.
# - No reparenting.


def build_v5_5_6_tree():
    tree = make_objective_tree(label="V5.5.6 Undecomposed Branch Demo")

    root = tree.add_root_node(
        label="Build a Book Project",
        objective_field_ref="field_root_book_project",
        description="Top-level book project objective.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    decomposed_workstream = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Character System",
        objective_field_ref="field_character_system",
        description="A workstream with child objectives.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    undecomposed_workstream = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Marketing Plan",
        objective_field_ref="field_marketing_plan",
        description="A shallow workstream with no children yet.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    protagonist = tree.add_child_node(
        parent_objective_node_id=decomposed_workstream.objective_node_id,
        label="Protagonist",
        objective_field_ref="field_protagonist",
        description="Child objective under character system.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    leaf = tree.add_child_node(
        parent_objective_node_id=protagonist.objective_node_id,
        label="List protagonist external goal",
        objective_field_ref="field_protagonist_goal",
        description="Clearly bounded display-only terminal candidate.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    return tree, root, decomposed_workstream, undecomposed_workstream, protagonist, leaf


def test_undecomposed_wording_version_exists() -> None:
    assert (
        OPERATOR_MAP_UNDECOMPOSED_WORDING_VERSION
        == "v5_5_6_leaf_undecomposed_branch_wording_cleanup"
    )

    print("PASS: undecomposed_wording_version_exists")
    print()


def test_shallow_no_child_workstream_uses_undecomposed_wording() -> None:
    (
        tree,
        root,
        decomposed_workstream,
        undecomposed_workstream,
        protagonist,
        leaf,
    ) = build_v5_5_6_tree()

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    assert "V5.5.6 Leaf / Undecomposed Branch Wording Cleanup." in text

    assert "Marketing Plan" in text
    assert "Undecomposed Workstream · proposed · no children · select for detail" in text

    marketing_line_index = text.index("Marketing Plan")
    nearby_text = text[marketing_line_index: marketing_line_index + 180]

    assert "Leaf / One-Shot Candidate" not in nearby_text
    assert "Leaf Candidate" not in nearby_text
    assert "Leaf Task" not in nearby_text

    print("PASS: shallow_no_child_workstream_uses_undecomposed_wording")
    print()


def test_decomposed_workstream_keeps_normal_workstream_wording() -> None:
    (
        tree,
        root,
        decomposed_workstream,
        undecomposed_workstream,
        protagonist,
        leaf,
    ) = build_v5_5_6_tree()

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    assert "Character System" in text
    assert "Parent / Workstream · proposed · 1 child · select for detail" in text

    print("PASS: decomposed_workstream_keeps_normal_workstream_wording")
    print()


def test_deeper_terminal_candidate_keeps_leaf_candidate_wording() -> None:
    (
        tree,
        root,
        decomposed_workstream,
        undecomposed_workstream,
        protagonist,
        leaf,
    ) = build_v5_5_6_tree()

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    assert "List protagonist external goal" in text
    assert "Leaf / One-Shot Candidate · proposed · no children · select for detail" in text

    print("PASS: deeper_terminal_candidate_keeps_leaf_candidate_wording")
    print()


def test_v5_5_6_preserves_no_mutation_no_runtime_boundary() -> None:
    (
        tree,
        root,
        decomposed_workstream,
        undecomposed_workstream,
        protagonist,
        leaf,
    ) = build_v5_5_6_tree()

    tree_before = copy.deepcopy(tree.to_dict())

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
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

    print("PASS: v5_5_6_preserves_no_mutation_no_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.5.6 LEAF / UNDECOMPOSED BRANCH WORDING TESTS")
    print("=" * 80)
    print()

    test_undecomposed_wording_version_exists()
    test_shallow_no_child_workstream_uses_undecomposed_wording()
    test_decomposed_workstream_keeps_normal_workstream_wording()
    test_deeper_terminal_candidate_keeps_leaf_candidate_wording()
    test_v5_5_6_preserves_no_mutation_no_runtime_boundary()

    print("=" * 80)
    print("ALL V5.5.6 LEAF / UNDECOMPOSED BRANCH WORDING TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()