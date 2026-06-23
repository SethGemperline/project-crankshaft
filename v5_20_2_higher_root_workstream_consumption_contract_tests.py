from __future__ import annotations

import inspect

from objective_agent_any_node_upward_packet import run_any_node_upward_packet_bridge
from objective_agent_higher_consumption import (
    OBJECTIVE_AGENT_HIGHER_CONSUMPTION_REQUEST_KIND,
    OBJECTIVE_AGENT_HIGHER_CONSUMPTION_VERSION,
    build_higher_consumption_context,
    build_higher_consumption_context_from_workstream_readiness_report,
    build_higher_provider_request_from_consumption_context,
    build_higher_workstream_packet_input_from_readiness_record,
    format_higher_consumption_context,
    format_higher_provider_request,
)
from objective_agent_registry import make_objective_agent_registry
from objective_agent_workstream_readiness import (
    build_workstream_packet_readiness_report,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.20.2
# HIGHER / ROOT WORKSTREAM CONSUMPTION CONTRACT TESTS
# ============================================================
#
# What this test proves:
# - A higher/root node can build consumption context from ready immediate
#   workstream packets.
# - Story Outline can receive Character System as a structured workstream input.
# - Higher/root provider request can be built without running higher/root synthesis.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No higher/root synthesis yet.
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
        request_id="v5_20_2_character_system_workstream_packet",
        started_at="2026-06-05T10:00:00+00:00",
        completed_at="2026-06-05T10:01:00+00:00",
    )

    assert upward_report.bridged is True

    readiness = build_workstream_packet_readiness_report(
        tree=tree,
        registry=registry,
        higher_node_id=story_outline.objective_node_id,
        built_at="2026-06-05T10:02:00+00:00",
    )

    assert readiness.built is True
    assert readiness.higher_consumption_ready is True
    assert readiness.ready_workstream_count == 1

    return tree, registry, story_outline, character_system, readiness


def test_higher_consumption_contract_exists() -> None:
    import objective_agent_higher_consumption

    source = inspect.getsource(objective_agent_higher_consumption)

    assert (
        OBJECTIVE_AGENT_HIGHER_CONSUMPTION_VERSION
        == "v5_20_2_higher_root_workstream_consumption_contract"
    )
    assert (
        OBJECTIVE_AGENT_HIGHER_CONSUMPTION_REQUEST_KIND
        == "higher_root_workstream_consumption_request"
    )
    assert "class ObjectiveAgentHigherWorkstreamPacketInput" in source
    assert "class ObjectiveAgentHigherConsumptionContext" in source
    assert "class ObjectiveAgentHigherProviderRequest" in source
    assert "def build_higher_consumption_context" in source
    assert "def build_higher_provider_request_from_consumption_context" in source

    print("PASS: higher_consumption_contract_exists")
    print()


def test_story_outline_context_builds_from_ready_character_system_workstream() -> None:
    tree, registry, story_outline, character_system, readiness = (
        prepare_story_outline_with_character_system_workstream()
    )
    structure_before = child_ids_snapshot(tree)

    context = build_higher_consumption_context_from_workstream_readiness_report(
        tree=tree,
        higher_node_id=story_outline.objective_node_id,
        readiness_report=readiness,
        request_id="v5_20_2_story_outline_context",
        built_at="2026-06-05T10:03:00+00:00",
    )

    assert context.built is True
    assert context.version == OBJECTIVE_AGENT_HIGHER_CONSUMPTION_VERSION
    assert context.higher_node_label == "Story Outline"
    assert context.request_id == "v5_20_2_story_outline_context"
    assert context.request_kind == OBJECTIVE_AGENT_HIGHER_CONSUMPTION_REQUEST_KIND
    assert context.immediate_workstream_count >= 1
    assert context.ready_workstream_count == 1
    assert context.missing_workstream_count == context.immediate_workstream_count - 1
    assert context.require_all_workstreams_ready is False
    assert context.partial_workstream_readiness is True
    assert context.all_workstreams_ready is False
    assert len(context.workstream_packet_inputs) == 1
    assert context.workstream_readiness_report is not None
    assert context.blocking_flags == []

    item = context.workstream_packet_inputs[0]

    assert item.workstream_node_label == "Character System"
    assert item.workstream_node_id == character_system.objective_node_id
    assert item.packet_id
    assert item.workstream_ready_summary
    assert item.latest_agent_artifact_ref
    assert item.agent_id
    assert item.agent_cycle_index >= 1
    assert item.parent_packet_bridge_version

    assert "Story Outline" in context.higher_objective_summary
    assert "Story Outline has 1 ready immediate workstream packet(s)." in (
        context.higher_consumption_summary
    )
    assert "Character System" in context.higher_consumption_summary

    # Important V5.20.2 boundary: context build does not mutate tree structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: story_outline_context_builds_from_ready_character_system_workstream")
    print(format_higher_consumption_context(context))
    print()


def test_higher_consumption_context_direct_builder_runs_workstream_scan() -> None:
    tree, registry, story_outline, character_system, readiness = (
        prepare_story_outline_with_character_system_workstream()
    )

    context = build_higher_consumption_context(
        tree=tree,
        registry=registry,
        higher_node_id=story_outline.objective_node_id,
        request_id="v5_20_2_direct_context",
        built_at="2026-06-05T10:04:00+00:00",
    )

    assert context.built is True
    assert context.request_id == "v5_20_2_direct_context"
    assert len(context.workstream_packet_inputs) == 1
    assert context.workstream_packet_inputs[0].workstream_node_label == (
        "Character System"
    )
    assert context.workstream_readiness_report is not None
    assert context.workstream_readiness_report.higher_consumption_ready is True

    print("PASS: higher_consumption_context_direct_builder_runs_workstream_scan")
    print()


def test_higher_provider_request_builds_from_consumption_context() -> None:
    tree, registry, story_outline, character_system, readiness = (
        prepare_story_outline_with_character_system_workstream()
    )

    context = build_higher_consumption_context_from_workstream_readiness_report(
        tree=tree,
        higher_node_id=story_outline.objective_node_id,
        readiness_report=readiness,
        request_id="v5_20_2_provider_request_context",
    )

    assert context.built is True

    request = build_higher_provider_request_from_consumption_context(
        context=context,
        instruction="Consume ready workstream packets into a Story Outline higher/root state.",
        allowed_higher_actions=[
            "consume_workstream_packets",
            "produce_higher_local_artifact",
            "produce_root_output",
        ],
        max_calls=2,
        max_steps=3,
        max_tokens=16000,
        temperature=0.1,
    )

    assert request.built is True
    assert request.version == OBJECTIVE_AGENT_HIGHER_CONSUMPTION_VERSION
    assert request.request_id == context.request_id
    assert request.request_kind == OBJECTIVE_AGENT_HIGHER_CONSUMPTION_REQUEST_KIND
    assert request.higher_node_label == "Story Outline"
    assert request.provider_profile is not None
    assert request.instruction == (
        "Consume ready workstream packets into a Story Outline higher/root state."
    )
    assert len(request.workstream_packet_inputs) == 1
    assert request.workstream_packet_inputs[0].workstream_node_label == (
        "Character System"
    )
    assert request.higher_objective_summary == context.higher_objective_summary
    assert request.higher_consumption_summary == context.higher_consumption_summary
    assert request.allowed_higher_actions == [
        "consume_workstream_packets",
        "produce_higher_local_artifact",
        "produce_root_output",
    ]
    assert request.max_calls == 2
    assert request.max_steps == 3
    assert request.max_tokens == 16000
    assert request.temperature == 0.1
    assert request.context is context
    assert request.blocking_flags == []

    print("PASS: higher_provider_request_builds_from_consumption_context")
    print(format_higher_provider_request(request))
    print()


def test_higher_consumption_blocks_when_no_workstreams_ready() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    registry = make_objective_agent_registry()

    readiness = build_workstream_packet_readiness_report(
        tree=tree,
        registry=registry,
        higher_node_id=story_outline.objective_node_id,
    )

    assert readiness.higher_consumption_ready is False

    context = build_higher_consumption_context_from_workstream_readiness_report(
        tree=tree,
        higher_node_id=story_outline.objective_node_id,
        readiness_report=readiness,
        request_id="v5_20_2_no_ready_workstreams",
    )

    assert context.built is False
    assert context.blocking_flags
    assert (
        "workstream_packets_not_ready_for_higher_consumption" in context.blocking_flags
        or any("workstream_missing_packet" in flag for flag in context.blocking_flags)
    )

    request = build_higher_provider_request_from_consumption_context(
        context=context,
    )

    assert request.built is False
    assert request.blocking_flags
    assert (
        "higher_consumption_context_not_built" in request.blocking_flags
        or "workstream_packets_not_ready_for_higher_consumption" in request.blocking_flags
        or any("workstream_missing_packet" in flag for flag in request.blocking_flags)
    )

    print("PASS: higher_consumption_blocks_when_no_workstreams_ready")
    print()


def test_higher_consumption_can_require_all_workstreams_ready() -> None:
    tree, registry, story_outline, character_system, readiness = (
        prepare_story_outline_with_character_system_workstream()
    )

    strict_readiness = build_workstream_packet_readiness_report(
        tree=tree,
        registry=registry,
        higher_node_id=story_outline.objective_node_id,
        require_all_workstreams_ready=True,
    )

    assert strict_readiness.higher_consumption_ready is False
    assert strict_readiness.all_workstreams_ready is False

    context = build_higher_consumption_context_from_workstream_readiness_report(
        tree=tree,
        higher_node_id=story_outline.objective_node_id,
        readiness_report=strict_readiness,
        request_id="v5_20_2_require_all",
        require_all_workstreams_ready=True,
    )

    assert context.built is False
    assert "not_all_workstreams_ready" in context.blocking_flags

    print("PASS: higher_consumption_can_require_all_workstreams_ready")
    print()


def test_workstream_packet_input_from_readiness_record_preserves_fields() -> None:
    tree, registry, story_outline, character_system, readiness = (
        prepare_story_outline_with_character_system_workstream()
    )

    ready_records = [
        record
        for record in readiness.workstream_records
        if record.workstream_node_label == "Character System"
    ]

    assert len(ready_records) == 1

    record = ready_records[0]
    item = build_higher_workstream_packet_input_from_readiness_record(record)

    assert item.workstream_node_id == record.workstream_node_id
    assert item.workstream_node_label == record.workstream_node_label
    assert item.packet_id == record.packet_id
    assert item.workstream_ready_summary == record.workstream_ready_summary
    assert item.latest_agent_artifact_ref == record.latest_agent_artifact_ref
    assert item.agent_id == record.agent_id
    assert item.agent_status == record.agent_status
    assert item.agent_cycle_index == record.agent_cycle_index
    assert item.workstream_child_count == record.workstream_child_count
    assert item.parent_packet_bridge_version == record.parent_packet_bridge_version
    assert item.any_node_upward_packet_version == record.any_node_upward_packet_version

    print("PASS: workstream_packet_input_from_readiness_record_preserves_fields")
    print()


def test_higher_consumption_blocks_missing_higher_node() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    context = build_higher_consumption_context(
        tree=tree,
        registry=registry,
        higher_node_id="missing_higher_node",
        request_id="v5_20_2_missing_higher",
    )

    assert context.built is False
    assert (
        "workstream_readiness_report_not_built" in context.blocking_flags
        or "selected_node_missing" in context.blocking_flags
    )

    print("PASS: higher_consumption_blocks_missing_higher_node")
    print()


def test_v5_20_2_preserves_architecture_boundaries() -> None:
    import objective_agent_higher_consumption

    source = inspect.getsource(objective_agent_higher_consumption)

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

    print("PASS: v5_20_2_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_higher_consumption_contract_exists()
    test_story_outline_context_builds_from_ready_character_system_workstream()
    test_higher_consumption_context_direct_builder_runs_workstream_scan()
    test_higher_provider_request_builds_from_consumption_context()
    test_higher_consumption_blocks_when_no_workstreams_ready()
    test_higher_consumption_can_require_all_workstreams_ready()
    test_workstream_packet_input_from_readiness_record_preserves_fields()
    test_higher_consumption_blocks_missing_higher_node()
    test_v5_20_2_preserves_architecture_boundaries()

    print("ALL V5.20.2 HIGHER / ROOT WORKSTREAM CONSUMPTION CONTRACT TESTS PASSED")