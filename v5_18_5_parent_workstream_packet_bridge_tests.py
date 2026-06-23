from __future__ import annotations

import inspect

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_READY,
)
from objective_agent_parent_bridge import latest_child_agent_output_packet_from_node
from objective_agent_parent_consumption_cycle import (
    OBJECTIVE_AGENT_PARENT_CONSUMPTION_STATUS_CONSUMED,
    run_parent_agent_consumption_cycle,
)
from objective_agent_parent_packet_bridge import (
    OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION,
    OBJECTIVE_AGENT_PARENT_PACKET_STATUS_ATTACHED,
    bridge_parent_state_to_workstream_packet,
    enrich_parent_state_for_upward_packet,
    format_parent_packet_bridge_result,
    run_parent_workstream_packet_bridge,
    state_has_parent_consumption_ready_for_packet,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.18.5
# PARENT / WORKSTREAM PACKET BRIDGE TESTS
# ============================================================
#
# What this test proves:
# - Character System can consume child packets, then become packet-ready upward.
# - The same node can act as parent to its children and child/workstream to a
#   higher/root node.
# - The parent/workstream packet is attached to Character System node metadata.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No higher/root consumption yet.
# - No Judgment routing/control.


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


def prepare_consumed_character_system_parent():
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, consumption = run_parent_agent_consumption_cycle(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        request_id="v5_18_5_prepare_parent_consumption",
        prepare_missing_child_packets=True,
        started_at="2026-06-05T07:20:00+00:00",
        completed_at="2026-06-05T07:21:00+00:00",
    )

    assert consumption.ran is True

    return tree, registry, character_system, consumption


def test_parent_packet_bridge_contract_exists() -> None:
    import objective_agent_parent_packet_bridge

    source = inspect.getsource(objective_agent_parent_packet_bridge)

    assert (
        OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION
        == "v5_18_5_parent_workstream_packet_bridge"
    )
    assert "class ObjectiveAgentParentPacketBridgeResult" in source
    assert "def state_has_parent_consumption_ready_for_packet" in source
    assert "def enrich_parent_state_for_upward_packet" in source
    assert "def bridge_parent_state_to_workstream_packet" in source
    assert "def run_parent_workstream_packet_bridge" in source

    print("PASS: parent_packet_bridge_contract_exists")
    print()


def test_parent_state_ready_detector_requires_consumed_parent_state() -> None:
    tree, registry, character_system, consumption = prepare_consumed_character_system_parent()

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state is not None
    assert state.metadata["parent_consumption_status"] == (
        OBJECTIVE_AGENT_PARENT_CONSUMPTION_STATUS_CONSUMED
    )
    assert state_has_parent_consumption_ready_for_packet(state) is True

    print("PASS: parent_state_ready_detector_requires_consumed_parent_state")
    print()


def test_enrich_parent_state_for_upward_packet_marks_workstream_child_role() -> None:
    tree, registry, character_system, consumption = prepare_consumed_character_system_parent()

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state is not None

    enriched = enrich_parent_state_for_upward_packet(
        state=state,
        updated_at="2026-06-05T07:22:00+00:00",
    )

    assert enriched.metadata["parent_packet_bridge_version"] == (
        OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION
    )
    assert enriched.metadata["parent_packet_ready_for_higher_consumption"] is True
    assert enriched.metadata["node_can_now_act_as_workstream_child"] is True
    assert enriched.metadata["does_not_run_higher_consumption"] is True
    assert enriched.metadata["does_not_create_runtime_task"] is True
    assert enriched.metadata["does_not_mutate_runtime_topology"] is True

    print("PASS: enrich_parent_state_for_upward_packet_marks_workstream_child_role")
    print()


def test_bridge_parent_state_to_workstream_packet_attaches_packet() -> None:
    tree, registry, character_system, consumption = prepare_consumed_character_system_parent()
    structure_before = child_ids_snapshot(tree)

    registry, result = bridge_parent_state_to_workstream_packet(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        attached_at="2026-06-05T07:23:00+00:00",
    )

    assert result.bridged is True
    assert result.version == OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION
    assert result.parent_node_label == "Character System"
    assert result.agent_status == OBJECTIVE_AGENT_STATUS_READY
    assert result.parent_consumption_present is True
    assert result.parent_consumption_status == (
        OBJECTIVE_AGENT_PARENT_CONSUMPTION_STATUS_CONSUMED
    )
    assert result.packet_built is True
    assert result.packet_attached is True
    assert result.packet_id
    assert result.parent_ready_summary
    assert result.packet_artifact_ref
    assert result.node_metadata_refreshed is True
    assert result.registry_valid is True
    assert result.blocking_flags == []

    packet = latest_child_agent_output_packet_from_node(character_system)

    assert packet is not None
    assert packet.packet_id == result.packet_id
    assert packet.parent_ready_summary == result.parent_ready_summary
    assert packet.latest_agent_artifact_ref == result.packet_artifact_ref

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state is not None
    assert state.metadata["parent_packet_bridge_version"] == (
        OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION
    )
    assert state.metadata["parent_packet_status"] == (
        OBJECTIVE_AGENT_PARENT_PACKET_STATUS_ATTACHED
    )
    assert state.metadata["parent_packet_id"] == result.packet_id
    assert state.metadata["parent_packet_attached"] is True
    assert state.metadata["node_can_now_act_as_workstream_child"] is True
    assert state.metadata["does_not_run_higher_consumption"] is True

    node_payload = character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["parent_packet_bridge_version"] == (
        OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION
    )
    assert node_payload["parent_packet_status"] == (
        OBJECTIVE_AGENT_PARENT_PACKET_STATUS_ATTACHED
    )
    assert node_payload["parent_packet_id"] == result.packet_id
    assert node_payload["node_can_now_act_as_workstream_child"] is True

    # Important V5.18.5 boundary: packet bridge does not change tree structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: bridge_parent_state_to_workstream_packet_attaches_packet")
    print(format_parent_packet_bridge_result(result))
    print()


def test_run_parent_workstream_packet_bridge_can_run_consumption_first() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, result = run_parent_workstream_packet_bridge(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        run_consumption_if_missing=True,
        prepare_missing_child_packets=True,
        request_id="v5_18_5_inline_consumption_then_packet",
        started_at="2026-06-05T07:24:00+00:00",
        completed_at="2026-06-05T07:25:00+00:00",
    )

    assert result.bridged is True
    assert result.consumption_cycle_result is not None
    assert result.consumption_cycle_result.ran is True
    assert result.packet_attached is True
    assert result.packet_id

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state is not None
    assert state.metadata["parent_consumption_status"] == (
        OBJECTIVE_AGENT_PARENT_CONSUMPTION_STATUS_CONSUMED
    )
    assert state.metadata["parent_packet_attached"] is True

    print("PASS: run_parent_workstream_packet_bridge_can_run_consumption_first")
    print()


def test_parent_packet_bridge_blocks_without_consumed_parent_state() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, result = bridge_parent_state_to_workstream_packet(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        attached_at="2026-06-05T07:26:00+00:00",
    )

    assert result.bridged is False
    assert "missing_parent_agent_state" in result.blocking_flags

    print("PASS: parent_packet_bridge_blocks_without_consumed_parent_state")
    print()


def test_parent_packet_bridge_blocks_state_without_parent_consumption() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    # Create blocked parent state by attempting consumption without child packets.
    registry, consumption = run_parent_agent_consumption_cycle(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        request_id="v5_18_5_blocked_parent_setup",
    )

    assert consumption.ran is False

    registry, result = bridge_parent_state_to_workstream_packet(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        attached_at="2026-06-05T07:27:00+00:00",
    )

    assert result.bridged is False
    assert "parent_consumption_not_ready_for_packet" in result.blocking_flags

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_BLOCKED

    print("PASS: parent_packet_bridge_blocks_state_without_parent_consumption")
    print()


def test_parent_packet_bridge_blocks_missing_parent_node() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, result = bridge_parent_state_to_workstream_packet(
        tree=tree,
        registry=registry,
        parent_node_id="missing_parent",
    )

    assert result.bridged is False
    assert "parent_node_missing" in result.blocking_flags
    assert registry.states_by_node_id == {}

    print("PASS: parent_packet_bridge_blocks_missing_parent_node")
    print()


def test_v5_18_5_preserves_architecture_boundaries() -> None:
    import objective_agent_parent_packet_bridge

    source = inspect.getsource(objective_agent_parent_packet_bridge)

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
        "execute_and_update_objective_agent_leaf_task",
        "run_parent_agent_child_packet_cycle(",
        "cosine_similarity",
        "from embedding",
        "import embedding",
        "get_embedding",
        "build_embedding",
        "import requests",
        "from requests",
        "requests.get(",
        "requests.post(",
        "requests.request(",
        "urllib",
        "httpx",
        "aiohttp",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_18_5_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_parent_packet_bridge_contract_exists()
    test_parent_state_ready_detector_requires_consumed_parent_state()
    test_enrich_parent_state_for_upward_packet_marks_workstream_child_role()
    test_bridge_parent_state_to_workstream_packet_attaches_packet()
    test_run_parent_workstream_packet_bridge_can_run_consumption_first()
    test_parent_packet_bridge_blocks_without_consumed_parent_state()
    test_parent_packet_bridge_blocks_state_without_parent_consumption()
    test_parent_packet_bridge_blocks_missing_parent_node()
    test_v5_18_5_preserves_architecture_boundaries()

    print("ALL V5.18.5 PARENT / WORKSTREAM PACKET BRIDGE TESTS PASSED")