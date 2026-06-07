from __future__ import annotations

from objective_agent_provider_prerequisite_readiness_non_uphill_proof import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_VERSION,
    run_provider_prerequisite_readiness_non_uphill_proof,
    validate_provider_prerequisite_readiness_non_uphill_proof_report,
)


def test_v5_36_5_non_uphill_proof_passes():
    report = run_provider_prerequisite_readiness_non_uphill_proof()
    validation = validate_provider_prerequisite_readiness_non_uphill_proof_report(
        report
    )

    assert report.version == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_NON_UPHILL_PROOF_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_36_5_non_uphill_proof_requires_executor_proof():
    report = run_provider_prerequisite_readiness_non_uphill_proof()

    assert report.executor_proof_passed is True
    assert report.execution_id
    assert report.handler_id == "v5_36_2_provider_prerequisite_readiness_rollup_handler"
    assert report.result_ref


def test_v5_36_5_non_uphill_proof_confirms_holder_outputs():
    report = run_provider_prerequisite_readiness_non_uphill_proof()

    assert report.holder_has_rollup_result is True
    assert report.holder_has_updated_workflow is True
    assert report.holder_has_bidirectional_workflow is True


def test_v5_36_5_non_uphill_proof_confirms_readiness_rollup_counts():
    report = run_provider_prerequisite_readiness_non_uphill_proof()

    assert report.rolls_prerequisite_readiness is True
    assert report.mutates_workflow is True
    assert report.complete_prerequisite_count_after_rollup == 1
    assert report.pending_prerequisite_count_after_rollup == 1
    assert report.ready_to_answer_uphill_after_rollup is False


def test_v5_36_5_non_uphill_proof_does_not_consume_or_complete_again():
    report = run_provider_prerequisite_readiness_non_uphill_proof()

    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False


def test_v5_36_5_non_uphill_proof_does_not_build_or_consume_uphill():
    report = run_provider_prerequisite_readiness_non_uphill_proof()

    assert report.builds_uphill_answers is False
    assert report.consumes_uphill_answers is False
    assert report.marks_workflow_ready is False


def test_v5_36_5_non_uphill_proof_preserves_runtime_boundaries():
    report = run_provider_prerequisite_readiness_non_uphill_proof()

    assert report.scans_runtime_state is False
    assert report.chooses_next_step is False
    assert report.runs_loop is False

    assert report.mutates_agent_registry is False
    assert report.mutates_leaf_registry is False
    assert report.mutates_node_metadata is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.recursive_execution_started is False
    assert report.calls_live_provider is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False


def test_v5_36_5_non_uphill_proof_points_to_trace_matrix_next():
    report = run_provider_prerequisite_readiness_non_uphill_proof()

    assert report.metadata["next_milestone"] == (
        "V5.36.6 provider readiness rollup trace matrix"
    )


def run_all_tests():
    tests = [
        test_v5_36_5_non_uphill_proof_passes,
        test_v5_36_5_non_uphill_proof_requires_executor_proof,
        test_v5_36_5_non_uphill_proof_confirms_holder_outputs,
        test_v5_36_5_non_uphill_proof_confirms_readiness_rollup_counts,
        test_v5_36_5_non_uphill_proof_does_not_consume_or_complete_again,
        test_v5_36_5_non_uphill_proof_does_not_build_or_consume_uphill,
        test_v5_36_5_non_uphill_proof_preserves_runtime_boundaries,
        test_v5_36_5_non_uphill_proof_points_to_trace_matrix_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.36.5 provider prerequisite readiness non-uphill proof")


if __name__ == "__main__":
    run_all_tests()