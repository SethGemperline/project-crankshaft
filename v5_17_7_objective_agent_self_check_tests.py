from __future__ import annotations

import inspect

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_READY,
)
from objective_agent_provider_contract import (
    OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
    OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
    OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
    OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR,
    OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF,
    OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
    ObjectiveAgentHumanQuestion,
    ObjectiveAgentSelfCheck,
    build_objective_agent_structured_result,
    build_provider_response_from_structured_result,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_agent_self_check import (
    OBJECTIVE_AGENT_SELF_CHECK_STATUS_BLOCKED,
    OBJECTIVE_AGENT_SELF_CHECK_STATUS_PASSED,
    OBJECTIVE_AGENT_SELF_CHECK_STATUS_WARNED,
    OBJECTIVE_AGENT_SELF_CHECK_VERSION,
    apply_self_check_result_to_agent_state,
    evaluate_objective_agent_self_check,
    format_objective_agent_self_checked_behavior_cycle_result,
    run_objective_agent_self_checked_behavior_cycle,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.17.7
# OBJECTIVEAGENT SELF-CHECK / REFLECTION GATE TESTS
# ============================================================
#
# Purpose:
# - Prove provider structured results are self-check gated.
# - Prove missing/weak local reflection can block a behavior cycle.
# - Prove supportive actions like ask_human/request_leaf can pass with
#   insufficient-for-next-step self-check when they are asking for support.
#
# Boundary:
# - Local self-check / reflection gate only.
# - This is not Artificial Judgment.
# - No embedding comparison.
# - No sibling conversation.
# - No live AI/provider calls by default.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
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


def assert_self_check_passed_or_warned(status: str) -> None:
    assert status in {
        OBJECTIVE_AGENT_SELF_CHECK_STATUS_PASSED,
        OBJECTIVE_AGENT_SELF_CHECK_STATUS_WARNED,
    }


def test_self_check_contract_exists() -> None:
    import objective_agent_self_check

    source = inspect.getsource(objective_agent_self_check)

    assert (
        OBJECTIVE_AGENT_SELF_CHECK_VERSION
        == "v5_17_7_objective_agent_self_check_reflection_gate"
    )
    assert "class ObjectiveAgentSelfCheckGateResult" in source
    assert "class ObjectiveAgentSelfCheckedBehaviorCycleResult" in source
    assert "def evaluate_objective_agent_self_check" in source
    assert "def run_objective_agent_self_checked_behavior_cycle" in source

    print("PASS: self_check_contract_exists")
    print()


def test_self_check_allows_strong_local_artifact_result() -> None:
    structured = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        artifact_title="Protagonist artifact",
        artifact_summary="Strong protagonist summary.",
        artifact_text="Strong protagonist artifact body.",
        confidence=0.88,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=True,
            confidence=0.88,
            drift_risk="low",
            sibling_conflict_risk="low",
            self_check_note="Output is assignment-bounded.",
        ),
    )

    result = evaluate_objective_agent_self_check(
        structured_result=structured,
        min_confidence=0.5,
    )

    assert result.evaluated is True
    assert result.passed is True
    assert result.self_check_status == OBJECTIVE_AGENT_SELF_CHECK_STATUS_PASSED
    assert result.blocking_flags == []

    print("PASS: self_check_allows_strong_local_artifact_result")
    print()


def test_self_check_blocks_missing_self_check() -> None:
    structured = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        artifact_title="No self check",
        artifact_summary="Summary exists.",
        artifact_text="Artifact exists.",
        confidence=0.9,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
        self_check=None,
    )

    result = evaluate_objective_agent_self_check(
        structured_result=structured,
    )

    assert result.passed is False
    assert result.self_check_status == OBJECTIVE_AGENT_SELF_CHECK_STATUS_BLOCKED
    assert "missing_self_check" in result.blocking_flags

    print("PASS: self_check_blocks_missing_self_check")
    print()


def test_self_check_blocks_low_confidence_artifact() -> None:
    structured = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        artifact_title="Weak artifact",
        artifact_summary="Weak summary.",
        artifact_text="Weak artifact body.",
        confidence=0.3,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=True,
            confidence=0.3,
            drift_risk="low",
            sibling_conflict_risk="low",
        ),
    )

    result = evaluate_objective_agent_self_check(
        structured_result=structured,
        min_confidence=0.5,
    )

    assert result.passed is False
    assert result.self_check_status == OBJECTIVE_AGENT_SELF_CHECK_STATUS_BLOCKED
    assert "self_check_confidence_below_minimum" in result.blocking_flags

    print("PASS: self_check_blocks_low_confidence_artifact")
    print()


def test_self_check_blocks_assignment_mismatch() -> None:
    structured = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        artifact_title="Mismatch",
        artifact_summary="Summary exists.",
        artifact_text="Artifact exists.",
        confidence=0.8,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=False,
            respects_parent_objective=True,
            sufficient_for_next_step=True,
            confidence=0.8,
            drift_risk="low",
            sibling_conflict_risk="low",
        ),
    )

    result = evaluate_objective_agent_self_check(
        structured_result=structured,
    )

    assert result.passed is False
    assert "self_check_assignment_mismatch" in result.blocking_flags

    print("PASS: self_check_blocks_assignment_mismatch")
    print()


def test_self_check_allows_supportive_leaf_request_with_insufficient_output() -> None:
    structured = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
        leaf_requests=[],
        confidence=0.71,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=False,
            confidence=0.71,
            drift_risk="low",
            sibling_conflict_risk="unknown",
            missing_information=["Needs focused subwork."],
        ),
    )

    result = evaluate_objective_agent_self_check(
        structured_result=structured,
    )

    assert result.passed is True
    assert result.self_check_status == OBJECTIVE_AGENT_SELF_CHECK_STATUS_WARNED
    assert "self_check_not_sufficient_but_action_is_supportive" in result.warning_flags

    print("PASS: self_check_allows_supportive_leaf_request_with_insufficient_output")
    print()


def test_self_check_allows_human_question_with_missing_information_warning() -> None:
    structured = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
        questions_for_human=[
            ObjectiveAgentHumanQuestion(
                question="Should this branch lean darker or hopeful?",
                target_node_label="Protagonist",
            )
        ],
        confidence=0.67,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=True,
            respects_parent_objective=True,
            sufficient_for_next_step=False,
            confidence=0.67,
            drift_risk="low",
            sibling_conflict_risk="unknown",
            missing_information=["Operator tonal preference."],
        ),
    )

    result = evaluate_objective_agent_self_check(
        structured_result=structured,
    )

    assert result.passed is True
    assert result.self_check_status == OBJECTIVE_AGENT_SELF_CHECK_STATUS_WARNED
    assert "self_check_missing_information_present" in result.warning_flags

    print("PASS: self_check_allows_human_question_with_missing_information_warning")
    print()


def test_self_checked_behavior_cycle_updates_state_and_metadata() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    registry, result = run_objective_agent_self_checked_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        ],
        request_id="v5_17_7_self_checked_artifact",
        started_at="2026-06-05T04:30:00+00:00",
        completed_at="2026-06-05T04:31:00+00:00",
    )

    assert result.ran is True
    assert result.behavior_cycle_ran is True
    assert result.self_check_passed is True
    assert_self_check_passed_or_warned(result.self_check_status)
    assert result.status_after == OBJECTIVE_AGENT_STATUS_READY
    assert result.node_metadata_refreshed is True

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_READY
    assert state.metadata["self_check_gate_version"] == OBJECTIVE_AGENT_SELF_CHECK_VERSION
    assert state.metadata["self_check_passed"] is True
    assert_self_check_passed_or_warned(state.metadata["self_check_status"])
    assert state.metadata["self_check_is_not_artificial_judgment"] is True
    assert state.metadata["does_not_compare_embeddings"] is True
    assert state.metadata["does_not_route_or_control_judgment"] is True

    node_payload = protagonist.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["self_check_gate_version"] == OBJECTIVE_AGENT_SELF_CHECK_VERSION
    assert node_payload["self_check_passed"] is True
    assert_self_check_passed_or_warned(node_payload["self_check_status"])

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: self_checked_behavior_cycle_updates_state_and_metadata")
    print(format_objective_agent_self_checked_behavior_cycle_result(result))
    print()


def test_self_checked_behavior_cycle_blocks_bad_adapter_self_check() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    def weak_adapter(request):
        structured = build_objective_agent_structured_result(
            decision_type=OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
            artifact_title="Weak provider artifact",
            artifact_summary="Weak but structurally valid summary.",
            artifact_text="Weak but structurally valid artifact body.",
            confidence=0.25,
            next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
            self_check=ObjectiveAgentSelfCheck(
                matches_assignment=True,
                respects_parent_objective=True,
                sufficient_for_next_step=False,
                confidence=0.25,
                drift_risk="medium",
                sibling_conflict_risk="unknown",
                recommended_revision="Regenerate with stronger assignment alignment.",
            ),
        )

        return build_provider_response_from_structured_result(
            request_id=request.request_id,
            provider_profile=request.provider_profile,
            structured_result=structured,
            raw_text="weak adapter result",
        )

    registry, result = run_objective_agent_self_checked_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        ],
        adapter=weak_adapter,
        request_id="v5_17_7_weak_self_check",
        started_at="2026-06-05T04:32:00+00:00",
        completed_at="2026-06-05T04:33:00+00:00",
    )

    assert result.ran is False
    assert result.behavior_cycle_ran is True
    assert result.self_check_passed is False
    assert result.self_check_status == OBJECTIVE_AGENT_SELF_CHECK_STATUS_BLOCKED
    assert "self_check_confidence_below_minimum" in result.blocking_flags
    assert "self_check_not_sufficient_for_next_step" in result.blocking_flags

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert state.metadata["self_check_passed"] is False
    assert state.metadata["self_check_status"] == OBJECTIVE_AGENT_SELF_CHECK_STATUS_BLOCKED

    print("PASS: self_checked_behavior_cycle_blocks_bad_adapter_self_check")
    print()


def test_apply_self_check_result_to_agent_state_blocks_state() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    registry, cycle = run_objective_agent_self_checked_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        ],
        request_id="v5_17_7_setup_good_cycle",
    )

    assert cycle.ran is True

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None

    bad_structured = build_objective_agent_structured_result(
        decision_type=OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        artifact_title="Bad",
        artifact_summary="Bad summary",
        artifact_text="Bad artifact",
        confidence=0.9,
        next_recommended_action=OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
        self_check=ObjectiveAgentSelfCheck(
            matches_assignment=False,
            respects_parent_objective=False,
            sufficient_for_next_step=True,
            confidence=0.9,
            drift_risk="high",
            sibling_conflict_risk="high",
        ),
    )

    bad_check = evaluate_objective_agent_self_check(
        structured_result=bad_structured,
    )

    updated_state = apply_self_check_result_to_agent_state(
        agent_state=state,
        self_check_result=bad_check,
        updated_at="2026-06-05T04:34:00+00:00",
    )

    assert updated_state.status == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert "self_check_assignment_mismatch" in updated_state.blocking_flags
    assert "self_check_parent_objective_mismatch" in updated_state.blocking_flags
    assert "self_check_high_drift_risk" in updated_state.blocking_flags

    print("PASS: apply_self_check_result_to_agent_state_blocks_state")
    print()


def test_v5_17_7_preserves_architecture_boundaries() -> None:
    import objective_agent_self_check

    source = inspect.getsource(objective_agent_self_check)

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
        "embedding_vector",
        "embedding_coordinates",
        "requests.",
        "urllib",
        "httpx",
        "aiohttp",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_17_7_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_self_check_contract_exists()
    test_self_check_allows_strong_local_artifact_result()
    test_self_check_blocks_missing_self_check()
    test_self_check_blocks_low_confidence_artifact()
    test_self_check_blocks_assignment_mismatch()
    test_self_check_allows_supportive_leaf_request_with_insufficient_output()
    test_self_check_allows_human_question_with_missing_information_warning()
    test_self_checked_behavior_cycle_updates_state_and_metadata()
    test_self_checked_behavior_cycle_blocks_bad_adapter_self_check()
    test_apply_self_check_result_to_agent_state_blocks_state()
    test_v5_17_7_preserves_architecture_boundaries()

    print("ALL V5.17.7 OBJECTIVEAGENT SELF-CHECK TESTS PASSED")