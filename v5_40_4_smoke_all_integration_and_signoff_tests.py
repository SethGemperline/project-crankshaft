from __future__ import annotations

from objective_agent_v540_smoke_signoff import (
    OBJECTIVE_AGENT_V540_SMOKE_SIGNOFF_STATUS_PASSED,
    OBJECTIVE_AGENT_V540_SMOKE_SIGNOFF_VERSION,
    V540_SMOKE_REQUIRED_TEST_ENTRIES,
    run_v540_smoke_all_integration_and_signoff,
    validate_v540_smoke_all_integration_and_signoff_report,
)


def test_v5_40_4_smoke_signoff_passes():
    report = run_v540_smoke_all_integration_and_signoff()
    blockers = validate_v540_smoke_all_integration_and_signoff_report(report)

    assert report.version == OBJECTIVE_AGENT_V540_SMOKE_SIGNOFF_VERSION
    assert report.passed is True
    assert report.status == OBJECTIVE_AGENT_V540_SMOKE_SIGNOFF_STATUS_PASSED
    assert blockers == []


def test_v5_40_4_aggregates_all_v540_gates():
    report = run_v540_smoke_all_integration_and_signoff()

    assert report.gate_count == 3
    assert report.expected_gate_count == 3
    assert report.passed_gate_count == 3
    assert report.blocked_gate_count == 0

    assert report.v5_40_1_stub_handlers_passed is True
    assert report.v5_40_2_handler_registry_passed is True
    assert report.v5_40_3_backbone_stub_flow_passed is True


def test_v5_40_4_closes_both_directive_gaps():
    report = run_v540_smoke_all_integration_and_signoff()

    assert report.handler_gap_closed is True
    assert report.stub_provider_flow_gap_closed is True
    assert report.backbone_loop_turns_with_stub_input is True
    assert report.reaches_immediate_parent_consumption is True


def test_v5_40_4_declares_required_smoke_entries():
    report = run_v540_smoke_all_integration_and_signoff()

    assert report.required_smoke_test_entries == V540_SMOKE_REQUIRED_TEST_ENTRIES
    assert report.all_required_smoke_entries_declared is True
    assert report.ready_for_external_smoke_all_run is True


def test_v5_40_4_keeps_protected_boundaries_closed():
    report = run_v540_smoke_all_integration_and_signoff()

    assert report.no_live_provider_calls_detected is True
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
    assert report.calls_live_provider is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False


def test_v5_40_4_gate_records_are_ordered_and_valid():
    report = run_v540_smoke_all_integration_and_signoff()

    observed_gate_ids = [record.gate_id for record in report.gate_records]

    assert observed_gate_ids == [
        "v5_40_1_stub_handlers",
        "v5_40_2_handler_registry",
        "v5_40_3_backbone_stub_flow",
    ]

    for index, record in enumerate(report.gate_records, start=1):
        assert record.expected_position == index
        assert record.passed is True
        assert record.validation_passed is True
        assert record.source_version
        assert record.source_status
        assert record.evidence_summary


def test_v5_40_4_is_signoff_only_and_does_not_run_smoke_internally():
    report = run_v540_smoke_all_integration_and_signoff()

    assert report.aggregates_v540_proofs is True
    assert report.confirms_backbone_motion_proof is True
    assert report.confirms_smoke_all_integration_ready is True
    assert report.external_smoke_all_run_required is True
    assert report.opens_v5_41_after_smoke_passes is True
    assert report.signoff_only is True

    assert report.executes_smoke_all_internally is False


def test_v5_40_4_points_to_v5_41_after_external_smoke_pass():
    report = run_v540_smoke_all_integration_and_signoff()

    assert report.metadata["v5_40_slice"] == "V5.40.4"
    assert report.metadata["phase"] == "Phase 1 completion"
    assert report.metadata["phase2_opened"] is False
    assert report.metadata["external_smoke_all_required"] is True
    assert report.metadata["next_milestone_after_external_smoke_pass"] == (
        "V5.41 Phase 2 Thin Visibility"
    )


def run_all_tests():
    tests = [
        test_v5_40_4_smoke_signoff_passes,
        test_v5_40_4_aggregates_all_v540_gates,
        test_v5_40_4_closes_both_directive_gaps,
        test_v5_40_4_declares_required_smoke_entries,
        test_v5_40_4_keeps_protected_boundaries_closed,
        test_v5_40_4_gate_records_are_ordered_and_valid,
        test_v5_40_4_is_signoff_only_and_does_not_run_smoke_internally,
        test_v5_40_4_points_to_v5_41_after_external_smoke_pass,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.40.4 smoke_all integration and signoff")


if __name__ == "__main__":
    run_all_tests()