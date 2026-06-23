from __future__ import annotations

import inspect

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY, OBJECTIVE_AGENT_STATUS_BLOCKED
from objective_agent_parent_bridge import (
    latest_child_agent_output_packet_from_node,
)
from objective_agent_policy_checked_cycle import (
    OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_BLOCKED,
    OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_TRUSTED,
)
from objective_agent_policy_packet_bridge import (
    OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION,
    OBJECTIVE_AGENT_POLICY_PACKET_STATUS_ATTACHED,
    format_policy_checked_child_packet_bridge_result,
    run_policy_checked_child_packet_bridge,
)
from objective_agent_provider_contract import (
    OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
    OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
    OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF,
    OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
    ObjectiveAgentLeafRequestDraft,
    ObjectiveAgentSelfCheck,
    build_objective_agent_structured_result,
    build_provider_response_from_structured_result,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.17.9
# POLICY-CHECKED CHILD PACKET BRIDGE TESTS
# ============================================================
#
# Purpose:
# - Prove a trusted policy-checked ObjectiveAgent behavior result can become
#   a parent-readable child-agent output packet.
# - Prove blocked/untrusted policy results do not attach packets.
# - Prove provider-backed summaries are carried into child packet metadata.
#
# Boundary:
# - Child packet bridge only.
# - Default provider path remains deterministic/local.
# - No live provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No parent agent execution.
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


def test_policy_packet_bridge_contract_exists() -> None:
    import objective_agent_policy_packet_bridge

    source = inspect.getsource(objective_agent_policy_packet_bridge)

    assert (
        OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION
        == "v5_17_9_policy_checked_child_packet_bridge"
    )
    assert "class ObjectiveAgentPolicyChildPacketBridgeResult" in source
    assert "def enrich_state_for_policy_checked_child_packet" in source
    assert "def run_policy_checked_child_packet_bridge" in source
    assert "def format_policy_checked_child_packet_bridge_result" in source

    print("PASS: policy_packet_bridge_contract_exists")
    print()


def test_trusted_policy_checked_behavior_attaches_child_packet() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    registry, result = run_policy_checked_child_packet_bridge(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        ],
        request_id="v5_17_9_trusted_child_packet",
        started_at="2026-06-05T05:20:00+00:00",
        completed_at="2026-06-05T05:21:00+00:00",
    )

    assert result.bridged is True
    assert result.version == OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION
    assert result.policy_cycle_ran is True
    assert result.policy_checked_trusted is True
    assert result.trusted_status == OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_TRUSTED
    assert result.decision_type == OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT
    assert result.approved_next_action == OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE
    assert result.packet_built is True
    assert result.packet_attached is True
    assert result.packet_id
    assert result.parent_ready_summary
    assert result.packet_artifact_ref
    assert result.node_metadata_refreshed is True

    packet = latest_child_agent_output_packet_from_node(protagonist)

    assert packet is not None
    assert packet.packet_id == result.packet_id
    assert packet.parent_ready_summary == result.parent_ready_summary
    assert packet.latest_agent_artifact_ref == result.packet_artifact_ref

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.metadata["policy_packet_bridge_version"] == (
        OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION
    )
    assert state.metadata["policy_packet_status"] == (
        OBJECTIVE_AGENT_POLICY_PACKET_STATUS_ATTACHED
    )
    assert state.metadata["policy_packet_id"] == result.packet_id
    assert state.metadata["policy_packet_attached"] is True
    assert state.metadata["policy_packet_parent_ready_summary"] == (
        result.parent_ready_summary
    )
    assert state.metadata["does_not_run_parent_agent"] is True
    assert state.metadata["does_not_create_runtime_task"] is True
    assert state.metadata["does_not_mutate_runtime_topology"] is True

    node_payload = protagonist.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["policy_packet_bridge_version"] == (
        OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION
    )
    assert node_payload["policy_packet_status"] == (
        OBJECTIVE_AGENT_POLICY_PACKET_STATUS_ATTACHED
    )
    assert node_payload["policy_packet_id"] == result.packet_id

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: trusted_policy_checked_behavior_attaches_child_packet")
    print(format_policy_checked_child_packet_bridge_result(result))
    print()


def test_packet_bridge_can_use_packetize_decision_summary() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    registry, result = run_policy_checked_child_packet_bridge(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        request_note="Please packetize upward.",
        request_id="v5_17_9_packetize_child_packet",
        started_at="2026-06-05T05:22:00+00:00",
        completed_at="2026-06-05T05:23:00+00:00",
    )

    assert result.bridged is True
    assert result.parent_ready_summary
    assert result.parent_ready_summary.strip()

    packet = latest_child_agent_output_packet_from_node(protagonist)

    assert packet is not None
    assert packet.parent_ready_summary == result.parent_ready_summary
    assert result.child_packet is not None
    assert result.child_packet.parent_ready_summary == result.parent_ready_summary

    print("PASS: packet_bridge_can_use_packetize_decision_summary")
    print()


def test_packet_bridge_blocks_untrusted_policy_cycle() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    def weak_adapter(request):
        structured = build_objective_agent_structured_result(
            decision_type=OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
            artifact_title="Weak provider artifact",
            artifact_summary="Weak but structurally valid summary.",
            artifact_text="Weak but structurally valid artifact body.",
            confidence=0.2,
            next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
            self_check=ObjectiveAgentSelfCheck(
                matches_assignment=True,
                respects_parent_objective=True,
                sufficient_for_next_step=False,
                confidence=0.2,
                drift_risk="medium",
                sibling_conflict_risk="unknown",
            ),
        )

        return build_provider_response_from_structured_result(
            request_id=request.request_id,
            provider_profile=request.provider_profile,
            structured_result=structured,
            raw_text="weak packet bridge adapter",
        )

    registry, result = run_policy_checked_child_packet_bridge(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        ],
        adapter=weak_adapter,
        request_id="v5_17_9_weak_packet_bridge",
        started_at="2026-06-05T05:24:00+00:00",
        completed_at="2026-06-05T05:25:00+00:00",
    )

    assert result.bridged is False
    assert result.policy_cycle_ran is False
    assert result.trusted_status == OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_BLOCKED
    assert result.blocking_flags
    assert (
        "policy_checked_cycle_not_trusted" in result.blocking_flags
        or "self_check_confidence_below_minimum" in result.blocking_flags
        or "self_check_not_sufficient_for_next_step" in result.blocking_flags
    )

    packet = latest_child_agent_output_packet_from_node(protagonist)

    assert packet is None

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_BLOCKED

    print("PASS: packet_bridge_blocks_untrusted_policy_cycle")
    print()


def test_packet_bridge_blocks_policy_disallowed_decision() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    def disallowed_leaf_adapter(request):
        structured = build_objective_agent_structured_result(
            decision_type=OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
            leaf_requests=[
                ObjectiveAgentLeafRequestDraft(
                    label="Disallowed leaf",
                    instruction="Should not be packetized.",
                    expected_artifact_type="Blocked",
                )
            ],
            confidence=0.8,
            next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF,
            self_check=ObjectiveAgentSelfCheck(
                matches_assignment=True,
                respects_parent_objective=True,
                sufficient_for_next_step=False,
                confidence=0.8,
                drift_risk="low",
                sibling_conflict_risk="low",
            ),
        )

        return build_provider_response_from_structured_result(
            request_id=request.request_id,
            provider_profile=request.provider_profile,
            structured_result=structured,
            raw_text="disallowed leaf adapter",
        )

    registry, result = run_policy_checked_child_packet_bridge(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        ],
        adapter=disallowed_leaf_adapter,
        request_id="v5_17_9_disallowed_leaf_packet",
        started_at="2026-06-05T05:26:00+00:00",
        completed_at="2026-06-05T05:27:00+00:00",
    )

    assert result.bridged is False
    assert result.blocking_flags
    assert (
        "policy_checked_cycle_not_trusted" in result.blocking_flags
        or "decision_not_allowed_by_chainmail_context" in result.blocking_flags
    )

    packet = latest_child_agent_output_packet_from_node(protagonist)

    assert packet is None

    print("PASS: packet_bridge_blocks_policy_disallowed_decision")
    print()


def test_packet_bridge_blocks_missing_node() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, result = run_policy_checked_child_packet_bridge(
        tree=tree,
        registry=registry,
        objective_node_id="missing_node",
    )

    assert result.bridged is False
    assert "objective_node_missing" in result.blocking_flags
    assert registry.states_by_node_id == {}

    print("PASS: packet_bridge_blocks_missing_node")
    print()


def test_v5_17_9_preserves_architecture_boundaries() -> None:
    import objective_agent_policy_packet_bridge

    source = inspect.getsource(objective_agent_policy_packet_bridge)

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
        "requests.",
        "urllib",
        "httpx",
        "aiohttp",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_17_9_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_policy_packet_bridge_contract_exists()
    test_trusted_policy_checked_behavior_attaches_child_packet()
    test_packet_bridge_can_use_packetize_decision_summary()
    test_packet_bridge_blocks_untrusted_policy_cycle()
    test_packet_bridge_blocks_policy_disallowed_decision()
    test_packet_bridge_blocks_missing_node()
    test_v5_17_9_preserves_architecture_boundaries()

    print("ALL V5.17.9 POLICY-CHECKED CHILD PACKET BRIDGE TESTS PASSED")