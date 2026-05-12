from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    make_objective_tree,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.2.10
# WORKFLOW BUTTON WIRING / STATE EVIDENCE TESTS
# ============================================================


def build_sample_tree_with_linked_child_metadata():
    tree = make_objective_tree(label="Tiny Mobile Museum Exhibit")

    root = tree.add_root_node(
        label="Tiny Mobile Museum Exhibit",
        objective_field_ref="field_root",
        description="Root objective.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    child = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="TEST CHILD — MANUAL EDIT CHECK",
        objective_field_ref="field_child",
        description="Selected child.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    child.metadata["v5_2_10_test_linkage"] = {
        "linked_child_assignment_refs": ["child_assignment_test_001"],
    }

    return tree, root, child


def make_shell_stub():
    shell = SimpleNamespace(
        calls=[],
        drawer_lines=[],
        status_var=SimpleNamespace(set=lambda value: shell.calls.append(("status", value))),
        objective_tree_state=None,
        selected_objective_node_id=None,
        objective_tree_selection_message="",
        latest_objective_tree_linkage_result=None,
        latest_selected_node_decomposition_result=None,
        latest_decomposition_proposal=None,
        latest_decomposition_proposal_validation=None,
        latest_objective_tree_preview=None,
        latest_objective_tree_preview_message="No ObjectiveTree preview built yet.",
        latest_objective_tree_application_result=None,
        latest_objective_tree_application_message=(
            "No ObjectiveTree preview application has been performed yet."
        ),
        latest_decomposition_parent_approval_result=None,
        parent_orchestration_unit=None,
        latest_objective_tree_linkage_message=(
            "No ObjectiveTree / ParentOrchestration linkage has been performed yet."
        ),
        latest_selected_node_decomposition_message=(
            "No selected-node sub-decomposition proposal has been generated yet."
        ),
        objective_tree_main_view_text=None,
        objective_tree_selected_detail_text=None,
        objective_tree_workflow_state_text=None,
        decomposition_proposal_window=None,
        decomposition_proposal_text=None,
        objective_tree_inspector_window=None,
        objective_tree_inspector_text=None,
        parent_orchestration_window=None,
        parent_orchestration_text=None,
        objective_hierarchy_window=None,
        objective_hierarchy_text=None,
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    shell._append_drawer_line = _append_drawer_line

    return shell


def test_workflow_wrapper_supports_multiple_candidate_action_names() -> None:
    shell = make_shell_stub()

    def actual_action():
        shell.calls.append("actual_action")

    shell.actual_action = actual_action

    result = CrankshaftUIShell._run_main_workflow_entry_action(
        shell,
        action_names=["missing_action", "actual_action"],
        missing_message="Missing action.",
        success_message="Action completed.",
    )

    assert result is True
    assert "actual_action" in shell.calls
    assert ("status", "Action completed.") in shell.calls
    assert shell.drawer_lines
    assert "Action completed." in shell.drawer_lines[-1]

    print("PASS: workflow_wrapper_supports_multiple_candidate_action_names")
    print()


def test_propose_subchildren_wrapper_calls_existing_selected_node_method() -> None:
    shell = make_shell_stub()

    def propose_subchildren_for_selected_objective_tree_node():
        shell.calls.append("propose_subchildren_for_selected_objective_tree_node")
        shell.latest_selected_node_decomposition_result = SimpleNamespace(
            selected_objective_label="TEST CHILD — MANUAL EDIT CHECK"
        )
        shell.latest_selected_node_decomposition_message = (
            "Selected-node sub-decomposition generated for TEST CHILD — MANUAL EDIT CHECK."
        )

    shell.propose_subchildren_for_selected_objective_tree_node = (
        propose_subchildren_for_selected_objective_tree_node
    )

    result = CrankshaftUIShell._main_workflow_propose_subchildren_for_selected_node(
        shell
    )

    assert result is True
    assert "propose_subchildren_for_selected_objective_tree_node" in shell.calls
    assert shell.latest_selected_node_decomposition_result is not None
    assert "Selected-node sub-decomposition generated" in (
        shell.latest_selected_node_decomposition_message
    )

    print("PASS: propose_subchildren_wrapper_calls_existing_selected_node_method")
    print()


def test_workflow_state_infers_linkage_from_objective_tree_metadata() -> None:
    tree, root, child = build_sample_tree_with_linked_child_metadata()
    shell = make_shell_stub()
    shell.objective_tree_state = tree
    shell.selected_objective_node_id = child.objective_node_id

    assert CrankshaftUIShell._workflow_state_linkage_exists(shell) is True
    assert (
        CrankshaftUIShell._workflow_state_inferred_linked_objective_node_count(shell)
        == 1
    )

    text = CrankshaftUIShell._format_objective_tree_workflow_state_panel(shell)

    assert "[DONE] Tree/assignment linkage" in text
    assert "objective nodes linked=1" in text

    print("PASS: workflow_state_infers_linkage_from_objective_tree_metadata")
    print()


def test_v5_2_10_preserves_no_backend_runtime_boundary() -> None:
    methods = [
        CrankshaftUIShell._run_main_workflow_entry_action,
        CrankshaftUIShell._main_workflow_propose_subchildren_for_selected_node,
        CrankshaftUIShell._main_workflow_link_objective_tree_to_parent_assignments,
        CrankshaftUIShell._workflow_state_value_has_linked_assignment_refs,
        CrankshaftUIShell._workflow_state_inferred_linked_objective_node_count,
        CrankshaftUIShell._workflow_state_linkage_exists,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
        "create_parent_orchestration_unit(",
        "add_child_work_assignment(",
        "create_runtime_task(",
        "execute_runtime_task_with_microcycle(",
        "build_runtime_topology_from_cycle(",
        ".add_child_node(",
        ".add_root_node(",
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_2_10_preserves_no_backend_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.2.10 WORKFLOW BUTTON WIRING / STATE EVIDENCE TESTS")
    print("=" * 80)
    print()

    test_workflow_wrapper_supports_multiple_candidate_action_names()
    test_propose_subchildren_wrapper_calls_existing_selected_node_method()
    test_workflow_state_infers_linkage_from_objective_tree_metadata()
    test_v5_2_10_preserves_no_backend_runtime_boundary()

    print("=" * 80)
    print("ALL V5.2.10 WORKFLOW BUTTON WIRING / STATE EVIDENCE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()