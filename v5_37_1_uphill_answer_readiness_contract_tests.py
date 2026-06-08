from __future__ import annotations

from dataclasses import replace

from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
    ObjectiveAgentPrerequisiteRuntimeRef,
    build_bidirectional_growth_workflow_unit,
)
from objective_agent_uphill_answer_readiness import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_STATUS_BLOCKED,
    OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_STATUS_READY,
    OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_VERSION,
    OBJECTIVE_AGENT_UPHILL_ANSWER_READY_NEXT_STEP_TYPE,
    build_uphill_answer_readiness_contract,
    validate_uphill_answer_readiness_contract,
)


def _make_ready_workflow():
    child_ref = ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id="prereq_child_question_v5_37_1_ready",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
        status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
        owner_node_id="child_node",
        owner_node_label="Child Node",
        target_node_id="grandchild_node",
        target_node_label="Grandchild Node",
        routed_question_id="v5_37_1_answer_packet",
        source_planned_ref_id="v5_37_1_planned_question",
        expected_direction="downhill_then_uphill_answer",
        summary="Completed prerequisite for uphill answer readiness.",
        created_at="2026-06-07T00:00:00+00:00",
    )

    return build_bidirectional_growth_workflow_unit(
        tree_id="v5_37_1_tree",
        source_node_id="child_node",
        source_node_label="Child Node",
        source_agent_id="objective_agent_child_node",
        parent_question_id="parent_question_v5_37_1",
        parent_source_node_id="parent_node",
        parent_source_node_label="Parent Node",
        parent_question_text="What did the child workstream conclude?",
        strategy_decision="answer_uphill_after_prerequisites",
        prerequisite_refs=[child_ref],
        workflow_id="v5_37_1_ready_workflow",
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_pending_workflow():
    workflow = _make_ready_workflow()

    return replace(
        workflow,
        status=OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
        ready_to_answer_uphill=False,
        all_required_prerequisites_complete=False,
        complete_prerequisite_count=0,
        pending_prerequisite_count=1,
    )


def _make_contract(**overrides):
    values = {
        "contract_id": "v5_37_1_uphill_answer_readiness_contract",
        "workflow": _make_ready_workflow(),
    }
    values.update(overrides)

    return build_uphill_answer_readiness_contract(**values)


def test_v5_37_1_uphill_answer_readiness_contract_builds_from_ready_workflow():
    contract = _make_contract()
    validation = validate_uphill_answer_readiness_contract(contract)

    assert contract.version == OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_VERSION
    assert contract.ready is True
    assert contract.status == OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_STATUS_READY
    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert contract.workflow_id == "v5_37_1_ready_workflow"
    assert contract.workflow_status == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY
    assert contract.ready_to_answer_uphill is True
    assert contract.all_required_prerequisites_complete is True


def test_v5_37_1_uphill_answer_readiness_preserves_parent_and_source_refs():
    contract = _make_contract()

    assert contract.source_node_id == "child_node"
    assert contract.source_node_label == "Child Node"
    assert contract.source_agent_id == "objective_agent_child_node"

    assert contract.parent_question_id == "parent_question_v5_37_1"
    assert contract.parent_source_node_id == "parent_node"
    assert contract.parent_source_node_label == "Parent Node"
    assert contract.parent_question_text == "What did the child workstream conclude?"


def test_v5_37_1_uphill_answer_readiness_tracks_prerequisite_counts():
    contract = _make_contract()

    assert contract.required_prerequisite_count == 1
    assert contract.complete_prerequisite_count == 1
    assert contract.pending_prerequisite_count == 0
    assert contract.blocked_prerequisite_count == 0


def test_v5_37_1_uphill_answer_readiness_points_to_answer_uphill_step_type():
    contract = _make_contract()

    assert contract.next_runtime_step_type == OBJECTIVE_AGENT_UPHILL_ANSWER_READY_NEXT_STEP_TYPE
    assert contract.next_runtime_step_type == "answer_uphill"
    assert contract.next_expected_handler_boundary == "uphill_answer_build"


def test_v5_37_1_uphill_answer_readiness_blocks_missing_workflow():
    contract = build_uphill_answer_readiness_contract(
        contract_id="v5_37_1_missing_workflow_contract",
        workflow=None,
    )
    validation = validate_uphill_answer_readiness_contract(contract)

    assert contract.ready is False
    assert contract.status == OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_STATUS_BLOCKED
    assert validation.is_valid is False
    assert "missing_bidirectional_workflow" in contract.blocking_flags


def test_v5_37_1_uphill_answer_readiness_blocks_pending_workflow():
    contract = _make_contract(workflow=_make_pending_workflow())

    assert contract.ready is False
    assert contract.status == OBJECTIVE_AGENT_UPHILL_ANSWER_READINESS_STATUS_BLOCKED
    assert "workflow_not_ready_to_answer_uphill" in contract.blocking_flags
    assert "workflow_ready_to_answer_uphill_false" in contract.blocking_flags
    assert "workflow_required_prerequisites_not_complete" in contract.blocking_flags


def test_v5_37_1_uphill_answer_readiness_blocks_missing_parent_question():
    workflow = replace(
        _make_ready_workflow(),
        parent_question_id="",
    )

    contract = _make_contract(workflow=workflow)

    assert contract.ready is False
    assert "missing_parent_question_id" in contract.blocking_flags


def test_v5_37_1_uphill_answer_readiness_blocks_missing_parent_source_node():
    workflow = replace(
        _make_ready_workflow(),
        parent_source_node_id="",
    )

    contract = _make_contract(workflow=workflow)

    assert contract.ready is False
    assert "missing_parent_source_node_id" in contract.blocking_flags


def test_v5_37_1_uphill_answer_readiness_blocks_source_that_already_builds_uphill():
    workflow = replace(
        _make_ready_workflow(),
        builds_uphill_answer=True,
    )

    contract = _make_contract(workflow=workflow)

    assert contract.ready is False
    assert "source_workflow_may_not_already_build_uphill_answer" in (
        contract.blocking_flags
    )


def test_v5_37_1_uphill_answer_readiness_is_contract_only():
    contract = _make_contract()

    assert contract.defines_uphill_answer_readiness_contract is True
    assert contract.requires_ready_workflow is True
    assert contract.requires_all_required_prerequisites_complete is True
    assert contract.requires_parent_question_ref is True
    assert contract.requires_parent_source_node_ref is True
    assert contract.requires_source_node_ref is True
    assert contract.build_requires_later_handler is True
    assert contract.parent_consumption_requires_later_boundary is True

    assert contract.builds_uphill_answer is False
    assert contract.consumes_uphill_answer_at_parent is False
    assert contract.marks_workflow_ready is False
    assert contract.consumes_child_answers is False
    assert contract.completes_child_question_prerequisites is False
    assert contract.rolls_prerequisite_readiness is False


def test_v5_37_1_uphill_answer_readiness_preserves_runtime_boundaries():
    contract = _make_contract()

    assert contract.mutates_agent_registry is False
    assert contract.mutates_workflow is False
    assert contract.mutates_node_metadata is False
    assert contract.creates_runtime_tasks is False
    assert contract.mutates_runtime_topology is False
    assert contract.mutates_objective_tree_structure is False
    assert contract.executes_runtime_step is False
    assert contract.runs_runtime_loop is False
    assert contract.recursive_execution_started is False
    assert contract.calls_live_provider is False
    assert contract.routes_or_controls_judgment is False
    assert contract.organic_growth_enabled is False


def test_v5_37_1_uphill_answer_readiness_points_to_status_enum_next():
    contract = _make_contract()

    assert contract.metadata["next_milestone"] == (
        "V5.37.2 uphill answer build status enum"
    )


def run_all_tests():
    tests = [
        test_v5_37_1_uphill_answer_readiness_contract_builds_from_ready_workflow,
        test_v5_37_1_uphill_answer_readiness_preserves_parent_and_source_refs,
        test_v5_37_1_uphill_answer_readiness_tracks_prerequisite_counts,
        test_v5_37_1_uphill_answer_readiness_points_to_answer_uphill_step_type,
        test_v5_37_1_uphill_answer_readiness_blocks_missing_workflow,
        test_v5_37_1_uphill_answer_readiness_blocks_pending_workflow,
        test_v5_37_1_uphill_answer_readiness_blocks_missing_parent_question,
        test_v5_37_1_uphill_answer_readiness_blocks_missing_parent_source_node,
        test_v5_37_1_uphill_answer_readiness_blocks_source_that_already_builds_uphill,
        test_v5_37_1_uphill_answer_readiness_is_contract_only,
        test_v5_37_1_uphill_answer_readiness_preserves_runtime_boundaries,
        test_v5_37_1_uphill_answer_readiness_points_to_status_enum_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.37.1 uphill answer readiness contract")


if __name__ == "__main__":
    run_all_tests()