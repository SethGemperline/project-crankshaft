from __future__ import annotations

import inspect

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_READY,
)
from objective_agent_behavior_cycle import (
    OBJECTIVE_AGENT_BEHAVIOR_CYCLE_VERSION,
    apply_structured_provider_result_to_agent_state,
    format_objective_agent_behavior_cycle_result,
    run_objective_agent_behavior_cycle,
)
from objective_agent_provider_contract import (
    OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
    OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD,
    OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
    OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
    OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR,
    OBJECTIVE_AGENT_NEXT_ACTION_BUILD_PACKET,
    OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF,
    OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
    ObjectiveAgentSelfCheck,
    build_objective_agent_structured_result,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.17.4
# OBJECTIVEAGENT BEHAVIOR CYCLE TESTS
# ============================================================
#
# Purpose:
# - Prove provider structured results can be applied to ObjectiveAgent state.
# - Prove one behavior cycle builds chainmail context, executes provider harness,
#   applies structured result, and refreshes node metadata.
# - Prove artifact, leaf request, question, and packetize decisions are saved.
#
# Boundary:
# - Provider result application only.
# - Default adapter remains deterministic/local.
# - No live Ollama/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No parent/root synthesis generation.
# - No autonomous traversal.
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


def test_behavior_cycle_contract_exists() -> None:
    import objective_agent_behavior_cycle

    source = inspect.getsource(objective_agent_behavior_cycle)

    assert (
        OBJECTIVE_AGENT_BEHAVIOR_CYCLE_VERSION
        == "v5_17_4_objective_agent_behavior_cycle_result_application"
    )
    assert "class ObjectiveAgentBehaviorCycleResult" in source
    assert "def apply_structured_provider_result_to_agent_state" in source
    assert "def run_objective_agent_behavior_cycle" in source
    assert "def format_objective_agent_behavior_cycle_result" in source

    print("PASS: behavior_cycle_contract_exists")
    print()


def test_apply_local_artifact_result_to_agent_state() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    
    registry = make_objective_agent_registry()

    registry, result = run_objective_agent_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        ],
        request_id="v5_17_4_artifact_cycle",
        started_at="2026-06-05T02:40:00+00:00",
        completed_at="2026-06-05T02:41:00+00:00",
    )

    assert result.ran is True
    assert result.decision_type == OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT
    assert result.next_recommended_action == OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE
    assert result.status_after == OBJECTIVE_AGENT_STATUS_READY
    assert result.cycle_index == 1
    assert result.artifact_ref.startswith("behavior_agent_artifact_")
    assert result.artifact_summary
    assert result.context_built is True
    assert result.provider_request_built is True
    assert result.provider_executed is True
    assert result.structured_result_applied is True
    assert result.node_metadata_refreshed is True

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_READY
    assert state.cycle_index == 1
    assert state.latest_agent_artifact_ref == result.artifact_ref
    assert result.artifact_ref in state.owned_artifact_refs
    assert state.metadata["behavior_cycle_version"] == (
        OBJECTIVE_AGENT_BEHAVIOR_CYCLE_VERSION
    )
    assert state.metadata["provider_decision_type"] == (
        OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT
    )
    assert state.metadata["provider_artifact_ref"] == result.artifact_ref
    assert state.metadata["does_not_create_runtime_task"] is True
    assert state.metadata["does_not_mutate_runtime_topology"] is True

    node_payload = protagonist.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["agent_status"] == OBJECTIVE_AGENT_STATUS_READY
    assert node_payload["cycle_index"] == 1
    assert node_payload["latest_agent_artifact_ref"] == result.artifact_ref
    assert node_payload["behavior_cycle_version"] == OBJECTIVE_AGENT_BEHAVIOR_CYCLE_VERSION
    assert node_payload["provider_decision_type"] == (
        OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT
    )

    print("PASS: apply_local_artifact_result_to_agent_state")
    print(format_objective_agent_behavior_cycle_result(result))
    print()


def test_behavior_cycle_saves_leaf_request_draft_without_executing_leaf() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    registry, result = run_objective_agent_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
        ],
        request_id="v5_17_4_leaf_request_cycle",
        request_note="Please test leaf behavior.",
        started_at="2026-06-05T02:42:00+00:00",
        completed_at="2026-06-05T02:43:00+00:00",
    )

    assert result.ran is True
    assert result.decision_type == OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK
    assert result.next_recommended_action == OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF
    assert result.leaf_request_count == 1
    assert result.artifact_ref.startswith("behavior_agent_artifact_")

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.metadata["provider_leaf_request_count"] == 1
    assert len(state.metadata["provider_leaf_request_drafts"]) == 1
    assert len(state.leaf_task_refs) == 1
    assert state.consumed_leaf_task_refs == []

    # Important: V5.17.4 records the draft; it does not execute/create real leaf task records.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: behavior_cycle_saves_leaf_request_draft_without_executing_leaf")
    print()


def test_behavior_cycle_saves_human_question_without_answering_it() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    registry, result = run_objective_agent_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
        ],
        request_id="v5_17_4_human_question_cycle",
        request_note="Please ask human question behavior.",
        started_at="2026-06-05T02:44:00+00:00",
        completed_at="2026-06-05T02:45:00+00:00",
    )

    assert result.ran is True
    assert result.decision_type == OBJECTIVE_AGENT_DECISION_ASK_HUMAN
    assert result.next_recommended_action == OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR
    assert result.human_question_count == 1

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.metadata["provider_human_question_count"] == 1
    assert len(state.metadata["provider_human_questions"]) == 1
    assert state.metadata["provider_human_questions"][0]["question"]

    print("PASS: behavior_cycle_saves_human_question_without_answering_it")
    print()


def test_behavior_cycle_saves_packetize_result() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    registry, result = run_objective_agent_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD,
        ],
        request_id="v5_17_4_packetize_cycle",
        request_note="Please packetize upward.",
        started_at="2026-06-05T02:46:00+00:00",
        completed_at="2026-06-05T02:47:00+00:00",
    )

    assert result.ran is True
    assert result.decision_type == OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD
    assert result.next_recommended_action == OBJECTIVE_AGENT_NEXT_ACTION_BUILD_PACKET
    assert result.packet_ready_summary

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.metadata["provider_packet_ready_summary"] == (
        result.packet_ready_summary
    )
    assert state.local_state_summary == result.packet_ready_summary

    print("PASS: behavior_cycle_saves_packetize_result")
    print()


def test_apply_structured_result_blocks_invalid_result() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    registry, initial = run_objective_agent_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        ],
        request_id="v5_17_4_setup_cycle",
    )

    assert initial.ran is True

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None

    invalid = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        artifact_summary="",
        artifact_text="",
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=False,
            confidence=0.3,
            drift_risk="medium",
            sibling_conflict_risk="unknown",
        ),
    )

    updated_state = apply_structured_provider_result_to_agent_state(
        agent_state=state,
        structured_result=invalid,
        objective_node_label="Protagonist",
        objective_node_id=protagonist.objective_node_id,
        started_at="2026-06-05T02:48:00+00:00",
        completed_at="2026-06-05T02:49:00+00:00",
    )

    assert updated_state.status == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert "produce_artifact_missing_summary" in updated_state.blocking_flags
    assert "produce_artifact_missing_text" in updated_state.blocking_flags

    print("PASS: apply_structured_result_blocks_invalid_result")
    print()


def test_behavior_cycle_blocks_missing_node() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, result = run_objective_agent_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id="missing_node",
    )

    assert result.ran is False
    assert "objective_node_missing" in result.blocking_flags
    assert registry.states_by_node_id == {}

    print("PASS: behavior_cycle_blocks_missing_node")
    print()


def test_behavior_cycle_blocks_provider_adapter_failure() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    def bad_adapter(_request):
        raise RuntimeError("simulated behavior cycle adapter failure")

    registry, result = run_objective_agent_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        ],
        adapter=bad_adapter,
        request_id="v5_17_4_bad_adapter",
        started_at="2026-06-05T02:50:00+00:00",
        completed_at="2026-06-05T02:51:00+00:00",
    )

    assert result.ran is False
    assert result.status_after == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert "provider_adapter_exception" in result.blocking_flags

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert state.metadata["provider_execution_failed"] is True

    print("PASS: behavior_cycle_blocks_provider_adapter_failure")
    print()


def test_v5_17_4_preserves_architecture_boundaries() -> None:
    import objective_agent_behavior_cycle

    source = inspect.getsource(objective_agent_behavior_cycle)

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
        "requests.",
        "urllib",
        "httpx",
        "aiohttp",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_17_4_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_behavior_cycle_contract_exists()
    test_apply_local_artifact_result_to_agent_state()
    test_behavior_cycle_saves_leaf_request_draft_without_executing_leaf()
    test_behavior_cycle_saves_human_question_without_answering_it()
    test_behavior_cycle_saves_packetize_result()
    test_apply_structured_result_blocks_invalid_result()
    test_behavior_cycle_blocks_missing_node()
    test_behavior_cycle_blocks_provider_adapter_failure()
    test_v5_17_4_preserves_architecture_boundaries()

    print("ALL V5.17.4 OBJECTIVEAGENT BEHAVIOR CYCLE TESTS PASSED")