from __future__ import annotations

import copy
import inspect

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    make_objective_tree,
    validate_objective_tree,
)

from objective_decomposer import (
    build_objective_decomposition_proposal,
)

import objective_tree_metadata
from objective_tree_metadata import (
    OBJECTIVE_TREE_METADATA_CONTRACT_VERSION,
    OBJECTIVE_TREE_METADATA_KEY,
    build_objective_tree_node_metadata_contract,
    attach_objective_tree_node_metadata_contract,
    build_and_attach_objective_tree_node_metadata_contract,
    get_objective_tree_node_metadata_contract,
    validate_objective_tree_node_metadata_contract,
    format_objective_tree_node_metadata_contract,
)


# ============================================================
# PROJECT CRANKSHAFT V4.12.1
# OBJECTIVETREE METADATA / PROVENANCE CONTRACT TESTS
# ============================================================
#
# Purpose:
# - Prove ObjectiveTree nodes can carry structured metadata/provenance.
# - Prove metadata survives node/tree to_dict serialization.
# - Prove metadata can preserve proposal and proposed-child origin.
# - Prove metadata includes future Judgment-ready references.
# - Prove this pass does not create parent orchestration, RuntimeTasks,
#   RuntimeTopology mutation, or execution.
#
# Boundary:
# - No UI.
# - No AI call.
# - No proposal-to-tree preview yet.
# - No ObjectiveTree node creation from proposal yet.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.


def build_sample_tree():
    tree = make_objective_tree(label="Tiny Mobile Museum Exhibit")

    root = tree.add_root_node(
        label="Design a tiny mobile museum exhibit for extinct snack foods",
        objective_field_ref="field_root_snack_museum",
        description="Create the parent objective for the snack museum exhibit.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    child = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Snack Exhibit Goals",
        objective_field_ref="field_child_snack_goals",
        description="Define visitor promise, tone, learning goal, and constraints.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    return tree, root, child


def build_sample_proposal():
    return build_objective_decomposition_proposal(
        objective_label="Design a tiny mobile museum exhibit for extinct snack foods",
        objective_description=(
            "Create a compact exhibit concept package about discontinued snacks."
        ),
        artifact_target="Tiny extinct-snack museum concept package",
        constraints=(
            "Small physical footprint, low budget, educational but funny. "
            "Do not make it a restaurant, product launch, or novel."
        ),
        notes="V4.12.1 metadata contract test proposal.",
    )


def test_metadata_contract_attaches_to_objective_node_and_survives_to_dict() -> None:
    tree, root, child = build_sample_tree()
    proposal = build_sample_proposal()
    proposed_child = proposal.proposed_children[0]

    contract = build_objective_tree_node_metadata_contract(
        tree=tree,
        node=child,
        proposal=proposal,
        proposed_child=proposed_child,
        creation_method="operator_approved_decomposition_proposal",
        created_from_edited_proposal=True,
        operator_approved=True,
        operator_approval_ref="operator_approval_test_001",
        future_judgment_objective_field_ref="future_judgment_field_snack_goals",
        future_judgment_lineage_ref="future_judgment_lineage_snack_museum",
        future_judgment_context_policy_ref="future_judgment_context_policy_snack_museum",
        judgment_metadata_notes=(
            "Future Judgment should compare this node against its local objective, "
            "parent objective, and lineage."
        ),
        notes="Attached during V4.12.1 test.",
    )

    attach_objective_tree_node_metadata_contract(
        child,
        contract,
    )

    metadata = get_objective_tree_node_metadata_contract(child)

    assert OBJECTIVE_TREE_METADATA_KEY in child.metadata
    assert metadata["metadata_version"] == OBJECTIVE_TREE_METADATA_CONTRACT_VERSION
    assert metadata["source_proposal_id"] == proposal.proposal_id
    assert metadata["source_proposed_child_id"] == proposed_child.proposed_child_id
    assert metadata["operator_approved"] is True
    assert metadata["created_from_edited_proposal"] is True

    tree_dict = tree.to_dict()
    child_dict = tree_dict["nodes_by_id"][child.objective_node_id]

    assert OBJECTIVE_TREE_METADATA_KEY in child_dict["metadata"]
    assert (
        child_dict["metadata"][OBJECTIVE_TREE_METADATA_KEY]["source_proposal_id"]
        == proposal.proposal_id
    )

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: metadata_contract_attaches_to_objective_node_and_survives_to_dict")
    print(format_objective_tree_node_metadata_contract(child))
    print()


def test_metadata_contract_preserves_proposal_and_child_provenance() -> None:
    tree, root, child = build_sample_tree()
    proposal = build_sample_proposal()
    proposed_child = proposal.proposed_children[0]

    contract = build_and_attach_objective_tree_node_metadata_contract(
        tree=tree,
        node=child,
        proposal=proposal,
        proposed_child=proposed_child,
        creation_method="operator_approved_decomposition_proposal",
        created_from_edited_proposal=True,
        operator_approved=True,
        operator_approval_ref="operator_approval_test_002",
    )

    metadata = get_objective_tree_node_metadata_contract(child)

    assert metadata["source_objective_label"] == proposal.source_objective_label
    assert (
        metadata["source_objective_description"]
        == proposal.source_objective_description
    )
    assert metadata["source_artifact_target"] == proposal.source_artifact_target
    assert metadata["source_constraints"] == proposal.source_constraints

    assert metadata["child_label_snapshot"] == proposed_child.label
    assert metadata["child_description_snapshot"] == proposed_child.description
    assert (
        metadata["child_artifact_target_snapshot"]
        == proposed_child.suggested_artifact_target
    )
    assert metadata["child_instructions_snapshot"] == proposed_child.instructions
    assert metadata["child_scope_notes_snapshot"] == proposed_child.scope_notes

    assert isinstance(metadata["context_policy_snapshot"], dict)
    assert isinstance(metadata["revision_policy_snapshot"], dict)
    assert isinstance(metadata["dependency_plan_snapshot"], dict)

    assert contract.source_proposal_id == proposal.proposal_id

    validation = validate_objective_tree_node_metadata_contract(child)

    assert validation.is_valid, validation.warning_flags

    print("PASS: metadata_contract_preserves_proposal_and_child_provenance")
    print(format_objective_tree_node_metadata_contract(child))
    print()


def test_metadata_contract_includes_lineage_and_future_judgment_refs() -> None:
    tree, root, child = build_sample_tree()
    proposal = build_sample_proposal()
    proposed_child = proposal.proposed_children[0]

    build_and_attach_objective_tree_node_metadata_contract(
        tree=tree,
        node=child,
        proposal=proposal,
        proposed_child=proposed_child,
        creation_method="operator_approved_decomposition_proposal",
        future_judgment_objective_field_ref="judgment_objective_field_child_snack_goals",
        future_judgment_lineage_ref="judgment_lineage_root_to_snack_goals",
        future_judgment_context_policy_ref="judgment_context_policy_snack_museum",
        judgment_metadata_notes="Judgment metadata placeholder only; no Judgment control.",
    )

    metadata = get_objective_tree_node_metadata_contract(child)

    assert metadata["parent_objective_node_id"] == root.objective_node_id
    assert metadata["objective_lineage_refs"] == [
        root.objective_node_id,
        child.objective_node_id,
    ]
    assert metadata["objective_lineage_labels"] == [
        root.label,
        child.label,
    ]

    assert (
        metadata["future_judgment_objective_field_ref"]
        == "judgment_objective_field_child_snack_goals"
    )
    assert (
        metadata["future_judgment_lineage_ref"]
        == "judgment_lineage_root_to_snack_goals"
    )
    assert (
        metadata["future_judgment_context_policy_ref"]
        == "judgment_context_policy_snack_museum"
    )
    assert "no Judgment control" in metadata["judgment_metadata_notes"]

    validation = validate_objective_tree_node_metadata_contract(child)

    assert validation.is_valid, validation.warning_flags

    print("PASS: metadata_contract_includes_lineage_and_future_judgment_refs")
    print(format_objective_tree_node_metadata_contract(child))
    print()


def test_metadata_contract_validation_flags_missing_contract() -> None:
    tree, root, child = build_sample_tree()

    validation = validate_objective_tree_node_metadata_contract(child)

    assert validation.is_valid is False
    assert "metadata_contract_exists" in validation.warning_flags
    assert validation.checks_failed > 0

    print("PASS: metadata_contract_validation_flags_missing_contract")
    print(validation.to_dict())
    print()


def test_v4_12_1_module_preserves_no_runtime_or_parent_mutation_boundary() -> None:
    source = inspect.getsource(objective_tree_metadata)

    forbidden_runtime_calls = [
        "create_parent_orchestration_unit",
        "add_child_work_assignment",
        "approve_decomposition_proposal_into_parent_assignments",
        "create_runtime_task",
        "execute_runtime_task_with_microcycle",
        "build_runtime_topology_from_cycle",
        "assign_triad_to_objective_node",
    ]

    for forbidden in forbidden_runtime_calls:
        assert forbidden not in source, (
            f"V4.12.1 metadata module should not call {forbidden}"
        )

    tree, root, child = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    proposal = build_sample_proposal()

    build_and_attach_objective_tree_node_metadata_contract(
        tree=tree,
        node=child,
        proposal=proposal,
        proposed_child=proposal.proposed_children[0],
        creation_method="operator_approved_decomposition_proposal",
    )

    tree_after = tree.to_dict()

    # Only the existing node metadata should change.
    before_without_child_metadata = copy.deepcopy(tree_before)
    after_without_child_metadata = copy.deepcopy(tree_after)

    before_without_child_metadata["nodes_by_id"][child.objective_node_id]["metadata"] = {}
    after_without_child_metadata["nodes_by_id"][child.objective_node_id]["metadata"] = {}

    assert before_without_child_metadata == after_without_child_metadata

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: v4_12_1_module_preserves_no_runtime_or_parent_mutation_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.12.1 OBJECTIVETREE METADATA / PROVENANCE CONTRACT TESTS")
    print("=" * 80)
    print()

    test_metadata_contract_attaches_to_objective_node_and_survives_to_dict()
    test_metadata_contract_preserves_proposal_and_child_provenance()
    test_metadata_contract_includes_lineage_and_future_judgment_refs()
    test_metadata_contract_validation_flags_missing_contract()
    test_v4_12_1_module_preserves_no_runtime_or_parent_mutation_boundary()

    print("=" * 80)
    print("ALL V4.12.1 OBJECTIVETREE METADATA / PROVENANCE CONTRACT TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()