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
# PROJECT CRANKSHAFT V5.4.4
# CLICK-TO-SELECT VISUAL MAP TESTS
# ============================================================
#
# Purpose:
# - Make Selected-Path Map nodes clickable.
# - Clicking a visible visual-map node updates selected_objective_node_id.
# - Visual map selection stays synchronized with existing ObjectiveTree
#   Selected Detail / Workflow / Inspector selection state.
#
# Boundary:
# - Selection only.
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


class FakeTaggedTextWidget:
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

    def tag_add(self, tag_name, start, end):
        self.tag_add_calls.append((tag_name, start, end))

    def tag_bind(self, tag_name, sequence, callback):
        self.tag_bind_calls.append((tag_name, sequence, callback))

    def tag_configure(self, tag_name, **kwargs):
        self.tag_configure_calls.append((tag_name, kwargs))

    def see(self, index):
        self.see_calls.append(index)


def build_visual_map_tree():
    tree = make_objective_tree(label="V5.4.4 Click Map Demo")

    root = tree.add_root_node(
        label="Root Click Demo Objective",
        objective_field_ref="field_root",
        description="Root objective.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    workstream = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Clickable Workstream",
        objective_field_ref="field_workstream",
        description="Clickable workstream.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    child = tree.add_child_node(
        parent_objective_node_id=workstream.objective_node_id,
        label="Clickable Child Objective",
        objective_field_ref="field_child",
        description="Clickable child objective.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    leaf = tree.add_child_node(
        parent_objective_node_id=child.objective_node_id,
        label="Clickable Leaf Candidate",
        objective_field_ref="field_leaf",
        description="Clickable leaf candidate.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    return tree, root, workstream, child, leaf


def make_shell_stub(*, tree, selected_objective_node_id, visual_text=None):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="No ObjectiveTree node selected.",
        objective_tree_visual_skeleton_text=visual_text,
        objective_tree_visual_skeleton_node_tag_map={},
        objective_tree_main_view_text=None,
        objective_tree_main_view_node_tag_map={},
        objective_tree_main_view_scroll_target_node_id=None,
        parent_orchestration_unit=None,
        latest_selected_node_decomposition_result=None,
        latest_selected_node_decomposition_message=(
            "No selected-node sub-decomposition proposal has been generated yet."
        ),
        latest_decomposition_parent_approval_result=None,
        latest_objective_tree_linkage_result=None,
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


def test_visual_skeleton_click_methods_exist_and_are_selection_only() -> None:
    assert hasattr(CrankshaftUIShell, "_objective_tree_visual_skeleton_tag_for_node")
    assert hasattr(CrankshaftUIShell, "_bind_objective_tree_visual_skeleton_selection_tags")
    assert hasattr(CrankshaftUIShell, "_handle_objective_tree_visual_skeleton_node_click")

    bind_source = inspect.getsource(
        CrankshaftUIShell._bind_objective_tree_visual_skeleton_selection_tags
    )
    handler_source = inspect.getsource(
        CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click
    )
    refresh_source = inspect.getsource(
        CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface
    )

    assert "tag_bind" in bind_source
    assert '"<Button-1>"' in bind_source
    assert "_handle_objective_tree_visual_skeleton_node_click" in bind_source
    assert "_bind_objective_tree_visual_skeleton_selection_tags" in refresh_source

    assert "_handle_objective_tree_main_view_node_click" in handler_source
    assert "_sync_objective_tree_visual_skeleton_selection_surfaces" in handler_source

    print("PASS: visual_skeleton_click_methods_exist_and_are_selection_only")
    print()


def test_refresh_visual_skeleton_surface_creates_clickable_tags_for_visible_nodes() -> None:
    tree, root, workstream, child, leaf = build_visual_map_tree()
    fake_text = FakeTaggedTextWidget()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=child.objective_node_id,
        visual_text=fake_text,
    )

    CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface(shell)

    assert (
        "PROJECT CRANKSHAFT — SELECTED-PATH OBJECTIVE MAP" in fake_text.content
        or "PROJECT CRANKSHAFT — SELECTED-PATH CARD MAP" in fake_text.content
    )
    assert "Clickable Workstream" in fake_text.content
    assert "Clickable Child Objective" in fake_text.content
    assert "Clickable Leaf Candidate" in fake_text.content

    workstream_tag = CrankshaftUIShell._objective_tree_visual_skeleton_tag_for_node(
        shell,
        workstream.objective_node_id,
    )
    child_tag = CrankshaftUIShell._objective_tree_visual_skeleton_tag_for_node(
        shell,
        child.objective_node_id,
    )
    leaf_tag = CrankshaftUIShell._objective_tree_visual_skeleton_tag_for_node(
        shell,
        leaf.objective_node_id,
    )

    assert shell.objective_tree_visual_skeleton_node_tag_map[
        workstream_tag
    ] == workstream.objective_node_id
    assert shell.objective_tree_visual_skeleton_node_tag_map[
        child_tag
    ] == child.objective_node_id
    assert shell.objective_tree_visual_skeleton_node_tag_map[
        leaf_tag
    ] == leaf.objective_node_id

    for tag_name in [workstream_tag, child_tag, leaf_tag]:
        assert any(
            bound_tag == tag_name and sequence == "<Button-1>"
            for bound_tag, sequence, callback in fake_text.tag_bind_calls
        )
        assert any(
            bound_tag == tag_name and sequence == "<Enter>"
            for bound_tag, sequence, callback in fake_text.tag_bind_calls
        )
        assert any(
            bound_tag == tag_name and sequence == "<Leave>"
            for bound_tag, sequence, callback in fake_text.tag_bind_calls
        )

    assert "normal" in fake_text.state_log
    assert "disabled" in fake_text.state_log

    print("PASS: refresh_visual_skeleton_surface_creates_clickable_tags_for_visible_nodes")
    print()


def test_visual_skeleton_click_handler_selects_node_and_refreshes_path_without_tree_mutation() -> None:
    tree, root, workstream, child, leaf = build_visual_map_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    fake_text = FakeTaggedTextWidget()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=workstream.objective_node_id,
        visual_text=fake_text,
    )

    CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface(shell)

    selected = CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click(
        shell,
        child.objective_node_id,
    )

    assert selected is True
    assert shell.selected_objective_node_id == child.objective_node_id
    assert "Selected ObjectiveTree node" in shell.objective_tree_selection_message
    assert "Clickable Child Objective" in shell.objective_tree_selection_message
    assert shell.inspector_refresh_count >= 1
    assert shell.drawer_lines
    assert "Clickable Child Objective" in shell.status_var.value

    refreshed_model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=shell.selected_objective_node_id,
    )

    assert refreshed_model.selected_node_id == child.objective_node_id
    assert refreshed_model.selected_label == "Clickable Child Objective"

    assert tree.to_dict() == tree_before

    print("PASS: visual_skeleton_click_handler_selects_node_and_refreshes_path_without_tree_mutation")
    print()


def test_visual_skeleton_tag_callback_invokes_selection_handler() -> None:
    tree, root, workstream, child, leaf = build_visual_map_tree()
    fake_text = FakeTaggedTextWidget()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=workstream.objective_node_id,
        visual_text=fake_text,
    )

    CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface(shell)

    child_tag = CrankshaftUIShell._objective_tree_visual_skeleton_tag_for_node(
        shell,
        child.objective_node_id,
    )

    click_callbacks = [
        callback
        for tag_name, sequence, callback in fake_text.tag_bind_calls
        if tag_name == child_tag and sequence == "<Button-1>"
    ]

    assert click_callbacks

    result = click_callbacks[0](SimpleNamespace())

    assert result == "break"
    assert shell.selected_objective_node_id == child.objective_node_id

    print("PASS: visual_skeleton_tag_callback_invokes_selection_handler")
    print()


def test_v5_4_4_preserves_selection_only_boundary() -> None:
    methods = [
        CrankshaftUIShell._objective_tree_visual_skeleton_tag_for_node,
        CrankshaftUIShell._bind_objective_tree_visual_skeleton_selection_tags,
        CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click,
        CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface,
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

    tree, root, workstream, child, leaf = build_visual_map_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
        visual_text=FakeTaggedTextWidget(),
    )

    CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click(
        shell,
        leaf.objective_node_id,
    )

    assert tree.to_dict() == tree_before

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: v5_4_4_preserves_selection_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.4.4 CLICK-TO-SELECT VISUAL MAP TESTS")
    print("=" * 80)
    print()

    test_visual_skeleton_click_methods_exist_and_are_selection_only()
    test_refresh_visual_skeleton_surface_creates_clickable_tags_for_visible_nodes()
    test_visual_skeleton_click_handler_selects_node_and_refreshes_path_without_tree_mutation()
    test_visual_skeleton_tag_callback_invokes_selection_handler()
    test_v5_4_4_preserves_selection_only_boundary()

    print("=" * 80)
    print("ALL V5.4.4 CLICK-TO-SELECT VISUAL MAP TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()