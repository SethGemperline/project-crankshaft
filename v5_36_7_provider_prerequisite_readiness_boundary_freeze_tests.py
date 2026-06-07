from __future__ import annotations

from objective_agent_provider_prerequisite_readiness_boundary_freeze import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_VERSION,
    run_provider_prerequisite_readiness_boundary_freeze,
    validate_provider_prerequisite_readiness_boundary_freeze_report,
)


def test_v5_36_7_boundary_freeze_passes():
    report = run_provider_prerequisite_readiness_boundary_freeze()
    validation = validate_provider_prerequisite_readiness_boundary_freeze_report(
        report
    )

    assert report.version == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_36_7_boundary_freeze_requires_trace_matrix():
    report = run_provider_prerequisite_readiness_boundary_freeze()

    assert report.trace_matrix_passed is True
    assert report.trace_matrix_record_count >= 5


def test_v5_36_7_boundary_freeze_freezes_v5_36_layers():
    report = run_provider_prerequisite_readiness_boundary_freeze()

    assert report.provider_readiness_rollup_contract_frozen is True
    assert report.provider_readiness_rollup_handler_frozen is True
    assert report.provider_readiness_rollup_registry_adapter_frozen is True
    assert report.provider_readiness_rollup_executor_proof_frozen is True
    assert report.provider_readiness_rollup_non_uphill_proof_frozen is True
    assert report.provider_readiness_rollup_trace_matrix_frozen is True


def test_v5_36_7_boundary_freeze_allows_readiness_rollup_only():
    report = run_provider_prerequisite_readiness_boundary_freeze()

    assert report.readiness_rollup_allowed is True
    assert report.workflow_readiness_state_mutation_allowed is True

    assert report.rolls_prerequisite_readiness is True
    assert report.mutates_workflow is True

    assert report.child_answer_consumption_deferred_to_prior_v5_35_boundary is True
    assert report.prerequisite_completion_deferred_to_prior_v5_35_boundary is True
    assert report.uphill_answer_build_deferred_to_later_boundary is True
    assert report.workflow_ready_shortcut_deferred_to_later_boundary is True


def test_v5_36_7_boundary_freeze_does_not_consume_complete_or_build_uphill():
    report = run_provider_prerequisite_readiness_boundary_freeze()

    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False
    assert report.builds_uphill_answers is False
    assert report.consumes_uphill_answers is False
    assert report.marks_workflow_ready is False


def test_v5_36_7_boundary_freeze_preserves_runtime_boundaries():
    report = run_provider_prerequisite_readiness_boundary_freeze()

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


def test_v5_36_7_boundary_freeze_points_to_v5_37_next():
    report = run_provider_prerequisite_readiness_boundary_freeze()

    assert report.metadata["next_milestone"] == (
        "V5.37 uphill answer readiness boundary"
    )


def run_all_tests():
    tests = [
        test_v5_36_7_boundary_freeze_passes,
        test_v5_36_7_boundary_freeze_requires_trace_matrix,
        test_v5_36_7_boundary_freeze_freezes_v5_36_layers,
        test_v5_36_7_boundary_freeze_allows_readiness_rollup_only,
        test_v5_36_7_boundary_freeze_does_not_consume_complete_or_build_uphill,
        test_v5_36_7_boundary_freeze_preserves_runtime_boundaries,
        test_v5_36_7_boundary_freeze_points_to_v5_37_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.36.7 provider prerequisite readiness boundary freeze")


if __name__ == "__main__":
    run_all_tests()