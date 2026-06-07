from __future__ import annotations

import inspect

from objective_agent_provider_candidate_intake_non_consumption_proof import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_VERSION,
    format_provider_candidate_intake_non_consumption_proof_report,
    objective_agent_provider_candidate_intake_non_consumption_boundary_summary,
    run_provider_candidate_intake_non_consumption_proof,
)
from objective_agent_provider_candidate_runtime_intake import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BUILT,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
)
from objective_agent_provider_output_candidate_material import (
    OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_STATUS_BUILT,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
)


# ============================================================
# PROJECT CRANKSHAFT V5.31.4
# PROVIDER CANDIDATE INTAKE NON-CONSUMPTION PROOF TESTS
# ============================================================
#
# What this test proves:
# - Provider candidate chain can reach runtime-intake packet.
# - Runtime-intake packet remains packet-only.
# - No child answers are consumed.
# - No child-question prerequisites are completed.
# - No workflow/node/runtime state is mutated.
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


def test_provider_candidate_intake_non_consumption_contract_exists() -> None:
    import objective_agent_provider_candidate_intake_non_consumption_proof

    source = inspect.getsource(
        objective_agent_provider_candidate_intake_non_consumption_proof
    )

    assert (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_VERSION
        == "v5_31_4_provider_candidate_intake_non_consumption_proof"
    )

    assert "class ObjectiveAgentProviderCandidateIntakeNonConsumptionProofReport" in source
    assert "def objective_agent_provider_candidate_intake_non_consumption_boundary_summary" in source
    assert "def run_provider_candidate_intake_non_consumption_proof" in source
    assert "def format_provider_candidate_intake_non_consumption_proof_report" in source

    print("PASS: provider_candidate_intake_non_consumption_contract_exists")
    print()


def test_provider_candidate_intake_non_consumption_boundary_summary_states_proof_rules() -> None:
    summary = objective_agent_provider_candidate_intake_non_consumption_boundary_summary()
    text = "\n".join(summary)

    assert "provider candidate runtime intake is non-consuming" in text
    assert "deterministic provider probe" in text
    assert "candidate material" in text
    assert "accepted review" in text
    assert "runtime intake packet" in text
    assert "packet-only" in text
    assert "later runtime handler" in text
    assert "remains untrusted" in text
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
    assert "does not scan, plan, or run the runtime loop" in text
    assert "does not make provider output trusted state" in text

    print("PASS: provider_candidate_intake_non_consumption_boundary_summary_states_proof_rules")
    print()


def test_provider_candidate_intake_non_consumption_proof_passes() -> None:
    report = run_provider_candidate_intake_non_consumption_proof(
        report_id="v5_31_4_non_consumption_proof_report",
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_VERSION
    assert report.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_STATUS_PASSED
    assert report.report_id == "v5_31_4_non_consumption_proof_report"

    assert report.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert report.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert report.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE

    assert report.candidate_material_valid is True
    assert report.candidate_material_status == OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_STATUS_BUILT

    assert report.accepted_for_runtime_consideration is True
    assert report.accepted_as_trusted_state is False

    assert report.intake_valid is True
    assert report.intake_status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BUILT
    assert report.runtime_target == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER
    assert report.eligible_for_later_runtime_handler is True
    assert report.runtime_handler_required_for_state_change is True
    assert report.provider_output_remains_untrusted is True

    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False
    assert report.rolls_prerequisite_readiness is False
    assert report.builds_uphill_answers is False
    assert report.consumes_uphill_answers is False
    assert report.marks_workflow_ready is False

    assert report.mutates_trusted_state is False
    assert report.mutates_agent_registry is False
    assert report.mutates_workflow is False
    assert report.mutates_node_metadata is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False

    assert report.proves_provider_candidate_chain is True
    assert report.proves_intake_is_packet_only is True
    assert report.proves_later_handler_required is True
    assert report.proves_no_prerequisite_completion is True
    assert report.proves_no_child_answer_consumption is True
    assert report.proves_no_workflow_readiness_rollup is True
    assert report.proves_no_trusted_state_mutation is True

    assert report.executes_runtime_step is False
    assert report.scans_runtime_state is False
    assert report.plans_runtime_step is False
    assert report.runs_runtime_loop is False
    assert report.recursive_execution_started is False
    assert report.calls_live_provider is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False

    assert report.blocking_flags == []

    print("PASS: provider_candidate_intake_non_consumption_proof_passes")
    print(format_provider_candidate_intake_non_consumption_proof_report(report))
    print()


def test_provider_candidate_intake_non_consumption_report_serializes_to_plain_dict() -> None:
    report = run_provider_candidate_intake_non_consumption_proof(
        report_id="v5_31_4_serialization_report",
    )

    payload = report.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_NON_CONSUMPTION_PROOF_VERSION
    assert payload["report_id"] == "v5_31_4_serialization_report"
    assert payload["passed"] is True
    assert payload["consumes_child_answers"] is False
    assert payload["completes_child_question_prerequisites"] is False
    assert payload["rolls_prerequisite_readiness"] is False
    assert payload["marks_workflow_ready"] is False
    assert payload["mutates_trusted_state"] is False
    assert payload["mutates_workflow"] is False
    assert payload["mutates_node_metadata"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: provider_candidate_intake_non_consumption_report_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_provider_candidate_intake_non_consumption_contract_exists()
    test_provider_candidate_intake_non_consumption_boundary_summary_states_proof_rules()
    test_provider_candidate_intake_non_consumption_proof_passes()
    test_provider_candidate_intake_non_consumption_report_serializes_to_plain_dict()