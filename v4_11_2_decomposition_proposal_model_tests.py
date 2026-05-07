from __future__ import annotations

import copy

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    make_objective_tree,
)

from parent_orchestration import (
    create_parent_orchestration_unit,
)

from objective_decomposer import (
    DECOMPOSITION_PROPOSAL_VERSION,
    DecompositionContextPolicy,
    DecompositionDependencyPlan,
    DecompositionRevisionPolicy,
    build_objective_decomposition_proposal,
    format_decomposition_proposal_validation_result,
    format_objective_decomposition_proposal,
    validate_decomposition_proposal_model,
)


# ============================================================
# PROJECT CRANKSHAFT V4.11.2
# DECOMPOSITION PROPOSAL DATA MODEL TESTS
# ============================================================
#
# Purpose:
# - Prove decomposition proposals can represent proposed children,
#   dependency plans, context policy, and revision policy.
# - Prove proposals remain draft/reviewable objects.
# - Prove proposal creation does not mutate ObjectiveTree.
# - Prove proposal creation does not create or mutate ParentOrchestrationUnit.
# - Prove proposal creation does not create RuntimeTasks or RuntimeTopology.
#
# Boundary:
# - No proposal generator calibration yet.
# - No approval bridge into ParentOrchestrationUnit yet.
# - No live child assignment creation.
# - No RuntimeTask creation.
# - No ObjectiveTree mutation.
# - No UI wiring.


FORBIDDEN_OLD_STORY_TERMS = [
    "lost key",
    "memory key",
    "hidden histories",
    "rival houses",
    "archive-city",
    "grand archive",
    "house mourn",
    "mournshroud",
    "kaelen",
    "vareth",
    "veyra",
    "echo-memory",
]


def assert_no_old_story_leak(text: str, *, label: str) -> None:
    lowered = text.lower()

    found = [
        term
        for term in FORBIDDEN_OLD_STORY_TERMS
        if term in lowered
    ]

    assert not found, (
        f"{label}: found old story/canon leakage: {found}\n\n{text}"
    )


def build_sample_tree():
    tree = make_objective_tree(label="Build Backyard Waterslide Concept")

    root = tree.add_root_node(
        label="Build Backyard Waterslide Concept",
        objective_field_ref="field_root_backyard_waterslide",
        description=(
            "Create a practical backyard waterslide concept with constraints, "
            "safety notes, materials, and review criteria."
        ),
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    return tree, root


def build_waterslide_proposal():
    return build_objective_decomposition_proposal(
        objective_label="Build a Backyard Waterslide Concept",
        objective_description=(
            "Create a practical backyard waterslide concept for a family summer "
            "project. Include layout, safety, materials, setup steps, and review criteria."
        ),
        artifact_target="Backyard waterslide concept plan",
        constraints=(
            "Keep it realistic, temporary, low-cost, and safe. Do not design a "
            "commercial waterpark or unsafe ramp."
        ),
        notes="V4.11.2 data model test proposal.",
    )


def test_create_v4_11_2_proposal_model_with_policy_records() -> None:
    proposal = build_waterslide_proposal()

    assert proposal.proposal_id
    assert proposal.proposal_status == "draft"
    assert proposal.proposal_version == DECOMPOSITION_PROPOSAL_VERSION
    assert proposal.created_by == "objective_decomposer_v4_11_2"

    assert proposal.proposed_children
    assert isinstance(proposal.dependency_plan, DecompositionDependencyPlan)
    assert isinstance(proposal.context_policy, DecompositionContextPolicy)
    assert isinstance(proposal.revision_policy, DecompositionRevisionPolicy)

    for child in proposal.proposed_children:
        assert child.proposed_child_id
        assert child.label
        assert child.description
        assert child.instructions
        assert child.scope_notes
        assert child.suggested_runtime_target_ref == "triad_001"
        assert child.context_policy_notes
        assert child.proposal_version == DECOMPOSITION_PROPOSAL_VERSION

    validation = validate_decomposition_proposal_model(proposal)

    assert validation.is_valid, (
        f"Expected valid V4.11.2 proposal model, warnings={validation.warning_flags}"
    )

    text = format_objective_decomposition_proposal(proposal)

    assert "DECOMPOSITION DEPENDENCY PLAN" in text
    assert "DECOMPOSITION CONTEXT POLICY" in text
    assert "DECOMPOSITION REVISION POLICY" in text
    assert "Backyard Waterslide" in text or "backyard waterslide" in text.lower()

    assert_no_old_story_leak(
        text,
        label="create_v4_11_2_proposal_model_with_policy_records",
    )

    print("PASS: create_v4_11_2_proposal_model_with_policy_records")
    print(format_decomposition_proposal_validation_result(validation))
    print()


def test_proposal_can_represent_dependencies_without_cycles() -> None:
    proposal = build_waterslide_proposal()

    child_refs = {
        child.proposed_child_id
        for child in proposal.proposed_children
    }

    assert proposal.dependency_plan.records

    for record in proposal.dependency_plan.records:
        assert record.dependent_child_ref in child_refs
        assert record.dependent_child_ref not in record.depends_on_child_refs

        for dependency_ref in record.depends_on_child_refs:
            assert dependency_ref in child_refs

    children_with_dependencies = [
        child
        for child in proposal.proposed_children
        if child.suggested_dependency_refs
    ]

    assert children_with_dependencies, (
        "Expected at least one proposed child to carry suggested dependency refs."
    )

    validation = validate_decomposition_proposal_model(proposal)

    assert validation.is_valid, (
        f"Expected valid dependency model, warnings={validation.warning_flags}"
    )

    print("PASS: proposal_can_represent_dependencies_without_cycles")
    print(format_decomposition_proposal_validation_result(validation))
    print()


def test_revision_policy_is_separate_from_dependency_plan() -> None:
    proposal = build_waterslide_proposal()

    assert proposal.revision_policy.revision_loops_create_hard_dependencies is False
    assert (
        proposal.revision_policy.revision_recommendations_require_operator_approval
        is True
    )
    assert (
        proposal.revision_policy.accepted_canon_not_overwritten_automatically
        is True
    )

    assert proposal.dependency_plan.revision_loops_are_followups is True
    assert proposal.dependency_plan.allow_dependency_cycles is False

    formatted = format_objective_decomposition_proposal(proposal)

    assert "Revision Loops Create Hard Dependencies: False" in formatted
    assert "Revision Recommendations Require Operator Approval: True" in formatted
    assert "Allow Dependency Cycles: False" in formatted

    print("PASS: revision_policy_is_separate_from_dependency_plan")
    print()


def test_context_policy_preserves_chain_mail_boundaries() -> None:
    proposal = build_waterslide_proposal()
    policy = proposal.context_policy

    assert policy.include_parent_objective is True
    assert policy.include_dependency_summaries is True
    assert policy.include_selected_sibling_summaries is True
    assert policy.include_parent_canon is True
    assert policy.include_scope_constraints is True

    assert policy.raw_artifact_bodies_allowed is False
    assert policy.unrelated_branch_context_allowed is False
    assert policy.global_memory_allowed is False

    formatted = format_objective_decomposition_proposal(proposal)

    assert "Raw Artifact Bodies Allowed: False" in formatted
    assert "Unrelated Branch Context Allowed: False" in formatted
    assert "Global Memory Allowed: False" in formatted

    print("PASS: context_policy_preserves_chain_mail_boundaries")
    print()


def test_proposal_creation_does_not_mutate_live_structures() -> None:
    tree, root = build_sample_tree()
    parent = create_parent_orchestration_unit(
        label="Existing Parent Unit",
        parent_objective_ref=root.objective_node_id,
        notes="This parent should not be mutated by proposal construction.",
    )

    tree_before = copy.deepcopy(tree.to_dict())
    parent_before = copy.deepcopy(parent.to_dict())

    proposal = build_waterslide_proposal()

    assert proposal.proposal_status == "draft"

    assert tree.to_dict() == tree_before
    assert parent.to_dict() == parent_before

    assert not hasattr(proposal, "child_assignments")
    assert not hasattr(proposal, "runtime_tasks")
    assert not hasattr(proposal, "runtime_topology")

    validation = validate_decomposition_proposal_model(proposal)

    assert validation.is_valid, (
        f"Expected valid proposal after non-mutation check, warnings={validation.warning_flags}"
    )

    print("PASS: proposal_creation_does_not_mutate_live_structures")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.2 DECOMPOSITION PROPOSAL DATA MODEL TESTS")
    print("=" * 80)
    print()

    test_create_v4_11_2_proposal_model_with_policy_records()
    test_proposal_can_represent_dependencies_without_cycles()
    test_revision_policy_is_separate_from_dependency_plan()
    test_context_policy_preserves_chain_mail_boundaries()
    test_proposal_creation_does_not_mutate_live_structures()

    print("=" * 80)
    print("ALL V4.11.2 DECOMPOSITION PROPOSAL DATA MODEL TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()