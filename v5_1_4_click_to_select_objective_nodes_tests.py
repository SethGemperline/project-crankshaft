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

from objective_tree_roles import (
    OBJECTIVE_ROLE_ROOT,
    OBJECTIVE_ROLE_WORKSTREAM,
    build_and_attach_objective_tree_role_metadata_contract,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.1.4
# CLICK-TO-SELECT OBJECTIVE NODES TESTS
# ============================================================
#
# Purpose:
# - Prove ObjectiveTree nodes can be selected from the main view.
# - Prove selection updates selected_objective_node_id through the existing
#   V4.13.2 bridge.
# - Prove clickable text tags are created for rendered ObjectiveTree nodes.
# - Prove this fixes raw-ID paste selection pain without adding tree editing.
#
# Boundary:
# - No real tkinter window creation in tests.
# - Selection only.
# - No drag/drop.
# - No reparenting.
# - No ObjectiveTree structural mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No map redraw.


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

    def configure(self, **kwargs):
        if "state" in kwargs:
            self.state_log.append(kwargs["state"])
        if "cursor" in kwargs:
            self.cursor_log.append(kwargs["cursor"])

    def delete(self, start, end):
        self.content = ""

    def insert(self, index, text):
        self.content = text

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


def build_sample_tree():
    tree = make_objective_tree(label="Tiny Mobile Museum Exhibit")

    root = tree.add_root_node(
        label="Tiny Mobile Museum Exhibit",
        objective_field_ref="field_root_snack_museum",
        description="Create a tiny mobile exhibit about extinct snack foods.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    child = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Visitor Flow Planning",
        objective_field_ref="field_child_visitor_flow",
        description="Plan how visitors move through the exhibit.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    leaf = tree.add_child_node(
        parent_objective_node_id=child.objective_node_id,
        label="Arrival and Entry Flow",
        objective_field_ref="field_leaf_arrival_flow",
        description="Plan arrival and orientation flow.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=root,
        role=OBJECTIVE_ROLE_ROOT,
        role_source="v5_1_4_test",
        explicit_override=True,
    )

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=child,
        role=OBJECTIVE_ROLE_WORKSTREAM,
        role_source="v5_1_4_test",
        explicit_override=True,
    )

    return tree, root, child, leaf


def make_shell_stub(*, tree=None, selected_objective_node_id=None):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message=(
            "No ObjectiveTree node selected. Inspector will use the root node."
        ),
        parent_orchestration_unit=None,
        objective_tree_main_view_text=None,
        objective_tree_main_view_node_tag_map={},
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


def test_v5_1_4_click_selection_methods_exist_and_bind_mouse_clicks() -> None:
    assert hasattr(CrankshaftUIShell, "_objective_tree_main_view_tag_for_node")
    assert hasattr(CrankshaftUIShell, "_handle_objective_tree_main_view_node_click")
    assert hasattr(CrankshaftUIShell, "_bind_objective_tree_main_view_selection_tags")

    refresh_source = inspect.getsource(
        CrankshaftUIShell._refresh_objective_tree_main_view
    )
    bind_source = inspect.getsource(
        CrankshaftUIShell._bind_objective_tree_main_view_selection_tags
    )
    handler_source = inspect.getsource(
        CrankshaftUIShell._handle_objective_tree_main_view_node_click
    )

    assert "_bind_objective_tree_main_view_selection_tags" in refresh_source
    assert "tag_bind" in bind_source
    assert '"<Button-1>"' in bind_source
    assert "_handle_objective_tree_main_view_node_click" in bind_source
    assert "set_selected_objective_node_id" in handler_source

    print("PASS: v5_1_4_click_selection_methods_exist_and_bind_mouse_clicks")
    print()


def test_refresh_main_view_creates_clickable_tags_for_objective_nodes() -> None:
    tree = make_objective_tree(label="V5.1.4 Test Tree")

    root = tree.add_root_node(
        label="Root Objective",
        objective_field_ref="field_root",
        description="Root objective.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    child = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Child Objective",
        objective_field_ref="field_child",
        description="Child objective.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    fake_text = FakeTaggedTextWidget()

    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=child.objective_node_id,
        objective_tree_selection_message="Selected child objective.",
        objective_tree_main_view_text=fake_text,
        objective_tree_main_view_node_tag_map={},
        objective_tree_main_view_scroll_target_node_id=None,
        parent_orchestration_unit=None,
        latest_selected_node_decomposition_result=None,
        latest_selected_node_decomposition_message=(
            "No selected-node sub-decomposition proposal has been generated yet."
        ),
        latest_decomposition_parent_approval_result=None,
        latest_objective_tree_linkage_result=None,
    )

    CrankshaftUIShell._refresh_objective_tree_main_view(shell)

    assert "PROJECT CRANKSHAFT — OBJECTIVETREE MAIN VIEW" in fake_text.content
    assert "Root Objective" in fake_text.content
    assert "Child Objective" in fake_text.content

    # V5.3.5 keeps IDs available as compact secondary debug text.
    root_compact_id = CrankshaftUIShell._objective_tree_readable_node_id(shell, root)
    child_compact_id = CrankshaftUIShell._objective_tree_readable_node_id(shell, child)

    assert f"id={root_compact_id}" in fake_text.content
    assert f"id={child_compact_id}" in fake_text.content

    # Clickable tag map should still map tag_name -> full objective_node_id.
    root_tag = CrankshaftUIShell._objective_tree_main_view_tag_for_node(shell, root)
    child_tag = CrankshaftUIShell._objective_tree_main_view_tag_for_node(shell, child)

    assert shell.objective_tree_main_view_node_tag_map[root_tag] == root.objective_node_id
    assert shell.objective_tree_main_view_node_tag_map[child_tag] == child.objective_node_id

    # FakeTaggedTextWidget stores tag_bind calls as tuples:
    # (tag_name, sequence, callback)
    assert any(
        tag_name == root_tag and sequence == "<Button-1>"
        for tag_name, sequence, callback in fake_text.tag_bind_calls
    )
    assert any(
        tag_name == child_tag and sequence == "<Button-1>"
        for tag_name, sequence, callback in fake_text.tag_bind_calls
    )

    assert any(
        tag_name == root_tag and sequence == "<Enter>"
        for tag_name, sequence, callback in fake_text.tag_bind_calls
    )
    assert any(
        tag_name == child_tag and sequence == "<Enter>"
        for tag_name, sequence, callback in fake_text.tag_bind_calls
    )

    assert any(
        tag_name == root_tag and sequence == "<Leave>"
        for tag_name, sequence, callback in fake_text.tag_bind_calls
    )
    assert any(
        tag_name == child_tag and sequence == "<Leave>"
        for tag_name, sequence, callback in fake_text.tag_bind_calls
    )

    print("PASS: refresh_main_view_creates_clickable_tags_for_objective_nodes")
    print()


def test_main_view_click_handler_selects_node_without_mutating_tree() -> None:
    tree, root, child, leaf = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    fake_text = FakeTaggedTextWidget()
    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=None,
    )
    shell.objective_tree_main_view_text = fake_text

    selected = CrankshaftUIShell._handle_objective_tree_main_view_node_click(
        shell,
        child.objective_node_id,
    )

    assert selected is True
    assert shell.selected_objective_node_id == child.objective_node_id
    assert "Selected ObjectiveTree node" in shell.objective_tree_selection_message
    assert "Visitor Flow Planning" in shell.objective_tree_selection_message
    assert shell.inspector_refresh_count >= 1
    assert shell.drawer_lines
    assert "Visitor Flow Planning" in shell.status_var.value

    assert tree.to_dict() == tree_before

    target_node_id = CrankshaftUIShell._get_objective_tree_inspector_target_node_id(
        shell,
        tree,
    )

    assert target_node_id == child.objective_node_id

    print("PASS: main_view_click_handler_selects_node_without_mutating_tree")
    print()


def test_main_view_click_handler_rejects_missing_node_safely() -> None:
    tree, root, child, leaf = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=child.objective_node_id,
    )

    selected = CrankshaftUIShell._handle_objective_tree_main_view_node_click(
        shell,
        "missing_objective_node",
    )

    assert selected is False
    assert shell.selected_objective_node_id == child.objective_node_id
    assert "ObjectiveTree node not found" in shell.objective_tree_selection_message
    assert tree.to_dict() == tree_before

    print("PASS: main_view_click_handler_rejects_missing_node_safely")
    print()


def test_v5_1_4_preserves_selection_only_no_tree_editing_runtime_boundary() -> None:
    methods = [
        CrankshaftUIShell._objective_tree_main_view_tag_for_node,
        CrankshaftUIShell._handle_objective_tree_main_view_node_click,
        CrankshaftUIShell._bind_objective_tree_main_view_selection_tags,
        CrankshaftUIShell._refresh_objective_tree_main_view,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
        "create_parent_orchestration_unit",
        "add_child_work_assignment",
        "approve_decomposition_proposal_into_parent_assignments",
        "create_runtime_task",
        "execute_runtime_task_with_microcycle",
        "build_runtime_topology_from_cycle",
        "assign_triad_to_objective_node",
        ".add_child_node(",
        ".add_root_node(",
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
        "preview_current_decomposition_proposal_as_objective_tree(",
        "apply_latest_objective_tree_preview(",
        "approve_current_decomposition_proposal_into_parent_assignments(",
        "link_objective_tree_to_parent_assignments(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, (
            f"V5.1.4 click selection should not call or mutate via {forbidden}"
        )

    tree, root, child, leaf = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=None,
    )

    CrankshaftUIShell._handle_objective_tree_main_view_node_click(
        shell,
        leaf.objective_node_id,
    )

    assert tree.to_dict() == tree_before

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: v5_1_4_preserves_selection_only_no_tree_editing_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.1.4 CLICK-TO-SELECT OBJECTIVE NODES TESTS")
    print("=" * 80)
    print()

    test_v5_1_4_click_selection_methods_exist_and_bind_mouse_clicks()
    test_refresh_main_view_creates_clickable_tags_for_objective_nodes()
    test_main_view_click_handler_selects_node_without_mutating_tree()
    test_main_view_click_handler_rejects_missing_node_safely()
    test_v5_1_4_preserves_selection_only_no_tree_editing_runtime_boundary()

    print("=" * 80)
    print("ALL V5.1.4 CLICK-TO-SELECT OBJECTIVE NODES TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()