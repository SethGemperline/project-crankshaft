from __future__ import annotations

from microcycle import build_demo_microcycle

from objective_tree import (
    build_objective_tree_from_cycle,
    validate_objective_tree,
    format_objective_tree,
)

from triad_registry import (
    build_triad_registry_from_cycle,
    validate_triad_registry,
    format_triad_registry,
)

from runtime_topology import (
    TOPOLOGY_LINK_TYPE_ASSIGNMENT,
    TOPOLOGY_LINK_TYPE_MEMBERSHIP,
    build_runtime_topology_from_cycle,
    validate_runtime_topology,
    format_runtime_topology,
    format_runtime_topology_validation_result,
)


# ============================================================
# PROJECT CRANKSHAFT V4.8.3
# RUNTIME TOPOLOGY BRIDGE TESTS
# ============================================================
#
# Purpose:
# - Prove the current Microcycle can become a RuntimeTopology snapshot.
# - Prove ObjectiveTree, TriadRegistry, and RuntimeTopology agree on assignment.
# - Prove Agent A/B/C are represented as runtime agent nodes.
# - Prove triad_001 is represented as a runtime triad cell.
# - Prove topology links represent membership and objective assignment.
# - Prove building topology does not mutate Microcycle, Completion, or Judgment.
#
# Boundary:
# - No live multi-triad runtime.
# - No autonomous triad spawning.
# - No routing.
# - No parent-triad orchestration.
# - No Microcycle mutation.
# - No Judgment or Completion changes.


def assert_runtime_bridge_shape(cycle, *, label: str) -> None:
    report_count_before = len(cycle.reports)
    packet_count_before = len(cycle.packets)
    validation_count_before = len(cycle.validations)
    completion_count_before = len(cycle.completion_decisions)

    pairwise_count_before = len(cycle.judgment_history.pairwise_observations)
    local_count_before = len(cycle.judgment_history.local_structure_observations)
    temporal_count_before = len(
        cycle.judgment_history.discrete_packet_temporal_observations
    )

    tree = build_objective_tree_from_cycle(cycle)
    registry = build_triad_registry_from_cycle(
        cycle,
        objective_tree=tree,
    )
    topology = build_runtime_topology_from_cycle(
        cycle,
        objective_tree=tree,
    )

    tree_validation = validate_objective_tree(tree)
    registry_validation = validate_triad_registry(
        registry,
        objective_tree=tree,
    )
    topology_validation = validate_runtime_topology(
        topology,
        objective_tree=tree,
    )

    assert tree_validation.is_valid, (
        f"{label}: expected objective tree valid, "
        f"warnings={tree_validation.warning_flags}"
    )

    assert registry_validation.is_valid, (
        f"{label}: expected triad registry valid, "
        f"warnings={registry_validation.warning_flags}"
    )

    assert topology_validation.is_valid, (
        f"{label}: expected runtime topology valid, "
        f"warnings={topology_validation.warning_flags}"
    )

    root = tree.get_root_node()
    assert root is not None, f"{label}: missing root objective node"

    children = tree.get_children(root.objective_node_id)
    assert len(children) == 1, (
        f"{label}: expected one local objective child under root"
    )

    local_node = children[0]

    assert registry.has_triad(cycle.triad.triad_id)
    registry_triad = registry.get_triad(cycle.triad.triad_id)

    assert topology.has_triad_cell(cycle.triad.triad_id)
    topology_triad = topology.get_triad_cell(cycle.triad.triad_id)

    assert registry_triad.assigned_objective_node_id == local_node.objective_node_id
    assert topology_triad.assigned_objective_node_id == local_node.objective_node_id

    for node in cycle.nodes:
        assert topology.has_agent_node(node.node_id), (
            f"{label}: missing runtime agent node for {node.node_id}"
        )

        topology_agent = topology.get_agent_node(node.node_id)

        assert topology_agent.assigned_triad_ref == cycle.triad.triad_id
        assert topology_agent.assigned_objective_node_id == local_node.objective_node_id
        assert node.node_id in topology_triad.agent_node_refs

        assert topology.has_link_between(
            source_ref=cycle.triad.triad_id,
            target_ref=node.node_id,
            link_type=TOPOLOGY_LINK_TYPE_MEMBERSHIP,
        ), f"{label}: missing membership link for {node.node_id}"

    assert topology.has_link_between(
        source_ref=cycle.triad.triad_id,
        target_ref=local_node.objective_node_id,
        link_type=TOPOLOGY_LINK_TYPE_ASSIGNMENT,
    ), f"{label}: missing triad-to-objective assignment link"

    assert len(cycle.reports) == report_count_before
    assert len(cycle.packets) == packet_count_before
    assert len(cycle.validations) == validation_count_before
    assert len(cycle.completion_decisions) == completion_count_before

    assert len(cycle.judgment_history.pairwise_observations) == pairwise_count_before
    assert len(cycle.judgment_history.local_structure_observations) == local_count_before
    assert (
        len(cycle.judgment_history.discrete_packet_temporal_observations)
        == temporal_count_before
    )

    print(f"PASS: {label}")
    print(format_objective_tree(tree))
    print()
    print(format_triad_registry(registry))
    print()
    print(format_runtime_topology(topology))
    print()
    print(format_runtime_topology_validation_result(topology_validation))
    print()


def test_default_cycle_runtime_topology_bridge() -> None:
    cycle = build_demo_microcycle()

    assert_runtime_bridge_shape(
        cycle,
        label="default_cycle_runtime_topology_bridge",
    )


def test_operator_defined_cycle_runtime_topology_bridge() -> None:
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="Write a Co-Authored Novel Planning Package",
        objective_description=(
            "Create a structured planning package for a novel, including premise, "
            "genre, major characters, setting, plot arc, chapter outline, and "
            "continuity review needs."
        ),
        artifact_target="Novel planning package",
        constraints=(
            "Keep it language-native for a conversation engine. Include character "
            "development, setting bible, plot structure, scene drafting plan, and "
            "review/continuity concerns."
        ),
    )

    assert_runtime_bridge_shape(
        cycle,
        label="operator_defined_cycle_runtime_topology_bridge",
    )


def test_runtime_topology_bridge_can_rebuild_without_accumulating_state() -> None:
    cycle = build_demo_microcycle()
    tree = build_objective_tree_from_cycle(cycle)

    topology_a = build_runtime_topology_from_cycle(
        cycle,
        objective_tree=tree,
    )
    topology_b = build_runtime_topology_from_cycle(
        cycle,
        objective_tree=tree,
    )

    assert len(topology_a.agent_nodes_by_ref) == len(topology_b.agent_nodes_by_ref)
    assert len(topology_a.triads_by_ref) == len(topology_b.triads_by_ref)
    assert len(topology_a.links_by_id) == len(topology_b.links_by_id)

    assert validate_runtime_topology(topology_a, objective_tree=tree).is_valid
    assert validate_runtime_topology(topology_b, objective_tree=tree).is_valid

    print("PASS: runtime_topology_bridge_can_rebuild_without_accumulating_state")
    print(f"Topology A agents: {len(topology_a.agent_nodes_by_ref)}")
    print(f"Topology B agents: {len(topology_b.agent_nodes_by_ref)}")
    print(f"Topology A triads: {len(topology_a.triads_by_ref)}")
    print(f"Topology B triads: {len(topology_b.triads_by_ref)}")
    print(f"Topology A links: {len(topology_a.links_by_id)}")
    print(f"Topology B links: {len(topology_b.links_by_id)}")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.8.3 RUNTIME TOPOLOGY BRIDGE TESTS")
    print("=" * 80)

    test_default_cycle_runtime_topology_bridge()
    test_operator_defined_cycle_runtime_topology_bridge()
    test_runtime_topology_bridge_can_rebuild_without_accumulating_state()

    print("=" * 80)
    print("ALL V4.8.3 RUNTIME TOPOLOGY BRIDGE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()