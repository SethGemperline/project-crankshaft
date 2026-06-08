from __future__ import annotations

from objective_agent_phase1_smoke_provider_isolation_checkpoint import (
    OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_VERSION,
    run_phase1_smoke_provider_isolation_checkpoint,
    validate_phase1_smoke_provider_isolation_checkpoint_report,
)


def test_v5_39_5_smoke_provider_isolation_checkpoint_passes():
    report = run_phase1_smoke_provider_isolation_checkpoint()
    validation = validate_phase1_smoke_provider_isolation_checkpoint_report(report)

    assert report.version == (
        OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_PHASE1_SMOKE_PROVIDER_ISOLATION_CHECKPOINT_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_39_5_smoke_provider_isolation_uses_v5_39_4_source():
    report = run_phase1_smoke_provider_isolation_checkpoint()

    assert report.source_checkpoint_passed is True
    assert report.source_checkpoint_status == (
        "phase1_aj_trace_schema_checkpoint_passed"
    )


def test_v5_39_5_smoke_provider_isolation_confirms_record_count():
    report = run_phase1_smoke_provider_isolation_checkpoint()

    assert report.isolation_record_count == 5
    assert report.expected_isolation_record_count == 5
    assert report.passed_isolation_count == 5
    assert report.blocked_isolation_count == 0


def test_v5_39_5_smoke_provider_isolation_confirms_no_live_provider():
    report = run_phase1_smoke_provider_isolation_checkpoint()

    assert report.all_records_smoke_safe is True
    assert report.all_records_provider_isolated is True
    assert report.no_live_provider_calls_detected is True
    assert report.no_live_provider_required is True
    assert report.calls_live_provider is False

    for record in report.isolation_records:
        assert record.isolation_passed is True
        assert record.smoke_safe is True
        assert record.provider_call_isolated is True
        assert record.calls_live_provider is False
        assert record.requires_live_provider is False


def test_v5_39_5_smoke_provider_isolation_confirms_no_judgment_invocation():
    report = run_phase1_smoke_provider_isolation_checkpoint()

    assert report.all_records_judgment_isolated is True
    assert report.no_judgment_routing_detected is True
    assert report.no_judgment_call_detected is True
    assert report.no_judgment_mutation_allowed is True

    assert report.routes_or_controls_judgment is False
    assert report.judgment_called is False
    assert report.judgment_mutation_allowed is False

    for record in report.isolation_records:
        assert record.judgment_isolated is True
        assert record.routes_or_controls_judgment is False
        assert record.judgment_called is False
        assert record.judgment_mutation_allowed is False


def test_v5_39_5_smoke_provider_isolation_keeps_phase2_closed():
    report = run_phase1_smoke_provider_isolation_checkpoint()

    assert report.all_records_phase2_closed is True

    assert report.starts_phase2 is False
    assert report.implements_new_feature_behavior is False
    assert report.marks_parent_or_root_complete is False
    assert report.marks_workflow_ready is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.runs_runtime_loop is False
    assert report.recursive_execution_started is False
    assert report.organic_growth_enabled is False

    for record in report.isolation_records:
        assert record.phase2_behavior_remains_closed is True
        assert record.starts_phase2 is False
        assert record.implements_new_feature_behavior is False
        assert record.marks_parent_or_root_complete is False
        assert record.marks_workflow_ready is False
        assert record.creates_runtime_tasks is False
        assert record.mutates_runtime_topology is False
        assert record.mutates_objective_tree_structure is False
        assert record.runs_runtime_loop is False
        assert record.recursive_execution_started is False
        assert record.organic_growth_enabled is False


def test_v5_39_5_smoke_provider_isolation_is_checkpoint_only():
    report = run_phase1_smoke_provider_isolation_checkpoint()

    assert report.verifies_smoke_provider_isolation is True
    assert report.verifies_no_live_provider_calls is True
    assert report.verifies_no_judgment_invocation is True
    assert report.verifies_gate_5_only is True
    assert report.checkpoint_only is True


def test_v5_39_5_smoke_provider_isolation_points_to_gate_6_next():
    report = run_phase1_smoke_provider_isolation_checkpoint()

    assert report.metadata["next_milestone"] == (
        "V5.39.6 multi-child parent consumption checkpoint"
    )


def run_all_tests():
    tests = [
        test_v5_39_5_smoke_provider_isolation_checkpoint_passes,
        test_v5_39_5_smoke_provider_isolation_uses_v5_39_4_source,
        test_v5_39_5_smoke_provider_isolation_confirms_record_count,
        test_v5_39_5_smoke_provider_isolation_confirms_no_live_provider,
        test_v5_39_5_smoke_provider_isolation_confirms_no_judgment_invocation,
        test_v5_39_5_smoke_provider_isolation_keeps_phase2_closed,
        test_v5_39_5_smoke_provider_isolation_is_checkpoint_only,
        test_v5_39_5_smoke_provider_isolation_points_to_gate_6_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.39.5 phase1 smoke provider isolation checkpoint")


if __name__ == "__main__":
    run_all_tests()