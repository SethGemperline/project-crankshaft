from __future__ import annotations

import inspect

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_ROLE_CHILD,
    OBJECTIVE_AGENT_ROLE_PARENT,
    OBJECTIVE_AGENT_STATE_CONTRACT_VERSION,
    OBJECTIVE_AGENT_STATUS_DORMANT,
    OBJECTIVE_AGENT_STATUS_READY,
    OBJECTIVE_AGENT_STOP_REASON_READY,
    objective_agent_state_with_cycle_record,
)
from objective_agent_registry import (
    OBJECTIVE_AGENT_REGISTRY_VERSION,
    ObjectiveAgentRegistry,
    acquire_or_initialize_objective_agent_state_for_node,
    format_objective_agent_node_binding_result,
    format_objective_agent_registry_summary,
    get_objective_agent_state_by_agent_id,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    objective_tree_node_has_agent_binding,
    refresh_objective_agent_node_metadata_from_registry,
    update_objective_agent_state_in_registry,
    validate_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.16.2
# AGENT REGISTRY / NODE BINDING TESTS
# ============================================================
#
# Purpose:
# - Prove ObjectiveAgentState records live in a separate registry keyed by node_id.
# - Prove ObjectiveTree nodes can acquire/init agent state.
# - Prove node metadata receives lightweight refs only.
# - Prove repeated acquisition reuses the existing agent state instead of
#   creating duplicates.
# - Prove updated registry state can refresh node metadata.
#
# Boundary:
# - Registry and metadata binding only.
# - No provider calls.
# - No activation cycle execution.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf-task execution.
# - No parent synthesis.
# - No UI changes.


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


def test_objective_agent_registry_contract_exists() -> None:
    import objective_agent_registry

    source = inspect.getsource(objective_agent_registry)

    assert (
        OBJECTIVE_AGENT_REGISTRY_VERSION
        == "v5_16_2_objective_agent_registry_node_binding"
    )

    assert "class ObjectiveAgentRegistry" in source
    assert "class ObjectiveAgentNodeBindingResult" in source
    assert "def acquire_or_initialize_objective_agent_state_for_node" in source
    assert "def bind_objective_agent_state_to_node_metadata" in source
    assert "def refresh_objective_agent_node_metadata_from_registry" in source
    assert "def validate_objective_agent_registry" in source

    print("PASS: objective_agent_registry_contract_exists")
    print()


def test_make_empty_registry_is_valid() -> None:
    registry = make_objective_agent_registry()

    assert isinstance(registry, ObjectiveAgentRegistry)
    assert registry.version == OBJECTIVE_AGENT_REGISTRY_VERSION
    assert registry.states_by_node_id == {}
    assert registry.node_id_by_agent_id == {}

    validation = validate_objective_agent_registry(registry)

    assert validation.is_valid is True
    assert validation.state_count == 0

    print("PASS: make_empty_registry_is_valid")
    print(format_objective_agent_registry_summary(registry))
    print()


def test_acquire_protagonist_agent_state_and_bind_lightweight_metadata() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    registry, result = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        agent_id="agent_protagonist_v5_16_2",
        created_at="2026-06-04T11:00:00+00:00",
        bound_at="2026-06-04T11:01:00+00:00",
    )

    assert result.bound is True
    assert result.created_new_state is True
    assert result.agent_id == "agent_protagonist_v5_16_2"
    assert result.agent_status == OBJECTIVE_AGENT_STATUS_DORMANT
    assert result.agent_role == OBJECTIVE_AGENT_ROLE_CHILD
    assert result.registry_state_count == 1

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.node_label == "Protagonist"
    assert state.agent_id == "agent_protagonist_v5_16_2"

    payload = protagonist.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert payload["agent_contract_version"] == OBJECTIVE_AGENT_STATE_CONTRACT_VERSION
    assert payload["binding_version"] == OBJECTIVE_AGENT_REGISTRY_VERSION
    assert payload["agent_id"] == "agent_protagonist_v5_16_2"
    assert payload["agent_state_ref"] == "agent_protagonist_v5_16_2"
    assert payload["agent_status"] == OBJECTIVE_AGENT_STATUS_DORMANT
    assert payload["agent_role"] == OBJECTIVE_AGENT_ROLE_CHILD
    assert payload["bound_at"] == "2026-06-04T11:01:00+00:00"

    assert objective_tree_node_has_agent_binding(protagonist) is True

    # Node metadata binding is allowed in V5.16.2, but tree structure must not change.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: acquire_protagonist_agent_state_and_bind_lightweight_metadata")
    print(format_objective_agent_node_binding_result(result))
    print()


def test_repeated_acquire_reuses_existing_agent_state_without_duplicate() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    registry, first = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        agent_id="agent_reuse_v5_16_2",
        created_at="2026-06-04T11:05:00+00:00",
        bound_at="2026-06-04T11:06:00+00:00",
    )

    registry, second = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        agent_id="agent_should_not_replace_existing",
        created_at="2026-06-04T11:07:00+00:00",
        bound_at="2026-06-04T11:08:00+00:00",
    )

    assert first.bound is True
    assert first.created_new_state is True
    assert second.bound is True
    assert second.created_new_state is False
    assert second.agent_id == "agent_reuse_v5_16_2"
    assert len(registry.states_by_node_id) == 1
    assert len(registry.node_id_by_agent_id) == 1

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.agent_id == "agent_reuse_v5_16_2"

    print("PASS: repeated_acquire_reuses_existing_agent_state_without_duplicate")
    print()


def test_registry_can_bind_multiple_child_and_parent_agents() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    antagonist = find_node_by_label(tree, "Antagonist / Opposition")
    supporting_cast = find_node_by_label(tree, "Supporting Cast")
    character_system = find_node_by_label(tree, "Character System")

    registry = make_objective_agent_registry()

    for node, agent_id in [
        (protagonist, "agent_protagonist_multi_v5_16_2"),
        (antagonist, "agent_antagonist_multi_v5_16_2"),
        (supporting_cast, "agent_supporting_cast_multi_v5_16_2"),
        (character_system, "agent_character_system_multi_v5_16_2"),
    ]:
        registry, result = acquire_or_initialize_objective_agent_state_for_node(
            tree=tree,
            registry=registry,
            objective_node_id=node.objective_node_id,
            agent_id=agent_id,
            created_at="2026-06-04T11:10:00+00:00",
            bound_at="2026-06-04T11:11:00+00:00",
        )

        assert result.bound is True

    validation = validate_objective_agent_registry(registry)

    assert validation.is_valid is True
    assert validation.state_count == 4

    parent_state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert parent_state is not None
    assert parent_state.role == OBJECTIVE_AGENT_ROLE_PARENT

    assert protagonist.metadata[OBJECTIVE_AGENT_METADATA_KEY]["agent_role"] == (
        OBJECTIVE_AGENT_ROLE_CHILD
    )
    assert character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]["agent_role"] == (
        OBJECTIVE_AGENT_ROLE_PARENT
    )

    print("PASS: registry_can_bind_multiple_child_and_parent_agents")
    print(format_objective_agent_registry_summary(registry))
    print()


def test_registry_reverse_lookup_by_agent_id() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    registry, result = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        agent_id="agent_reverse_lookup_v5_16_2",
        created_at="2026-06-04T11:20:00+00:00",
    )

    assert result.bound is True

    state = get_objective_agent_state_by_agent_id(
        registry,
        "agent_reverse_lookup_v5_16_2",
    )

    assert state is not None
    assert state.node_id == protagonist.objective_node_id
    assert state.node_label == "Protagonist"

    print("PASS: registry_reverse_lookup_by_agent_id")
    print()


def test_registry_update_then_metadata_refresh_tracks_new_agent_status() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    registry, result = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        agent_id="agent_refresh_v5_16_2",
        created_at="2026-06-04T11:30:00+00:00",
        bound_at="2026-06-04T11:31:00+00:00",
    )

    assert result.bound is True

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None

    updated_state = objective_agent_state_with_cycle_record(
        state,
        status_after=OBJECTIVE_AGENT_STATUS_READY,
        stop_reason=OBJECTIVE_AGENT_STOP_REASON_READY,
        cycle_note="Registry refresh proof produced an agent artifact ref.",
        produced_artifact_refs=["agent_artifact_refresh_v5_16_2"],
        created_leaf_refs=["leaf_task_refresh_v5_16_2"],
        started_at="2026-06-04T11:32:00+00:00",
        completed_at="2026-06-04T11:33:00+00:00",
    )

    registry = update_objective_agent_state_in_registry(
        registry=registry,
        state=updated_state,
    )

    refresh_result = refresh_objective_agent_node_metadata_from_registry(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        bound_at="2026-06-04T11:34:00+00:00",
    )

    assert refresh_result.bound is True
    assert refresh_result.agent_status == OBJECTIVE_AGENT_STATUS_READY

    payload = protagonist.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert payload["agent_status"] == OBJECTIVE_AGENT_STATUS_READY
    assert payload["latest_agent_artifact_ref"] == "agent_artifact_refresh_v5_16_2"
    assert payload["direct_leaf_count"] == 1
    assert payload["cycle_index"] == 1
    assert payload["bound_at"] == "2026-06-04T11:34:00+00:00"

    print("PASS: registry_update_then_metadata_refresh_tracks_new_agent_status")
    print(format_objective_agent_node_binding_result(refresh_result))
    print()


def test_acquire_missing_node_is_blocked_without_registry_mutation() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry_after, result = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=registry,
        objective_node_id="missing_node_ref",
    )

    assert result.bound is False
    assert "objective_node_missing" in result.blocking_flags
    assert registry_after.states_by_node_id == {}
    assert registry_after.node_id_by_agent_id == {}

    print("PASS: acquire_missing_node_is_blocked_without_registry_mutation")
    print()


def test_v5_16_2_preserves_architecture_boundaries() -> None:
    import objective_agent_registry

    source = inspect.getsource(objective_agent_registry)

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
        "execute_leaf",
        "spawn_leaf",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_16_2_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_objective_agent_registry_contract_exists()
    test_make_empty_registry_is_valid()
    test_acquire_protagonist_agent_state_and_bind_lightweight_metadata()
    test_repeated_acquire_reuses_existing_agent_state_without_duplicate()
    test_registry_can_bind_multiple_child_and_parent_agents()
    test_registry_reverse_lookup_by_agent_id()
    test_registry_update_then_metadata_refresh_tracks_new_agent_status()
    test_acquire_missing_node_is_blocked_without_registry_mutation()
    test_v5_16_2_preserves_architecture_boundaries()

    print("ALL V5.16.2 AGENT REGISTRY / NODE BINDING TESTS PASSED")