from __future__ import annotations

import inspect

from objective_agent_provider_candidate_intake_trace_matrix import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_ACCEPTED_BUILT,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_NON_CONSUMPTION_PROOF,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_PENDING_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_UNSAFE_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_VERSION,
    format_provider_candidate_intake_trace_matrix_report,
    objective_agent_provider_candidate_intake_trace_matrix_boundary_summary,
    run_provider_candidate_intake_trace_matrix,
)
from objective_agent_provider_candidate_review_gate import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_PENDING,
)
from objective_agent_provider_candidate_runtime_intake import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BUILT,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
)


# ============================================================
# PROJECT CRANKSHAFT V5.31.5
# PROVIDER CANDIDATE INTAKE TRACE MATRIX TESTS
# ============================================================
#
# What this test proves:
# - Accepted review can build runtime intake.
# - Pending review blocks runtime intake.
# - Unsafe intake mutation is validation-blocked.
# - Non-consumption proof still passes.
#
# Boundary:
# - No live Ollama/provider call.
# - No runtime step execution.
# - No loop/scanner/planner integration.
# - No trusted state mutation.
# - No child-answer consumption.
# - No child-question prerequisite completion.
# - No workflow readiness rollup.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree mutation.
# - No Judgment routing/control.
# - No organic growth.


def test_provider_candidate_intake_trace_matrix_contract_exists() -> None:
    import objective_agent_provider_candidate_intake_trace_matrix

    source = inspect.getsource(objective_agent_provider_candidate_intake_trace_matrix)

    assert (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_VERSION
        == "v5_31_5_provider_candidate_intake_trace_matrix"
    )

    assert "class ObjectiveAgentProviderCandidateIntakeTraceRecord" in source
    assert "class ObjectiveAgentProviderCandidateIntakeTraceMatrixReport" in source
    assert "def objective_agent_provider_candidate_intake_trace_matrix_boundary_summary" in source
    assert "def run_provider_candidate_intake_trace_matrix" in source
    assert "def format_provider_candidate_intake_trace_matrix_report" in source

    print("PASS: provider_candidate_intake_trace_matrix_contract_exists")
    print()


def test_provider_candidate_intake_trace_matrix_boundary_summary_states_matrix_rules() -> None:
    summary = objective_agent_provider_candidate_intake_trace_matrix_boundary_summary()
    text = "\n".join(summary)

    assert "provider candidate intake trace matrix" in text
    assert "accepted review becoming a runtime intake packet" in text
    assert "pending review being blocked from runtime intake" in text
    assert "unsafe intake mutation being blocked by validation" in text
    assert "non-consumption proof" in text
    assert "requires accepted review" in text
    assert "eligible only for a later runtime handler" in text
    assert "provider output remains untrusted" in text
    assert "does not consume child answers" in text
    assert "does not complete child-question prerequisites" in text
    assert "does not roll prerequisite readiness" in text
    assert "does not build or consume uphill answers" in text
    assert "does not mark workflow ready" in text
    assert "does not mutate trusted state" in text
    assert "does not mutate workflow or node metadata" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not execute runtime steps" in text
    assert "does not make provider output trusted state" in text

    print("PASS: provider_candidate_intake_trace_matrix_boundary_summary_states_matrix_rules")
    print()


def test_provider_candidate_intake_trace_matrix_runs_expected_outcomes() -> None:
    report = run_provider_candidate_intake_trace_matrix(
        report_id="v5_31_5_provider_candidate_intake_trace_matrix_report",
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_VERSION
    assert report.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_STATUS_PASSED
    assert report.report_id == "v5_31_5_provider_candidate_intake_trace_matrix_report"

    assert report.trace_record_count == 4
    assert len(report.trace_records) == 4

    records_by_id = {
        record.outcome_id: record
        for record in report.trace_records
    }

    assert set(records_by_id) == {
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_ACCEPTED_BUILT,
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_PENDING_BLOCKED,
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_UNSAFE_BLOCKED,
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_NON_CONSUMPTION_PROOF,
    }

    accepted = records_by_id[OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_ACCEPTED_BUILT]
    pending = records_by_id[OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_PENDING_BLOCKED]
    unsafe = records_by_id[OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_UNSAFE_BLOCKED]
    non_consumption = records_by_id[
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_OUTCOME_NON_CONSUMPTION_PROOF
    ]

    assert accepted.passed is True
    assert accepted.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert accepted.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert accepted.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
    assert accepted.review_decision == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME
    assert accepted.intake_status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BUILT
    assert accepted.runtime_target == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER
    assert accepted.eligible_for_later_runtime_handler is True
    assert accepted.provider_output_remains_untrusted is True
    assert accepted.consumes_child_answers is False
    assert accepted.completes_child_question_prerequisites is False
    assert accepted.rolls_prerequisite_readiness is False
    assert accepted.marks_workflow_ready is False
    assert accepted.mutates_trusted_state is False

    assert pending.passed is True
    assert pending.review_decision == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_PENDING
    assert pending.intake_status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BLOCKED
    assert pending.eligible_for_later_runtime_handler is False
    assert pending.consumes_child_answers is False
    assert pending.completes_child_question_prerequisites is False

    assert unsafe.passed is True
    assert unsafe.intake_status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BUILT
    assert unsafe.consumes_child_answers is True
    assert unsafe.completes_child_question_prerequisites is True
    assert unsafe.rolls_prerequisite_readiness is True
    assert unsafe.marks_workflow_ready is True
    assert unsafe.mutates_trusted_state is True
    assert unsafe.mutates_workflow is True
    assert unsafe.mutates_node_metadata is True
    assert any(
        "v5_31_3_runtime_intake_may_not_consume_child_answers" in flag
        for flag in unsafe.blocking_flags
    )
    assert any(
        "v5_31_3_runtime_intake_may_not_complete_child_question_prerequisites" in flag
        for flag in unsafe.blocking_flags
    )

    assert non_consumption.passed is True
    assert non_consumption.consumes_child_answers is False
    assert non_consumption.completes_child_question_prerequisites is False
    assert non_consumption.rolls_prerequisite_readiness is False
    assert non_consumption.marks_workflow_ready is False
    assert non_consumption.mutates_trusted_state is False
    assert non_consumption.mutates_workflow is False
    assert non_consumption.mutates_node_metadata is False

    assert report.accepted_intake_built_passed is True
    assert report.pending_review_blocked_passed is True
    assert report.unsafe_mutation_blocked_passed is True
    assert report.non_consumption_proof_passed is True

    assert report.built_intake_count == 3
    assert report.blocked_intake_count == 1
    assert report.eligible_later_handler_count == 3
    assert report.unsafe_block_count == 1
    assert report.non_consuming_record_count == 3

    assert report.traces_accepted_intake is True
    assert report.traces_pending_review_block is True
    assert report.traces_unsafe_mutation_block is True
    assert report.traces_non_consumption_proof is True

    assert report.proves_intake_requires_accepted_review is True
    assert report.proves_intake_requires_later_handler is True
    assert report.proves_provider_output_remains_untrusted is True
    assert report.proves_no_prerequisite_completion is True
    assert report.proves_no_child_answer_consumption is True
    assert report.proves_no_workflow_readiness_rollup is True
    assert report.proves_no_trusted_state_mutation is True

    assert report.executes_runtime_step is False
    assert report.scans_runtime_state is False
    assert report.plans_runtime_step is False
    assert report.runs_runtime_loop is False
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

    assert report.blocking_flags == []

    print("PASS: provider_candidate_intake_trace_matrix_runs_expected_outcomes")
    print(format_provider_candidate_intake_trace_matrix_report(report))
    print()


def test_provider_candidate_intake_trace_matrix_serializes_to_plain_dict() -> None:
    report = run_provider_candidate_intake_trace_matrix(
        report_id="v5_31_5_serialization_trace_matrix",
    )

    payload = report.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_VERSION
    assert payload["report_id"] == "v5_31_5_serialization_trace_matrix"
    assert payload["trace_record_count"] == 4
    assert payload["built_intake_count"] == 3
    assert payload["blocked_intake_count"] == 1
    assert payload["unsafe_block_count"] == 1
    assert payload["non_consuming_record_count"] == 3
    assert payload["proves_no_prerequisite_completion"] is True
    assert payload["proves_no_child_answer_consumption"] is True
    assert payload["proves_no_trusted_state_mutation"] is True
    assert payload["mutates_workflow"] is False
    assert payload["mutates_node_metadata"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: provider_candidate_intake_trace_matrix_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_provider_candidate_intake_trace_matrix_contract_exists()
    test_provider_candidate_intake_trace_matrix_boundary_summary_states_matrix_rules()
    test_provider_candidate_intake_trace_matrix_runs_expected_outcomes()
    test_provider_candidate_intake_trace_matrix_serializes_to_plain_dict()