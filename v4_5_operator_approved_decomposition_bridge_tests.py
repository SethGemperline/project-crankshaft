from __future__ import annotations

from microcycle import build_demo_microcycle
from objective_tree import (
    build_objective_tree_from_cycle,
    validate_objective_tree,
    format_objective_tree,
)
from objective_decomposer import (
    DECOMPOSITION_DECISION_APPROVE,
    DECOMPOSITION_DECISION_EDIT_AND_APPROVE,
    DECOMPOSITION_DECISION_REJECT,
    apply_decomposition_decision_to_tree,
    build_objective_decomposition_decision,
    build_objective_decomposition_proposal_from_cycle,
    format_approved_objective_tree_mutation,
    format_objective_decomposition_proposal,
)


# ============================================================
# PROJECT CRANKSHAFT V4.5
# OPERATOR-APPROVED DECOMPOSITION RUNTIME BRIDGE TESTS
# ============================================================
#
# Purpose:
# - Prove the current runtime cycle can produce a decomposition proposal.
# - Prove an explicit operator approval can create an ObjectiveTree node.
# - Prove rejection does not mutate the ObjectiveTree.
# - Prove edit-and-approve creates an edited ObjectiveTree node.
#
# Boundary:
# - No hidden tree mutation.
# - No unattended recursive expansion.
# - No AI-owned hierarchy authority.
# - No autonomous triad creation.
# - No routing.
# - No Judgment changes.
# - No Completion changes.


def build_runtime_tree_and_proposal(cycle):
    tree = build_objective_tree_from_cycle(cycle)
    proposal = build_objective_decomposition_proposal_from_cycle(
        cycle,
        notes="V4.5 runtime bridge smoke-test proposal.",
    )

    root = tree.get_root_node()
    assert root is not None

    assert validate_objective_tree(tree).is_valid
    assert proposal.proposed_children

    return tree, root, proposal


def test_default_cycle_approve_creates_child_node() -> None:
    cycle = build_demo_microcycle()

    tree, root, proposal = build_runtime_tree_and_proposal(cycle)
    child = proposal.proposed_children[0]

    before_node_count = len(tree.nodes_by_id)
    before_child_count = len(root.child_objective_node_ids)

    decision = build_objective_decomposition_decision(
        proposal_id=proposal.proposal_id,
        proposed_child_id=child.proposed_child_id,
        decision_type=DECOMPOSITION_DECISION_APPROVE,
        operator_note="Approve first proposed child from default runtime cycle.",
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

    created_node = tree.get_node(mutation.created_objective_node_id)

    assert created_node.parent_objective_node_id == root.objective_node_id
    assert created_node.label == child.label
    assert created_node.metadata["proposal_id"] == proposal.proposal_id
    assert created_node.metadata["decision_id"] == decision.decision_id

    assert validate_objective_tree(tree).is_valid

    print("PASS: default_cycle_approve_creates_child_node")
    print(format_objective_decomposition_proposal(proposal))
    print()
    print(format_objective_tree(tree))
    print()
    print(format_approved_objective_tree_mutation(mutation))
    print()


def test_operator_defined_cycle_approve_creates_child_node() -> None:
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="Design a Small RPG Prototype",
        objective_description=(
            "Create a compact RPG prototype plan with a playable loop, starter area, "
            "combat encounter, NPC interaction, and review checklist."
        ),
        artifact_target="RPG prototype design plan",
        constraints=(
            "Keep it prototype-sized. Avoid full-game scope. Include playable loop, "
            "starter area, combat beat, NPC beat, and review criteria."
        ),
    )

    tree, root, proposal = build_runtime_tree_and_proposal(cycle)
    child = proposal.proposed_children[0]

    decision = build_objective_decomposition_decision(
        proposal_id=proposal.proposal_id,
        proposed_child_id=child.proposed_child_id,
        decision_type=DECOMPOSITION_DECISION_APPROVE,
        operator_note="Approve first RPG child objective from runtime proposal.",
    )

    mutation = apply_decomposition_decision_to_tree(
        tree=tree,
        parent_objective_node_id=root.objective_node_id,
        proposal=proposal,
        decision=decision,
    )

    assert mutation.created_objective_node_id is not None
    assert mutation.mutation_status == "applied"

    created_node = tree.get_node(mutation.created_objective_node_id)

    assert created_node.parent_objective_node_id == root.objective_node_id
    assert created_node.label == child.label
    assert validate_objective_tree(tree).is_valid

    print("PASS: operator_defined_cycle_approve_creates_child_node")
    print(format_objective_decomposition_proposal(proposal))
    print()
    print(format_objective_tree(tree))
    print()
    print(format_approved_objective_tree_mutation(mutation))
    print()


def test_runtime_reject_does_not_mutate_tree() -> None:
    cycle = build_demo_microcycle()

    tree, root, proposal = build_runtime_tree_and_proposal(cycle)
    child = proposal.proposed_children[0]

    before_node_count = len(tree.nodes_by_id)
    before_child_count = len(root.child_objective_node_ids)

    decision = build_objective_decomposition_decision(
        proposal_id=proposal.proposal_id,
        proposed_child_id=child.proposed_child_id,
        decision_type=DECOMPOSITION_DECISION_REJECT,
        operator_note="Reject this runtime proposal child for now.",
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

    assert validate_objective_tree(tree).is_valid

    print("PASS: runtime_reject_does_not_mutate_tree")
    print(format_objective_tree(tree))
    print()
    print(format_approved_objective_tree_mutation(mutation))
    print()


def test_runtime_edit_and_approve_creates_edited_child_node() -> None:
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="Create an Ohio Gold Prospecting Research Plan",
        objective_description=(
            "Investigate historical, legal, practical, and safety considerations "
            "for gold prospecting research in Ohio."
        ),
        artifact_target="Ohio gold prospecting research plan",
        constraints="Include legal constraints, source uncertainty, and realistic next steps.",
    )

    tree, root, proposal = build_runtime_tree_and_proposal(cycle)
    child = proposal.proposed_children[0]

    decision = build_objective_decomposition_decision(
        proposal_id=proposal.proposal_id,
        proposed_child_id=child.proposed_child_id,
        decision_type=DECOMPOSITION_DECISION_EDIT_AND_APPROVE,
        operator_note="Approve after narrowing the first research child.",
        edited_label="Ohio Prospecting Background Research",
        edited_description=(
            "Gather the historical and source-grounded background needed before "
            "making practical Ohio prospecting recommendations."
        ),
        edited_artifact_target="Ohio prospecting background research brief",
        edited_constraints=[
            "Separate verified facts from assumptions.",
            "Flag uncertain or missing legal details.",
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

    created_node = tree.get_node(mutation.created_objective_node_id)

    assert created_node.label == "Ohio Prospecting Background Research"
    assert "historical" in created_node.description.lower()
    assert created_node.metadata["decision_type"] == DECOMPOSITION_DECISION_EDIT_AND_APPROVE
    assert created_node.metadata["approved_artifact_target"] == (
        "Ohio prospecting background research brief"
    )

    assert validate_objective_tree(tree).is_valid

    print("PASS: runtime_edit_and_approve_creates_edited_child_node")
    print(format_objective_decomposition_proposal(proposal))
    print()
    print(format_objective_tree(tree))
    print()
    print(format_approved_objective_tree_mutation(mutation))
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.5 OPERATOR-APPROVED DECOMPOSITION RUNTIME BRIDGE TESTS")
    print("=" * 80)

    test_default_cycle_approve_creates_child_node()
    test_operator_defined_cycle_approve_creates_child_node()
    test_runtime_reject_does_not_mutate_tree()
    test_runtime_edit_and_approve_creates_edited_child_node()

    print("=" * 80)
    print("ALL V4.5 OPERATOR-APPROVED DECOMPOSITION RUNTIME BRIDGE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()