from __future__ import annotations

from objective_tree import (
    make_objective_tree,
    validate_objective_tree,
    format_objective_tree,
)
from objective_decomposer import (
    DECOMPOSITION_DECISION_APPROVE,
    DECOMPOSITION_DECISION_EDIT_AND_APPROVE,
    DECOMPOSITION_DECISION_REJECT,
    apply_decomposition_decision_to_tree,
    apply_decomposition_decisions_to_tree,
    build_objective_decomposition_decision,
    build_objective_decomposition_proposal,
    format_approved_objective_tree_mutation,
    format_approved_objective_tree_mutations,
)


# ============================================================
# PROJECT CRANKSHAFT V4.5
# OPERATOR-APPROVED DECOMPOSITION WORKFLOW TESTS
# ============================================================
#
# Purpose:
# - Prove operator approval can create live ObjectiveTree nodes.
# - Prove rejection does not mutate the tree.
# - Prove edit-and-approve creates edited live nodes.
# - Prove mutations are logged.
# - Prove tree validation remains valid after approved mutation.
#
# Boundary:
# - No hidden tree mutation.
# - No unattended recursive expansion.
# - No AI-owned authority over objective hierarchy.
# - No autonomous triad creation.
# - No routing.


def build_tree_and_proposal():
    tree = make_objective_tree(label="Build RPG Prototype")

    root = tree.add_root_node(
        label="Build RPG Prototype",
        objective_field_ref="field_root_rpg",
        description="Create a compact RPG prototype plan.",
    )

    proposal = build_objective_decomposition_proposal(
        objective_label="Build RPG Prototype",
        objective_description=(
            "Create a compact RPG prototype plan with a playable loop, starter area, "
            "combat encounter, and review criteria."
        ),
        artifact_target="RPG prototype design plan",
        constraints="Keep it prototype-sized and avoid full production scope.",
    )

    assert validate_objective_tree(tree).is_valid

    return tree, root, proposal


def test_approve_child_creates_objective_tree_node() -> None:
    tree, root, proposal = build_tree_and_proposal()

    child = proposal.proposed_children[0]

    before_node_count = len(tree.nodes_by_id)
    before_child_count = len(root.child_objective_node_ids)

    decision = build_objective_decomposition_decision(
        proposal_id=proposal.proposal_id,
        proposed_child_id=child.proposed_child_id,
        decision_type=DECOMPOSITION_DECISION_APPROVE,
        operator_note="Approve this child objective for the first hierarchy pass.",
    )

    mutation = apply_decomposition_decision_to_tree(
        tree=tree,
        parent_objective_node_id=root.objective_node_id,
        proposal=proposal,
        decision=decision,
    )

    after_node_count = len(tree.nodes_by_id)
    after_child_count = len(root.child_objective_node_ids)

    assert after_node_count == before_node_count + 1
    assert after_child_count == before_child_count + 1
    assert mutation.created_objective_node_id is not None
    assert mutation.mutation_status == "applied"
    assert mutation.action_type == DECOMPOSITION_DECISION_APPROVE

    created_node = tree.get_node(mutation.created_objective_node_id)

    assert created_node.label == child.label
    assert created_node.description == child.description
    assert created_node.parent_objective_node_id == root.objective_node_id
    assert created_node.objective_node_id in root.child_objective_node_ids
    assert created_node.metadata["proposal_id"] == proposal.proposal_id
    assert created_node.metadata["proposed_child_id"] == child.proposed_child_id
    assert created_node.metadata["decision_id"] == decision.decision_id

    assert validate_objective_tree(tree).is_valid

    print("PASS: approve_child_creates_objective_tree_node")
    print(format_objective_tree(tree))
    print()
    print(format_approved_objective_tree_mutation(mutation))
    print()


def test_reject_child_does_not_mutate_tree() -> None:
    tree, root, proposal = build_tree_and_proposal()

    child = proposal.proposed_children[0]

    before_node_count = len(tree.nodes_by_id)
    before_child_count = len(root.child_objective_node_ids)

    decision = build_objective_decomposition_decision(
        proposal_id=proposal.proposal_id,
        proposed_child_id=child.proposed_child_id,
        decision_type=DECOMPOSITION_DECISION_REJECT,
        operator_note="Reject this child for now; too broad for the first pass.",
    )

    mutation = apply_decomposition_decision_to_tree(
        tree=tree,
        parent_objective_node_id=root.objective_node_id,
        proposal=proposal,
        decision=decision,
    )

    after_node_count = len(tree.nodes_by_id)
    after_child_count = len(root.child_objective_node_ids)

    assert after_node_count == before_node_count
    assert after_child_count == before_child_count
    assert mutation.created_objective_node_id is None
    assert mutation.mutation_status == "rejected_no_mutation"
    assert mutation.action_type == DECOMPOSITION_DECISION_REJECT

    assert validate_objective_tree(tree).is_valid

    print("PASS: reject_child_does_not_mutate_tree")
    print(format_objective_tree(tree))
    print()
    print(format_approved_objective_tree_mutation(mutation))
    print()


def test_edit_and_approve_creates_edited_node() -> None:
    tree, root, proposal = build_tree_and_proposal()

    child = proposal.proposed_children[0]

    decision = build_objective_decomposition_decision(
        proposal_id=proposal.proposal_id,
        proposed_child_id=child.proposed_child_id,
        decision_type=DECOMPOSITION_DECISION_EDIT_AND_APPROVE,
        operator_note="Approve after narrowing the scope.",
        edited_label="Prototype Gameplay Loop",
        edited_description=(
            "Define only the smallest playable loop for the RPG prototype: "
            "player action, feedback, reward, and failure case."
        ),
        edited_artifact_target="Prototype gameplay loop brief",
        edited_constraints=[
            "Keep it to one small playable loop.",
            "Do not expand into full game systems yet.",
        ],
    )

    mutation = apply_decomposition_decision_to_tree(
        tree=tree,
        parent_objective_node_id=root.objective_node_id,
        proposal=proposal,
        decision=decision,
    )

    assert mutation.created_objective_node_id is not None
    assert mutation.mutation_status == "applied"
    assert mutation.action_type == DECOMPOSITION_DECISION_EDIT_AND_APPROVE
    assert mutation.approved_label == "Prototype Gameplay Loop"
    assert "smallest playable loop" in mutation.approved_description
    assert "Do not expand" in " ".join(mutation.approved_constraints)

    created_node = tree.get_node(mutation.created_objective_node_id)

    assert created_node.label == "Prototype Gameplay Loop"
    assert "smallest playable loop" in created_node.description
    assert created_node.metadata["decision_type"] == DECOMPOSITION_DECISION_EDIT_AND_APPROVE
    assert created_node.metadata["approved_artifact_target"] == "Prototype gameplay loop brief"

    assert validate_objective_tree(tree).is_valid

    print("PASS: edit_and_approve_creates_edited_node")
    print(format_objective_tree(tree))
    print()
    print(format_approved_objective_tree_mutation(mutation))
    print()


def test_multiple_decisions_create_mutation_log() -> None:
    tree, root, proposal = build_tree_and_proposal()

    approve_child = proposal.proposed_children[0]
    reject_child = proposal.proposed_children[1]
    edit_child = proposal.proposed_children[2]

    decisions = [
        build_objective_decomposition_decision(
            proposal_id=proposal.proposal_id,
            proposed_child_id=approve_child.proposed_child_id,
            decision_type=DECOMPOSITION_DECISION_APPROVE,
            operator_note="Approve first child.",
        ),
        build_objective_decomposition_decision(
            proposal_id=proposal.proposal_id,
            proposed_child_id=reject_child.proposed_child_id,
            decision_type=DECOMPOSITION_DECISION_REJECT,
            operator_note="Reject second child for this pass.",
        ),
        build_objective_decomposition_decision(
            proposal_id=proposal.proposal_id,
            proposed_child_id=edit_child.proposed_child_id,
            decision_type=DECOMPOSITION_DECISION_EDIT_AND_APPROVE,
            operator_note="Approve third child with a tighter label.",
            edited_label="Prototype Mechanics Slice",
            edited_description="Define the smallest useful mechanics slice for the prototype.",
        ),
    ]

    before_node_count = len(tree.nodes_by_id)

    mutations = apply_decomposition_decisions_to_tree(
        tree=tree,
        parent_objective_node_id=root.objective_node_id,
        proposal=proposal,
        decisions=decisions,
    )

    after_node_count = len(tree.nodes_by_id)

    assert len(mutations) == 3
    assert after_node_count == before_node_count + 2

    applied = [
        mutation
        for mutation in mutations
        if mutation.mutation_status == "applied"
    ]
    rejected = [
        mutation
        for mutation in mutations
        if mutation.mutation_status == "rejected_no_mutation"
    ]

    assert len(applied) == 2
    assert len(rejected) == 1

    assert validate_objective_tree(tree).is_valid

    print("PASS: multiple_decisions_create_mutation_log")
    print(format_objective_tree(tree))
    print()
    print(format_approved_objective_tree_mutations(mutations))
    print()


def test_rejects_mismatched_proposal_id() -> None:
    tree, root, proposal = build_tree_and_proposal()

    child = proposal.proposed_children[0]

    decision = build_objective_decomposition_decision(
        proposal_id="wrong_proposal_id",
        proposed_child_id=child.proposed_child_id,
        decision_type=DECOMPOSITION_DECISION_APPROVE,
    )

    try:
        apply_decomposition_decision_to_tree(
            tree=tree,
            parent_objective_node_id=root.objective_node_id,
            proposal=proposal,
            decision=decision,
        )
    except ValueError as exc:
        assert "proposal_id" in str(exc)
        print("PASS: rejects_mismatched_proposal_id")
        print(exc)
        print()
        return

    raise AssertionError("Expected mismatched proposal_id to fail.")


def test_rejects_missing_proposed_child_id() -> None:
    tree, root, proposal = build_tree_and_proposal()

    decision = build_objective_decomposition_decision(
        proposal_id=proposal.proposal_id,
        proposed_child_id="missing_child_id",
        decision_type=DECOMPOSITION_DECISION_APPROVE,
    )

    try:
        apply_decomposition_decision_to_tree(
            tree=tree,
            parent_objective_node_id=root.objective_node_id,
            proposal=proposal,
            decision=decision,
        )
    except KeyError as exc:
        assert "missing_child_id" in str(exc)
        print("PASS: rejects_missing_proposed_child_id")
        print(exc)
        print()
        return

    raise AssertionError("Expected missing proposed_child_id to fail.")


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.5 OPERATOR-APPROVED DECOMPOSITION WORKFLOW TESTS")
    print("=" * 80)

    test_approve_child_creates_objective_tree_node()
    test_reject_child_does_not_mutate_tree()
    test_edit_and_approve_creates_edited_node()
    test_multiple_decisions_create_mutation_log()
    test_rejects_mismatched_proposal_id()
    test_rejects_missing_proposed_child_id()

    print("=" * 80)
    print("ALL V4.5 OPERATOR-APPROVED DECOMPOSITION WORKFLOW TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()