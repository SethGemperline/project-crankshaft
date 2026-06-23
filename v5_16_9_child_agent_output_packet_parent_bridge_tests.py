from __future__ import annotations

import inspect

from objective_agent_leaf_runtime import (
    build_name_options_leaf_delegation_request,
    delegate_execute_and_consume_leaf_for_agent,
)
from objective_agent_leaf_task import make_objective_agent_leaf_task_registry
from objective_agent_parent_bridge import (
    OBJECTIVE_AGENT_CHILD_PACKET_METADATA_KEY,
    OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
    OBJECTIVE_AGENT_PARENT_INPUT_STATUS_MISSING,
    OBJECTIVE_AGENT_PARENT_INPUT_STATUS_READY,
    attach_child_agent_output_packet_to_node_metadata,
    build_and_attach_child_agent_output_packet_from_registry,
    build_child_agent_output_packet_from_state,
    build_parent_agent_input_report,
    format_child_agent_output_packet,
    format_parent_agent_input_report,
    latest_child_agent_output_packet_from_node,
    validate_child_agent_output_packet,
)
from objective_agent_registry import (
    acquire_or_initialize_objective_agent_state_for_node,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.16.9
# CHILD AGENT OUTPUT PACKET / PARENT INPUT BRIDGE TESTS
# ============================================================
#
# Purpose:
# - Prove completed child ObjectiveAgent state can become a parent-ready packet.
# - Prove child packet metadata attaches to the existing child node.
# - Prove a parent can gather immediate child-agent packets.
# - Prove parent input report stays blocked until all immediate children are ready.
# - Preserve rule: parent consumes child-agent packets, not raw leaf internals.
#
# Boundary:
# - Packet/metadata/readiness bridge only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution in this module.
# - No parent-agent synthesis.
# - No autonomous traversal.


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def child_ids_snapshot(tree) -> dict[str, list[str]]:
    return {
        node_id: list(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }


def prepare_child_agent_with_leaf_result(tree, label: str, time_marker: str):
    node = find_node_by_label(tree, label)

    agent_registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    request = build_name_options_leaf_delegation_request(
        objective_node_id=node.objective_node_id,
        requested_by=f"v5_16_9_{time_marker}",
    )

    agent_registry, leaf_registry, delegation_result = (
        delegate_execute_and_consume_leaf_for_agent(
            tree=tree,
            agent_registry=agent_registry,
            leaf_registry=leaf_registry,
            request=request,
            created_at=f"2026-06-04T18:{time_marker}:00+00:00",
            executed_at=f"2026-06-04T18:{time_marker}:10+00:00",
            consumed_at=f"2026-06-04T18:{time_marker}:20+00:00",
        )
    )

    assert delegation_result.delegated is True

    state = get_objective_agent_state_for_node(
        agent_registry,
        node.objective_node_id,
    )

    assert state is not None

    return agent_registry, leaf_registry, node, state


def test_parent_bridge_contract_exists() -> None:
    import objective_agent_parent_bridge

    source = inspect.getsource(objective_agent_parent_bridge)

    assert (
        OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION
        == "v5_16_9_child_agent_output_packet_parent_input_bridge"
    )

    assert "class ObjectiveAgentChildOutputPacket" in source
    assert "class ObjectiveAgentParentInputReport" in source
    assert "def build_child_agent_output_packet_from_state" in source
    assert "def attach_child_agent_output_packet_to_node_metadata" in source
    assert "def build_parent_agent_input_report" in source

    print("PASS: parent_bridge_contract_exists")
    print()


def test_build_child_agent_packet_from_protagonist_leaf_state() -> None:
    tree = build_default_novel_objective_tree_static()
    agent_registry, leaf_registry, protagonist, state = (
        prepare_child_agent_with_leaf_result(tree, "Protagonist", "00")
    )

    packet = build_child_agent_output_packet_from_state(
        agent_state=state,
        created_at="2026-06-04T18:01:00+00:00",
    )

    assert packet.built is True
    assert packet.version == OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION
    assert packet.child_agent_id == state.agent_id
    assert packet.child_node_id == protagonist.objective_node_id
    assert packet.child_node_label == "Protagonist"
    assert packet.parent_node_id == state.parent_node_id
    assert packet.cycle_index == state.cycle_index
    assert packet.latest_agent_artifact_ref == state.latest_agent_artifact_ref
    assert packet.direct_leaf_task_refs == state.leaf_task_refs
    assert packet.consumed_leaf_task_refs == state.consumed_leaf_task_refs
    assert "Consumed direct leaf tasks:" in packet.parent_ready_summary
    assert packet.metadata["parent_consumes_child_agent_packet_not_raw_leaf_tree"] is True

    assert validate_child_agent_output_packet(packet) is True

    print("PASS: build_child_agent_packet_from_protagonist_leaf_state")
    print(format_child_agent_output_packet(packet))
    print()


def test_attach_child_agent_packet_to_child_node_metadata() -> None:
    tree = build_default_novel_objective_tree_static()
    structure_before = child_ids_snapshot(tree)

    agent_registry, leaf_registry, protagonist, state = (
        prepare_child_agent_with_leaf_result(tree, "Protagonist", "05")
    )

    packet = build_child_agent_output_packet_from_state(
        agent_state=state,
        created_at="2026-06-04T18:06:00+00:00",
    )

    result = attach_child_agent_output_packet_to_node_metadata(
        tree=tree,
        child_node_id=protagonist.objective_node_id,
        packet=packet,
        attached_at="2026-06-04T18:07:00+00:00",
    )

    assert result.attached is True
    assert result.child_node_label == "Protagonist"
    assert result.packet_id == packet.packet_id
    assert result.attached_packet_count == 1

    assert OBJECTIVE_AGENT_CHILD_PACKET_METADATA_KEY in protagonist.metadata

    reloaded = latest_child_agent_output_packet_from_node(protagonist)

    assert reloaded is not None
    assert reloaded.packet_id == packet.packet_id
    assert reloaded.latest_agent_artifact_ref == packet.latest_agent_artifact_ref
    assert validate_child_agent_output_packet(reloaded) is True

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: attach_child_agent_packet_to_child_node_metadata")
    print(result.to_dict())
    print()


def test_parent_input_report_missing_until_all_children_have_packets() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")

    agent_registry, leaf_registry, protagonist, state = (
        prepare_child_agent_with_leaf_result(tree, "Protagonist", "10")
    )

    packet, attach_result = build_and_attach_child_agent_output_packet_from_registry(
        tree=tree,
        registry=agent_registry,
        child_node_id=protagonist.objective_node_id,
        created_at="2026-06-04T18:11:00+00:00",
        attached_at="2026-06-04T18:12:00+00:00",
    )

    assert packet.built is True
    assert attach_result.attached is True

    report = build_parent_agent_input_report(
        tree=tree,
        registry=agent_registry,
        parent_node_id=character_system.objective_node_id,
    )

    assert report.built is True
    assert report.parent_node_label == "Character System"
    assert report.immediate_child_count == 3
    assert report.ready_child_packet_count == 1
    assert report.missing_child_packet_count == 2
    assert report.ready_for_parent_agent_cycle is False
    assert report.parent_input_status == OBJECTIVE_AGENT_PARENT_INPUT_STATUS_MISSING
    assert "Protagonist" in report.ready_child_labels
    assert "Antagonist / Opposition" in report.missing_child_labels
    assert "Supporting Cast" in report.missing_child_labels

    print("PASS: parent_input_report_missing_until_all_children_have_packets")
    print(format_parent_agent_input_report(report))
    print()


def test_parent_input_report_ready_when_all_character_children_have_packets() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    structure_before = child_ids_snapshot(tree)

    merged_agent_registry = make_objective_agent_registry()

    for label, marker in [
        ("Protagonist", "20"),
        ("Antagonist / Opposition", "21"),
        ("Supporting Cast", "22"),
    ]:
        node = find_node_by_label(tree, label)

        request = build_name_options_leaf_delegation_request(
            objective_node_id=node.objective_node_id,
            requested_by=f"v5_16_9_{marker}",
        )

        leaf_registry = make_objective_agent_leaf_task_registry()

        merged_agent_registry, leaf_registry, delegation_result = (
            delegate_execute_and_consume_leaf_for_agent(
                tree=tree,
                agent_registry=merged_agent_registry,
                leaf_registry=leaf_registry,
                request=request,
                created_at=f"2026-06-04T18:{marker}:00+00:00",
                executed_at=f"2026-06-04T18:{marker}:10+00:00",
                consumed_at=f"2026-06-04T18:{marker}:20+00:00",
            )
        )

        assert delegation_result.delegated is True

        packet, attach_result = build_and_attach_child_agent_output_packet_from_registry(
            tree=tree,
            registry=merged_agent_registry,
            child_node_id=node.objective_node_id,
            created_at=f"2026-06-04T18:{marker}:30+00:00",
            attached_at=f"2026-06-04T18:{marker}:40+00:00",
        )

        assert packet.built is True
        assert attach_result.attached is True

    merged_agent_registry, parent_binding = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=merged_agent_registry,
        objective_node_id=character_system.objective_node_id,
        agent_id="agent_character_system_v5_16_9_parent_input",
        bind_to_node_metadata=True,
        created_at="2026-06-04T18:30:00+00:00",
        bound_at="2026-06-04T18:31:00+00:00",
    )

    assert parent_binding.bound is True

    report = build_parent_agent_input_report(
        tree=tree,
        registry=merged_agent_registry,
        parent_node_id=character_system.objective_node_id,
    )

    assert report.built is True
    assert report.parent_node_label == "Character System"
    assert report.parent_agent_id == "agent_character_system_v5_16_9_parent_input"
    assert report.immediate_child_count == 3
    assert report.ready_child_packet_count == 3
    assert report.missing_child_packet_count == 0
    assert report.ready_for_parent_agent_cycle is True
    assert report.parent_input_status == OBJECTIVE_AGENT_PARENT_INPUT_STATUS_READY
    assert report.ready_child_labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]
    assert report.missing_child_labels == []
    assert len(report.child_packets) == 3

    for packet in report.child_packets:
        assert packet.latest_agent_artifact_ref
        assert packet.parent_ready_summary
        assert packet.consumed_leaf_task_refs

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: parent_input_report_ready_when_all_character_children_have_packets")
    print(format_parent_agent_input_report(report))
    print()


def test_child_packet_blocks_when_agent_state_lacks_artifact() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    agent_registry = make_objective_agent_registry()

    agent_registry, binding = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=agent_registry,
        objective_node_id=protagonist.objective_node_id,
        agent_id="agent_protagonist_missing_artifact_v5_16_9",
        bind_to_node_metadata=True,
        created_at="2026-06-04T18:40:00+00:00",
        bound_at="2026-06-04T18:41:00+00:00",
    )

    assert binding.bound is True

    state = get_objective_agent_state_for_node(
        agent_registry,
        protagonist.objective_node_id,
    )

    assert state is not None

    packet = build_child_agent_output_packet_from_state(
        agent_state=state,
        created_at="2026-06-04T18:42:00+00:00",
    )

    assert packet.built is False
    assert "missing_local_state_summary" in packet.blocking_flags
    assert "missing_latest_agent_artifact_ref" in packet.blocking_flags
    assert "missing_agent_cycle_history" in packet.blocking_flags
    assert validate_child_agent_output_packet(packet) is False

    result = attach_child_agent_output_packet_to_node_metadata(
        tree=tree,
        child_node_id=protagonist.objective_node_id,
        packet=packet,
        attached_at="2026-06-04T18:43:00+00:00",
    )

    assert result.attached is False
    assert "child_packet_not_ready" in result.blocking_flags or result.blocking_flags

    print("PASS: child_packet_blocks_when_agent_state_lacks_artifact")
    print(format_child_agent_output_packet(packet))
    print()


def test_v5_16_9_preserves_architecture_boundaries() -> None:
    import objective_agent_parent_bridge

    source = inspect.getsource(objective_agent_parent_bridge)

    forbidden = [
        "from runtime_task import",
        "import runtime_task",
        "from runtime_topology import",
        "import runtime_topology",
        "RuntimeTask(",
        "RuntimeTopology(",
        "request_ai_decomposition_proposal",
        "request_grounded_node_ai_collaboration_turn",
        "OllamaAIDecompositionClient",
        "tk.",
        "messagebox",
        "attach_parent_synthesis_artifact_to_objective_node(",
        "generate_higher_synthesis_root_draft_from_packet(",
        "build_parent_workstream_synthesis_artifact_from_immediate_sources(",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_16_9_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_parent_bridge_contract_exists()
    test_build_child_agent_packet_from_protagonist_leaf_state()
    test_attach_child_agent_packet_to_child_node_metadata()
    test_parent_input_report_missing_until_all_children_have_packets()
    test_parent_input_report_ready_when_all_character_children_have_packets()
    test_child_packet_blocks_when_agent_state_lacks_artifact()
    test_v5_16_9_preserves_architecture_boundaries()

    print("ALL V5.16.9 CHILD AGENT OUTPUT PACKET / PARENT BRIDGE TESTS PASSED")