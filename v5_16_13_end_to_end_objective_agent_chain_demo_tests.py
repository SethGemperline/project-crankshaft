from __future__ import annotations

import inspect

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY
from objective_agent_chain_demo import (
    OBJECTIVE_AGENT_CHAIN_DEMO_SYNTHETIC_WORKSTREAM_SOURCE,
    OBJECTIVE_AGENT_CHAIN_DEMO_VERSION,
    format_objective_agent_chain_demo_result,
    run_objective_agent_chain_demo,
)
from objective_agent_higher_runtime import OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION
from objective_agent_registry import get_objective_agent_state_for_node
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.16.13
# END-TO-END OBJECTIVEAGENT CHAIN DEMO TESTS
# ============================================================
#
# Purpose:
# - Prove the V5.16 backend chain can run end-to-end through the demo tree:
#     leaf task ->
#     child agent ->
#     child output packet ->
#     parent agent ->
#     parent output packet ->
#     root/higher agent.
# - Prove Character System uses a real child-agent leaf-backed chain.
# - Prove non-Character root workstreams use explicit synthetic ready packets.
# - Prove root metadata records the chain demo artifact.
#
# Boundary:
# - Backend chain demo/validation only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No old synthesis artifact attachment.
# - No autonomous traversal beyond explicit demo path.


def child_ids_snapshot(tree) -> dict[str, list[str]]:
    return {
        node_id: list(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }


def test_chain_demo_contract_exists() -> None:
    import objective_agent_chain_demo

    source = inspect.getsource(objective_agent_chain_demo)

    assert (
        OBJECTIVE_AGENT_CHAIN_DEMO_VERSION
        == "v5_16_13_end_to_end_objective_agent_chain_demo"
    )
    assert "class ObjectiveAgentChainDemoChildResult" in source
    assert "class ObjectiveAgentChainDemoWorkstreamResult" in source
    assert "class ObjectiveAgentChainDemoResult" in source
    assert "def run_objective_agent_chain_demo" in source
    assert "def format_objective_agent_chain_demo_result" in source

    print("PASS: chain_demo_contract_exists")
    print()


def test_chain_demo_runs_leaf_to_root_path() -> None:
    tree = build_default_novel_objective_tree_static()
    structure_before = child_ids_snapshot(tree)

    agent_registry, leaf_registry, result = run_objective_agent_chain_demo(
        tree=tree,
    )

    assert result.ran is True
    assert result.version == OBJECTIVE_AGENT_CHAIN_DEMO_VERSION
    assert result.root_node_id == tree.root_objective_node_id
    assert result.root_agent_id
    assert result.root_artifact_ref.startswith("higher_agent_artifact_")
    assert result.character_system_agent_id
    assert result.character_parent_cycle_ran is True
    assert result.character_parent_packet_attached is True
    assert result.higher_input_ready is True
    assert result.higher_cycle_ran is True
    assert len(result.real_child_results) == 3

    for child in result.real_child_results:
        assert child.leaf_delegated is True
        assert child.leaf_task_id
        assert child.leaf_artifact_ref.startswith("leaf_artifact_")
        assert child.child_packet_built is True
        assert child.child_packet_attached is True
        assert child.child_packet_id

    assert result.workstream_results
    assert any(
        workstream.source == "real_character_system_child_agent_chain"
        for workstream in result.workstream_results
    )
    assert any(
        workstream.source == OBJECTIVE_AGENT_CHAIN_DEMO_SYNTHETIC_WORKSTREAM_SOURCE
        for workstream in result.workstream_results
    )

    for workstream in result.workstream_results:
        assert workstream.parent_packet_built is True
        assert workstream.parent_packet_attached is True
        assert workstream.parent_artifact_ref

    root_state = get_objective_agent_state_for_node(
        agent_registry,
        tree.root_objective_node_id,
    )

    assert root_state is not None
    assert root_state.latest_agent_artifact_ref == result.root_artifact_ref
    assert root_state.metadata["higher_runtime_version"] == (
        OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION
    )
    assert root_state.metadata["consumes_parent_agent_packets_not_raw_descendants"] is True
    assert root_state.metadata["does_not_call_old_root_synthesis"] is True

    root_payload = tree.get_node(tree.root_objective_node_id).metadata[
        OBJECTIVE_AGENT_METADATA_KEY
    ]

    assert root_payload["chain_demo_version"] == OBJECTIVE_AGENT_CHAIN_DEMO_VERSION
    assert root_payload["chain_demo_real_branch"] == "Character System"
    assert root_payload["chain_demo_root_artifact_ref"] == result.root_artifact_ref
    assert root_payload["latest_higher_agent_artifact_ref"] == result.root_artifact_ref

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: chain_demo_runs_leaf_to_root_path")
    print(format_objective_agent_chain_demo_result(result))
    print()


def test_chain_demo_leaf_registry_contains_real_character_leaf_tasks() -> None:
    tree = build_default_novel_objective_tree_static()

    agent_registry, leaf_registry, result = run_objective_agent_chain_demo(
        tree=tree,
    )

    assert result.ran is True

    leaf_ids = set(leaf_registry.leaf_tasks_by_id.keys())
    child_leaf_ids = {child.leaf_task_id for child in result.real_child_results}

    assert child_leaf_ids
    assert child_leaf_ids.issubset(leaf_ids)

    for leaf_id in child_leaf_ids:
        task = leaf_registry.leaf_tasks_by_id[leaf_id]
        assert task.produced_artifact_ref.startswith("leaf_artifact_")
        assert task.metadata["leaf_execution_version"] == (
            "v5_16_7_deterministic_leaf_task_execution"
        )
        assert "Mara Vale" in task.metadata["produced_content"]

    print("PASS: chain_demo_leaf_registry_contains_real_character_leaf_tasks")
    print()


def test_chain_demo_is_blocked_without_tree() -> None:
    agent_registry, leaf_registry, result = run_objective_agent_chain_demo(
        tree=None,
    )

    assert result.ran is False
    assert "missing_objective_tree" in result.blocking_flags

    print("PASS: chain_demo_is_blocked_without_tree")
    print()


def test_v5_16_13_preserves_architecture_boundaries() -> None:
    import objective_agent_chain_demo

    source = inspect.getsource(objective_agent_chain_demo)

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

    print("PASS: v5_16_13_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_chain_demo_contract_exists()
    test_chain_demo_runs_leaf_to_root_path()
    test_chain_demo_leaf_registry_contains_real_character_leaf_tasks()
    test_chain_demo_is_blocked_without_tree()
    test_v5_16_13_preserves_architecture_boundaries()

    print("ALL V5.16.13 END-TO-END OBJECTIVEAGENT CHAIN DEMO TESTS PASSED")