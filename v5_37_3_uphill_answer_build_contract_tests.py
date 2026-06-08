from __future__ import annotations

from dataclasses import replace

from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
    ObjectiveAgentPrerequisiteRuntimeRef,
    build_bidirectional_growth_workflow_unit,
)
from objective_agent_uphill_answer_build_contract import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_STATUS_READY,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_VERSION,
    OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND,
    build_uphill_answer_build_contract,
    validate_uphill_answer_build_contract,
)
from objective_agent_uphill_answer_build_status import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_READY_TO_BUILD,
    OBJECTIVE_AGENT_UPHILL_ANSWER_READY_NEXT_STEP_TYPE,
    build_uphill_answer_build_status_record,
)
from objective_agent_uphill_answer_readiness import (
    build_uphill_answer_readiness_contract,
)


def _make_ready_workflow():
    child_ref = ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id="prereq_child_question_v5_37_3_ready",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
        status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
        owner_node_id="child_node",
        owner_node_label="Child Node",
        target_node_id="grandchild_node",
        target_node_label="Grandchild Node",
        routed_question_id="v5_37_3_answer_packet",
        source_planned_ref_id="v5_37_3_planned_question",
        expected_direction="downhill_then_uphill_answer",
        summary="Completed prerequisite for uphill answer build contract.",
        created_at="2026-06-07T00:00:00+00:00",
    )

    return build_bidirectional_growth_workflow_unit(
        tree_id="v5_37_3_tree",
        source_node_id="child_node",
        source_node_label="Child Node",
        source_agent_id="objective_agent_child_node",
        parent_question_id="parent_question_v5_37_3",
        parent_source_node_id="parent_node",
        parent_source_node_label="Parent Node",
        parent_question_text="What did the child workstream conclude?",
        strategy_decision="answer_uphill_after_prerequisites",
        prerequisite_refs=[child_ref],
        workflow_id="v5_37_3_ready_workflow",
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


def _make_readiness_contract(**overrides):
    values = {
        "contract_id": "v5_37_3_uphill_answer_readiness_contract",
        "workflow": _make_ready_workflow(),
    }
    values.update(overrides)

    return build_uphill_answer_readiness_contract(**values)


def _make_status_record(**overrides):
    values = {
        "status_record_id": "v5_37_3_uphill_answer_build_status",
        "readiness_contract": _make_readiness_contract(),
    }
    values.update(overrides)

    return build_uphill_answer_build_status_record(**values)


def _make_build_contract(**overrides):
    values = {
        "contract_id": "v5_37_3_uphill_answer_build_contract",
        "build_status_record": _make_status_record(),
    }
    values.update(overrides)

    return build_uphill_answer_build_contract(**values)


def test_v5_37_3_build_contract_builds_from_ready_status_record():
    contract = _make_build_contract()
    validation = validate_uphill_answer_build_contract(contract)

    assert contract.version == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_VERSION
    assert contract.ready is True
    assert contract.status == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_STATUS_READY
    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert contract.source_build_status == (
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_READY_TO_BUILD
    )


def test_v5_37_3_build_contract_preserves_status_workflow_and_refs():
    contract = _make_build_contract()

    assert contract.source_build_status_record_id == (
        "v5_37_3_uphill_answer_build_status"
    )
    assert contract.workflow_id == "v5_37_3_ready_workflow"
    assert contract.tree_id == "v5_37_3_tree"

    assert contract.source_node_id == "child_node"
    assert contract.source_node_label == "Child Node"
    assert contract.source_agent_id == "objective_agent_child_node"

    assert contract.parent_question_id == "parent_question_v5_37_3"
    assert contract.parent_source_node_id == "parent_node"
    assert contract.parent_source_node_label == "Parent Node"


def test_v5_37_3_build_contract_declares_expected_output_and_step():
    contract = _make_build_contract()

    assert contract.next_runtime_step_type == (
        OBJECTIVE_AGENT_UPHILL_ANSWER_READY_NEXT_STEP_TYPE
    )
    assert contract.next_runtime_step_type == "answer_uphill"
    assert contract.expected_output_kind == OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND
    assert contract.expected_answer_direction == "uphill"


def test_v5_37_3_build_contract_blocks_missing_status_record():
    contract = build_uphill_answer_build_contract(
        contract_id="v5_37_3_missing_status_contract",
        build_status_record=None,
    )
    validation = validate_uphill_answer_build_contract(contract)

    assert contract.ready is False
    assert contract.status == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_STATUS_BLOCKED
    assert validation.is_valid is False
    assert "missing_uphill_answer_build_status_record" in contract.blocking_flags


def test_v5_37_3_build_contract_blocks_blocked_status_record():
    readiness = _make_readiness_contract(workflow=_make_pending_workflow())
    status_record = _make_status_record(readiness_contract=readiness)

    assert status_record.status == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED

    contract = _make_build_contract(build_status_record=status_record)

    assert contract.ready is False
    assert contract.status == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_CONTRACT_STATUS_BLOCKED
    assert "uphill_answer_build_contract_requires_built_status_record" in (
        contract.blocking_flags
    )


def test_v5_37_3_build_contract_blocks_non_ready_to_build_status():
    status_record = replace(
        _make_status_record(),
        status=OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED,
        built=False,
        ready_to_build_uphill_answer=False,
    )

    contract = _make_build_contract(build_status_record=status_record)

    assert contract.ready is False
    assert "uphill_answer_build_contract_requires_ready_to_build_status" in (
        contract.blocking_flags
    )


def test_v5_37_3_build_contract_blocks_status_record_missing_parent_question():
    status_record = replace(
        _make_status_record(),
        parent_question_id="",
    )

    contract = _make_build_contract(build_status_record=status_record)

    assert contract.ready is False
    assert "missing_build_contract_parent_question_id" in contract.blocking_flags


def test_v5_37_3_build_contract_blocks_status_record_that_already_builds_uphill():
    status_record = replace(
        _make_status_record(),
        builds_uphill_answer=True,
    )

    contract = _make_build_contract(build_status_record=status_record)

    assert contract.ready is False
    assert "build_status_record_may_not_already_build_uphill_answer" in (
        contract.blocking_flags
    )


def test_v5_37_3_build_contract_is_contract_only():
    contract = _make_build_contract()

    assert contract.defines_uphill_answer_build_contract is True
    assert contract.requires_v5_37_2_build_status_record is True
    assert contract.requires_ready_to_build_status is True
    assert contract.carries_parent_question_ref is True
    assert contract.carries_parent_source_node_ref is True
    assert contract.carries_source_node_ref is True
    assert contract.build_handler_required_next is True
    assert contract.parent_consumption_requires_later_boundary is True

    assert contract.builds_uphill_answer is False
    assert contract.consumes_uphill_answer_at_parent is False
    assert contract.marks_workflow_ready is False
    assert contract.consumes_child_answers is False
    assert contract.completes_child_question_prerequisites is False
    assert contract.rolls_prerequisite_readiness is False


def test_v5_37_3_build_contract_preserves_runtime_boundaries():
    contract = _make_build_contract()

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


def test_v5_37_3_build_contract_points_to_build_handler_next():
    contract = _make_build_contract()

    assert contract.metadata["next_milestone"] == (
        "V5.37.4 uphill answer build handler"
    )


def run_all_tests():
    tests = [
        test_v5_37_3_build_contract_builds_from_ready_status_record,
        test_v5_37_3_build_contract_preserves_status_workflow_and_refs,
        test_v5_37_3_build_contract_declares_expected_output_and_step,
        test_v5_37_3_build_contract_blocks_missing_status_record,
        test_v5_37_3_build_contract_blocks_blocked_status_record,
        test_v5_37_3_build_contract_blocks_non_ready_to_build_status,
        test_v5_37_3_build_contract_blocks_status_record_missing_parent_question,
        test_v5_37_3_build_contract_blocks_status_record_that_already_builds_uphill,
        test_v5_37_3_build_contract_is_contract_only,
        test_v5_37_3_build_contract_preserves_runtime_boundaries,
        test_v5_37_3_build_contract_points_to_build_handler_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.37.3 uphill answer build contract")


if __name__ == "__main__":
    run_all_tests()