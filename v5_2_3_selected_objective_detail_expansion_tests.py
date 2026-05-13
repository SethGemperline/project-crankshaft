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
# PROJECT CRANKSHAFT V5.2.3
# SELECTED OBJECTIVE DETAIL EXPANSION TESTS
# ============================================================
#
# Purpose:
# - Prove selected objective detail receives more readable main-screen space.
# - Prove the formatter presents at-a-glance selected node status.
# - Prove operator-facing next actions are visible.
# - Prove the full inspector remains available for diagnostics.
#
# Boundary:
# - No real tkinter window creation in tests.
# - Display/layout only.
# - No ObjectiveTree mutation.
# - No ParentOrchestration creation by UI helper.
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
        role_source="v5_2_3_test",
        explicit_override=True,
    )

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=child,
        role=OBJECTIVE_ROLE_WORKSTREAM,
        role_source="v5_2_3_test",
        explicit_override=True,
    )

    return tree, root, child, leaf


def build_parent_with_linked_assignment(child_node_id: str):
    parent = create_parent_orchestration_unit(
        label="Tiny Museum Parent Unit",
        parent_objective_ref="objective_tiny_museum",
        notes="V5.2.3 test parent unit.",
    )

    assignment = add_child_work_assignment(
        parent,
        label="Visitor Flow Planning",
        objective_ref="objective_visitor_flow",
        runtime_target_ref="triad_001",
        instructions="Plan visitor flow.",
        scope_notes="V5.2.3 linked assignment test.",
        status=CHILD_ASSIGNMENT_STATUS_READY,
        metadata={
            "linked_objective_node_id": child_node_id,
        },
    )

    assignment.runtime_task_ref = "runtime_task_v5_2_3"
    assignment.result_summary_ref = "child_result_summary_v5_2_3"
    assignment.accepted_output_artifact_path = (
        "runtime_task_outputs/v5_2_3_visitor_flow.md"
    )

    return parent, assignment


def make_shell_stub(
    *,
    tree=None,
    selected_objective_node_id=None,
    parent_orchestration_unit=None,
):
    return SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message=(
            "No ObjectiveTree node selected. Inspector will use the root node."
        ),
        parent_orchestration_unit=parent_orchestration_unit,
        objective_tree_selected_detail_text=None,
    )


def test_right_panel_expands_selected_objective_detail_area() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "Selected Objective Detail" in source
    assert "Primary Verification Panel" in source
    assert "objective_tree_selected_detail_text" in source
    assert "height=30" in source
    assert "Open Full Inspector" in source

    # V5.2.9 moves right-side surfaces into tabs instead of stacking them.
    assert "ttk.Notebook" in source
    assert "objective_tree_right_notebook" in source
    assert 'text="Selected Detail"' in source
    assert 'text="Workflow"' in source
    assert 'text="Diagnostics"' in source

    assert "Diagnostics / Raw Views Access" in source
    assert "Artifact / Output Summary" in source
    assert "Compact Metadata / Inspector Summary" in source
    assert "objective_tree_workflow_state_text" in source

    print("PASS: right_panel_expands_selected_objective_detail_area")
    print()

def test_expanded_selected_detail_shows_at_a_glance_summary_and_next_actions() -> None:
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

    assert "SELECTED OBJECTIVE DETAIL" in text
    assert "V5.2.3 expanded main-screen verification panel." in text
    assert "AT-A-GLANCE" in text
    assert "Selected: Visitor Flow Planning" in text
    assert "Role: workstream — Workstream / Child Objective" in text
    assert "Status: proposed" in text
    assert "Depth: 1" in text
    assert "Structural Level: Workstream" in text
    assert "Position: Parent workstream with child objectives" in text
    assert "Operator Role Hint: Parent workstream with child objectives" in text
    assert "Children: 1" in text
    assert "Linked Assignments: 1" in text

    assert "NEXT AVAILABLE ACTIONS" in text
    assert "Select a child node to inspect or continue decomposition." in text
    assert "Review linked child assignment status before runtime work." in text

    assert "LINEAGE" in text
    assert "Tiny Mobile Museum Exhibit -> Visitor Flow Planning" in text
    assert "CHILDREN" in text
    assert "Arrival and Entry Flow" in text

    assert "LINKAGE SUMMARY" in text
    assert assignment.assignment_id in text
    assert "runtime_task_v5_2_3" in text
    assert "child_result_summary_v5_2_3" in text
    assert "runtime_task_outputs/v5_2_3_visitor_flow.md" in text

    assert "FUTURE JUDGMENT READINESS" in text
    assert "Judgment Control: none" in text
    assert "METADATA HEALTH" in text
    assert "Use Open Full Inspector for raw diagnostic output." in text

    assert tree.to_dict() == tree_before
    assert parent.to_dict() == parent_before

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: expanded_selected_detail_shows_at_a_glance_summary_and_next_actions")
    print()


def test_expanded_selected_detail_handles_leaf_node_next_actions() -> None:
    tree, root, child, leaf = build_sample_tree()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=leaf.objective_node_id,
        parent_orchestration_unit=None,
    )

    text = CrankshaftUIShell._format_selected_objective_detail_panel(shell)

    assert "Selected: Arrival and Entry Flow" in text
    assert "Structural Level:" in text
    assert "Position:" in text
    assert "Operator Role Hint:" in text
    assert "Children: 0" in text
    assert "Children: 0" in text
    assert "Propose Subchildren if this objective needs decomposition." in text
    assert "Form and link parent assignments when ready." in text
    assert "No accepted artifact is linked yet." in text

    print("PASS: expanded_selected_detail_handles_leaf_node_next_actions")
    print()


def test_refresh_selected_objective_detail_panel_still_updates_widget() -> None:
    tree, root, child, leaf = build_sample_tree()
    fake_text = FakeTextWidget()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=leaf.objective_node_id,
        parent_orchestration_unit=None,
    )
    shell.objective_tree_selected_detail_text = fake_text

    CrankshaftUIShell._refresh_selected_objective_detail_panel(shell)

    assert "SELECTED OBJECTIVE DETAIL" in fake_text.content
    assert "Arrival and Entry Flow" in fake_text.content
    assert "AT-A-GLANCE" in fake_text.content
    assert fake_text.state_log == ["normal", "disabled"]

    print("PASS: refresh_selected_objective_detail_panel_still_updates_widget")
    print()


def test_v5_2_3_preserves_display_only_no_runtime_or_tree_mutation_boundary() -> None:
    methods = [
        CrankshaftUIShell._build_right_panels,
        CrankshaftUIShell._format_selected_objective_detail_panel,
        CrankshaftUIShell._refresh_selected_objective_detail_panel,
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
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, (
            f"V5.2.3 selected detail expansion should not call backend/runtime logic: {forbidden}"
        )

    print("PASS: v5_2_3_preserves_display_only_no_runtime_or_tree_mutation_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.2.3 SELECTED OBJECTIVE DETAIL EXPANSION TESTS")
    print("=" * 80)
    print()

    test_right_panel_expands_selected_objective_detail_area()
    test_expanded_selected_detail_shows_at_a_glance_summary_and_next_actions()
    test_expanded_selected_detail_handles_leaf_node_next_actions()
    test_refresh_selected_objective_detail_panel_still_updates_widget()
    test_v5_2_3_preserves_display_only_no_runtime_or_tree_mutation_boundary()

    print("=" * 80)
    print("ALL V5.2.3 SELECTED OBJECTIVE DETAIL EXPANSION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()