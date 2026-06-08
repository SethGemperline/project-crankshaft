from __future__ import annotations

from objective_agent_phase1_stage_trace_audit_checkpoint import (
    EXPECTED_PHASE1_STAGE_TRACE_ORDER,
    OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_VERSION,
    run_phase1_stage_trace_audit_checkpoint,
    validate_phase1_stage_trace_audit_checkpoint_report,
)


def _records_by_stage(report):
    return {record.stage_id: record for record in report.audit_records}


def test_v5_39_2_stage_trace_audit_checkpoint_passes():
    report = run_phase1_stage_trace_audit_checkpoint()
    validation = validate_phase1_stage_trace_audit_checkpoint_report(report)

    assert report.version == (
        OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_PHASE1_STAGE_TRACE_AUDIT_CHECKPOINT_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_39_2_stage_trace_audit_uses_v5_39_1_source():
    report = run_phase1_stage_trace_audit_checkpoint()

    assert report.source_checkpoint_passed is True
    assert report.source_checkpoint_status == (
        "phase1_backbone_integration_checkpoint_passed"
    )


def test_v5_39_2_stage_trace_audit_confirms_stage_order():
    report = run_phase1_stage_trace_audit_checkpoint()

    assert report.stage_order_valid is True
    assert report.stage_ids_distinct is True
    assert report.audited_stage_count == 5
    assert report.expected_stage_count == 5

    observed_order = [record.stage_id for record in report.audit_records]

    assert observed_order == EXPECTED_PHASE1_STAGE_TRACE_ORDER


def test_v5_39_2_stage_trace_audit_confirms_trace_fields_present():
    report = run_phase1_stage_trace_audit_checkpoint()

    assert report.all_stage_trace_fields_present is True

    for record in report.audit_records:
        assert record.has_stage_label is True
        assert record.has_boundary_version is True
        assert record.has_boundary_status is True
        assert record.has_expected_boundary_action is True
        assert record.has_expected_next_boundary is True


def test_v5_39_2_stage_trace_audit_confirms_actions_and_handoffs():
    report = run_phase1_stage_trace_audit_checkpoint()

    assert report.all_boundary_actions_match_expected is True
    assert report.all_next_boundaries_match_expected is True
    assert report.all_stage_action_flags_match_expected is True

    for record in report.audit_records:
        assert record.boundary_action_matches_expected is True
        assert record.next_boundary_matches_expected is True
        assert record.action_flags_match_stage is True


def test_v5_39_2_stage_trace_audit_confirms_each_stage_action():
    report = run_phase1_stage_trace_audit_checkpoint()
    records = _records_by_stage(report)

    packet = records["v5_34_provider_child_answer_packet"]
    consumption_completion = records[
        "v5_35_provider_consumption_exact_completion"
    ]
    readiness = records["v5_36_provider_prerequisite_readiness_rollup"]
    build = records["v5_37_uphill_answer_build"]
    parent_consumption = records["v5_38_immediate_parent_uphill_consumption"]

    assert packet.creates_child_answer_packet is True
    assert packet.consumes_child_answers is False

    assert consumption_completion.consumes_child_answers is True
    assert consumption_completion.completes_child_question_prerequisites is True
    assert consumption_completion.rolls_prerequisite_readiness is False

    assert readiness.rolls_prerequisite_readiness is True
    assert readiness.builds_uphill_answer is False

    assert build.builds_uphill_answer is True
    assert build.consumes_uphill_answer_at_parent is False

    assert parent_consumption.consumes_uphill_answer_at_parent is True
    assert parent_consumption.creates_parent_consumption_record is True


def test_v5_39_2_stage_trace_audit_detects_no_shortcut_or_phase2_behavior():
    report = run_phase1_stage_trace_audit_checkpoint()

    assert report.no_shortcut_mutations_detected is True
    assert report.phase2_behavior_remains_closed is True

    for record in report.audit_records:
        assert record.preserves_no_shortcut_boundary is True
        assert record.preserves_phase2_closed_boundary is True


def test_v5_39_2_stage_trace_audit_is_checkpoint_only():
    report = run_phase1_stage_trace_audit_checkpoint()

    assert report.audits_stage_trace_schema is True
    assert report.audits_stage_order is True
    assert report.audits_stage_boundaries is True
    assert report.verifies_gate_2_only is True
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


def test_v5_39_2_stage_trace_audit_points_to_gate_3_next():
    report = run_phase1_stage_trace_audit_checkpoint()

    assert report.metadata["next_milestone"] == (
        "V5.39.3 partial-completion audit checkpoint"
    )


def run_all_tests():
    tests = [
        test_v5_39_2_stage_trace_audit_checkpoint_passes,
        test_v5_39_2_stage_trace_audit_uses_v5_39_1_source,
        test_v5_39_2_stage_trace_audit_confirms_stage_order,
        test_v5_39_2_stage_trace_audit_confirms_trace_fields_present,
        test_v5_39_2_stage_trace_audit_confirms_actions_and_handoffs,
        test_v5_39_2_stage_trace_audit_confirms_each_stage_action,
        test_v5_39_2_stage_trace_audit_detects_no_shortcut_or_phase2_behavior,
        test_v5_39_2_stage_trace_audit_is_checkpoint_only,
        test_v5_39_2_stage_trace_audit_points_to_gate_3_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.39.2 phase1 stage trace audit checkpoint")


if __name__ == "__main__":
    run_all_tests()