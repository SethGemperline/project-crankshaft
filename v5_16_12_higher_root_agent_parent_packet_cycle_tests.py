from __future__ import annotations

from dataclasses import replace
import inspect

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_READY,
    build_objective_agent_state_for_node,
    objective_agent_state_with_cycle_record,
)
from objective_agent_higher_bridge import (
    build_and_attach_parent_agent_output_packet_from_registry,
)
from objective_agent_higher_runtime import (
    OBJECTIVE_AGENT_HIGHER_ARTIFACT_KIND,
    OBJECTIVE_AGENT_HIGHER_PACKET_CONSUMER_DETERMINISTIC,
    OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION,
    build_higher_agent_runtime_context,
    deterministic_higher_agent_parent_packet_consumer,
    format_higher_agent_cycle_result,
    format_higher_agent_runtime_context,
    run_higher_agent_parent_packet_cycle,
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
    run_parent_agent_child_packet_cycle,
)
from objective_agent_registry import (
    acquire_or_initialize_objective_agent_state_for_node,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    update_objective_agent_state_in_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.16.12
# HIGHER / ROOT AGENT PARENT-PACKET CYCLE TESTS
# ============================================================
#
# Purpose:
# - Prove root/higher agent can consume immediate parent/workstream packets.
# - Prove higher/root runtime context excludes raw grandchildren and leaves.
# - Prove deterministic higher packet consumer creates a higher/root artifact.
# - Prove higher/root agent state and metadata refresh after the cycle.
# - Prove higher/root cycle blocks until all immediate parent packets are ready.
#
# Boundary:
# - Backend higher/root-agent proof only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution in this module.
# - No old root synthesis artifact attachment.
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


def prepare_character_system_parent_packet(tree):
    character_system = find_node_by_label(tree, "Character System")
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
            requested_by=f"v5_16_12_{marker}",
        )

        agent_registry, leaf_registry, delegation_result = (
            delegate_execute_and_consume_leaf_for_agent(
                tree=tree,
                agent_registry=agent_registry,
                leaf_registry=leaf_registry,
                request=request,
                created_at=f"2026-06-04T21:{marker}:00+00:00",
                executed_at=f"2026-06-04T21:{marker}:10+00:00",
                consumed_at=f"2026-06-04T21:{marker}:20+00:00",
            )
        )

        assert delegation_result.delegated is True

        child_packet, child_attach = build_and_attach_child_agent_output_packet_from_registry(
            tree=tree,
            registry=agent_registry,
            child_node_id=node.objective_node_id,
            created_at=f"2026-06-04T21:{marker}:30+00:00",
            attached_at=f"2026-06-04T21:{marker}:40+00:00",
        )

        assert child_packet.built is True
        assert child_attach.attached is True

    agent_registry, parent_result = run_parent_agent_child_packet_cycle(
        tree=tree,
        registry=agent_registry,
        parent_node_id=character_system.objective_node_id,
        started_at="2026-06-04T21:10:00+00:00",
        completed_at="2026-06-04T21:11:00+00:00",
    )

    assert parent_result.ran is True

    parent_packet, parent_attach = build_and_attach_parent_agent_output_packet_from_registry(
        tree=tree,
        registry=agent_registry,
        parent_node_id=character_system.objective_node_id,
        created_at="2026-06-04T21:12:00+00:00",
        attached_at="2026-06-04T21:13:00+00:00",
    )

    assert parent_packet.built is True
    assert parent_attach.attached is True

    return agent_registry, character_system


def make_synthetic_ready_workstream_state(node, agent_id: str):
    state = build_objective_agent_state_for_node(
        node=node,
        agent_id=agent_id,
        created_at="2026-06-04T21:30:00+00:00",
    )

    artifact_ref = f"parent_agent_artifact_{node.objective_node_id}_synthetic_v5_16_12"

    state = objective_agent_state_with_cycle_record(
        state,
        status_after=OBJECTIVE_AGENT_STATUS_READY,
        stop_reason="ready",
        cycle_note=f"{node.label} synthetic parent/workstream packet proof.",
        produced_artifact_refs=[artifact_ref],
        started_at="2026-06-04T21:31:00+00:00",
        completed_at="2026-06-04T21:32:00+00:00",
    )

    state = replace(
        state,
        local_state_summary=(
            f"{node.label} synthetic parent/workstream agent summary for "
            "higher/root cycle proof."
        ),
        latest_agent_artifact_ref=artifact_ref,
        metadata={
            **dict(state.metadata),
            "consumed_child_packet_count": 1,
            "consumed_child_labels": [f"{node.label} placeholder child packet"],
            "consumed_child_artifact_refs": [
                f"child_agent_artifact_{node.objective_node_id}_synthetic"
            ],
            "synthetic_v5_16_12_readiness_fixture": True,
        },
    )

    return state


def prepare_all_root_workstream_packets(tree):
    agent_registry, character_system = prepare_character_system_parent_packet(tree)
    root_id = tree.root_objective_node_id

    for child in tree.get_children(root_id):
        if child.objective_node_id == character_system.objective_node_id:
            continue

        synthetic_state = make_synthetic_ready_workstream_state(
            child,
            f"agent_{child.objective_node_id}_synthetic_v5_16_12",
        )

        agent_registry = update_objective_agent_state_in_registry(
            registry=agent_registry,
            state=synthetic_state,
        )

        packet, attach_result = build_and_attach_parent_agent_output_packet_from_registry(
            tree=tree,
            registry=agent_registry,
            parent_node_id=child.objective_node_id,
            created_at="2026-06-04T21:35:00+00:00",
            attached_at="2026-06-04T21:36:00+00:00",
        )

        assert packet.built is True, child.label
        assert attach_result.attached is True, child.label

    return agent_registry


def test_higher_runtime_contract_exists() -> None:
    import objective_agent_higher_runtime

    source = inspect.getsource(objective_agent_higher_runtime)

    assert (
        OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION
        == "v5_16_12_higher_root_agent_parent_packet_consumption_cycle"
    )
    assert "class ObjectiveAgentHigherRuntimeContext" in source
    assert "class ObjectiveAgentHigherCycleResult" in source
    assert "def build_higher_agent_runtime_context" in source
    assert "def deterministic_higher_agent_parent_packet_consumer" in source
    assert "def run_higher_agent_parent_packet_cycle" in source

    print("PASS: higher_runtime_contract_exists")
    print()


def test_higher_runtime_context_uses_parent_packets_only() -> None:
    tree = build_default_novel_objective_tree_static()
    root_id = tree.root_objective_node_id

    agent_registry = prepare_all_root_workstream_packets(tree)

    agent_registry, binding = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=agent_registry,
        objective_node_id=root_id,
        agent_id="agent_root_v5_16_12_context",
        bind_to_node_metadata=True,
        created_at="2026-06-04T21:40:00+00:00",
        bound_at="2026-06-04T21:41:00+00:00",
    )

    assert binding.bound is True

    context = build_higher_agent_runtime_context(
        tree=tree,
        registry=agent_registry,
        higher_node_id=root_id,
    )

    root_children = list(tree.get_children(root_id))

    assert context.version == OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION
    assert context.higher_node_id == root_id
    assert context.higher_agent_id == "agent_root_v5_16_12_context"
    assert context.parent_packet_count == len(root_children)
    assert context.parent_labels == [child.label for child in root_children]
    assert len(context.parent_artifact_refs) == len(root_children)
    assert len(context.parent_higher_ready_summaries) == len(root_children)
    assert "does not gather raw grandchildren" in context.context_scope_note
    assert "raw leaf task internals" in context.context_scope_note

    for packet in context.parent_packets:
        assert packet.consumed_child_packet_count > 0
        assert packet.higher_ready_summary

    print("PASS: higher_runtime_context_uses_parent_packets_only")
    print(format_higher_agent_runtime_context(context))
    print()


def test_deterministic_higher_consumer_builds_root_summary() -> None:
    tree = build_default_novel_objective_tree_static()
    root_id = tree.root_objective_node_id

    agent_registry = prepare_all_root_workstream_packets(tree)

    agent_registry, binding = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=agent_registry,
        objective_node_id=root_id,
        agent_id="agent_root_v5_16_12_consumer",
        bind_to_node_metadata=True,
        created_at="2026-06-04T21:45:00+00:00",
        bound_at="2026-06-04T21:46:00+00:00",
    )

    assert binding.bound is True

    context = build_higher_agent_runtime_context(
        tree=tree,
        registry=agent_registry,
        higher_node_id=root_id,
    )

    higher_summary, cycle_note, warning_flags = (
        deterministic_higher_agent_parent_packet_consumer(context=context)
    )

    assert "higher/root agent integrated" in higher_summary
    assert "immediate parent/workstream-agent packet" in higher_summary
    assert "Character System" in higher_summary
    assert "Child-agent packets consumed by parent/workstream:" in higher_summary
    assert "consumed parent/workstream-agent packets" in cycle_note
    assert warning_flags == []

    print("PASS: deterministic_higher_consumer_builds_root_summary")
    print(higher_summary)
    print()


def test_root_agent_runs_parent_packet_cycle() -> None:
    tree = build_default_novel_objective_tree_static()
    root_id = tree.root_objective_node_id
    structure_before = child_ids_snapshot(tree)

    agent_registry = prepare_all_root_workstream_packets(tree)

    agent_registry, result = run_higher_agent_parent_packet_cycle(
        tree=tree,
        registry=agent_registry,
        higher_node_id=root_id,
        started_at="2026-06-04T21:50:00+00:00",
        completed_at="2026-06-04T21:51:00+00:00",
    )

    root_children = list(tree.get_children(root_id))

    assert result.ran is True
    assert result.version == OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION
    assert result.higher_node_id == root_id
    assert result.status_after == OBJECTIVE_AGENT_STATUS_READY
    assert result.cycle_index == 1
    assert result.consumed_parent_packet_count == len(root_children)
    assert result.consumed_parent_labels == [child.label for child in root_children]
    assert len(result.consumed_parent_artifact_refs) == len(root_children)
    assert result.artifact_ref.startswith("higher_agent_artifact_")
    assert result.artifact_kind == OBJECTIVE_AGENT_HIGHER_ARTIFACT_KIND
    assert result.context_built is True
    assert result.node_metadata_refreshed is True
    assert "higher/root agent integrated" in result.higher_summary

    root_state = get_objective_agent_state_for_node(
        agent_registry,
        root_id,
    )

    assert root_state is not None
    assert root_state.status == OBJECTIVE_AGENT_STATUS_READY
    assert root_state.cycle_index == 1
    assert root_state.latest_agent_artifact_ref == result.artifact_ref
    assert result.artifact_ref in root_state.owned_artifact_refs
    assert root_state.local_state_summary == result.higher_summary
    assert root_state.metadata["higher_runtime_version"] == (
        OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION
    )
    assert root_state.metadata["higher_packet_consumer"] == (
        OBJECTIVE_AGENT_HIGHER_PACKET_CONSUMER_DETERMINISTIC
    )
    assert root_state.metadata["consumed_parent_packet_count"] == len(root_children)
    assert root_state.metadata["consumes_parent_agent_packets_not_raw_descendants"] is True
    assert root_state.metadata["does_not_call_old_root_synthesis"] is True

    node_payload = tree.get_node(root_id).metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["agent_status"] == OBJECTIVE_AGENT_STATUS_READY
    assert node_payload["cycle_index"] == 1
    assert node_payload["latest_agent_artifact_ref"] == result.artifact_ref
    assert node_payload["higher_runtime_version"] == OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION
    assert node_payload["consumed_parent_packet_count"] == len(root_children)
    assert node_payload["latest_higher_agent_artifact_ref"] == result.artifact_ref

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: root_agent_runs_parent_packet_cycle")
    print(format_higher_agent_cycle_result(result))
    print()


def test_higher_agent_cycle_blocks_when_parent_packets_missing() -> None:
    tree = build_default_novel_objective_tree_static()
    root_id = tree.root_objective_node_id

    agent_registry, character_system = prepare_character_system_parent_packet(tree)

    agent_registry, result = run_higher_agent_parent_packet_cycle(
        tree=tree,
        registry=agent_registry,
        higher_node_id=root_id,
        started_at="2026-06-04T22:00:00+00:00",
        completed_at="2026-06-04T22:01:00+00:00",
    )

    assert result.ran is False
    assert result.status_after == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert result.consumed_parent_packet_count == 1
    assert result.consumed_parent_labels == ["Character System"]
    assert "missing_parent_agent_packets" in " ".join(result.blocking_flags)

    root_state = get_objective_agent_state_for_node(
        agent_registry,
        root_id,
    )

    assert root_state is not None
    assert root_state.status == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert root_state.metadata["higher_input_ready"] is False

    print("PASS: higher_agent_cycle_blocks_when_parent_packets_missing")
    print(format_higher_agent_cycle_result(result))
    print()


def test_v5_16_12_preserves_architecture_boundaries() -> None:
    import objective_agent_higher_runtime

    source = inspect.getsource(objective_agent_higher_runtime)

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

    print("PASS: v5_16_12_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_higher_runtime_contract_exists()
    test_higher_runtime_context_uses_parent_packets_only()
    test_deterministic_higher_consumer_builds_root_summary()
    test_root_agent_runs_parent_packet_cycle()
    test_higher_agent_cycle_blocks_when_parent_packets_missing()
    test_v5_16_12_preserves_architecture_boundaries()

    print("ALL V5.16.12 HIGHER / ROOT AGENT PARENT-PACKET CYCLE TESTS PASSED")