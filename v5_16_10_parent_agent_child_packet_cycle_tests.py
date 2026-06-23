from __future__ import annotations

import inspect

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_READY,
)
from objective_agent_leaf_runtime import (
    build_name_options_leaf_delegation_request,
    delegate_execute_and_consume_leaf_for_agent,
)
from objective_agent_leaf_task import make_objective_agent_leaf_task_registry
from objective_agent_parent_bridge import (
    build_and_attach_child_agent_output_packet_from_registry,
)
from objective_agent_parent_runtime import (
    OBJECTIVE_AGENT_PARENT_ARTIFACT_KIND,
    OBJECTIVE_AGENT_PARENT_PACKET_CONSUMER_DETERMINISTIC,
    OBJECTIVE_AGENT_PARENT_RUNTIME_VERSION,
    build_parent_agent_runtime_context,
    deterministic_parent_agent_packet_consumer,
    format_parent_agent_cycle_result,
    format_parent_agent_runtime_context,
    run_parent_agent_child_packet_cycle,
)
from objective_agent_registry import (
    acquire_or_initialize_objective_agent_state_for_node,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.16.10
# PARENT AGENT CHILD-PACKET CYCLE TESTS
# ============================================================
#
# Purpose:
# - Prove Character System parent agent can consume immediate child-agent packets.
# - Prove parent-agent runtime context excludes raw descendant leaf internals.
# - Prove deterministic parent packet consumer creates a parent-agent artifact.
# - Prove parent agent state and metadata refresh after the cycle.
# - Prove parent cycle blocks until all immediate child-agent packets are ready.
#
# Boundary:
# - Backend parent-agent proof only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution in this module.
# - No old parent synthesis artifact attachment.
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


def prepare_all_character_child_packets(tree):
    agent_registry = make_objective_agent_registry()

    for label, marker in [
        ("Protagonist", "00"),
        ("Antagonist / Opposition", "01"),
        ("Supporting Cast", "02"),
    ]:
        node = find_node_by_label(tree, label)
        leaf_registry = make_objective_agent_leaf_task_registry()

        request = build_name_options_leaf_delegation_request(
            objective_node_id=node.objective_node_id,
            requested_by=f"v5_16_10_{marker}",
        )

        agent_registry, leaf_registry, delegation_result = (
            delegate_execute_and_consume_leaf_for_agent(
                tree=tree,
                agent_registry=agent_registry,
                leaf_registry=leaf_registry,
                request=request,
                created_at=f"2026-06-04T19:{marker}:00+00:00",
                executed_at=f"2026-06-04T19:{marker}:10+00:00",
                consumed_at=f"2026-06-04T19:{marker}:20+00:00",
            )
        )

        assert delegation_result.delegated is True

        packet, attach_result = build_and_attach_child_agent_output_packet_from_registry(
            tree=tree,
            registry=agent_registry,
            child_node_id=node.objective_node_id,
            created_at=f"2026-06-04T19:{marker}:30+00:00",
            attached_at=f"2026-06-04T19:{marker}:40+00:00",
        )

        assert packet.built is True
        assert attach_result.attached is True

    return agent_registry


def test_parent_runtime_contract_exists() -> None:
    import objective_agent_parent_runtime

    source = inspect.getsource(objective_agent_parent_runtime)

    assert (
        OBJECTIVE_AGENT_PARENT_RUNTIME_VERSION
        == "v5_16_10_parent_agent_child_packet_consumption_cycle"
    )
    assert "class ObjectiveAgentParentRuntimeContext" in source
    assert "class ObjectiveAgentParentCycleResult" in source
    assert "def build_parent_agent_runtime_context" in source
    assert "def deterministic_parent_agent_packet_consumer" in source
    assert "def run_parent_agent_child_packet_cycle" in source

    print("PASS: parent_runtime_contract_exists")
    print()


def test_parent_runtime_context_uses_child_packets_only() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")

    agent_registry = prepare_all_character_child_packets(tree)

    agent_registry, binding = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=agent_registry,
        objective_node_id=character_system.objective_node_id,
        agent_id="agent_character_system_v5_16_10_context",
        bind_to_node_metadata=True,
        created_at="2026-06-04T19:10:00+00:00",
        bound_at="2026-06-04T19:11:00+00:00",
    )

    assert binding.bound is True

    context = build_parent_agent_runtime_context(
        tree=tree,
        registry=agent_registry,
        parent_node_id=character_system.objective_node_id,
    )

    assert context.version == OBJECTIVE_AGENT_PARENT_RUNTIME_VERSION
    assert context.parent_node_label == "Character System"
    assert context.parent_agent_id == "agent_character_system_v5_16_10_context"
    assert context.child_packet_count == 3
    assert context.child_labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]
    assert len(context.child_artifact_refs) == 3
    assert len(context.child_parent_ready_summaries) == 3
    assert "does not gather raw descendant leaf task internals" in (
        context.context_scope_note
    )

    for packet in context.child_packets:
        assert packet.consumed_leaf_task_refs
        assert packet.parent_ready_summary

    print("PASS: parent_runtime_context_uses_child_packets_only")
    print(format_parent_agent_runtime_context(context))
    print()


def test_deterministic_parent_consumer_builds_parent_summary() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")

    agent_registry = prepare_all_character_child_packets(tree)

    agent_registry, binding = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=agent_registry,
        objective_node_id=character_system.objective_node_id,
        agent_id="agent_character_system_v5_16_10_consumer",
        bind_to_node_metadata=True,
        created_at="2026-06-04T19:20:00+00:00",
        bound_at="2026-06-04T19:21:00+00:00",
    )

    assert binding.bound is True

    context = build_parent_agent_runtime_context(
        tree=tree,
        registry=agent_registry,
        parent_node_id=character_system.objective_node_id,
    )

    parent_summary, cycle_note, warning_flags = (
        deterministic_parent_agent_packet_consumer(context=context)
    )

    assert "Character System parent agent integrated 3 immediate child-agent packet" in (
        parent_summary
    )
    assert "Protagonist" in parent_summary
    assert "Antagonist / Opposition" in parent_summary
    assert "Supporting Cast" in parent_summary
    assert "Direct leaf refs consumed by child:" in parent_summary
    assert "consumed child-agent packets" in cycle_note
    assert warning_flags == []

    print("PASS: deterministic_parent_consumer_builds_parent_summary")
    print(parent_summary)
    print()


def test_character_system_parent_agent_runs_child_packet_cycle() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    structure_before = child_ids_snapshot(tree)

    agent_registry = prepare_all_character_child_packets(tree)

    agent_registry, result = run_parent_agent_child_packet_cycle(
        tree=tree,
        registry=agent_registry,
        parent_node_id=character_system.objective_node_id,
        started_at="2026-06-04T19:30:00+00:00",
        completed_at="2026-06-04T19:31:00+00:00",
    )

    assert result.ran is True
    assert result.version == OBJECTIVE_AGENT_PARENT_RUNTIME_VERSION
    assert result.parent_node_label == "Character System"
    assert result.status_after == OBJECTIVE_AGENT_STATUS_READY
    assert result.cycle_index == 1
    assert result.consumed_child_packet_count == 3
    assert result.consumed_child_labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]
    assert len(result.consumed_child_artifact_refs) == 3
    assert result.artifact_ref.startswith("parent_agent_artifact_")
    assert result.artifact_kind == OBJECTIVE_AGENT_PARENT_ARTIFACT_KIND
    assert result.context_built is True
    assert result.node_metadata_refreshed is True
    assert "integrated 3 immediate child-agent packet" in result.parent_summary

    parent_state = get_objective_agent_state_for_node(
        agent_registry,
        character_system.objective_node_id,
    )

    assert parent_state is not None
    assert parent_state.status == OBJECTIVE_AGENT_STATUS_READY
    assert parent_state.cycle_index == 1
    assert parent_state.latest_agent_artifact_ref == result.artifact_ref
    assert result.artifact_ref in parent_state.owned_artifact_refs
    assert parent_state.local_state_summary == result.parent_summary
    assert parent_state.metadata["parent_runtime_version"] == (
        OBJECTIVE_AGENT_PARENT_RUNTIME_VERSION
    )
    assert parent_state.metadata["parent_packet_consumer"] == (
        OBJECTIVE_AGENT_PARENT_PACKET_CONSUMER_DETERMINISTIC
    )
    assert parent_state.metadata["consumed_child_packet_count"] == 3
    assert parent_state.metadata["consumes_child_agent_packets_not_raw_leaf_internals"] is True
    assert parent_state.metadata["does_not_call_old_parent_synthesis"] is True

    node_payload = character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["agent_status"] == OBJECTIVE_AGENT_STATUS_READY
    assert node_payload["cycle_index"] == 1
    assert node_payload["latest_agent_artifact_ref"] == result.artifact_ref
    assert node_payload["parent_runtime_version"] == OBJECTIVE_AGENT_PARENT_RUNTIME_VERSION
    assert node_payload["consumed_child_packet_count"] == 3
    assert node_payload["latest_parent_agent_artifact_ref"] == result.artifact_ref

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: character_system_parent_agent_runs_child_packet_cycle")
    print(format_parent_agent_cycle_result(result))
    print()


def test_parent_agent_cycle_blocks_when_child_packets_missing() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    agent_registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    request = build_name_options_leaf_delegation_request(
        objective_node_id=protagonist.objective_node_id,
        requested_by="v5_16_10_partial",
    )

    agent_registry, leaf_registry, delegation_result = (
        delegate_execute_and_consume_leaf_for_agent(
            tree=tree,
            agent_registry=agent_registry,
            leaf_registry=leaf_registry,
            request=request,
            created_at="2026-06-04T19:40:00+00:00",
            executed_at="2026-06-04T19:41:00+00:00",
            consumed_at="2026-06-04T19:42:00+00:00",
        )
    )

    assert delegation_result.delegated is True

    packet, attach_result = build_and_attach_child_agent_output_packet_from_registry(
        tree=tree,
        registry=agent_registry,
        child_node_id=protagonist.objective_node_id,
        created_at="2026-06-04T19:43:00+00:00",
        attached_at="2026-06-04T19:44:00+00:00",
    )

    assert packet.built is True
    assert attach_result.attached is True

    agent_registry, result = run_parent_agent_child_packet_cycle(
        tree=tree,
        registry=agent_registry,
        parent_node_id=character_system.objective_node_id,
        started_at="2026-06-04T19:45:00+00:00",
        completed_at="2026-06-04T19:46:00+00:00",
    )

    assert result.ran is False
    assert result.parent_node_label == "Character System"
    assert result.status_after == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert result.consumed_child_packet_count == 1
    assert result.consumed_child_labels == ["Protagonist"]
    assert "missing_child_agent_packets" in " ".join(result.blocking_flags)

    parent_state = get_objective_agent_state_for_node(
        agent_registry,
        character_system.objective_node_id,
    )

    assert parent_state is not None
    assert parent_state.status == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert parent_state.metadata["parent_input_ready"] is False

    print("PASS: parent_agent_cycle_blocks_when_child_packets_missing")
    print(format_parent_agent_cycle_result(result))
    print()


def test_v5_16_10_preserves_architecture_boundaries() -> None:
    import objective_agent_parent_runtime

    source = inspect.getsource(objective_agent_parent_runtime)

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

    print("PASS: v5_16_10_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_parent_runtime_contract_exists()
    test_parent_runtime_context_uses_child_packets_only()
    test_deterministic_parent_consumer_builds_parent_summary()
    test_character_system_parent_agent_runs_child_packet_cycle()
    test_parent_agent_cycle_blocks_when_child_packets_missing()
    test_v5_16_10_preserves_architecture_boundaries()

    print("ALL V5.16.10 PARENT AGENT CHILD-PACKET CYCLE TESTS PASSED")