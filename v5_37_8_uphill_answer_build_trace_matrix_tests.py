from __future__ import annotations

from objective_agent_uphill_answer_build_trace_matrix import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_MATRIX_STATUS_PASSED,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_MATRIX_VERSION,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_CONTRACT_SUCCESS,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_EXECUTOR_PROOF,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_HANDLER_SUCCESS,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_MISSING_BUILD_STATUS,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_MISSING_WORKFLOW,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_NON_CONSUMPTION,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_PENDING_WORKFLOW,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_READINESS_SUCCESS,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_REGISTRY_ADAPTER,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_STATUS_SUCCESS,
    build_uphill_answer_build_trace_matrix,
    validate_uphill_answer_build_trace_matrix,
)


def _records_by_outcome(report):
    return {record.outcome_id: record for record in report.trace_records}


def test_v5_37_8_trace_matrix_passes():
    report = build_uphill_answer_build_trace_matrix()
    validation = validate_uphill_answer_build_trace_matrix(report)

    assert report.version == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_MATRIX_VERSION
    assert report.passed is True
    assert report.status == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_MATRIX_STATUS_PASSED
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_37_8_trace_matrix_contains_expected_outcomes():
    report = build_uphill_answer_build_trace_matrix()
    records = _records_by_outcome(report)

    assert OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_READINESS_SUCCESS in records
    assert OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_STATUS_SUCCESS in records
    assert OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_CONTRACT_SUCCESS in records
    assert OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_HANDLER_SUCCESS in records
    assert OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_REGISTRY_ADAPTER in records
    assert OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_EXECUTOR_PROOF in records
    assert OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_NON_CONSUMPTION in records
    assert OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_MISSING_WORKFLOW in records
    assert OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_PENDING_WORKFLOW in records
    assert OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_MISSING_BUILD_STATUS in records

    assert report.total_trace_records == 10
    assert report.all_expected_outcomes_observed is True


def test_v5_37_8_trace_matrix_readiness_status_and_contract_records():
    report = build_uphill_answer_build_trace_matrix()
    records = _records_by_outcome(report)

    readiness = records[OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_READINESS_SUCCESS]
    status = records[OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_STATUS_SUCCESS]
    contract = records[OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_CONTRACT_SUCCESS]

    assert readiness.passed is True
    assert readiness.expected_pass is True
    assert readiness.readiness_contract_ready is True

    assert status.passed is True
    assert status.expected_pass is True
    assert status.build_status_ready is True

    assert contract.passed is True
    assert contract.expected_pass is True
    assert contract.build_contract_ready is True


def test_v5_37_8_trace_matrix_handler_builds_packet_only():
    report = build_uphill_answer_build_trace_matrix()
    record = _records_by_outcome(report)[
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_HANDLER_SUCCESS
    ]

    assert record.passed is True
    assert record.expected_pass is True
    assert record.build_handler_built is True
    assert record.builds_uphill_answer is True
    assert record.creates_uphill_answer_packet is True
    assert record.packet_only_boundary is True
    assert record.answer_packet_id
    assert record.answer_packet_kind == "objective_agent_uphill_answer_packet"
    assert record.answer_direction == "uphill"


def test_v5_37_8_trace_matrix_executor_and_non_consumption_records():
    report = build_uphill_answer_build_trace_matrix()
    records = _records_by_outcome(report)

    executor = records[OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_EXECUTOR_PROOF]
    non_consumption = records[
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_NON_CONSUMPTION
    ]

    assert executor.passed is True
    assert executor.expected_pass is True
    assert executor.executor_proof_passed is True
    assert executor.builds_uphill_answer is True
    assert executor.creates_uphill_answer_packet is True

    assert non_consumption.passed is True
    assert non_consumption.expected_pass is True
    assert non_consumption.non_consumption_proof_passed is True
    assert non_consumption.consumes_uphill_answer_at_parent is False
    assert non_consumption.marks_parent_or_root_complete is False


def test_v5_37_8_trace_matrix_blocked_records_are_observed_as_passed_traces():
    report = build_uphill_answer_build_trace_matrix()
    records = _records_by_outcome(report)

    missing_workflow = records[
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_MISSING_WORKFLOW
    ]
    pending_workflow = records[
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_PENDING_WORKFLOW
    ]
    missing_status = records[
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_TRACE_OUTCOME_MISSING_BUILD_STATUS
    ]

    assert missing_workflow.passed is True
    assert missing_workflow.expected_pass is False
    assert "missing_bidirectional_workflow" in missing_workflow.blocking_flags

    assert pending_workflow.passed is True
    assert pending_workflow.expected_pass is False
    assert "workflow_not_ready_to_answer_uphill" in pending_workflow.blocking_flags

    assert missing_status.passed is True
    assert missing_status.expected_pass is False
    assert "missing_uphill_answer_build_status_record" in missing_status.blocking_flags


def test_v5_37_8_trace_matrix_preserves_no_parent_consumption_boundary():
    report = build_uphill_answer_build_trace_matrix()

    assert report.all_records_preserve_no_parent_consumption_boundary is True

    for record in report.trace_records:
        assert record.consumes_uphill_answer_at_parent is False
        assert record.marks_parent_or_root_complete is False
        assert record.marks_workflow_ready is False


def test_v5_37_8_trace_matrix_preserves_lower_boundaries():
    report = build_uphill_answer_build_trace_matrix()

    assert report.all_records_preserve_lower_boundaries is True

    for record in report.trace_records:
        assert record.consumes_child_answers is False
        assert record.completes_child_question_prerequisites is False
        assert record.rolls_prerequisite_readiness is False


def test_v5_37_8_trace_matrix_preserves_runtime_boundaries():
    report = build_uphill_answer_build_trace_matrix()

    assert report.all_records_preserve_runtime_boundaries is True

    for record in report.trace_records:
        assert record.scans_runtime_state is False
        assert record.chooses_next_step is False
        assert record.runs_loop is False
        assert record.mutates_agent_registry is False
        assert record.mutates_workflow is False
        assert record.mutates_node_metadata is False
        assert record.creates_runtime_tasks is False
        assert record.mutates_runtime_topology is False
        assert record.mutates_objective_tree_structure is False
        assert record.recursive_execution_started is False
        assert record.calls_live_provider is False
        assert record.routes_or_controls_judgment is False
        assert record.organic_growth_enabled is False


def test_v5_37_8_trace_matrix_points_to_boundary_freeze_next():
    report = build_uphill_answer_build_trace_matrix()

    assert report.metadata["next_milestone"] == (
        "V5.37.9 uphill answer build boundary freeze"
    )


def run_all_tests():
    tests = [
        test_v5_37_8_trace_matrix_passes,
        test_v5_37_8_trace_matrix_contains_expected_outcomes,
        test_v5_37_8_trace_matrix_readiness_status_and_contract_records,
        test_v5_37_8_trace_matrix_handler_builds_packet_only,
        test_v5_37_8_trace_matrix_executor_and_non_consumption_records,
        test_v5_37_8_trace_matrix_blocked_records_are_observed_as_passed_traces,
        test_v5_37_8_trace_matrix_preserves_no_parent_consumption_boundary,
        test_v5_37_8_trace_matrix_preserves_lower_boundaries,
        test_v5_37_8_trace_matrix_preserves_runtime_boundaries,
        test_v5_37_8_trace_matrix_points_to_boundary_freeze_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.37.8 uphill answer build trace matrix")


if __name__ == "__main__":
    run_all_tests()