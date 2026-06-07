from __future__ import annotations

from objective_agent_provider_answer_packet_trace_matrix import (
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_VERSION,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_DUPLICATE_ATTEMPT,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_INVALID_BINDING,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_MALFORMED_PACKET,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_MISSING_BINDING,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_SHAPE_VALID,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_SUCCESS,
    build_provider_child_answer_packet_trace_matrix,
    validate_provider_child_answer_packet_trace_matrix,
)


def _records_by_outcome(report):
    return {record.outcome_id: record for record in report.trace_records}


def test_v5_34_6_packet_trace_matrix_passes():
    report = build_provider_child_answer_packet_trace_matrix()
    validation = validate_provider_child_answer_packet_trace_matrix(report)

    assert report.version == OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_VERSION
    assert report.passed is True
    assert report.status == OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_MATRIX_STATUS_PASSED
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_34_6_packet_trace_matrix_contains_expected_outcomes():
    report = build_provider_child_answer_packet_trace_matrix()
    records = _records_by_outcome(report)

    assert OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_SUCCESS in records
    assert OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_SHAPE_VALID in records
    assert OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_MISSING_BINDING in records
    assert OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_INVALID_BINDING in records
    assert OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_MALFORMED_PACKET in records
    assert OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_DUPLICATE_ATTEMPT in records

    assert report.total_trace_records == 6
    assert report.all_expected_outcomes_observed is True


def test_v5_34_6_packet_trace_matrix_success_record_builds_packet():
    report = build_provider_child_answer_packet_trace_matrix()
    record = _records_by_outcome(report)[
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_SUCCESS
    ]

    assert record.passed is True
    assert record.expected_pass is True
    assert record.handler_succeeded is True
    assert record.holder_has_child_answer_packet is True
    assert record.packet_status == "downhill_answer_packet_built"
    assert record.packet_shape_valid is True
    assert record.creates_child_answer_packet is True
    assert record.stores_child_answer_packet_in_safe_holder is True


def test_v5_34_6_packet_trace_matrix_shape_success_record_validates_shape_only():
    report = build_provider_child_answer_packet_trace_matrix()
    record = _records_by_outcome(report)[
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_SHAPE_VALID
    ]

    assert record.passed is True
    assert record.expected_pass is True
    assert record.packet_shape_valid is True
    assert record.packet_shape_status == "provider_child_answer_packet_shape_valid"
    assert record.creates_child_answer_packet is False


def test_v5_34_6_packet_trace_matrix_blocked_records_are_observed_as_passed_traces():
    report = build_provider_child_answer_packet_trace_matrix()
    records = _records_by_outcome(report)

    missing = records[
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_MISSING_BINDING
    ]
    invalid = records[
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_INVALID_BINDING
    ]
    malformed = records[
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_MALFORMED_PACKET
    ]

    assert missing.passed is True
    assert missing.expected_pass is False
    assert "missing_provider_answer_ref_binding" in missing.blocking_flags
    assert missing.holder_has_child_answer_packet is False

    assert invalid.passed is True
    assert invalid.expected_pass is False
    assert any("question_ref" in flag for flag in invalid.blocking_flags)
    assert invalid.holder_has_child_answer_packet is False

    assert malformed.passed is True
    assert malformed.expected_pass is False
    assert malformed.packet_shape_status == "provider_child_answer_packet_shape_blocked"
    assert any("answer_direction" in flag for flag in malformed.blocking_flags)


def test_v5_34_6_packet_trace_matrix_duplicate_attempt_remains_packet_only():
    report = build_provider_child_answer_packet_trace_matrix()
    record = _records_by_outcome(report)[
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_TRACE_OUTCOME_DUPLICATE_ATTEMPT
    ]

    assert record.passed is True
    assert record.expected_pass is True
    assert record.handler_succeeded is True
    assert record.holder_has_child_answer_packet is True
    assert record.packet_status == "downhill_answer_packet_built"
    assert record.creates_child_answer_packet is True
    assert record.metadata["duplicate_attempt_policy"]


def test_v5_34_6_packet_trace_matrix_preserves_non_consumption_boundaries():
    report = build_provider_child_answer_packet_trace_matrix()

    assert report.all_records_preserve_non_consumption_boundary is True
    assert report.all_records_preserve_protected_boundaries is True

    for record in report.trace_records:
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
        test_v5_34_6_packet_trace_matrix_passes,
        test_v5_34_6_packet_trace_matrix_contains_expected_outcomes,
        test_v5_34_6_packet_trace_matrix_success_record_builds_packet,
        test_v5_34_6_packet_trace_matrix_shape_success_record_validates_shape_only,
        test_v5_34_6_packet_trace_matrix_blocked_records_are_observed_as_passed_traces,
        test_v5_34_6_packet_trace_matrix_duplicate_attempt_remains_packet_only,
        test_v5_34_6_packet_trace_matrix_preserves_non_consumption_boundaries,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.34.6 child-answer packet trace matrix")


if __name__ == "__main__":
    run_all_tests()