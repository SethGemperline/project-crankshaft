from __future__ import annotations

from objective_agent_provider_prerequisite_readiness_trace_matrix import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_VERSION,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_EXECUTOR_PROOF,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_MISSING_COMPLETION,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_MISSING_CONTRACT,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_NON_UPHILL,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_REGISTRY_ADAPTER,
    build_provider_prerequisite_readiness_trace_matrix,
    validate_provider_prerequisite_readiness_trace_matrix,
)


def _records_by_outcome(report):
    return {record.outcome_id: record for record in report.trace_records}


def test_v5_36_6_trace_matrix_passes():
    report = build_provider_prerequisite_readiness_trace_matrix()
    validation = validate_provider_prerequisite_readiness_trace_matrix(report)

    assert report.version == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_MATRIX_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_36_6_trace_matrix_contains_expected_outcomes():
    report = build_provider_prerequisite_readiness_trace_matrix()
    records = _records_by_outcome(report)

    assert OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_REGISTRY_ADAPTER in records
    assert OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_EXECUTOR_PROOF in records
    assert OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_NON_UPHILL in records
    assert OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_MISSING_COMPLETION in records
    assert OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_MISSING_CONTRACT in records

    assert report.total_trace_records == 5
    assert report.all_expected_outcomes_observed is True


def test_v5_36_6_trace_matrix_registry_adapter_record():
    report = build_provider_prerequisite_readiness_trace_matrix()
    record = _records_by_outcome(report)[
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_REGISTRY_ADAPTER
    ]

    assert record.passed is True
    assert record.expected_pass is True
    assert record.registry_adapter_ready is True
    assert record.rolls_prerequisite_readiness is False
    assert record.mutates_workflow is False


def test_v5_36_6_trace_matrix_executor_success_record():
    report = build_provider_prerequisite_readiness_trace_matrix()
    record = _records_by_outcome(report)[
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_EXECUTOR_PROOF
    ]

    assert record.passed is True
    assert record.expected_pass is True
    assert record.executor_proof_passed is True
    assert record.rolls_prerequisite_readiness is True
    assert record.mutates_workflow is True
    assert record.complete_prerequisite_count_after_rollup == 1
    assert record.pending_prerequisite_count_after_rollup == 1


def test_v5_36_6_trace_matrix_non_uphill_record():
    report = build_provider_prerequisite_readiness_trace_matrix()
    record = _records_by_outcome(report)[
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_NON_UPHILL
    ]

    assert record.passed is True
    assert record.expected_pass is True
    assert record.non_uphill_proof_passed is True
    assert record.rolls_prerequisite_readiness is True
    assert record.builds_uphill_answers is False
    assert record.consumes_uphill_answers is False
    assert record.marks_workflow_ready is False


def test_v5_36_6_trace_matrix_blocked_records_are_observed_as_passed_traces():
    report = build_provider_prerequisite_readiness_trace_matrix()
    records = _records_by_outcome(report)

    missing_completion = records[
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_MISSING_COMPLETION
    ]
    missing_contract = records[
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_TRACE_OUTCOME_MISSING_CONTRACT
    ]

    assert missing_completion.passed is True
    assert missing_completion.expected_pass is False
    assert missing_completion.contract_built is False
    assert "missing_provider_prerequisite_completion_result" in (
        missing_completion.blocking_flags
    )

    assert missing_contract.passed is True
    assert missing_contract.expected_pass is False
    assert missing_contract.handler_rolled_up is False
    assert "missing_provider_prerequisite_readiness_rollup_contract" in (
        missing_contract.blocking_flags
    )


def test_v5_36_6_trace_matrix_preserves_no_uphill_boundary():
    report = build_provider_prerequisite_readiness_trace_matrix()

    assert report.all_records_preserve_no_uphill_boundary is True
    assert report.all_records_preserve_runtime_boundaries is True

    for record in report.trace_records:
        assert record.consumes_child_answers is False
        assert record.completes_child_question_prerequisites is False
        assert record.builds_uphill_answers is False
        assert record.consumes_uphill_answers is False
        assert record.marks_workflow_ready is False


def test_v5_36_6_trace_matrix_preserves_runtime_boundaries():
    report = build_provider_prerequisite_readiness_trace_matrix()

    for record in report.trace_records:
        assert record.scans_runtime_state is False
        assert record.chooses_next_step is False
        assert record.runs_loop is False
        assert record.mutates_agent_registry is False
        assert record.mutates_leaf_registry is False
        assert record.mutates_node_metadata is False
        assert record.creates_runtime_tasks is False
        assert record.mutates_runtime_topology is False
        assert record.mutates_objective_tree_structure is False
        assert record.recursive_execution_started is False
        assert record.calls_live_provider is False
        assert record.routes_or_controls_judgment is False
        assert record.organic_growth_enabled is False


def test_v5_36_6_trace_matrix_points_to_boundary_freeze_next():
    report = build_provider_prerequisite_readiness_trace_matrix()

    assert report.metadata["next_milestone"] == (
        "V5.36.7 provider readiness rollup boundary freeze"
    )


def run_all_tests():
    tests = [
        test_v5_36_6_trace_matrix_passes,
        test_v5_36_6_trace_matrix_contains_expected_outcomes,
        test_v5_36_6_trace_matrix_registry_adapter_record,
        test_v5_36_6_trace_matrix_executor_success_record,
        test_v5_36_6_trace_matrix_non_uphill_record,
        test_v5_36_6_trace_matrix_blocked_records_are_observed_as_passed_traces,
        test_v5_36_6_trace_matrix_preserves_no_uphill_boundary,
        test_v5_36_6_trace_matrix_preserves_runtime_boundaries,
        test_v5_36_6_trace_matrix_points_to_boundary_freeze_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.36.6 provider prerequisite readiness trace matrix")


if __name__ == "__main__":
    run_all_tests()