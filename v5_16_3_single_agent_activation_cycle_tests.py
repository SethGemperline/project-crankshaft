from __future__ import annotations

import inspect

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_ACTIVE,
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_READY,
    OBJECTIVE_AGENT_STOP_REASON_BLOCKED,
    OBJECTIVE_AGENT_STOP_REASON_READY,
    ObjectiveAgentCycleBudget,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    objective_tree_node_has_agent_binding,
)
from objective_agent_runtime import (
    OBJECTIVE_AGENT_CONTEXT_VERSION,
    OBJECTIVE_AGENT_FAKE_PROVIDER_SOURCE,
    OBJECTIVE_AGENT_RUNTIME_VERSION,
    ObjectiveAgentActivationContext,
    ObjectiveAgentCycleProviderResult,
    activate_single_objective_agent_cycle,
    build_objective_agent_activation_context,
    deterministic_fake_objective_agent_cycle_provider,
    format_objective_agent_activation_context,
    format_objective_agent_activation_result,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.16.3
# SINGLE OBJECTIVE AGENT ACTIVATION CYCLE TESTS
# ============================================================
#
# Purpose:
# - Prove one ObjectiveTree node-agent can activate for one bounded cycle.
# - Prove the runtime builds local chainmail context.
# - Prove a deterministic fake/provider-shaped cycle result updates state.
# - Prove the updated state is saved in the registry.
# - Prove node metadata refreshes from the registry after activation.
#
# Boundary:
# - No live AI/provider network calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf-task execution.
# - No parent-agent synthesis.
# - No autonomous tree traversal.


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


def test_single_agent_activation_runtime_contract_exists() -> None:
    import objective_agent_runtime

    source = inspect.getsource(objective_agent_runtime)

    assert (
        OBJECTIVE_AGENT_RUNTIME_VERSION
        == "v5_16_3_single_objective_agent_activation_cycle"
    )
    assert (
        OBJECTIVE_AGENT_CONTEXT_VERSION
        == "v5_16_3_objective_agent_activation_context"
    )

    assert "class ObjectiveAgentActivationContext" in source
    assert "class ObjectiveAgentCycleProviderResult" in source
    assert "class ObjectiveAgentActivationResult" in source
    assert "def build_objective_agent_activation_context" in source
    assert "def deterministic_fake_objective_agent_cycle_provider" in source
    assert "def activate_single_objective_agent_cycle" in source

    print("PASS: single_agent_activation_runtime_contract_exists")
    print()


def test_activation_context_uses_local_chainmail_scope_for_protagonist() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    registry, activation = activate_single_objective_agent_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        started_at="2026-06-04T12:00:00+00:00",
        completed_at="2026-06-04T12:01:00+00:00",
    )

    assert activation.activated is True
    assert activation.context is not None

    context = activation.context

    assert isinstance(context, ObjectiveAgentActivationContext)
    assert context.version == OBJECTIVE_AGENT_CONTEXT_VERSION
    assert context.node_label == "Protagonist"
    assert context.parent_label == "Character System"
    assert "Antagonist / Opposition" in context.sibling_labels
    assert "Supporting Cast" in context.sibling_labels
    assert "full-tree raw context flood" in context.context_scope_note

    assert "Story Foundation" not in context.sibling_labels
    assert "Plot and Chapter Structure" not in context.sibling_labels

    print("PASS: activation_context_uses_local_chainmail_scope_for_protagonist")
    print(format_objective_agent_activation_context(context))
    print()


def test_activate_protagonist_single_cycle_creates_registry_state_and_artifact_ref() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    registry, result = activate_single_objective_agent_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        started_at="2026-06-04T12:05:00+00:00",
        completed_at="2026-06-04T12:06:00+00:00",
    )

    assert result.activated is True
    assert result.objective_node_label == "Protagonist"
    assert result.provider_source == OBJECTIVE_AGENT_FAKE_PROVIDER_SOURCE
    assert result.status_before != OBJECTIVE_AGENT_STATUS_ACTIVE
    assert result.status_after == OBJECTIVE_AGENT_STATUS_READY
    assert result.stop_reason == OBJECTIVE_AGENT_STOP_REASON_READY
    assert result.cycle_index == 1
    assert result.context_built is True
    assert result.metadata_refreshed is True
    assert result.registry_state_count == 1
    assert len(result.produced_artifact_refs) == 1

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_READY
    assert state.cycle_index == 1
    assert len(state.cycle_history) == 1
    assert state.cycle_history[0].status_before == OBJECTIVE_AGENT_STATUS_ACTIVE
    assert state.cycle_history[0].status_after == OBJECTIVE_AGENT_STATUS_READY
    assert state.latest_agent_artifact_ref in result.produced_artifact_refs
    assert "Protagonist agent cycle 1" in state.local_state_summary

    payload = protagonist.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert payload["agent_status"] == OBJECTIVE_AGENT_STATUS_READY
    assert payload["cycle_index"] == 1
    assert payload["latest_agent_artifact_ref"] == state.latest_agent_artifact_ref
    assert objective_tree_node_has_agent_binding(protagonist) is True

    # Metadata changed, but ObjectiveTree structure did not.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: activate_protagonist_single_cycle_creates_registry_state_and_artifact_ref")
    print(format_objective_agent_activation_result(result))
    print()


def test_default_fake_provider_is_provider_shaped_without_live_ai() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    registry, result = activate_single_objective_agent_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        started_at="2026-06-04T12:10:00+00:00",
        completed_at="2026-06-04T12:11:00+00:00",
    )

    assert result.activated is True
    assert result.context is not None
    assert result.updated_state is not None

    provider_result = deterministic_fake_objective_agent_cycle_provider(
        result.context,
        result.updated_state,
        ObjectiveAgentCycleBudget(max_calls=1, max_steps=1),
    )

    assert provider_result.provider_source == OBJECTIVE_AGENT_FAKE_PROVIDER_SOURCE
    assert provider_result.succeeded is True
    assert provider_result.produced_artifact_refs
    assert "assignment=" in provider_result.produced_artifact_text

    print("PASS: default_fake_provider_is_provider_shaped_without_live_ai")
    print()


def test_custom_scripted_provider_can_block_agent_without_artifact() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    def blocking_provider(context, state, budget):
        return ObjectiveAgentCycleProviderResult(
            provider_source="scripted_blocking_provider_v5_16_3",
            succeeded=False,
            cycle_note="Scripted provider blocked the agent for test purposes.",
            local_state_summary="Agent needs more context before producing.",
            status_after=OBJECTIVE_AGENT_STATUS_BLOCKED,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_BLOCKED,
            produced_artifact_refs=[],
            blocking_flags=["scripted_block"],
        )

    registry, result = activate_single_objective_agent_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        provider=blocking_provider,
        started_at="2026-06-04T12:20:00+00:00",
        completed_at="2026-06-04T12:21:00+00:00",
    )

    assert result.activated is False
    assert result.provider_source == "scripted_blocking_provider_v5_16_3"
    assert result.status_after == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert result.stop_reason == OBJECTIVE_AGENT_STOP_REASON_BLOCKED
    assert "scripted_block" in result.blocking_flags
    assert result.produced_artifact_refs == []

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert state.cycle_index == 1
    assert state.latest_agent_artifact_ref == ""

    print("PASS: custom_scripted_provider_can_block_agent_without_artifact")
    print(format_objective_agent_activation_result(result))
    print()


def test_activation_can_use_existing_registry_state_without_duplicate() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    registry, first = activate_single_objective_agent_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        started_at="2026-06-04T12:30:00+00:00",
        completed_at="2026-06-04T12:31:00+00:00",
    )

    registry, second = activate_single_objective_agent_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        started_at="2026-06-04T12:32:00+00:00",
        completed_at="2026-06-04T12:33:00+00:00",
    )

    assert first.activated is True
    assert second.activated is True
    assert first.agent_id == second.agent_id
    assert second.cycle_index == 2
    assert second.registry_state_count == 1

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.cycle_index == 2
    assert len(state.cycle_history) == 2
    assert "cycle 2" in state.local_state_summary

    print("PASS: activation_can_use_existing_registry_state_without_duplicate")
    print()


def test_activate_missing_node_is_blocked_without_registry_mutation() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry_after, result = activate_single_objective_agent_cycle(
        tree=tree,
        registry=registry,
        objective_node_id="missing_node_ref",
    )

    assert result.activated is False
    assert "objective_node_missing" in result.blocking_flags
    assert registry_after.states_by_node_id == {}
    assert registry_after.node_id_by_agent_id == {}

    print("PASS: activate_missing_node_is_blocked_without_registry_mutation")
    print()


def test_v5_16_3_preserves_architecture_boundaries() -> None:
    import objective_agent_runtime

    source = inspect.getsource(objective_agent_runtime)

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
        "create_leaf_task(",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_16_3_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_single_agent_activation_runtime_contract_exists()
    test_activation_context_uses_local_chainmail_scope_for_protagonist()
    test_activate_protagonist_single_cycle_creates_registry_state_and_artifact_ref()
    test_default_fake_provider_is_provider_shaped_without_live_ai()
    test_custom_scripted_provider_can_block_agent_without_artifact()
    test_activation_can_use_existing_registry_state_without_duplicate()
    test_activate_missing_node_is_blocked_without_registry_mutation()
    test_v5_16_3_preserves_architecture_boundaries()

    print("ALL V5.16.3 SINGLE AGENT ACTIVATION CYCLE TESTS PASSED")