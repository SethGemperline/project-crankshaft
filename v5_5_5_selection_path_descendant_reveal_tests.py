from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from objective_tree import validate_objective_tree

from objective_tree_demo_templates import build_default_novel_objective_tree

from objective_tree_visual_skeleton import (
    OPERATOR_MAP_REVEAL_VERSION,
    build_selected_path_visual_map,
    format_selected_path_operator_map,
    operator_map_revealed_descendant_labels,
    operator_map_selected_path_labels,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.5.5
# SELECTION PATH AND DESCENDANT REVEAL TESTS
# ============================================================
#
# Purpose:
# - Prove selecting/clicking a node updates the selected path.
# - Prove the operator map reveals directly related descendants below the
#   selected node.
# - Prove higher path context remains visible.
#
# Boundary:
# - Display/selection only.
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


class FakeStatusVar:
    def __init__(self):
        self.value = ""

    def set(self, value):
        self.value = value


class FakeTextWidget:
    def __init__(self):
        self.content = ""
        self.state_log = []
        self.cursor_log = []
        self.tag_add_calls = []
        self.tag_bind_calls = []
        self.tag_configure_calls = []
        self.see_calls = []
        self.yview_fraction = 0.0
        self.yview_moveto_calls = []

    def configure(self, **kwargs):
        if "state" in kwargs:
            self.state_log.append(kwargs["state"])
        if "cursor" in kwargs:
            self.cursor_log.append(kwargs["cursor"])

    def delete(self, start, end):
        self.content = ""

    def insert(self, index, text):
        self.content = text

    def get(self, start, end):
        return self.content

    def search(self, pattern, start, end):
        position = self.content.find(pattern)

        if position < 0:
            return ""

        before = self.content[:position]
        line = before.count("\n") + 1
        previous_newline = before.rfind("\n")
        column = position if previous_newline < 0 else position - previous_newline - 1

        return f"{line}.{column}"

    def tag_add(self, tag_name, start, end):
        self.tag_add_calls.append((tag_name, start, end))

    def tag_bind(self, tag_name, sequence, callback):
        self.tag_bind_calls.append((tag_name, sequence, callback))

    def tag_configure(self, tag_name, **kwargs):
        self.tag_configure_calls.append((tag_name, kwargs))

    def see(self, index):
        self.see_calls.append(index)

    def yview(self):
        return (self.yview_fraction, min(1.0, self.yview_fraction + 0.25))

    def yview_moveto(self, fraction):
        self.yview_moveto_calls.append(fraction)
        self.yview_fraction = fraction


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def make_shell_stub(*, tree, selected_objective_node_id):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.5.5 reveal fixture.",
        objective_tree_visual_skeleton_text=FakeTextWidget(),
        objective_tree_visual_debug_text=FakeTextWidget(),
        objective_tree_visual_skeleton_node_tag_map={},
        objective_tree_main_view_text=FakeTextWidget(),
        objective_tree_main_view_node_tag_map={},
        objective_tree_main_view_scroll_target_node_id=None,
        objective_tree_selected_detail_text=FakeTextWidget(),
        selected_objective_detail_text=FakeTextWidget(),
        objective_tree_workflow_state_text=FakeTextWidget(),
        parent_orchestration_unit=None,
        latest_decomposition_proposal=None,
        latest_decomposition_proposal_validation=None,
        latest_objective_tree_preview=None,
        latest_objective_tree_preview_message="No ObjectiveTree preview built yet.",
        latest_objective_tree_application_result=None,
        latest_objective_tree_application_message=(
            "No ObjectiveTree preview application has been performed yet."
        ),
        latest_decomposition_parent_approval_result=None,
        latest_objective_tree_linkage_result=None,
        latest_objective_tree_linkage_message=(
            "No ObjectiveTree / ParentOrchestration linkage has been performed yet."
        ),
        latest_selected_node_decomposition_result=None,
        latest_selected_node_decomposition_message=(
            "No selected-node sub-decomposition proposal has been generated yet."
        ),
        drawer_lines=[],
        status_var=FakeStatusVar(),
        inspector_refresh_count=0,
        hierarchy_refresh_count=0,
        parent_refresh_count=0,
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    def _refresh_objective_tree_inspector_window():
        shell.inspector_refresh_count += 1

    def _refresh_objective_hierarchy_window():
        shell.hierarchy_refresh_count += 1

    def _refresh_parent_orchestration_window():
        shell.parent_refresh_count += 1

    shell._append_drawer_line = _append_drawer_line
    shell._refresh_objective_tree_inspector_window = _refresh_objective_tree_inspector_window
    shell._refresh_objective_hierarchy_window = _refresh_objective_hierarchy_window
    shell._refresh_parent_orchestration_window = _refresh_parent_orchestration_window

    return shell


def test_reveal_version_exists() -> None:
    assert OPERATOR_MAP_REVEAL_VERSION == "v5_5_5_selection_path_descendant_reveal"

    print("PASS: reveal_version_exists")
    print()


def test_root_selection_reveals_workstream_descendants_only() -> None:
    tree = build_default_novel_objective_tree()
    root = tree.get_root_node()
    assert root is not None

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
    )

    path_labels = operator_map_selected_path_labels(model)
    reveal_labels = operator_map_revealed_descendant_labels(model)
    text = format_selected_path_operator_map(model)

    assert path_labels in (
        ["Write a Novel"],
        ["Story Outline"],
    )

    expected_workstreams = [
        "Story Foundation",
        "Character System",
        "Plot and Chapter Structure",
        "Setting and World Context",
        "Draft and Review Pipeline",
    ]

    for label in expected_workstreams:
        assert label in reveal_labels
        assert label in text

    assert "Protagonist" not in reveal_labels
    assert "List protagonist external goal" not in reveal_labels

    print("PASS: root_selection_reveals_workstream_descendants_only")
    print()


def test_workstream_selection_reveals_child_objectives_below_context_path() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    path_labels = operator_map_selected_path_labels(model)
    reveal_labels = operator_map_revealed_descendant_labels(model)
    text = format_selected_path_operator_map(model)

    assert path_labels in (
        ["Write a Novel", "Character System"],
        ["Story Outline", "Character System"],
    )

    expected_children = [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    for label in expected_children:
        assert label in reveal_labels
        assert label in text

    assert (
        "Write a Novel" in text
        or "Story Outline" in text
    )
    assert "Character System" in text
    assert "List protagonist external goal" not in reveal_labels

    print("PASS: workstream_selection_reveals_child_objectives_below_context_path")
    print()


def test_child_objective_selection_reveals_leaf_candidate_below_context_path() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    path_labels = operator_map_selected_path_labels(model)
    reveal_labels = operator_map_revealed_descendant_labels(model)
    text = format_selected_path_operator_map(model)

    assert path_labels in (
        [
            "Write a Novel",
            "Character System",
            "Protagonist",
        ],
        [
            "Story Outline",
            "Character System",
            "Protagonist",
        ],
    )

    assert "List protagonist external goal" in reveal_labels
    assert "List protagonist external goal" in text

    assert (
        "Write a Novel" in text
        or "Story Outline" in text
    )
    assert "Character System" in text
    assert "Protagonist" in text
    assert "Antagonist / Opposition" in text

    print("PASS: child_objective_selection_reveals_leaf_candidate_below_context_path")
    print()


def test_visual_map_click_updates_selection_and_reveals_new_descendants() -> None:
    tree = build_default_novel_objective_tree()
    root = tree.get_root_node()
    assert root is not None

    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
    )

    CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface(shell)

    assert "Story Foundation" in shell.objective_tree_visual_skeleton_text.content
    assert "Character System" in shell.objective_tree_visual_skeleton_text.content
    assert "Protagonist" not in shell.objective_tree_visual_skeleton_text.content

    CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click(
        shell,
        character_system.objective_node_id,
    )

    assert shell.selected_objective_node_id == character_system.objective_node_id
    assert "Character System" in shell.objective_tree_visual_skeleton_text.content
    assert "Protagonist" in shell.objective_tree_visual_skeleton_text.content
    assert "Antagonist / Opposition" in shell.objective_tree_visual_skeleton_text.content
    assert "List protagonist external goal" not in (
        shell.objective_tree_visual_skeleton_text.content
    )

    CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click(
        shell,
        protagonist.objective_node_id,
    )

    assert shell.selected_objective_node_id == protagonist.objective_node_id
    assert (
        "Write a Novel" in shell.objective_tree_visual_skeleton_text.content
        or "Story Outline" in shell.objective_tree_visual_skeleton_text.content
    )
    assert "Character System" in shell.objective_tree_visual_skeleton_text.content
    assert "Protagonist" in shell.objective_tree_visual_skeleton_text.content
    assert "List protagonist external goal" in (
        shell.objective_tree_visual_skeleton_text.content
    )

    assert tree.to_dict() == tree_before

    validation = validate_objective_tree(tree)
    assert validation.is_valid, validation.warning_flags

    print("PASS: visual_map_click_updates_selection_and_reveals_new_descendants")
    print()


def test_v5_5_5_preserves_selection_only_runtime_boundary() -> None:
    methods = [
        operator_map_selected_path_labels,
        operator_map_revealed_descendant_labels,
        CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click,
        CrankshaftUIShell._sync_objective_tree_visual_skeleton_selection_surfaces,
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

    print("PASS: v5_5_5_preserves_selection_only_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.5.5 SELECTION PATH AND DESCENDANT REVEAL TESTS")
    print("=" * 80)
    print()

    test_reveal_version_exists()
    test_root_selection_reveals_workstream_descendants_only()
    test_workstream_selection_reveals_child_objectives_below_context_path()
    test_child_objective_selection_reveals_leaf_candidate_below_context_path()
    test_visual_map_click_updates_selection_and_reveals_new_descendants()
    test_v5_5_5_preserves_selection_only_runtime_boundary()

    print("=" * 80)
    print("ALL V5.5.5 SELECTION PATH AND DESCENDANT REVEAL TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()