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

from objective_tree_metadata import (
    OBJECTIVE_TREE_METADATA_KEY,
    validate_objective_tree_node_metadata_contract,
)

from objective_tree_preview import (
    build_objective_tree_preview_from_decomposition_proposal,
    validate_objective_tree_preview,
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

from objective_tree_orchestration_linkage import (
    OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY,
    link_parent_orchestration_to_objective_tree,
)

from objective_tree_subdecomposition import (
    request_selected_objective_node_decomposition,
    build_selected_node_subdecomposition_preview,
)

from objective_tree_inspector import (
    inspect_objective_tree_node,
    format_objective_tree_node_inspection_report,
    validate_objective_tree_node_inspection_report,
)

import objective_tree_preview
import objective_tree_application
import objective_tree_orchestration_linkage
import objective_tree_subdecomposition
import objective_tree_inspector


# ============================================================
# PROJECT CRANKSHAFT V4.12.7
# TREE INTEGRATION VALIDATION / SCALE TESTS
# ============================================================
#
# Purpose:
# - Validate the V4.12 chain across multiple layers:
#   proposal -> preview -> tree application -> parent linkage
#   -> selected-node sub-decomposition -> grandchild nodes -> inspector.
#
# Boundary:
# - No UI.
# - No real AI call.
# - No automatic recursive expansion.
# - No ObjectiveTree mutation without explicit preview application.
# - No ParentOrchestrationUnit creation inside tree preview/application/linkage.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No map redraw.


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
                        "Define how visitors enter, orient themselves, and begin "
                        "the extinct-snack exhibit path."
                    ),
                    "instructions": (
                        "Create the arrival and entry-flow sub-objective for the "
                        "Visitor Flow Planning node."
                    ),
                    "artifact_target": "Arrival and entry-flow brief",
                    "scope_notes": (
                        "Immediate sub-objective only. Do not design the full exhibit."
                    ),
                    "dependencies": [],
                    "rationale": "Visitor flow starts with arrival and orientation.",
                    "suggested_order": 1,
                },
                {
                    "label": "Station Sequence and Bottleneck Review",
                    "description": (
                        "Plan visitor movement through compact stations and identify "
                        "likely bottlenecks."
                    ),
                    "instructions": (
                        "Create the station sequence and bottleneck review sub-objective."
                    ),
                    "artifact_target": "Station sequence and bottleneck review",
                    "scope_notes": (
                        "Review station order and traffic flow only; no fabrication."
                    ),
                    "dependencies": ["Arrival and Entry Flow"],
                    "rationale": "Station sequence depends on the arrival-flow assumption.",
                    "suggested_order": 2,
                },
            ],
            "context_policy": (
                "Use the selected node objective, lineage, and explicit constraints only."
            ),
            "revision_policy": (
                "Any deeper decomposition requires a later operator checkpoint."
            ),
            "assumptions": [
                "The exhibit remains small, mobile, and low-cost."
            ],
            "open_questions": [
                "How many visitors should the flow support at once?"
            ],
            "recommended_scope_limits": [
                "Keep this pass to immediate Visitor Flow Planning sub-objectives."
            ],
        }
    )


def build_root_tree():
    tree = make_objective_tree(label="Tiny Mobile Museum Exhibit")

    root = tree.add_root_node(
        label="Tiny Mobile Museum Exhibit",
        objective_field_ref="field_root_snack_museum",
        description="Create a tiny mobile exhibit about extinct snack foods.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    return tree, root


def build_first_level_proposal():
    proposal = build_objective_decomposition_proposal(
        objective_label="Tiny Mobile Museum Exhibit",
        objective_description=(
            "Create a tiny mobile exhibit about extinct snack foods."
        ),
        artifact_target="Tiny mobile extinct-snack museum concept package",
        constraints=(
            "Keep it small, mobile, low-cost, educational, funny, and concept-level. "
            "Do not make it a restaurant, product launch, or novel."
        ),
        notes="V4.12.7 validation/scale top-level proposal.",
    )

    first_child = proposal.proposed_children[0]
    second_child = proposal.proposed_children[1]

    first_child.label = "Exhibit Goals and Visitor Promise"
    first_child.description = (
        "Define audience, tone, purpose, learning goal, humor level, and success criteria."
    )
    first_child.instructions = (
        "Create the exhibit goals and visitor-promise brief."
    )
    first_child.suggested_artifact_target = "Exhibit goals and visitor promise brief"
    first_child.scope_notes = (
        "Do not design station details yet. Establish promise and constraints."
    )
    first_child.context_policy_notes = (
        "Use parent objective and operator constraints only."
    )
    first_child.suggested_dependency_refs = []

    second_child.label = "Visitor Flow Planning"
    second_child.description = (
        "Plan how visitors move through the tiny mobile museum exhibit."
    )
    second_child.instructions = (
        "Plan visitor movement, station order, and practical flow constraints."
    )
    second_child.suggested_artifact_target = "Visitor flow planning artifact"
    second_child.scope_notes = (
        "Focus on movement and bottlenecks, not fabrication."
    )
    second_child.context_policy_notes = (
        "Use the accepted exhibit goals summary when available."
    )
    second_child.suggested_dependency_refs = [first_child.proposed_child_id]

    if len(proposal.dependency_plan.records) > 1:
        proposal.dependency_plan.records[1].depends_on_child_refs = [
            first_child.proposed_child_id
        ]

    proposal.proposal_status = "draft"

    return proposal


def build_first_level_tree_parent_linkage_fixture():
    tree, root = build_root_tree()
    proposal = build_first_level_proposal()

    preview = build_objective_tree_preview_from_decomposition_proposal(
        tree=tree,
        parent_objective_node_id=root.objective_node_id,
        proposal=proposal,
        notes="V4.12.7 first-level preview.",
    )

    preview_validation = validate_objective_tree_preview(preview)

    assert preview_validation.is_valid, preview_validation.warning_flags

    tree_application_result = apply_objective_tree_preview_to_tree(
        tree=tree,
        preview=preview,
        operator_approval_ref="operator_approval_v4_12_7_first_level_tree",
        notes="V4.12.7 first-level tree node creation.",
    )

    parent_approval_result = approve_decomposition_proposal_into_parent_assignments(
        proposal=proposal,
        runtime_target_ref="triad_001",
        operator_note="V4.12.7 parent assignments from same proposal.",
    )

    parent = parent_approval_result.parent_unit

    assert parent is not None

    linkage_result = link_parent_orchestration_to_objective_tree(
        tree=tree,
        parent_unit=parent,
        tree_application_result=tree_application_result,
        parent_approval_result=parent_approval_result,
        notes="V4.12.7 first-level linkage.",
    )

    visitor_flow_node_ref = next(
        node_ref
        for node_ref in tree_application_result.created_objective_node_refs
        if tree.get_node(node_ref).label == "Visitor Flow Planning"
    )

    exhibit_goals_node_ref = next(
        node_ref
        for node_ref in tree_application_result.created_objective_node_refs
        if tree.get_node(node_ref).label == "Exhibit Goals and Visitor Promise"
    )

    return {
        "tree": tree,
        "root": root,
        "proposal": proposal,
        "preview": preview,
        "tree_application_result": tree_application_result,
        "parent_approval_result": parent_approval_result,
        "parent": parent,
        "linkage_result": linkage_result,
        "visitor_flow_node_ref": visitor_flow_node_ref,
        "exhibit_goals_node_ref": exhibit_goals_node_ref,
    }


def apply_selected_node_grandchildren(fixture):
    tree = fixture["tree"]
    visitor_flow_node_ref = fixture["visitor_flow_node_ref"]

    selected_result = request_selected_objective_node_decomposition(
        tree=tree,
        selected_objective_node_id=visitor_flow_node_ref,
        response_provider=fake_selected_node_ai_provider,
        allow_deterministic_fallback=False,
        notes="V4.12.7 selected-node scale test.",
    )

    assert selected_result.is_usable(), selected_result.to_dict()

    selected_preview = build_selected_node_subdecomposition_preview(
        tree=tree,
        selected_objective_node_id=visitor_flow_node_ref,
        proposal=selected_result.proposal,
        notes="V4.12.7 selected-node grandchild preview.",
    )

    selected_preview_validation = validate_objective_tree_preview(selected_preview)

    assert selected_preview_validation.is_valid, selected_preview_validation.warning_flags

    selected_application_result = apply_objective_tree_preview_to_tree(
        tree=tree,
        preview=selected_preview,
        operator_approval_ref="operator_approval_v4_12_7_selected_node",
        notes="V4.12.7 apply selected-node grandchildren.",
    )

    return selected_result, selected_preview, selected_application_result


def test_multilevel_tree_validates_root_child_grandchild_shape() -> None:
    fixture = build_first_level_tree_parent_linkage_fixture()
    tree = fixture["tree"]
    root = fixture["root"]
    visitor_flow_node = tree.get_node(fixture["visitor_flow_node_ref"])

    selected_result, selected_preview, selected_application_result = (
        apply_selected_node_grandchildren(fixture)
    )

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    root_children = tree.get_children(root.objective_node_id)
    visitor_flow_children = tree.get_children(visitor_flow_node.objective_node_id)

    assert len(root_children) >= 2
    assert len(visitor_flow_children) == 2

    grandchild_labels = {
        child.label
        for child in visitor_flow_children
    }

    assert "Arrival and Entry Flow" in grandchild_labels
    assert "Station Sequence and Bottleneck Review" in grandchild_labels

    for grandchild in visitor_flow_children:
        assert grandchild.depth == visitor_flow_node.depth + 1
        assert grandchild.parent_objective_node_id == visitor_flow_node.objective_node_id

    print("PASS: multilevel_tree_validates_root_child_grandchild_shape")
    print()


def test_metadata_continuity_from_proposal_to_tree_to_parent_linkage() -> None:
    fixture = build_first_level_tree_parent_linkage_fixture()

    tree = fixture["tree"]
    proposal = fixture["proposal"]
    tree_application_result = fixture["tree_application_result"]
    parent_approval_result = fixture["parent_approval_result"]
    parent = fixture["parent"]

    for proposed_child_ref, node_ref in (
        tree_application_result.proposed_child_to_objective_node_ref_map.items()
    ):
        node = tree.get_node(node_ref)
        metadata = node.metadata[OBJECTIVE_TREE_METADATA_KEY]

        assert metadata["source_proposal_id"] == proposal.proposal_id
        assert metadata["source_proposed_child_id"] == proposed_child_ref
        assert metadata["applied_to_objective_node_id"] == node.objective_node_id
        assert metadata["linked_parent_orchestration_unit_ref"] == (
            parent.parent_unit_id
        )

        assignment_ref = parent_approval_result.child_ref_map[proposed_child_ref]

        assert assignment_ref in metadata["linked_child_assignment_refs"]

        metadata_validation = validate_objective_tree_node_metadata_contract(node)

        assert metadata_validation.is_valid, metadata_validation.warning_flags

    assert parent.metadata["linked_objective_tree_id"] == tree.tree_id
    assert parent.metadata["linked_objective_node_id"] == fixture["root"].objective_node_id

    print("PASS: metadata_continuity_from_proposal_to_tree_to_parent_linkage")
    print()


def test_parent_dependency_readiness_survives_tree_linkage() -> None:
    fixture = build_first_level_tree_parent_linkage_fixture()

    parent = fixture["parent"]

    parent_validation = validate_parent_orchestration_unit(parent)
    dependency_plan = build_parent_dependency_plan(parent)

    assert parent_validation.is_valid, parent_validation.warning_flags
    assert dependency_plan.dependency_cycles == []

    ready_labels = {
        assignment.label
        for assignment in parent.child_assignments
        if assignment.assignment_id in dependency_plan.ready_assignment_refs
    }

    blocked_labels = {
        assignment.label
        for assignment in parent.child_assignments
        if assignment.assignment_id in dependency_plan.blocked_assignment_refs
    }

    assert "Exhibit Goals and Visitor Promise" in ready_labels
    assert "Visitor Flow Planning" in blocked_labels

    dependent_assignment = next(
        assignment
        for assignment in parent.child_assignments
        if assignment.label == "Visitor Flow Planning"
    )

    assert OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY in dependent_assignment.metadata

    dependency_objective_refs = dependent_assignment.metadata[
        OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY
    ]["dependency_objective_node_refs"]

    assert dependency_objective_refs

    print("PASS: parent_dependency_readiness_survives_tree_linkage")
    print()


def test_selected_node_subdecomposition_is_branch_safe_at_scale() -> None:
    fixture = build_first_level_tree_parent_linkage_fixture()

    tree = fixture["tree"]
    exhibit_goals_node = tree.get_node(fixture["exhibit_goals_node_ref"])
    visitor_flow_node = tree.get_node(fixture["visitor_flow_node_ref"])

    exhibit_goals_children_before = list(exhibit_goals_node.child_objective_node_ids)
    root_children_before = list(fixture["root"].child_objective_node_ids)

    selected_result, selected_preview, selected_application_result = (
        apply_selected_node_grandchildren(fixture)
    )

    exhibit_goals_children_after = list(
        tree.get_node(exhibit_goals_node.objective_node_id).child_objective_node_ids
    )
    root_children_after = list(fixture["root"].child_objective_node_ids)

    assert exhibit_goals_children_after == exhibit_goals_children_before
    assert root_children_after == root_children_before

    visitor_flow_children = tree.get_children(visitor_flow_node.objective_node_id)

    assert len(visitor_flow_children) == 2

    print("PASS: selected_node_subdecomposition_is_branch_safe_at_scale")
    print()


def test_preview_and_failed_application_do_not_mutate_without_explicit_approval() -> None:
    tree, root = build_root_tree()
    proposal = build_first_level_proposal()

    tree_before_preview = copy.deepcopy(tree.to_dict())

    preview = build_objective_tree_preview_from_decomposition_proposal(
        tree=tree,
        parent_objective_node_id=root.objective_node_id,
        proposal=proposal,
        notes="V4.12.7 non-mutating preview check.",
    )

    assert tree.to_dict() == tree_before_preview

    tree_before_failed_application = copy.deepcopy(tree.to_dict())

    try:
        apply_objective_tree_preview_to_tree(
            tree=tree,
            preview=preview,
            operator_approval_ref="",
            notes="This should fail without mutation.",
        )
    except ValueError as exc:
        assert "operator_approval_ref is required" in str(exc)
    else:
        raise AssertionError("Expected missing operator approval ref to fail.")

    assert tree.to_dict() == tree_before_failed_application

    print("PASS: preview_and_failed_application_do_not_mutate_without_explicit_approval")
    print()


def test_inspector_reports_multilevel_and_linked_state() -> None:
    fixture = build_first_level_tree_parent_linkage_fixture()

    tree = fixture["tree"]
    parent = fixture["parent"]

    selected_result, selected_preview, selected_application_result = (
        apply_selected_node_grandchildren(fixture)
    )

    first_grandchild_ref = selected_application_result.created_objective_node_refs[0]

    root_report = inspect_objective_tree_node(
        tree=tree,
        objective_node_id=fixture["root"].objective_node_id,
        parent_unit=parent,
    )
    child_report = inspect_objective_tree_node(
        tree=tree,
        objective_node_id=fixture["visitor_flow_node_ref"],
        parent_unit=parent,
    )
    grandchild_report = inspect_objective_tree_node(
        tree=tree,
        objective_node_id=first_grandchild_ref,
        parent_unit=parent,
    )

    for report in [root_report, child_report, grandchild_report]:
        validation = validate_objective_tree_node_inspection_report(report)
        assert validation.is_valid, validation.warning_flags

    assert root_report.child_node_refs
    assert child_report.linked_parent_orchestration_unit_refs == [
        parent.parent_unit_id
    ]
    assert child_report.linked_child_assignment_refs
    assert grandchild_report.lineage_refs[-1] == first_grandchild_ref
    assert len(grandchild_report.lineage_refs) == 3
    assert grandchild_report.future_judgment_objective_field_ref

    text = format_objective_tree_node_inspection_report(grandchild_report)

    assert "OBJECTIVETREE NODE INSPECTOR" in text
    assert "FUTURE JUDGMENT METADATA" in text
    assert "LINEAGE" in text

    print("PASS: inspector_reports_multilevel_and_linked_state")
    print(text)
    print()


def test_v4_12_integration_modules_preserve_runtime_topology_and_execution_boundary() -> None:
    modules = [
        objective_tree_preview,
        objective_tree_application,
        objective_tree_orchestration_linkage,
        objective_tree_subdecomposition,
        objective_tree_inspector,
    ]

    forbidden_calls = [
        "create_runtime_task",
        "execute_runtime_task_with_microcycle",
        "build_runtime_topology_from_cycle",
        "assign_triad_to_objective_node",
        "run_full_cycle",
        "run_active_scoped_runtime_task",
    ]

    for module in modules:
        source = inspect.getsource(module)

        for forbidden in forbidden_calls:
            assert forbidden not in source, (
                f"{module.__name__} should not call runtime/topology boundary: "
                f"{forbidden}"
            )

    print("PASS: v4_12_integration_modules_preserve_runtime_topology_and_execution_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.12.7 TREE INTEGRATION VALIDATION / SCALE TESTS")
    print("=" * 80)
    print()

    test_multilevel_tree_validates_root_child_grandchild_shape()
    test_metadata_continuity_from_proposal_to_tree_to_parent_linkage()
    test_parent_dependency_readiness_survives_tree_linkage()
    test_selected_node_subdecomposition_is_branch_safe_at_scale()
    test_preview_and_failed_application_do_not_mutate_without_explicit_approval()
    test_inspector_reports_multilevel_and_linked_state()
    test_v4_12_integration_modules_preserve_runtime_topology_and_execution_boundary()

    print("=" * 80)
    print("ALL V4.12.7 TREE INTEGRATION VALIDATION / SCALE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()