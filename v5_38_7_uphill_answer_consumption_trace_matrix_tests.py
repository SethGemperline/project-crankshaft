from __future__ import annotations

from objective_agent_uphill_answer_consumption_trace_matrix import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_STATUS_PASSED,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_VERSION,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_ALREADY_CONSUMED_PACKET,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_CONTRACT_SUCCESS,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_EXECUTOR_PROOF,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_HANDLER_SUCCESS,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_MISSING_CONTRACT,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_MISSING_PACKET,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_NON_COMPLETION,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_READINESS_SUCCESS,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_REGISTRY_ADAPTER,
    build_uphill_answer_consumption_trace_matrix,
    validate_uphill_answer_consumption_trace_matrix,
)


def _records_by_outcome(report):
    return {record.outcome_id: record for record in report.trace_records}


def test_v5_38_7_trace_matrix_passes():
    report = build_uphill_answer_consumption_trace_matrix()
    validation = validate_uphill_answer_consumption_trace_matrix(report)

    assert report.version == (
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_MATRIX_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_38_7_trace_matrix_contains_expected_outcomes():
    report = build_uphill_answer_consumption_trace_matrix()
    records = _records_by_outcome(report)

    assert OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_READINESS_SUCCESS in records
    assert OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_CONTRACT_SUCCESS in records
    assert OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_HANDLER_SUCCESS in records
    assert OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_REGISTRY_ADAPTER in records
    assert OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_EXECUTOR_PROOF in records
    assert OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_NON_COMPLETION in records
    assert OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_MISSING_PACKET in records
    assert OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_ALREADY_CONSUMED_PACKET in records
    assert OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_MISSING_CONTRACT in records

    assert report.total_trace_records == 9
    assert report.all_expected_outcomes_observed is True


def test_v5_38_7_trace_matrix_readiness_and_contract_records():
    report = build_uphill_answer_consumption_trace_matrix()
    records = _records_by_outcome(report)

    readiness = records[
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_READINESS_SUCCESS
    ]
    contract = records[
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_CONTRACT_SUCCESS
    ]

    assert readiness.passed is True
    assert readiness.expected_pass is True
    assert readiness.readiness_contract_ready is True

    assert contract.passed is True
    assert contract.expected_pass is True
    assert contract.consumption_contract_ready is True


def test_v5_38_7_trace_matrix_handler_consumes_and_records_only():
    report = build_uphill_answer_consumption_trace_matrix()
    record = _records_by_outcome(report)[
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_HANDLER_SUCCESS
    ]

    assert record.passed is True
    assert record.expected_pass is True
    assert record.consumption_handler_consumed is True
    assert record.consumes_uphill_answer_at_parent is True
    assert record.creates_parent_consumption_record is True
    assert record.immediate_parent_consumption_boundary is True
    assert record.parent_consumption_record_id
    assert record.parent_consumption_record_kind == (
        "objective_agent_uphill_answer_parent_consumption_record"
    )


def test_v5_38_7_trace_matrix_executor_and_non_completion_records():
    report = build_uphill_answer_consumption_trace_matrix()
    records = _records_by_outcome(report)

    executor = records[
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_EXECUTOR_PROOF
    ]
    non_completion = records[
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_NON_COMPLETION
    ]

    assert executor.passed is True
    assert executor.expected_pass is True
    assert executor.executor_proof_passed is True
    assert executor.consumes_uphill_answer_at_parent is True
    assert executor.creates_parent_consumption_record is True

    assert non_completion.passed is True
    assert non_completion.expected_pass is True
    assert non_completion.non_completion_proof_passed is True
    assert non_completion.marks_parent_or_root_complete is False
    assert non_completion.marks_workflow_ready is False


def test_v5_38_7_trace_matrix_blocked_records_are_observed_as_passed_traces():
    report = build_uphill_answer_consumption_trace_matrix()
    records = _records_by_outcome(report)

    missing_packet = records[
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_MISSING_PACKET
    ]
    already_consumed = records[
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_ALREADY_CONSUMED_PACKET
    ]
    missing_contract = records[
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_TRACE_OUTCOME_MISSING_CONTRACT
    ]

    assert missing_packet.passed is True
    assert missing_packet.expected_pass is False
    assert "missing_uphill_answer_packet" in missing_packet.blocking_flags

    assert already_consumed.passed is True
    assert already_consumed.expected_pass is False
    assert "uphill_answer_packet_already_consumed" in already_consumed.blocking_flags

    assert missing_contract.passed is True
    assert missing_contract.expected_pass is False
    assert "missing_uphill_answer_consumption_contract" in (
        missing_contract.blocking_flags
    )


def test_v5_38_7_trace_matrix_preserves_no_parent_completion_boundary():
    report = build_uphill_answer_consumption_trace_matrix()

    assert report.all_records_preserve_no_parent_completion_boundary is True

    for record in report.trace_records:
        assert record.marks_parent_or_root_complete is False
        assert record.marks_workflow_ready is False


def test_v5_38_7_trace_matrix_preserves_build_and_lower_boundaries():
    report = build_uphill_answer_consumption_trace_matrix()

    assert report.all_records_preserve_build_and_lower_boundaries is True

    for record in report.trace_records:
        assert record.builds_uphill_answer is False
        assert record.creates_uphill_answer_packet is False
        assert record.consumes_child_answers is False
        assert record.completes_child_question_prerequisites is False
        assert record.rolls_prerequisite_readiness is False


def test_v5_38_7_trace_matrix_preserves_runtime_boundaries():
    report = build_uphill_answer_consumption_trace_matrix()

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


def test_v5_38_7_trace_matrix_points_to_boundary_freeze_next():
    report = build_uphill_answer_consumption_trace_matrix()

    assert report.metadata["next_milestone"] == (
        "V5.38.8 uphill answer consumption boundary freeze"
    )


def run_all_tests():
    tests = [
        test_v5_38_7_trace_matrix_passes,
        test_v5_38_7_trace_matrix_contains_expected_outcomes,
        test_v5_38_7_trace_matrix_readiness_and_contract_records,
        test_v5_38_7_trace_matrix_handler_consumes_and_records_only,
        test_v5_38_7_trace_matrix_executor_and_non_completion_records,
        test_v5_38_7_trace_matrix_blocked_records_are_observed_as_passed_traces,
        test_v5_38_7_trace_matrix_preserves_no_parent_completion_boundary,
        test_v5_38_7_trace_matrix_preserves_build_and_lower_boundaries,
        test_v5_38_7_trace_matrix_preserves_runtime_boundaries,
        test_v5_38_7_trace_matrix_points_to_boundary_freeze_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.38.7 uphill answer consumption trace matrix")


if __name__ == "__main__":
    run_all_tests()