from __future__ import annotations

import copy
import inspect
import json

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    make_objective_tree,
    validate_objective_tree,
)

from objective_decomposer import (
    build_objective_decomposition_proposal,
)

from objective_tree_preview import (
    build_objective_tree_preview_from_decomposition_proposal,
    validate_objective_tree_preview,
)

from objective_tree_application import (
    apply_objective_tree_preview_to_tree,
)

import objective_tree_subdecomposition
from objective_tree_subdecomposition import (
    build_selected_node_decomposition_input_bundle,
    request_selected_objective_node_decomposition,
    build_selected_node_subdecomposition_preview,
    format_selected_objective_node_decomposition_result,
)


# ============================================================
# PROJECT CRANKSHAFT V4.12.5
# SELECTED-NODE SUB-DECOMPOSITION TESTS
# ============================================================
#
# Purpose:
# - Prove an existing ObjectiveTree child node can be decomposed independently.
# - Prove selected-node proposals target the selected node, not the whole tree.
# - Prove selected-node preview/application creates grandchild nodes under the
#   selected node.
# - Prove root-level proposal path still works.
# - Prove sibling branches are not unintentionally mutated.
#
# Boundary:
# - No UI.
# - No automatic recursive expansion.
# - No AI-created deep tree in one uncontrolled pass.
# - No automatic ObjectiveTree mutation during proposal generation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.


def fake_selected_node_ai_provider(prompt: str, schema: dict) -> str:
    assert "Visitor Flow Planning" in prompt
    assert "Decompose only the selected objective node" in prompt
    assert "children" in schema["properties"]

    return json.dumps(
        {
            "children": [
                {
                    "label": "Arrival and Entry Flow",
                    "description": (
                        "Define how visitors enter the mobile exhibit, understand the "
                        "first prompt, and begin the snack-history path."
                    ),
                    "instructions": (
                        "Create the arrival and entry-flow sub-objective for the "
                        "Visitor Flow Planning node."
                    ),
                    "artifact_target": "Arrival and entry-flow brief",
                    "scope_notes": "Immediate sub-objective only; do not design all exhibit stations.",
                    "dependencies": [],
                    "rationale": "Visitor flow starts with entry and orientation.",
                    "suggested_order": 1,
                },
                {
                    "label": "Station Sequence and Bottleneck Review",
                    "description": (
                        "Plan the order of visitor movement through compact display stations "
                        "and identify likely bottlenecks."
                    ),
                    "instructions": (
                        "Create the station-sequence and bottleneck-review sub-objective "
                        "using the entry-flow brief."
                    ),
                    "artifact_target": "Station sequence and bottleneck review",
                    "scope_notes": "Review flow only; do not create fabrication plans.",
                    "dependencies": ["Arrival and Entry Flow"],
                    "rationale": "Station order depends on the entry-flow assumption.",
                    "suggested_order": 2,
                },
            ],
            "context_policy": (
                "Use the selected node objective, lineage, and explicit constraints only."
            ),
            "revision_policy": (
                "Any deeper sub-decomposition requires a later operator checkpoint."
            ),
            "assumptions": [
                "The exhibit is small and mobile."
            ],
            "open_questions": [
                "How many visitors should the flow support at once?"
            ],
            "recommended_scope_limits": [
                "Keep this to immediate Visitor Flow Planning sub-objectives."
            ],
        }
    )


def fake_root_ai_provider(prompt: str, schema: dict) -> str:
    assert "Tiny Mobile Museum Exhibit" in prompt
    assert "children" in schema["properties"]

    return json.dumps(
        {
            "children": [
                {
                    "label": "Root-Level Exhibit Goals",
                    "description": "Define root-level exhibit goals.",
                    "instructions": "Create root-level goals.",
                    "artifact_target": "Root goals artifact",
                    "scope_notes": "Root-level child only.",
                    "dependencies": [],
                    "rationale": "Goals come first.",
                    "suggested_order": 1,
                }
            ],
            "context_policy": "Use root objective only.",
            "revision_policy": "Operator approval required.",
        }
    )


def build_base_tree_with_first_level_children():
    tree = make_objective_tree(label="Tiny Mobile Museum Exhibit")

    root = tree.add_root_node(
        label="Tiny Mobile Museum Exhibit",
        objective_field_ref="field_root_snack_museum",
        description="Create a tiny mobile exhibit about extinct snack foods.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    first_level_proposal = build_objective_decomposition_proposal(
        objective_label="Tiny Mobile Museum Exhibit",
        objective_description="Create a tiny mobile exhibit about extinct snack foods.",
        artifact_target="Exhibit concept package",
        constraints="Keep it small, mobile, low-cost, educational, and funny.",
        notes="V4.12.5 base tree first-level proposal.",
    )

    first_level_proposal.proposed_children[0].label = "Visitor Flow Planning"
    first_level_proposal.proposed_children[0].description = (
        "Plan how visitors move through the tiny mobile museum exhibit."
    )
    first_level_proposal.proposed_children[0].instructions = (
        "Plan visitor movement and review flow constraints."
    )
    first_level_proposal.proposed_children[0].suggested_artifact_target = (
        "Visitor flow planning artifact"
    )

    first_level_proposal.proposed_children[1].label = "Snack Display Content"
    first_level_proposal.proposed_children[1].description = (
        "Plan snack-history display content and labels."
    )
    first_level_proposal.proposed_children[1].instructions = (
        "Plan display content for extinct snack foods."
    )
    first_level_proposal.proposed_children[1].suggested_artifact_target = (
        "Snack display content artifact"
    )

    first_level_preview = build_objective_tree_preview_from_decomposition_proposal(
        tree=tree,
        parent_objective_node_id=root.objective_node_id,
        proposal=first_level_proposal,
        notes="Create first-level children for V4.12.5 fixture.",
    )

    first_level_result = apply_objective_tree_preview_to_tree(
        tree=tree,
        preview=first_level_preview,
        operator_approval_ref="operator_approval_v4_12_5_first_level",
        notes="Applied first-level children for selected-node test fixture.",
    )

    visitor_flow_node_ref = next(
        node_ref
        for node_ref in first_level_result.created_objective_node_refs
        if tree.get_node(node_ref).label == "Visitor Flow Planning"
    )

    sibling_node_ref = next(
        node_ref
        for node_ref in first_level_result.created_objective_node_refs
        if tree.get_node(node_ref).label == "Snack Display Content"
    )

    return tree, root, tree.get_node(visitor_flow_node_ref), tree.get_node(sibling_node_ref)


def test_selected_node_input_bundle_targets_selected_node_only() -> None:
    tree, root, selected_node, sibling_node = build_base_tree_with_first_level_children()

    bundle = build_selected_node_decomposition_input_bundle(
        tree=tree,
        selected_objective_node_id=selected_node.objective_node_id,
        operator_notes="Focus only on visitor flow sub-objectives.",
    )

    assert bundle.objective_label == selected_node.label
    assert selected_node.objective_node_id in bundle.objective_description
    assert "Decompose only the selected objective node" in bundle.objective_description
    assert "Do not decompose the entire project tree" in bundle.objective_description
    assert "Tiny Mobile Museum Exhibit -> Visitor Flow Planning" in (
        bundle.objective_description
    )
    assert "Do not rewrite sibling branches" in bundle.constraints
    assert sibling_node.label not in bundle.objective_label

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: selected_node_input_bundle_targets_selected_node_only")
    print(bundle.to_dict())
    print()


def test_selected_node_ai_proposal_is_independent_and_non_mutating() -> None:
    tree, root, selected_node, sibling_node = build_base_tree_with_first_level_children()

    tree_before = copy.deepcopy(tree.to_dict())

    result = request_selected_objective_node_decomposition(
        tree=tree,
        selected_objective_node_id=selected_node.objective_node_id,
        response_provider=fake_selected_node_ai_provider,
        allow_deterministic_fallback=False,
        operator_notes="Create immediate sub-objectives for visitor flow only.",
        notes="V4.12.5 selected-node fake AI test.",
    )

    assert result.is_usable(), format_selected_objective_node_decomposition_result(result)
    assert result.source == "selected_node_ai_adapter"
    assert result.used_ai_provider is True
    assert result.used_fallback is False
    assert result.proposal is not None
    assert result.proposal.source_objective_label == selected_node.label
    assert len(result.proposal.proposed_children) == 2

    labels = {
        child.label
        for child in result.proposal.proposed_children
    }

    assert "Arrival and Entry Flow" in labels
    assert "Station Sequence and Bottleneck Review" in labels

    assert tree.to_dict() == tree_before

    print("PASS: selected_node_ai_proposal_is_independent_and_non_mutating")
    print(format_selected_objective_node_decomposition_result(result))
    print()


def test_selected_node_preview_and_application_create_grandchildren_under_selected_node() -> None:
    tree, root, selected_node, sibling_node = build_base_tree_with_first_level_children()

    result = request_selected_objective_node_decomposition(
        tree=tree,
        selected_objective_node_id=selected_node.objective_node_id,
        response_provider=fake_selected_node_ai_provider,
        allow_deterministic_fallback=False,
        notes="V4.12.5 selected-node preview/application test.",
    )

    preview = build_selected_node_subdecomposition_preview(
        tree=tree,
        selected_objective_node_id=selected_node.objective_node_id,
        proposal=result.proposal,
        notes="Preview subchildren under selected Visitor Flow Planning node.",
    )

    preview_validation = validate_objective_tree_preview(preview)

    assert preview_validation.is_valid, preview_validation.warning_flags
    assert preview.source_parent_node_id == selected_node.objective_node_id

    tree_before_apply = copy.deepcopy(tree.to_dict())
    sibling_children_before = list(sibling_node.child_objective_node_ids)

    application_result = apply_objective_tree_preview_to_tree(
        tree=tree,
        preview=preview,
        operator_approval_ref="operator_approval_v4_12_5_selected_node",
        notes="Apply selected-node subchildren as grandchildren.",
    )

    assert application_result.created_node_count == 2
    assert tree.to_dict() != tree_before_apply

    selected_children = tree.get_children(selected_node.objective_node_id)
    sibling_children_after = list(tree.get_node(sibling_node.objective_node_id).child_objective_node_ids)

    assert len(selected_children) == 2
    assert sibling_children_after == sibling_children_before

    grandchild_labels = {
        child.label
        for child in selected_children
    }

    assert "Arrival and Entry Flow" in grandchild_labels
    assert "Station Sequence and Bottleneck Review" in grandchild_labels

    for grandchild in selected_children:
        assert grandchild.depth == selected_node.depth + 1
        assert grandchild.parent_objective_node_id == selected_node.objective_node_id

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: selected_node_preview_and_application_create_grandchildren_under_selected_node")
    print()


def test_root_level_selected_node_path_still_works() -> None:
    tree, root, selected_node, sibling_node = build_base_tree_with_first_level_children()

    result = request_selected_objective_node_decomposition(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
        response_provider=fake_root_ai_provider,
        allow_deterministic_fallback=False,
        notes="V4.12.5 root-selected path test.",
    )

    assert result.is_usable()
    assert result.proposal.source_objective_label == root.label

    preview = build_selected_node_subdecomposition_preview(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
        proposal=result.proposal,
    )

    assert preview.source_parent_node_id == root.objective_node_id
    assert preview.source_parent_depth == root.depth
    assert preview.child_previews[0].depth == root.depth + 1

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: root_level_selected_node_path_still_works")
    print()


def test_no_provider_selected_node_deterministic_fallback_is_visible_and_non_mutating() -> None:
    tree, root, selected_node, sibling_node = build_base_tree_with_first_level_children()

    tree_before = copy.deepcopy(tree.to_dict())

    result = request_selected_objective_node_decomposition(
        tree=tree,
        selected_objective_node_id=selected_node.objective_node_id,
        response_provider=None,
        notes="V4.12.5 no-provider fallback test.",
    )

    assert result.is_usable()
    assert result.source == "selected_node_deterministic_fallback"
    assert result.used_ai_provider is False
    assert result.used_fallback is True
    assert "No AI decomposition provider configured" in result.message
    assert result.proposal.source_objective_label == selected_node.label
    assert result.proposal.created_by == "v4_12_5_selected_node_deterministic_fallback"

    assert tree.to_dict() == tree_before

    print("PASS: no_provider_selected_node_deterministic_fallback_is_visible_and_non_mutating")
    print(format_selected_objective_node_decomposition_result(result))
    print()


def test_missing_selected_node_is_rejected_without_mutation() -> None:
    tree, root, selected_node, sibling_node = build_base_tree_with_first_level_children()

    tree_before = copy.deepcopy(tree.to_dict())

    try:
        request_selected_objective_node_decomposition(
            tree=tree,
            selected_objective_node_id="missing_selected_node",
            response_provider=fake_selected_node_ai_provider,
        )
    except KeyError as exc:
        assert "Selected objective node not found" in str(exc)
    else:
        raise AssertionError("Expected missing selected node to be rejected.")

    assert tree.to_dict() == tree_before

    print("PASS: missing_selected_node_is_rejected_without_mutation")
    print()


def test_v4_12_5_module_preserves_no_runtime_parent_or_topology_boundary() -> None:
    source = inspect.getsource(objective_tree_subdecomposition)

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
            f"V4.12.5 selected-node module should not call or mutate via {forbidden}"
        )

    print("PASS: v4_12_5_module_preserves_no_runtime_parent_or_topology_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.12.5 SELECTED-NODE SUB-DECOMPOSITION TESTS")
    print("=" * 80)
    print()

    test_selected_node_input_bundle_targets_selected_node_only()
    test_selected_node_ai_proposal_is_independent_and_non_mutating()
    test_selected_node_preview_and_application_create_grandchildren_under_selected_node()
    test_root_level_selected_node_path_still_works()
    test_no_provider_selected_node_deterministic_fallback_is_visible_and_non_mutating()
    test_missing_selected_node_is_rejected_without_mutation()
    test_v4_12_5_module_preserves_no_runtime_parent_or_topology_boundary()

    print("=" * 80)
    print("ALL V4.12.5 SELECTED-NODE SUB-DECOMPOSITION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()