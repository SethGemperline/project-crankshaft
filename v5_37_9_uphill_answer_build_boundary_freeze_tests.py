from __future__ import annotations

from objective_agent_uphill_answer_build_boundary_freeze import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_BOUNDARY_FREEZE_STATUS_PASSED,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_BOUNDARY_FREEZE_VERSION,
    run_uphill_answer_build_boundary_freeze,
    validate_uphill_answer_build_boundary_freeze_report,
)


def test_v5_37_9_boundary_freeze_passes():
    report = run_uphill_answer_build_boundary_freeze()
    validation = validate_uphill_answer_build_boundary_freeze_report(report)

    assert report.version == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_BOUNDARY_FREEZE_VERSION
    assert report.passed is True
    assert report.status == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_BOUNDARY_FREEZE_STATUS_PASSED
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_37_9_boundary_freeze_requires_trace_matrix():
    report = run_uphill_answer_build_boundary_freeze()

    assert report.trace_matrix_passed is True
    assert report.trace_matrix_record_count >= 10


def test_v5_37_9_boundary_freeze_freezes_v5_37_layers():
    report = run_uphill_answer_build_boundary_freeze()

    assert report.uphill_answer_readiness_contract_frozen is True
    assert report.uphill_answer_build_status_enum_frozen is True
    assert report.uphill_answer_build_contract_frozen is True
    assert report.uphill_answer_build_handler_frozen is True
    assert report.uphill_answer_build_registry_adapter_frozen is True
    assert report.uphill_answer_build_executor_proof_frozen is True
    assert report.uphill_answer_build_non_consumption_proof_frozen is True
    assert report.uphill_answer_build_trace_matrix_frozen is True


def test_v5_37_9_boundary_freeze_allows_uphill_packet_build_only():
    report = run_uphill_answer_build_boundary_freeze()

    assert report.uphill_answer_packet_build_allowed is True
    assert report.builds_uphill_answer is True
    assert report.creates_uphill_answer_packet is True
    assert report.packet_only_boundary is True

    assert report.parent_root_consumption_deferred_to_v5_38 is True
    assert report.parent_root_completion_deferred_to_v5_38 is True


def test_v5_37_9_boundary_freeze_does_not_consume_or_complete_parent():
    report = run_uphill_answer_build_boundary_freeze()

    assert report.consumes_uphill_answer_at_parent is False
    assert report.marks_parent_or_root_complete is False
    assert report.marks_workflow_ready is False


def test_v5_37_9_boundary_freeze_does_not_reopen_lower_boundaries():
    report = run_uphill_answer_build_boundary_freeze()

    assert report.lower_boundaries_remain_closed is True

    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False
    assert report.rolls_prerequisite_readiness is False


def test_v5_37_9_boundary_freeze_preserves_runtime_boundaries():
    report = run_uphill_answer_build_boundary_freeze()

    assert report.runtime_topology_boundaries_remain_closed is True

    assert report.scans_runtime_state is False
    assert report.chooses_next_step is False
    assert report.runs_loop is False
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


def test_v5_37_9_boundary_freeze_points_to_v5_38_next():
    report = run_uphill_answer_build_boundary_freeze()

    assert report.metadata["next_milestone"] == (
        "V5.38 immediate parent uphill answer consumption boundary"
    )


def run_all_tests():
    tests = [
        test_v5_37_9_boundary_freeze_passes,
        test_v5_37_9_boundary_freeze_requires_trace_matrix,
        test_v5_37_9_boundary_freeze_freezes_v5_37_layers,
        test_v5_37_9_boundary_freeze_allows_uphill_packet_build_only,
        test_v5_37_9_boundary_freeze_does_not_consume_or_complete_parent,
        test_v5_37_9_boundary_freeze_does_not_reopen_lower_boundaries,
        test_v5_37_9_boundary_freeze_preserves_runtime_boundaries,
        test_v5_37_9_boundary_freeze_points_to_v5_38_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.37.9 uphill answer build boundary freeze")


if __name__ == "__main__":
    run_all_tests()