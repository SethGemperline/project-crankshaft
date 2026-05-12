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
    OBJECTIVE_ROLE_UNKNOWN,
    OBJECTIVE_ROLE_WORKSTREAM,
    OBJECTIVE_TREE_ROLE_CONTRACT_VERSION,
    OBJECTIVE_TREE_ROLE_METADATA_KEY,
    build_and_attach_objective_tree_role_metadata_contract,
    build_objective_tree_role_metadata_contract,
    attach_objective_tree_role_metadata_contract,
    format_objective_tree_role_metadata_contract,
    get_objective_tree_role_metadata_contract,
    normalize_objective_structural_role,
    validate_objective_tree_role_metadata_contract,
)


# ============================================================
# PROJECT CRANKSHAFT V5.1.1
# OBJECTIVE STRUCTURAL ROLE CONTRACT TESTS
# ============================================================
#
# Purpose:
# - Prove ObjectiveTree nodes can carry conservative structural role metadata.
# - Prove root/integration/workstream/leaf/unknown roles are supported.
# - Prove role metadata survives to_dict serialization.
# - Prove role metadata does not break ObjectiveTree validation.
# - Prove this pass does not create parent orchestration, RuntimeTasks,
#   RuntimeTopology mutation, execution, or UI behavior.
#
# Boundary:
# - No UI.
# - No AI call.
# - No ObjectiveTree structural mutation except existing node.metadata.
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


def test_role_metadata_attaches_to_nodes_and_survives_to_dict() -> None:
    tree, root, workstream, leaf, integration = build_sample_tree()

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=root,
        role=OBJECTIVE_ROLE_ROOT,
        role_source="v5_1_1_test",
        explicit_override=True,
        confidence=1.0,
        rationale="Depth-0 root objective.",
    )

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=workstream,
        role=OBJECTIVE_ROLE_WORKSTREAM,
        role_source="v5_1_1_test",
        explicit_override=True,
        confidence=0.95,
        rationale="Meaningful child objective with its own subtask.",
    )

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=leaf,
        role=OBJECTIVE_ROLE_LEAF,
        role_source="v5_1_1_test",
        explicit_override=True,
        confidence=0.95,
        rationale="Small terminal task under a workstream.",
    )

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=integration,
        role=OBJECTIVE_ROLE_INTEGRATION,
        role_source="v5_1_1_test",
        explicit_override=True,
        confidence=0.9,
        rationale="Node intended to synthesize lower outputs.",
    )

    serialized = tree.to_dict()

    root_metadata = serialized["nodes_by_id"][root.objective_node_id]["metadata"][
        OBJECTIVE_TREE_ROLE_METADATA_KEY
    ]
    workstream_metadata = serialized["nodes_by_id"][workstream.objective_node_id]["metadata"][
        OBJECTIVE_TREE_ROLE_METADATA_KEY
    ]
    leaf_metadata = serialized["nodes_by_id"][leaf.objective_node_id]["metadata"][
        OBJECTIVE_TREE_ROLE_METADATA_KEY
    ]
    integration_metadata = serialized["nodes_by_id"][integration.objective_node_id]["metadata"][
        OBJECTIVE_TREE_ROLE_METADATA_KEY
    ]

    assert root_metadata["role"] == OBJECTIVE_ROLE_ROOT
    assert workstream_metadata["role"] == OBJECTIVE_ROLE_WORKSTREAM
    assert leaf_metadata["role"] == OBJECTIVE_ROLE_LEAF
    assert integration_metadata["role"] == OBJECTIVE_ROLE_INTEGRATION

    assert root_metadata["role_version"] == OBJECTIVE_TREE_ROLE_CONTRACT_VERSION
    assert leaf_metadata["objective_lineage_labels"] == [
        root.label,
        workstream.label,
        leaf.label,
    ]

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: role_metadata_attaches_to_nodes_and_survives_to_dict")
    print(format_objective_tree_role_metadata_contract(leaf))
    print()


def test_role_metadata_validation_and_unknown_role_are_safe() -> None:
    tree, root, workstream, leaf, integration = build_sample_tree()

    missing_validation = validate_objective_tree_role_metadata_contract(leaf)

    assert missing_validation.is_valid is False
    assert "role_metadata_exists" in missing_validation.warning_flags

    unknown_contract = build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=leaf,
        role="not a real role",
        role_source="v5_1_1_test",
        explicit_override=False,
        confidence=0.25,
        rationale="Bad inputs should normalize to unknown.",
    )

    assert unknown_contract.role == OBJECTIVE_ROLE_UNKNOWN

    unknown_validation = validate_objective_tree_role_metadata_contract(leaf)

    assert unknown_validation.is_valid, unknown_validation.warning_flags

    leaf.metadata[OBJECTIVE_TREE_ROLE_METADATA_KEY]["role"] = "bad_manual_role"

    invalid_validation = validate_objective_tree_role_metadata_contract(leaf)

    assert invalid_validation.is_valid is False
    assert "role_is_allowed" in invalid_validation.warning_flags

    print("PASS: role_metadata_validation_and_unknown_role_are_safe")
    print(invalid_validation.to_dict())
    print()


def test_role_normalization_aliases_are_supported() -> None:
    assert normalize_objective_structural_role("Root Objective") == OBJECTIVE_ROLE_ROOT
    assert normalize_objective_structural_role("synthesis") == OBJECTIVE_ROLE_INTEGRATION
    assert normalize_objective_structural_role("work stream") == OBJECTIVE_ROLE_WORKSTREAM
    assert normalize_objective_structural_role("leaf task") == OBJECTIVE_ROLE_LEAF
    assert normalize_objective_structural_role("blah blah") == OBJECTIVE_ROLE_UNKNOWN

    print("PASS: role_normalization_aliases_are_supported")
    print()


def test_role_metadata_can_be_built_then_attached_explicitly() -> None:
    tree, root, workstream, leaf, integration = build_sample_tree()

    contract = build_objective_tree_role_metadata_contract(
        tree=tree,
        node=workstream,
        role=OBJECTIVE_ROLE_WORKSTREAM,
        role_source="v5_1_1_test_manual_attach",
        explicit_override=True,
        confidence=0.8,
        rationale="Manual build/attach path should work.",
        inferred_from={
            "test_reason": "manual contract construction",
        },
        notes="V5.1.1 smoke test contract.",
    )

    attach_objective_tree_role_metadata_contract(
        workstream,
        contract,
    )

    metadata = get_objective_tree_role_metadata_contract(workstream)

    assert metadata["role"] == OBJECTIVE_ROLE_WORKSTREAM
    assert metadata["role_source"] == "v5_1_1_test_manual_attach"
    assert metadata["inferred_from"]["test_reason"] == "manual contract construction"
    assert metadata["inferred_from"]["node_depth"] == workstream.depth
    assert metadata["inferred_from"]["child_count"] == len(
        workstream.child_objective_node_ids
    )

    validation = validate_objective_tree_role_metadata_contract(workstream)

    assert validation.is_valid, validation.warning_flags

    print("PASS: role_metadata_can_be_built_then_attached_explicitly")
    print(format_objective_tree_role_metadata_contract(workstream))
    print()


def test_v5_1_1_module_preserves_no_runtime_or_parent_mutation_boundary() -> None:
    source = inspect.getsource(objective_tree_roles)

    forbidden_runtime_calls = [
        "create_parent_orchestration_unit",
        "add_child_work_assignment",
        "approve_decomposition_proposal_into_parent_assignments",
        "create_runtime_task",
        "execute_runtime_task_with_microcycle",
        "build_runtime_topology_from_cycle",
        "assign_triad_to_objective_node",
        "run_full_cycle",
        "step_once",
    ]

    for forbidden in forbidden_runtime_calls:
        assert forbidden not in source, (
            f"V5.1.1 role module should not call {forbidden}"
        )

    tree, root, workstream, leaf, integration = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=workstream,
        role=OBJECTIVE_ROLE_WORKSTREAM,
        role_source="v5_1_1_boundary_test",
    )

    tree_after = tree.to_dict()

    before_without_role_metadata = copy.deepcopy(tree_before)
    after_without_role_metadata = copy.deepcopy(tree_after)

    before_without_role_metadata["nodes_by_id"][workstream.objective_node_id][
        "metadata"
    ] = {}
    after_without_role_metadata["nodes_by_id"][workstream.objective_node_id][
        "metadata"
    ] = {}

    assert before_without_role_metadata == after_without_role_metadata

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: v5_1_1_module_preserves_no_runtime_or_parent_mutation_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.1.1 OBJECTIVE STRUCTURAL ROLE CONTRACT TESTS")
    print("=" * 80)
    print()

    test_role_metadata_attaches_to_nodes_and_survives_to_dict()
    test_role_metadata_validation_and_unknown_role_are_safe()
    test_role_normalization_aliases_are_supported()
    test_role_metadata_can_be_built_then_attached_explicitly()
    test_v5_1_1_module_preserves_no_runtime_or_parent_mutation_boundary()

    print("=" * 80)
    print("ALL V5.1.1 OBJECTIVE STRUCTURAL ROLE CONTRACT TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()