from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from objective_tree import validate_objective_tree

from objective_tree_demo_templates import (
    DEFAULT_NOVEL_OBJECTIVE_TREE_TEMPLATE_VERSION,
    DEFAULT_NOVEL_TEMPLATE_METADATA_KEY,
    build_default_novel_objective_tree,
    summarize_default_novel_objective_tree,
)

from objective_tree_visual_skeleton import (
    build_selected_path_visual_map,
    format_selected_path_operator_map,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.5.3
# DEFAULT MULTI-LEVEL NOVEL TEMPLATE TESTS
# ============================================================
#
# Purpose:
# - Prove a known four-level demo novel ObjectiveTree can be loaded.
# - Prove the tree supports root -> workstream -> child objective -> leaf/candidate.
# - Prove the operator map can display the default template without relying on
#   flat proposal output.
#
# Boundary:
# - Demo/template structure only.
# - No AI call.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No Judgment routing.
# - No leaf execution semantics.
# - No automatic recursive decomposition.


def labels_by_depth(tree):
    by_depth = {}

    for node in tree.nodes_by_id.values():
        by_depth.setdefault(node.depth, []).append(node.label)

    return by_depth


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def make_shell_stub():
    shell = SimpleNamespace(
        objective_tree_state=None,
        selected_objective_node_id=None,
        objective_tree_selection_message="",
        drawer_lines=[],
        refresh_messages=[],
    )

    def set_objective_tree_state(
        tree,
        *,
        selected_objective_node_id=None,
        message="",
    ):
        shell.objective_tree_state = tree
        shell.selected_objective_node_id = selected_objective_node_id
        shell.objective_tree_selection_message = message

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    def refresh_views(message):
        shell.refresh_messages.append(message)

    shell.set_objective_tree_state = set_objective_tree_state
    shell._append_drawer_line = _append_drawer_line
    shell.refresh_views = refresh_views

    return shell


def test_default_novel_template_builds_valid_four_level_tree() -> None:
    tree = build_default_novel_objective_tree()
    validation = validate_objective_tree(tree)
    summary = summarize_default_novel_objective_tree(tree)
    depth_labels = labels_by_depth(tree)

    assert validation.is_valid
    assert tree.label == "Demo Template: Write a Novel"
    assert summary.template_version == DEFAULT_NOVEL_OBJECTIVE_TREE_TEMPLATE_VERSION
    assert summary.total_node_count == len(tree.nodes_by_id)
    assert summary.workstream_count == 5
    assert summary.child_objective_count == 16
    assert summary.leaf_candidate_count == 7

    assert depth_labels[0] in (
        ["Write a Novel"],
        ["Story Outline"],
    )

    assert "Story Foundation" in depth_labels[1]
    assert "Character System" in depth_labels[1]
    assert "Plot and Chapter Structure" in depth_labels[1]
    assert "Setting and World Context" in depth_labels[1]
    assert "Draft and Review Pipeline" in depth_labels[1]

    assert "Premise and Genre" in depth_labels[2]
    assert "Protagonist" in depth_labels[2]
    assert "Act I Setup" in depth_labels[2]
    assert "Primary Setting" in depth_labels[2]
    assert "Opening Scene Plan" in depth_labels[2]

    assert "Draft a one-paragraph premise" in depth_labels[3]
    assert "List protagonist external goal" in depth_labels[3]
    assert "Write antagonist pressure point" in depth_labels[3]
    assert "Draft opening scene hook" in depth_labels[3]
    assert "Identify one continuity risk" in depth_labels[3]

    print("PASS: default_novel_template_builds_valid_four_level_tree")
    print()


def test_default_novel_template_nodes_are_marked_demo_only() -> None:
    tree = build_default_novel_objective_tree()

    for node in tree.nodes_by_id.values():
        metadata = node.metadata.get(DEFAULT_NOVEL_TEMPLATE_METADATA_KEY)

        assert metadata is not None
        assert metadata["template_version"] == DEFAULT_NOVEL_OBJECTIVE_TREE_TEMPLATE_VERSION
        assert metadata["demo_only"] is True
        assert metadata["fallback_test_structure"] is True
        assert metadata["no_runtime_behavior"] is True
        assert metadata["no_leaf_execution_semantics"] is True

    leaf = find_node_by_label(tree, "List protagonist external goal")
    leaf_metadata = leaf.metadata[DEFAULT_NOVEL_TEMPLATE_METADATA_KEY]

    assert leaf.depth == 3
    assert leaf_metadata["structural_level"] == "leaf_candidate"
    assert leaf_metadata["display_only_leaf_candidate"] is True

    print("PASS: default_novel_template_nodes_are_marked_demo_only")
    print()


def test_operator_map_displays_default_template_as_multi_level_structure() -> None:
    tree = build_default_novel_objective_tree()

    protagonist = find_node_by_label(tree, "Protagonist")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    assert (
        "PROJECT CRANKSHAFT — SELECTED-PATH OBJECTIVE MAP" in text
        or "PROJECT CRANKSHAFT — SELECTED-PATH CARD MAP" in text
    )
    assert (
        "Write a Novel" in text
        or "Story Outline" in text
    )
    assert "Character System" in text
    assert "Protagonist" in text
    assert "Antagonist / Opposition" in text
    assert "List protagonist external goal" in text

    assert "--- ROOT / GRANDPARENT ---" in text
    assert "--- PARENT / WORKSTREAM ---" in text
    assert "--- CHILD OBJECTIVE ---" in text
    assert "--- LEAF / ONE-SHOT CANDIDATE ---" in text

    assert "[SELECTED]" in text
    assert "[PATH]" in text
    assert "[OPTION]" in text

    print("PASS: operator_map_displays_default_template_as_multi_level_structure")
    print()


def test_ui_load_demo_novel_objective_tree_sets_tree_and_selection() -> None:
    shell = make_shell_stub()

    CrankshaftUIShell.load_demo_novel_objective_tree(shell)

    assert shell.objective_tree_state is not None
    assert shell.objective_tree_state.label == "Demo Template: Write a Novel"
    assert shell.selected_objective_node_id == shell.objective_tree_state.root_objective_node_id
    assert "Loaded V5.5.3 demo novel ObjectiveTree template" in (
        shell.objective_tree_selection_message
    )

    root = shell.objective_tree_state.get_root_node()
    assert root is not None
    assert root.label in ("Write a Novel", "Story Outline")

    assert shell.drawer_lines
    assert "Loaded V5.5.3 demo novel ObjectiveTree template" in shell.drawer_lines[-1]
    assert shell.refresh_messages

    print("PASS: ui_load_demo_novel_objective_tree_sets_tree_and_selection")
    print()


def test_file_menu_exposes_demo_novel_loader() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_menu_strip)

    assert 'label="Load Demo Novel ObjectiveTree"' in source
    assert "command=self.load_demo_novel_objective_tree" in source

    print("PASS: file_menu_exposes_demo_novel_loader")
    print()


def test_v5_5_3_preserves_no_runtime_boundary() -> None:
    tree = build_default_novel_objective_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    summary = summarize_default_novel_objective_tree(tree)

    assert tree.to_dict() == tree_before
    assert summary.total_node_count == len(tree.nodes_by_id)

    methods = [
        build_default_novel_objective_tree,
        summarize_default_novel_objective_tree,
        CrankshaftUIShell.load_demo_novel_objective_tree,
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
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
        "assign_triad_to_objective_node(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_5_3_preserves_no_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.5.3 DEFAULT MULTI-LEVEL NOVEL TEMPLATE TESTS")
    print("=" * 80)
    print()

    test_default_novel_template_builds_valid_four_level_tree()
    test_default_novel_template_nodes_are_marked_demo_only()
    test_operator_map_displays_default_template_as_multi_level_structure()
    test_ui_load_demo_novel_objective_tree_sets_tree_and_selection()
    test_file_menu_exposes_demo_novel_loader()
    test_v5_5_3_preserves_no_runtime_boundary()

    print("=" * 80)
    print("ALL V5.5.3 DEFAULT MULTI-LEVEL NOVEL TEMPLATE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()