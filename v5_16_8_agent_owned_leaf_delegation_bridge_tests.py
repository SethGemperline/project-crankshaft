from __future__ import annotations

import inspect

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    build_objective_agent_metadata_ref_payload,
)
from objective_agent_leaf_runtime import (
    OBJECTIVE_AGENT_LEAF_RUNTIME_VERSION,
    build_name_options_leaf_delegation_request,
    delegate_execute_and_consume_leaf_for_agent,
    format_objective_agent_leaf_delegation_result,
)
from objective_agent_leaf_task import (
    OBJECTIVE_AGENT_LEAF_STATUS_COMPLETE,
    get_direct_leaf_tasks_for_agent,
    get_objective_agent_leaf_task,
    make_objective_agent_leaf_task_registry,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.16.8
# AGENT-OWNED LEAF DELEGATION BRIDGE TESTS
# ============================================================
#
# Purpose:
# - Prove one ObjectiveAgent can delegate a direct one-shot leaf task.
# - Prove the leaf task is registered, attached, executed, and consumed.
# - Prove the owning agent state records direct and consumed leaf refs.
# - Prove node metadata refreshes with leaf result refs.
# - Prove parent agents do not inherit child-agent leaf counts.
#
# Boundary:
# - Backend bridge only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No parent-agent synthesis.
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


def test_leaf_runtime_contract_exists() -> None:
    import objective_agent_leaf_runtime

    source = inspect.getsource(objective_agent_leaf_runtime)

    assert (
        OBJECTIVE_AGENT_LEAF_RUNTIME_VERSION
        == "v5_16_8_agent_owned_leaf_delegation_bridge"
    )
    assert "class ObjectiveAgentLeafDelegationRequest" in source
    assert "class ObjectiveAgentLeafDelegationResult" in source
    assert "def build_name_options_leaf_delegation_request" in source
    assert "def delegate_execute_and_consume_leaf_for_agent" in source

    print("PASS: leaf_runtime_contract_exists")
    print()


def test_name_options_request_targets_selected_node() -> None:
    request = build_name_options_leaf_delegation_request(
        objective_node_id="objective_node_test",
        requested_by="v5_16_8_test",
    )

    assert request.version == OBJECTIVE_AGENT_LEAF_RUNTIME_VERSION
    assert request.objective_node_id == "objective_node_test"
    assert request.leaf_label == "Generate protagonist name options"
    assert "name options" in request.leaf_instruction
    assert request.expected_artifact_type == "Name Options"
    assert request.requested_by == "v5_16_8_test"

    print("PASS: name_options_request_targets_selected_node")
    print()


def test_protagonist_agent_delegates_executes_and_consumes_leaf() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    structure_before = child_ids_snapshot(tree)

    agent_registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    request = build_name_options_leaf_delegation_request(
        objective_node_id=protagonist.objective_node_id,
        requested_by="v5_16_8_test",
    )

    agent_registry, leaf_registry, result = delegate_execute_and_consume_leaf_for_agent(
        tree=tree,
        agent_registry=agent_registry,
        leaf_registry=leaf_registry,
        request=request,
        created_at="2026-06-04T17:00:00+00:00",
        executed_at="2026-06-04T17:01:00+00:00",
        consumed_at="2026-06-04T17:02:00+00:00",
    )

    assert result.delegated is True
    assert result.objective_node_label == "Protagonist"
    assert result.leaf_registered is True
    assert result.leaf_ref_attached_to_agent is True
    assert result.leaf_executed is True
    assert result.leaf_consumed_by_agent is True
    assert result.node_metadata_refreshed is True
    assert result.artifact_ref.startswith("leaf_artifact_")
    assert result.direct_leaf_count == 1
    assert result.consumed_leaf_count == 1

    agent_state = get_objective_agent_state_for_node(
        agent_registry,
        protagonist.objective_node_id,
    )

    assert agent_state is not None
    assert result.leaf_task_id in agent_state.leaf_task_refs
    assert result.leaf_task_id in agent_state.consumed_leaf_task_refs
    assert result.artifact_ref in agent_state.owned_artifact_refs
    assert agent_state.latest_agent_artifact_ref == result.artifact_ref
    assert "consumed leaf task" in agent_state.local_state_summary

    leaf_task = get_objective_agent_leaf_task(
        leaf_registry,
        result.leaf_task_id,
    )

    assert leaf_task is not None
    assert leaf_task.status == OBJECTIVE_AGENT_LEAF_STATUS_COMPLETE
    assert leaf_task.produced_artifact_ref == result.artifact_ref
    assert "Mara Vale" in leaf_task.metadata["produced_content"]

    direct_tasks = get_direct_leaf_tasks_for_agent(
        leaf_registry,
        result.agent_id,
    )

    assert [task.leaf_task_id for task in direct_tasks] == [result.leaf_task_id]

    node_payload = protagonist.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["agent_id"] == result.agent_id
    assert node_payload["direct_leaf_count"] == 1
    assert node_payload["consumed_leaf_count"] == 1
    assert node_payload["latest_agent_artifact_ref"] == result.artifact_ref
    assert node_payload["leaf_runtime_version"] == OBJECTIVE_AGENT_LEAF_RUNTIME_VERSION
    assert node_payload["latest_direct_leaf_task_ref"] == result.leaf_task_id
    assert node_payload["latest_consumed_leaf_artifact_ref"] == result.artifact_ref

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: protagonist_agent_delegates_executes_and_consumes_leaf")
    print(format_objective_agent_leaf_delegation_result(result))
    print()


def test_parent_agent_does_not_inherit_child_leaf_runtime_counts() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    agent_registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    child_request = build_name_options_leaf_delegation_request(
        objective_node_id=protagonist.objective_node_id,
        requested_by="v5_16_8_test",
    )

    agent_registry, leaf_registry, child_result = (
        delegate_execute_and_consume_leaf_for_agent(
            tree=tree,
            agent_registry=agent_registry,
            leaf_registry=leaf_registry,
            request=child_request,
            created_at="2026-06-04T17:10:00+00:00",
            executed_at="2026-06-04T17:11:00+00:00",
            consumed_at="2026-06-04T17:12:00+00:00",
        )
    )

    assert child_result.delegated is True

    # Bind the parent agent after the child leaf work exists.
    from objective_agent_registry import acquire_or_initialize_objective_agent_state_for_node

    agent_registry, parent_binding = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=agent_registry,
        objective_node_id=character_system.objective_node_id,
        agent_id="agent_character_system_v5_16_8_parent_boundary",
        bind_to_node_metadata=True,
        created_at="2026-06-04T17:13:00+00:00",
        bound_at="2026-06-04T17:14:00+00:00",
    )

    assert parent_binding.bound is True

    parent_state = get_objective_agent_state_for_node(
        agent_registry,
        character_system.objective_node_id,
    )

    assert parent_state is not None
    assert parent_state.leaf_task_refs == []
    assert parent_state.consumed_leaf_task_refs == []

    parent_payload = build_objective_agent_metadata_ref_payload(parent_state)

    assert parent_payload["direct_leaf_count"] == 0
    assert parent_payload["consumed_leaf_count"] == 0

    parent_node_payload = character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert parent_node_payload["direct_leaf_count"] == 0
    assert parent_node_payload["consumed_leaf_count"] == 0

    print("PASS: parent_agent_does_not_inherit_child_leaf_runtime_counts")
    print()


def test_leaf_delegation_blocks_missing_node_without_registry_mutation() -> None:
    tree = build_default_novel_objective_tree_static()
    agent_registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    request = build_name_options_leaf_delegation_request(
        objective_node_id="missing_node_ref",
        requested_by="v5_16_8_test",
    )

    agent_registry, leaf_registry, result = delegate_execute_and_consume_leaf_for_agent(
        tree=tree,
        agent_registry=agent_registry,
        leaf_registry=leaf_registry,
        request=request,
    )

    assert result.delegated is False
    assert "objective_node_missing" in result.blocking_flags
    assert agent_registry.states_by_node_id == {}
    assert leaf_registry.leaf_tasks_by_id == {}

    print("PASS: leaf_delegation_blocks_missing_node_without_registry_mutation")
    print()


def test_leaf_delegation_blocks_missing_instruction() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    agent_registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    from objective_agent_leaf_runtime import ObjectiveAgentLeafDelegationRequest

    request = ObjectiveAgentLeafDelegationRequest(
        version=OBJECTIVE_AGENT_LEAF_RUNTIME_VERSION,
        objective_node_id=protagonist.objective_node_id,
        leaf_label="Bad leaf request",
        leaf_instruction="",
    )

    agent_registry, leaf_registry, result = delegate_execute_and_consume_leaf_for_agent(
        tree=tree,
        agent_registry=agent_registry,
        leaf_registry=leaf_registry,
        request=request,
    )

    assert result.delegated is False
    assert "missing_leaf_instruction" in result.blocking_flags
    assert agent_registry.states_by_node_id == {}
    assert leaf_registry.leaf_tasks_by_id == {}

    print("PASS: leaf_delegation_blocks_missing_instruction")
    print()


def test_v5_16_8_preserves_architecture_boundaries() -> None:
    import objective_agent_leaf_runtime

    source = inspect.getsource(objective_agent_leaf_runtime)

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

    print("PASS: v5_16_8_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_leaf_runtime_contract_exists()
    test_name_options_request_targets_selected_node()
    test_protagonist_agent_delegates_executes_and_consumes_leaf()
    test_parent_agent_does_not_inherit_child_leaf_runtime_counts()
    test_leaf_delegation_blocks_missing_node_without_registry_mutation()
    test_leaf_delegation_blocks_missing_instruction()
    test_v5_16_8_preserves_architecture_boundaries()

    print("ALL V5.16.8 AGENT-OWNED LEAF DELEGATION BRIDGE TESTS PASSED")