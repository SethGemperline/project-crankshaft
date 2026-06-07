from __future__ import annotations

import inspect

from objective_agent_provider_candidate_intake_trace_matrix import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_INTAKE_TRACE_MATRIX_STATUS_PASSED,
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
from objective_agent_v5_31_provider_candidate_intake_freeze import (
    OBJECTIVE_AGENT_V5_31_PROVIDER_CANDIDATE_INTAKE_FREEZE_STATUS_PASSED,
    OBJECTIVE_AGENT_V5_31_PROVIDER_CANDIDATE_INTAKE_FREEZE_VERSION,
    build_objective_agent_v5_31_provider_candidate_intake_module_inventory,
    format_objective_agent_v5_31_provider_candidate_intake_freeze_report,
    objective_agent_v5_31_provider_candidate_intake_freeze_boundary_summary,
    run_objective_agent_v5_31_provider_candidate_intake_freeze_validation,
)


# ============================================================
# PROJECT CRANKSHAFT V5.31.6
# PROVIDER CANDIDATE INTAKE BOUNDARY FREEZE TESTS
# ============================================================
#
# What this test proves:
# - V5.31 provider candidate intake boundary is frozen.
# - Provider output can reach packet-only runtime intake.
# - It remains untrusted and non-consuming.
# - Non-consumption proof and trace matrix pass.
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


def test_v5_31_provider_candidate_intake_freeze_contract_exists() -> None:
    import objective_agent_v5_31_provider_candidate_intake_freeze

    source = inspect.getsource(objective_agent_v5_31_provider_candidate_intake_freeze)

    assert (
        OBJECTIVE_AGENT_V5_31_PROVIDER_CANDIDATE_INTAKE_FREEZE_VERSION
        == "v5_31_6_provider_candidate_intake_boundary_freeze"
    )

    assert "class ObjectiveAgentV531ProviderCandidateIntakeFreezeModuleRecord" in source
    assert "class ObjectiveAgentV531ProviderCandidateIntakeFreezeReport" in source
    assert "def build_objective_agent_v5_31_provider_candidate_intake_module_inventory" in source
    assert "def objective_agent_v5_31_provider_candidate_intake_freeze_boundary_summary" in source
    assert "def run_objective_agent_v5_31_provider_candidate_intake_freeze_validation" in source
    assert "def format_objective_agent_v5_31_provider_candidate_intake_freeze_report" in source

    print("PASS: v5_31_provider_candidate_intake_freeze_contract_exists")
    print()


def test_v5_31_provider_candidate_intake_module_inventory_lists_layers() -> None:
    inventory = build_objective_agent_v5_31_provider_candidate_intake_module_inventory()

    labels = [record.slice_label for record in inventory]
    modules = [record.module_name for record in inventory]
    versions = [record.version for record in inventory]

    assert len(inventory) == 5
    assert labels == [
        "V5.31.1",
        "V5.31.2",
        "V5.31.3",
        "V5.31.4",
        "V5.31.5",
    ]

    assert "objective_agent_provider_output_candidate_material.py" in modules
    assert "objective_agent_provider_candidate_review_gate.py" in modules
    assert "objective_agent_provider_candidate_runtime_intake.py" in modules
    assert "objective_agent_provider_candidate_intake_non_consumption_proof.py" in modules
    assert "objective_agent_provider_candidate_intake_trace_matrix.py" in modules

    assert "v5_31_1_provider_output_candidate_material" in versions
    assert "v5_31_2_provider_candidate_review_gate" in versions
    assert "v5_31_3_provider_candidate_runtime_intake_packet" in versions
    assert "v5_31_4_provider_candidate_intake_non_consumption_proof" in versions
    assert "v5_31_5_provider_candidate_intake_trace_matrix" in versions

    print("PASS: v5_31_provider_candidate_intake_module_inventory_lists_layers")
    print()


def test_v5_31_provider_candidate_intake_freeze_boundary_summary_states_freeze_rules() -> None:
    summary = objective_agent_v5_31_provider_candidate_intake_freeze_boundary_summary()
    text = "\n".join(summary)

    assert "provider candidate intake boundary" in text
    assert "untrusted candidate material" in text
    assert "reviewed without becoming trusted state" in text
    assert "packet-only runtime intake" in text
    assert "later runtime handler" in text
    assert "remains untrusted" in text
    assert "non-consumption proof passes" in text
    assert "intake trace matrix passes" in text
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

    print("PASS: v5_31_provider_candidate_intake_freeze_boundary_summary_states_freeze_rules")
    print()


def test_v5_31_provider_candidate_intake_freeze_validation_passes() -> None:
    report = run_objective_agent_v5_31_provider_candidate_intake_freeze_validation(
        report_id="v5_31_6_provider_candidate_intake_freeze_report",
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_V5_31_PROVIDER_CANDIDATE_INTAKE_FREEZE_VERSION
    assert report.status == OBJECTIVE_AGENT_V5_31_PROVIDER_CANDIDATE_INTAKE_FREEZE_STATUS_PASSED
    assert report.report_id == "v5_31_6_provider_candidate_intake_freeze_report"

    assert report.module_inventory_count == 5
    assert len(report.module_records) == 5

    assert report.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert report.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert report.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE

    assert report.candidate_material_valid is True
    assert report.candidate_material_status == OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_STATUS_BUILT
    assert report.candidate_material_untrusted is True

    assert report.review_gate_valid is True
    assert report.accepted_for_runtime_consideration is True
    assert report.review_accepted_as_trusted_state is False

    assert report.runtime_intake_valid is True
    assert report.runtime_intake_status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BUILT
    assert report.runtime_target == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER
    assert report.eligible_for_later_runtime_handler is True
    assert report.runtime_handler_required_for_state_change is True
    assert report.provider_output_remains_untrusted is True

    assert report.non_consumption_proof_passed is True
    assert report.trace_matrix_passed is True
    assert report.trace_matrix_record_count == 4
    assert report.trace_matrix_built_intake_count == 3
    assert report.trace_matrix_blocked_intake_count == 1
    assert report.trace_matrix_unsafe_block_count == 1
    assert report.trace_matrix_non_consuming_record_count == 3

    assert report.freezes_candidate_material_contract is True
    assert report.freezes_candidate_review_gate is True
    assert report.freezes_runtime_intake_packet is True
    assert report.freezes_non_consumption_proof is True
    assert report.freezes_intake_trace_matrix is True

    assert report.provider_output_can_become_candidate_material is True
    assert report.candidate_material_can_be_reviewed is True
    assert report.accepted_review_can_become_runtime_intake is True
    assert report.runtime_intake_is_packet_only is True
    assert report.later_runtime_handler_required is True
    assert report.provider_output_untrusted_until_runtime_handler is True

    assert report.proves_no_child_answer_consumption is True
    assert report.proves_no_prerequisite_completion is True
    assert report.proves_no_readiness_rollup is True
    assert report.proves_no_workflow_ready_mark is True
    assert report.proves_no_trusted_state_mutation is True

    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False
    assert report.rolls_prerequisite_readiness is False
    assert report.builds_uphill_answers is False
    assert report.consumes_uphill_answers is False
    assert report.marks_workflow_ready is False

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

    print("PASS: v5_31_provider_candidate_intake_freeze_validation_passes")
    print(format_objective_agent_v5_31_provider_candidate_intake_freeze_report(report))
    print()


def test_v5_31_provider_candidate_intake_freeze_serializes_to_plain_dict() -> None:
    report = run_objective_agent_v5_31_provider_candidate_intake_freeze_validation(
        report_id="v5_31_6_serialization_report",
    )

    payload = report.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_V5_31_PROVIDER_CANDIDATE_INTAKE_FREEZE_VERSION
    assert payload["report_id"] == "v5_31_6_serialization_report"
    assert payload["module_inventory_count"] == 5
    assert payload["candidate_material_untrusted"] is True
    assert payload["runtime_intake_is_packet_only"] is True
    assert payload["later_runtime_handler_required"] is True
    assert payload["proves_no_prerequisite_completion"] is True
    assert payload["proves_no_child_answer_consumption"] is True
    assert payload["proves_no_trusted_state_mutation"] is True
    assert payload["mutates_workflow"] is False
    assert payload["mutates_node_metadata"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: v5_31_provider_candidate_intake_freeze_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_v5_31_provider_candidate_intake_freeze_contract_exists()
    test_v5_31_provider_candidate_intake_module_inventory_lists_layers()
    test_v5_31_provider_candidate_intake_freeze_boundary_summary_states_freeze_rules()
    test_v5_31_provider_candidate_intake_freeze_validation_passes()
    test_v5_31_provider_candidate_intake_freeze_serializes_to_plain_dict()