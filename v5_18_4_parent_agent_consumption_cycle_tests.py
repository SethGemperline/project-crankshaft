from __future__ import annotations

import inspect

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_READY,
)
from objective_agent_multi_child_runner import (
    run_trusted_packet_bridge_for_immediate_children,
)
from objective_agent_parent_consumption_cycle import (
    OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION,
    OBJECTIVE_AGENT_PARENT_CONSUMPTION_STATUS_CONSUMED,
    apply_parent_consumption_artifact_to_agent_state,
    build_deterministic_parent_consumption_artifact,
    format_parent_consumption_cycle_result,
    run_parent_agent_consumption_cycle,
)
from objective_agent_parent_consumption import (
    build_parent_consumption_context,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.18.4
# PARENT AGENT CONSUMPTION CYCLE TESTS
# ============================================================
#
# What this test proves:
# - Character System can consume trusted immediate child packets from
#   Protagonist, Antagonist / Opposition, and Supporting Cast.
# - Parent consumption updates the parent ObjectiveAgent state.
# - Parent consumption produces a parent-level artifact/state summary.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No parent upward packet bridge yet.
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
        request_id_prefix="v5_18_4_prepare_children",
        started_at="2026-06-05T07:00:00+00:00",
        completed_at="2026-06-05T07:01:00+00:00",
    )

    assert run_report.ran is True

    return tree, registry, character_system


def test_parent_consumption_cycle_contract_exists() -> None:
    import objective_agent_parent_consumption_cycle

    source = inspect.getsource(objective_agent_parent_consumption_cycle)

    assert (
        OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION
        == "v5_18_4_parent_agent_consumption_cycle"
    )
    assert "class ObjectiveAgentParentConsumptionArtifact" in source
    assert "class ObjectiveAgentParentConsumptionCycleResult" in source
    assert "def build_deterministic_parent_consumption_artifact" in source
    assert "def apply_parent_consumption_artifact_to_agent_state" in source
    assert "def run_parent_agent_consumption_cycle" in source

    print("PASS: parent_consumption_cycle_contract_exists")
    print()


def test_parent_consumption_cycle_consumes_ready_character_system_children() -> None:
    tree, registry, character_system = prepare_character_system_children()
    structure_before = child_ids_snapshot(tree)

    registry, result = run_parent_agent_consumption_cycle(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        request_id="v5_18_4_character_parent_consumption",
        started_at="2026-06-05T07:02:00+00:00",
        completed_at="2026-06-05T07:03:00+00:00",
    )

    assert result.ran is True
    assert result.version == OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION
    assert result.parent_node_label == "Character System"
    assert result.status_after == OBJECTIVE_AGENT_STATUS_READY
    assert result.context_built is True
    assert result.provider_request_built is True
    assert result.deterministic_parent_result_built is True
    assert result.parent_state_updated is True
    assert result.node_metadata_refreshed is True
    assert result.immediate_child_count == 3
    assert result.consumed_child_packet_count == 3
    assert len(result.consumed_child_packet_ids) == 3
    assert len(result.consumed_child_node_ids) == 3
    assert result.latest_parent_artifact_ref
    assert result.parent_state_summary
    assert result.parent_packet_ready_summary
    assert result.registry_valid is True
    assert result.blocking_flags == []

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_READY
    assert state.cycle_index == 1
    assert state.latest_agent_artifact_ref == result.latest_parent_artifact_ref
    assert state.local_state_summary == result.parent_state_summary
    assert state.metadata["parent_consumption_cycle_version"] == (
        OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION
    )
    assert state.metadata["parent_consumption_status"] == (
        OBJECTIVE_AGENT_PARENT_CONSUMPTION_STATUS_CONSUMED
    )
    assert state.metadata["parent_consumed_child_packet_count"] == 3
    assert state.metadata["parent_consumed_child_packet_ids"] == (
        result.consumed_child_packet_ids
    )
    assert state.metadata["does_not_scrape_grandchildren"] is True
    assert state.metadata["does_not_gather_raw_leaf_internals"] is True
    assert state.metadata["does_not_build_parent_packet_yet"] is True
    assert state.metadata["does_not_create_runtime_task"] is True
    assert state.metadata["does_not_mutate_runtime_topology"] is True

    node_payload = character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["parent_consumption_cycle_version"] == (
        OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION
    )
    assert node_payload["parent_consumption_status"] == (
        OBJECTIVE_AGENT_PARENT_CONSUMPTION_STATUS_CONSUMED
    )
    assert node_payload["parent_consumed_child_packet_count"] == 3
    assert node_payload["parent_consumption_artifact_ref"] == (
        result.latest_parent_artifact_ref
    )

    assert result.context is not None
    assert result.provider_request is not None
    assert result.artifact is not None
    assert result.updated_state is not None

    assert set(result.artifact.source_child_labels) == {
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    }

    # Important V5.18.4 boundary: parent consumption does not change tree structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: parent_consumption_cycle_consumes_ready_character_system_children")
    print(format_parent_consumption_cycle_result(result))
    print()


def test_parent_consumption_cycle_can_prepare_children_first() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, result = run_parent_agent_consumption_cycle(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        request_id="v5_18_4_prepare_children_inline",
        prepare_missing_child_packets=True,
        started_at="2026-06-05T07:04:00+00:00",
        completed_at="2026-06-05T07:05:00+00:00",
    )

    assert result.ran is True
    assert result.consumed_child_packet_count == 3
    assert result.registry_state_count == 4

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state is not None
    assert state.metadata["parent_consumed_child_packet_count"] == 3

    print("PASS: parent_consumption_cycle_can_prepare_children_first")
    print()


def test_deterministic_parent_consumption_artifact_uses_immediate_child_inputs_only() -> None:
    tree, registry, character_system = prepare_character_system_children()

    context = build_parent_consumption_context(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        request_id="v5_18_4_artifact_context",
    )

    assert context.built is True

    artifact = build_deterministic_parent_consumption_artifact(
        context=context,
        created_at="2026-06-05T07:06:00+00:00",
    )

    assert artifact.artifact_ref
    assert artifact.title == (
        "Character System deterministic parent consumption artifact"
    )
    assert "Character System consumed 3 trusted immediate child packet(s)" in (
        artifact.summary
    )
    assert len(artifact.source_child_packet_ids) == 3
    assert len(artifact.source_child_node_ids) == 3
    assert set(artifact.source_child_labels) == {
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    }
    assert "Immediate child packet inputs" in artifact.text
    assert "Deterministic parent result" in artifact.text

    print("PASS: deterministic_parent_consumption_artifact_uses_immediate_child_inputs_only")
    print()


def test_parent_consumption_blocks_when_child_packets_missing() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, result = run_parent_agent_consumption_cycle(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        request_id="v5_18_4_missing_child_packets",
        started_at="2026-06-05T07:07:00+00:00",
        completed_at="2026-06-05T07:08:00+00:00",
    )

    assert result.ran is False
    assert result.context_built is False
    assert result.provider_request_built is False
    assert result.blocking_flags

    assert (
        "parent_consumption_context_not_built" in result.blocking_flags
        or any("child_missing_packet" in flag for flag in result.blocking_flags)
        or "child_packets_not_ready_for_parent_consumption" in result.blocking_flags
    )

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_BLOCKED

    print("PASS: parent_consumption_blocks_when_child_packets_missing")
    print()


def test_parent_consumption_blocks_missing_parent_node() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, result = run_parent_agent_consumption_cycle(
        tree=tree,
        registry=registry,
        parent_node_id="missing_parent",
    )

    assert result.ran is False
    assert "parent_node_missing" in result.blocking_flags
    assert registry.states_by_node_id == {}

    print("PASS: parent_consumption_blocks_missing_parent_node")
    print()


def test_v5_18_4_preserves_architecture_boundaries() -> None:
    import objective_agent_parent_consumption_cycle

    source = inspect.getsource(objective_agent_parent_consumption_cycle)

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

    print("PASS: v5_18_4_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_parent_consumption_cycle_contract_exists()
    test_parent_consumption_cycle_consumes_ready_character_system_children()
    test_parent_consumption_cycle_can_prepare_children_first()
    test_deterministic_parent_consumption_artifact_uses_immediate_child_inputs_only()
    test_parent_consumption_blocks_when_child_packets_missing()
    test_parent_consumption_blocks_missing_parent_node()
    test_v5_18_4_preserves_architecture_boundaries()

    print("ALL V5.18.4 PARENT AGENT CONSUMPTION CYCLE TESTS PASSED")