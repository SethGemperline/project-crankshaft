from __future__ import annotations

from objective_agent_provider_answer_packet_boundary_freeze import (
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_VERSION,
    run_provider_child_answer_packet_boundary_freeze,
    validate_provider_child_answer_packet_boundary_freeze_report,
)


def test_v5_34_7_packet_boundary_freeze_passes():
    report = run_provider_child_answer_packet_boundary_freeze()
    validation = validate_provider_child_answer_packet_boundary_freeze_report(report)

    assert report.version == (
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_34_7_packet_boundary_freeze_requires_proof_and_trace_matrix():
    report = run_provider_child_answer_packet_boundary_freeze()

    assert report.non_consumption_proof_passed is True
    assert report.trace_matrix_passed is True


def test_v5_34_7_packet_boundary_freeze_confirms_packet_creation():
    report = run_provider_child_answer_packet_boundary_freeze()

    assert report.child_answer_packet_created is True
    assert report.child_answer_packet_status == "downhill_answer_packet_built"
    assert report.child_answer_packet_shape_valid is True

    assert report.creates_child_answer_packet is True
    assert report.stores_child_answer_packet_in_safe_holder is True


def test_v5_34_7_packet_boundary_freeze_freezes_v5_34_layers():
    report = run_provider_child_answer_packet_boundary_freeze()

    assert report.artifact_to_packet_contract_frozen is True
    assert report.question_prerequisite_binding_frozen is True
    assert report.packet_builder_handler_frozen is True
    assert report.packet_shape_validation_frozen is True


def test_v5_34_7_packet_boundary_freeze_preserves_non_consumption_boundaries():
    report = run_provider_child_answer_packet_boundary_freeze()

    assert report.packet_creation_allowed is True
    assert report.packet_consumption_deferred_to_v5_35 is True
    assert report.prerequisite_completion_deferred_to_v5_35_or_later is True
    assert report.readiness_rollup_deferred_to_v5_36_or_later is True

    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False
    assert report.rolls_prerequisite_readiness is False
    assert report.builds_uphill_answers is False
    assert report.consumes_uphill_answers is False
    assert report.marks_workflow_ready is False


def test_v5_34_7_packet_boundary_freeze_preserves_protected_boundaries():
    report = run_provider_child_answer_packet_boundary_freeze()

    assert report.accepts_provider_output_as_trusted_state is False
    assert report.mutates_trusted_state is False
    assert report.mutates_agent_registry is False
    assert report.mutates_workflow is False
    assert report.mutates_node_metadata is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.recursive_execution_started is False
    assert report.calls_live_provider is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False


def test_v5_34_7_packet_boundary_freeze_points_to_v5_35_next():
    report = run_provider_child_answer_packet_boundary_freeze()

    assert report.metadata["next_milestone"] == (
        "V5.35 child-answer packet consumption"
    )


def run_all_tests():
    tests = [
        test_v5_34_7_packet_boundary_freeze_passes,
        test_v5_34_7_packet_boundary_freeze_requires_proof_and_trace_matrix,
        test_v5_34_7_packet_boundary_freeze_confirms_packet_creation,
        test_v5_34_7_packet_boundary_freeze_freezes_v5_34_layers,
        test_v5_34_7_packet_boundary_freeze_preserves_non_consumption_boundaries,
        test_v5_34_7_packet_boundary_freeze_preserves_protected_boundaries,
        test_v5_34_7_packet_boundary_freeze_points_to_v5_35_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.34.7 child-answer packet boundary freeze")


if __name__ == "__main__":
    run_all_tests()