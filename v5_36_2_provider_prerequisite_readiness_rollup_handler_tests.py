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
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_COMPLETE,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_VERSION,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_RESULT_KIND,
    ObjectiveAgentProviderPrerequisiteCompletionRecord,
    ObjectiveAgentProviderPrerequisiteCompletionResult,
)
from objective_agent_provider_prerequisite_readiness_rollup_contract import (
    build_provider_prerequisite_readiness_rollup_contract,
)
from objective_agent_provider_prerequisite_readiness_rollup_handler import (
    DEFAULT_BIDIRECTIONAL_WORKFLOW_HOLDER_KEY,
    DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_HOLDER_KEY,
    DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_RESULT_HOLDER_KEY,
    DEFAULT_PROVIDER_UPDATED_WORKFLOW_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_ID,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_VERSION,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_STATUS_ROLLED_UP,
    make_provider_prerequisite_readiness_rollup_handler,
    roll_provider_prerequisite_readiness_from_contract,
    validate_provider_prerequisite_readiness_rollup_handler_result,
)


class RuntimeStepFixture:
    step_id = "v5_36_2_runtime_step"
    step_type = "roll_prerequisite_readiness"
    created_at = "2026-06-07T00:00:00+00:00"


def _make_workflow(
    *,
    leaf_status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
):
    child_ref = ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id="prereq_child_question_v5_36_2_planned_question",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
        status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
        owner_node_id="parent_node",
        owner_node_label="Parent Node",
        target_node_id="child_node",
        target_node_label="Child Node",
        routed_question_id="v5_36_2_child_answer_packet",
        source_planned_ref_id="v5_36_2_planned_question",
        expected_direction="downhill_then_uphill_answer",
        summary="Provider child-answer prerequisite.",
        created_at="2026-06-07T00:00:00+00:00",
    )
    leaf_ref = ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id="prereq_leaf_need_v5_36_2_other_need",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED,
        status=leaf_status,
        owner_node_id="parent_node",
        owner_node_label="Parent Node",
        summary="Optional second prerequisite for pending-vs-ready rollup proof.",
        required_before_uphill_answer=True,
        created_at="2026-06-07T00:00:00+00:00",
    )

    return build_bidirectional_growth_workflow_unit(
        tree_id="v5_36_2_tree",
        source_node_id="parent_node",
        source_node_label="Parent Node",
        source_agent_id="objective_agent_parent_node",
        parent_question_id="root_question",
        parent_source_node_id="root_node",
        parent_source_node_label="Root Node",
        parent_question_text="Original parent question.",
        strategy_decision="ask_child_question",
        prerequisite_refs=[child_ref, leaf_ref],
        workflow_id="v5_36_2_workflow",
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_completion_result(
    *,
    workflow=None,
    completed=True,
):
    actual_workflow = workflow if workflow is not None else _make_workflow()

    record = ObjectiveAgentProviderPrerequisiteCompletionRecord(
        prerequisite_id="prereq_child_question_v5_36_2_planned_question",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
        completion_attempted=True,
        completed=completed,
        status_before=OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
        status_after=OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
        packet_id="v5_36_2_child_answer_packet",
        question_id="question_036_002",
        question_ref="routed_question_ref_036_002",
        prerequisite_ref="prereq_child_question_v5_36_2_planned_question",
        parent_node_id="parent_node",
        child_node_id="child_node",
        result_ref="v5_36_2_child_answer_packet",
        source_consumption_result_id="v5_36_2_provider_child_answer_consumption",
    )

    return ObjectiveAgentProviderPrerequisiteCompletionResult(
        version=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_VERSION,
        completed=completed,
        result_id="v5_36_2_provider_prerequisite_completion",
        result_kind=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_RESULT_KIND,
        status=OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_COMPLETE,
        workflow_id=actual_workflow.workflow_id,
        workflow_version=actual_workflow.version,
        workflow_status_before=OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
        workflow_status_after=actual_workflow.status,
        source_node_id=actual_workflow.source_node_id,
        source_node_label=actual_workflow.source_node_label,
        binding_id="v5_36_2_specific_prerequisite_completion_binding",
        source_consumption_result_id="v5_36_2_provider_child_answer_consumption",
        packet_id="v5_36_2_child_answer_packet",
        question_id="question_036_002",
        question_ref="routed_question_ref_036_002",
        prerequisite_ref="prereq_child_question_v5_36_2_planned_question",
        prerequisite_completion_target_ref=(
            "prereq_child_question_v5_36_2_planned_question"
        ),
        complete_prerequisite_count_before=0,
        complete_prerequisite_count_after=actual_workflow.complete_prerequisite_count,
        pending_prerequisite_count_before=2,
        pending_prerequisite_count_after=actual_workflow.pending_prerequisite_count,
        completed_prerequisite_count=1 if completed else 0,
        completed_prerequisite_ids=[
            "prereq_child_question_v5_36_2_planned_question"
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
        "contract_id": "v5_36_2_provider_readiness_rollup_contract",
        "completion_result": _make_completion_result(),
    }
    values.update(overrides)

    return build_provider_prerequisite_readiness_rollup_contract(**values)


def test_v5_36_2_handler_rolls_up_pending_workflow():
    result = roll_provider_prerequisite_readiness_from_contract(
        contract=_make_contract(),
        result_id="v5_36_2_pending_rollup",
    )
    validation = validate_provider_prerequisite_readiness_rollup_handler_result(
        result
    )

    assert result.version == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_VERSION
    )
    assert result.rolled_up is True
    assert result.status == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_STATUS_ROLLED_UP
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert result.workflow_id == "v5_36_2_workflow"
    assert result.workflow_status_after_rollup == (
        OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING
    )
    assert result.pending_prerequisite_count_after_rollup == 1
    assert result.ready_to_answer_uphill_after_rollup is False


def test_v5_36_2_handler_rolls_up_ready_workflow():
    ready_workflow = _make_workflow(
        leaf_status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE
    )
    completion = _make_completion_result(workflow=ready_workflow)
    contract = _make_contract(completion_result=completion)

    result = roll_provider_prerequisite_readiness_from_contract(
        contract=contract,
        result_id="v5_36_2_ready_rollup",
    )

    assert result.rolled_up is True
    assert result.workflow_status_after_rollup == (
        OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY
    )
    assert result.ready_to_answer_uphill_after_rollup is True
    assert result.all_required_prerequisites_complete_after_rollup is True
    assert result.pending_prerequisite_count_after_rollup == 0


def test_v5_36_2_handler_preserves_completion_refs():
    result = roll_provider_prerequisite_readiness_from_contract(
        contract=_make_contract(),
        result_id="v5_36_2_ref_rollup",
    )

    assert result.packet_id == "v5_36_2_child_answer_packet"
    assert result.question_id == "question_036_002"
    assert result.question_ref == "routed_question_ref_036_002"
    assert result.prerequisite_ref == (
        "prereq_child_question_v5_36_2_planned_question"
    )
    assert result.prerequisite_completion_target_ref == (
        "prereq_child_question_v5_36_2_planned_question"
    )
    assert result.completed_prerequisite_ids == [
        "prereq_child_question_v5_36_2_planned_question"
    ]


def test_v5_36_2_handler_stores_result_and_updated_workflow_in_holder():
    holder = {
        DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_CONTRACT_HOLDER_KEY: (
            _make_contract()
        )
    }

    handler = make_provider_prerequisite_readiness_rollup_handler(holder=holder)
    handler_result = handler(RuntimeStepFixture())

    assert handler_result.succeeded is True
    assert handler_result.handler_id == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_HANDLER_ID
    )

    assert DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_RESULT_HOLDER_KEY in holder
    assert DEFAULT_PROVIDER_UPDATED_WORKFLOW_HOLDER_KEY in holder
    assert DEFAULT_BIDIRECTIONAL_WORKFLOW_HOLDER_KEY in holder

    result = holder[DEFAULT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_RESULT_HOLDER_KEY]

    assert result.rolled_up is True
    assert handler_result.metadata["rolls_prerequisite_readiness"] is True
    assert handler_result.metadata["builds_uphill_answers"] is False
    assert handler_result.metadata["marks_workflow_ready"] is False


def test_v5_36_2_handler_blocks_missing_contract():
    result = roll_provider_prerequisite_readiness_from_contract(
        contract=None,
        result_id="v5_36_2_missing_contract",
    )

    assert result.rolled_up is False
    assert "missing_provider_prerequisite_readiness_rollup_contract" in (
        result.blocking_flags
    )


def test_v5_36_2_handler_blocks_unbuilt_contract():
    contract = replace(
        _make_contract(),
        built=False,
        status="provider_prerequisite_readiness_rollup_contract_blocked",
    )

    result = roll_provider_prerequisite_readiness_from_contract(
        contract=contract,
        result_id="v5_36_2_unbuilt_contract",
    )

    assert result.rolled_up is False
    assert "provider_readiness_rollup_handler_requires_built_contract" in (
        result.blocking_flags
    )


def test_v5_36_2_handler_blocks_contract_that_builds_uphill():
    contract = replace(
        _make_contract(),
        builds_uphill_answers=True,
    )

    result = roll_provider_prerequisite_readiness_from_contract(
        contract=contract,
        result_id="v5_36_2_builds_uphill_contract",
    )

    assert result.rolled_up is False
    assert any("uphill" in flag for flag in result.blocking_flags)


def test_v5_36_2_handler_rollup_does_not_consume_or_complete_again():
    result = roll_provider_prerequisite_readiness_from_contract(
        contract=_make_contract(),
        result_id="v5_36_2_boundary_rollup",
    )

    assert result.rolled_up is True
    assert result.rolls_prerequisite_readiness is True
    assert result.stores_updated_workflow_in_holder is True
    assert result.readiness_rollup_only is True

    assert result.consumes_child_answers is False
    assert result.completes_child_question_prerequisites is False
    assert result.builds_uphill_answers is False
    assert result.consumes_uphill_answers is False
    assert result.marks_workflow_ready is False

    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False
    assert result.recursive_execution_started is False
    assert result.calls_live_provider is False
    assert result.routes_or_controls_judgment is False
    assert result.organic_growth_enabled is False


def test_v5_36_2_handler_points_to_registry_adapter_next():
    result = roll_provider_prerequisite_readiness_from_contract(
        contract=_make_contract(),
        result_id="v5_36_2_next_rollup",
    )

    assert result.metadata["next_milestone"] == (
        "V5.36.3 provider readiness rollup registry adapter"
    )


def run_all_tests():
    tests = [
        test_v5_36_2_handler_rolls_up_pending_workflow,
        test_v5_36_2_handler_rolls_up_ready_workflow,
        test_v5_36_2_handler_preserves_completion_refs,
        test_v5_36_2_handler_stores_result_and_updated_workflow_in_holder,
        test_v5_36_2_handler_blocks_missing_contract,
        test_v5_36_2_handler_blocks_unbuilt_contract,
        test_v5_36_2_handler_blocks_contract_that_builds_uphill,
        test_v5_36_2_handler_rollup_does_not_consume_or_complete_again,
        test_v5_36_2_handler_points_to_registry_adapter_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.36.2 provider prerequisite readiness rollup handler")


if __name__ == "__main__":
    run_all_tests()