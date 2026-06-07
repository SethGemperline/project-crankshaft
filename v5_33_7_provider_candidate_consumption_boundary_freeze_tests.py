from __future__ import annotations

from objective_agent_provider_candidate_consumption_boundary_freeze import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_BOUNDARY_FREEZE_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_BOUNDARY_FREEZE_VERSION,
    run_provider_candidate_consumption_boundary_freeze,
    validate_provider_candidate_consumption_boundary_freeze_report,
)


def test_v5_33_7_boundary_freeze_passes():
    report = run_provider_candidate_consumption_boundary_freeze()
    validation = validate_provider_candidate_consumption_boundary_freeze_report(
        report
    )

    assert report.version == (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_BOUNDARY_FREEZE_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_BOUNDARY_FREEZE_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_33_7_boundary_freeze_requires_success_and_failure_paths():
    report = run_provider_candidate_consumption_boundary_freeze()

    assert report.non_completion_proof_passed is True
    assert report.trace_matrix_passed is True

    assert report.success_artifact_valid is True
    assert report.success_artifact_status == "answer_shaped_artifact_normalized"

    assert report.rejection_record_valid is True
    assert report.rejection_record_status == "provider_candidate_normalization_rejected"
    assert report.rejection_failure_class == "malformed_answer_shape"


def test_v5_33_7_boundary_freeze_records_rejection_not_silence():
    report = run_provider_candidate_consumption_boundary_freeze()

    assert report.visible_material_may_be_normalized is True
    assert report.failed_normalization_produces_rejection_record is True
    assert report.failed_normalization_not_silent is True
    assert report.rejection_visible_to_readiness is True


def test_v5_33_7_boundary_freeze_preserves_non_completion_boundaries():
    report = run_provider_candidate_consumption_boundary_freeze()

    assert report.creates_child_answer_packet is False
    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False
    assert report.rolls_prerequisite_readiness is False
    assert report.builds_uphill_answers is False
    assert report.consumes_uphill_answers is False
    assert report.marks_workflow_ready is False


def test_v5_33_7_boundary_freeze_preserves_protected_boundaries():
    report = run_provider_candidate_consumption_boundary_freeze()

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


def test_v5_33_7_boundary_freeze_points_to_v5_34_next():
    report = run_provider_candidate_consumption_boundary_freeze()

    assert report.metadata["next_milestone"] == (
        "V5.34 artifact to child-answer packet"
    )


def run_all_tests():
    tests = [
        test_v5_33_7_boundary_freeze_passes,
        test_v5_33_7_boundary_freeze_requires_success_and_failure_paths,
        test_v5_33_7_boundary_freeze_records_rejection_not_silence,
        test_v5_33_7_boundary_freeze_preserves_non_completion_boundaries,
        test_v5_33_7_boundary_freeze_preserves_protected_boundaries,
        test_v5_33_7_boundary_freeze_points_to_v5_34_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.33.7 provider candidate consumption boundary freeze")


if __name__ == "__main__":
    run_all_tests()