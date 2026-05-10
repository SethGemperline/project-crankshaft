from __future__ import annotations

import copy
import inspect

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    make_objective_tree,
    validate_objective_tree,
)

from objective_decomposer import (
    build_objective_decomposition_proposal,
)

from objective_tree_metadata import (
    OBJECTIVE_TREE_METADATA_KEY,
)

from objective_tree_preview import (
    build_objective_tree_preview_from_decomposition_proposal,
)

from objective_tree_application import (
    apply_objective_tree_preview_to_tree,
)

from decomposition_parent_bridge import (
    approve_decomposition_proposal_into_parent_assignments,
)

from objective_tree_orchestration_linkage import (
    OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY,
    link_parent_orchestration_to_objective_tree,
)

import objective_tree_inspector
from objective_tree_inspector import (
    format_objective_tree_node_inspection_report,
    format_objective_tree_node_inspection_with_metadata_detail,
    inspect_objective_tree_node,
    validate_objective_tree_node_inspection_report,
)


# ============================================================
# PROJECT CRANKSHAFT V4.12.6
# OBJECTIVETREE INSPECTOR + JUDGMENT-READY METADATA VIEW TESTS
# ============================================================
#
# Purpose:
# - Prove selected ObjectiveTree node inspection shows node, parent, children,
#   lineage, metadata contract, linked parent orchestration, child assignments,
#   artifact refs, and future Judgment-facing references.
#
# Boundary:
# - Read-only inspection only.
# - No UI.
# - No AI call.
# - No ObjectiveTree mutation.
# - No ParentOrchestration mutation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No map redraw.


def build_sample_tree():
    tree = make_objective_tree(label="Tiny Mobile Museum Exhibit")

    root = tree.add_root_node(
        label="Design a tiny mobile museum exhibit for extinct snack foods",
        objective_field_ref="field_root_snack_museum",
        description="Create the parent objective for the snack museum exhibit.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    return tree, root


def build_sample_edited_proposal():
    proposal = build_objective_decomposition_proposal(
        objective_label="Design a tiny mobile museum exhibit for extinct snack foods",
        objective_description=(
            "Create a compact exhibit concept package about discontinued snacks."
        ),
        artifact_target="Tiny extinct-snack museum concept package",
        constraints=(
            "Small physical footprint, low budget, educational but funny. "
            "Do not make it a restaurant, product launch, or novel."
        ),
        notes="V4.12.6 inspector fixture proposal.",
    )

    first_child = proposal.proposed_children[0]
    second_child = proposal.proposed_children[1]

    first_child.label = "Edited Exhibit Goals"
    first_child.description = "Edited child description for exhibit goals."
    first_child.instructions = "Edited instructions for exhibit goals."
    first_child.suggested_artifact_target = "Edited exhibit goals artifact"
    first_child.scope_notes = "Edited scope notes for exhibit goals."
    first_child.context_policy_notes = "Edited context notes for exhibit goals."
    first_child.suggested_dependency_refs = []

    second_child.label = "Edited Snack Display Modules"
    second_child.description = "Edited child description for snack display modules."
    second_child.instructions = "Edited instructions for snack display modules."
    second_child.suggested_artifact_target = "Edited snack module artifact"
    second_child.scope_notes = "Edited scope notes for snack display modules."
    second_child.context_policy_notes = "Edited context notes for snack display modules."
    second_child.suggested_dependency_refs = [first_child.proposed_child_id]

    if len(proposal.dependency_plan.records) > 1:
        proposal.dependency_plan.records[1].depends_on_child_refs = [
            first_child.proposed_child_id
        ]

    proposal.proposal_status = "draft"

    return proposal


def build_inspection_fixture():
    tree, root = build_sample_tree()
    proposal = build_sample_edited_proposal()

    preview = build_objective_tree_preview_from_decomposition_proposal(
        tree=tree,
        parent_objective_node_id=root.objective_node_id,
        proposal=proposal,
        notes="V4.12.6 inspector fixture preview.",
    )

    tree_application_result = apply_objective_tree_preview_to_tree(
        tree=tree,
        preview=preview,
        operator_approval_ref="operator_approval_v4_12_6_tree_application",
        notes="V4.12.6 fixture created tree nodes from preview.",
    )

    parent_approval_result = approve_decomposition_proposal_into_parent_assignments(
        proposal=proposal,
        runtime_target_ref="triad_001",
        operator_note="V4.12.6 fixture formed parent assignments.",
    )

    parent = parent_approval_result.parent_unit

    assert parent is not None

    linkage_result = link_parent_orchestration_to_objective_tree(
        tree=tree,
        parent_unit=parent,
        tree_application_result=tree_application_result,
        parent_approval_result=parent_approval_result,
        notes="V4.12.6 fixture linked tree and parent orchestration.",
    )

    first_child_node_ref = next(
        node_ref
        for node_ref in tree_application_result.created_objective_node_refs
        if tree.get_node(node_ref).label == "Edited Exhibit Goals"
    )

    second_child_node_ref = next(
        node_ref
        for node_ref in tree_application_result.created_objective_node_refs
        if tree.get_node(node_ref).label == "Edited Snack Display Modules"
    )

    # Simulate artifact/result refs after later runtime flow, without creating
    # RuntimeTasks or executing anything inside this V4.12.6 inspector test.
    for assignment in parent.child_assignments:
        linked_node_ref = linkage_result.assignment_to_objective_node_ref_map[
            assignment.assignment_id
        ]

        if linked_node_ref == first_child_node_ref:
            assignment.accepted_output_artifact_path = (
                "runtime_task_outputs/test_exhibit_goals_artifact.md"
            )
            assignment.result_summary_ref = "child_result_summary_test_exhibit_goals"

            node = tree.get_node(linked_node_ref)
            metadata = node.metadata[OBJECTIVE_TREE_METADATA_KEY]
            metadata["linked_artifact_refs"] = [
                assignment.accepted_output_artifact_path
            ]

    return (
        tree,
        root,
        parent,
        linkage_result,
        first_child_node_ref,
        second_child_node_ref,
    )


def test_inspector_reports_selected_node_lineage_children_and_metadata() -> None:
    tree, root, parent, linkage_result, first_child_ref, second_child_ref = (
        build_inspection_fixture()
    )

    report = inspect_objective_tree_node(
        tree=tree,
        objective_node_id=root.objective_node_id,
        parent_unit=parent,
    )

    validation = validate_objective_tree_node_inspection_report(report)

    assert validation.is_valid, validation.warning_flags
    assert report.selected_node_id == root.objective_node_id
    assert report.selected_node_label == root.label
    assert report.lineage_refs == [root.objective_node_id]
    assert report.child_node_refs
    assert first_child_ref in report.child_node_refs
    assert second_child_ref in report.child_node_refs
    assert report.tree_validation_valid is True

    text = format_objective_tree_node_inspection_report(report)

    assert "OBJECTIVETREE NODE INSPECTOR" in text
    assert "LINEAGE" in text
    assert "CHILDREN" in text
    assert "FUTURE JUDGMENT METADATA" in text
    assert "Read-only inspector" in text

    print("PASS: inspector_reports_selected_node_lineage_children_and_metadata")
    print(text)
    print()


def test_inspector_reports_linked_parent_assignment_and_artifact_refs() -> None:
    tree, root, parent, linkage_result, first_child_ref, second_child_ref = (
        build_inspection_fixture()
    )

    report = inspect_objective_tree_node(
        tree=tree,
        objective_node_id=first_child_ref,
        parent_unit=parent,
    )

    assert report.selected_node_id == first_child_ref
    assert report.parent_node_id == root.objective_node_id
    assert report.linked_parent_orchestration_unit_refs == [
        parent.parent_unit_id
    ]
    assert report.linked_child_assignment_refs
    assert report.linked_assignments

    assignment_report = report.linked_assignments[0]

    assert assignment_report.linked_objective_node_id == first_child_ref
    assert assignment_report.accepted_output_artifact_path == (
        "runtime_task_outputs/test_exhibit_goals_artifact.md"
    )
    assert assignment_report.result_summary_ref == (
        "child_result_summary_test_exhibit_goals"
    )

    assert report.linked_artifact_refs == [
        "runtime_task_outputs/test_exhibit_goals_artifact.md"
    ]

    text = format_objective_tree_node_inspection_report(report)

    assert "LINKED ASSIGNMENTS" in text
    assert "runtime_task_outputs/test_exhibit_goals_artifact.md" in text
    assert "child_result_summary_test_exhibit_goals" in text

    print("PASS: inspector_reports_linked_parent_assignment_and_artifact_refs")
    print(text)
    print()


def test_inspector_reports_future_judgment_refs_from_metadata_contract() -> None:
    tree, root, parent, linkage_result, first_child_ref, second_child_ref = (
        build_inspection_fixture()
    )

    report = inspect_objective_tree_node(
        tree=tree,
        objective_node_id=second_child_ref,
        parent_unit=parent,
    )

    assert report.future_judgment_objective_field_ref
    assert report.future_judgment_lineage_ref
    assert report.future_judgment_context_policy_ref
    assert "No Judgment control" in report.judgment_metadata_notes

    metadata = report.metadata_contract

    assert metadata["source_proposal_id"]
    assert metadata["source_proposed_child_id"]
    assert metadata["objective_lineage_refs"][-1] == second_child_ref
    assert metadata["linked_parent_orchestration_unit_ref"] == parent.parent_unit_id

    text = format_objective_tree_node_inspection_with_metadata_detail(
        tree=tree,
        objective_node_id=second_child_ref,
        parent_unit=parent,
    )

    assert "FUTURE JUDGMENT REFERENCES" in text
    assert "Objective Field Ref:" in text
    assert "Lineage Ref:" in text
    assert "Context Policy Ref:" in text

    print("PASS: inspector_reports_future_judgment_refs_from_metadata_contract")
    print(text)
    print()


def test_inspector_is_read_only_for_tree_and_parent_unit() -> None:
    tree, root, parent, linkage_result, first_child_ref, second_child_ref = (
        build_inspection_fixture()
    )

    tree_before = copy.deepcopy(tree.to_dict())
    parent_before = copy.deepcopy(parent.to_dict())

    report = inspect_objective_tree_node(
        tree=tree,
        objective_node_id=first_child_ref,
        parent_unit=parent,
    )

    text = format_objective_tree_node_inspection_report(report)

    assert "OBJECTIVETREE NODE INSPECTOR" in text
    assert tree.to_dict() == tree_before
    assert parent.to_dict() == parent_before

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: inspector_is_read_only_for_tree_and_parent_unit")
    print()


def test_inspector_works_without_parent_unit_for_unlinked_grandchild() -> None:
    tree, root, parent, linkage_result, first_child_ref, second_child_ref = (
        build_inspection_fixture()
    )

    selected_node = tree.get_node(first_child_ref)

    grandchild = tree.add_child_node(
        parent_objective_node_id=selected_node.objective_node_id,
        label="Manual Grandchild Flow Detail",
        description="A manually added grandchild for inspector lineage testing.",
        status="proposed",
        metadata={},
    )

    report = inspect_objective_tree_node(
        tree=tree,
        objective_node_id=grandchild.objective_node_id,
        parent_unit=None,
    )

    validation = validate_objective_tree_node_inspection_report(report)

    assert validation.is_valid, validation.warning_flags
    assert report.lineage_labels == [
        root.label,
        selected_node.label,
        grandchild.label,
    ]
    assert report.linked_assignments == []
    assert report.linked_parent_orchestration_unit_refs == []

    text = format_objective_tree_node_inspection_report(report)

    assert "Manual Grandchild Flow Detail" in text
    assert "LINKED ASSIGNMENTS" in text
    assert "none" in text

    print("PASS: inspector_works_without_parent_unit_for_unlinked_grandchild")
    print(text)
    print()


def test_inspector_rejects_missing_node_without_mutation() -> None:
    tree, root, parent, linkage_result, first_child_ref, second_child_ref = (
        build_inspection_fixture()
    )

    tree_before = copy.deepcopy(tree.to_dict())
    parent_before = copy.deepcopy(parent.to_dict())

    try:
        inspect_objective_tree_node(
            tree=tree,
            objective_node_id="missing_objective_node",
            parent_unit=parent,
        )
    except KeyError as exc:
        assert "ObjectiveTree node not found" in str(exc)
    else:
        raise AssertionError("Expected missing node inspection to fail.")

    assert tree.to_dict() == tree_before
    assert parent.to_dict() == parent_before

    print("PASS: inspector_rejects_missing_node_without_mutation")
    print()


def test_v4_12_6_module_preserves_no_mutation_runtime_or_topology_boundary() -> None:
    source = inspect.getsource(objective_tree_inspector)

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
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in source, (
            f"V4.12.6 inspector module should not call or mutate via {forbidden}"
        )

    print("PASS: v4_12_6_module_preserves_no_mutation_runtime_or_topology_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.12.6 OBJECTIVETREE INSPECTOR + JUDGMENT METADATA TESTS")
    print("=" * 80)
    print()

    test_inspector_reports_selected_node_lineage_children_and_metadata()
    test_inspector_reports_linked_parent_assignment_and_artifact_refs()
    test_inspector_reports_future_judgment_refs_from_metadata_contract()
    test_inspector_is_read_only_for_tree_and_parent_unit()
    test_inspector_works_without_parent_unit_for_unlinked_grandchild()
    test_inspector_rejects_missing_node_without_mutation()
    test_v4_12_6_module_preserves_no_mutation_runtime_or_topology_boundary()

    print("=" * 80)
    print("ALL V4.12.6 OBJECTIVETREE INSPECTOR + JUDGMENT METADATA TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()