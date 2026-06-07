from __future__ import annotations

from dataclasses import replace

from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED,
    ObjectiveAgentPrerequisiteRuntimeRef,
    build_bidirectional_growth_workflow_unit,
)
from objective_agent_provider_prerequisite_completion_handler import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_COMPLETE,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_VERSION,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_RESULT_KIND,
    ObjectiveAgentProviderPrerequisiteCompletionRecord,
    ObjectiveAgentProviderPrerequisiteCompletionResult,
)
from objective_agent_provider_prerequisite_readiness_rollup_contract import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_PENDING,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_READY,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_VERSION,
    build_provider_prerequisite_readiness_rollup_contract,
    validate_provider_prerequisite_readiness_rollup_contract,
)


def _make_workflow(
    *,
    leaf_status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
):
    child_ref = ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id="prereq_child_question_v5_36_1_planned_question",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
        status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
        owner_node_id="parent_node",
        owner_node_label="Parent Node",
        target_node_id="child_node",
        target_node_label="Child Node",
        routed_question_id="v5_36_1_child_answer_packet",
        source_planned_ref_id="v5_36_1_planned_question",
        expected_direction="downhill_then_uphill_answer",
        summary="Provider child-answer prerequisite.",
        created_at="2026-06-07T00:00:00+00:00",
    )
    leaf_ref = ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id="prereq_leaf_need_v5_36_1_other_need",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED,
        status=leaf_status,
        owner_node_id="parent_node",
        owner_node_label="Parent Node",
        summary="Optional second prerequisite for pending-vs-ready rollup proof.",
        required_before_uphill_answer=True,
        created_at="2026-06-07T00:00:00+00:00",
    )

    return build_bidirectional_growth_workflow_unit(
        tree_id="v5_36_1_tree",
        source_node_id="parent_node",
        source_node_label="Parent Node",
        source_agent_id="objective_agent_parent_node",
        parent_question_id="root_question",
        parent_source_node_id="root_node",
        parent_source_node_label="Root Node",
        parent_question_text="Original parent question.",
        strategy_decision="ask_child_question",
        prerequisite_refs=[child_ref, leaf_ref],
        workflow_id="v5_36_1_workflow",
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_completion_result(
    *,
    workflow=None,
    completed=True,
    status=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_COMPLETE,
):
    actual_workflow = workflow if workflow is not None else _make_workflow()

    record = ObjectiveAgentProviderPrerequisiteCompletionRecord(
        prerequisite_id="prereq_child_question_v5_36_1_planned_question",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
        completion_attempted=True,
        completed=completed,
        status_before=OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
        status_after=OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE
        if completed
        else OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
        packet_id="v5_36_1_child_answer_packet",
        question_id="question_036_001",
        question_ref="routed_question_ref_036_001",
        prerequisite_ref="prereq_child_question_v5_36_1_planned_question",
        parent_node_id="parent_node",
        child_node_id="child_node",
        result_ref="v5_36_1_child_answer_packet",
        source_consumption_result_id="v5_36_1_provider_child_answer_consumption",
    )

    return ObjectiveAgentProviderPrerequisiteCompletionResult(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_VERSION,
        completed=completed,
        result_id="v5_36_1_provider_prerequisite_completion",
        result_kind=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_RESULT_KIND,
        status=status,
        workflow_id=actual_workflow.workflow_id,
        workflow_version=actual_workflow.version,
        workflow_status_before=OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
        workflow_status_after=actual_workflow.status,
        source_node_id=actual_workflow.source_node_id,
        source_node_label=actual_workflow.source_node_label,
        binding_id="v5_36_1_specific_prerequisite_completion_binding",
        source_consumption_result_id="v5_36_1_provider_child_answer_consumption",
        packet_id="v5_36_1_child_answer_packet",
        question_id="question_036_001",
        question_ref="routed_question_ref_036_001",
        prerequisite_ref="prereq_child_question_v5_36_1_planned_question",
        prerequisite_completion_target_ref=(
            "prereq_child_question_v5_36_1_planned_question"
        ),
        complete_prerequisite_count_before=0,
        complete_prerequisite_count_after=actual_workflow.complete_prerequisite_count,
        pending_prerequisite_count_before=2,
        pending_prerequisite_count_after=actual_workflow.pending_prerequisite_count,
        completed_prerequisite_count=1 if completed else 0,
        completed_prerequisite_ids=[
            "prereq_child_question_v5_36_1_planned_question"
        ]
        if completed
        else [],
        completion_record=record if completed else None,
        updated_workflow=actual_workflow if completed else None,
        completes_child_question_prerequisites=completed,
        completes_exact_bound_prerequisite_only=True,
        requires_prior_provider_child_answer_consumption=True,
        uses_prerequisite_runtime_completion_helper=completed,
        stores_updated_workflow_in_holder=completed,
        consumes_child_answers=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
    )


def _make_contract(**overrides):
    values = {
        "contract_id": "v5_36_1_provider_readiness_rollup_contract",
        "completion_result": _make_completion_result(),
    }
    values.update(overrides)

    return build_provider_prerequisite_readiness_rollup_contract(**values)


def test_v5_36_1_rollup_contract_builds_from_provider_completion_result_pending():
    contract = _make_contract()
    validation = validate_provider_prerequisite_readiness_rollup_contract(contract)

    assert contract.version == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_VERSION
    )
    assert contract.built is True
    assert contract.status == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_PENDING
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert contract.source_completion_result_id == (
        "v5_36_1_provider_prerequisite_completion"
    )
    assert contract.workflow_id == "v5_36_1_workflow"
    assert contract.workflow_status_after_rollup == (
        OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING
    )


def test_v5_36_1_rollup_contract_can_reach_ready_when_all_required_complete():
    ready_workflow = _make_workflow(
        leaf_status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE
    )
    completion = _make_completion_result(workflow=ready_workflow)

    contract = _make_contract(completion_result=completion)

    assert contract.built is True
    assert contract.status == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_READY
    )
    assert contract.workflow_status_after_rollup == (
        OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY
    )
    assert contract.ready_to_answer_uphill_after_rollup is True
    assert contract.all_required_prerequisites_complete_after_rollup is True
    assert contract.pending_prerequisite_count_after_rollup == 0


def test_v5_36_1_rollup_contract_preserves_provider_completion_refs():
    contract = _make_contract()

    assert contract.packet_id == "v5_36_1_child_answer_packet"
    assert contract.question_id == "question_036_001"
    assert contract.question_ref == "routed_question_ref_036_001"
    assert contract.prerequisite_ref == (
        "prereq_child_question_v5_36_1_planned_question"
    )
    assert contract.prerequisite_completion_target_ref == (
        "prereq_child_question_v5_36_1_planned_question"
    )
    assert contract.completed_prerequisite_ids == [
        "prereq_child_question_v5_36_1_planned_question"
    ]


def test_v5_36_1_rollup_contract_tracks_counts_without_uphill_build():
    contract = _make_contract()

    assert contract.required_prerequisite_count == 2
    assert contract.complete_prerequisite_count_after_rollup == 1
    assert contract.pending_prerequisite_count_after_rollup == 1
    assert contract.ready_to_answer_uphill_after_rollup is False

    assert contract.rolls_prerequisite_readiness is True
    assert contract.builds_uphill_answers is False
    assert contract.consumes_uphill_answers is False
    assert contract.marks_workflow_ready is False


def test_v5_36_1_rollup_contract_blocks_missing_completion_result():
    contract = build_provider_prerequisite_readiness_rollup_contract(
        contract_id="v5_36_1_missing_completion_contract",
        completion_result=None,
    )
    validation = validate_provider_prerequisite_readiness_rollup_contract(contract)

    assert contract.built is False
    assert contract.status == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_STATUS_BLOCKED
    )
    assert validation.is_valid is False
    assert "missing_provider_prerequisite_completion_result" in (
        contract.blocking_flags
    )


def test_v5_36_1_rollup_contract_blocks_uncompleted_provider_result():
    completion = _make_completion_result(
        completed=False,
        status=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_BLOCKED,
    )

    contract = _make_contract(completion_result=completion)

    assert contract.built is False
    assert "readiness_rollup_requires_completed_provider_prerequisite" in (
        contract.blocking_flags
    )


def test_v5_36_1_rollup_contract_blocks_completion_result_missing_updated_workflow():
    completion = replace(
        _make_completion_result(),
        updated_workflow=None,
    )

    contract = _make_contract(completion_result=completion)

    assert contract.built is False
    assert "missing_completed_provider_workflow_for_readiness_rollup" in (
        contract.blocking_flags
    )


def test_v5_36_1_rollup_contract_blocks_source_that_already_builds_uphill():
    completion = replace(
        _make_completion_result(),
        builds_uphill_answers=True,
    )

    contract = _make_contract(completion_result=completion)

    assert contract.built is False
    assert (
        "provider_prerequisite_completion:provider_prerequisite_completion_may_not_builds_uphill_answers"
        in contract.blocking_flags
    )
    assert "source_completion_result_may_not_build_uphill_answers" in (
        contract.blocking_flags
    )


def test_v5_36_1_rollup_contract_preserves_protected_boundaries():
    contract = _make_contract()

    assert contract.readiness_rollup_only is True
    assert contract.requires_prior_exact_prerequisite_completion is True
    assert contract.requires_completed_provider_prerequisite_result is True
    assert contract.requires_updated_workflow_from_completion is True

    assert contract.consumes_child_answers is False
    assert contract.completes_child_question_prerequisites is False
    assert contract.builds_uphill_answers is False
    assert contract.consumes_uphill_answers is False
    assert contract.marks_workflow_ready is False

    assert contract.creates_runtime_tasks is False
    assert contract.mutates_runtime_topology is False
    assert contract.mutates_objective_tree_structure is False
    assert contract.recursive_execution_started is False
    assert contract.calls_live_provider is False
    assert contract.routes_or_controls_judgment is False
    assert contract.organic_growth_enabled is False


def test_v5_36_1_rollup_contract_points_to_handler_next():
    contract = _make_contract()

    assert contract.metadata["next_milestone"] == (
        "V5.36.2 provider readiness rollup handler"
    )


def run_all_tests():
    tests = [
        test_v5_36_1_rollup_contract_builds_from_provider_completion_result_pending,
        test_v5_36_1_rollup_contract_can_reach_ready_when_all_required_complete,
        test_v5_36_1_rollup_contract_preserves_provider_completion_refs,
        test_v5_36_1_rollup_contract_tracks_counts_without_uphill_build,
        test_v5_36_1_rollup_contract_blocks_missing_completion_result,
        test_v5_36_1_rollup_contract_blocks_uncompleted_provider_result,
        test_v5_36_1_rollup_contract_blocks_completion_result_missing_updated_workflow,
        test_v5_36_1_rollup_contract_blocks_source_that_already_builds_uphill,
        test_v5_36_1_rollup_contract_preserves_protected_boundaries,
        test_v5_36_1_rollup_contract_points_to_handler_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.36.1 provider prerequisite readiness rollup contract")


if __name__ == "__main__":
    run_all_tests()