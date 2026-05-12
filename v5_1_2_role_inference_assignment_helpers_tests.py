from __future__ import annotations

import copy
import inspect

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    make_objective_tree,
    validate_objective_tree,
)

import objective_tree_roles
from objective_tree_roles import (
    OBJECTIVE_ROLE_INTEGRATION,
    OBJECTIVE_ROLE_LEAF,
    OBJECTIVE_ROLE_ROOT,
    OBJECTIVE_ROLE_WORKSTREAM,
    OBJECTIVE_TREE_ROLE_METADATA_KEY,
    assign_inferred_objective_tree_role_metadata,
    assign_inferred_objective_tree_roles_for_tree,
    build_and_attach_objective_tree_role_metadata_contract,
    build_inferred_objective_tree_role_metadata_contract,
    format_objective_tree_role_inference_result,
    get_objective_tree_role_metadata_contract,
    infer_objective_structural_role,
    validate_objective_tree_role_metadata_contract,
)


# ============================================================
# PROJECT CRANKSHAFT V5.1.2
# ROLE INFERENCE / ROLE ASSIGNMENT HELPER TESTS
# ============================================================
#
# Purpose:
# - Prove initial objective structural roles can be inferred from tree context.
# - Prove explicit role overrides are preserved.
# - Prove inferred roles can be attached across an ObjectiveTree.
# - Prove this remains metadata/display only with no runtime behavior changes.
#
# Boundary:
# - No UI.
# - No AI call.
# - No ObjectiveTree structural mutation except existing node.metadata role payloads.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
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

    workstream = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Visitor Experience Workstream",
        objective_field_ref="field_child_visitor_experience",
        description="Plan visitor promise, flow, and exhibit experience.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    leaf = tree.add_child_node(
        parent_objective_node_id=workstream.objective_node_id,
        label="Arrival Flow Leaf Task",
        objective_field_ref="field_leaf_arrival_flow",
        description="Define arrival and orientation flow.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    integration = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Final Exhibit Synthesis",
        objective_field_ref="field_child_final_synthesis",
        description="Synthesize lower branch outputs into the final exhibit concept.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    return tree, root, workstream, leaf, integration


def test_role_inference_identifies_root_workstream_leaf_and_integration() -> None:
    tree, root, workstream, leaf, integration = build_sample_tree()

    root_result = infer_objective_structural_role(tree=tree, node=root)
    workstream_result = infer_objective_structural_role(tree=tree, node=workstream)
    leaf_result = infer_objective_structural_role(tree=tree, node=leaf)
    integration_result = infer_objective_structural_role(tree=tree, node=integration)

    assert root_result.inferred_role == OBJECTIVE_ROLE_ROOT
    assert workstream_result.inferred_role == OBJECTIVE_ROLE_WORKSTREAM
    assert leaf_result.inferred_role == OBJECTIVE_ROLE_LEAF
    assert integration_result.inferred_role == OBJECTIVE_ROLE_INTEGRATION

    assert root_result.inferred_from["is_root"] is True
    assert workstream_result.inferred_from["child_count"] == 1
    assert leaf_result.inferred_from["child_count"] == 0
    assert integration_result.inferred_from["has_integration_language"] is True

    print("PASS: role_inference_identifies_root_workstream_leaf_and_integration")
    print(format_objective_tree_role_inference_result(integration_result))
    print()


def test_inferred_role_metadata_can_be_built_and_attached_to_one_node() -> None:
    tree, root, workstream, leaf, integration = build_sample_tree()

    contract = build_inferred_objective_tree_role_metadata_contract(
        tree=tree,
        node=workstream,
    )

    assert contract.role == OBJECTIVE_ROLE_WORKSTREAM
    assert contract.explicit_override is False
    assert contract.role_source == "v5_1_2_role_inference_assignment_helpers"

    result = assign_inferred_objective_tree_role_metadata(
        tree=tree,
        node=workstream,
    )

    assert result.inferred_role == OBJECTIVE_ROLE_WORKSTREAM
    assert result.used_existing_explicit_override is False

    metadata = get_objective_tree_role_metadata_contract(workstream)

    assert metadata["role"] == OBJECTIVE_ROLE_WORKSTREAM
    assert metadata["role_source"] == "v5_1_2_role_inference_assignment_helpers"
    assert metadata["explicit_override"] is False

    validation = validate_objective_tree_role_metadata_contract(workstream)

    assert validation.is_valid, validation.warning_flags

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: inferred_role_metadata_can_be_built_and_attached_to_one_node")
    print(metadata)
    print()


def test_assign_inferred_roles_for_tree_attaches_valid_metadata_to_all_nodes() -> None:
    tree, root, workstream, leaf, integration = build_sample_tree()

    tree_before = copy.deepcopy(tree.to_dict())

    results = assign_inferred_objective_tree_roles_for_tree(tree)

    assert results[root.objective_node_id].inferred_role == OBJECTIVE_ROLE_ROOT
    assert results[workstream.objective_node_id].inferred_role == OBJECTIVE_ROLE_WORKSTREAM
    assert results[leaf.objective_node_id].inferred_role == OBJECTIVE_ROLE_LEAF
    assert results[integration.objective_node_id].inferred_role == OBJECTIVE_ROLE_INTEGRATION

    for node in tree.nodes_by_id.values():
        metadata = get_objective_tree_role_metadata_contract(node)
        validation = validate_objective_tree_role_metadata_contract(node)

        assert metadata, f"Missing role metadata for {node.objective_node_id}"
        assert validation.is_valid, validation.warning_flags

    tree_after = tree.to_dict()

    before_without_role_metadata = copy.deepcopy(tree_before)
    after_without_role_metadata = copy.deepcopy(tree_after)

    for node_id in after_without_role_metadata["nodes_by_id"]:
        after_without_role_metadata["nodes_by_id"][node_id]["metadata"].pop(
            OBJECTIVE_TREE_ROLE_METADATA_KEY,
            None,
        )

    assert before_without_role_metadata == after_without_role_metadata

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: assign_inferred_roles_for_tree_attaches_valid_metadata_to_all_nodes")
    print()


def test_explicit_role_override_is_preserved_during_inference_assignment() -> None:
    tree, root, workstream, leaf, integration = build_sample_tree()

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=workstream,
        role=OBJECTIVE_ROLE_LEAF,
        role_source="operator_manual_override",
        explicit_override=True,
        confidence=1.0,
        rationale="Operator intentionally marks this node as a leaf for testing.",
    )

    metadata_before = copy.deepcopy(
        get_objective_tree_role_metadata_contract(workstream)
    )

    result = assign_inferred_objective_tree_role_metadata(
        tree=tree,
        node=workstream,
        respect_explicit_override=True,
    )

    metadata_after = get_objective_tree_role_metadata_contract(workstream)

    assert result.used_existing_explicit_override is True
    assert result.inferred_role == OBJECTIVE_ROLE_LEAF
    assert metadata_after == metadata_before

    override_ignored_result = assign_inferred_objective_tree_role_metadata(
        tree=tree,
        node=workstream,
        respect_explicit_override=False,
    )

    metadata_replaced = get_objective_tree_role_metadata_contract(workstream)

    assert override_ignored_result.used_existing_explicit_override is False
    assert override_ignored_result.inferred_role == OBJECTIVE_ROLE_WORKSTREAM
    assert metadata_replaced["role"] == OBJECTIVE_ROLE_WORKSTREAM
    assert metadata_replaced["explicit_override"] is False

    print("PASS: explicit_role_override_is_preserved_during_inference_assignment")
    print()


def test_v5_1_2_role_helpers_preserve_no_runtime_or_ui_boundary() -> None:
    source = inspect.getsource(objective_tree_roles)

    forbidden_calls = [
        "create_parent_orchestration_unit",
        "add_child_work_assignment",
        "approve_decomposition_proposal_into_parent_assignments",
        "create_runtime_task",
        "execute_runtime_task_with_microcycle",
        "build_runtime_topology_from_cycle",
        "run_full_cycle",
        "step_once",
        "open_objective_tree_inspector_window",
        "tk.",
        "ttk.",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in source, (
            f"V5.1.2 role helpers should not call or depend on {forbidden}"
        )

    tree, root, workstream, leaf, integration = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    assign_inferred_objective_tree_roles_for_tree(tree)

    tree_after = tree.to_dict()

    before_without_role_metadata = copy.deepcopy(tree_before)
    after_without_role_metadata = copy.deepcopy(tree_after)

    for node_id in after_without_role_metadata["nodes_by_id"]:
        after_without_role_metadata["nodes_by_id"][node_id]["metadata"].pop(
            OBJECTIVE_TREE_ROLE_METADATA_KEY,
            None,
        )

    assert before_without_role_metadata == after_without_role_metadata

    print("PASS: v5_1_2_role_helpers_preserve_no_runtime_or_ui_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.1.2 ROLE INFERENCE / ROLE ASSIGNMENT HELPER TESTS")
    print("=" * 80)
    print()

    test_role_inference_identifies_root_workstream_leaf_and_integration()
    test_inferred_role_metadata_can_be_built_and_attached_to_one_node()
    test_assign_inferred_roles_for_tree_attaches_valid_metadata_to_all_nodes()
    test_explicit_role_override_is_preserved_during_inference_assignment()
    test_v5_1_2_role_helpers_preserve_no_runtime_or_ui_boundary()

    print("=" * 80)
    print("ALL V5.1.2 ROLE INFERENCE / ROLE ASSIGNMENT HELPER TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()