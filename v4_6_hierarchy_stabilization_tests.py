from __future__ import annotations

from microcycle import build_demo_microcycle

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    build_objective_tree_from_cycle,
    format_objective_tree,
    make_objective_tree,
    validate_objective_tree,
)

from triad_registry import (
    TRIAD_REGISTRY_STATUS_ACTIVE,
    TRIAD_REGISTRY_STATUS_PROPOSED,
    build_triad_registry_from_cycle,
    format_triad_registry,
    make_triad_registry,
    validate_triad_registry,
)

from hierarchy_reporting import (
    build_objective_node_progress_summary,
    build_parent_objective_rollup,
    format_objective_node_progress_summary,
    format_parent_objective_rollup,
)

from objective_decomposer import (
    DECOMPOSITION_DECISION_APPROVE,
    DECOMPOSITION_DECISION_EDIT_AND_APPROVE,
    DECOMPOSITION_DECISION_REJECT,
    apply_decomposition_decision_to_tree,
    build_objective_decomposition_decision,
    build_objective_decomposition_proposal_from_cycle,
    build_objective_decomposition_proposal,
    format_approved_objective_tree_mutation,
)

from objective_integrity import (
    build_objective_integrity_snapshot,
    format_objective_integrity_snapshot,
)

from objective_quality import (
    OBJECTIVE_QUALITY_CLEAR,
    build_objective_quality_assessment,
    format_objective_quality_assessment,
)


# ============================================================
# PROJECT CRANKSHAFT V4.6
# HIERARCHY STRUCTURAL REVIEW / STABILIZATION TESTS
# ============================================================
#
# Purpose:
# - Verify V4.0 through V4.5 still compose cleanly.
# - Validate ObjectiveTree after runtime bridge and approved mutations.
# - Validate TriadRegistry assignments after hierarchy expansion.
# - Validate hierarchy reporting after approved decomposition.
# - Verify Objective Integrity and Objective Quality still work.
# - Verify hierarchy operations do not mutate JudgmentHistory or Completion.
#
# Boundary:
# - No new feature layer.
# - No major UI redesign.
# - No autonomous triad spawning.
# - No autonomous routing.
# - No parent-triad orchestration.
# - No Judgment/Completion authority changes.


def assert_valid_tree(tree, *, label: str) -> None:
    result = validate_objective_tree(tree)

    assert result.is_valid, (
        f"{label}: expected valid objective tree, warnings={result.warning_flags}"
    )


def assert_valid_registry(registry, tree, *, label: str) -> None:
    result = validate_triad_registry(
        registry,
        objective_tree=tree,
    )

    assert result.is_valid, (
        f"{label}: expected valid triad registry, warnings={result.warning_flags}"
    )


def test_runtime_tree_registry_reporting_survive_approved_mutation() -> None:
    """
    Full V4.0 -> V4.5 composition test:

    cycle
    -> ObjectiveTree
    -> TriadRegistry
    -> decomposition proposal
    -> explicit approval decision
    -> ObjectiveTree mutation
    -> hierarchy reporting rollup
    """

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

    tree = build_objective_tree_from_cycle(cycle)
    registry = build_triad_registry_from_cycle(
        cycle,
        objective_tree=tree,
    )

    assert_valid_tree(tree, label="before_approved_mutation")
    assert_valid_registry(registry, tree, label="before_approved_mutation")

    root = tree.get_root_node()
    assert root is not None

    children_before = tree.get_children(root.objective_node_id)
    assert len(children_before) == 1

    proposal = build_objective_decomposition_proposal_from_cycle(
        cycle,
        notes="V4.6 stabilization approval test.",
    )
    child = proposal.proposed_children[0]

    decision = build_objective_decomposition_decision(
        proposal_id=proposal.proposal_id,
        proposed_child_id=child.proposed_child_id,
        decision_type=DECOMPOSITION_DECISION_APPROVE,
        operator_note="Approve one child during V4.6 stabilization test.",
    )

    mutation = apply_decomposition_decision_to_tree(
        tree=tree,
        parent_objective_node_id=root.objective_node_id,
        proposal=proposal,
        decision=decision,
    )

    assert mutation.created_objective_node_id is not None
    assert mutation.mutation_status == "applied"

    assert_valid_tree(tree, label="after_approved_mutation")
    assert_valid_registry(registry, tree, label="after_approved_mutation")

    children_after = tree.get_children(root.objective_node_id)
    assert len(children_after) == 2

    root_summary = build_objective_node_progress_summary(
        tree,
        root.objective_node_id,
        triad_registry=registry,
    )
    root_rollup = build_parent_objective_rollup(
        tree,
        root.objective_node_id,
        triad_registry=registry,
    )

    assert root_summary.child_count == 2
    assert root_rollup.total_child_count == 2
    assert len(root_rollup.child_reports) == 2

    print("PASS: runtime_tree_registry_reporting_survive_approved_mutation")
    print(format_objective_tree(tree))
    print()
    print(format_triad_registry(registry))
    print()
    print(format_approved_objective_tree_mutation(mutation))
    print()
    print(format_parent_objective_rollup(root_rollup))
    print()


def test_manual_reassignment_registry_and_reporting_stay_valid() -> None:
    """
    V4.1 + V4.2 + V4.3 composition test.

    Manually reparent a subtree, register triads against objective nodes,
    and verify reporting still reads the resulting structure.
    """

    tree = make_objective_tree(label="Build RPG Prototype")

    root = tree.add_root_node(
        label="Build RPG Prototype",
        objective_field_ref="field_root_rpg",
        description="Create a compact RPG prototype plan.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    world = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="World Design",
        objective_field_ref="field_world",
        description="Define the starter region.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    combat = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Combat Design",
        objective_field_ref="field_combat",
        description="Define the tutorial combat loop.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    starter_zone = tree.add_child_node(
        parent_objective_node_id=world.objective_node_id,
        label="Starter Zone",
        objective_field_ref="field_starter_zone",
        description="Design the initial starter zone.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    tree.reassign_parent(
        objective_node_id=starter_zone.objective_node_id,
        new_parent_objective_node_id=combat.objective_node_id,
    )

    assert starter_zone.parent_objective_node_id == combat.objective_node_id
    assert starter_zone.objective_node_id in combat.child_objective_node_ids
    assert starter_zone.objective_node_id not in world.child_objective_node_ids

    registry = make_triad_registry(label="RPG Prototype Registry")

    root_triad = registry.register_triad(
        triad_ref="triad_root",
        label="Root Coordination Triad",
        assigned_objective_node_id=root.objective_node_id,
        status=TRIAD_REGISTRY_STATUS_ACTIVE,
        purpose="Coordinate root objective.",
    )

    registry.register_triad(
        triad_ref="triad_world",
        label="World Triad",
        assigned_objective_node_id=world.objective_node_id,
        status=TRIAD_REGISTRY_STATUS_PROPOSED,
        purpose="Work on world design.",
        parent_triad_ref=root_triad.triad_ref,
    )

    registry.register_triad(
        triad_ref="triad_combat",
        label="Combat Triad",
        assigned_objective_node_id=combat.objective_node_id,
        status=TRIAD_REGISTRY_STATUS_PROPOSED,
        purpose="Work on combat design.",
        parent_triad_ref=root_triad.triad_ref,
    )

    assert_valid_tree(tree, label="manual_reassignment")
    assert_valid_registry(registry, tree, label="manual_reassignment")

    combat_summary = build_objective_node_progress_summary(
        tree,
        combat.objective_node_id,
        triad_registry=registry,
    )

    combat_rollup = build_parent_objective_rollup(
        tree,
        combat.objective_node_id,
        triad_registry=registry,
    )

    assert combat_summary.child_count == 1
    assert combat_rollup.total_child_count == 1
    assert combat_rollup.child_reports[0].child_label == "Starter Zone"

    print("PASS: manual_reassignment_registry_and_reporting_stay_valid")
    print(format_objective_tree(tree))
    print()
    print(format_triad_registry(registry))
    print()
    print(format_objective_node_progress_summary(combat_summary))
    print()
    print(format_parent_objective_rollup(combat_rollup))
    print()


def test_rejected_decomposition_keeps_tree_and_registry_stable() -> None:
    cycle = build_demo_microcycle()

    tree = build_objective_tree_from_cycle(cycle)
    registry = build_triad_registry_from_cycle(
        cycle,
        objective_tree=tree,
    )

    root = tree.get_root_node()
    assert root is not None

    proposal = build_objective_decomposition_proposal_from_cycle(cycle)
    child = proposal.proposed_children[0]

    before_node_count = len(tree.nodes_by_id)
    before_child_count = len(root.child_objective_node_ids)

    decision = build_objective_decomposition_decision(
        proposal_id=proposal.proposal_id,
        proposed_child_id=child.proposed_child_id,
        decision_type=DECOMPOSITION_DECISION_REJECT,
        operator_note="Reject during V4.6 stability check.",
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

    assert_valid_tree(tree, label="after_rejected_decomposition")
    assert_valid_registry(registry, tree, label="after_rejected_decomposition")

    print("PASS: rejected_decomposition_keeps_tree_and_registry_stable")
    print(format_objective_tree(tree))
    print()
    print(format_triad_registry(registry))
    print()
    print(format_approved_objective_tree_mutation(mutation))
    print()


def test_edit_and_approve_preserves_valid_tree_and_reporting() -> None:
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

    tree = build_objective_tree_from_cycle(cycle)
    registry = build_triad_registry_from_cycle(
        cycle,
        objective_tree=tree,
    )

    root = tree.get_root_node()
    assert root is not None

    proposal = build_objective_decomposition_proposal_from_cycle(cycle)
    child = proposal.proposed_children[0]

    decision = build_objective_decomposition_decision(
        proposal_id=proposal.proposal_id,
        proposed_child_id=child.proposed_child_id,
        decision_type=DECOMPOSITION_DECISION_EDIT_AND_APPROVE,
        operator_note="Approve edited child during V4.6 stability check.",
        edited_label="Ohio Prospecting Background Research",
        edited_description=(
            "Gather historical and source-grounded background before practical "
            "prospecting recommendations are made."
        ),
        edited_artifact_target="Ohio prospecting background research brief",
        edited_constraints=[
            "Separate verified facts from assumptions.",
            "Flag uncertain legal details.",
        ],
    )

    mutation = apply_decomposition_decision_to_tree(
        tree=tree,
        parent_objective_node_id=root.objective_node_id,
        proposal=proposal,
        decision=decision,
    )

    assert mutation.created_objective_node_id is not None

    created_node = tree.get_node(mutation.created_objective_node_id)

    assert created_node.label == "Ohio Prospecting Background Research"
    assert "historical" in created_node.description.lower()

    assert_valid_tree(tree, label="after_edit_and_approve")
    assert_valid_registry(registry, tree, label="after_edit_and_approve")

    root_rollup = build_parent_objective_rollup(
        tree,
        root.objective_node_id,
        triad_registry=registry,
    )

    assert root_rollup.total_child_count >= 2

    print("PASS: edit_and_approve_preserves_valid_tree_and_reporting")
    print(format_objective_tree(tree))
    print()
    print(format_approved_objective_tree_mutation(mutation))
    print()
    print(format_parent_objective_rollup(root_rollup))
    print()


def test_objective_integrity_and_quality_still_pass() -> None:
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="Create a Prototype RPG Potion Shop NPC Interaction",
        objective_description=(
            "Write a compact implementation-oriented interaction design for one potion shop NPC. "
            "The output should include the NPC greeting, player options, shop behavior, "
            "optional rumor, and one failure or edge case."
        ),
        artifact_target="Potion shop NPC interaction brief",
        constraints=(
            "Keep it short. Include greeting, shop options, rumor option, "
            "implementation notes, and one risk or edge case."
        ),
    )

    integrity = build_objective_integrity_snapshot(cycle)
    quality = build_objective_quality_assessment(cycle)

    assert integrity.is_consistent, (
        f"Expected objective integrity to remain consistent, warnings={integrity.warning_flags}"
    )

    assert quality.quality_state == OBJECTIVE_QUALITY_CLEAR, (
        f"Expected objective quality CLEAR, got {quality.quality_state}: {quality.issue_flags}"
    )

    print("PASS: objective_integrity_and_quality_still_pass")
    print(format_objective_integrity_snapshot(integrity))
    print()
    print(format_objective_quality_assessment(quality))
    print()


def test_hierarchy_operations_do_not_mutate_completion_or_judgment() -> None:
    cycle = build_demo_microcycle()

    initial_report_count = len(cycle.reports)
    initial_packet_count = len(cycle.packets)
    initial_completion_count = len(cycle.completion_decisions)

    initial_pairwise_count = len(cycle.judgment_history.pairwise_observations)
    initial_local_count = len(cycle.judgment_history.local_structure_observations)
    initial_packet_temporal_count = len(
        cycle.judgment_history.discrete_packet_temporal_observations
    )

    tree = build_objective_tree_from_cycle(cycle)
    root = tree.get_root_node()
    assert root is not None

    proposal = build_objective_decomposition_proposal_from_cycle(cycle)
    child = proposal.proposed_children[0]

    decision = build_objective_decomposition_decision(
        proposal_id=proposal.proposal_id,
        proposed_child_id=child.proposed_child_id,
        decision_type=DECOMPOSITION_DECISION_APPROVE,
        operator_note="V4.6 boundary check.",
    )

    mutation = apply_decomposition_decision_to_tree(
        tree=tree,
        parent_objective_node_id=root.objective_node_id,
        proposal=proposal,
        decision=decision,
    )

    assert mutation.created_objective_node_id is not None
    assert validate_objective_tree(tree).is_valid

    assert len(cycle.reports) == initial_report_count
    assert len(cycle.packets) == initial_packet_count
    assert len(cycle.completion_decisions) == initial_completion_count

    assert len(cycle.judgment_history.pairwise_observations) == initial_pairwise_count
    assert len(cycle.judgment_history.local_structure_observations) == initial_local_count
    assert (
        len(cycle.judgment_history.discrete_packet_temporal_observations)
        == initial_packet_temporal_count
    )

    print("PASS: hierarchy_operations_do_not_mutate_completion_or_judgment")
    print(f"Reports unchanged: {initial_report_count}")
    print(f"Packets unchanged: {initial_packet_count}")
    print(f"Completion decisions unchanged: {initial_completion_count}")
    print(f"Pairwise judgment observations unchanged: {initial_pairwise_count}")
    print(f"Local-structure judgment observations unchanged: {initial_local_count}")
    print(f"Packet-temporal judgment observations unchanged: {initial_packet_temporal_count}")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.6 HIERARCHY STRUCTURAL REVIEW / STABILIZATION TESTS")
    print("=" * 80)

    test_runtime_tree_registry_reporting_survive_approved_mutation()
    test_manual_reassignment_registry_and_reporting_stay_valid()
    test_rejected_decomposition_keeps_tree_and_registry_stable()
    test_edit_and_approve_preserves_valid_tree_and_reporting()
    test_objective_integrity_and_quality_still_pass()
    test_hierarchy_operations_do_not_mutate_completion_or_judgment()

    print("=" * 80)
    print("ALL V4.6 HIERARCHY STABILIZATION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()