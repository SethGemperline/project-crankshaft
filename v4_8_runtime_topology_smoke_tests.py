from __future__ import annotations

from microcycle import build_demo_microcycle

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    build_objective_tree_from_cycle,
    make_objective_tree,
)

from runtime_topology import (
    RUNTIME_TRIAD_STATUS_ACTIVE,
    RUNTIME_TRIAD_STATUS_PROPOSED,
    TOPOLOGY_LINK_TYPE_REFERENCE,
    build_runtime_topology_from_cycle,
    format_runtime_topology,
    format_runtime_topology_validation_result,
    make_runtime_topology,
    validate_runtime_topology,
)


# ============================================================
# PROJECT CRANKSHAFT V4.8
# RUNTIME TOPOLOGY SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove runtime agent nodes can be represented.
# - Prove runtime triad cells can be represented.
# - Prove triads can contain agent nodes.
# - Prove parent/child triad links can be represented.
# - Prove triads can be assigned to objective tree nodes.
# - Prove the current Microcycle can become a RuntimeTopology snapshot.
#
# Boundary:
# - No live multi-triad runtime.
# - No autonomous triad spawning.
# - No routing.
# - No parent-triad orchestration.
# - No Microcycle mutation.
# - No Judgment or Completion changes.


def build_sample_objective_tree():
    tree = make_objective_tree(label="Build RPG Prototype")

    root = tree.add_root_node(
        label="Build RPG Prototype",
        objective_field_ref="field_root_rpg",
        description="Create a compact RPG prototype plan.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    combat = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Combat Design",
        objective_field_ref="field_combat",
        description="Define the tutorial combat loop.",
    )

    world = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="World Design",
        objective_field_ref="field_world",
        description="Define the starter region.",
    )

    return tree, root, combat, world


def assert_topology_valid(topology, *, label: str, objective_tree=None) -> None:
    result = validate_runtime_topology(
        topology,
        objective_tree=objective_tree,
    )

    assert result.is_valid, (
        f"{label}: expected valid runtime topology, warnings={result.warning_flags}"
    )

    print(f"PASS: {label}")
    print(format_runtime_topology(topology))
    print()
    print(format_runtime_topology_validation_result(result))
    print()


def test_create_agent_nodes_and_triad_cell() -> None:
    tree, root, combat, world = build_sample_objective_tree()
    topology = make_runtime_topology(label="RPG Runtime Topology")

    topology.add_agent_node(
        node_ref="agent_planner",
        label="Planner Agent",
        role_name="Planner / Interpreter",
    )
    topology.add_agent_node(
        node_ref="agent_builder",
        label="Builder Agent",
        role_name="Producer / Builder",
    )
    topology.add_agent_node(
        node_ref="agent_reviewer",
        label="Reviewer Agent",
        role_name="Reviewer / Verifier",
    )

    topology.register_triad_cell(
        triad_ref="triad_combat",
        label="Combat Design Triad",
        agent_node_refs=[
            "agent_planner",
            "agent_builder",
            "agent_reviewer",
        ],
        assigned_objective_node_id=combat.objective_node_id,
        status=RUNTIME_TRIAD_STATUS_ACTIVE,
        purpose="Work on combat design.",
    )

    assert topology.has_agent_node("agent_planner")
    assert topology.has_triad_cell("triad_combat")
    assert len(topology.get_agents_for_triad("triad_combat")) == 3

    assert_topology_valid(
        topology,
        label="create_agent_nodes_and_triad_cell",
        objective_tree=tree,
    )


def test_add_agent_to_existing_triad() -> None:
    topology = make_runtime_topology(label="Manual Add Agent Test")

    topology.add_agent_node(
        node_ref="agent_a",
        label="Agent A",
        role_name="Planner / Interpreter",
    )

    topology.register_triad_cell(
        triad_ref="triad_001",
        label="Worker Triad 1",
        status=RUNTIME_TRIAD_STATUS_PROPOSED,
    )

    topology.add_agent_to_triad(
        node_ref="agent_a",
        triad_ref="triad_001",
    )

    agent = topology.get_agent_node("agent_a")
    triad = topology.get_triad_cell("triad_001")

    assert agent.assigned_triad_ref == triad.triad_ref
    assert agent.node_ref in triad.agent_node_refs

    assert_topology_valid(
        topology,
        label="add_agent_to_existing_triad",
    )


def test_parent_child_triad_linking() -> None:
    tree, root, combat, world = build_sample_objective_tree()
    topology = make_runtime_topology(label="Parent Child Triad Test")

    topology.register_triad_cell(
        triad_ref="triad_root",
        label="Root Coordination Triad",
        assigned_objective_node_id=root.objective_node_id,
        status=RUNTIME_TRIAD_STATUS_ACTIVE,
        purpose="Coordinate the parent objective.",
    )

    topology.register_triad_cell(
        triad_ref="triad_combat",
        label="Combat Design Triad",
        assigned_objective_node_id=combat.objective_node_id,
        status=RUNTIME_TRIAD_STATUS_PROPOSED,
        purpose="Work on combat design.",
        parent_triad_ref="triad_root",
    )

    parent = topology.get_parent_triad("triad_combat")
    children = topology.get_child_triads("triad_root")

    assert parent is not None
    assert parent.triad_ref == "triad_root"
    assert len(children) == 1
    assert children[0].triad_ref == "triad_combat"

    assert_topology_valid(
        topology,
        label="parent_child_triad_linking",
        objective_tree=tree,
    )


def test_assign_triad_to_objective_node() -> None:
    tree, root, combat, world = build_sample_objective_tree()
    topology = make_runtime_topology(label="Assignment Test")

    topology.register_triad_cell(
        triad_ref="triad_assignment",
        label="Assignment Triad",
    )

    topology.assign_triad_to_objective_node(
        triad_ref="triad_assignment",
        objective_node_id=world.objective_node_id,
    )

    triad = topology.get_triad_cell("triad_assignment")

    assert triad.assigned_objective_node_id == world.objective_node_id

    assert_topology_valid(
        topology,
        label="assign_triad_to_objective_node",
        objective_tree=tree,
    )


def test_build_topology_from_current_cycle() -> None:
    cycle = build_demo_microcycle()
    tree = build_objective_tree_from_cycle(cycle)

    topology = build_runtime_topology_from_cycle(
        cycle,
        objective_tree=tree,
    )

    assert topology.has_triad_cell(cycle.triad.triad_id)

    for node in cycle.nodes:
        assert topology.has_agent_node(node.node_id)

    triad = topology.get_triad_cell(cycle.triad.triad_id)

    assert len(triad.agent_node_refs) == len(cycle.nodes)
    assert triad.assigned_objective_node_id is not None

    assert_topology_valid(
        topology,
        label="build_topology_from_current_cycle",
        objective_tree=tree,
    )


def test_validation_catches_missing_agent_ref() -> None:
    topology = make_runtime_topology(label="Broken Missing Agent Test")

    topology.register_triad_cell(
        triad_ref="triad_broken",
        label="Broken Triad",
    )

    triad = topology.get_triad_cell("triad_broken")
    triad.agent_node_refs.append("missing_agent")

    result = validate_runtime_topology(topology)

    assert not result.is_valid
    assert "triad_references_missing_agent" in result.warning_flags

    print("PASS: validation_catches_missing_agent_ref")
    print(format_runtime_topology(topology))
    print()
    print(format_runtime_topology_validation_result(result))
    print()


def test_validation_catches_missing_objective_assignment() -> None:
    tree, root, combat, world = build_sample_objective_tree()
    topology = make_runtime_topology(label="Broken Objective Assignment Test")

    topology.register_triad_cell(
        triad_ref="triad_broken_assignment",
        label="Broken Assignment Triad",
        assigned_objective_node_id="missing_objective_node",
    )

    result = validate_runtime_topology(
        topology,
        objective_tree=tree,
    )

    assert not result.is_valid
    assert "triad_assigned_to_missing_objective_node" in result.warning_flags

    print("PASS: validation_catches_missing_objective_assignment")
    print(format_runtime_topology(topology))
    print()
    print(format_runtime_topology_validation_result(result))
    print()


def test_building_topology_does_not_mutate_microcycle() -> None:
    cycle = build_demo_microcycle()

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
    topology = build_runtime_topology_from_cycle(
        cycle,
        objective_tree=tree,
    )

    assert validate_runtime_topology(topology, objective_tree=tree).is_valid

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

    print("PASS: building_topology_does_not_mutate_microcycle")
    print(f"Reports unchanged: {report_count_before}")
    print(f"Packets unchanged: {packet_count_before}")
    print(f"Validations unchanged: {validation_count_before}")
    print(f"Completion decisions unchanged: {completion_count_before}")
    print(f"Pairwise judgment observations unchanged: {pairwise_count_before}")
    print(f"Local structure observations unchanged: {local_count_before}")
    print(f"Packet temporal observations unchanged: {temporal_count_before}")
    print()

def test_reassign_triad_to_objective_replaces_stale_assignment_link() -> None:
    tree, root, combat, world = build_sample_objective_tree()
    topology = make_runtime_topology(label="Reassignment Test")

    topology.register_triad_cell(
        triad_ref="triad_reassign",
        label="Reassignment Triad",
        assigned_objective_node_id=combat.objective_node_id,
    )

    topology.assign_triad_to_objective_node(
        triad_ref="triad_reassign",
        objective_node_id=world.objective_node_id,
    )

    triad = topology.get_triad_cell("triad_reassign")

    assert triad.assigned_objective_node_id == world.objective_node_id

    assignment_links = [
        link
        for link in topology.links_by_id.values()
        if link.source_ref == "triad_reassign"
        and link.link_type == "assignment"
    ]

    assert len(assignment_links) == 1
    assert assignment_links[0].target_ref == world.objective_node_id

    assert_topology_valid(
        topology,
        label="reassign_triad_to_objective_replaces_stale_assignment_link",
        objective_tree=tree,
    )

def test_add_reference_link_between_runtime_objects() -> None:
    topology = make_runtime_topology(label="Manual Reference Link Test")

    topology.add_agent_node(
        node_ref="agent_story_architect",
        label="Story Architect",
        role_name="Story Architect",
    )

    topology.add_agent_node(
        node_ref="agent_continuity_checker",
        label="Continuity Checker",
        role_name="Continuity Checker",
    )

    link = topology.add_link(
        source_ref="agent_story_architect",
        target_ref="agent_continuity_checker",
        link_type=TOPOLOGY_LINK_TYPE_REFERENCE,
        label="story_architect_references_continuity_checker",
        notes="Manual topology-only reference link.",
    )

    assert link.link_id in topology.links_by_id
    assert topology.has_link_between(
        source_ref="agent_story_architect",
        target_ref="agent_continuity_checker",
        link_type=TOPOLOGY_LINK_TYPE_REFERENCE,
    )

    assert_topology_valid(
        topology,
        label="add_reference_link_between_runtime_objects",
    )

def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.8 RUNTIME TOPOLOGY SMOKE TESTS")
    print("=" * 80)

    test_create_agent_nodes_and_triad_cell()
    test_add_agent_to_existing_triad()
    test_parent_child_triad_linking()
    test_assign_triad_to_objective_node()
    test_reassign_triad_to_objective_replaces_stale_assignment_link()
    test_add_reference_link_between_runtime_objects()
    test_build_topology_from_current_cycle()
    test_validation_catches_missing_agent_ref()
    test_validation_catches_missing_objective_assignment()
    test_building_topology_does_not_mutate_microcycle()

    print("=" * 80)
    print("ALL V4.8 RUNTIME TOPOLOGY SMOKE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()