from __future__ import annotations

from objective_agent_phase1_backbone_integration_checkpoint import (
    OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_STATUS_PASSED,
    OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_VERSION,
    run_phase1_backbone_integration_checkpoint,
    validate_phase1_backbone_integration_checkpoint_report,
)


def _records_by_stage(report):
    return {record.stage_id: record for record in report.stage_records}


def test_v5_39_1_phase1_backbone_integration_checkpoint_passes():
    report = run_phase1_backbone_integration_checkpoint()
    validation = validate_phase1_backbone_integration_checkpoint_report(report)

    assert report.version == (
        OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_39_1_checkpoint_contains_all_gate_1_stages():
    report = run_phase1_backbone_integration_checkpoint()
    records = _records_by_stage(report)

    assert report.stage_count == 5
    assert report.expected_stage_count == 5

    assert "v5_34_provider_child_answer_packet" in records
    assert "v5_35_provider_consumption_exact_completion" in records
    assert "v5_36_provider_prerequisite_readiness_rollup" in records
    assert "v5_37_uphill_answer_build" in records
    assert "v5_38_immediate_parent_uphill_consumption" in records


def test_v5_39_1_checkpoint_confirms_all_boundaries_passed():
    report = run_phase1_backbone_integration_checkpoint()

    assert report.v5_34_packet_boundary_passed is True
    assert report.v5_35_consumption_completion_boundary_passed is True
    assert report.v5_36_readiness_boundary_passed is True
    assert report.v5_37_uphill_build_boundary_passed is True
    assert report.v5_38_uphill_consumption_boundary_passed is True

    assert report.passed_stage_count == 5
    assert report.blocked_stage_count == 0


def test_v5_39_1_checkpoint_observes_full_backbone_chain():
    report = run_phase1_backbone_integration_checkpoint()

    assert report.full_backbone_chain_observed is True
    assert report.reaches_parent_consumption_record is True
    assert report.every_stage_preserves_own_boundary is True


def test_v5_39_1_checkpoint_stage_actions_are_ordered_and_distinct():
    report = run_phase1_backbone_integration_checkpoint()
    records = _records_by_stage(report)

    packet = records["v5_34_provider_child_answer_packet"]
    consumption_completion = records[
        "v5_35_provider_consumption_exact_completion"
    ]
    readiness = records["v5_36_provider_prerequisite_readiness_rollup"]
    build = records["v5_37_uphill_answer_build"]
    parent_consumption = records["v5_38_immediate_parent_uphill_consumption"]

    assert packet.expected_stage_position == 1
    assert packet.creates_child_answer_packet is True
    assert packet.consumes_child_answers is False
    assert packet.completes_child_question_prerequisites is False
    assert packet.rolls_prerequisite_readiness is False
    assert packet.builds_uphill_answer is False
    assert packet.consumes_uphill_answer_at_parent is False

    assert consumption_completion.expected_stage_position == 2
    assert consumption_completion.consumes_child_answers is True
    assert consumption_completion.completes_child_question_prerequisites is True
    assert consumption_completion.rolls_prerequisite_readiness is False
    assert consumption_completion.builds_uphill_answer is False
    assert consumption_completion.consumes_uphill_answer_at_parent is False

    assert readiness.expected_stage_position == 3
    assert readiness.rolls_prerequisite_readiness is True
    assert readiness.consumes_child_answers is False
    assert readiness.completes_child_question_prerequisites is False
    assert readiness.builds_uphill_answer is False
    assert readiness.consumes_uphill_answer_at_parent is False

    assert build.expected_stage_position == 4
    assert build.builds_uphill_answer is True
    assert build.consumes_uphill_answer_at_parent is False
    assert build.completes_child_question_prerequisites is False
    assert build.rolls_prerequisite_readiness is False

    assert parent_consumption.expected_stage_position == 5
    assert parent_consumption.consumes_uphill_answer_at_parent is True
    assert parent_consumption.creates_parent_consumption_record is True
    assert parent_consumption.builds_uphill_answer is False
    assert parent_consumption.completes_child_question_prerequisites is False
    assert parent_consumption.rolls_prerequisite_readiness is False


def test_v5_39_1_checkpoint_detects_no_shortcut_mutations():
    report = run_phase1_backbone_integration_checkpoint()

    assert report.no_shortcut_mutations_detected is True

    for record in report.stage_records:
        assert record.marks_parent_or_root_complete is False
        assert record.marks_workflow_ready is False
        assert record.creates_runtime_tasks is False
        assert record.mutates_runtime_topology is False
        assert record.mutates_objective_tree_structure is False
        assert record.recursive_execution_started is False
        assert record.calls_live_provider is False
        assert record.routes_or_controls_judgment is False
        assert record.organic_growth_enabled is False


def test_v5_39_1_checkpoint_is_verification_only_and_does_not_open_phase2():
    report = run_phase1_backbone_integration_checkpoint()

    assert report.verifies_provider_to_parent_consumption_chain is True
    assert report.verifies_gate_1_only is True
    assert report.checkpoint_only is True

    assert report.starts_phase2 is False
    assert report.implements_new_feature_behavior is False
    assert report.phase2_behavior_remains_closed is True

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


def test_v5_39_1_checkpoint_points_to_gate_2_next():
    report = run_phase1_backbone_integration_checkpoint()

    assert report.metadata["next_milestone"] == (
        "V5.39.2 stage trace audit checkpoint"
    )


def run_all_tests():
    tests = [
        test_v5_39_1_phase1_backbone_integration_checkpoint_passes,
        test_v5_39_1_checkpoint_contains_all_gate_1_stages,
        test_v5_39_1_checkpoint_confirms_all_boundaries_passed,
        test_v5_39_1_checkpoint_observes_full_backbone_chain,
        test_v5_39_1_checkpoint_stage_actions_are_ordered_and_distinct,
        test_v5_39_1_checkpoint_detects_no_shortcut_mutations,
        test_v5_39_1_checkpoint_is_verification_only_and_does_not_open_phase2,
        test_v5_39_1_checkpoint_points_to_gate_2_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.39.1 phase1 backbone integration checkpoint")


if __name__ == "__main__":
    run_all_tests()