from __future__ import annotations

import inspect

from objective_agent_provider_candidate_runtime_visibility_handler import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE,
)
from objective_agent_provider_candidate_visibility_executor_trace_matrix import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_VERSION,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_EXECUTOR_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_MISSING_INTAKE_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_REGISTRY_READY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_UNSAFE_VISIBLE_BLOCKED,
    format_provider_candidate_visibility_executor_trace_matrix_report,
    objective_agent_provider_candidate_visibility_executor_trace_matrix_boundary_summary,
    run_provider_candidate_visibility_executor_trace_matrix,
)


# ============================================================
# PROJECT CRANKSHAFT V5.32.4
# PROVIDER CANDIDATE VISIBILITY EXECUTOR TRACE MATRIX TESTS
# ============================================================
#
# What this test proves:
# - Successful executor visibility proof is traced.
# - Registry readiness is traced.
# - Missing intake blocks safely.
# - Unsafe visible material is validation-blocked.
#
# Boundary:
# - No runtime loop execution.
# - No scanner-driven planning.
# - No child-answer consumption.
# - No child-question prerequisite completion.
# - No workflow readiness rollup.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree mutation.
# - No live provider call.
# - No Judgment routing/control.
# - No organic growth.


def test_provider_candidate_visibility_executor_trace_matrix_contract_exists() -> None:
    import objective_agent_provider_candidate_visibility_executor_trace_matrix

    source = inspect.getsource(
        objective_agent_provider_candidate_visibility_executor_trace_matrix
    )

    assert (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_VERSION
        == "v5_32_4_provider_candidate_visibility_executor_trace_matrix"
    )

    assert "class ObjectiveAgentProviderCandidateVisibilityExecutorTraceRecord" in source
    assert "class ObjectiveAgentProviderCandidateVisibilityExecutorTraceMatrixReport" in source
    assert "def objective_agent_provider_candidate_visibility_executor_trace_matrix_boundary_summary" in source
    assert "def run_provider_candidate_visibility_executor_trace_matrix" in source
    assert "def format_provider_candidate_visibility_executor_trace_matrix_report" in source

    print("PASS: provider_candidate_visibility_executor_trace_matrix_contract_exists")
    print()


def test_provider_candidate_visibility_executor_trace_matrix_boundary_summary_states_rules() -> None:
    summary = objective_agent_provider_candidate_visibility_executor_trace_matrix_boundary_summary()
    text = "\n".join(summary)

    assert "provider candidate visibility executor trace matrix" in text
    assert "successful visibility execution" in text
    assert "visibility handler registry readiness" in text
    assert "missing intake being safely blocked" in text
    assert "unsafe visible material being validation-blocked" in text
    assert "visibility-only" in text
    assert "provider output remains untrusted" in text
    assert "later runtime handler" in text
    assert "does not consume child answers" in text
    assert "does not complete child-question prerequisites" in text
    assert "does not roll prerequisite readiness" in text
    assert "does not mark workflow ready" in text
    assert "does not mutate workflow or node metadata" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not run a runtime loop" in text
    assert "does not call live Ollama/provider" in text
    assert "does not enable organic growth" in text

    print("PASS: provider_candidate_visibility_executor_trace_matrix_boundary_summary_states_rules")
    print()


def test_provider_candidate_visibility_executor_trace_matrix_runs_expected_outcomes() -> None:
    report = run_provider_candidate_visibility_executor_trace_matrix(
        report_id="v5_32_4_visibility_executor_trace_matrix_report",
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_VERSION
    assert report.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_STATUS_PASSED
    assert report.report_id == "v5_32_4_visibility_executor_trace_matrix_report"

    assert report.trace_record_count == 4
    assert len(report.trace_records) == 4

    records_by_id = {
        record.outcome_id: record
        for record in report.trace_records
    }

    assert set(records_by_id) == {
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_EXECUTOR_SUCCESS,
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_REGISTRY_READY,
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_MISSING_INTAKE_BLOCKED,
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_UNSAFE_VISIBLE_BLOCKED,
    }

    executor_success = records_by_id[
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_EXECUTOR_SUCCESS
    ]
    registry_ready = records_by_id[
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_REGISTRY_READY
    ]
    missing_intake = records_by_id[
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_MISSING_INTAKE_BLOCKED
    ]
    unsafe_visible = records_by_id[
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_TRACE_OUTCOME_UNSAFE_VISIBLE_BLOCKED
    ]

    assert executor_success.passed is True
    assert executor_success.expected_pass is True
    assert executor_success.executor_used is True
    assert executor_success.executed_exactly_one_step is True
    assert executor_success.visible_material_status == (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE
    )
    assert executor_success.holder_has_visible_material is True
    assert executor_success.provider_output_remains_untrusted is True
    assert executor_success.requires_later_runtime_handler_for_consumption is True
    assert executor_success.consumes_child_answers is False
    assert executor_success.completes_child_question_prerequisites is False
    assert executor_success.rolls_prerequisite_readiness is False
    assert executor_success.marks_workflow_ready is False
    assert executor_success.mutates_workflow is False
    assert executor_success.mutates_node_metadata is False

    assert registry_ready.passed is True
    assert registry_ready.expected_pass is True
    assert registry_ready.handler_registered is True
    assert registry_ready.handler_callable is True
    assert registry_ready.executor_used is False
    assert registry_ready.consumes_child_answers is False
    assert registry_ready.completes_child_question_prerequisites is False
    assert registry_ready.mutates_workflow is False
    assert registry_ready.mutates_node_metadata is False

    assert missing_intake.passed is True
    assert missing_intake.expected_pass is False
    assert missing_intake.holder_has_visible_material is False
    assert "missing_provider_candidate_runtime_intake_packet" in (
        missing_intake.blocking_flags
    )
    assert missing_intake.mutates_workflow is False
    assert missing_intake.mutates_node_metadata is False
    assert missing_intake.creates_runtime_tasks is False

    assert unsafe_visible.passed is True
    assert unsafe_visible.expected_pass is False
    assert unsafe_visible.visible_material_status == (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE
    )
    assert unsafe_visible.consumes_child_answers is True
    assert unsafe_visible.completes_child_question_prerequisites is True
    assert unsafe_visible.rolls_prerequisite_readiness is True
    assert unsafe_visible.marks_workflow_ready is True
    assert unsafe_visible.mutates_workflow is True
    assert unsafe_visible.mutates_node_metadata is True
    assert any(
        "v5_32_1_visible_material_may_not_consume_child_answers" in flag
        for flag in unsafe_visible.blocking_flags
    )
    assert any(
        "v5_32_1_visible_material_may_not_complete_child_question_prerequisites" in flag
        for flag in unsafe_visible.blocking_flags
    )

    assert report.executor_success_passed is True
    assert report.registry_ready_passed is True
    assert report.missing_intake_blocked_passed is True
    assert report.unsafe_visible_blocked_passed is True

    assert report.success_record_count == 2
    assert report.blocked_safety_record_count == 2
    assert report.visible_material_record_count == 2
    assert report.non_consuming_record_count == 3
    assert report.non_mutating_record_count == 3

    assert report.traces_executor_success is True
    assert report.traces_registry_ready is True
    assert report.traces_missing_intake_block is True
    assert report.traces_unsafe_visible_material_block is True
    assert report.proves_visibility_only is True
    assert report.proves_later_handler_required is True
    assert report.proves_provider_output_remains_untrusted is True
    assert report.proves_no_child_answer_consumption is True
    assert report.proves_no_prerequisite_completion is True
    assert report.proves_no_readiness_rollup is True
    assert report.proves_no_trusted_state_mutation is True

    assert report.runs_runtime_loop is False
    assert report.scans_runtime_state is False
    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False
    assert report.rolls_prerequisite_readiness is False
    assert report.marks_workflow_ready is False
    assert report.mutates_workflow is False
    assert report.mutates_node_metadata is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.calls_live_provider is False
    assert report.organic_growth_enabled is False

    assert report.blocking_flags == []

    print("PASS: provider_candidate_visibility_executor_trace_matrix_runs_expected_outcomes")
    print(format_provider_candidate_visibility_executor_trace_matrix_report(report))
    print()


def test_provider_candidate_visibility_executor_trace_matrix_serializes_to_plain_dict() -> None:
    report = run_provider_candidate_visibility_executor_trace_matrix(
        report_id="v5_32_4_serialization_report",
    )

    payload = report.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_VERSION
    assert payload["report_id"] == "v5_32_4_serialization_report"
    assert payload["passed"] is True
    assert payload["trace_record_count"] == 4
    assert payload["success_record_count"] == 2
    assert payload["blocked_safety_record_count"] == 2
    assert payload["visible_material_record_count"] == 2
    assert payload["non_consuming_record_count"] == 3
    assert payload["non_mutating_record_count"] == 3
    assert payload["proves_visibility_only"] is True
    assert payload["proves_no_child_answer_consumption"] is True
    assert payload["proves_no_prerequisite_completion"] is True
    assert payload["proves_no_trusted_state_mutation"] is True
    assert payload["mutates_workflow"] is False
    assert payload["mutates_node_metadata"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: provider_candidate_visibility_executor_trace_matrix_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_provider_candidate_visibility_executor_trace_matrix_contract_exists()
    test_provider_candidate_visibility_executor_trace_matrix_boundary_summary_states_rules()
    test_provider_candidate_visibility_executor_trace_matrix_runs_expected_outcomes()
    test_provider_candidate_visibility_executor_trace_matrix_serializes_to_plain_dict()