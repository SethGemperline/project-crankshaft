from __future__ import annotations

from objective_agent_phase1_signoff_boundary_freeze import (
    OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_VERSION,
    run_phase1_signoff_boundary_freeze,
    validate_phase1_signoff_boundary_freeze_report,
)


def _records_by_gate(report):
    return {record.gate_id: record for record in report.gate_records}


def test_v5_39_7_phase1_signoff_boundary_freeze_passes():
    report = run_phase1_signoff_boundary_freeze()
    validation = validate_phase1_signoff_boundary_freeze_report(report)

    assert report.version == OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_VERSION
    assert report.passed is True
    assert report.status == OBJECTIVE_AGENT_PHASE1_SIGNOFF_BOUNDARY_FREEZE_STATUS_PASSED
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_39_7_phase1_signoff_freezes_all_six_prior_gates():
    report = run_phase1_signoff_boundary_freeze()

    assert report.gate_count == 6
    assert report.expected_gate_count == 6
    assert report.passed_gate_count == 6
    assert report.blocked_gate_count == 0

    assert report.gate_1_backbone_integration_passed is True
    assert report.gate_2_stage_trace_audit_passed is True
    assert report.gate_3_partial_completion_audit_passed is True
    assert report.gate_4_aj_trace_schema_passed is True
    assert report.gate_5_smoke_provider_isolation_passed is True
    assert report.gate_6_multi_child_parent_consumption_passed is True


def test_v5_39_7_phase1_signoff_gate_records_are_ordered():
    report = run_phase1_signoff_boundary_freeze()

    observed_gate_ids = [record.gate_id for record in report.gate_records]

    assert observed_gate_ids == [
        "gate_1_full_backbone_chain",
        "gate_2_stage_trace_audit",
        "gate_3_partial_completion_audit",
        "gate_4_aj_trace_schema",
        "gate_5_smoke_provider_isolation",
        "gate_6_multi_child_parent_consumption",
    ]

    for index, record in enumerate(report.gate_records, start=1):
        assert record.expected_gate_position == index
        assert record.passed is True
        assert record.validation_passed is True
        assert record.source_version
        assert record.source_status
        assert record.evidence_summary


def test_v5_39_7_phase1_signoff_confirms_phase1_ready():
    report = run_phase1_signoff_boundary_freeze()

    assert report.all_readiness_gates_passed is True
    assert report.phase1_backbone_signoff_ready is True
    assert report.architecture_review_ready is True
    assert report.phase2_decision_ready is True


def test_v5_39_7_phase1_signoff_keeps_phase2_closed():
    report = run_phase1_signoff_boundary_freeze()

    assert report.phase2_behavior_remains_closed is True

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
    assert report.judgment_called is False
    assert report.judgment_mutation_allowed is False
    assert report.organic_growth_enabled is False


def test_v5_39_7_phase1_signoff_gate_records_keep_non_action_boundary():
    report = run_phase1_signoff_boundary_freeze()

    for record in report.gate_records:
        assert record.starts_phase2 is False
        assert record.implements_new_feature_behavior is False
        assert record.marks_parent_or_root_complete is False
        assert record.marks_workflow_ready is False
        assert record.creates_runtime_tasks is False
        assert record.mutates_runtime_topology is False
        assert record.mutates_objective_tree_structure is False
        assert record.runs_runtime_loop is False
        assert record.recursive_execution_started is False
        assert record.calls_live_provider is False
        assert record.routes_or_controls_judgment is False
        assert record.judgment_called is False
        assert record.judgment_mutation_allowed is False
        assert record.organic_growth_enabled is False


def test_v5_39_7_phase1_signoff_is_checkpoint_freeze_only():
    report = run_phase1_signoff_boundary_freeze()

    assert report.freezes_phase1_readiness_checkpoint is True
    assert report.verifies_all_v5_39_gates is True
    assert report.verifies_gate_7_only is True
    assert report.checkpoint_only is True
    assert report.signoff_boundary_only is True


def test_v5_39_7_phase1_signoff_recommends_architecture_review_next():
    report = run_phase1_signoff_boundary_freeze()

    assert report.metadata["phase1_signoff_ready"] is True
    assert report.metadata["architecture_review_ready"] is True
    assert report.metadata["phase2_decision_ready"] is True
    assert report.metadata["phase2_opened"] is False
    assert report.metadata["recommended_next_step"] == (
        "architecture_review_before_phase2"
    )


def run_all_tests():
    tests = [
        test_v5_39_7_phase1_signoff_boundary_freeze_passes,
        test_v5_39_7_phase1_signoff_freezes_all_six_prior_gates,
        test_v5_39_7_phase1_signoff_gate_records_are_ordered,
        test_v5_39_7_phase1_signoff_confirms_phase1_ready,
        test_v5_39_7_phase1_signoff_keeps_phase2_closed,
        test_v5_39_7_phase1_signoff_gate_records_keep_non_action_boundary,
        test_v5_39_7_phase1_signoff_is_checkpoint_freeze_only,
        test_v5_39_7_phase1_signoff_recommends_architecture_review_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.39.7 phase1 signoff boundary freeze")


if __name__ == "__main__":
    run_all_tests()