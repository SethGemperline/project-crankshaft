from __future__ import annotations

import inspect

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_READY,
)
from objective_agent_policy_checked_cycle import (
    OBJECTIVE_AGENT_POLICY_CHECKED_CYCLE_VERSION,
    OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_BLOCKED,
    OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_TRUSTED,
    apply_policy_checked_result_to_agent_state,
    format_objective_agent_policy_checked_cycle_result,
    run_objective_agent_policy_checked_behavior_cycle,
)
from objective_agent_provider_contract import (
    OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
    OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
    OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
    OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR,
    OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF,
    OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
    ObjectiveAgentHumanQuestion,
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
# PROJECT CRANKSHAFT V5.17.8
# OBJECTIVEAGENT POLICY-CHECKED BEHAVIOR CYCLE TESTS
# ============================================================
#
# Purpose:
# - Prove provider output is not trusted until self-check and policy pass.
# - Prove trusted behavior results are marked on ObjectiveAgent state.
# - Prove blocked self-check or blocked policy marks the state blocked.
#
# Boundary:
# - Backend behavior validation wrapper only.
# - Default provider path remains deterministic/local.
# - No live provider calls.
# - No UI changes.
# - No runtime-task creation.
# - No topology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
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


def child_ids_snapshot(tree) -> dict[str, list[str]]:
    return {
        node_id: list(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }


def test_policy_checked_cycle_contract_exists() -> None:
    import objective_agent_policy_checked_cycle

    source = inspect.getsource(objective_agent_policy_checked_cycle)

    assert (
        OBJECTIVE_AGENT_POLICY_CHECKED_CYCLE_VERSION
        == "v5_17_8_objective_agent_policy_checked_behavior_cycle"
    )
    assert "class ObjectiveAgentPolicyCheckedCycleResult" in source
    assert "def apply_policy_checked_result_to_agent_state" in source
    assert "def run_objective_agent_policy_checked_behavior_cycle" in source
    assert "def format_objective_agent_policy_checked_cycle_result" in source

    print("PASS: policy_checked_cycle_contract_exists")
    print()


def test_policy_checked_cycle_trusts_valid_artifact_behavior() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    registry, result = run_objective_agent_policy_checked_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        ],
        request_id="v5_17_8_trusted_artifact",
        started_at="2026-06-05T05:00:00+00:00",
        completed_at="2026-06-05T05:01:00+00:00",
    )

    assert result.ran is True
    assert result.behavior_cycle_ran is True
    assert result.self_check_passed is True
    assert result.policy_allowed is True
    assert result.trusted_status == OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_TRUSTED
    assert result.status_after == OBJECTIVE_AGENT_STATUS_READY
    assert result.approved_next_action == OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE
    assert result.node_metadata_refreshed is True

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_READY
    assert state.metadata["policy_checked_cycle_version"] == (
        OBJECTIVE_AGENT_POLICY_CHECKED_CYCLE_VERSION
    )
    assert state.metadata["policy_checked_trusted"] is True
    assert state.metadata["policy_checked_status"] == (
        OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_TRUSTED
    )
    assert state.metadata["provider_output_is_advisory_until_policy_checked"] is True
    assert state.metadata["does_not_execute_leaf_task"] is True
    assert state.metadata["does_not_build_packet"] is True

    node_payload = protagonist.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["policy_checked_cycle_version"] == (
        OBJECTIVE_AGENT_POLICY_CHECKED_CYCLE_VERSION
    )
    assert node_payload["policy_checked_trusted"] is True
    assert node_payload["policy_approved_next_action"] == (
        OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE
    )

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: policy_checked_cycle_trusts_valid_artifact_behavior")
    print(format_objective_agent_policy_checked_cycle_result(result))
    print()


def test_policy_checked_cycle_allows_leaf_request_but_does_not_create_leaf() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    registry, result = run_objective_agent_policy_checked_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
        ],
        request_id="v5_17_8_leaf_request_policy_checked",
        request_note="Please test leaf behavior.",
        started_at="2026-06-05T05:02:00+00:00",
        completed_at="2026-06-05T05:03:00+00:00",
    )

    assert result.ran is True
    assert result.decision_type == OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK
    assert result.approved_next_action == OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF
    assert result.trusted_status == OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_TRUSTED

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.metadata["policy_checked_trusted"] is True
    assert state.metadata["policy_approved_next_action"] == (
        OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF
    )
    assert state.metadata["does_not_execute_leaf_task"] is True

    # Policy-checked cycle approves the leaf action but does not create leaf records.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: policy_checked_cycle_allows_leaf_request_but_does_not_create_leaf")
    print()


def test_policy_checked_cycle_allows_human_question_without_answering() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    registry, result = run_objective_agent_policy_checked_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
        ],
        request_id="v5_17_8_question_policy_checked",
        request_note="Please ask human question behavior.",
        started_at="2026-06-05T05:04:00+00:00",
        completed_at="2026-06-05T05:05:00+00:00",
    )

    assert result.ran is True
    assert result.decision_type == OBJECTIVE_AGENT_DECISION_ASK_HUMAN
    assert result.approved_next_action == OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR
    assert result.trusted_status == OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_TRUSTED

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.metadata["policy_checked_trusted"] is True
    assert state.metadata["policy_allowed"] is True
    assert state.metadata["policy_approved_next_action"] == (
        OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR
    )

    print("PASS: policy_checked_cycle_allows_human_question_without_answering")
    print()


def test_policy_checked_cycle_blocks_weak_self_check() -> None:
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
            raw_text="weak self-check adapter",
        )

    registry, result = run_objective_agent_policy_checked_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        ],
        adapter=weak_adapter,
        request_id="v5_17_8_weak_self_check",
        started_at="2026-06-05T05:06:00+00:00",
        completed_at="2026-06-05T05:07:00+00:00",
    )

    assert result.ran is False
    assert result.behavior_cycle_ran is True
    assert result.self_check_passed is False
    assert result.policy_allowed is True
    assert result.trusted_status == OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_BLOCKED
    assert "self_check_confidence_below_minimum" in result.blocking_flags
    assert "self_check_not_sufficient_for_next_step" in result.blocking_flags

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert state.metadata["policy_checked_trusted"] is False
    assert state.metadata["policy_checked_status"] == (
        OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_BLOCKED
    )

    print("PASS: policy_checked_cycle_blocks_weak_self_check")
    print()


def test_policy_checked_cycle_blocks_policy_disallowed_decision() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    def disallowed_leaf_adapter(request):
        structured = build_objective_agent_structured_result(
            decision_type=OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
            leaf_requests=[
                ObjectiveAgentLeafRequestDraft(
                    label="Disallowed leaf",
                    instruction="This leaf should be blocked by context policy.",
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

    registry, result = run_objective_agent_policy_checked_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        ],
        adapter=disallowed_leaf_adapter,
        request_id="v5_17_8_policy_disallowed_leaf",
        started_at="2026-06-05T05:08:00+00:00",
        completed_at="2026-06-05T05:09:00+00:00",
    )

    assert result.ran is False
    assert result.self_check_passed is True
    assert result.policy_allowed is False
    assert result.trusted_status == OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_BLOCKED
    assert "decision_not_allowed_by_chainmail_context" in result.blocking_flags

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert state.metadata["policy_checked_trusted"] is False
    assert state.metadata["policy_allowed"] is False

    print("PASS: policy_checked_cycle_blocks_policy_disallowed_decision")
    print()


def test_apply_policy_checked_result_to_agent_state_blocks_state() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    registry, good = run_objective_agent_policy_checked_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        ],
        request_id="v5_17_8_setup_good",
    )

    assert good.ran is True

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None

    bad_self_check = good.self_check_result
    good_policy = good.policy_result

    assert bad_self_check is not None
    assert good_policy is not None

    from dataclasses import replace

    bad_self_check = replace(
        bad_self_check,
        passed=False,
        blocking_flags=["manual_self_check_failure_for_test"],
    )

    updated_state = apply_policy_checked_result_to_agent_state(
        agent_state=state,
        self_check_result=bad_self_check,
        policy_result=good_policy,
        updated_at="2026-06-05T05:10:00+00:00",
    )

    assert updated_state.status == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert updated_state.metadata["policy_checked_trusted"] is False
    assert "manual_self_check_failure_for_test" in updated_state.blocking_flags

    print("PASS: apply_policy_checked_result_to_agent_state_blocks_state")
    print()


def test_policy_checked_cycle_blocks_missing_node() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, result = run_objective_agent_policy_checked_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id="missing_node",
    )

    assert result.ran is False
    assert "objective_node_missing" in result.blocking_flags
    assert registry.states_by_node_id == {}

    print("PASS: policy_checked_cycle_blocks_missing_node")
    print()


def test_v5_17_8_preserves_architecture_boundaries() -> None:
    import objective_agent_policy_checked_cycle

    source = inspect.getsource(objective_agent_policy_checked_cycle)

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

    print("PASS: v5_17_8_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_policy_checked_cycle_contract_exists()
    test_policy_checked_cycle_trusts_valid_artifact_behavior()
    test_policy_checked_cycle_allows_leaf_request_but_does_not_create_leaf()
    test_policy_checked_cycle_allows_human_question_without_answering()
    test_policy_checked_cycle_blocks_weak_self_check()
    test_policy_checked_cycle_blocks_policy_disallowed_decision()
    test_apply_policy_checked_result_to_agent_state_blocks_state()
    test_policy_checked_cycle_blocks_missing_node()
    test_v5_17_8_preserves_architecture_boundaries()

    print("ALL V5.17.8 OBJECTIVEAGENT POLICY-CHECKED CYCLE TESTS PASSED")