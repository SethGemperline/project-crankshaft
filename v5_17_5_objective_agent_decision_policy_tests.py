from __future__ import annotations

import inspect

from objective_agent_chainmail_context import (
    build_objective_agent_chainmail_context,
)
from objective_agent_decision_policy import (
    OBJECTIVE_AGENT_DECISION_POLICY_VERSION,
    OBJECTIVE_AGENT_POLICY_STATUS_ALLOWED,
    OBJECTIVE_AGENT_POLICY_STATUS_BLOCKED,
    OBJECTIVE_AGENT_POLICY_STATUS_NEEDS_HUMAN,
    OBJECTIVE_AGENT_POLICY_STATUS_WAITING,
    evaluate_objective_agent_decision_policy,
    format_objective_agent_decision_policy_result,
)
from objective_agent_leaf_runtime import (
    build_name_options_leaf_delegation_request,
    delegate_execute_and_consume_leaf_for_agent,
)
from objective_agent_leaf_task import make_objective_agent_leaf_task_registry
from objective_agent_parent_bridge import (
    build_and_attach_child_agent_output_packet_from_registry,
)
from objective_agent_provider_contract import (
    OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
    OBJECTIVE_AGENT_DECISION_BLOCKED,
    OBJECTIVE_AGENT_DECISION_CONSUME_CHILD_PACKETS,
    OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD,
    OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
    OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
    OBJECTIVE_AGENT_DECISION_REVISE_FROM_FEEDBACK,
    OBJECTIVE_AGENT_DECISION_WAIT_FOR_CHILD_PACKETS,
    OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR,
    OBJECTIVE_AGENT_NEXT_ACTION_BLOCK,
    OBJECTIVE_AGENT_NEXT_ACTION_BUILD_PACKET,
    OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF,
    OBJECTIVE_AGENT_NEXT_ACTION_REVISE,
    OBJECTIVE_AGENT_NEXT_ACTION_RUN_PARENT,
    OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
    OBJECTIVE_AGENT_NEXT_ACTION_WAIT,
    ObjectiveAgentHumanQuestion,
    ObjectiveAgentLeafRequestDraft,
    ObjectiveAgentSelfCheck,
    build_objective_agent_structured_result,
)
from objective_agent_registry import make_objective_agent_registry
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.17.5
# OBJECTIVEAGENT DECISION POLICY TESTS
# ============================================================
#
# Purpose:
# - Prove provider decisions are advisory until policy-gated.
# - Prove artifact, leaf, human question, wait, consume-child, packetize,
#   revise, and blocked decisions are evaluated.
# - Prove policy does not execute actions.
#
# Boundary:
# - Decision policy/evaluation only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution in this module.
# - No packet creation.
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


def prepare_context_for_node(tree, node_label: str):
    node = find_node_by_label(tree, node_label)
    registry = make_objective_agent_registry()

    registry, context_result = build_objective_agent_chainmail_context(
        tree=tree,
        registry=registry,
        objective_node_id=node.objective_node_id,
        created_at="2026-06-05T03:00:00+00:00",
        bound_at="2026-06-05T03:01:00+00:00",
    )

    assert context_result.built is True
    assert context_result.context is not None

    return registry, node, context_result.context


def prepare_character_system_context_with_ready_child_packets():
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    for label, marker in [
        ("Protagonist", "10"),
        ("Antagonist / Opposition", "11"),
        ("Supporting Cast", "12"),
    ]:
        node = find_node_by_label(tree, label)
        leaf_registry = make_objective_agent_leaf_task_registry()

        request = build_name_options_leaf_delegation_request(
            objective_node_id=node.objective_node_id,
            requested_by=f"v5_17_5_{marker}",
        )

        registry, leaf_registry, delegation_result = (
            delegate_execute_and_consume_leaf_for_agent(
                tree=tree,
                agent_registry=registry,
                leaf_registry=leaf_registry,
                request=request,
                created_at=f"2026-06-05T03:{marker}:00+00:00",
                executed_at=f"2026-06-05T03:{marker}:10+00:00",
                consumed_at=f"2026-06-05T03:{marker}:20+00:00",
            )
        )

        assert delegation_result.delegated is True

        packet, attach = build_and_attach_child_agent_output_packet_from_registry(
            tree=tree,
            registry=registry,
            child_node_id=node.objective_node_id,
            created_at=f"2026-06-05T03:{marker}:30+00:00",
            attached_at=f"2026-06-05T03:{marker}:40+00:00",
        )

        assert packet.built is True
        assert attach.attached is True

    registry, context_result = build_objective_agent_chainmail_context(
        tree=tree,
        registry=registry,
        objective_node_id=character_system.objective_node_id,
        created_at="2026-06-05T03:30:00+00:00",
        bound_at="2026-06-05T03:31:00+00:00",
    )

    assert context_result.built is True
    assert context_result.context is not None

    return registry, character_system, context_result.context


def test_decision_policy_contract_exists() -> None:
    import objective_agent_decision_policy

    source = inspect.getsource(objective_agent_decision_policy)

    assert (
        OBJECTIVE_AGENT_DECISION_POLICY_VERSION
        == "v5_17_5_objective_agent_decision_policy_gate"
    )
    assert "class ObjectiveAgentDecisionPolicyResult" in source
    assert "def evaluate_objective_agent_decision_policy" in source
    assert "def format_objective_agent_decision_policy_result" in source

    print("PASS: decision_policy_contract_exists")
    print()


def test_policy_allows_valid_local_artifact() -> None:
    tree = build_default_novel_objective_tree_static()
    registry, protagonist, context = prepare_context_for_node(tree, "Protagonist")

    result = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        artifact_title="Protagonist artifact",
        artifact_summary="A valid protagonist summary.",
        artifact_text="A valid protagonist artifact body.",
        confidence=0.82,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=True,
            confidence=0.82,
            drift_risk="low",
            sibling_conflict_risk="low",
        ),
    )

    policy = evaluate_objective_agent_decision_policy(
        structured_result=result,
        context=context,
    )

    assert policy.evaluated is True
    assert policy.allowed is True
    assert policy.policy_status == OBJECTIVE_AGENT_POLICY_STATUS_ALLOWED
    assert policy.approved_next_action == OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE
    assert policy.artifact_allowed is True

    print("PASS: policy_allows_valid_local_artifact")
    print(format_objective_agent_decision_policy_result(policy))
    print()


def test_policy_allows_valid_leaf_request_but_does_not_execute_leaf() -> None:
    tree = build_default_novel_objective_tree_static()
    registry, protagonist, context = prepare_context_for_node(tree, "Protagonist")

    leaf_request = ObjectiveAgentLeafRequestDraft(
        label="Draft protagonist pressure options",
        instruction="Create three pressure options for the protagonist.",
        expected_artifact_type="Pressure Options",
        reason="Focused support work is needed.",
    )

    result = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
        leaf_requests=[leaf_request],
        confidence=0.74,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=False,
            confidence=0.74,
            drift_risk="low",
            sibling_conflict_risk="unknown",
        ),
    )

    policy = evaluate_objective_agent_decision_policy(
        structured_result=result,
        context=context,
    )

    assert policy.allowed is True
    assert policy.leaf_request_allowed is True
    assert policy.approved_next_action == OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF
    assert policy.leaf_request_count == 1
    assert "valid_direct_agent_owned_leaf_request_present" in policy.policy_notes

    print("PASS: policy_allows_valid_leaf_request_but_does_not_execute_leaf")
    print()


def test_policy_blocks_invalid_leaf_request() -> None:
    tree = build_default_novel_objective_tree_static()
    registry, protagonist, context = prepare_context_for_node(tree, "Protagonist")

    leaf_request = ObjectiveAgentLeafRequestDraft(
        label="",
        instruction="",
        expected_artifact_type="",
    )

    result = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
        leaf_requests=[leaf_request],
        confidence=0.5,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=False,
        ),
    )

    policy = evaluate_objective_agent_decision_policy(
        structured_result=result,
        context=context,
    )

    assert policy.allowed is False
    assert policy.policy_status == OBJECTIVE_AGENT_POLICY_STATUS_BLOCKED
    assert policy.approved_next_action == OBJECTIVE_AGENT_NEXT_ACTION_BLOCK
    assert any("missing_leaf_label" in flag for flag in policy.blocking_flags)
    assert any("missing_leaf_instruction" in flag for flag in policy.blocking_flags)

    print("PASS: policy_blocks_invalid_leaf_request")
    print()


def test_policy_allows_human_question_as_needs_human() -> None:
    tree = build_default_novel_objective_tree_static()
    registry, protagonist, context = prepare_context_for_node(tree, "Protagonist")

    question = ObjectiveAgentHumanQuestion(
        question="Should the protagonist arc be tragic or redemptive?",
        reason="Tone affects downstream character choices.",
        target_node_label="Protagonist",
    )

    result = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
        questions_for_human=[question],
        confidence=0.6,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=False,
        ),
    )

    policy = evaluate_objective_agent_decision_policy(
        structured_result=result,
        context=context,
    )

    assert policy.allowed is True
    assert policy.policy_status == OBJECTIVE_AGENT_POLICY_STATUS_NEEDS_HUMAN
    assert policy.human_question_allowed is True
    assert policy.approved_next_action == OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR
    assert policy.human_question_count == 1

    print("PASS: policy_allows_human_question_as_needs_human")
    print()


def test_policy_allows_wait_when_child_packets_missing() -> None:
    tree = build_default_novel_objective_tree_static()
    registry, character_system, context = prepare_context_for_node(
        tree,
        "Character System",
    )

    assert context.immediate_child_packet_missing_count > 0

    result = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_WAIT_FOR_CHILD_PACKETS,
        confidence=0.8,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_WAIT,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=False,
        ),
    )

    policy = evaluate_objective_agent_decision_policy(
        structured_result=result,
        context=context,
    )

    assert policy.allowed is True
    assert policy.policy_status == OBJECTIVE_AGENT_POLICY_STATUS_WAITING
    assert policy.wait_allowed is True
    assert policy.approved_next_action == OBJECTIVE_AGENT_NEXT_ACTION_WAIT

    print("PASS: policy_allows_wait_when_child_packets_missing")
    print()


def test_policy_allows_consume_child_packets_when_ready() -> None:
    registry, character_system, context = prepare_character_system_context_with_ready_child_packets()

    assert context.immediate_child_packet_ready_count == 3
    assert context.immediate_child_packet_missing_count == 0

    result = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_CONSUME_CHILD_PACKETS,
        confidence=0.86,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_RUN_PARENT,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=True,
        ),
    )

    policy = evaluate_objective_agent_decision_policy(
        structured_result=result,
        context=context,
    )

    assert policy.allowed is True
    assert policy.consume_child_packets_allowed is True
    assert policy.approved_next_action == OBJECTIVE_AGENT_NEXT_ACTION_RUN_PARENT
    assert "all_immediate_child_packets_ready" in policy.policy_notes

    print("PASS: policy_allows_consume_child_packets_when_ready")
    print()


def test_policy_blocks_consume_child_packets_when_missing() -> None:
    tree = build_default_novel_objective_tree_static()
    registry, character_system, context = prepare_context_for_node(
        tree,
        "Character System",
    )

    result = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_CONSUME_CHILD_PACKETS,
        confidence=0.86,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_RUN_PARENT,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=False,
        ),
    )

    policy = evaluate_objective_agent_decision_policy(
        structured_result=result,
        context=context,
    )

    assert policy.allowed is False
    assert policy.policy_status == OBJECTIVE_AGENT_POLICY_STATUS_BLOCKED
    assert "consume_child_packets_blocked_missing_child_packets" in policy.blocking_flags

    print("PASS: policy_blocks_consume_child_packets_when_missing")
    print()


def test_policy_allows_packetize_with_packet_ready_summary() -> None:
    tree = build_default_novel_objective_tree_static()
    registry, protagonist, context = prepare_context_for_node(tree, "Protagonist")

    result = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD,
        packet_ready_summary="Protagonist is ready to report upward.",
        confidence=0.8,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_BUILD_PACKET,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=True,
        ),
    )

    policy = evaluate_objective_agent_decision_policy(
        structured_result=result,
        context=context,
    )

    assert policy.allowed is True
    assert policy.packetize_allowed is True
    assert policy.approved_next_action == OBJECTIVE_AGENT_NEXT_ACTION_BUILD_PACKET

    print("PASS: policy_allows_packetize_with_packet_ready_summary")
    print()


def test_policy_allows_revision_with_payload() -> None:
    tree = build_default_novel_objective_tree_static()
    registry, protagonist, context = prepare_context_for_node(tree, "Protagonist")

    result = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_REVISE_FROM_FEEDBACK,
        artifact_summary="Revised protagonist direction.",
        artifact_text="Revised protagonist content.",
        confidence=0.77,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_REVISE,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=True,
        ),
    )

    policy = evaluate_objective_agent_decision_policy(
        structured_result=result,
        context=context,
    )

    assert policy.allowed is True
    assert policy.revise_allowed is True
    assert policy.approved_next_action == OBJECTIVE_AGENT_NEXT_ACTION_REVISE

    print("PASS: policy_allows_revision_with_payload")
    print()


def test_policy_blocks_provider_blocked_decision() -> None:
    tree = build_default_novel_objective_tree_static()
    registry, protagonist, context = prepare_context_for_node(tree, "Protagonist")

    result = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_BLOCKED,
        blockers=["Provider says assignment is underspecified."],
        confidence=0.2,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_BLOCK,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=False,
            respects_parent_objective=True,
            sufficient_for_next_step=False,
        ),
    )

    policy = evaluate_objective_agent_decision_policy(
        structured_result=result,
        context=context,
    )

    assert policy.allowed is False
    assert policy.policy_status == OBJECTIVE_AGENT_POLICY_STATUS_BLOCKED
    assert "Provider says assignment is underspecified." in policy.blocking_flags

    print("PASS: policy_blocks_provider_blocked_decision")
    print(format_objective_agent_decision_policy_result(policy))
    print()


def test_policy_blocks_decision_not_allowed_by_context() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    registry = make_objective_agent_registry()

    registry, context_result = build_objective_agent_chainmail_context(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        ],
        created_at="2026-06-05T03:40:00+00:00",
        bound_at="2026-06-05T03:41:00+00:00",
    )

    assert context_result.built is True
    assert context_result.context is not None

    result = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
        leaf_requests=[
            ObjectiveAgentLeafRequestDraft(
                label="Not allowed leaf",
                instruction="This should be blocked by context.",
                expected_artifact_type="Blocked",
            )
        ],
        confidence=0.7,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=False,
        ),
    )

    policy = evaluate_objective_agent_decision_policy(
        structured_result=result,
        context=context_result.context,
    )

    assert policy.allowed is False
    assert "decision_not_allowed_by_chainmail_context" in policy.blocking_flags

    print("PASS: policy_blocks_decision_not_allowed_by_context")
    print()


def test_v5_17_5_preserves_architecture_boundaries() -> None:
    import objective_agent_decision_policy

    source = inspect.getsource(objective_agent_decision_policy)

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

    print("PASS: v5_17_5_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_decision_policy_contract_exists()
    test_policy_allows_valid_local_artifact()
    test_policy_allows_valid_leaf_request_but_does_not_execute_leaf()
    test_policy_blocks_invalid_leaf_request()
    test_policy_allows_human_question_as_needs_human()
    test_policy_allows_wait_when_child_packets_missing()
    test_policy_allows_consume_child_packets_when_ready()
    test_policy_blocks_consume_child_packets_when_missing()
    test_policy_allows_packetize_with_packet_ready_summary()
    test_policy_allows_revision_with_payload()
    test_policy_blocks_provider_blocked_decision()
    test_policy_blocks_decision_not_allowed_by_context()
    test_v5_17_5_preserves_architecture_boundaries()

    print("ALL V5.17.5 OBJECTIVEAGENT DECISION POLICY TESTS PASSED")