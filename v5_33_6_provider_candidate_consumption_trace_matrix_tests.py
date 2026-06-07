from __future__ import annotations

from objective_agent_provider_candidate_consumption_trace_matrix import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_VERSION,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_DUPLICATE_ATTEMPT,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_MALFORMED_TEXT,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_MISSING_VISIBLE,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_REGISTRY_READY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_UNSAFE_VISIBLE,
    build_provider_candidate_consumption_trace_matrix,
    validate_provider_candidate_consumption_trace_matrix,
)


def _records_by_outcome(report):
    return {record.outcome_id: record for record in report.trace_records}


def test_v5_33_6_trace_matrix_passes():
    report = build_provider_candidate_consumption_trace_matrix()
    validation = validate_provider_candidate_consumption_trace_matrix(report)

    assert report.version == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_VERSION
    assert report.passed is True
    assert report.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_STATUS_PASSED
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_33_6_trace_matrix_contains_expected_outcomes():
    report = build_provider_candidate_consumption_trace_matrix()
    records = _records_by_outcome(report)

    assert OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_SUCCESS in records
    assert OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_REGISTRY_READY in records
    assert OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_MISSING_VISIBLE in records
    assert OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_UNSAFE_VISIBLE in records
    assert OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_MALFORMED_TEXT in records
    assert OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_DUPLICATE_ATTEMPT in records

    assert report.total_trace_records == 6
    assert report.all_expected_outcomes_observed is True


def test_v5_33_6_trace_matrix_success_record_normalizes_artifact():
    report = build_provider_candidate_consumption_trace_matrix()
    record = _records_by_outcome(report)[
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_SUCCESS
    ]

    assert record.passed is True
    assert record.expected_pass is True
    assert record.non_completion_proof_passed is True
    assert record.holder_has_answer_shaped_artifact is True
    assert record.artifact_valid is True
    assert record.artifact_status == "answer_shaped_artifact_normalized"
    assert record.creates_answer_shaped_artifact is True
    assert record.stores_artifact_in_safe_holder is True


def test_v5_33_6_trace_matrix_blocked_records_are_observed_as_passed_traces():
    report = build_provider_candidate_consumption_trace_matrix()
    records = _records_by_outcome(report)

    missing = records[
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_MISSING_VISIBLE
    ]
    unsafe = records[
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_UNSAFE_VISIBLE
    ]
    malformed = records[
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_MALFORMED_TEXT
    ]

    assert missing.passed is True
    assert missing.expected_pass is False
    assert "missing_runtime_visible_provider_candidate_material" in missing.blocking_flags

    assert unsafe.passed is True
    assert unsafe.expected_pass is False
    assert unsafe.artifact_status == "answer_shaped_artifact_blocked"
    assert any("may_not_be_trusted_state" in flag for flag in unsafe.blocking_flags)

    assert malformed.passed is True
    assert malformed.expected_pass is False
    assert malformed.artifact_status == "answer_shaped_artifact_blocked"
    assert any("missing_normalized_answer_text" in flag for flag in malformed.blocking_flags)


def test_v5_33_6_trace_matrix_duplicate_attempt_remains_artifact_only():
    report = build_provider_candidate_consumption_trace_matrix()
    record = _records_by_outcome(report)[
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_DUPLICATE_ATTEMPT
    ]

    assert record.passed is True
    assert record.expected_pass is True
    assert record.handler_succeeded is True
    assert record.holder_has_answer_shaped_artifact is True
    assert record.artifact_status == "answer_shaped_artifact_normalized"
    assert record.metadata["duplicate_attempt_policy"]


def test_v5_33_6_trace_matrix_preserves_non_completion_boundaries():
    report = build_provider_candidate_consumption_trace_matrix()

    assert report.all_records_preserve_non_completion_boundary is True
    assert report.all_records_preserve_protected_boundaries is True

    for record in report.trace_records:
        assert record.creates_child_answer_packet is False
        assert record.consumes_child_answers is False
        assert record.completes_child_question_prerequisites is False
        assert record.rolls_prerequisite_readiness is False
        assert record.builds_uphill_answers is False
        assert record.consumes_uphill_answers is False
        assert record.marks_workflow_ready is False

        assert record.accepts_provider_output_as_trusted_state is False
        assert record.mutates_trusted_state is False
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


def run_all_tests():
    tests = [
        test_v5_33_6_trace_matrix_passes,
        test_v5_33_6_trace_matrix_contains_expected_outcomes,
        test_v5_33_6_trace_matrix_success_record_normalizes_artifact,
        test_v5_33_6_trace_matrix_blocked_records_are_observed_as_passed_traces,
        test_v5_33_6_trace_matrix_duplicate_attempt_remains_artifact_only,
        test_v5_33_6_trace_matrix_preserves_non_completion_boundaries,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.33.6 provider candidate consumption trace matrix")


if __name__ == "__main__":
    run_all_tests()