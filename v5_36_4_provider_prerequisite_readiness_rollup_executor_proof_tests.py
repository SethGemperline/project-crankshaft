from __future__ import annotations

from objective_agent_provider_prerequisite_readiness_rollup_executor_proof import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_VERSION,
    run_provider_prerequisite_readiness_rollup_executor_proof,
    validate_provider_prerequisite_readiness_rollup_executor_proof_report,
)
from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
)

def test_v5_36_4_executor_proof_passes():
    report = run_provider_prerequisite_readiness_rollup_executor_proof()
    validation = validate_provider_prerequisite_readiness_rollup_executor_proof_report(
        report
    )

    assert report.version == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_ROLLUP_EXECUTOR_PROOF_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_36_4_executor_proof_uses_registry_plan_and_executor():
    report = run_provider_prerequisite_readiness_rollup_executor_proof()

    assert report.registry_valid is True
    assert report.handler_map_contains_step is True
    assert report.plan_valid is True
    assert report.execution_valid is True
    assert report.executed_exactly_one_step is True
    assert report.selected_step_executed is True


def test_v5_36_4_executor_proof_runs_registered_readiness_handler():
    report = run_provider_prerequisite_readiness_rollup_executor_proof()

    assert report.uses_runtime_executor is True
    assert report.uses_registered_readiness_rollup_handler is True
    assert report.uses_exported_handler_map is True
    assert report.handler_id == (
        "v5_36_2_provider_prerequisite_readiness_rollup_handler"
    )


def test_v5_36_4_executor_proof_stores_rollup_result_and_workflow():
    report = run_provider_prerequisite_readiness_rollup_executor_proof()

    assert report.holder_has_rollup_result is True
    assert report.holder_has_updated_workflow is True
    assert report.holder_has_bidirectional_workflow is True
    assert report.rollup_result_valid is True
    assert report.rollup_result_status == "provider_prerequisite_readiness_rolled_up"


def test_v5_36_4_executor_proof_rolls_pending_readiness_only():
    report = run_provider_prerequisite_readiness_rollup_executor_proof()

    assert report.rolls_prerequisite_readiness is True
    assert report.mutates_workflow is True

    assert report.workflow_status_after_rollup == (
        OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING
    )
    assert report.ready_to_answer_uphill_after_rollup is False
    assert report.complete_prerequisite_count_after_rollup == 1
    assert report.pending_prerequisite_count_after_rollup == 1


def test_v5_36_4_executor_proof_does_not_consume_complete_or_build_uphill():
    report = run_provider_prerequisite_readiness_rollup_executor_proof()

    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False
    assert report.builds_uphill_answers is False
    assert report.consumes_uphill_answers is False
    assert report.marks_workflow_ready is False


def test_v5_36_4_executor_proof_preserves_runtime_boundaries():
    report = run_provider_prerequisite_readiness_rollup_executor_proof()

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


def test_v5_36_4_executor_proof_points_to_non_uphill_proof_next():
    report = run_provider_prerequisite_readiness_rollup_executor_proof()

    assert report.metadata["next_milestone"] == (
        "V5.36.5 provider readiness rollup non-uphill proof"
    )


def run_all_tests():
    tests = [
        test_v5_36_4_executor_proof_passes,
        test_v5_36_4_executor_proof_uses_registry_plan_and_executor,
        test_v5_36_4_executor_proof_runs_registered_readiness_handler,
        test_v5_36_4_executor_proof_stores_rollup_result_and_workflow,
        test_v5_36_4_executor_proof_rolls_pending_readiness_only,
        test_v5_36_4_executor_proof_does_not_consume_complete_or_build_uphill,
        test_v5_36_4_executor_proof_preserves_runtime_boundaries,
        test_v5_36_4_executor_proof_points_to_non_uphill_proof_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.36.4 provider prerequisite readiness rollup executor proof")


if __name__ == "__main__":
    run_all_tests()