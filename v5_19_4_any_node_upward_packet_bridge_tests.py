from __future__ import annotations

import inspect

from objective_agent_any_node_upward_packet import (
    OBJECTIVE_AGENT_ANY_NODE_UPWARD_PACKET_VERSION,
    format_any_node_upward_packet_report,
    run_any_node_upward_packet_bridge,
)
from objective_agent_node_family_resolver import (
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_CHILD,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_INTERMEDIATE,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_WORKSTREAM,
)
from objective_agent_parent_bridge import latest_child_agent_output_packet_from_node
from objective_agent_parent_consumption_cycle import run_parent_agent_consumption_cycle
from objective_agent_parent_packet_bridge import (
    OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION,
)
from objective_agent_registry import get_objective_agent_state_for_node, make_objective_agent_registry
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.19.4
# ANY-NODE UPWARD PACKET BRIDGE TESTS
# ============================================================
#
# What this test proves:
# - Any selected node with consumed parent state and an immediate parent can
#   bridge upward as a workstream packet.
# - Character System can still bridge upward through the generic any-node path.
# - Root/no-parent nodes block cleanly from upward packetization.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No higher/root consumption.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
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


def test_any_node_upward_packet_contract_exists() -> None:
    import objective_agent_any_node_upward_packet

    source = inspect.getsource(objective_agent_any_node_upward_packet)

    assert (
        OBJECTIVE_AGENT_ANY_NODE_UPWARD_PACKET_VERSION
        == "v5_19_4_any_node_upward_packet_bridge"
    )
    assert "class ObjectiveAgentAnyNodeUpwardPacketReport" in source
    assert "def run_any_node_upward_packet_bridge" in source
    assert "def format_any_node_upward_packet_report" in source

    print("PASS: any_node_upward_packet_contract_exists")
    print()


def test_character_system_any_node_upward_packet_bridges_after_consumption() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    registry, consumption = run_parent_agent_consumption_cycle(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        request_id="v5_19_4_prepare_character_consumption",
        prepare_missing_child_packets=True,
        started_at="2026-06-05T08:40:00+00:00",
        completed_at="2026-06-05T08:41:00+00:00",
    )

    assert consumption.ran is True

    registry, report = run_any_node_upward_packet_bridge(
        tree=tree,
        registry=registry,
        selected_node_id=character_system.objective_node_id,
        request_id="v5_19_4_character_upward_packet",
        started_at="2026-06-05T08:42:00+00:00",
        completed_at="2026-06-05T08:43:00+00:00",
    )

    assert report.bridged is True
    assert report.version == OBJECTIVE_AGENT_ANY_NODE_UPWARD_PACKET_VERSION
    assert report.selected_node_label == "Character System"
    assert report.family_resolved is True
    assert report.node_has_parent is True
    assert report.node_has_children is True
    assert report.node_can_consume_child_packets is True
    assert report.node_can_packetize_upward is True
    assert report.parent_consumption_ready_for_packet is True
    assert report.any_node_consumption_ran is False
    assert report.upward_packet_built is True
    assert report.upward_packet_attached is True
    assert report.upward_packet_id
    assert report.upward_packet_summary
    assert report.upward_packet_artifact_ref
    assert report.upward_packet_visible_on_node is True
    assert report.registry_valid is True
    assert report.blocking_flags == []

    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT in report.role_labels
    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_CHILD in report.role_labels
    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_INTERMEDIATE in report.role_labels
    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_WORKSTREAM in report.role_labels

    packet = latest_child_agent_output_packet_from_node(character_system)

    assert packet is not None
    assert packet.packet_id == report.upward_packet_id
    assert packet.parent_ready_summary == report.upward_packet_summary

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state is not None
    assert state.metadata["parent_packet_bridge_version"] == (
        OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION
    )
    assert state.metadata["parent_packet_id"] == report.upward_packet_id
    assert state.metadata["node_can_now_act_as_workstream_child"] is True

    assert report.family_resolution is not None
    assert report.parent_packet_bridge_result is not None
    assert report.parent_packet_bridge_result.bridged is True

    # Important V5.19.4 boundary: upward packet bridge does not change tree structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: character_system_any_node_upward_packet_bridges_after_consumption")
    print(format_any_node_upward_packet_report(report))
    print()


def test_any_node_upward_packet_can_run_consumption_first() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, report = run_any_node_upward_packet_bridge(
        tree=tree,
        registry=registry,
        selected_node_id=character_system.objective_node_id,
        run_consumption_if_missing=True,
        prepare_missing_child_packets=True,
        request_id="v5_19_4_inline_consumption_then_upward",
        started_at="2026-06-05T08:44:00+00:00",
        completed_at="2026-06-05T08:45:00+00:00",
    )

    assert report.bridged is True
    assert report.any_node_consumption_ran is True
    assert report.any_node_consumption_report is not None
    assert report.any_node_consumption_report.ran is True
    assert report.upward_packet_attached is True
    assert report.upward_packet_id

    print("PASS: any_node_upward_packet_can_run_consumption_first")
    print()


def test_any_node_upward_packet_blocks_without_consumed_state() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, report = run_any_node_upward_packet_bridge(
        tree=tree,
        registry=registry,
        selected_node_id=character_system.objective_node_id,
        request_id="v5_19_4_no_consumed_state",
    )

    assert report.bridged is False
    assert report.family_resolved is True
    assert report.node_can_packetize_upward is True
    assert report.blocking_flags
    assert (
        "missing_parent_agent_state" in report.blocking_flags
        or "parent_consumption_not_ready_for_packet" in report.blocking_flags
    )

    print("PASS: any_node_upward_packet_blocks_without_consumed_state")
    print()


def test_any_node_upward_packet_blocks_root_node_without_parent() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    registry = make_objective_agent_registry()

    registry, report = run_any_node_upward_packet_bridge(
        tree=tree,
        registry=registry,
        selected_node_id=story_outline.objective_node_id,
        request_id="v5_19_4_root_no_parent",
    )

    assert report.bridged is False
    assert report.family_resolved is True
    assert report.node_has_parent is False
    assert report.node_can_packetize_upward is False
    assert "selected_node_has_no_immediate_parent" in report.blocking_flags

    print("PASS: any_node_upward_packet_blocks_root_node_without_parent")
    print()


def test_any_node_upward_packet_blocks_missing_node() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, report = run_any_node_upward_packet_bridge(
        tree=tree,
        registry=registry,
        selected_node_id="missing_node",
    )

    assert report.bridged is False
    assert report.family_resolved is False
    assert "selected_node_missing" in report.blocking_flags

    print("PASS: any_node_upward_packet_blocks_missing_node")
    print()


def test_v5_19_4_preserves_architecture_boundaries() -> None:
    import objective_agent_any_node_upward_packet

    source = inspect.getsource(objective_agent_any_node_upward_packet)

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

    print("PASS: v5_19_4_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_any_node_upward_packet_contract_exists()
    test_character_system_any_node_upward_packet_bridges_after_consumption()
    test_any_node_upward_packet_can_run_consumption_first()
    test_any_node_upward_packet_blocks_without_consumed_state()
    test_any_node_upward_packet_blocks_root_node_without_parent()
    test_any_node_upward_packet_blocks_missing_node()
    test_v5_19_4_preserves_architecture_boundaries()

    print("ALL V5.19.4 ANY-NODE UPWARD PACKET BRIDGE TESTS PASSED")