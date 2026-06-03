from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from objective_tree import validate_objective_tree

from objective_tree_demo_templates import (
    build_default_novel_objective_tree,
    summarize_default_novel_objective_tree,
)

from objective_tree_visual_skeleton import (
    OPERATOR_MAP_DEMO_VALIDATION_VERSION,
    build_selected_path_visual_map,
    format_selected_path_operator_map,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.6.6
# DEMO TREE VISUAL VALIDATION TESTS
# ============================================================
#
# Purpose:
# - Prove the default demo novel ObjectiveTree is usable as the main V5.6
#   visual validation scaffold.
# - Prove the card map shows root -> workstream -> child -> leaf/candidate
#   navigation using that known demo tree.
# - Prove the UI demo loader feeds the card map without AI/runtime execution.
#
# Boundary:
# - Demo/visual validation only.
# - No AI call.
# - No ObjectiveTree mutation from selection.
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


def make_shell_stub():
    shell = SimpleNamespace(
        objective_tree_state=None,
        selected_objective_node_id=None,
        objective_tree_selection_message="",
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
        refresh_messages=[],
        status_var=FakeStatusVar(),
        inspector_refresh_count=0,
        hierarchy_refresh_count=0,
        parent_refresh_count=0,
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
        CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface(shell)
        CrankshaftUIShell._refresh_objective_tree_main_view(shell)
        CrankshaftUIShell._refresh_selected_objective_detail_panel(shell)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(shell)

    def _refresh_objective_tree_inspector_window():
        shell.inspector_refresh_count += 1

    def _refresh_objective_hierarchy_window():
        shell.hierarchy_refresh_count += 1

    def _refresh_parent_orchestration_window():
        shell.parent_refresh_count += 1

    shell.set_objective_tree_state = set_objective_tree_state
    shell._append_drawer_line = _append_drawer_line
    shell.refresh_views = refresh_views
    shell._refresh_objective_tree_inspector_window = _refresh_objective_tree_inspector_window
    shell._refresh_objective_hierarchy_window = _refresh_objective_hierarchy_window
    shell._refresh_parent_orchestration_window = _refresh_parent_orchestration_window

    return shell


def test_demo_validation_version_exists() -> None:
    assert (
        OPERATOR_MAP_DEMO_VALIDATION_VERSION
        == "v5_6_6_demo_tree_visual_validation"
    )

    print("PASS: demo_validation_version_exists")
    print()


def test_demo_tree_summary_matches_visual_validation_shape() -> None:
    tree = build_default_novel_objective_tree()
    summary = summarize_default_novel_objective_tree(tree)

    assert tree.label in (
        "Demo Template: Write a Novel",
        "Demo Template: Story Outline",
    )
    assert summary.total_node_count == len(tree.nodes_by_id)
    assert summary.workstream_count == 5
    assert summary.child_objective_count == 16
    assert summary.leaf_candidate_count == 7

    validation = validate_objective_tree(tree)
    assert validation.is_valid, validation.warning_flags

    print("PASS: demo_tree_summary_matches_visual_validation_shape")
    print()


def test_root_card_map_shows_demo_workstream_choices() -> None:
    tree = build_default_novel_objective_tree()
    root = tree.get_root_node()
    assert root is not None

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    assert "PROJECT CRANKSHAFT — SELECTED-PATH CARD MAP" in text
    assert "V5.6.6 Demo Tree Visual Validation." in text

    assert (
        "Selected: Write a Novel" in text
        or "Selected: Story Outline" in text
    )
    assert "BAND 1/4: Root / Grandparent" in text
    assert "BAND 2/4: Parent / Workstream" in text

    expected_workstreams = [
        "Story Foundation",
        "Character System",
        "Plot and Chapter Structure",
        "Setting and World Context",
        "Draft and Review Pipeline",
    ]

    for label in expected_workstreams:
        assert label in text

    # Root selection should not jump directly to grandchildren.
    assert "Protagonist" not in text
    assert "List protagonist external goal" not in text

    print("PASS: root_card_map_shows_demo_workstream_choices")
    print()


def test_workstream_card_map_shows_child_objectives() -> None:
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

    assert "Protagonist" in text
    assert "Antagonist / Opposition" in text
    assert "Supporting Cast" in text

    # Child leaf should not reveal until the child objective is selected.
    assert "List protagonist external goal" not in text

    print("PASS: workstream_card_map_shows_child_objectives")
    print()


def test_child_card_map_shows_leaf_candidate() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    assert "Selected: Protagonist" in text
    assert (
        "Path: Write a Novel -> Character System -> Protagonist" in text
        or "Path: Story Outline -> Character System -> Protagonist" in text
    )

    assert (
        "Write a Novel" in text
        or "Story Outline" in text
    )
    assert "Character System" in text
    assert "Protagonist" in text
    assert "Antagonist / Opposition" in text
    assert "List protagonist external goal" in text

    assert "Leaf / One-Shot Candidate" in text
    assert "[SELECTED]" in text
    assert "[PATH]" in text
    assert "[OPTION]" in text

    print("PASS: child_card_map_shows_leaf_candidate")
    print()


def test_ui_demo_loader_feeds_card_map_and_selection_flow() -> None:
    shell = make_shell_stub()

    CrankshaftUIShell.load_demo_novel_objective_tree(shell)

    assert shell.objective_tree_state is not None
    assert shell.objective_tree_state.label in (
        "Demo Template: Write a Novel",
        "Demo Template: Story Outline",
    )

    root = shell.objective_tree_state.get_root_node()
    assert root is not None
    assert shell.selected_objective_node_id == root.objective_node_id

    assert "Loaded V5.5.3 demo novel ObjectiveTree template" in (
        shell.objective_tree_selection_message
    )
    assert shell.drawer_lines
    assert shell.refresh_messages

    card_map = shell.objective_tree_visual_skeleton_text.content

    assert "PROJECT CRANKSHAFT — SELECTED-PATH CARD MAP" in card_map
    assert (
        "Selected: Write a Novel" in card_map
        or "Selected: Story Outline" in card_map
    )
    assert "Character System" in card_map
    assert "Protagonist" not in card_map

    character_system = find_node_by_label(shell.objective_tree_state, "Character System")
    protagonist = find_node_by_label(shell.objective_tree_state, "Protagonist")

    tree_before = copy.deepcopy(shell.objective_tree_state.to_dict())

    CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click(
        shell,
        character_system.objective_node_id,
    )

    assert shell.selected_objective_node_id == character_system.objective_node_id
    assert "Selected: Character System" in shell.objective_tree_visual_skeleton_text.content
    assert "Protagonist" in shell.objective_tree_visual_skeleton_text.content

    CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click(
        shell,
        protagonist.objective_node_id,
    )

    assert shell.selected_objective_node_id == protagonist.objective_node_id
    assert "Selected: Protagonist" in shell.objective_tree_visual_skeleton_text.content
    assert "List protagonist external goal" in (
        shell.objective_tree_visual_skeleton_text.content
    )
    assert "Selected: Protagonist" in shell.objective_tree_selected_detail_text.content
    assert "Selected node: Protagonist" in shell.objective_tree_workflow_state_text.content

    assert shell.objective_tree_state.to_dict() == tree_before

    print("PASS: ui_demo_loader_feeds_card_map_and_selection_flow")
    print()


def test_v5_6_6_preserves_demo_visual_validation_only_boundary() -> None:
    methods = [
        build_default_novel_objective_tree,
        summarize_default_novel_objective_tree,
        format_selected_path_operator_map,
        CrankshaftUIShell.load_demo_novel_objective_tree,
        CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click,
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

    print("PASS: v5_6_6_preserves_demo_visual_validation_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.6.6 DEMO TREE VISUAL VALIDATION TESTS")
    print("=" * 80)
    print()

    test_demo_validation_version_exists()
    test_demo_tree_summary_matches_visual_validation_shape()
    test_root_card_map_shows_demo_workstream_choices()
    test_workstream_card_map_shows_child_objectives()
    test_child_card_map_shows_leaf_candidate()
    test_ui_demo_loader_feeds_card_map_and_selection_flow()
    test_v5_6_6_preserves_demo_visual_validation_only_boundary()

    print("=" * 80)
    print("ALL V5.6.6 DEMO TREE VISUAL VALIDATION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()