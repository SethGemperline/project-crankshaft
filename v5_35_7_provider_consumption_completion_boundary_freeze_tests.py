from __future__ import annotations

from objective_agent_provider_consumption_completion_boundary_freeze import (
    OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_VERSION,
    run_provider_consumption_completion_boundary_freeze,
    validate_provider_consumption_completion_boundary_freeze_report,
)


def test_v5_35_7_boundary_freeze_passes():
    report = run_provider_consumption_completion_boundary_freeze()
    validation = validate_provider_consumption_completion_boundary_freeze_report(
        report
    )

    assert report.version == (
        OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_35_7_boundary_freeze_requires_trace_matrix():
    report = run_provider_consumption_completion_boundary_freeze()

    assert report.trace_matrix_passed is True
    assert report.trace_matrix_record_count >= 7


def test_v5_35_7_boundary_freeze_freezes_v5_35_layers():
    report = run_provider_consumption_completion_boundary_freeze()

    assert report.provider_child_answer_consumption_frozen is True
    assert report.provider_exact_prerequisite_completion_frozen is True
    assert report.consumption_guard_frozen is True
    assert report.duplicate_consumption_guard_frozen is True
    assert report.stale_packet_guard_frozen is True
    assert report.exact_prerequisite_target_guard_frozen is True


def test_v5_35_7_boundary_freeze_allows_consumption_and_exact_completion():
    report = run_provider_consumption_completion_boundary_freeze()

    assert report.provider_child_answer_consumption_allowed is True
    assert report.exact_bound_prerequisite_completion_allowed is True

    assert report.consumes_child_answers is True
    assert report.completes_child_question_prerequisites is True
    assert report.completes_exact_bound_prerequisite_only is True


def test_v5_35_7_boundary_freeze_defers_readiness_and_uphill_work():
    report = run_provider_consumption_completion_boundary_freeze()

    assert report.readiness_rollup_deferred_to_v5_36 is True
    assert report.uphill_answer_build_deferred is True
    assert report.workflow_ready_marking_deferred is True

    assert report.rolls_prerequisite_readiness is False
    assert report.builds_uphill_answers is False
    assert report.consumes_uphill_answers is False
    assert report.marks_workflow_ready is False


def test_v5_35_7_boundary_freeze_preserves_protected_boundaries():
    report = run_provider_consumption_completion_boundary_freeze()

    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.recursive_execution_started is False
    assert report.calls_live_provider is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False


def test_v5_35_7_boundary_freeze_points_to_v5_36_next():
    report = run_provider_consumption_completion_boundary_freeze()

    assert report.metadata["next_milestone"] == (
        "V5.36 prerequisite readiness rollup"
    )


def run_all_tests():
    tests = [
        test_v5_35_7_boundary_freeze_passes,
        test_v5_35_7_boundary_freeze_requires_trace_matrix,
        test_v5_35_7_boundary_freeze_freezes_v5_35_layers,
        test_v5_35_7_boundary_freeze_allows_consumption_and_exact_completion,
        test_v5_35_7_boundary_freeze_defers_readiness_and_uphill_work,
        test_v5_35_7_boundary_freeze_preserves_protected_boundaries,
        test_v5_35_7_boundary_freeze_points_to_v5_36_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.35.7 provider consumption completion boundary freeze")


if __name__ == "__main__":
    run_all_tests()