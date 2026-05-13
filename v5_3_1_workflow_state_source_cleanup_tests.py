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
# PROJECT CRANKSHAFT V5.3.1
# WORKFLOW STATE SOURCE CLEANUP TESTS
# ============================================================
#
# Purpose:
# - Prove Workflow State derives truth from durable ObjectiveTree facts.
# - Prove applied tree state can be detected from ObjectiveTree nodes.
# - Prove linkage state can be detected from Selected Detail / node metadata.
# - Prove selected-node subchildren state can be detected from selected-node
#   child count.
#
# Boundary:
# - No real tkinter window creation.
# - Display/state reporting only.
# - No ObjectiveTree mutation.
# - No ParentOrchestration mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.


def build_root_child_tree():
    tree = make_objective_tree(label="Four-Level Demo")

    root = tree.add_root_node(
        label="Build a four-level objective tree demo",
        objective_field_ref="field_root",
        description="Root objective.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    child = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="TEST PARENT NODE",
        objective_field_ref="field_test_parent",
        description="Selected depth-1 workstream.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    return tree, root, child


def build_root_child_grandchild_tree():
    tree, root, child = build_root_child_tree()

    grandchild_labels = [
        "Audience and Purpose Framing",
        "Draft Artifact",
        "Review and Tightening Pass",
    ]

    grandchildren = []

    for index, label in enumerate(grandchild_labels, start=1):
        grandchildren.append(
            tree.add_child_node(
                parent_objective_node_id=child.objective_node_id,
                label=label,
                objective_field_ref=f"field_grandchild_{index}",
                description=f"{label}.",
                status=OBJECTIVE_NODE_STATUS_PROPOSED,
            )
        )

    return tree, root, child, grandchildren


def make_shell_stub(
    *,
    tree=None,
    selected_objective_node_id=None,
    proposal=None,
    validation=None,
    preview=None,
    application=None,
    parent_approval=None,
    parent_unit=None,
    linkage=None,
    selected_subchildren=None,
):
    return SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="",
        latest_decomposition_proposal=proposal,
        latest_decomposition_proposal_validation=validation,
        latest_objective_tree_preview=preview,
        latest_objective_tree_preview_message="No ObjectiveTree preview built yet.",
        latest_objective_tree_application_result=application,
        latest_objective_tree_application_message=(
            "No ObjectiveTree preview application has been performed yet."
        ),
        latest_decomposition_parent_approval_result=parent_approval,
        parent_orchestration_unit=parent_unit,
        latest_objective_tree_linkage_result=linkage,
        latest_objective_tree_linkage_message=(
            "No ObjectiveTree / ParentOrchestration linkage has been performed yet."
        ),
        latest_selected_node_decomposition_result=selected_subchildren,
        latest_selected_node_decomposition_message=(
            "No selected-node sub-decomposition proposal has been generated yet."
        ),
        objective_tree_workflow_state_text=None,
    )


def test_workflow_state_reports_applied_tree_from_durable_nodes() -> None:
    tree, root, child = build_root_child_tree()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=child.objective_node_id,
        application=None,
    )

    assert CrankshaftUIShell._workflow_state_application_exists(shell) is True
    assert CrankshaftUIShell._workflow_state_applied_objective_node_count(shell) == 1

    text = CrankshaftUIShell._format_objective_tree_workflow_state_panel(shell)

    assert "[DONE] ObjectiveTree applied" in text
    assert "applied nodes beyond root=1" in text
    assert "Durable state evidence" in text

    print("PASS: workflow_state_reports_applied_tree_from_durable_nodes")
    print()


def test_workflow_state_reports_linkage_from_node_metadata_without_latest_linkage_result() -> None:
    tree, root, child = build_root_child_tree()

    child.metadata["v5_3_1_linkage_evidence"] = {
        "linked_child_assignment_refs": ["child_assignment_v5_3_1"]
    }

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=child.objective_node_id,
        linkage=None,
    )

    assert CrankshaftUIShell._workflow_state_linkage_exists(shell) is True
    assert CrankshaftUIShell._workflow_state_linked_assignment_count(shell) == 1

    text = CrankshaftUIShell._format_objective_tree_workflow_state_panel(shell)

    assert "[DONE] Tree/assignment linkage" in text
    assert "linked assignments=1" in text

    print("PASS: workflow_state_reports_linkage_from_node_metadata_without_latest_linkage_result")
    print()


def test_workflow_state_reports_selected_node_subchildren_from_child_count() -> None:
    tree, root, child, grandchildren = build_root_child_grandchild_tree()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=child.objective_node_id,
        selected_subchildren=None,
    )

    assert CrankshaftUIShell._workflow_state_selected_subchildren_exists(shell) is True
    assert CrankshaftUIShell._workflow_state_selected_node_child_count(shell) == 3

    text = CrankshaftUIShell._format_objective_tree_workflow_state_panel(shell)

    assert "Selected node: TEST PARENT NODE" in text
    assert "[DONE] Selected-node subchildren:" in text
    assert "target=TEST PARENT NODE" in text
    assert "selected node has child nodes=3" in text
    assert "Selected node child count: 3" in text

    print("PASS: workflow_state_reports_selected_node_subchildren_from_child_count")
    print()


def test_workflow_state_recommended_next_step_uses_durable_child_count() -> None:
    tree, root, child, grandchildren = build_root_child_grandchild_tree()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=child.objective_node_id,
        proposal=SimpleNamespace(
            proposal_status="draft",
            proposed_children=[object(), object(), object()],
        ),
        preview=SimpleNamespace(child_previews=[object(), object(), object()]),
        parent_unit=SimpleNamespace(child_assignments=[object()]),
    )

    child.metadata["v5_3_1_linkage_evidence"] = {
        "linked_child_assignment_refs": ["child_assignment_v5_3_1"]
    }

    next_step = CrankshaftUIShell._workflow_state_recommended_next_step(shell)

    assert next_step == (
        "Selected node already has child nodes; select a child or continue review."
    )

    print("PASS: workflow_state_recommended_next_step_uses_durable_child_count")
    print()


def test_v5_3_1_preserves_display_only_boundary() -> None:
    methods = [
        CrankshaftUIShell._workflow_state_application_exists,
        CrankshaftUIShell._workflow_state_parent_assignments_exist,
        CrankshaftUIShell._workflow_state_linkage_exists,
        CrankshaftUIShell._workflow_state_selected_subchildren_exists,
        CrankshaftUIShell._format_objective_tree_workflow_state_panel,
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
        assert forbidden not in combined, forbidden

    print("PASS: v5_3_1_preserves_display_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.3.1 WORKFLOW STATE SOURCE CLEANUP TESTS")
    print("=" * 80)
    print()

    test_workflow_state_reports_applied_tree_from_durable_nodes()
    test_workflow_state_reports_linkage_from_node_metadata_without_latest_linkage_result()
    test_workflow_state_reports_selected_node_subchildren_from_child_count()
    test_workflow_state_recommended_next_step_uses_durable_child_count()
    test_v5_3_1_preserves_display_only_boundary()

    print("=" * 80)
    print("ALL V5.3.1 WORKFLOW STATE SOURCE CLEANUP TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()