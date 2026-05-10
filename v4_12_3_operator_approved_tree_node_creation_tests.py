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

from objective_tree_metadata import (
    OBJECTIVE_TREE_METADATA_KEY,
    validate_objective_tree_node_metadata_contract,
)

from objective_tree_preview import (
    build_objective_tree_preview_from_decomposition_proposal,
    validate_objective_tree_preview,
)

import objective_tree_application
from objective_tree_application import (
    OBJECTIVE_TREE_APPLICATION_VERSION,
    apply_objective_tree_preview_to_tree,
    format_objective_tree_preview_application_result,
)


# ============================================================
# PROJECT CRANKSHAFT V4.12.3
# OPERATOR-APPROVED OBJECTIVETREE NODE CREATION TESTS
# ============================================================
#
# Purpose:
# - Prove operator-approved preview application creates real ObjectiveTree nodes.
# - Prove edited proposal/preview values become real tree-node values.
# - Prove V4.12.1 metadata is attached to created nodes with actual node IDs.
# - Prove dependency preview refs can be translated into actual objective node refs.
# - Prove duplicate application is rejected without mutation.
#
# Boundary:
# - No UI.
# - No AI call.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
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
        notes="V4.12.3 tree application test proposal.",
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

    proposal.proposal_status = "approved_preview_only"

    return proposal


def build_tree_proposal_preview():
    tree, root = build_sample_tree()
    proposal = build_sample_edited_proposal()

    preview = build_objective_tree_preview_from_decomposition_proposal(
        tree=tree,
        parent_objective_node_id=root.objective_node_id,
        proposal=proposal,
        notes="V4.12.3 application test preview.",
    )

    preview_validation = validate_objective_tree_preview(preview)

    assert preview_validation.is_valid, preview_validation.warning_flags

    return tree, root, proposal, preview


def test_operator_approved_preview_application_creates_tree_nodes() -> None:
    tree, root, proposal, preview = build_tree_proposal_preview()

    tree_before = copy.deepcopy(tree.to_dict())

    result = apply_objective_tree_preview_to_tree(
        tree=tree,
        preview=preview,
        operator_approval_ref="operator_approval_v4_12_3_test_001",
        notes="Operator approved tree node creation for V4.12.3 test.",
    )

    assert result.applied is True
    assert result.created_node_count == len(preview.child_previews)
    assert len(result.created_objective_node_refs) == len(preview.child_previews)
    assert result.tree_validation_valid is True
    assert result.tree_validation_warnings == []

    tree_after = tree.to_dict()

    assert tree_after != tree_before
    assert len(tree.nodes_by_id) == 1 + len(preview.child_previews)

    created_children = tree.get_children(root.objective_node_id)

    assert len(created_children) == len(preview.child_previews)

    created_labels = {
        child.label
        for child in created_children
    }

    assert "Edited Exhibit Goals" in created_labels
    assert "Edited Snack Display Modules" in created_labels

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: operator_approved_preview_application_creates_tree_nodes")
    print(format_objective_tree_preview_application_result(result))
    print()


def test_created_tree_nodes_preserve_edited_preview_fields() -> None:
    tree, root, proposal, preview = build_tree_proposal_preview()

    result = apply_objective_tree_preview_to_tree(
        tree=tree,
        preview=preview,
        operator_approval_ref="operator_approval_v4_12_3_test_002",
    )

    first_preview = preview.child_previews[0]
    first_node_ref = result.preview_node_to_objective_node_ref_map[
        first_preview.preview_node_id
    ]
    first_node = tree.get_node(first_node_ref)

    assert first_node.label == first_preview.label
    assert first_node.description == first_preview.description
    assert first_node.status == OBJECTIVE_NODE_STATUS_PROPOSED
    assert first_node.parent_objective_node_id == root.objective_node_id
    assert first_node.depth == root.depth + 1
    assert first_node.created_by == OBJECTIVE_TREE_APPLICATION_VERSION

    metadata = first_node.metadata[OBJECTIVE_TREE_METADATA_KEY]

    assert metadata["child_label_snapshot"] == first_preview.label
    assert metadata["child_description_snapshot"] == first_preview.description
    assert metadata["child_artifact_target_snapshot"] == first_preview.artifact_target
    assert metadata["child_instructions_snapshot"] == first_preview.instructions
    assert metadata["child_scope_notes_snapshot"] == first_preview.scope_notes
    assert metadata["child_context_policy_notes_snapshot"] == (
        first_preview.context_policy_notes
    )

    print("PASS: created_tree_nodes_preserve_edited_preview_fields")
    print()


def test_created_nodes_have_valid_metadata_with_actual_lineage() -> None:
    tree, root, proposal, preview = build_tree_proposal_preview()

    result = apply_objective_tree_preview_to_tree(
        tree=tree,
        preview=preview,
        operator_approval_ref="operator_approval_v4_12_3_test_003",
    )

    for child_preview in preview.child_previews:
        objective_node_ref = result.preview_node_to_objective_node_ref_map[
            child_preview.preview_node_id
        ]
        node = tree.get_node(objective_node_ref)
        metadata = node.metadata[OBJECTIVE_TREE_METADATA_KEY]

        assert metadata["source_layer"] == "objective_tree"
        assert metadata["creation_method"] == (
            "operator_approved_tree_preview_application"
        )
        assert metadata["created_by"] == OBJECTIVE_TREE_APPLICATION_VERSION
        assert metadata["operator_approved"] is True
        assert metadata["operator_approval_ref"] == (
            "operator_approval_v4_12_3_test_003"
        )
        assert metadata["source_preview_id"] == preview.preview_id
        assert metadata["source_preview_node_id"] == child_preview.preview_node_id
        assert metadata["applied_to_objective_node_id"] == node.objective_node_id

        assert metadata["objective_lineage_refs"] == [
            root.objective_node_id,
            node.objective_node_id,
        ]
        assert metadata["objective_lineage_labels"] == [
            root.label,
            node.label,
        ]

        assert metadata["future_judgment_objective_field_ref"].endswith(
            node.objective_node_id
        )
        assert metadata["future_judgment_lineage_ref"].endswith(
            node.objective_node_id
        )
        assert metadata["future_judgment_context_policy_ref"].endswith(
            node.objective_node_id
        )

        metadata_validation = validate_objective_tree_node_metadata_contract(node)

        assert metadata_validation.is_valid, metadata_validation.warning_flags

    print("PASS: created_nodes_have_valid_metadata_with_actual_lineage")
    print()


def test_dependency_preview_refs_translate_to_created_objective_node_refs() -> None:
    tree, root, proposal, preview = build_tree_proposal_preview()

    result = apply_objective_tree_preview_to_tree(
        tree=tree,
        preview=preview,
        operator_approval_ref="operator_approval_v4_12_3_test_004",
    )

    first_preview = preview.child_previews[0]
    second_preview = preview.child_previews[1]

    first_node_ref = result.preview_node_to_objective_node_ref_map[
        first_preview.preview_node_id
    ]
    second_node_ref = result.preview_node_to_objective_node_ref_map[
        second_preview.preview_node_id
    ]

    second_node = tree.get_node(second_node_ref)
    second_metadata = second_node.metadata[OBJECTIVE_TREE_METADATA_KEY]

    assert second_preview.dependency_preview_node_refs == [
        first_preview.preview_node_id
    ]
    assert second_metadata["dependency_objective_node_refs_snapshot"] == [
        first_node_ref
    ]

    wrapper = second_node.metadata["v4_12_3_tree_application"]

    assert wrapper["dependency_objective_node_refs"] == [first_node_ref]
    assert wrapper["preview_node_id"] == second_preview.preview_node_id

    print("PASS: dependency_preview_refs_translate_to_created_objective_node_refs")
    print()


def test_duplicate_preview_application_is_rejected_without_mutation() -> None:
    tree, root, proposal, preview = build_tree_proposal_preview()

    first_result = apply_objective_tree_preview_to_tree(
        tree=tree,
        preview=preview,
        operator_approval_ref="operator_approval_v4_12_3_test_005a",
    )

    assert first_result.applied is True

    tree_after_first_application = copy.deepcopy(tree.to_dict())

    try:
        apply_objective_tree_preview_to_tree(
            tree=tree,
            preview=preview,
            operator_approval_ref="operator_approval_v4_12_3_test_005b",
        )
    except ValueError as exc:
        assert "already exist under this parent" in str(exc)
    else:
        raise AssertionError("Expected duplicate preview application to be rejected.")

    assert tree.to_dict() == tree_after_first_application

    print("PASS: duplicate_preview_application_is_rejected_without_mutation")
    print()


def test_preview_application_requires_operator_approval_ref_without_mutation() -> None:
    tree, root, proposal, preview = build_tree_proposal_preview()

    tree_before = copy.deepcopy(tree.to_dict())

    try:
        apply_objective_tree_preview_to_tree(
            tree=tree,
            preview=preview,
            operator_approval_ref="",
        )
    except ValueError as exc:
        assert "operator_approval_ref is required" in str(exc)
    else:
        raise AssertionError("Expected missing operator_approval_ref to be rejected.")

    assert tree.to_dict() == tree_before

    print("PASS: preview_application_requires_operator_approval_ref_without_mutation")
    print()


def test_missing_preview_parent_is_rejected_without_mutation() -> None:
    tree, root, proposal, preview = build_tree_proposal_preview()

    del tree.nodes_by_id[root.objective_node_id]
    tree.root_objective_node_id = None

    tree_before = copy.deepcopy(tree.to_dict())

    try:
        apply_objective_tree_preview_to_tree(
            tree=tree,
            preview=preview,
            operator_approval_ref="operator_approval_v4_12_3_test_006",
        )
    except KeyError as exc:
        assert "parent node is missing" in str(exc)
    else:
        raise AssertionError("Expected missing preview parent to be rejected.")

    assert tree.to_dict() == tree_before

    print("PASS: missing_preview_parent_is_rejected_without_mutation")
    print()


def test_v4_12_3_module_preserves_no_runtime_parent_or_topology_boundary() -> None:
    source = inspect.getsource(objective_tree_application)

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
            f"V4.12.3 tree application module should not call {forbidden}"
        )

    print("PASS: v4_12_3_module_preserves_no_runtime_parent_or_topology_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.12.3 OPERATOR-APPROVED OBJECTIVETREE NODE CREATION TESTS")
    print("=" * 80)
    print()

    test_operator_approved_preview_application_creates_tree_nodes()
    test_created_tree_nodes_preserve_edited_preview_fields()
    test_created_nodes_have_valid_metadata_with_actual_lineage()
    test_dependency_preview_refs_translate_to_created_objective_node_refs()
    test_duplicate_preview_application_is_rejected_without_mutation()
    test_preview_application_requires_operator_approval_ref_without_mutation()
    test_missing_preview_parent_is_rejected_without_mutation()
    test_v4_12_3_module_preserves_no_runtime_parent_or_topology_boundary()

    print("=" * 80)
    print("ALL V4.12.3 OPERATOR-APPROVED OBJECTIVETREE NODE CREATION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()