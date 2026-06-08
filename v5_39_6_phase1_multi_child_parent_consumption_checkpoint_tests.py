from __future__ import annotations

from objective_agent_phase1_multi_child_parent_consumption_checkpoint import (
    OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_VERSION,
    run_phase1_multi_child_parent_consumption_checkpoint,
    validate_phase1_multi_child_parent_consumption_checkpoint_report,
)


def test_v5_39_6_multi_child_parent_consumption_checkpoint_passes():
    report = run_phase1_multi_child_parent_consumption_checkpoint()
    validation = validate_phase1_multi_child_parent_consumption_checkpoint_report(
        report
    )

    assert report.version == (
        OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_PHASE1_MULTI_CHILD_PARENT_CONSUMPTION_CHECKPOINT_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_39_6_multi_child_parent_consumption_uses_v5_39_5_source():
    report = run_phase1_multi_child_parent_consumption_checkpoint()

    assert report.source_checkpoint_passed is True
    assert report.source_checkpoint_status == (
        "phase1_smoke_provider_isolation_checkpoint_passed"
    )


def test_v5_39_6_multi_child_parent_consumption_has_two_distinct_children():
    report = run_phase1_multi_child_parent_consumption_checkpoint()

    assert report.child_consumption_record_count == 2
    assert report.expected_child_consumption_record_count == 2

    assert report.distinct_child_source_count == 2
    assert report.distinct_packet_ref_count == 2
    assert report.distinct_parent_consumption_record_count == 2

    assert report.all_child_consumption_records_distinct is True


def test_v5_39_6_multi_child_parent_consumption_shares_parent_context():
    report = run_phase1_multi_child_parent_consumption_checkpoint()

    assert report.parent_node_id == "phase1_parent_node"
    assert report.parent_question_id == "phase1_parent_question"

    assert report.all_records_share_same_immediate_parent is True
    assert report.all_records_share_same_parent_question is True

    for record in report.audit_records:
        assert record.immediate_parent_node_id == report.parent_node_id
        assert record.parent_question_id == report.parent_question_id


def test_v5_39_6_multi_child_parent_consumption_reaches_multiple_records():
    report = run_phase1_multi_child_parent_consumption_checkpoint()

    assert report.reaches_multiple_parent_consumption_records is True
    assert report.all_records_preserve_parent_consumption_boundary is True
    assert report.all_records_preserve_multi_child_distinction is True

    for record in report.audit_records:
        assert record.consumed_at_parent is True
        assert record.parent_consumption_record_created is True
        assert record.preserves_parent_consumption_boundary is True
        assert record.preserves_multi_child_distinction is True
        assert record.distinct_child_source_ref is True
        assert record.distinct_source_packet_ref is True
        assert record.distinct_parent_consumption_record_ref is True


def test_v5_39_6_multi_child_parent_consumption_does_not_complete_parent_or_workflow():
    report = run_phase1_multi_child_parent_consumption_checkpoint()

    assert report.no_parent_root_completion_detected is True
    assert report.no_workflow_ready_shortcut_detected is True

    assert report.marks_parent_or_root_complete is False
    assert report.marks_workflow_ready is False

    for record in report.audit_records:
        assert record.marks_parent_or_root_complete is False
        assert record.marks_workflow_ready is False


def test_v5_39_6_multi_child_parent_consumption_keeps_runtime_and_phase2_closed():
    report = run_phase1_multi_child_parent_consumption_checkpoint()

    assert report.no_runtime_loop_detected is True
    assert report.no_live_provider_calls_detected is True
    assert report.no_judgment_invocation_detected is True
    assert report.phase2_behavior_remains_closed is True

    assert report.starts_phase2 is False
    assert report.implements_new_feature_behavior is False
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


def test_v5_39_6_multi_child_parent_consumption_is_checkpoint_only():
    report = run_phase1_multi_child_parent_consumption_checkpoint()

    assert report.verifies_multi_child_parent_consumption_shape is True
    assert report.verifies_distinct_child_source_records is True
    assert report.verifies_gate_6_only is True
    assert report.checkpoint_only is True


def test_v5_39_6_multi_child_parent_consumption_points_to_gate_7_next():
    report = run_phase1_multi_child_parent_consumption_checkpoint()

    assert report.metadata["next_milestone"] == (
        "V5.39.7 phase1 signoff boundary freeze"
    )


def run_all_tests():
    tests = [
        test_v5_39_6_multi_child_parent_consumption_checkpoint_passes,
        test_v5_39_6_multi_child_parent_consumption_uses_v5_39_5_source,
        test_v5_39_6_multi_child_parent_consumption_has_two_distinct_children,
        test_v5_39_6_multi_child_parent_consumption_shares_parent_context,
        test_v5_39_6_multi_child_parent_consumption_reaches_multiple_records,
        test_v5_39_6_multi_child_parent_consumption_does_not_complete_parent_or_workflow,
        test_v5_39_6_multi_child_parent_consumption_keeps_runtime_and_phase2_closed,
        test_v5_39_6_multi_child_parent_consumption_is_checkpoint_only,
        test_v5_39_6_multi_child_parent_consumption_points_to_gate_7_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.39.6 phase1 multi-child parent consumption checkpoint")


if __name__ == "__main__":
    run_all_tests()