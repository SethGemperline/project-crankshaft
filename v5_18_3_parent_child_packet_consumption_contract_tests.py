from __future__ import annotations

import inspect

from objective_agent_child_readiness import (
    build_immediate_child_packet_readiness_report,
)
from objective_agent_multi_child_runner import (
    run_trusted_packet_bridge_for_immediate_children,
)
from objective_agent_parent_consumption import (
    OBJECTIVE_AGENT_PARENT_CONSUMPTION_REQUEST_KIND,
    OBJECTIVE_AGENT_PARENT_CONSUMPTION_VERSION,
    build_parent_child_packet_input_from_readiness_record,
    build_parent_consumption_context,
    build_parent_consumption_context_from_readiness_report,
    build_parent_provider_request_from_consumption_context,
    format_parent_consumption_context,
    format_parent_provider_request,
)
from objective_agent_registry import make_objective_agent_registry
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.18.3
# PARENT CHILD-PACKET CONSUMPTION CONTRACT TESTS
# ============================================================
#
# What this test proves:
# - Parent consumption context can be built from immediate child packet readiness.
# - Character System receives Protagonist, Antagonist / Opposition, and
#   Supporting Cast packets as structured parent input.
# - Parent provider request can be built without running parent synthesis.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No parent synthesis yet.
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


def prepare_character_system_children():
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, run_report = run_trusted_packet_bridge_for_immediate_children(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        request_id_prefix="v5_18_3_prepare_children",
        started_at="2026-06-05T06:40:00+00:00",
        completed_at="2026-06-05T06:41:00+00:00",
    )

    assert run_report.ran is True

    readiness = build_immediate_child_packet_readiness_report(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        built_at="2026-06-05T06:42:00+00:00",
    )

    assert readiness.parent_consumption_ready is True

    return tree, registry, character_system, readiness


def test_parent_consumption_contract_exists() -> None:
    import objective_agent_parent_consumption

    source = inspect.getsource(objective_agent_parent_consumption)

    assert (
        OBJECTIVE_AGENT_PARENT_CONSUMPTION_VERSION
        == "v5_18_3_parent_child_packet_consumption_contract"
    )
    assert (
        OBJECTIVE_AGENT_PARENT_CONSUMPTION_REQUEST_KIND
        == "parent_child_packet_consumption_request"
    )
    assert "class ObjectiveAgentParentChildPacketInput" in source
    assert "class ObjectiveAgentParentConsumptionContext" in source
    assert "class ObjectiveAgentParentProviderRequest" in source
    assert "def build_parent_consumption_context" in source
    assert "def build_parent_provider_request_from_consumption_context" in source

    print("PASS: parent_consumption_contract_exists")
    print()


def test_parent_context_builds_from_ready_character_system_children() -> None:
    tree, registry, character_system, readiness = prepare_character_system_children()
    structure_before = child_ids_snapshot(tree)

    context = build_parent_consumption_context_from_readiness_report(
        tree=tree,
        parent_node_id=character_system.objective_node_id,
        readiness_report=readiness,
        request_id="v5_18_3_character_parent_context",
        built_at="2026-06-05T06:43:00+00:00",
    )

    assert context.built is True
    assert context.version == OBJECTIVE_AGENT_PARENT_CONSUMPTION_VERSION
    assert context.parent_node_label == "Character System"
    assert context.request_id == "v5_18_3_character_parent_context"
    assert context.request_kind == OBJECTIVE_AGENT_PARENT_CONSUMPTION_REQUEST_KIND
    assert context.immediate_child_count == 3
    assert context.ready_child_count == 3
    assert len(context.child_packet_inputs) == 3
    assert context.child_readiness_report is not None
    assert context.child_readiness_report.parent_consumption_ready is True
    assert context.blocking_flags == []

    labels = [item.child_node_label for item in context.child_packet_inputs]

    assert labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    for item in context.child_packet_inputs:
        assert item.child_node_id
        assert item.packet_id
        assert item.parent_ready_summary
        assert item.latest_agent_artifact_ref
        assert item.agent_id
        assert item.agent_cycle_index == 1
        assert item.policy_packet_bridge_version

    assert "Character System" in context.parent_objective_summary
    assert "Protagonist" in context.parent_consumption_summary
    assert "Antagonist / Opposition" in context.parent_consumption_summary
    assert "Supporting Cast" in context.parent_consumption_summary

    # Important V5.18.3 boundary: context build does not mutate tree structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: parent_context_builds_from_ready_character_system_children")
    print(format_parent_consumption_context(context))
    print()


def test_parent_consumption_context_direct_builder_runs_readiness_scan() -> None:
    tree, registry, character_system, readiness = prepare_character_system_children()

    context = build_parent_consumption_context(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        request_id="v5_18_3_direct_context",
        built_at="2026-06-05T06:44:00+00:00",
    )

    assert context.built is True
    assert context.request_id == "v5_18_3_direct_context"
    assert len(context.child_packet_inputs) == 3
    assert context.child_readiness_report is not None
    assert context.child_readiness_report.parent_consumption_ready is True

    print("PASS: parent_consumption_context_direct_builder_runs_readiness_scan")
    print()


def test_parent_provider_request_builds_from_consumption_context() -> None:
    tree, registry, character_system, readiness = prepare_character_system_children()

    context = build_parent_consumption_context_from_readiness_report(
        tree=tree,
        parent_node_id=character_system.objective_node_id,
        readiness_report=readiness,
        request_id="v5_18_3_provider_request_context",
    )

    assert context.built is True

    request = build_parent_provider_request_from_consumption_context(
        context=context,
        instruction="Consume these child packets into a Character System parent state.",
        allowed_parent_actions=[
            "consume_child_packets",
            "produce_parent_local_artifact",
            "packetize_upward",
        ],
        max_calls=2,
        max_steps=3,
        max_tokens=12000,
        temperature=0.15,
    )

    assert request.built is True
    assert request.version == OBJECTIVE_AGENT_PARENT_CONSUMPTION_VERSION
    assert request.request_id == context.request_id
    assert request.request_kind == OBJECTIVE_AGENT_PARENT_CONSUMPTION_REQUEST_KIND
    assert request.parent_node_label == "Character System"
    assert request.provider_profile is not None
    assert request.instruction == (
        "Consume these child packets into a Character System parent state."
    )
    assert len(request.child_packet_inputs) == 3
    assert request.parent_objective_summary == context.parent_objective_summary
    assert request.parent_consumption_summary == context.parent_consumption_summary
    assert request.allowed_parent_actions == [
        "consume_child_packets",
        "produce_parent_local_artifact",
        "packetize_upward",
    ]
    assert request.max_calls == 2
    assert request.max_steps == 3
    assert request.max_tokens == 12000
    assert request.temperature == 0.15
    assert request.context is context
    assert request.blocking_flags == []

    print("PASS: parent_provider_request_builds_from_consumption_context")
    print(format_parent_provider_request(request))
    print()


def test_parent_consumption_blocks_when_children_missing_packets() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    readiness = build_immediate_child_packet_readiness_report(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
    )

    assert readiness.parent_consumption_ready is False

    context = build_parent_consumption_context_from_readiness_report(
        tree=tree,
        parent_node_id=character_system.objective_node_id,
        readiness_report=readiness,
        request_id="v5_18_3_missing_child_packets",
    )

    assert context.built is False
    assert context.blocking_flags
    assert (
        "child_packets_not_ready_for_parent_consumption" in context.blocking_flags
        or any("child_missing_packet" in flag for flag in context.blocking_flags)
    )

    request = build_parent_provider_request_from_consumption_context(
        context=context,
    )

    assert request.built is False
    assert request.blocking_flags
    assert (
        "parent_consumption_context_not_built" in request.blocking_flags
        or any("child_missing_packet" in flag for flag in request.blocking_flags)
        or "child_packets_not_ready_for_parent_consumption" in request.blocking_flags
    )

    print("PASS: parent_consumption_blocks_when_children_missing_packets")
    print()


def test_child_packet_input_from_readiness_record_preserves_fields() -> None:
    tree, registry, character_system, readiness = prepare_character_system_children()

    record = readiness.child_records[0]
    child_input = build_parent_child_packet_input_from_readiness_record(record)

    assert child_input.child_node_id == record.child_node_id
    assert child_input.child_node_label == record.child_node_label
    assert child_input.packet_id == record.packet_id
    assert child_input.parent_ready_summary == record.parent_ready_summary
    assert child_input.latest_agent_artifact_ref == record.latest_agent_artifact_ref
    assert child_input.agent_id == record.agent_id
    assert child_input.agent_status == record.agent_status
    assert child_input.agent_cycle_index == record.agent_cycle_index
    assert child_input.policy_packet_status == record.policy_packet_status
    assert child_input.policy_packet_bridge_version == (
        record.policy_packet_bridge_version
    )

    print("PASS: child_packet_input_from_readiness_record_preserves_fields")
    print()


def test_parent_consumption_blocks_missing_parent_node() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    context = build_parent_consumption_context(
        tree=tree,
        registry=registry,
        parent_node_id="missing_parent",
        request_id="v5_18_3_missing_parent",
    )

    assert context.built is False
    assert "readiness_report_not_built" in context.blocking_flags or "parent_node_missing" in context.blocking_flags

    print("PASS: parent_consumption_blocks_missing_parent_node")
    print()


def test_v5_18_3_preserves_architecture_boundaries() -> None:
    import objective_agent_parent_consumption

    source = inspect.getsource(objective_agent_parent_consumption)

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

    print("PASS: v5_18_3_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_parent_consumption_contract_exists()
    test_parent_context_builds_from_ready_character_system_children()
    test_parent_consumption_context_direct_builder_runs_readiness_scan()
    test_parent_provider_request_builds_from_consumption_context()
    test_parent_consumption_blocks_when_children_missing_packets()
    test_child_packet_input_from_readiness_record_preserves_fields()
    test_parent_consumption_blocks_missing_parent_node()
    test_v5_18_3_preserves_architecture_boundaries()

    print("ALL V5.18.3 PARENT CHILD-PACKET CONSUMPTION CONTRACT TESTS PASSED")