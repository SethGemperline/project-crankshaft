from __future__ import annotations

from microcycle import build_demo_microcycle
from objective_tree import build_objective_tree_from_cycle, validate_objective_tree
from objective_decomposer import (
    build_objective_decomposition_proposal_from_cycle,
    format_objective_decomposition_proposal,
)


# ============================================================
# PROJECT CRANKSHAFT V4.4
# OBJECTIVE DECOMPOSITION DRAFT RUNTIME BRIDGE SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove the current runtime cycle can produce a decomposition proposal.
# - Prove operator-defined runtime objectives can produce proposals.
# - Prove proposal generation does not mutate the live ObjectiveTree.
#
# Boundary:
# - No automatic tree mutation.
# - No autonomous triad creation.
# - No routing.
# - No approval workflow yet.
# - No objective rewriting without review.


def assert_runtime_proposal_shape(cycle, *, label: str) -> None:
    tree_before = build_objective_tree_from_cycle(cycle)
    before_node_count = len(tree_before.nodes_by_id)

    proposal = build_objective_decomposition_proposal_from_cycle(
        cycle,
        notes=f"Smoke-test proposal for {label}.",
    )

    tree_after = build_objective_tree_from_cycle(cycle)
    after_node_count = len(tree_after.nodes_by_id)

    assert proposal.proposal_id, f"{label}: missing proposal_id"
    assert proposal.proposal_status == "draft"
    assert proposal.source_objective_label
    assert proposal.proposed_children, f"{label}: expected child proposals"
    assert proposal.assumptions, f"{label}: expected assumptions"
    assert proposal.open_questions, f"{label}: expected open questions"
    assert proposal.recommended_scope_limits, f"{label}: expected scope limits"

    for child in proposal.proposed_children:
        assert child.proposed_child_id, f"{label}: child missing id"
        assert child.label, f"{label}: child missing label"
        assert child.description, f"{label}: child missing description"

    assert before_node_count == after_node_count, (
        f"{label}: proposal should not mutate objective tree node count"
    )

    assert validate_objective_tree(tree_after).is_valid

    print(f"PASS: {label}")
    print(format_objective_decomposition_proposal(proposal))
    print()
    print(f"ObjectiveTree node count before: {before_node_count}")
    print(f"ObjectiveTree node count after:  {after_node_count}")
    print()


def test_default_cycle_decomposition_proposal_bridge() -> None:
    cycle = build_demo_microcycle()

    assert_runtime_proposal_shape(
        cycle,
        label="default_cycle_decomposition_proposal_bridge",
    )


def test_operator_defined_cycle_decomposition_proposal_bridge() -> None:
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

    assert_runtime_proposal_shape(
        cycle,
        label="operator_defined_cycle_decomposition_proposal_bridge",
    )


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.4 OBJECTIVE DECOMPOSITION DRAFT RUNTIME BRIDGE SMOKE TESTS")
    print("=" * 80)

    test_default_cycle_decomposition_proposal_bridge()
    test_operator_defined_cycle_decomposition_proposal_bridge()

    print("=" * 80)
    print("ALL V4.4 OBJECTIVE DECOMPOSITION DRAFT RUNTIME BRIDGE SMOKE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()