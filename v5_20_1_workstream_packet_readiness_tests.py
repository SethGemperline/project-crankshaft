from __future__ import annotations

import inspect

from objective_agent_any_node_upward_packet import run_any_node_upward_packet_bridge
from objective_agent_parent_bridge import latest_child_agent_output_packet_from_node
from objective_agent_registry import make_objective_agent_registry
from objective_agent_workstream_readiness import (
    OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_MISSING_PACKET,
    OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_READY,
    OBJECTIVE_AGENT_WORKSTREAM_READINESS_VERSION,
    build_higher_consumption_summary_from_workstream_records,
    build_workstream_packet_readiness_report,
    build_workstream_readiness_record,
    format_workstream_packet_readiness_report,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.20.1
# WORKSTREAM PACKET READINESS TESTS
# ============================================================
#
# What this test proves:
# - A higher/root node can inspect its immediate children as workstreams.
# - Story Outline can see Character System as ready after Character System
#   becomes an upward workstream packet.
# - Story Outline does not scrape Character System grandchildren directly.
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


def test_workstream_readiness_contract_exists() -> None:
    import objective_agent_workstream_readiness

    source = inspect.getsource(objective_agent_workstream_readiness)

    assert (
        OBJECTIVE_AGENT_WORKSTREAM_READINESS_VERSION
        == "v5_20_1_workstream_packet_readiness_aggregator"
    )
    assert "class ObjectiveAgentWorkstreamReadinessRecord" in source
    assert "class ObjectiveAgentWorkstreamReadinessReport" in source
    assert "def build_workstream_readiness_record" in source
    assert "def build_workstream_packet_readiness_report" in source
    assert "def format_workstream_packet_readiness_report" in source

    print("PASS: workstream_readiness_contract_exists")
    print()


def test_story_outline_detects_missing_workstream_packets_before_preparation() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    registry = make_objective_agent_registry()

    report = build_workstream_packet_readiness_report(
        tree=tree,
        registry=registry,
        higher_node_id=story_outline.objective_node_id,
        built_at="2026-06-05T09:40:00+00:00",
    )

    assert report.built is True
    assert report.version == OBJECTIVE_AGENT_WORKSTREAM_READINESS_VERSION
    assert report.higher_node_label == "Story Outline"
    assert report.family_resolved is True
    assert report.higher_node_has_children is True
    assert report.higher_node_can_consume_workstreams is True
    assert report.immediate_workstream_count >= 1
    assert report.ready_workstream_count == 0
    assert report.missing_workstream_count == report.immediate_workstream_count
    assert report.blocked_workstream_count == 0
    assert report.unknown_workstream_count == 0
    assert report.all_workstreams_ready is False
    assert report.partial_workstream_readiness is False
    assert report.higher_consumption_ready is False
    assert len(report.missing_workstream_node_ids) == report.immediate_workstream_count
    assert report.ready_workstream_node_ids == []
    assert report.registry_valid is True

    for record in report.workstream_records:
        assert record.has_packet is False
        assert record.packet_ready is False
        assert record.trusted_workstream_packet is False
        assert record.readiness_status == (
            OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_MISSING_PACKET
        )
        assert "workstream_missing_packet" in record.blocking_flags

    print("PASS: story_outline_detects_missing_workstream_packets_before_preparation")
    print()


def test_story_outline_sees_character_system_ready_as_workstream_packet() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    registry, upward_report = run_any_node_upward_packet_bridge(
        tree=tree,
        registry=registry,
        selected_node_id=character_system.objective_node_id,
        run_consumption_if_missing=True,
        prepare_missing_child_packets=True,
        request_id="v5_20_1_character_system_workstream_packet",
        started_at="2026-06-05T09:41:00+00:00",
        completed_at="2026-06-05T09:42:00+00:00",
    )

    assert upward_report.bridged is True

    character_packet = latest_child_agent_output_packet_from_node(character_system)

    assert character_packet is not None
    assert character_packet.packet_id == upward_report.upward_packet_id

    report = build_workstream_packet_readiness_report(
        tree=tree,
        registry=registry,
        higher_node_id=story_outline.objective_node_id,
        built_at="2026-06-05T09:43:00+00:00",
    )

    assert report.built is True
    assert report.higher_node_label == "Story Outline"
    assert report.immediate_workstream_count >= 1
    assert report.ready_workstream_count == 1
    assert report.missing_workstream_count == report.immediate_workstream_count - 1
    assert report.all_workstreams_ready is False
    assert report.partial_workstream_readiness is True
    assert report.higher_consumption_ready is True
    assert character_system.objective_node_id in report.ready_workstream_node_ids
    assert report.registry_valid is True
    assert report.registry_state_count >= 4

    ready_records = [
        record
        for record in report.workstream_records
        if record.readiness_status == OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_READY
    ]

    assert len(ready_records) == 1

    ready_record = ready_records[0]

    assert ready_record.workstream_node_label == "Character System"
    assert ready_record.workstream_node_id == character_system.objective_node_id
    assert ready_record.has_packet is True
    assert ready_record.packet_ready is True
    assert ready_record.trusted_workstream_packet is True
    assert ready_record.packet_id == upward_report.upward_packet_id
    assert ready_record.workstream_ready_summary
    assert ready_record.latest_agent_artifact_ref
    assert ready_record.agent_state_present is True
    assert ready_record.parent_packet_attached is True
    assert ready_record.node_can_now_act_as_workstream_child is True

    assert "Story Outline has 1 ready immediate workstream packet(s)." in (
        report.higher_consumption_summary
    )
    assert "Character System" in report.higher_consumption_summary

    # Important V5.20.1 boundary: readiness scanning does not change structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: story_outline_sees_character_system_ready_as_workstream_packet")
    print(format_workstream_packet_readiness_report(report))
    print()


def test_story_outline_can_require_all_workstreams_ready_and_block_partial_readiness() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, upward_report = run_any_node_upward_packet_bridge(
        tree=tree,
        registry=registry,
        selected_node_id=character_system.objective_node_id,
        run_consumption_if_missing=True,
        prepare_missing_child_packets=True,
        request_id="v5_20_1_require_all_setup",
    )

    assert upward_report.bridged is True

    report = build_workstream_packet_readiness_report(
        tree=tree,
        registry=registry,
        higher_node_id=story_outline.objective_node_id,
        require_all_workstreams_ready=True,
    )

    assert report.built is True
    assert report.ready_workstream_count == 1
    assert report.all_workstreams_ready is False
    assert report.partial_workstream_readiness is True
    assert report.higher_consumption_ready is False
    assert "not_all_workstreams_ready" in report.blocking_flags

    print("PASS: story_outline_can_require_all_workstreams_ready_and_block_partial_readiness")
    print()


def test_workstream_readiness_record_preserves_ready_packet_summary() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, upward_report = run_any_node_upward_packet_bridge(
        tree=tree,
        registry=registry,
        selected_node_id=character_system.objective_node_id,
        run_consumption_if_missing=True,
        prepare_missing_child_packets=True,
        request_id="v5_20_1_record_summary",
    )

    assert upward_report.bridged is True

    record = build_workstream_readiness_record(
        tree=tree,
        registry=registry,
        workstream_node_id=character_system.objective_node_id,
    )

    assert record.workstream_node_label == "Character System"
    assert record.readiness_status == OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_READY
    assert record.packet_id == upward_report.upward_packet_id
    assert record.workstream_ready_summary == upward_report.upward_packet_summary
    assert record.latest_agent_artifact_ref == upward_report.upward_packet_artifact_ref
    assert record.trusted_workstream_packet is True

    print("PASS: workstream_readiness_record_preserves_ready_packet_summary")
    print()


def test_higher_consumption_summary_uses_ready_workstreams_only() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, upward_report = run_any_node_upward_packet_bridge(
        tree=tree,
        registry=registry,
        selected_node_id=character_system.objective_node_id,
        run_consumption_if_missing=True,
        prepare_missing_child_packets=True,
        request_id="v5_20_1_summary_ready",
    )

    assert upward_report.bridged is True

    report = build_workstream_packet_readiness_report(
        tree=tree,
        registry=registry,
        higher_node_id=story_outline.objective_node_id,
    )

    summary = build_higher_consumption_summary_from_workstream_records(
        higher_node_label="Story Outline",
        workstream_records=report.workstream_records,
    )

    assert "Story Outline has 1 ready immediate workstream packet(s)." in summary
    assert "Character System" in summary
    assert "Latest artifact:" in summary
    assert "Story Foundation" not in summary

    print("PASS: higher_consumption_summary_uses_ready_workstreams_only")
    print()


def test_workstream_readiness_blocks_missing_higher_node() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    report = build_workstream_packet_readiness_report(
        tree=tree,
        registry=registry,
        higher_node_id="missing_higher_node",
    )

    assert report.built is False
    assert "selected_node_missing" in report.blocking_flags

    print("PASS: workstream_readiness_blocks_missing_higher_node")
    print()


def test_workstream_readiness_blocks_higher_node_without_children() -> None:
    tree = build_default_novel_objective_tree_static()
    supporting_cast = find_node_by_label(tree, "Supporting Cast")
    registry = make_objective_agent_registry()

    original_children = list(supporting_cast.child_objective_node_ids)
    supporting_cast.child_objective_node_ids = []

    try:
        report = build_workstream_packet_readiness_report(
            tree=tree,
            registry=registry,
            higher_node_id=supporting_cast.objective_node_id,
        )

        assert report.built is False
        assert "higher_node_has_no_immediate_workstreams" in report.blocking_flags

    finally:
        supporting_cast.child_objective_node_ids = original_children

    print("PASS: workstream_readiness_blocks_higher_node_without_children")
    print()


def test_v5_20_1_preserves_architecture_boundaries() -> None:
    import objective_agent_workstream_readiness

    source = inspect.getsource(objective_agent_workstream_readiness)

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

    print("PASS: v5_20_1_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_workstream_readiness_contract_exists()
    test_story_outline_detects_missing_workstream_packets_before_preparation()
    test_story_outline_sees_character_system_ready_as_workstream_packet()
    test_story_outline_can_require_all_workstreams_ready_and_block_partial_readiness()
    test_workstream_readiness_record_preserves_ready_packet_summary()
    test_higher_consumption_summary_uses_ready_workstreams_only()
    test_workstream_readiness_blocks_missing_higher_node()
    test_workstream_readiness_blocks_higher_node_without_children()
    test_v5_20_1_preserves_architecture_boundaries()

    print("ALL V5.20.1 WORKSTREAM PACKET READINESS TESTS PASSED")