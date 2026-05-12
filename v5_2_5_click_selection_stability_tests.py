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
# PROJECT CRANKSHAFT V5.2.5
# CLICK SELECTION STABILITY TESTS
# ============================================================
#
# Purpose:
# - Prove ObjectiveTree Main View preserves scroll position on refresh.
# - Prove click-to-select re-scrolls near the selected node after refresh.
# - Prove this fixes the V5.1.8 manual pain point where selection jumped
#   back to the top.
#
# Boundary:
# - No real tkinter window creation.
# - Selection/scroll only.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.
# - No RuntimeTask creation.
# - No execution.
# - No tree editing, drag/drop, or reparenting.


class FakeStatusVar:
    def __init__(self):
        self.value = ""

    def set(self, value):
        self.value = value


class FakeStableTextWidget:
    def __init__(self):
        self.content = ""
        self.state_log = []
        self.yview_fraction = 0.42
        self.yview_moveto_calls = []
        self.see_calls = []
        self.tag_add_calls = []
        self.tag_bind_calls = []
        self.tag_configure_calls = []

    def configure(self, **kwargs):
        if "state" in kwargs:
            self.state_log.append(kwargs["state"])

    def delete(self, start, end):
        self.content = ""

    def insert(self, index, text):
        self.content = text

    def yview(self):
        return (self.yview_fraction, min(1.0, self.yview_fraction + 0.2))

    def yview_moveto(self, fraction):
        self.yview_moveto_calls.append(fraction)
        self.yview_fraction = fraction

    def see(self, index):
        self.see_calls.append(index)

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

    parent = root

    children = []
    for index in range(8):
        child = tree.add_child_node(
            parent_objective_node_id=parent.objective_node_id,
            label=f"Child Objective {index}",
            objective_field_ref=f"field_child_{index}",
            description=f"Child objective {index}.",
            status=OBJECTIVE_NODE_STATUS_PROPOSED,
        )
        children.append(child)

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=root,
        role=OBJECTIVE_ROLE_ROOT,
        role_source="v5_2_5_test",
        explicit_override=True,
    )

    for child in children:
        build_and_attach_objective_tree_role_metadata_contract(
            tree=tree,
            node=child,
            role=OBJECTIVE_ROLE_WORKSTREAM,
            role_source="v5_2_5_test",
            explicit_override=True,
        )

    return tree, root, children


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
        objective_tree_main_view_scroll_target_node_id=None,
        objective_tree_selected_detail_text=None,
        objective_tree_workflow_state_text=None,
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


def test_scroll_helper_methods_exist() -> None:
    expected = [
        "_get_objective_tree_main_view_scroll_fraction",
        "_restore_objective_tree_main_view_scroll_fraction",
        "_scroll_objective_tree_main_view_to_node",
    ]

    for name in expected:
        assert hasattr(CrankshaftUIShell, name), name

    print("PASS: scroll_helper_methods_exist")
    print()


def test_refresh_preserves_scroll_position_when_no_click_target_exists() -> None:
    tree, root, children = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    fake_text = FakeStableTextWidget()
    fake_text.yview_fraction = 0.37

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=children[5].objective_node_id,
    )
    shell.objective_tree_main_view_text = fake_text
    shell.objective_tree_main_view_scroll_target_node_id = None

    CrankshaftUIShell._refresh_objective_tree_main_view(shell)

    assert fake_text.yview_moveto_calls
    assert abs(fake_text.yview_moveto_calls[-1] - 0.37) < 0.001
    assert not fake_text.see_calls
    assert fake_text.state_log == ["normal", "disabled"]

    assert tree.to_dict() == tree_before

    print("PASS: refresh_preserves_scroll_position_when_no_click_target_exists")
    print()


def test_refresh_scrolls_near_selected_node_when_click_target_exists() -> None:
    tree, root, children = build_sample_tree()
    target = children[6]

    fake_text = FakeStableTextWidget()
    fake_text.yview_fraction = 0.12

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=target.objective_node_id,
    )
    shell.objective_tree_main_view_text = fake_text
    shell.objective_tree_main_view_scroll_target_node_id = target.objective_node_id

    CrankshaftUIShell._refresh_objective_tree_main_view(shell)

    assert fake_text.see_calls, "Expected view to scroll near selected node."
    assert shell.objective_tree_main_view_scroll_target_node_id is None
    assert target.objective_node_id in fake_text.content

    print("PASS: refresh_scrolls_near_selected_node_when_click_target_exists")
    print()


def test_click_handler_sets_scroll_target_and_selects_without_tree_mutation() -> None:
    tree, root, children = build_sample_tree()
    target = children[4]
    tree_before = copy.deepcopy(tree.to_dict())

    fake_text = FakeStableTextWidget()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=None,
    )
    shell.objective_tree_main_view_text = fake_text

    selected = CrankshaftUIShell._handle_objective_tree_main_view_node_click(
        shell,
        target.objective_node_id,
    )

    assert selected is True
    assert shell.selected_objective_node_id == target.objective_node_id
    assert target.label in shell.status_var.value
    assert shell.drawer_lines
    assert fake_text.see_calls, "Click selection should restore view near selected node."
    assert shell.objective_tree_main_view_scroll_target_node_id is None

    assert tree.to_dict() == tree_before

    tree_validation = validate_objective_tree(tree)
    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: click_handler_sets_scroll_target_and_selects_without_tree_mutation")
    print()


def test_v5_2_5_preserves_selection_scroll_only_boundary() -> None:
    methods = [
        CrankshaftUIShell._get_objective_tree_main_view_scroll_fraction,
        CrankshaftUIShell._restore_objective_tree_main_view_scroll_fraction,
        CrankshaftUIShell._scroll_objective_tree_main_view_to_node,
        CrankshaftUIShell._refresh_objective_tree_main_view,
        CrankshaftUIShell._handle_objective_tree_main_view_node_click,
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
        "reparent",
        "drag",
        "drop",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, (
            f"V5.2.5 click stability should not call backend/runtime/tree-edit logic: {forbidden}"
        )

    print("PASS: v5_2_5_preserves_selection_scroll_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.2.5 CLICK SELECTION STABILITY TESTS")
    print("=" * 80)
    print()

    test_scroll_helper_methods_exist()
    test_refresh_preserves_scroll_position_when_no_click_target_exists()
    test_refresh_scrolls_near_selected_node_when_click_target_exists()
    test_click_handler_sets_scroll_target_and_selects_without_tree_mutation()
    test_v5_2_5_preserves_selection_scroll_only_boundary()

    print("=" * 80)
    print("ALL V5.2.5 CLICK SELECTION STABILITY TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()