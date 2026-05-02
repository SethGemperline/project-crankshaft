from __future__ import annotations

from objective_tree import (
    make_objective_tree,
    validate_objective_tree,
)
from objective_decomposer import (
    ObjectiveDecompositionProposal,
    build_objective_decomposition_proposal,
    format_objective_decomposition_proposal,
)


# ============================================================
# PROJECT CRANKSHAFT V4.4
# OBJECTIVE DECOMPOSITION DRAFT SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove broad objectives can produce draft decomposition proposals.
# - Prove proposals include child labels/descriptions.
# - Prove proposals include assumptions, open questions, and scope limits.
# - Prove proposals do not mutate the live ObjectiveTree.
#
# Boundary:
# - No automatic tree mutation.
# - No autonomous triad creation.
# - No routing.
# - No approval workflow yet.
# - No objective rewriting without review.


def assert_basic_proposal_shape(
    proposal: ObjectiveDecompositionProposal,
    *,
    label: str,
) -> None:
    assert proposal.proposal_id, f"{label}: missing proposal_id"
    assert proposal.proposal_status == "draft"
    assert proposal.source_objective_label
    assert proposal.proposed_children, f"{label}: expected proposed children"
    assert proposal.assumptions, f"{label}: expected assumptions"
    assert proposal.open_questions, f"{label}: expected open questions"
    assert proposal.recommended_scope_limits, f"{label}: expected scope limits"

    for child in proposal.proposed_children:
        assert child.proposed_child_id, f"{label}: child missing id"
        assert child.label, f"{label}: child missing label"
        assert child.description, f"{label}: child missing description"
        assert child.priority > 0, f"{label}: child missing priority"

    print(f"PASS: {label}")
    print(format_objective_decomposition_proposal(proposal))
    print()


def test_game_objective_creates_game_design_children() -> None:
    proposal = build_objective_decomposition_proposal(
        objective_label="Design a Small RPG Prototype",
        objective_description=(
            "Create a compact RPG prototype plan with a playable loop, starter area, "
            "combat encounter, and review criteria."
        ),
        artifact_target="RPG prototype design plan",
        constraints="Keep it prototype-sized and avoid full-game production scope.",
    )

    assert_basic_proposal_shape(
        proposal,
        label="game_objective_creates_game_design_children",
    )

    child_labels = {child.label for child in proposal.proposed_children}

    assert "Core Gameplay Loop" in child_labels
    assert "World and Content Scope" in child_labels
    assert "Systems and Mechanics" in child_labels
    assert "Prototype Review Criteria" in child_labels


def test_research_objective_creates_research_children() -> None:
    proposal = build_objective_decomposition_proposal(
        objective_label="Create an Ohio Gold Prospecting Research Plan",
        objective_description=(
            "Investigate historical, legal, practical, and safety considerations "
            "for gold prospecting research in Ohio."
        ),
        artifact_target="Ohio gold prospecting research plan",
        constraints="Include legal constraints, source uncertainty, and realistic next steps.",
    )

    assert_basic_proposal_shape(
        proposal,
        label="research_objective_creates_research_children",
    )

    child_labels = {child.label for child in proposal.proposed_children}

    assert "Background Research" in child_labels
    assert "Constraint and Risk Review" in child_labels
    assert "Actionable Next-Step Plan" in child_labels


def test_document_objective_creates_document_children() -> None:
    proposal = build_objective_decomposition_proposal(
        objective_label="Create a One-Page Investor Concept Brief",
        objective_description=(
            "Write a concise investor-facing concept brief explaining Project Crankshaft, "
            "its runtime structure, and why it matters."
        ),
        artifact_target="One-page concept brief",
        constraints="Keep it concise, credible, and understandable to outside readers.",
    )

    assert_basic_proposal_shape(
        proposal,
        label="document_objective_creates_document_children",
    )

    child_labels = {child.label for child in proposal.proposed_children}

    assert "Audience and Purpose Framing" in child_labels
    assert "Draft Artifact" in child_labels
    assert "Review and Tightening Pass" in child_labels


def test_missing_details_create_open_questions() -> None:
    proposal = build_objective_decomposition_proposal(
        objective_label="Build a Large Platform",
    )

    assert_basic_proposal_shape(
        proposal,
        label="missing_details_create_open_questions",
    )

    joined_questions = " ".join(proposal.open_questions).lower()

    assert "description" in joined_questions
    assert "artifact" in joined_questions
    assert "constraints" in joined_questions


def test_proposal_does_not_mutate_objective_tree() -> None:
    tree = make_objective_tree(label="Build RPG Prototype")

    root = tree.add_root_node(
        label="Build RPG Prototype",
        objective_field_ref="field_root_rpg",
        description="Create a compact RPG prototype plan.",
    )

    before_node_count = len(tree.nodes_by_id)
    before_child_count = len(root.child_objective_node_ids)

    proposal = build_objective_decomposition_proposal(
        objective_label="Build RPG Prototype",
        objective_description="Create a compact RPG prototype plan.",
        artifact_target="RPG prototype plan",
        constraints="Keep it prototype-sized.",
    )

    after_node_count = len(tree.nodes_by_id)
    after_child_count = len(root.child_objective_node_ids)

    assert proposal.proposed_children
    assert before_node_count == after_node_count
    assert before_child_count == after_child_count
    assert validate_objective_tree(tree).is_valid

    print("PASS: proposal_does_not_mutate_objective_tree")
    print(f"Tree node count remained: {after_node_count}")
    print(f"Root child count remained: {after_child_count}")
    print()


def test_empty_objective_label_is_rejected() -> None:
    try:
        build_objective_decomposition_proposal(
            objective_label="",
            objective_description="Missing label should fail.",
        )
    except ValueError as exc:
        assert "objective_label" in str(exc)
        print("PASS: empty_objective_label_is_rejected")
        print(exc)
        print()
        return

    raise AssertionError("Expected empty objective_label to fail.")


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.4 OBJECTIVE DECOMPOSITION DRAFT SMOKE TESTS")
    print("=" * 80)

    test_game_objective_creates_game_design_children()
    test_research_objective_creates_research_children()
    test_document_objective_creates_document_children()
    test_missing_details_create_open_questions()
    test_proposal_does_not_mutate_objective_tree()
    test_empty_objective_label_is_rejected()

    print("=" * 80)
    print("ALL V4.4 OBJECTIVE DECOMPOSITION DRAFT SMOKE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()