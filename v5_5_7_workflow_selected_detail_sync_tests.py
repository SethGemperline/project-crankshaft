from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from objective_tree import validate_objective_tree

from objective_tree_demo_templates import build_default_novel_objective_tree

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.5.7
# WORKFLOW / SELECTED DETAIL SYNC VERIFICATION TESTS
# ============================================================
#
# Purpose:
# - Prove Operator Map selection stays synced with selected_objective_node_id.
# - Prove Selected Detail, Workflow State, text ObjectiveTree, and Inspector
#   target all reflect the same selected node.
# - Prove the operator does not need raw inspector/debug output to know what is
#   selected.
#
# Boundary:
# - Verification/display only.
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
        objective_tree_selection_message="V5.5.7 sync verification fixture.",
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


def test_operator_map_click_syncs_selected_node_across_visible_surfaces() -> None:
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

    assert (
        "Write a Novel" in shell.objective_tree_visual_skeleton_text.content
        or "Story Outline" in shell.objective_tree_visual_skeleton_text.content
    )
    assert "Character System" in shell.objective_tree_visual_skeleton_text.content
    assert "Protagonist" not in shell.objective_tree_visual_skeleton_text.content

    CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click(
        shell,
        character_system.objective_node_id,
    )

    assert shell.selected_objective_node_id == character_system.objective_node_id

    assert "Character System" in shell.objective_tree_visual_skeleton_text.content
    assert "Character System" in shell.objective_tree_main_view_text.content
    assert "Character System" in shell.objective_tree_selected_detail_text.content
    assert "Character System" in shell.objective_tree_workflow_state_text.content

    assert "Selected: Character System" in shell.objective_tree_selected_detail_text.content
    assert "Selected node: Character System" in shell.objective_tree_workflow_state_text.content

    CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click(
        shell,
        protagonist.objective_node_id,
    )

    assert shell.selected_objective_node_id == protagonist.objective_node_id

    assert "Protagonist" in shell.objective_tree_visual_skeleton_text.content
    assert "Protagonist" in shell.objective_tree_main_view_text.content
    assert "Protagonist" in shell.objective_tree_selected_detail_text.content
    assert "Protagonist" in shell.objective_tree_workflow_state_text.content

    assert "Selected: Protagonist" in shell.objective_tree_selected_detail_text.content
    assert "Selected node: Protagonist" in shell.objective_tree_workflow_state_text.content

    assert shell.inspector_refresh_count >= 2
    assert shell.drawer_lines
    assert "Protagonist" in shell.status_var.value

    assert tree.to_dict() == tree_before

    validation = validate_objective_tree(tree)
    assert validation.is_valid, validation.warning_flags

    print("PASS: operator_map_click_syncs_selected_node_across_visible_surfaces")
    print()


def test_inspector_target_matches_operator_map_selection() -> None:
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

    inspector_target = CrankshaftUIShell._get_objective_tree_inspector_target_node_id(
        shell,
        tree,
    )

    assert inspector_target == protagonist.objective_node_id
    assert shell.selected_objective_node_id == protagonist.objective_node_id

    selected_detail = CrankshaftUIShell._format_selected_objective_detail_panel(shell)
    workflow_state = CrankshaftUIShell._format_objective_tree_workflow_state_panel(shell)
    text_tree = CrankshaftUIShell._format_objective_tree_main_view(shell)

    assert "Selected: Protagonist" in selected_detail
    assert "Selected node: Protagonist" in workflow_state
    assert "Protagonist" in text_tree

    print("PASS: inspector_target_matches_operator_map_selection")
    print()


def test_operator_can_confirm_selection_without_debug_map_or_raw_inspector() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface(shell)
    CrankshaftUIShell._refresh_selected_objective_detail_panel(shell)
    CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(shell)

    operator_map = shell.objective_tree_visual_skeleton_text.content
    selected_detail = shell.objective_tree_selected_detail_text.content
    workflow_state = shell.objective_tree_workflow_state_text.content

    assert "Protagonist" in operator_map
    assert "Protagonist" in selected_detail
    assert "Protagonist" in workflow_state

    assert "SELECTED OBJECTIVE DETAIL" in selected_detail
    assert "WORKFLOW STATE" in workflow_state

    # Primary operator surfaces should not require the dense V5.4 sync/debug block.
    assert "SYNC STATUS" not in operator_map
    assert "RAW MODEL DEBUG" not in operator_map
    assert "Visual Map Selected Label:" not in operator_map
    assert "Inspector Target Node ID:" not in operator_map

    print("PASS: operator_can_confirm_selection_without_debug_map_or_raw_inspector")
    print()


def test_debug_map_still_exposes_dense_sync_status_when_needed() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    CrankshaftUIShell._refresh_objective_tree_visual_debug_surface(shell)

    debug_text = shell.objective_tree_visual_debug_text.content

    assert "SYNC STATUS" in debug_text
    assert "Selected Label: Protagonist" in debug_text
    assert "Inspector Target Label: Protagonist" in debug_text
    assert "Visual Map Selected Label: Protagonist" in debug_text
    assert "Selection Sync: OK" in debug_text

    print("PASS: debug_map_still_exposes_dense_sync_status_when_needed")
    print()


def test_v5_5_7_preserves_selection_display_only_boundary() -> None:
    methods = [
        CrankshaftUIShell._sync_objective_tree_visual_skeleton_selection_surfaces,
        CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click,
        CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface,
        CrankshaftUIShell._refresh_selected_objective_detail_panel,
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel,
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

    print("PASS: v5_5_7_preserves_selection_display_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.5.7 WORKFLOW / SELECTED DETAIL SYNC VERIFICATION TESTS")
    print("=" * 80)
    print()

    test_operator_map_click_syncs_selected_node_across_visible_surfaces()
    test_inspector_target_matches_operator_map_selection()
    test_operator_can_confirm_selection_without_debug_map_or_raw_inspector()
    test_debug_map_still_exposes_dense_sync_status_when_needed()
    test_v5_5_7_preserves_selection_display_only_boundary()

    print("=" * 80)
    print("ALL V5.5.7 WORKFLOW / SELECTED DETAIL SYNC VERIFICATION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()