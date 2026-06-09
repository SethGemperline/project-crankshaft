from __future__ import annotations

from objective_agent_v540_backbone_chain_stub_flow import (
    OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_STATUS_PASSED,
    OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_VERSION,
    V540_BACKBONE_CHAIN_STAGE_ORDER,
    V540_BACKBONE_STAGE_ANSWER_SHAPED_ARTIFACT,
    V540_BACKBONE_STAGE_CANDIDATE_REVIEW_GATE,
    V540_BACKBONE_STAGE_CHILD_ANSWER_CONSUMPTION,
    V540_BACKBONE_STAGE_CHILD_ANSWER_PACKET_BUILD,
    V540_BACKBONE_STAGE_IMMEDIATE_PARENT_CONSUMPTION,
    V540_BACKBONE_STAGE_PREREQUISITE_COMPLETION,
    V540_BACKBONE_STAGE_PREREQUISITE_READINESS_ROLLUP,
    V540_BACKBONE_STAGE_PROVIDER_CANDIDATE_VISIBILITY,
    V540_BACKBONE_STAGE_RUNTIME_INTAKE_PACKET,
    V540_BACKBONE_STAGE_UPHILL_ANSWER_BUILD,
    run_v540_backbone_chain_stub_flow,
    validate_v540_backbone_chain_stub_flow_report,
)


def _records_by_stage(report):
    return {record.stage_id: record for record in report.trace_records}


def test_v5_40_3_backbone_chain_stub_flow_passes():
    report = run_v540_backbone_chain_stub_flow()
    blockers = validate_v540_backbone_chain_stub_flow_report(report)

    assert report.version == OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_VERSION
    assert report.passed is True
    assert report.status == OBJECTIVE_AGENT_V540_BACKBONE_CHAIN_STUB_FLOW_STATUS_PASSED
    assert blockers == []


def test_v5_40_3_uses_populated_v5_40_2_registry():
    report = run_v540_backbone_chain_stub_flow()

    assert report.source_registry_passed is True
    assert report.source_registry_status == "v540_stub_handler_registry_ready"
    assert report.uses_populated_v540_handler_registry is True


def test_v5_40_3_stage_order_is_exact():
    report = run_v540_backbone_chain_stub_flow()

    observed_order = [record.stage_id for record in report.trace_records]

    assert observed_order == V540_BACKBONE_CHAIN_STAGE_ORDER
    assert report.stage_order_valid is True
    assert report.stage_count == 10
    assert report.expected_stage_count == 10
    assert report.passed_stage_count == 10
    assert report.blocked_stage_count == 0


def test_v5_40_3_observes_every_required_backbone_stage():
    report = run_v540_backbone_chain_stub_flow()

    assert report.provider_candidate_visibility_observed is True
    assert report.candidate_review_gate_observed is True
    assert report.runtime_intake_packet_observed is True
    assert report.answer_shaped_artifact_observed is True
    assert report.child_answer_packet_build_observed is True
    assert report.child_answer_consumption_observed is True
    assert report.prerequisite_completion_observed is True
    assert report.prerequisite_readiness_rollup_observed is True
    assert report.uphill_answer_build_observed is True
    assert report.immediate_parent_consumption_observed is True


def test_v5_40_3_stage_records_have_expected_outputs():
    report = run_v540_backbone_chain_stub_flow()
    records = _records_by_stage(report)

    assert records[
        V540_BACKBONE_STAGE_PROVIDER_CANDIDATE_VISIBILITY
    ].output_kind == "runtime_visible_provider_candidate_record"

    assert records[
        V540_BACKBONE_STAGE_CANDIDATE_REVIEW_GATE
    ].output_kind == "approved_candidate_record"

    assert records[
        V540_BACKBONE_STAGE_RUNTIME_INTAKE_PACKET
    ].output_kind == "runtime_intake_packet_record"

    assert records[
        V540_BACKBONE_STAGE_ANSWER_SHAPED_ARTIFACT
    ].output_kind == "answer_shaped_artifact_record"

    assert records[
        V540_BACKBONE_STAGE_CHILD_ANSWER_PACKET_BUILD
    ].output_kind == "child_answer_packet_record"

    assert records[
        V540_BACKBONE_STAGE_CHILD_ANSWER_CONSUMPTION
    ].output_kind == "child_answer_consumption_record"

    assert records[
        V540_BACKBONE_STAGE_PREREQUISITE_COMPLETION
    ].output_kind == "completed_prerequisite_record"

    assert records[
        V540_BACKBONE_STAGE_PREREQUISITE_READINESS_ROLLUP
    ].output_kind == "readiness_rollup_record"

    assert records[
        V540_BACKBONE_STAGE_UPHILL_ANSWER_BUILD
    ].output_kind == "uphill_answer_packet_record"

    assert records[
        V540_BACKBONE_STAGE_IMMEDIATE_PARENT_CONSUMPTION
    ].output_kind == "parent_consumption_record"

    for record in report.trace_records:
        assert record.trace_record_created is True
        assert record.expected_output_kind_observed is True
        assert record.carries_forward_refs is True


def test_v5_40_3_reaches_immediate_parent_consumption():
    report = run_v540_backbone_chain_stub_flow()
    final_record = report.trace_records[-1]

    assert report.reaches_immediate_parent_consumption is True
    assert report.ready_to_answer_uphill_observed is True
    assert report.parent_consumption_record_created is True

    assert final_record.stage_id == V540_BACKBONE_STAGE_IMMEDIATE_PARENT_CONSUMPTION
    assert final_record.output_kind == "parent_consumption_record"
    assert final_record.passed is True


def test_v5_40_3_uses_stub_provider_material_only():
    report = run_v540_backbone_chain_stub_flow()

    assert report.uses_deterministic_stub_provider_material is True
    assert report.stub_material.provider_mode == "deterministic_stub"
    assert report.stub_material.provider_was_called is False
    assert report.no_live_provider_calls_detected is True
    assert report.calls_live_provider is False

    for record in report.trace_records:
        assert record.provider_was_called is False
        assert record.calls_live_provider is False
        assert record.metadata["deterministic_stub"] is True
        assert record.metadata["live_provider_called"] is False


def test_v5_40_3_keeps_phase2_and_protected_boundaries_closed():
    report = run_v540_backbone_chain_stub_flow()

    assert report.phase2_behavior_remains_closed is True
    assert report.no_runtime_topology_mutation_detected is True
    assert report.no_objective_tree_structure_mutation_detected is True
    assert report.no_runtime_task_creation_detected is True
    assert report.no_judgment_routing_detected is True
    assert report.no_organic_growth_detected is True

    assert report.starts_phase2 is False
    assert report.implements_phase2_thin_visibility is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.recursive_execution_started is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False


def test_v5_40_3_points_to_5_40_4_next():
    report = run_v540_backbone_chain_stub_flow()

    assert report.metadata["next_milestone"] == (
        "V5.40.4 smoke_all integration and signoff"
    )
    assert report.metadata["phase2_opened"] is False
    assert report.metadata["live_provider_called"] is False
    assert report.metadata["deterministic_stub"] is True


def run_all_tests():
    tests = [
        test_v5_40_3_backbone_chain_stub_flow_passes,
        test_v5_40_3_uses_populated_v5_40_2_registry,
        test_v5_40_3_stage_order_is_exact,
        test_v5_40_3_observes_every_required_backbone_stage,
        test_v5_40_3_stage_records_have_expected_outputs,
        test_v5_40_3_reaches_immediate_parent_consumption,
        test_v5_40_3_uses_stub_provider_material_only,
        test_v5_40_3_keeps_phase2_and_protected_boundaries_closed,
        test_v5_40_3_points_to_5_40_4_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.40.3 full backbone chain stub flow")


if __name__ == "__main__":
    run_all_tests()