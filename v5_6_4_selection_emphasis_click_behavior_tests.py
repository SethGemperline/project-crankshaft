from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from objective_tree import validate_objective_tree

from objective_tree_demo_templates import build_default_novel_objective_tree

from objective_tree_visual_skeleton import (
    OPERATOR_MAP_SELECTION_EMPHASIS_VERSION,
    build_selected_path_visual_map,
    format_selected_path_operator_map,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.6.4
# SELECTION EMPHASIS AND CLICK BEHAVIOR TESTS
# ============================================================
#
# Purpose:
# - Prove selected/path/option cards have non-color visual emphasis.
# - Prove clicking a visible card updates selected_objective_node_id through
#   the existing selection bridge.
# - Prove card selection refreshes visible operator surfaces.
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


def make_shell_stub(*, tree, selected_objective_node_id):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.6.4 selection emphasis fixture.",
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


def test_selection_emphasis_version_exists() -> None:
    assert (
        OPERATOR_MAP_SELECTION_EMPHASIS_VERSION
        == "v5_6_4_selection_emphasis_click_behavior"
    )

    print("PASS: selection_emphasis_version_exists")
    print()


def test_selected_path_and_option_cards_have_non_color_emphasis() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    text = format_selected_path_operator_map(model)

    assert "V5.6.4 Selection Emphasis and Click Behavior." in text

    selected_border = "  #============================================================#"
    path_border = "  +============================================================+"
    option_border = "  +------------------------------------------------------------+"

    assert selected_border in text
    assert path_border in text
    assert option_border in text

    assert "  ● Protagonist  [SELECTED]" in text
    assert (
        "Write a Novel" in text
        or "Story Outline" in text
    )
    assert "  ◉ Character System  [PATH]" in text
    assert "  ○ Antagonist / Opposition  [OPTION]" in text

    # Meaning remains text/border based, not semantic-color based.
    forbidden_color_language = [
        "green",
        "yellow",
        "red",
        "blue",
        "color=",
        "fill=",
        "background=",
    ]

    for forbidden in forbidden_color_language:
        assert forbidden not in text.lower(), forbidden

    print("PASS: selected_path_and_option_cards_have_non_color_emphasis")
    print()


def test_card_click_updates_selected_node_and_refreshes_card_map() -> None:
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

    assert shell.selected_objective_node_id == root.objective_node_id
    assert (
        "  ● Write a Novel  [SELECTED]" in (
            shell.objective_tree_visual_skeleton_text.content
        )
        or "  ● Story Outline  [SELECTED]" in (
            shell.objective_tree_visual_skeleton_text.content
        )
    )
    assert "Character System" in shell.objective_tree_visual_skeleton_text.content
    assert "Protagonist" not in shell.objective_tree_visual_skeleton_text.content

    CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click(
        shell,
        character_system.objective_node_id,
    )

    assert shell.selected_objective_node_id == character_system.objective_node_id
    assert "  ● Character System  [SELECTED]" in (
        shell.objective_tree_visual_skeleton_text.content
    )
    assert "Protagonist" in shell.objective_tree_visual_skeleton_text.content

    CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click(
        shell,
        protagonist.objective_node_id,
    )

    assert shell.selected_objective_node_id == protagonist.objective_node_id
    assert "  ● Protagonist  [SELECTED]" in (
        shell.objective_tree_visual_skeleton_text.content
    )
    assert "List protagonist external goal" in (
        shell.objective_tree_visual_skeleton_text.content
    )

    assert tree.to_dict() == tree_before

    validation = validate_objective_tree(tree)
    assert validation.is_valid, validation.warning_flags

    print("PASS: card_click_updates_selected_node_and_refreshes_card_map")
    print()


def test_click_selection_refreshes_detail_workflow_and_inspector_target() -> None:
    tree = build_default_novel_objective_tree()
    root = tree.get_root_node()
    assert root is not None

    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
    )

    CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click(
        shell,
        protagonist.objective_node_id,
    )

    assert shell.selected_objective_node_id == protagonist.objective_node_id
    assert "Protagonist" in shell.objective_tree_selected_detail_text.content
    assert "Protagonist" in shell.objective_tree_workflow_state_text.content
    assert "Protagonist" in shell.objective_tree_main_view_text.content
    assert shell.inspector_refresh_count >= 1

    inspector_target = CrankshaftUIShell._get_objective_tree_inspector_target_node_id(
        shell,
        tree,
    )

    assert inspector_target == protagonist.objective_node_id

    print("PASS: click_selection_refreshes_detail_workflow_and_inspector_target")
    print()


def test_click_selection_uses_existing_tag_binding_surface() -> None:
    tree = build_default_novel_objective_tree()
    root = tree.get_root_node()
    assert root is not None

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
    )

    CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface(shell)

    assert shell.objective_tree_visual_skeleton_node_tag_map

    assert any(
        sequence == "<Button-1>"
        for tag_name, sequence, callback in (
            shell.objective_tree_visual_skeleton_text.tag_bind_calls
        )
    )

    assert any(
        kwargs.get("underline") is True
        for tag_name, kwargs in (
            shell.objective_tree_visual_skeleton_text.tag_configure_calls
        )
    )

    print("PASS: click_selection_uses_existing_tag_binding_surface")
    print()


def test_v5_6_4_preserves_selection_only_runtime_boundary() -> None:
    methods = [
        format_selected_path_operator_map,
        CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface,
        CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click,
        CrankshaftUIShell._sync_objective_tree_visual_skeleton_selection_surfaces,
        CrankshaftUIShell._get_objective_tree_inspector_target_node_id,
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

    print("PASS: v5_6_4_preserves_selection_only_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.6.4 SELECTION EMPHASIS AND CLICK BEHAVIOR TESTS")
    print("=" * 80)
    print()

    test_selection_emphasis_version_exists()
    test_selected_path_and_option_cards_have_non_color_emphasis()
    test_card_click_updates_selected_node_and_refreshes_card_map()
    test_click_selection_refreshes_detail_workflow_and_inspector_target()
    test_click_selection_uses_existing_tag_binding_surface()
    test_v5_6_4_preserves_selection_only_runtime_boundary()

    print("=" * 80)
    print("ALL V5.6.4 SELECTION EMPHASIS AND CLICK BEHAVIOR TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()