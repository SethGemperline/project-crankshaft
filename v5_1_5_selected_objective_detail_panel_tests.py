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

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_READY,
    add_child_work_assignment,
    create_parent_orchestration_unit,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.1.5
# SELECTED OBJECTIVE DETAIL PANEL TESTS
# ============================================================
#
# Purpose:
# - Prove selected ObjectiveTree detail is visible in the main UI/right panel.
# - Prove selected detail includes role, status, depth, parent, children,
#   lineage, linked assignments, artifact refs, future Judgment refs, and
#   metadata health.
# - Prove selected-node changes refresh the main detail panel.
# - Prove the full ObjectiveTree Inspector remains available as a diagnostic.
#
# Boundary:
# - No real tkinter window creation in tests.
# - Display/read-only only.
# - No ObjectiveTree structural mutation.
# - No ParentOrchestrationUnit creation by UI helper.
# - No ChildWorkAssignment creation by UI helper.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No map redraw.


class FakeTextWidget:
    def __init__(self):
        self.content = ""
        self.state_log = []

    def configure(self, **kwargs):
        if "state" in kwargs:
            self.state_log.append(kwargs["state"])

    def delete(self, start, end):
        self.content = ""

    def insert(self, index, text):
        self.content = text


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
        role_source="v5_1_5_test",
        explicit_override=True,
    )

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=child,
        role=OBJECTIVE_ROLE_WORKSTREAM,
        role_source="v5_1_5_test",
        explicit_override=True,
    )

    return tree, root, child, leaf


def build_parent_with_linked_assignment(child_node_id: str):
    parent = create_parent_orchestration_unit(
        label="Tiny Museum Parent Unit",
        parent_objective_ref="objective_tiny_museum",
        notes="V5.1.5 test parent unit.",
    )

    assignment = add_child_work_assignment(
        parent,
        label="Visitor Flow Planning",
        objective_ref="objective_visitor_flow",
        runtime_target_ref="triad_001",
        instructions="Plan visitor flow.",
        scope_notes="V5.1.5 linked assignment test.",
        status=CHILD_ASSIGNMENT_STATUS_READY,
        metadata={
            "linked_objective_node_id": child_node_id,
        },
    )

    assignment.runtime_task_ref = "runtime_task_v5_1_5"
    assignment.result_summary_ref = "child_result_summary_v5_1_5"
    assignment.accepted_output_artifact_path = (
        "runtime_task_outputs/v5_1_5_visitor_flow.md"
    )

    return parent, assignment


def make_shell_stub(
    *,
    tree=None,
    selected_objective_node_id=None,
    parent_orchestration_unit=None,
):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message=(
            "No ObjectiveTree node selected. Inspector will use the root node."
        ),
        parent_orchestration_unit=parent_orchestration_unit,
        objective_tree_main_view_text=None,
        objective_tree_selected_detail_text=None,
        inspector_refresh_count=0,
    )

    def _refresh_objective_tree_inspector_window():
        shell.inspector_refresh_count += 1

    shell._refresh_objective_tree_inspector_window = (
        _refresh_objective_tree_inspector_window
    )

    return shell


def test_right_panel_builds_selected_objective_detail_panel() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "Selected Objective Detail" in source
    assert "objective_tree_selected_detail_text" in source
    assert "Open Full Inspector" in source
    assert "Propose Subchildren" in source

    # V5.2.3 intentionally expanded/renamed these panels.
    assert "Artifact" in source
    assert "Inspector" in source
    assert "Main Workflow Actions" in source

    print("PASS: right_panel_builds_selected_objective_detail_panel")
    print()


def test_selected_objective_detail_formatter_shows_node_role_lineage_links_and_artifacts() -> None:
    tree, root, child, leaf = build_sample_tree()
    parent, assignment = build_parent_with_linked_assignment(child.objective_node_id)

    tree_before = copy.deepcopy(tree.to_dict())
    parent_before = copy.deepcopy(parent.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=child.objective_node_id,
        parent_orchestration_unit=parent,
    )

    text = CrankshaftUIShell._format_selected_objective_detail_panel(shell)

    # V5.2.3 expanded this panel, so this older V5.1.5 test now checks the
    # stable selected-detail contract rather than the old exact V5.1.5 header.
    assert "SELECTED OBJECTIVE DETAIL" in text
    assert "Visitor Flow Planning" in text
    assert child.objective_node_id in text
    assert "Role: workstream" in text
    assert "Status: proposed" in text
    assert "Depth: 1" in text
    assert "Parent: Tiny Mobile Museum Exhibit" in text

    assert "LINEAGE" in text
    assert "Tiny Mobile Museum Exhibit -> Visitor Flow Planning" in text

    assert "CHILDREN" in text
    assert "Arrival and Entry Flow" in text

    assert "LINKAGE" in text
    assert "LINKED ASSIGNMENTS" in text
    assert assignment.assignment_id in text
    assert "runtime_task_v5_1_5" in text
    assert "child_result_summary_v5_1_5" in text
    assert "runtime_task_outputs/v5_1_5_visitor_flow.md" in text

    assert "FUTURE JUDGMENT READINESS" in text
    assert "Judgment Control: none" in text
    assert "METADATA HEALTH" in text

    assert tree.to_dict() == tree_before
    assert parent.to_dict() == parent_before

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: selected_objective_detail_formatter_shows_node_role_lineage_links_and_artifacts")
    print()


def test_selected_objective_detail_formatter_handles_empty_state() -> None:
    shell = make_shell_stub(tree=None)

    text = CrankshaftUIShell._format_selected_objective_detail_panel(shell)

    assert "NO OBJECTIVETREE STATE" in text
    assert "No ObjectiveTree state is currently available." in text
    assert "No ObjectiveTree state is currently available." in text

    print("PASS: selected_objective_detail_formatter_handles_empty_state")
    print()


def test_refresh_selected_objective_detail_panel_updates_fake_text_widget() -> None:
    tree, root, child, leaf = build_sample_tree()
    parent, assignment = build_parent_with_linked_assignment(child.objective_node_id)
    fake_text = FakeTextWidget()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=child.objective_node_id,
        parent_orchestration_unit=parent,
    )
    shell.objective_tree_selected_detail_text = fake_text

    CrankshaftUIShell._refresh_selected_objective_detail_panel(shell)

    assert "SELECTED OBJECTIVE DETAIL" in fake_text.content
    assert "Visitor Flow Planning" in fake_text.content
    assert "runtime_task_outputs/v5_1_5_visitor_flow.md" in fake_text.content
    assert fake_text.state_log == ["normal", "disabled"]

    print("PASS: refresh_selected_objective_detail_panel_updates_fake_text_widget")
    print()


def test_selection_change_refreshes_selected_detail_panel() -> None:
    tree, root, child, leaf = build_sample_tree()
    fake_text = FakeTextWidget()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=None,
        parent_orchestration_unit=None,
    )
    shell.objective_tree_selected_detail_text = fake_text

    selected = CrankshaftUIShell.set_selected_objective_node_id(
        shell,
        leaf.objective_node_id,
    )

    assert selected is True
    assert shell.selected_objective_node_id == leaf.objective_node_id
    assert "Arrival and Entry Flow" in fake_text.content
    assert leaf.objective_node_id in fake_text.content
    assert shell.inspector_refresh_count >= 1

    print("PASS: selection_change_refreshes_selected_detail_panel")
    print()


def test_v5_1_5_selected_detail_panel_preserves_read_only_runtime_boundary() -> None:
    methods = [
        CrankshaftUIShell._format_selected_objective_detail_panel,
        CrankshaftUIShell._refresh_selected_objective_detail_panel,
        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel,
        CrankshaftUIShell._build_right_panels,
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
        "apply_current_objective_tree_preview_to_objective_tree(",
        "link_current_objective_tree_to_parent_assignments(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, (
            f"V5.1.5 selected detail panel should not call or mutate via {forbidden}"
        )

    tree, root, child, leaf = build_sample_tree()
    parent, assignment = build_parent_with_linked_assignment(child.objective_node_id)

    tree_before = copy.deepcopy(tree.to_dict())
    parent_before = copy.deepcopy(parent.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=child.objective_node_id,
        parent_orchestration_unit=parent,
    )

    CrankshaftUIShell._format_selected_objective_detail_panel(shell)

    assert tree.to_dict() == tree_before
    assert parent.to_dict() == parent_before

    print("PASS: v5_1_5_selected_detail_panel_preserves_read_only_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.1.5 SELECTED OBJECTIVE DETAIL PANEL TESTS")
    print("=" * 80)
    print()

    test_right_panel_builds_selected_objective_detail_panel()
    test_selected_objective_detail_formatter_shows_node_role_lineage_links_and_artifacts()
    test_selected_objective_detail_formatter_handles_empty_state()
    test_refresh_selected_objective_detail_panel_updates_fake_text_widget()
    test_selection_change_refreshes_selected_detail_panel()
    test_v5_1_5_selected_detail_panel_preserves_read_only_runtime_boundary()

    print("=" * 80)
    print("ALL V5.1.5 SELECTED OBJECTIVE DETAIL PANEL TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()