from __future__ import annotations

import copy
import inspect

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    ObjectiveTreeNode,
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

import objective_tree_preview
from objective_tree_preview import (
    OBJECTIVE_TREE_PREVIEW_VERSION,
    build_objective_tree_preview_from_decomposition_proposal,
    format_objective_tree_preview,
    validate_objective_tree_preview,
)


# ============================================================
# PROJECT CRANKSHAFT V4.12.2
# PROPOSAL -> OBJECTIVETREE PREVIEW TESTS
# ============================================================
#
# Purpose:
# - Prove an edited ObjectiveDecompositionProposal can become a non-mutating
#   ObjectiveTree preview.
# - Prove preview children preserve labels, descriptions, depth, parent refs,
#   dependency hints, and V4.12.1 metadata previews.
# - Prove preview does not mutate live ObjectiveTree, ParentOrchestration,
#   RuntimeTasks, RuntimeTopology, execution, or map state.
#
# Boundary:
# - No UI.
# - No AI call.
# - No ObjectiveTree node creation.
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
        notes="V4.12.2 preview test proposal.",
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


def metadata_preview_as_fake_node(child_preview) -> ObjectiveTreeNode:
    return ObjectiveTreeNode(
        objective_node_id=child_preview.preview_node_id,
        label=child_preview.label,
        description=child_preview.description,
        parent_objective_node_id=child_preview.parent_objective_node_id,
        depth=child_preview.depth,
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
        metadata={
            OBJECTIVE_TREE_METADATA_KEY: child_preview.metadata_preview,
        },
    )


def test_preview_builds_from_edited_proposal_without_mutating_tree() -> None:
    tree, root = build_sample_tree()
    proposal = build_sample_edited_proposal()

    tree_before = copy.deepcopy(tree.to_dict())

    preview = build_objective_tree_preview_from_decomposition_proposal(
        tree=tree,
        parent_objective_node_id=root.objective_node_id,
        proposal=proposal,
        notes="V4.12.2 non-mutating preview test.",
    )

    tree_after = tree.to_dict()

    assert tree_after == tree_before

    validation = validate_objective_tree_preview(preview)

    assert validation.is_valid, validation.warning_flags
    assert preview.preview_version == OBJECTIVE_TREE_PREVIEW_VERSION
    assert preview.source_tree_id == tree.tree_id
    assert preview.source_parent_node_id == root.objective_node_id
    assert preview.source_parent_depth == root.depth
    assert preview.source_proposal_id == proposal.proposal_id
    assert len(preview.child_previews) == len(proposal.proposed_children)

    labels = {
        child.label
        for child in preview.child_previews
    }

    assert "Edited Exhibit Goals" in labels
    assert "Edited Snack Display Modules" in labels

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: preview_builds_from_edited_proposal_without_mutating_tree")
    print(format_objective_tree_preview(preview))
    print()


def test_preview_children_preserve_parent_depth_and_proposal_fields() -> None:
    tree, root = build_sample_tree()
    proposal = build_sample_edited_proposal()

    preview = build_objective_tree_preview_from_decomposition_proposal(
        tree=tree,
        parent_objective_node_id=root.objective_node_id,
        proposal=proposal,
    )

    first_preview = preview.child_previews[0]
    second_preview = preview.child_previews[1]

    assert first_preview.parent_objective_node_id == root.objective_node_id
    assert second_preview.parent_objective_node_id == root.objective_node_id

    assert first_preview.depth == root.depth + 1
    assert second_preview.depth == root.depth + 1

    assert first_preview.label == proposal.proposed_children[0].label
    assert first_preview.description == proposal.proposed_children[0].description
    assert first_preview.instructions == proposal.proposed_children[0].instructions
    assert first_preview.artifact_target == (
        proposal.proposed_children[0].suggested_artifact_target
    )
    assert first_preview.scope_notes == proposal.proposed_children[0].scope_notes
    assert first_preview.context_policy_notes == (
        proposal.proposed_children[0].context_policy_notes
    )

    assert second_preview.label == proposal.proposed_children[1].label
    assert second_preview.description == proposal.proposed_children[1].description
    assert second_preview.instructions == proposal.proposed_children[1].instructions

    print("PASS: preview_children_preserve_parent_depth_and_proposal_fields")
    print()


def test_preview_dependency_hints_map_proposed_child_refs_to_preview_node_refs() -> None:
    tree, root = build_sample_tree()
    proposal = build_sample_edited_proposal()

    first_child = proposal.proposed_children[0]
    second_child = proposal.proposed_children[1]

    preview = build_objective_tree_preview_from_decomposition_proposal(
        tree=tree,
        parent_objective_node_id=root.objective_node_id,
        proposal=proposal,
    )

    first_preview_ref = preview.source_child_to_preview_node_ref_map[
        first_child.proposed_child_id
    ]
    second_preview = next(
        child
        for child in preview.child_previews
        if child.source_proposed_child_id == second_child.proposed_child_id
    )

    assert second_preview.dependency_proposed_child_refs == [
        first_child.proposed_child_id
    ]
    assert second_preview.dependency_preview_node_refs == [
        first_preview_ref
    ]

    print("PASS: preview_dependency_hints_map_proposed_child_refs_to_preview_node_refs")
    print(format_objective_tree_preview(preview))
    print()


def test_preview_metadata_contract_is_judgment_ready_and_validatable() -> None:
    tree, root = build_sample_tree()
    proposal = build_sample_edited_proposal()

    preview = build_objective_tree_preview_from_decomposition_proposal(
        tree=tree,
        parent_objective_node_id=root.objective_node_id,
        proposal=proposal,
    )

    for child_preview in preview.child_previews:
        metadata = child_preview.metadata_preview

        assert metadata["source_layer"] == "objective_tree_preview"
        assert metadata["source_proposal_id"] == proposal.proposal_id
        assert metadata["source_proposed_child_id"] == (
            child_preview.source_proposed_child_id
        )
        assert metadata["parent_objective_node_id"] == root.objective_node_id
        assert metadata["objective_lineage_refs"][-1] == child_preview.preview_node_id
        assert metadata["objective_lineage_labels"][-1] == child_preview.label
        assert metadata["future_judgment_objective_field_ref"]
        assert metadata["future_judgment_lineage_ref"]
        assert metadata["future_judgment_context_policy_ref"]
        assert "No Judgment control" in metadata["judgment_metadata_notes"]

        fake_node = metadata_preview_as_fake_node(child_preview)
        metadata_validation = validate_objective_tree_node_metadata_contract(
            fake_node
        )

        assert metadata_validation.is_valid, metadata_validation.warning_flags

    print("PASS: preview_metadata_contract_is_judgment_ready_and_validatable")
    print()


def test_preview_rejects_missing_parent_node_without_tree_mutation() -> None:
    tree, root = build_sample_tree()
    proposal = build_sample_edited_proposal()

    tree_before = copy.deepcopy(tree.to_dict())

    try:
        build_objective_tree_preview_from_decomposition_proposal(
            tree=tree,
            parent_objective_node_id="missing_parent_objective_node",
            proposal=proposal,
        )
    except KeyError as exc:
        assert "missing objective node" in str(exc)
    else:
        raise AssertionError("Expected KeyError for missing parent objective node.")

    assert tree.to_dict() == tree_before

    print("PASS: preview_rejects_missing_parent_node_without_tree_mutation")
    print()


def test_v4_12_2_module_preserves_no_runtime_parent_or_topology_boundary() -> None:
    source = inspect.getsource(objective_tree_preview)

    forbidden_runtime_calls = [
        "create_parent_orchestration_unit",
        "add_child_work_assignment",
        "approve_decomposition_proposal_into_parent_assignments",
        "create_runtime_task",
        "execute_runtime_task_with_microcycle",
        "build_runtime_topology_from_cycle",
        "assign_triad_to_objective_node",
        ".add_child_node(",
        ".add_root_node(",
        "tree.nodes_by_id[",
        "child_objective_node_ids.append",
    ]

    for forbidden in forbidden_runtime_calls:
        assert forbidden not in source, (
            f"V4.12.2 preview module should not call or mutate via {forbidden}"
        )

    print("PASS: v4_12_2_module_preserves_no_runtime_parent_or_topology_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.12.2 PROPOSAL -> OBJECTIVETREE PREVIEW TESTS")
    print("=" * 80)
    print()

    test_preview_builds_from_edited_proposal_without_mutating_tree()
    test_preview_children_preserve_parent_depth_and_proposal_fields()
    test_preview_dependency_hints_map_proposed_child_refs_to_preview_node_refs()
    test_preview_metadata_contract_is_judgment_ready_and_validatable()
    test_preview_rejects_missing_parent_node_without_tree_mutation()
    test_v4_12_2_module_preserves_no_runtime_parent_or_topology_boundary()

    print("=" * 80)
    print("ALL V4.12.2 PROPOSAL -> OBJECTIVETREE PREVIEW TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()