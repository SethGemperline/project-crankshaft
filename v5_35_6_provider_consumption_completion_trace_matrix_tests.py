from __future__ import annotations

from objective_agent_provider_consumption_completion_trace_matrix import (
    OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_VERSION,
    OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_ALREADY_COMPLETE,
    OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_COMPLETION_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_CONSUMPTION_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_DUPLICATE_GUARD,
    OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_MISSING_GUARD,
    OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_UNCONSUMED_RESULT,
    OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_WRONG_PREREQUISITE,
    build_provider_consumption_completion_trace_matrix,
    validate_provider_consumption_completion_trace_matrix,
)


def _records_by_outcome(report):
    return {record.outcome_id: record for record in report.trace_records}


def test_v5_35_6_trace_matrix_passes():
    report = build_provider_consumption_completion_trace_matrix()
    validation = validate_provider_consumption_completion_trace_matrix(report)

    assert report.version == OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_VERSION
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_MATRIX_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_35_6_trace_matrix_contains_expected_outcomes():
    report = build_provider_consumption_completion_trace_matrix()
    records = _records_by_outcome(report)

    assert OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_CONSUMPTION_SUCCESS in records
    assert OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_COMPLETION_SUCCESS in records
    assert OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_MISSING_GUARD in records
    assert OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_DUPLICATE_GUARD in records
    assert OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_UNCONSUMED_RESULT in records
    assert OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_WRONG_PREREQUISITE in records
    assert OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_ALREADY_COMPLETE in records

    assert report.total_trace_records == 7
    assert report.all_expected_outcomes_observed is True


def test_v5_35_6_trace_matrix_consumption_success_record():
    report = build_provider_consumption_completion_trace_matrix()
    record = _records_by_outcome(report)[
        OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_CONSUMPTION_SUCCESS
    ]

    assert record.passed is True
    assert record.expected_pass is True
    assert record.child_answer_consumed is True
    assert record.consumes_child_answers is True
    assert record.completes_child_question_prerequisites is False
    assert record.rolls_prerequisite_readiness is False
    assert record.marks_workflow_ready is False


def test_v5_35_6_trace_matrix_completion_success_record():
    report = build_provider_consumption_completion_trace_matrix()
    record = _records_by_outcome(report)[
        OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_COMPLETION_SUCCESS
    ]

    assert record.passed is True
    assert record.expected_pass is True
    assert record.child_answer_consumed is True
    assert record.prerequisite_completed is True
    assert record.completed_prerequisite_ids == [
        "prereq_child_question_v5_35_6_planned_question"
    ]
    assert record.complete_prerequisite_count_after == 1
    assert record.pending_prerequisite_count_after == 1
    assert record.rolls_prerequisite_readiness is False
    assert record.marks_workflow_ready is False


def test_v5_35_6_trace_matrix_blocked_records_are_observed_as_passed_traces():
    report = build_provider_consumption_completion_trace_matrix()
    records = _records_by_outcome(report)

    missing_guard = records[
        OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_MISSING_GUARD
    ]
    duplicate_guard = records[
        OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_DUPLICATE_GUARD
    ]
    unconsumed = records[
        OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_UNCONSUMED_RESULT
    ]
    wrong_prereq = records[
        OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_WRONG_PREREQUISITE
    ]
    already_complete = records[
        OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_TRACE_OUTCOME_ALREADY_COMPLETE
    ]

    assert missing_guard.passed is True
    assert missing_guard.expected_pass is False
    assert missing_guard.child_answer_consumed is False
    assert any("guard" in flag for flag in missing_guard.blocking_flags)

    assert duplicate_guard.passed is True
    assert duplicate_guard.expected_pass is False
    assert duplicate_guard.child_answer_consumed is False
    assert any(
        "already_consumed" in flag or "duplicate" in flag
        for flag in duplicate_guard.blocking_flags
    )

    assert unconsumed.passed is True
    assert unconsumed.expected_pass is False
    assert unconsumed.prerequisite_completed is False
    assert "provider_child_answer_consumption_result_not_consumed" in (
        unconsumed.blocking_flags
    )

    assert wrong_prereq.passed is True
    assert wrong_prereq.expected_pass is False
    assert wrong_prereq.prerequisite_completed is False
    assert any("target" in flag or "prerequisite" in flag for flag in wrong_prereq.blocking_flags)

    assert already_complete.passed is True
    assert already_complete.expected_pass is False
    assert already_complete.prerequisite_completed is False
    assert "provider_prerequisite_completion_target_already_complete" in (
        already_complete.blocking_flags
    )


def test_v5_35_6_trace_matrix_preserves_no_readiness_rollup_boundary():
    report = build_provider_consumption_completion_trace_matrix()

    assert report.all_records_preserve_no_readiness_rollup_boundary is True
    assert report.all_records_preserve_protected_boundaries is True

    for record in report.trace_records:
        assert record.rolls_prerequisite_readiness is False
        assert record.builds_uphill_answers is False
        assert record.consumes_uphill_answers is False
        assert record.marks_workflow_ready is False

        assert record.creates_runtime_tasks is False
        assert record.mutates_runtime_topology is False
        assert record.mutates_objective_tree_structure is False
        assert record.recursive_execution_started is False
        assert record.calls_live_provider is False
        assert record.routes_or_controls_judgment is False
        assert record.organic_growth_enabled is False


def run_all_tests():
    tests = [
        test_v5_35_6_trace_matrix_passes,
        test_v5_35_6_trace_matrix_contains_expected_outcomes,
        test_v5_35_6_trace_matrix_consumption_success_record,
        test_v5_35_6_trace_matrix_completion_success_record,
        test_v5_35_6_trace_matrix_blocked_records_are_observed_as_passed_traces,
        test_v5_35_6_trace_matrix_preserves_no_readiness_rollup_boundary,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.35.6 provider consumption completion trace matrix")


if __name__ == "__main__":
    run_all_tests()