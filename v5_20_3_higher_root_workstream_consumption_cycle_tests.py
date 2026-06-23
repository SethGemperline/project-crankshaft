from __future__ import annotations

import inspect

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_READY,
)
from objective_agent_any_node_upward_packet import run_any_node_upward_packet_bridge
from objective_agent_higher_consumption import build_higher_consumption_context
from objective_agent_higher_consumption_cycle import (
    OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION,
    OBJECTIVE_AGENT_HIGHER_CONSUMPTION_STATUS_CONSUMED,
    apply_higher_consumption_artifact_to_agent_state,
    build_deterministic_higher_consumption_artifact,
    format_higher_consumption_cycle_result,
    run_higher_root_workstream_consumption_cycle,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.20.3
# HIGHER / ROOT WORKSTREAM CONSUMPTION CYCLE TESTS
# ============================================================
#
# What this test proves:
# - Story Outline can consume ready immediate workstream packets.
# - Character System can feed Story Outline through an upward workstream packet.
# - Higher/root consumption updates Story Outline ObjectiveAgent state.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No final/root output file yet.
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


def prepare_story_outline_with_character_system_workstream():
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
        request_id="v5_20_3_character_system_workstream_packet",
        started_at="2026-06-05T10:20:00+00:00",
        completed_at="2026-06-05T10:21:00+00:00",
    )

    assert upward_report.bridged is True

    return tree, registry, story_outline, character_system, upward_report


def test_higher_consumption_cycle_contract_exists() -> None:
    import objective_agent_higher_consumption_cycle

    source = inspect.getsource(objective_agent_higher_consumption_cycle)

    assert (
        OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION
        == "v5_20_3_higher_root_workstream_consumption_cycle"
    )
    assert "class ObjectiveAgentHigherConsumptionArtifact" in source
    assert "class ObjectiveAgentHigherConsumptionCycleResult" in source
    assert "def build_deterministic_higher_consumption_artifact" in source
    assert "def apply_higher_consumption_artifact_to_agent_state" in source
    assert "def run_higher_root_workstream_consumption_cycle" in source

    print("PASS: higher_consumption_cycle_contract_exists")
    print()


def test_story_outline_consumes_ready_character_system_workstream_packet() -> None:
    tree, registry, story_outline, character_system, upward_report = (
        prepare_story_outline_with_character_system_workstream()
    )
    structure_before = child_ids_snapshot(tree)

    registry, result = run_higher_root_workstream_consumption_cycle(
        tree=tree,
        registry=registry,
        higher_node_id=story_outline.objective_node_id,
        request_id="v5_20_3_story_outline_consumption",
        started_at="2026-06-05T10:22:00+00:00",
        completed_at="2026-06-05T10:23:00+00:00",
    )

    assert result.ran is True
    assert result.version == OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION
    assert result.higher_node_label == "Story Outline"
    assert result.status_after == OBJECTIVE_AGENT_STATUS_READY
    assert result.context_built is True
    assert result.provider_request_built is True
    assert result.deterministic_higher_result_built is True
    assert result.higher_state_updated is True
    assert result.node_metadata_refreshed is True
    assert result.immediate_workstream_count >= 1
    assert result.consumed_workstream_packet_count == 1
    assert result.consumed_workstream_packet_ids == [
        upward_report.upward_packet_id
    ]
    assert result.latest_higher_artifact_ref
    assert result.higher_state_summary
    assert result.higher_output_ready_summary
    assert result.require_all_workstreams_ready is False
    assert result.partial_workstream_readiness is True
    assert result.all_workstreams_ready is False
    assert result.registry_valid is True
    assert result.blocking_flags == []

    state = get_objective_agent_state_for_node(
        registry,
        story_outline.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_READY
    assert state.cycle_index == 1
    assert state.latest_agent_artifact_ref == result.latest_higher_artifact_ref
    assert state.local_state_summary == result.higher_state_summary
    assert state.metadata["higher_consumption_cycle_version"] == (
        OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION
    )
    assert state.metadata["higher_consumption_status"] == (
        OBJECTIVE_AGENT_HIGHER_CONSUMPTION_STATUS_CONSUMED
    )
    assert state.metadata["higher_consumed_workstream_packet_count"] == 1
    assert state.metadata["higher_consumed_workstream_packet_ids"] == (
        result.consumed_workstream_packet_ids
    )
    assert state.metadata["does_not_scrape_grandchildren"] is True
    assert state.metadata["does_not_gather_raw_leaf_internals"] is True
    assert state.metadata["does_not_create_runtime_task"] is True
    assert state.metadata["does_not_mutate_runtime_topology"] is True
    assert state.metadata["does_not_build_final_root_output_yet"] is True

    node_payload = story_outline.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["higher_consumption_cycle_version"] == (
        OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION
    )
    assert node_payload["higher_consumption_status"] == (
        OBJECTIVE_AGENT_HIGHER_CONSUMPTION_STATUS_CONSUMED
    )
    assert node_payload["higher_consumed_workstream_packet_count"] == 1
    assert node_payload["higher_consumption_artifact_ref"] == (
        result.latest_higher_artifact_ref
    )

    assert result.context is not None
    assert result.provider_request is not None
    assert result.artifact is not None
    assert result.updated_state is not None

    assert result.artifact.source_workstream_labels == ["Character System"]
    assert result.artifact.source_workstream_packet_ids == [
        upward_report.upward_packet_id
    ]

    # Important V5.20.3 boundary: higher/root consumption does not change structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: story_outline_consumes_ready_character_system_workstream_packet")
    print(format_higher_consumption_cycle_result(result))
    print()


def test_deterministic_higher_consumption_artifact_uses_immediate_workstream_inputs_only() -> None:
    tree, registry, story_outline, character_system, upward_report = (
        prepare_story_outline_with_character_system_workstream()
    )

    context = build_higher_consumption_context(
        tree=tree,
        registry=registry,
        higher_node_id=story_outline.objective_node_id,
        request_id="v5_20_3_artifact_context",
    )

    assert context.built is True
    assert len(context.workstream_packet_inputs) == 1

    artifact = build_deterministic_higher_consumption_artifact(
        context=context,
        created_at="2026-06-05T10:24:00+00:00",
    )

    assert artifact.artifact_ref
    assert artifact.title == (
        "Story Outline deterministic higher/root consumption artifact"
    )
    assert "Story Outline consumed 1 ready immediate workstream packet(s)" in (
        artifact.summary
    )
    assert artifact.source_workstream_packet_ids == [
        upward_report.upward_packet_id
    ]
    assert artifact.source_workstream_labels == ["Character System"]
    assert "Immediate workstream packet inputs" in artifact.text
    assert "Deterministic higher/root result" in artifact.text
    # Higher/root consumption may see descendant labels only if they are already
    # summarized inside the immediate workstream packet. It must not consume
    # descendant packets or raw descendant leaf internals directly.
    assert artifact.source_workstream_labels == ["Character System"]
    assert artifact.source_workstream_node_ids == [
        character_system.objective_node_id
    ]
    assert len(artifact.source_workstream_packet_ids) == 1
    print("PASS: deterministic_higher_consumption_artifact_uses_immediate_workstream_inputs_only")
    print()


def test_higher_consumption_blocks_when_no_workstream_packets_ready() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    registry = make_objective_agent_registry()

    registry, result = run_higher_root_workstream_consumption_cycle(
        tree=tree,
        registry=registry,
        higher_node_id=story_outline.objective_node_id,
        request_id="v5_20_3_no_workstream_packets",
        started_at="2026-06-05T10:25:00+00:00",
        completed_at="2026-06-05T10:26:00+00:00",
    )

    assert result.ran is False
    assert result.context_built is False
    assert result.provider_request_built is False
    assert result.blocking_flags

    assert (
        "higher_consumption_context_not_built" in result.blocking_flags
        or "workstream_packets_not_ready_for_higher_consumption" in result.blocking_flags
        or any("workstream_missing_packet" in flag for flag in result.blocking_flags)
    )

    state = get_objective_agent_state_for_node(
        registry,
        story_outline.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_BLOCKED

    print("PASS: higher_consumption_blocks_when_no_workstream_packets_ready")
    print()


def test_higher_consumption_can_require_all_workstreams_ready_and_block_partial() -> None:
    tree, registry, story_outline, character_system, upward_report = (
        prepare_story_outline_with_character_system_workstream()
    )

    registry, result = run_higher_root_workstream_consumption_cycle(
        tree=tree,
        registry=registry,
        higher_node_id=story_outline.objective_node_id,
        request_id="v5_20_3_require_all",
        require_all_workstreams_ready=True,
    )

    assert result.ran is False
    assert result.context_built is False
    assert result.require_all_workstreams_ready is False
    assert result.blocking_flags
    assert "not_all_workstreams_ready" in result.blocking_flags

    print("PASS: higher_consumption_can_require_all_workstreams_ready_and_block_partial")
    print()


def test_higher_consumption_blocks_missing_higher_node() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, result = run_higher_root_workstream_consumption_cycle(
        tree=tree,
        registry=registry,
        higher_node_id="missing_higher_node",
    )

    assert result.ran is False
    assert "higher_node_missing" in result.blocking_flags
    assert registry.states_by_node_id == {}

    print("PASS: higher_consumption_blocks_missing_higher_node")
    print()


def test_v5_20_3_preserves_architecture_boundaries() -> None:
    import objective_agent_higher_consumption_cycle

    source = inspect.getsource(objective_agent_higher_consumption_cycle)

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

    print("PASS: v5_20_3_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_higher_consumption_cycle_contract_exists()
    test_story_outline_consumes_ready_character_system_workstream_packet()
    test_deterministic_higher_consumption_artifact_uses_immediate_workstream_inputs_only()
    test_higher_consumption_blocks_when_no_workstream_packets_ready()
    test_higher_consumption_can_require_all_workstreams_ready_and_block_partial()
    test_higher_consumption_blocks_missing_higher_node()
    test_v5_20_3_preserves_architecture_boundaries()

    print("ALL V5.20.3 HIGHER / ROOT WORKSTREAM CONSUMPTION CYCLE TESTS PASSED")