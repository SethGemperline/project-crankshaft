from __future__ import annotations

import inspect

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_ROLE_CHILD,
    OBJECTIVE_AGENT_ROLE_PARENT,
    OBJECTIVE_AGENT_ROLE_ROOT,
    OBJECTIVE_AGENT_STATE_CONTRACT_VERSION,
    OBJECTIVE_AGENT_STATUS_ACTIVE,
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_DORMANT,
    OBJECTIVE_AGENT_STATUS_READY,
    OBJECTIVE_AGENT_STOP_REASON_BLOCKED,
    OBJECTIVE_AGENT_STOP_REASON_READY,
    ObjectiveAgentCycleBudget,
    ObjectiveAgentCycleHistoryEntry,
    ObjectiveAgentState,
    build_objective_agent_metadata_ref_payload,
    build_objective_agent_state_for_node,
    format_objective_agent_state_compact,
    infer_objective_agent_role_from_depth,
    objective_agent_state_with_cycle_record,
    objective_agent_state_with_status,
    validate_objective_agent_state,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.16.1
# OBJECTIVE AGENT STATE CONTRACT TESTS
# ============================================================
#
# Purpose:
# - Prove ObjectiveAgentState exists as a separate persistent state contract.
# - Prove an ObjectiveTree node can be represented as a dormant ObjectiveAgent.
# - Prove lifecycle status transitions are copy/update state transitions.
# - Prove cycle history, artifact refs, guidance refs, and future leaf refs
#   have durable slots.
# - Prove lightweight node metadata payload can be built without mutating the
#   ObjectiveTree node yet.
#
# Boundary:
# - No provider calls.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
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


def test_objective_agent_state_contract_exists() -> None:
    import objective_agent

    source = inspect.getsource(objective_agent)

    assert (
        OBJECTIVE_AGENT_STATE_CONTRACT_VERSION
        == "v5_16_1_objective_agent_state_contract"
    )

    assert OBJECTIVE_AGENT_METADATA_KEY == "v5_16_objective_agent"

    assert "class ObjectiveAgentState" in source
    assert "class ObjectiveAgentCycleBudget" in source
    assert "class ObjectiveAgentCycleHistoryEntry" in source
    assert "def build_objective_agent_state_for_node" in source
    assert "def validate_objective_agent_state" in source
    assert "def objective_agent_state_with_cycle_record" in source
    assert "def build_objective_agent_metadata_ref_payload" in source

    print("PASS: objective_agent_state_contract_exists")
    print()


def test_agent_role_inference_from_depth() -> None:
    assert infer_objective_agent_role_from_depth(0) == OBJECTIVE_AGENT_ROLE_ROOT
    assert infer_objective_agent_role_from_depth(1) == OBJECTIVE_AGENT_ROLE_PARENT
    assert infer_objective_agent_role_from_depth(2) == OBJECTIVE_AGENT_ROLE_CHILD

    print("PASS: agent_role_inference_from_depth")
    print()


def test_build_dormant_agent_state_for_protagonist_node() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    state = build_objective_agent_state_for_node(
        node=protagonist,
        agent_id="agent_protagonist_v5_16_1",
        created_at="2026-06-04T10:00:00+00:00",
    )

    assert isinstance(state, ObjectiveAgentState)
    assert state.version == OBJECTIVE_AGENT_STATE_CONTRACT_VERSION
    assert state.agent_id == "agent_protagonist_v5_16_1"
    assert state.node_id == protagonist.objective_node_id
    assert state.node_label == "Protagonist"
    assert state.assignment
    assert state.role == OBJECTIVE_AGENT_ROLE_CHILD
    assert state.depth == 2
    assert state.status == OBJECTIVE_AGENT_STATUS_DORMANT
    assert state.cycle_index == 0
    assert state.cycle_history == []
    assert state.leaf_task_refs == []
    assert state.consumed_leaf_task_refs == []

    validation = validate_objective_agent_state(state)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    print("PASS: build_dormant_agent_state_for_protagonist_node")
    print(format_objective_agent_state_compact(state))
    print()


def test_build_parent_agent_state_for_character_system_node() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")

    state = build_objective_agent_state_for_node(
        node=character_system,
        agent_id="agent_character_system_v5_16_1",
        created_at="2026-06-04T10:05:00+00:00",
    )

    assert state.node_label == "Character System"
    assert state.role == OBJECTIVE_AGENT_ROLE_PARENT
    assert state.depth == 1
    assert state.parent_node_id == tree.root_objective_node_id

    validation = validate_objective_agent_state(state)

    assert validation.is_valid is True

    print("PASS: build_parent_agent_state_for_character_system_node")
    print()


def test_agent_status_transition_is_copy_update_not_tree_mutation() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    original_metadata = dict(protagonist.metadata)

    dormant = build_objective_agent_state_for_node(
        node=protagonist,
        agent_id="agent_status_transition_v5_16_1",
        created_at="2026-06-04T10:10:00+00:00",
    )

    active = objective_agent_state_with_status(
        dormant,
        status=OBJECTIVE_AGENT_STATUS_ACTIVE,
        readiness="running_cycle",
        note="Agent activated for first V5.16.1 state-transition proof.",
        updated_at="2026-06-04T10:11:00+00:00",
    )

    assert dormant.status == OBJECTIVE_AGENT_STATUS_DORMANT
    assert active.status == OBJECTIVE_AGENT_STATUS_ACTIVE
    assert active.readiness == "running_cycle"
    assert active.latest_cycle_note.startswith("Agent activated")
    assert active.last_activation_at == "2026-06-04T10:11:00+00:00"

    # V5.16.1 should not bind/mutate ObjectiveTree nodes yet.
    assert protagonist.metadata == original_metadata

    print("PASS: agent_status_transition_is_copy_update_not_tree_mutation")
    print()


def test_agent_cycle_history_records_artifact_and_leaf_refs() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    state = build_objective_agent_state_for_node(
        node=protagonist,
        agent_id="agent_cycle_history_v5_16_1",
        created_at="2026-06-04T10:20:00+00:00",
    )

    updated = objective_agent_state_with_cycle_record(
        state,
        status_after=OBJECTIVE_AGENT_STATUS_READY,
        stop_reason=OBJECTIVE_AGENT_STOP_REASON_READY,
        cycle_note=(
            "First durable cycle-history proof: protagonist agent produced "
            "a local artifact ref and created a future leaf ref slot."
        ),
        produced_artifact_refs=["agent_artifact_protagonist_sketch_v1"],
        created_leaf_refs=["leaf_task_name_options_v1"],
        started_at="2026-06-04T10:21:00+00:00",
        completed_at="2026-06-04T10:22:00+00:00",
    )

    assert updated.cycle_index == 1
    assert len(updated.cycle_history) == 1
    assert isinstance(updated.cycle_history[0], ObjectiveAgentCycleHistoryEntry)

    entry = updated.cycle_history[0]

    assert entry.cycle_index == 1
    assert entry.status_before == OBJECTIVE_AGENT_STATUS_DORMANT
    assert entry.status_after == OBJECTIVE_AGENT_STATUS_READY
    assert entry.stop_reason == OBJECTIVE_AGENT_STOP_REASON_READY
    assert "agent_artifact_protagonist_sketch_v1" in updated.owned_artifact_refs
    assert updated.latest_agent_artifact_ref == "agent_artifact_protagonist_sketch_v1"
    assert "leaf_task_name_options_v1" in updated.leaf_task_refs

    validation = validate_objective_agent_state(updated)

    assert validation.is_valid is True

    print("PASS: agent_cycle_history_records_artifact_and_leaf_refs")
    print(format_objective_agent_state_compact(updated))
    print()


def test_agent_cycle_history_records_consumed_leaf_result() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    state = build_objective_agent_state_for_node(
        node=protagonist,
        agent_id="agent_consume_leaf_v5_16_1",
        created_at="2026-06-04T10:30:00+00:00",
    )

    with_leaf = objective_agent_state_with_cycle_record(
        state,
        status_after=OBJECTIVE_AGENT_STATUS_BLOCKED,
        stop_reason=OBJECTIVE_AGENT_STOP_REASON_BLOCKED,
        cycle_note="Agent requested a future leaf result and is blocked waiting.",
        created_leaf_refs=["leaf_task_name_options_v1"],
        started_at="2026-06-04T10:31:00+00:00",
        completed_at="2026-06-04T10:32:00+00:00",
    )

    consumed = objective_agent_state_with_cycle_record(
        with_leaf,
        status_after=OBJECTIVE_AGENT_STATUS_READY,
        stop_reason=OBJECTIVE_AGENT_STOP_REASON_READY,
        cycle_note="Agent consumed the future leaf result ref.",
        consumed_leaf_refs=["leaf_task_name_options_v1"],
        produced_artifact_refs=["agent_artifact_protagonist_with_names_v2"],
        started_at="2026-06-04T10:33:00+00:00",
        completed_at="2026-06-04T10:34:00+00:00",
    )

    assert consumed.cycle_index == 2
    assert "leaf_task_name_options_v1" in consumed.leaf_task_refs
    assert "leaf_task_name_options_v1" in consumed.consumed_leaf_task_refs
    assert consumed.latest_agent_artifact_ref == (
        "agent_artifact_protagonist_with_names_v2"
    )

    print("PASS: agent_cycle_history_records_consumed_leaf_result")
    print()


def test_agent_cycle_budget_contract_is_future_ready() -> None:
    budget = ObjectiveAgentCycleBudget(
        max_calls=3,
        max_steps=5,
        max_tokens=12000,
        max_seconds=60,
    )

    payload = budget.to_dict()

    assert payload["max_calls"] == 3
    assert payload["max_steps"] == 5
    assert payload["max_tokens"] == 12000
    assert payload["max_seconds"] == 60
    assert payload["calls_used"] == 0
    assert payload["steps_used"] == 0

    print("PASS: agent_cycle_budget_contract_is_future_ready")
    print()


def test_lightweight_metadata_ref_payload_built_without_attachment() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    original_metadata = dict(protagonist.metadata)

    state = build_objective_agent_state_for_node(
        node=protagonist,
        agent_id="agent_metadata_payload_v5_16_1",
        created_at="2026-06-04T10:40:00+00:00",
    )

    state = objective_agent_state_with_cycle_record(
        state,
        status_after=OBJECTIVE_AGENT_STATUS_READY,
        stop_reason=OBJECTIVE_AGENT_STOP_REASON_READY,
        cycle_note="Metadata payload proof.",
        produced_artifact_refs=["agent_artifact_metadata_payload_v1"],
        created_leaf_refs=["leaf_task_metadata_payload_v1"],
        started_at="2026-06-04T10:41:00+00:00",
        completed_at="2026-06-04T10:42:00+00:00",
    )

    payload = build_objective_agent_metadata_ref_payload(state)

    assert payload["agent_contract_version"] == OBJECTIVE_AGENT_STATE_CONTRACT_VERSION
    assert payload["agent_id"] == "agent_metadata_payload_v5_16_1"
    assert payload["agent_status"] == OBJECTIVE_AGENT_STATUS_READY
    assert payload["agent_role"] == OBJECTIVE_AGENT_ROLE_CHILD
    assert payload["agent_state_ref"] == "agent_metadata_payload_v5_16_1"
    assert payload["latest_agent_artifact_ref"] == "agent_artifact_metadata_payload_v1"
    assert payload["direct_leaf_count"] == 1
    assert payload["cycle_index"] == 1

    # V5.16.1 does not attach this payload yet.
    assert protagonist.metadata == original_metadata

    print("PASS: lightweight_metadata_ref_payload_built_without_attachment")
    print(payload)
    print()


def test_v5_16_1_preserves_architecture_boundaries() -> None:
    import objective_agent

    source = inspect.getsource(objective_agent)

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
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_16_1_preserves_architecture_boundaries")
    print()

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_16_1_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_objective_agent_state_contract_exists()
    test_agent_role_inference_from_depth()
    test_build_dormant_agent_state_for_protagonist_node()
    test_build_parent_agent_state_for_character_system_node()
    test_agent_status_transition_is_copy_update_not_tree_mutation()
    test_agent_cycle_history_records_artifact_and_leaf_refs()
    test_agent_cycle_history_records_consumed_leaf_result()
    test_agent_cycle_budget_contract_is_future_ready()
    test_lightweight_metadata_ref_payload_built_without_attachment()
    test_v5_16_1_preserves_architecture_boundaries()

    print("ALL V5.16.1 OBJECTIVE AGENT STATE CONTRACT TESTS PASSED")