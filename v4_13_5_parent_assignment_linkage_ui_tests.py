from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    make_objective_tree,
    validate_objective_tree,
)

from objective_decomposer import (
    build_objective_decomposition_proposal,
)

from decomposition_parent_bridge import (
    approve_decomposition_proposal_into_parent_assignments,
)

from objective_tree_metadata import (
    OBJECTIVE_TREE_METADATA_KEY,
    validate_objective_tree_node_metadata_contract,
)

from objective_tree_orchestration_linkage import (
    OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY,
)

from parent_dependency import (
    build_parent_dependency_plan,
)

from parent_orchestration import (
    validate_parent_orchestration_unit,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.13.5
# PARENT ASSIGNMENT LINKAGE UI TESTS
# ============================================================
#
# Purpose:
# - Prove Decomposition Proposal Review exposes a linkage action.
# - Prove the UI action links existing ObjectiveTree nodes to existing
#   ParentOrchestrationUnit / ChildWorkAssignments.
# - Prove linkage metadata appears on parent unit, child assignments, and
#   ObjectiveTree nodes.
# - Prove missing prerequisites fail safely without mutation.
#
# Boundary:
# - No real tkinter window creation in tests.
# - No ObjectiveTree node creation inside linkage.
# - No ParentOrchestrationUnit creation inside linkage.
# - No ChildWorkAssignment creation inside linkage.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No map redraw.


def build_sample_tree():
    tree = make_objective_tree(label="Tiny Mobile Museum Exhibit")

    root = tree.add_root_node(
        label="Tiny Mobile Museum Exhibit",
        objective_field_ref="field_root_snack_museum",
        description="Create a tiny mobile exhibit about extinct snack foods.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    return tree, root


def build_sample_edited_proposal():
    proposal = build_objective_decomposition_proposal(
        objective_label="Tiny Mobile Museum Exhibit",
        objective_description="Create a tiny mobile exhibit about extinct snack foods.",
        artifact_target="Tiny museum exhibit concept package",
        constraints="Small, mobile, low-cost, educational, and funny.",
        notes="V4.13.5 parent-assignment linkage UI test.",
    )

    first_child = proposal.proposed_children[0]
    second_child = proposal.proposed_children[1]

    first_child.label = "Edited Exhibit Goals"
    first_child.description = "Edited description for exhibit goals."
    first_child.instructions = "Edited instructions for exhibit goals."
    first_child.suggested_artifact_target = "Edited exhibit goals artifact"
    first_child.scope_notes = "Edited scope note for exhibit goals."
    first_child.context_policy_notes = "Edited context note for exhibit goals."
    first_child.suggested_dependency_refs = []

    second_child.label = "Edited Visitor Flow"
    second_child.description = "Edited description for visitor flow."
    second_child.instructions = "Edited instructions for visitor flow."
    second_child.suggested_artifact_target = "Edited visitor flow artifact"
    second_child.scope_notes = "Edited scope note for visitor flow."
    second_child.context_policy_notes = "Edited context note for visitor flow."
    second_child.suggested_dependency_refs = [first_child.proposed_child_id]

    if len(proposal.dependency_plan.records) > 1:
        proposal.dependency_plan.records[1].depends_on_child_refs = [
            first_child.proposed_child_id
        ]

    proposal.proposal_status = "draft"

    return proposal


def make_shell_stub(
    *,
    tree=None,
    proposal=None,
    selected_objective_node_id=None,
):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message=(
            "No ObjectiveTree node selected. Inspector will use the root node."
        ),
        latest_decomposition_proposal=proposal,
        latest_decomposition_proposal_validation=None,
        latest_decomposition_parent_approval_result=None,
        latest_objective_tree_preview=None,
        latest_objective_tree_preview_message="No ObjectiveTree preview built yet.",
        latest_objective_tree_application_result=None,
        latest_objective_tree_application_message=(
            "No ObjectiveTree preview application has been performed yet."
        ),
        latest_objective_tree_linkage_result=None,
        latest_objective_tree_linkage_message=(
            "No ObjectiveTree / ParentOrchestration linkage has been performed yet."
        ),
        parent_orchestration_unit=None,
        runtime_tasks=[],
        active_runtime_task=None,
        drawer_lines=[],
        refresh_count=0,
        inspector_refresh_count=0,
        hierarchy_refresh_count=0,
        parent_refresh_count=0,
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    def refresh_decomposition_proposal_window():
        shell.refresh_count += 1

    def _refresh_objective_tree_inspector_window():
        shell.inspector_refresh_count += 1

    def _refresh_objective_hierarchy_window():
        shell.hierarchy_refresh_count += 1

    def _refresh_parent_orchestration_window():
        shell.parent_refresh_count += 1

    shell._append_drawer_line = _append_drawer_line
    shell.refresh_decomposition_proposal_window = refresh_decomposition_proposal_window
    shell._refresh_objective_tree_inspector_window = (
        _refresh_objective_tree_inspector_window
    )
    shell._refresh_objective_hierarchy_window = _refresh_objective_hierarchy_window
    shell._refresh_parent_orchestration_window = _refresh_parent_orchestration_window

    return shell


def build_shell_with_applied_tree_and_parent_assignments():
    tree, root = build_sample_tree()
    proposal = build_sample_edited_proposal()

    shell = make_shell_stub(
        tree=tree,
        proposal=proposal,
        selected_objective_node_id=None,
    )

    CrankshaftUIShell.preview_current_decomposition_proposal_as_objective_tree(
        shell
    )

    assert shell.latest_objective_tree_preview is not None

    CrankshaftUIShell.apply_current_objective_tree_preview_to_objective_tree(
        shell,
        operator_approval_ref="operator_approval_v4_13_5_tree_apply",
    )

    assert shell.latest_objective_tree_application_result is not None

    parent_approval_result = approve_decomposition_proposal_into_parent_assignments(
        proposal=proposal,
        runtime_target_ref="triad_001",
        operator_note="V4.13.5 test parent assignments.",
    )

    assert parent_approval_result.parent_unit is not None

    shell.latest_decomposition_parent_approval_result = parent_approval_result
    shell.parent_orchestration_unit = parent_approval_result.parent_unit

    return shell, tree, root, proposal, parent_approval_result.parent_unit


def test_proposal_review_window_exposes_linkage_button() -> None:
    source = inspect.getsource(CrankshaftUIShell.open_decomposition_proposal_window)

    assert 'text="Link ObjectiveTree to Parent Assignments"' in source

    # V5.3.2 Proposal Review role cleanup:
    # Proposal Review keeps the shortcut, but routes it through the same safe
    # wrapper used by the main Workflow tab instead of directly calling the
    # linkage method from the review window.
    assert "command=self._main_workflow_link_objective_tree_to_parent_assignments" in source
    assert "Workflow Shortcuts" in source
    assert "same handlers as main Workflow tab" in source

    assert "command=self.link_current_objective_tree_to_parent_assignments" not in source

    print("PASS: proposal_review_window_exposes_linkage_button")
    print()


def test_linkage_helper_methods_exist_and_use_v4_12_linkage_backend() -> None:
    assert hasattr(
        CrankshaftUIShell,
        "link_current_objective_tree_to_parent_assignments",
    )
    assert hasattr(
        CrankshaftUIShell,
        "_format_decomposition_objective_tree_linkage_status",
    )

    source = inspect.getsource(
        CrankshaftUIShell.link_current_objective_tree_to_parent_assignments
    )

    assert "link_parent_orchestration_to_objective_tree" in source
    assert "Does not create ObjectiveTree nodes" in source
    assert "Does not create RuntimeTasks" in source
    assert "Does not mutate RuntimeTopology" in source
    assert "Does not redraw the map" in source

    print("PASS: linkage_helper_methods_exist_and_use_v4_12_linkage_backend")
    print()


def test_linkage_action_connects_existing_tree_nodes_to_parent_assignments() -> None:
    shell, tree, root, proposal, parent = (
        build_shell_with_applied_tree_and_parent_assignments()
    )

    tree_before = copy.deepcopy(tree.to_dict())
    parent_before = copy.deepcopy(parent.to_dict())

    CrankshaftUIShell.link_current_objective_tree_to_parent_assignments(shell)

    assert shell.latest_objective_tree_linkage_result is not None
    assert "Linked ObjectiveTree to parent assignments" in (
        shell.latest_objective_tree_linkage_message
    )

    result = shell.latest_objective_tree_linkage_result

    assert result.linked is True
    assert result.linked_child_count == len(proposal.proposed_children)
    assert result.tree_validation_valid is True
    assert result.parent_validation_valid is True

    assert tree.to_dict() != tree_before
    assert parent.to_dict() != parent_before

    assert parent.metadata["linked_objective_tree_id"] == tree.tree_id
    assert parent.metadata["linked_objective_node_id"] == root.objective_node_id
    assert OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY in parent.metadata

    for assignment in parent.child_assignments:
        assert assignment.assignment_id in result.assignment_to_objective_node_ref_map

        linked_node_ref = result.assignment_to_objective_node_ref_map[
            assignment.assignment_id
        ]

        assert assignment.metadata["linked_objective_tree_id"] == tree.tree_id
        assert assignment.metadata["linked_objective_node_id"] == linked_node_ref
        assert OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY in assignment.metadata

        node = tree.get_node(linked_node_ref)
        metadata = node.metadata[OBJECTIVE_TREE_METADATA_KEY]

        assert metadata["linked_parent_orchestration_unit_ref"] == (
            parent.parent_unit_id
        )
        assert assignment.assignment_id in metadata["linked_child_assignment_refs"]

        metadata_validation = validate_objective_tree_node_metadata_contract(node)

        assert metadata_validation.is_valid, metadata_validation.warning_flags

    tree_validation = validate_objective_tree(tree)
    parent_validation = validate_parent_orchestration_unit(parent)

    assert tree_validation.is_valid, tree_validation.warning_flags
    assert parent_validation.is_valid, parent_validation.warning_flags

    print("PASS: linkage_action_connects_existing_tree_nodes_to_parent_assignments")
    print()


def test_linkage_status_formatting_reports_maps_and_boundary() -> None:
    shell, tree, root, proposal, parent = (
        build_shell_with_applied_tree_and_parent_assignments()
    )

    text_before = CrankshaftUIShell._format_decomposition_objective_tree_linkage_status(
        shell
    )

    assert "OBJECTIVETREE / PARENT ASSIGNMENT LINKAGE STATUS" in text_before
    assert "No ObjectiveTree / ParentOrchestration linkage result" in text_before

    CrankshaftUIShell.link_current_objective_tree_to_parent_assignments(shell)

    text_after = CrankshaftUIShell._format_decomposition_objective_tree_linkage_status(
        shell
    )

    assert "OBJECTIVETREE / PARENT ASSIGNMENT LINKAGE STATUS" in text_after
    assert "Linked ObjectiveTree to parent assignments" in text_after
    assert "OBJECTIVETREE <-> PARENT ORCHESTRATION LINKAGE RESULT" in text_after
    assert "ASSIGNMENT -> OBJECTIVE NODE MAP" in text_after
    assert "No RuntimeTopology mutation" in text_after
    assert "No RuntimeTask" in text_after

    print("PASS: linkage_status_formatting_reports_maps_and_boundary")
    print()


def test_linkage_preserves_parent_dependency_readiness() -> None:
    shell, tree, root, proposal, parent = (
        build_shell_with_applied_tree_and_parent_assignments()
    )

    dependency_before = build_parent_dependency_plan(parent)

    CrankshaftUIShell.link_current_objective_tree_to_parent_assignments(shell)

    dependency_after = build_parent_dependency_plan(parent)

    assert dependency_after.dependency_cycles == dependency_before.dependency_cycles
    assert dependency_after.ready_assignment_refs == dependency_before.ready_assignment_refs
    assert dependency_after.blocked_assignment_refs == dependency_before.blocked_assignment_refs

    dependent_assignment = next(
        assignment
        for assignment in parent.child_assignments
        if assignment.label == "Edited Visitor Flow"
    )

    dependent_link = dependent_assignment.metadata[
        OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY
    ]

    assert dependent_link["dependency_objective_node_refs"]

    print("PASS: linkage_preserves_parent_dependency_readiness")
    print()


def test_linkage_status_appears_in_proposal_detail_formatter() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._format_decomposition_proposal_window_content
    )

    assert "_format_decomposition_objective_tree_linkage_status" in source

    print("PASS: linkage_status_appears_in_proposal_detail_formatter")
    print()


def test_linkage_missing_prerequisites_fail_safely_without_mutation() -> None:
    tree, root = build_sample_tree()
    proposal = build_sample_edited_proposal()

    shell = make_shell_stub(
        tree=tree,
        proposal=proposal,
    )

    tree_before = copy.deepcopy(tree.to_dict())

    CrankshaftUIShell.link_current_objective_tree_to_parent_assignments(shell)

    assert shell.latest_objective_tree_linkage_result is None
    assert "No ObjectiveTree application result" in (
        shell.latest_objective_tree_linkage_message
    )
    assert tree.to_dict() == tree_before

    shell, tree, root, proposal, parent = (
        build_shell_with_applied_tree_and_parent_assignments()
    )

    shell.latest_decomposition_parent_approval_result = None
    parent_before = copy.deepcopy(parent.to_dict())
    tree_before = copy.deepcopy(tree.to_dict())

    CrankshaftUIShell.link_current_objective_tree_to_parent_assignments(shell)

    assert shell.latest_objective_tree_linkage_result is None
    assert "No parent-assignment approval result" in (
        shell.latest_objective_tree_linkage_message
    )
    assert parent.to_dict() == parent_before
    assert tree.to_dict() == tree_before

    print("PASS: linkage_missing_prerequisites_fail_safely_without_mutation")
    print()


def test_inspector_reports_linked_assignment_after_linkage() -> None:
    shell, tree, root, proposal, parent = (
        build_shell_with_applied_tree_and_parent_assignments()
    )

    CrankshaftUIShell.link_current_objective_tree_to_parent_assignments(shell)

    result = shell.latest_objective_tree_linkage_result

    first_node_ref = next(iter(result.objective_node_to_assignment_refs_map))
    shell.selected_objective_node_id = first_node_ref

    text = CrankshaftUIShell._format_objective_tree_inspector_window(shell)

    assert "LINKED PARENT ORCHESTRATION" in text
    assert parent.parent_unit_id in text
    assert "LINKED ASSIGNMENTS" in text
    assert first_node_ref in text

    print("PASS: inspector_reports_linked_assignment_after_linkage")
    print()


def test_v4_13_5_linkage_ui_preserves_runtime_topology_and_creation_boundaries() -> None:
    methods = [
        CrankshaftUIShell.link_current_objective_tree_to_parent_assignments,
        CrankshaftUIShell._format_decomposition_objective_tree_linkage_status,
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
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, (
            f"V4.13.5 linkage UI should not call runtime/creation boundary: {forbidden}"
        )

    print("PASS: v4_13_5_linkage_ui_preserves_runtime_topology_and_creation_boundaries")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.13.5 PARENT ASSIGNMENT LINKAGE UI TESTS")
    print("=" * 80)
    print()

    test_proposal_review_window_exposes_linkage_button()
    test_linkage_helper_methods_exist_and_use_v4_12_linkage_backend()
    test_linkage_action_connects_existing_tree_nodes_to_parent_assignments()
    test_linkage_status_formatting_reports_maps_and_boundary()
    test_linkage_preserves_parent_dependency_readiness()
    test_linkage_status_appears_in_proposal_detail_formatter()
    test_linkage_missing_prerequisites_fail_safely_without_mutation()
    test_inspector_reports_linked_assignment_after_linkage()
    test_v4_13_5_linkage_ui_preserves_runtime_topology_and_creation_boundaries()

    print("=" * 80)
    print("ALL V4.13.5 PARENT ASSIGNMENT LINKAGE UI TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()