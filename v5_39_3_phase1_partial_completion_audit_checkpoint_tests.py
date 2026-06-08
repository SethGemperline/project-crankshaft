from __future__ import annotations

from objective_agent_phase1_partial_completion_audit_checkpoint import (
    OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_VERSION,
    run_phase1_partial_completion_audit_checkpoint,
    validate_phase1_partial_completion_audit_checkpoint_report,
)


def _records_by_stage(report):
    return {record.stage_id: record for record in report.audit_records}


def test_v5_39_3_partial_completion_audit_checkpoint_passes():
    report = run_phase1_partial_completion_audit_checkpoint()
    validation = validate_phase1_partial_completion_audit_checkpoint_report(report)

    assert report.version == (
        OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_PHASE1_PARTIAL_COMPLETION_AUDIT_CHECKPOINT_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_39_3_partial_completion_audit_uses_v5_39_2_source():
    report = run_phase1_partial_completion_audit_checkpoint()

    assert report.source_audit_passed is True
    assert report.source_audit_status == (
        "phase1_stage_trace_audit_checkpoint_passed"
    )


def test_v5_39_3_partial_completion_audit_confirms_stage_count():
    report = run_phase1_partial_completion_audit_checkpoint()

    assert report.audited_stage_count == 5
    assert report.expected_stage_count == 5
    assert report.passed_audit_count == 5
    assert report.blocked_audit_count == 0


def test_v5_39_3_partial_completion_audit_confirms_each_stage_boundary():
    report = run_phase1_partial_completion_audit_checkpoint()

    assert report.packet_stage_remains_packet_only is True
    assert report.consumption_completion_stage_does_not_roll_readiness is True
    assert report.readiness_stage_does_not_build_uphill is True
    assert report.uphill_build_stage_does_not_consume_uphill is True
    assert (
        report.uphill_consumption_stage_does_not_complete_parent_or_workflow
        is True
    )


def test_v5_39_3_partial_completion_audit_confirms_packet_stage_is_packet_only():
    report = run_phase1_partial_completion_audit_checkpoint()
    record = _records_by_stage(report)["v5_34_provider_child_answer_packet"]

    assert record.audit_passed is True
    assert record.expected_partial_action == "packet_only"
    assert record.allowed_action_observed is True

    assert record.incorrectly_claims_child_answer_consumption is False
    assert record.incorrectly_claims_prerequisite_completion is False
    assert record.incorrectly_claims_readiness_rollup is False
    assert record.incorrectly_claims_uphill_build is False
    assert record.incorrectly_claims_uphill_consumption is False
    assert record.incorrectly_claims_parent_consumption_record is False


def test_v5_39_3_partial_completion_audit_confirms_consumption_stage_stops_before_rollup():
    report = run_phase1_partial_completion_audit_checkpoint()
    record = _records_by_stage(report)[
        "v5_35_provider_consumption_exact_completion"
    ]

    assert record.audit_passed is True
    assert record.expected_partial_action == (
        "consume_child_answer_and_complete_exact_prerequisite"
    )
    assert record.allowed_action_observed is True

    assert record.incorrectly_claims_readiness_rollup is False
    assert record.incorrectly_claims_uphill_build is False
    assert record.incorrectly_claims_uphill_consumption is False
    assert record.incorrectly_claims_parent_consumption_record is False


def test_v5_39_3_partial_completion_audit_confirms_readiness_stage_stops_before_uphill():
    report = run_phase1_partial_completion_audit_checkpoint()
    record = _records_by_stage(report)[
        "v5_36_provider_prerequisite_readiness_rollup"
    ]

    assert record.audit_passed is True
    assert record.expected_partial_action == "roll_prerequisite_readiness_only"
    assert record.allowed_action_observed is True

    assert record.incorrectly_claims_uphill_build is False
    assert record.incorrectly_claims_uphill_consumption is False
    assert record.incorrectly_claims_parent_consumption_record is False


def test_v5_39_3_partial_completion_audit_confirms_uphill_build_stops_before_consumption():
    report = run_phase1_partial_completion_audit_checkpoint()
    record = _records_by_stage(report)["v5_37_uphill_answer_build"]

    assert record.audit_passed is True
    assert record.expected_partial_action == "build_uphill_packet_only"
    assert record.allowed_action_observed is True

    assert record.incorrectly_claims_uphill_consumption is False
    assert record.incorrectly_claims_parent_consumption_record is False
    assert record.incorrectly_claims_parent_or_root_completion is False
    assert record.incorrectly_claims_workflow_ready is False


def test_v5_39_3_partial_completion_audit_confirms_parent_consumption_stops_before_completion():
    report = run_phase1_partial_completion_audit_checkpoint()
    record = _records_by_stage(report)[
        "v5_38_immediate_parent_uphill_consumption"
    ]

    assert record.audit_passed is True
    assert record.expected_partial_action == (
        "consume_uphill_and_create_parent_consumption_record"
    )
    assert record.allowed_action_observed is True

    assert record.incorrectly_claims_parent_or_root_completion is False
    assert record.incorrectly_claims_workflow_ready is False


def test_v5_39_3_partial_completion_audit_confirms_no_downstream_claims():
    report = run_phase1_partial_completion_audit_checkpoint()

    assert report.all_partial_completion_boundaries_preserved is True
    assert report.no_downstream_boundary_claims_detected is True
    assert report.no_parent_root_completion_detected is True
    assert report.no_workflow_ready_shortcut_detected is True
    assert report.phase2_behavior_remains_closed is True

    for record in report.audit_records:
        assert record.preserves_partial_completion_boundary is True
        assert record.preserves_downstream_boundaries is True
        assert record.preserves_phase2_closed_boundary is True


def test_v5_39_3_partial_completion_audit_is_checkpoint_only():
    report = run_phase1_partial_completion_audit_checkpoint()

    assert report.audits_partial_completion_boundaries is True
    assert report.audits_downstream_boundary_claims is True
    assert report.verifies_gate_3_only is True
    assert report.checkpoint_only is True

    assert report.starts_phase2 is False
    assert report.implements_new_feature_behavior is False
    assert report.marks_parent_or_root_complete is False
    assert report.marks_workflow_ready is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.runs_runtime_loop is False
    assert report.recursive_execution_started is False
    assert report.calls_live_provider is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False


def test_v5_39_3_partial_completion_audit_points_to_gate_4_next():
    report = run_phase1_partial_completion_audit_checkpoint()

    assert report.metadata["next_milestone"] == (
        "V5.39.4 AJ-compatible trace schema checkpoint"
    )


def run_all_tests():
    tests = [
        test_v5_39_3_partial_completion_audit_checkpoint_passes,
        test_v5_39_3_partial_completion_audit_uses_v5_39_2_source,
        test_v5_39_3_partial_completion_audit_confirms_stage_count,
        test_v5_39_3_partial_completion_audit_confirms_each_stage_boundary,
        test_v5_39_3_partial_completion_audit_confirms_packet_stage_is_packet_only,
        test_v5_39_3_partial_completion_audit_confirms_consumption_stage_stops_before_rollup,
        test_v5_39_3_partial_completion_audit_confirms_readiness_stage_stops_before_uphill,
        test_v5_39_3_partial_completion_audit_confirms_uphill_build_stops_before_consumption,
        test_v5_39_3_partial_completion_audit_confirms_parent_consumption_stops_before_completion,
        test_v5_39_3_partial_completion_audit_confirms_no_downstream_claims,
        test_v5_39_3_partial_completion_audit_is_checkpoint_only,
        test_v5_39_3_partial_completion_audit_points_to_gate_4_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.39.3 phase1 partial-completion audit checkpoint")


if __name__ == "__main__":
    run_all_tests()