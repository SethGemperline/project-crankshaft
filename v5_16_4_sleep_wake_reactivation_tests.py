from __future__ import annotations

import inspect

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_DORMANT,
    OBJECTIVE_AGENT_STATUS_READY,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    objective_tree_node_has_agent_binding,
)
from objective_agent_runtime import (
    activate_single_objective_agent_cycle,
)
from objective_agent_sleep_wake import (
    OBJECTIVE_AGENT_REACTIVATION_PROVIDER_SOURCE,
    OBJECTIVE_AGENT_SLEEP_WAKE_VERSION,
    format_objective_agent_sleep_result,
    format_objective_agent_wake_reactivation_result,
    put_objective_agent_to_sleep,
    sleep_wake_reactivation_provider,
    wake_and_reactivate_objective_agent,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.16.4
# SLEEP / WAKE REACTIVATION TESTS
# ============================================================
#
# Purpose:
# - Prove an ObjectiveAgent can activate, save state, sleep, wake, and
#   reactivate with prior state visible.
# - Prove reactivation continues from prior cycle history rather than starting
#   blindly from scratch.
# - Prove node metadata refreshes after sleep and after wake.
#
# Boundary:
# - Backend sleep/wake proof only.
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


def test_sleep_wake_contract_exists() -> None:
    import objective_agent_sleep_wake

    source = inspect.getsource(objective_agent_sleep_wake)

    assert (
        OBJECTIVE_AGENT_SLEEP_WAKE_VERSION
        == "v5_16_4_objective_agent_sleep_wake_reactivation_proof"
    )
    assert "class ObjectiveAgentSleepResult" in source
    assert "class ObjectiveAgentWakeReactivationResult" in source
    assert "def put_objective_agent_to_sleep" in source
    assert "def sleep_wake_reactivation_provider" in source
    assert "def wake_and_reactivate_objective_agent" in source

    print("PASS: sleep_wake_contract_exists")
    print()


def test_agent_can_sleep_after_first_activation_without_losing_state() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    registry, activation = activate_single_objective_agent_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        started_at="2026-06-04T13:00:00+00:00",
        completed_at="2026-06-04T13:01:00+00:00",
    )

    assert activation.activated is True
    assert activation.cycle_index == 1
    assert activation.produced_artifact_refs

    state_after_activation = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state_after_activation is not None
    first_artifact_ref = state_after_activation.latest_agent_artifact_ref

    registry, sleep_result = put_objective_agent_to_sleep(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        sleep_note="Protagonist agent sleeps after first activation proof.",
        slept_at="2026-06-04T13:02:00+00:00",
    )

    assert sleep_result.slept is True
    assert sleep_result.status_before == OBJECTIVE_AGENT_STATUS_READY
    assert sleep_result.status_after == OBJECTIVE_AGENT_STATUS_DORMANT
    assert sleep_result.cycle_index == 1
    assert sleep_result.metadata_refreshed is True

    sleeping_state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert sleeping_state is not None
    assert sleeping_state.status == OBJECTIVE_AGENT_STATUS_DORMANT
    assert sleeping_state.cycle_index == 1
    assert len(sleeping_state.cycle_history) == 1
    assert sleeping_state.latest_agent_artifact_ref == first_artifact_ref
    assert first_artifact_ref in sleeping_state.owned_artifact_refs

    payload = protagonist.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert payload["agent_status"] == OBJECTIVE_AGENT_STATUS_DORMANT
    assert payload["cycle_index"] == 1
    assert payload["latest_agent_artifact_ref"] == first_artifact_ref
    assert payload["bound_at"] == "2026-06-04T13:02:00+00:00"

    assert objective_tree_node_has_agent_binding(protagonist) is True
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: agent_can_sleep_after_first_activation_without_losing_state")
    print(format_objective_agent_sleep_result(sleep_result))
    print()


def test_wake_reactivation_sees_prior_cycle_and_continues() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    registry, first_activation = activate_single_objective_agent_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        started_at="2026-06-04T13:10:00+00:00",
        completed_at="2026-06-04T13:11:00+00:00",
    )

    assert first_activation.activated is True

    first_state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert first_state is not None

    first_agent_id = first_state.agent_id
    first_artifact_ref = first_state.latest_agent_artifact_ref
    first_cycle_note = first_state.latest_cycle_note

    registry, sleep_result = put_objective_agent_to_sleep(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        sleep_note="Sleep before wake/reactivation continuation proof.",
        slept_at="2026-06-04T13:12:00+00:00",
    )

    assert sleep_result.slept is True

    registry, wake_result = wake_and_reactivate_objective_agent(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        started_at="2026-06-04T13:13:00+00:00",
        completed_at="2026-06-04T13:14:00+00:00",
    )

    assert wake_result.reactivated is True
    assert wake_result.continued_from_prior_state is True
    assert wake_result.agent_id == first_agent_id
    assert wake_result.status_before_wake == OBJECTIVE_AGENT_STATUS_DORMANT
    assert wake_result.status_after_reactivation == OBJECTIVE_AGENT_STATUS_READY
    assert wake_result.prior_cycle_index_seen == 1
    assert wake_result.new_cycle_index == 2
    assert first_artifact_ref in wake_result.prior_artifact_refs_seen
    assert wake_result.prior_cycle_note_seen
    assert wake_result.prior_cycle_note_seen == first_cycle_note
    assert wake_result.produced_artifact_refs
    assert wake_result.activation_result is not None
    assert wake_result.activation_result.provider_source == (
        OBJECTIVE_AGENT_REACTIVATION_PROVIDER_SOURCE
    )

    reactivated_state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert reactivated_state is not None
    assert reactivated_state.agent_id == first_agent_id
    assert reactivated_state.status == OBJECTIVE_AGENT_STATUS_READY
    assert reactivated_state.cycle_index == 2
    assert len(reactivated_state.cycle_history) == 2
    assert first_artifact_ref in reactivated_state.owned_artifact_refs
    assert reactivated_state.latest_agent_artifact_ref in wake_result.produced_artifact_refs
    assert "continued from prior cycle 1" in reactivated_state.local_state_summary

    payload = protagonist.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert payload["agent_status"] == OBJECTIVE_AGENT_STATUS_READY
    assert payload["cycle_index"] == 2
    assert payload["latest_agent_artifact_ref"] == (
        reactivated_state.latest_agent_artifact_ref
    )

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: wake_reactivation_sees_prior_cycle_and_continues")
    print(format_objective_agent_wake_reactivation_result(wake_result))
    print()


def test_reactivation_provider_blocks_when_no_prior_state_visible() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    registry, result = activate_single_objective_agent_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        provider=sleep_wake_reactivation_provider,
        started_at="2026-06-04T13:20:00+00:00",
        completed_at="2026-06-04T13:21:00+00:00",
    )

    assert result.activated is False
    assert result.status_after != OBJECTIVE_AGENT_STATUS_READY
    assert "missing_prior_cycle_state" in result.blocking_flags

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.cycle_index == 1

    print("PASS: reactivation_provider_blocks_when_no_prior_state_visible")
    print()


def test_wake_missing_agent_state_is_blocked() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    registry = make_objective_agent_registry()

    registry, result = wake_and_reactivate_objective_agent(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
    )

    assert result.reactivated is False
    assert "missing_agent_state_for_node" in result.blocking_flags

    print("PASS: wake_missing_agent_state_is_blocked")
    print()


def test_v5_16_4_preserves_architecture_boundaries() -> None:
    import objective_agent_sleep_wake

    source = inspect.getsource(objective_agent_sleep_wake)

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

    print("PASS: v5_16_4_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_sleep_wake_contract_exists()
    test_agent_can_sleep_after_first_activation_without_losing_state()
    test_wake_reactivation_sees_prior_cycle_and_continues()
    test_reactivation_provider_blocks_when_no_prior_state_visible()
    test_wake_missing_agent_state_is_blocked()
    test_v5_16_4_preserves_architecture_boundaries()

    print("ALL V5.16.4 SLEEP / WAKE REACTIVATION TESTS PASSED")