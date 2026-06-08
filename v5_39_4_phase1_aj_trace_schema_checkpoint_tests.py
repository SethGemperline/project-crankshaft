from __future__ import annotations

from objective_agent_phase1_aj_trace_schema_checkpoint import (
    OBJECTIVE_AGENT_PHASE1_AJ_TRACE_RECORD_KIND,
    OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_VERSION,
    REQUIRED_AJ_TRACE_SCHEMA_FIELDS,
    run_phase1_aj_trace_schema_checkpoint,
    validate_phase1_aj_trace_schema_checkpoint_report,
)


def test_v5_39_4_aj_trace_schema_checkpoint_passes():
    report = run_phase1_aj_trace_schema_checkpoint()
    validation = validate_phase1_aj_trace_schema_checkpoint_report(report)

    assert report.version == OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_VERSION
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_PHASE1_AJ_TRACE_SCHEMA_CHECKPOINT_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_39_4_aj_trace_schema_uses_v5_39_3_source():
    report = run_phase1_aj_trace_schema_checkpoint()

    assert report.source_checkpoint_passed is True
    assert report.source_checkpoint_status == (
        "phase1_partial_completion_audit_checkpoint_passed"
    )


def test_v5_39_4_aj_trace_schema_confirms_trace_count():
    report = run_phase1_aj_trace_schema_checkpoint()

    assert report.trace_record_count == 5
    assert report.expected_trace_record_count == 5
    assert report.aj_compatible_trace_count == 5
    assert report.blocked_trace_count == 0


def test_v5_39_4_aj_trace_schema_exposes_required_fields():
    report = run_phase1_aj_trace_schema_checkpoint()

    assert report.required_schema_fields == REQUIRED_AJ_TRACE_SCHEMA_FIELDS
    assert report.all_trace_records_have_required_schema is True

    for trace in report.trace_records:
        payload = trace.to_dict()

        for field_name in REQUIRED_AJ_TRACE_SCHEMA_FIELDS:
            assert field_name in payload

        assert trace.schema_fields_present is True
        assert trace.trace_kind == OBJECTIVE_AGENT_PHASE1_AJ_TRACE_RECORD_KIND
        assert trace.trace_id
        assert trace.stage_id
        assert trace.audited_boundary
        assert trace.expected_partial_action


def test_v5_39_4_aj_trace_schema_marks_records_compatible():
    report = run_phase1_aj_trace_schema_checkpoint()

    assert report.all_trace_records_are_aj_compatible is True
    assert report.all_trace_records_are_passive_review_only is True

    for trace in report.trace_records:
        assert trace.aj_review_compatible is True
        assert trace.schema_is_passive_review_only is True
        assert trace.observed_passed is True
        assert trace.allowed_action_observed is True
        assert trace.preserves_partial_completion_boundary is True
        assert trace.preserves_downstream_boundaries is True
        assert trace.preserves_phase2_closed_boundary is True


def test_v5_39_4_aj_trace_schema_does_not_invoke_judgment():
    report = run_phase1_aj_trace_schema_checkpoint()

    assert report.no_judgment_routing_detected is True
    assert report.no_judgment_call_detected is True
    assert report.no_judgment_mutation_allowed is True

    assert report.routes_or_controls_judgment is False
    assert report.judgment_called is False
    assert report.judgment_mutation_allowed is False

    for trace in report.trace_records:
        assert trace.routes_or_controls_judgment is False
        assert trace.judgment_called is False
        assert trace.judgment_mutation_allowed is False


def test_v5_39_4_aj_trace_schema_keeps_phase2_closed():
    report = run_phase1_aj_trace_schema_checkpoint()

    assert report.all_trace_records_preserve_phase2_closed_boundary is True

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
    assert report.organic_growth_enabled is False


def test_v5_39_4_aj_trace_schema_is_checkpoint_only():
    report = run_phase1_aj_trace_schema_checkpoint()

    assert report.verifies_aj_compatible_trace_schema is True
    assert report.verifies_passive_review_shape_only is True
    assert report.verifies_gate_4_only is True
    assert report.checkpoint_only is True


def test_v5_39_4_aj_trace_schema_points_to_gate_5_next():
    report = run_phase1_aj_trace_schema_checkpoint()

    assert report.metadata["next_milestone"] == (
        "V5.39.5 smoke-provider-isolation checkpoint"
    )


def run_all_tests():
    tests = [
        test_v5_39_4_aj_trace_schema_checkpoint_passes,
        test_v5_39_4_aj_trace_schema_uses_v5_39_3_source,
        test_v5_39_4_aj_trace_schema_confirms_trace_count,
        test_v5_39_4_aj_trace_schema_exposes_required_fields,
        test_v5_39_4_aj_trace_schema_marks_records_compatible,
        test_v5_39_4_aj_trace_schema_does_not_invoke_judgment,
        test_v5_39_4_aj_trace_schema_keeps_phase2_closed,
        test_v5_39_4_aj_trace_schema_is_checkpoint_only,
        test_v5_39_4_aj_trace_schema_points_to_gate_5_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.39.4 phase1 AJ-compatible trace schema checkpoint")


if __name__ == "__main__":
    run_all_tests()