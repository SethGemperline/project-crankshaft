from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    make_objective_tree,
    validate_objective_tree,
)

from objective_tree_visual_skeleton import build_selected_path_visual_map

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.4.5
# VISUAL SKELETON SELECTION SYNC TESTS
# ============================================================
#
# Purpose:
# - Keep Selected-Path Map selection synchronized with existing selected-node
#   state surfaces.
# - Visual map selection should update the same selected_objective_node_id used
#   by Selected Detail, Workflow State, text ObjectiveTree, and Inspector.
#
# Boundary:
# - Selection/display sync only.
# - No drag/drop.
# - No reparenting.
# - No ObjectiveTree mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No Judgment routing.
# - No leaf execution semantics.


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


def build_sync_tree():
    tree = make_objective_tree(label="V5.4.5 Selection Sync Demo")

    root = tree.add_root_node(
        label="Root Sync Objective",
        objective_field_ref="field_root",
        description="Root objective.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    workstream = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Sync Workstream",
        objective_field_ref="field_workstream",
        description="Workstream.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    child = tree.add_child_node(
        parent_objective_node_id=workstream.objective_node_id,
        label="Sync Child Objective",
        objective_field_ref="field_child",
        description="Child objective.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    leaf = tree.add_child_node(
        parent_objective_node_id=child.objective_node_id,
        label="Sync Leaf Candidate",
        objective_field_ref="field_leaf",
        description="Leaf candidate.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    return tree, root, workstream, child, leaf


def make_shell_stub(*, tree, selected_objective_node_id):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="No ObjectiveTree node selected.",
        objective_tree_visual_skeleton_text=FakeTextWidget(),
        objective_tree_visual_skeleton_node_tag_map={},
        objective_tree_main_view_text=FakeTextWidget(),
        objective_tree_main_view_node_tag_map={},
        objective_tree_main_view_scroll_target_node_id=None,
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
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    def _refresh_objective_tree_inspector_window():
        shell.inspector_refresh_count += 1

    shell._append_drawer_line = _append_drawer_line
    shell._refresh_objective_tree_inspector_window = (
        _refresh_objective_tree_inspector_window
    )

    return shell


def test_visual_skeleton_sync_status_reports_shared_selected_state() -> None:
    tree, root, workstream, child, leaf = build_sync_tree()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=child.objective_node_id,
    )

    text = CrankshaftUIShell._format_objective_tree_visual_skeleton_sync_status(shell)

    assert "SYNC STATUS" in text
    assert f"Shared Selected Node ID: {child.objective_node_id}" in text
    assert "Selected Label: Sync Child Objective" in text
    assert f"Inspector Target Node ID: {child.objective_node_id}" in text
    assert "Inspector Target Label: Sync Child Objective" in text
    assert "Visual Map Selected Label: Sync Child Objective" in text
    assert "Selection Sync: OK" in text
    assert "Selected-Path Map, text ObjectiveTree, Selected Detail, Workflow State, and Inspector" in text

    print("PASS: visual_skeleton_sync_status_reports_shared_selected_state")
    print()


def test_visual_skeleton_surface_includes_sync_status_block() -> None:
    tree, root, workstream, child, leaf = build_sync_tree()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=workstream.objective_node_id,
    )

    text = CrankshaftUIShell._format_objective_tree_visual_skeleton_surface(shell)

    assert "PROJECT CRANKSHAFT — SELECTED-PATH OBJECTIVE MAP" in text
    assert "SYNC STATUS" in text
    assert "Shared Selected Node ID:" in text
    assert "Visual Map Selected Label: Sync Workstream" in text
    assert "Selection Sync: OK" in text

    print("PASS: visual_skeleton_surface_includes_sync_status_block")
    print()


def test_visual_map_click_updates_shared_selection_state_for_detail_workflow_and_inspector() -> None:
    tree, root, workstream, child, leaf = build_sync_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=workstream.objective_node_id,
    )

    CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface(shell)

    selected = CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click(
        shell,
        child.objective_node_id,
    )

    assert selected is True
    assert shell.selected_objective_node_id == child.objective_node_id

    inspector_target = CrankshaftUIShell._get_objective_tree_inspector_target_node_id(
        shell,
        tree,
    )
    workflow_target = CrankshaftUIShell._workflow_state_target_node_id(shell)

    assert inspector_target == child.objective_node_id
    assert workflow_target == child.objective_node_id

    selected_detail = CrankshaftUIShell._format_selected_objective_detail_panel(shell)
    workflow_state = CrankshaftUIShell._format_objective_tree_workflow_state_panel(shell)
    visual_surface = CrankshaftUIShell._format_objective_tree_visual_skeleton_surface(
        shell
    )

    assert "Selected: Sync Child Objective" in selected_detail
    assert "Selected node: Sync Child Objective" in workflow_state
    assert "Visual Map Selected Label: Sync Child Objective" in visual_surface
    assert "Selection Sync: OK" in visual_surface

    assert "Sync Child Objective" in shell.status_var.value
    assert shell.drawer_lines
    assert shell.inspector_refresh_count >= 1

    assert tree.to_dict() == tree_before

    print("PASS: visual_map_click_updates_shared_selection_state_for_detail_workflow_and_inspector")
    print()


def test_visual_map_click_refreshes_all_display_surfaces() -> None:
    tree, root, workstream, child, leaf = build_sync_tree()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=workstream.objective_node_id,
    )

    CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click(
        shell,
        child.objective_node_id,
    )

    assert shell.selected_objective_node_id == child.objective_node_id

    visual_surface = CrankshaftUIShell._format_objective_tree_visual_skeleton_surface(
        shell
    )
    text_tree = CrankshaftUIShell._format_objective_tree_main_view(shell)
    selected_detail = CrankshaftUIShell._format_selected_objective_detail_panel(shell)
    workflow_state = CrankshaftUIShell._format_objective_tree_workflow_state_panel(shell)

    assert "Sync Child Objective" in visual_surface
    assert "Sync Child Objective" in text_tree
    assert "Sync Child Objective" in selected_detail
    assert "Sync Child Objective" in workflow_state

    assert "Selection Sync: OK" in visual_surface
    assert "Selected: Sync Child Objective" in selected_detail
    assert "Selected node: Sync Child Objective" in workflow_state

    # The visual skeleton and text tree fake widgets should also have been refreshed
    # when their matching fake attributes are present.
    assert "Sync Child Objective" in shell.objective_tree_visual_skeleton_text.content
    assert "Sync Child Objective" in shell.objective_tree_main_view_text.content

    print("PASS: visual_map_click_refreshes_all_display_surfaces")
    print()


def test_v5_4_5_preserves_selection_display_sync_boundary() -> None:
    methods = [
        CrankshaftUIShell._format_objective_tree_visual_skeleton_sync_status,
        CrankshaftUIShell._sync_objective_tree_visual_skeleton_selection_surfaces,
        CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click,
        CrankshaftUIShell._format_objective_tree_visual_skeleton_surface,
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

    tree, root, workstream, child, leaf = build_sync_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
    )

    CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click(
        shell,
        leaf.objective_node_id,
    )

    assert tree.to_dict() == tree_before

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: v5_4_5_preserves_selection_display_sync_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.4.5 VISUAL SKELETON SELECTION SYNC TESTS")
    print("=" * 80)
    print()

    test_visual_skeleton_sync_status_reports_shared_selected_state()
    test_visual_skeleton_surface_includes_sync_status_block()
    test_visual_map_click_updates_shared_selection_state_for_detail_workflow_and_inspector()
    test_visual_map_click_refreshes_all_display_surfaces()
    test_v5_4_5_preserves_selection_display_sync_boundary()

    print("=" * 80)
    print("ALL V5.4.5 VISUAL SKELETON SELECTION SYNC TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()