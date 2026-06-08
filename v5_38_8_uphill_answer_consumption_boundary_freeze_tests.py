from __future__ import annotations

from objective_agent_uphill_answer_consumption_boundary_freeze import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_STATUS_PASSED,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_VERSION,
    run_uphill_answer_consumption_boundary_freeze,
    validate_uphill_answer_consumption_boundary_freeze_report,
)


def test_v5_38_8_boundary_freeze_passes():
    report = run_uphill_answer_consumption_boundary_freeze()
    validation = validate_uphill_answer_consumption_boundary_freeze_report(report)

    assert report.version == (
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_38_8_boundary_freeze_requires_trace_matrix():
    report = run_uphill_answer_consumption_boundary_freeze()

    assert report.trace_matrix_passed is True
    assert report.trace_matrix_record_count >= 9


def test_v5_38_8_boundary_freeze_freezes_v5_38_layers():
    report = run_uphill_answer_consumption_boundary_freeze()

    assert report.uphill_answer_consumption_readiness_frozen is True
    assert report.uphill_answer_consumption_contract_frozen is True
    assert report.uphill_answer_consumption_handler_frozen is True
    assert report.uphill_answer_consumption_registry_adapter_frozen is True
    assert report.uphill_answer_consumption_executor_proof_frozen is True
    assert report.uphill_answer_consumption_non_completion_proof_frozen is True
    assert report.uphill_answer_consumption_trace_matrix_frozen is True


def test_v5_38_8_boundary_freeze_allows_parent_consumption_record_only():
    report = run_uphill_answer_consumption_boundary_freeze()

    assert report.immediate_parent_consumption_allowed is True
    assert report.parent_consumption_record_creation_allowed is True
    assert report.consumes_uphill_answer_at_parent is True
    assert report.creates_parent_consumption_record is True
    assert report.immediate_parent_consumption_boundary is True


def test_v5_38_8_boundary_freeze_defers_completion_and_workflow_ready():
    report = run_uphill_answer_consumption_boundary_freeze()

    assert report.parent_root_completion_deferred is True
    assert report.workflow_ready_shortcut_deferred is True

    assert report.marks_parent_or_root_complete is False
    assert report.marks_workflow_ready is False


def test_v5_38_8_boundary_freeze_does_not_reopen_build_or_lower_boundaries():
    report = run_uphill_answer_consumption_boundary_freeze()

    assert report.build_boundaries_remain_closed is True
    assert report.lower_boundaries_remain_closed is True

    assert report.builds_uphill_answer is False
    assert report.creates_uphill_answer_packet is False
    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False
    assert report.rolls_prerequisite_readiness is False


def test_v5_38_8_boundary_freeze_preserves_runtime_boundaries():
    report = run_uphill_answer_consumption_boundary_freeze()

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


def test_v5_38_8_boundary_freeze_points_to_v5_39_next():
    report = run_uphill_answer_consumption_boundary_freeze()

    assert report.metadata["next_milestone"] == (
        "V5.39 parent/root completion boundary"
    )


def run_all_tests():
    tests = [
        test_v5_38_8_boundary_freeze_passes,
        test_v5_38_8_boundary_freeze_requires_trace_matrix,
        test_v5_38_8_boundary_freeze_freezes_v5_38_layers,
        test_v5_38_8_boundary_freeze_allows_parent_consumption_record_only,
        test_v5_38_8_boundary_freeze_defers_completion_and_workflow_ready,
        test_v5_38_8_boundary_freeze_does_not_reopen_build_or_lower_boundaries,
        test_v5_38_8_boundary_freeze_preserves_runtime_boundaries,
        test_v5_38_8_boundary_freeze_points_to_v5_39_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.38.8 uphill answer consumption boundary freeze")


if __name__ == "__main__":
    run_all_tests()