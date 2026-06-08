from __future__ import annotations

from objective_agent_uphill_answer_consumption import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_ID,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED,
)
from objective_agent_uphill_answer_consumption_executor_proof import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_VERSION,
    run_uphill_answer_consumption_executor_proof,
    validate_uphill_answer_consumption_executor_proof_report,
)


def test_v5_38_5_executor_proof_passes():
    report = run_uphill_answer_consumption_executor_proof()
    validation = validate_uphill_answer_consumption_executor_proof_report(report)

    assert report.version == (
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_EXECUTOR_PROOF_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_38_5_executor_proof_uses_registry_plan_and_executor():
    report = run_uphill_answer_consumption_executor_proof()

    assert report.registry_valid is True
    assert report.handler_map_contains_step is True
    assert report.plan_valid is True
    assert report.execution_valid is True
    assert report.executed_exactly_one_step is True
    assert report.selected_step_executed is True


def test_v5_38_5_executor_proof_runs_registered_consumption_handler():
    report = run_uphill_answer_consumption_executor_proof()

    assert report.uses_runtime_executor is True
    assert report.uses_registered_uphill_answer_consumption_handler is True
    assert report.uses_exported_handler_map is True
    assert report.handler_id == OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_ID


def test_v5_38_5_executor_proof_stores_consumption_result_and_record():
    report = run_uphill_answer_consumption_executor_proof()

    assert report.holder_has_consumption_contract is True
    assert report.holder_has_consumption_result is True
    assert report.holder_has_parent_consumption_record is True
    assert report.consumption_result_valid is True
    assert report.consumption_result_status == (
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
    )


def test_v5_38_5_executor_proof_consumes_at_parent_boundary():
    report = run_uphill_answer_consumption_executor_proof()

    assert report.consumes_uphill_answer_at_parent is True
    assert report.creates_parent_consumption_record is True
    assert report.immediate_parent_consumption_boundary is True

    assert report.parent_consumption_record_id
    assert report.parent_consumption_record_kind == (
        "objective_agent_uphill_answer_parent_consumption_record"
    )


def test_v5_38_5_executor_proof_preserves_packet_child_parent_refs():
    report = run_uphill_answer_consumption_executor_proof()

    assert report.source_packet_id == "v5_38_5_uphill_answer_packet"
    assert report.workflow_id == "v5_38_5_ready_workflow"
    assert report.child_source_node_id == "child_node"
    assert report.immediate_parent_node_id == "parent_node"
    assert report.parent_question_id == "parent_question_v5_38_5"
    assert report.answer_direction == "uphill"


def test_v5_38_5_executor_proof_does_not_complete_parent_or_workflow():
    report = run_uphill_answer_consumption_executor_proof()

    assert report.marks_parent_or_root_complete is False
    assert report.marks_workflow_ready is False


def test_v5_38_5_executor_proof_does_not_reopen_build_or_lower_boundaries():
    report = run_uphill_answer_consumption_executor_proof()

    assert report.builds_uphill_answer is False
    assert report.creates_uphill_answer_packet is False
    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False
    assert report.rolls_prerequisite_readiness is False


def test_v5_38_5_executor_proof_preserves_runtime_boundaries():
    report = run_uphill_answer_consumption_executor_proof()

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


def test_v5_38_5_executor_proof_points_to_non_completion_next():
    report = run_uphill_answer_consumption_executor_proof()

    assert report.metadata["next_milestone"] == (
        "V5.38.6 uphill answer consumption non-completion proof"
    )


def run_all_tests():
    tests = [
        test_v5_38_5_executor_proof_passes,
        test_v5_38_5_executor_proof_uses_registry_plan_and_executor,
        test_v5_38_5_executor_proof_runs_registered_consumption_handler,
        test_v5_38_5_executor_proof_stores_consumption_result_and_record,
        test_v5_38_5_executor_proof_consumes_at_parent_boundary,
        test_v5_38_5_executor_proof_preserves_packet_child_parent_refs,
        test_v5_38_5_executor_proof_does_not_complete_parent_or_workflow,
        test_v5_38_5_executor_proof_does_not_reopen_build_or_lower_boundaries,
        test_v5_38_5_executor_proof_preserves_runtime_boundaries,
        test_v5_38_5_executor_proof_points_to_non_completion_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.38.5 uphill answer consumption executor proof")


if __name__ == "__main__":
    run_all_tests()