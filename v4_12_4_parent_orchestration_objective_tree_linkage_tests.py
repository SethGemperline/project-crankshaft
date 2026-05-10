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
    validate_objective_tree_node_metadata_contract,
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

from parent_dependency import (
    build_parent_dependency_plan,
)

from parent_orchestration import (
    validate_parent_orchestration_unit,
)

import objective_tree_orchestration_linkage
from objective_tree_orchestration_linkage import (
    OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY,
    OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_VERSION,
    format_objective_tree_orchestration_linkage_result,
    link_parent_orchestration_to_objective_tree,
)


# ============================================================
# PROJECT CRANKSHAFT V4.12.4
# PARENT ORCHESTRATION <-> OBJECTIVETREE LINKAGE TESTS
# ============================================================
#
# Purpose:
# - Prove ParentOrchestrationUnit links to the parent ObjectiveTree node.
# - Prove ChildWorkAssignments link to created child ObjectiveTree nodes.
# - Prove ObjectiveTree node metadata links back to parent orchestration.
# - Prove dependency/order behavior still works after linkage.
#
# Boundary:
# - No UI.
# - No AI call.
# - No new ObjectiveTree node creation inside linkage.
# - No ParentOrchestrationUnit creation inside linkage.
# - No ChildWorkAssignment creation inside linkage.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.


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
        notes="V4.12.4 linkage test proposal.",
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

    # Keep the dependency plan aligned with the edited direct dependency.
    proposal.dependency_plan.records[1].depends_on_child_refs = [
        first_child.proposed_child_id
    ]

    proposal.proposal_status = "draft"

    return proposal


def build_linkage_fixture():
    tree, root = build_sample_tree()
    proposal = build_sample_edited_proposal()

    preview = build_objective_tree_preview_from_decomposition_proposal(
        tree=tree,
        parent_objective_node_id=root.objective_node_id,
        proposal=proposal,
        notes="V4.12.4 linkage preview.",
    )

    tree_application_result = apply_objective_tree_preview_to_tree(
        tree=tree,
        preview=preview,
        operator_approval_ref="operator_approval_v4_12_4_tree_application",
        notes="V4.12.4 fixture created tree nodes from preview.",
    )

    parent_approval_result = approve_decomposition_proposal_into_parent_assignments(
        proposal=proposal,
        runtime_target_ref="triad_001",
        operator_note="V4.12.4 fixture formed parent assignments.",
    )

    parent = parent_approval_result.parent_unit

    assert parent is not None

    return tree, root, proposal, preview, tree_application_result, parent_approval_result, parent


def test_linkage_connects_parent_unit_and_child_assignments_to_tree_nodes() -> None:
    (
        tree,
        root,
        proposal,
        preview,
        tree_application_result,
        parent_approval_result,
        parent,
    ) = build_linkage_fixture()

    result = link_parent_orchestration_to_objective_tree(
        tree=tree,
        parent_unit=parent,
        tree_application_result=tree_application_result,
        parent_approval_result=parent_approval_result,
        notes="V4.12.4 linkage test.",
    )

    assert result.linked is True
    assert result.linked_child_count == len(proposal.proposed_children)
    assert result.tree_validation_valid is True
    assert result.parent_validation_valid is True

    assert parent.metadata["linked_objective_tree_id"] == tree.tree_id
    assert parent.metadata["linked_objective_node_id"] == root.objective_node_id
    assert OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY in parent.metadata

    parent_link = parent.metadata[OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY]

    assert parent_link["linkage_version"] == OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_VERSION
    assert parent_link["linked_parent_objective_node_id"] == root.objective_node_id
    assert parent_link["assignment_to_objective_node_ref_map"] == (
        result.assignment_to_objective_node_ref_map
    )

    for assignment in parent.child_assignments:
        assert assignment.assignment_id in result.assignment_to_objective_node_ref_map

        linked_node_ref = result.assignment_to_objective_node_ref_map[
            assignment.assignment_id
        ]

        assert assignment.metadata["linked_objective_tree_id"] == tree.tree_id
        assert assignment.metadata["linked_objective_node_id"] == linked_node_ref
        assert OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY in assignment.metadata

    print("PASS: linkage_connects_parent_unit_and_child_assignments_to_tree_nodes")
    print(format_objective_tree_orchestration_linkage_result(result))
    print()


def test_linkage_updates_objective_node_metadata_contract_links() -> None:
    (
        tree,
        root,
        proposal,
        preview,
        tree_application_result,
        parent_approval_result,
        parent,
    ) = build_linkage_fixture()

    result = link_parent_orchestration_to_objective_tree(
        tree=tree,
        parent_unit=parent,
        tree_application_result=tree_application_result,
        parent_approval_result=parent_approval_result,
        notes="V4.12.4 metadata contract linkage test.",
    )

    for assignment in parent.child_assignments:
        linked_node_ref = result.assignment_to_objective_node_ref_map[
            assignment.assignment_id
        ]
        node = tree.get_node(linked_node_ref)
        metadata = node.metadata[OBJECTIVE_TREE_METADATA_KEY]

        assert metadata["linked_parent_orchestration_unit_ref"] == (
            parent.parent_unit_id
        )
        assert assignment.assignment_id in metadata["linked_child_assignment_refs"]

        linkage_payload = node.metadata[OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY]

        assert linkage_payload["role"] == "child_objective_node"
        assert linkage_payload["linked_parent_orchestration_unit_ref"] == (
            parent.parent_unit_id
        )
        assert assignment.assignment_id in linkage_payload["linked_child_assignment_refs"]

        metadata_validation = validate_objective_tree_node_metadata_contract(node)

        assert metadata_validation.is_valid, metadata_validation.warning_flags

    root_linkage = root.metadata[OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY]

    assert root_linkage["role"] == "parent_objective_node"
    assert parent.parent_unit_id in root_linkage["linked_parent_orchestration_unit_refs"]

    print("PASS: linkage_updates_objective_node_metadata_contract_links")
    print()


def test_linkage_preserves_dependency_plan_and_execution_readiness() -> None:
    (
        tree,
        root,
        proposal,
        preview,
        tree_application_result,
        parent_approval_result,
        parent,
    ) = build_linkage_fixture()

    dependency_plan_before = build_parent_dependency_plan(parent)

    result = link_parent_orchestration_to_objective_tree(
        tree=tree,
        parent_unit=parent,
        tree_application_result=tree_application_result,
        parent_approval_result=parent_approval_result,
        notes="V4.12.4 dependency preservation test.",
    )

    dependency_plan_after = build_parent_dependency_plan(parent)

    assert dependency_plan_after.dependency_cycles == []
    assert dependency_plan_after.ready_assignment_refs == (
        dependency_plan_before.ready_assignment_refs
    )
    assert dependency_plan_after.blocked_assignment_refs == (
        dependency_plan_before.blocked_assignment_refs
    )

    dependent_assignment = next(
        assignment
        for assignment in parent.child_assignments
        if assignment.label == "Edited Snack Display Modules"
    )

    dependent_link = dependent_assignment.metadata[
        OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY
    ]

    assert dependent_link["dependency_objective_node_refs"]

    tree_validation = validate_objective_tree(tree)
    parent_validation = validate_parent_orchestration_unit(parent)

    assert tree_validation.is_valid, tree_validation.warning_flags
    assert parent_validation.is_valid, parent_validation.warning_flags

    print("PASS: linkage_preserves_dependency_plan_and_execution_readiness")
    print(format_objective_tree_orchestration_linkage_result(result))
    print()


def test_linkage_rejects_missing_objective_node_without_mutation() -> None:
    (
        tree,
        root,
        proposal,
        preview,
        tree_application_result,
        parent_approval_result,
        parent,
    ) = build_linkage_fixture()

    bad_result = copy.deepcopy(tree_application_result)
    first_proposed_ref = next(iter(bad_result.proposed_child_to_objective_node_ref_map))

    bad_result.proposed_child_to_objective_node_ref_map[first_proposed_ref] = (
        "missing_objective_node_for_linkage"
    )

    tree_before = copy.deepcopy(tree.to_dict())
    parent_before = copy.deepcopy(parent.to_dict())

    try:
        link_parent_orchestration_to_objective_tree(
            tree=tree,
            parent_unit=parent,
            tree_application_result=bad_result,
            parent_approval_result=parent_approval_result,
            notes="This should fail before mutation.",
        )
    except KeyError as exc:
        assert "missing objective node" in str(exc)
    else:
        raise AssertionError("Expected missing objective node linkage to fail.")

    assert tree.to_dict() == tree_before
    assert parent.to_dict() == parent_before

    print("PASS: linkage_rejects_missing_objective_node_without_mutation")
    print()


def test_linkage_rejects_mismatched_parent_unit_without_mutation() -> None:
    (
        tree,
        root,
        proposal,
        preview,
        tree_application_result,
        parent_approval_result,
        parent,
    ) = build_linkage_fixture()

    bad_approval = copy.deepcopy(parent_approval_result)
    bad_approval.parent_unit_ref = "different_parent_unit"

    tree_before = copy.deepcopy(tree.to_dict())
    parent_before = copy.deepcopy(parent.to_dict())

    try:
        link_parent_orchestration_to_objective_tree(
            tree=tree,
            parent_unit=parent,
            tree_application_result=tree_application_result,
            parent_approval_result=bad_approval,
            notes="This should fail before mutation.",
        )
    except ValueError as exc:
        assert "does not match the supplied parent unit" in str(exc)
    else:
        raise AssertionError("Expected mismatched parent unit linkage to fail.")

    assert tree.to_dict() == tree_before
    assert parent.to_dict() == parent_before

    print("PASS: linkage_rejects_mismatched_parent_unit_without_mutation")
    print()


def test_v4_12_4_module_preserves_no_runtime_topology_or_creation_boundary() -> None:
    source = inspect.getsource(objective_tree_orchestration_linkage)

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
            f"V4.12.4 linkage module should not call or mutate via {forbidden}"
        )

    print("PASS: v4_12_4_module_preserves_no_runtime_topology_or_creation_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.12.4 PARENT ORCHESTRATION <-> OBJECTIVETREE LINKAGE TESTS")
    print("=" * 80)
    print()

    test_linkage_connects_parent_unit_and_child_assignments_to_tree_nodes()
    test_linkage_updates_objective_node_metadata_contract_links()
    test_linkage_preserves_dependency_plan_and_execution_readiness()
    test_linkage_rejects_missing_objective_node_without_mutation()
    test_linkage_rejects_mismatched_parent_unit_without_mutation()
    test_v4_12_4_module_preserves_no_runtime_topology_or_creation_boundary()

    print("=" * 80)
    print("ALL V4.12.4 PARENT ORCHESTRATION <-> OBJECTIVETREE LINKAGE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()