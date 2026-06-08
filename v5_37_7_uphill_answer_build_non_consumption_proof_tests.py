from __future__ import annotations

from objective_agent_uphill_answer_build_non_consumption_proof import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_VERSION,
    run_uphill_answer_build_non_consumption_proof,
    validate_uphill_answer_build_non_consumption_proof_report,
)


def test_v5_37_7_non_consumption_proof_passes():
    report = run_uphill_answer_build_non_consumption_proof()
    validation = validate_uphill_answer_build_non_consumption_proof_report(report)

    assert report.version == (
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_NON_CONSUMPTION_PROOF_STATUS_PASSED
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_37_7_non_consumption_proof_requires_executor_proof():
    report = run_uphill_answer_build_non_consumption_proof()

    assert report.executor_proof_passed is True
    assert report.execution_id
    assert report.handler_id == "v5_37_4_uphill_answer_build_handler"
    assert report.result_ref


def test_v5_37_7_non_consumption_proof_confirms_holder_outputs():
    report = run_uphill_answer_build_non_consumption_proof()

    assert report.holder_has_build_result is True
    assert report.holder_has_uphill_answer_packet is True
    assert report.build_result_valid is True
    assert report.answer_packet_id
    assert report.answer_packet_kind == "objective_agent_uphill_answer_packet"
    assert report.answer_direction == "uphill"


def test_v5_37_7_non_consumption_proof_confirms_build_only():
    report = run_uphill_answer_build_non_consumption_proof()

    assert report.builds_uphill_answer is True
    assert report.creates_uphill_answer_packet is True
    assert report.packet_only_boundary is True
    assert report.uses_runtime_executor is True
    assert report.proves_uphill_build_without_parent_consumption is True


def test_v5_37_7_non_consumption_proof_preserves_source_and_parent_refs():
    report = run_uphill_answer_build_non_consumption_proof()

    assert report.source_node_id == "child_node"
    assert report.parent_source_node_id == "parent_node"
    assert report.parent_question_id == "parent_question_v5_37_6"


def test_v5_37_7_non_consumption_proof_does_not_consume_or_complete_parent():
    report = run_uphill_answer_build_non_consumption_proof()

    assert report.consumes_uphill_answer_at_parent is False
    assert report.marks_parent_or_root_complete is False
    assert report.marks_workflow_ready is False


def test_v5_37_7_non_consumption_proof_does_not_reopen_lower_boundaries():
    report = run_uphill_answer_build_non_consumption_proof()

    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False
    assert report.rolls_prerequisite_readiness is False


def test_v5_37_7_non_consumption_proof_preserves_runtime_boundaries():
    report = run_uphill_answer_build_non_consumption_proof()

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


def test_v5_37_7_non_consumption_proof_points_to_trace_matrix_next():
    report = run_uphill_answer_build_non_consumption_proof()

    assert report.metadata["next_milestone"] == (
        "V5.37.8 uphill answer build trace matrix"
    )


def run_all_tests():
    tests = [
        test_v5_37_7_non_consumption_proof_passes,
        test_v5_37_7_non_consumption_proof_requires_executor_proof,
        test_v5_37_7_non_consumption_proof_confirms_holder_outputs,
        test_v5_37_7_non_consumption_proof_confirms_build_only,
        test_v5_37_7_non_consumption_proof_preserves_source_and_parent_refs,
        test_v5_37_7_non_consumption_proof_does_not_consume_or_complete_parent,
        test_v5_37_7_non_consumption_proof_does_not_reopen_lower_boundaries,
        test_v5_37_7_non_consumption_proof_preserves_runtime_boundaries,
        test_v5_37_7_non_consumption_proof_points_to_trace_matrix_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.37.7 uphill answer build non-consumption proof")


if __name__ == "__main__":
    run_all_tests()