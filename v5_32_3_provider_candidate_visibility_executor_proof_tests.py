from __future__ import annotations

import inspect

from objective_agent_provider_candidate_runtime_visibility_handler import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE,
)
from objective_agent_provider_candidate_visibility_executor_proof import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_VERSION,
    format_provider_candidate_visibility_executor_proof_report,
    objective_agent_provider_candidate_visibility_executor_proof_boundary_summary,
    run_provider_candidate_visibility_executor_proof,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
)
from objective_agent_runtime_executor import (
    OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
)


# ============================================================
# PROJECT CRANKSHAFT V5.32.3
# PROVIDER CANDIDATE VISIBILITY EXECUTOR PROOF TESTS
# ============================================================
#
# What this test proves:
# - Registered provider candidate visibility handler can be executed through
#   the real V5.25 one-step executor.
# - The executor executes exactly one planned step.
# - Runtime-visible provider candidate material is stored in holder.
# - The material remains untrusted and non-consuming.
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


def test_provider_candidate_visibility_executor_proof_contract_exists() -> None:
    import objective_agent_provider_candidate_visibility_executor_proof

    source = inspect.getsource(
        objective_agent_provider_candidate_visibility_executor_proof
    )

    assert (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_VERSION
        == "v5_32_3_provider_candidate_visibility_executor_proof"
    )

    assert "class ObjectiveAgentProviderCandidateVisibilityExecutorProofReport" in source
    assert "def objective_agent_provider_candidate_visibility_executor_proof_boundary_summary" in source
    assert "def run_provider_candidate_visibility_executor_proof" in source
    assert "def format_provider_candidate_visibility_executor_proof_report" in source

    print("PASS: provider_candidate_visibility_executor_proof_contract_exists")
    print()


def test_provider_candidate_visibility_executor_boundary_summary_states_rules() -> None:
    summary = objective_agent_provider_candidate_visibility_executor_proof_boundary_summary()
    text = "\n".join(summary)

    assert "provider candidate visibility through the runtime executor" in text
    assert "deterministic provider candidate runtime intake packet" in text
    assert "V5.32.2 registry adapter" in text
    assert "executor-compatible handler map" in text
    assert "one planned runtime step" in text
    assert "V5.25 runtime executor" in text
    assert "runtime-visible provider candidate material" in text
    assert "provider output untrusted" in text
    assert "later runtime handler" in text
    assert "does not scan runtime state" in text
    assert "does not run a runtime loop" in text
    assert "does not consume child answers" in text
    assert "does not complete child-question prerequisites" in text
    assert "does not roll prerequisite readiness" in text
    assert "does not mark workflow ready" in text
    assert "does not mutate workflow or node metadata" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not call live Ollama/provider" in text
    assert "does not enable organic growth" in text

    print("PASS: provider_candidate_visibility_executor_boundary_summary_states_rules")
    print()


def test_provider_candidate_visibility_executor_proof_passes() -> None:
    report = run_provider_candidate_visibility_executor_proof(
        report_id="v5_32_3_visibility_executor_proof_report",
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_VERSION
    assert report.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_STATUS_PASSED
    assert report.report_id == "v5_32_3_visibility_executor_proof_report"

    assert report.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert report.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert report.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE

    assert report.registry_valid is True
    assert report.handler_map_count == 1
    assert report.handler_map_contains_step is True

    assert report.plan_valid is True
    assert report.plan_id == "v5_32_3_visibility_executor_plan"
    assert report.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION

    assert report.execution_valid is True
    assert report.execution_status == OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED
    assert report.executed_exactly_one_step is True
    assert report.selected_step_executed is True
    assert report.handler_id == "v5_32_1_provider_candidate_runtime_visibility_handler"
    assert report.result_ref.startswith("visible_provider_candidate_")

    assert report.visible_material_valid is True
    assert report.visible_material_status == (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE
    )
    assert report.holder_has_visible_material is True
    assert report.provider_output_remains_untrusted is True
    assert report.requires_later_runtime_handler_for_consumption is True

    assert report.uses_runtime_executor is True
    assert report.uses_registered_visibility_handler is True
    assert report.uses_exported_handler_map is True
    assert report.proves_one_step_visibility_execution is True
    assert report.proves_visibility_only is True

    assert report.scans_runtime_state is False
    assert report.chooses_next_step is False
    assert report.runs_loop is False

    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False
    assert report.rolls_prerequisite_readiness is False
    assert report.builds_uphill_answers is False
    assert report.consumes_uphill_answers is False
    assert report.marks_workflow_ready is False

    assert report.mutates_agent_registry is False
    assert report.mutates_leaf_registry is False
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

    print("PASS: provider_candidate_visibility_executor_proof_passes")
    print(format_provider_candidate_visibility_executor_proof_report(report))
    print()


def test_provider_candidate_visibility_executor_proof_serializes_to_plain_dict() -> None:
    report = run_provider_candidate_visibility_executor_proof(
        report_id="v5_32_3_serialization_report",
    )

    payload = report.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_VERSION
    assert payload["report_id"] == "v5_32_3_serialization_report"
    assert payload["passed"] is True
    assert payload["uses_runtime_executor"] is True
    assert payload["executed_exactly_one_step"] is True
    assert payload["holder_has_visible_material"] is True
    assert payload["provider_output_remains_untrusted"] is True
    assert payload["requires_later_runtime_handler_for_consumption"] is True
    assert payload["consumes_child_answers"] is False
    assert payload["completes_child_question_prerequisites"] is False
    assert payload["rolls_prerequisite_readiness"] is False
    assert payload["marks_workflow_ready"] is False
    assert payload["mutates_workflow"] is False
    assert payload["mutates_node_metadata"] is False
    assert payload["creates_runtime_tasks"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: provider_candidate_visibility_executor_proof_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_provider_candidate_visibility_executor_proof_contract_exists()
    test_provider_candidate_visibility_executor_boundary_summary_states_rules()
    test_provider_candidate_visibility_executor_proof_passes()
    test_provider_candidate_visibility_executor_proof_serializes_to_plain_dict()