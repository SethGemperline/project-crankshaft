from __future__ import annotations

import inspect

from objective_agent_provider_candidate_runtime_visibility_handler import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE,
)
from objective_agent_provider_candidate_visibility_registry_adapter import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_STATUS_READY,
)
from objective_agent_provider_candidate_visibility_executor_proof import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_STATUS_PASSED,
)
from objective_agent_provider_candidate_visibility_executor_trace_matrix import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_STATUS_PASSED,
)
from objective_agent_v5_32_provider_candidate_visibility_freeze import (
    OBJECTIVE_AGENT_V5_32_PROVIDER_CANDIDATE_VISIBILITY_FREEZE_STATUS_PASSED,
    OBJECTIVE_AGENT_V5_32_PROVIDER_CANDIDATE_VISIBILITY_FREEZE_VERSION,
    build_objective_agent_v5_32_provider_candidate_visibility_module_inventory,
    format_objective_agent_v5_32_provider_candidate_visibility_freeze_report,
    objective_agent_v5_32_provider_candidate_visibility_freeze_boundary_summary,
    run_objective_agent_v5_32_provider_candidate_visibility_freeze_validation,
)


# ============================================================
# PROJECT CRANKSHAFT V5.32.5
# PROVIDER CANDIDATE VISIBILITY BOUNDARY FREEZE TESTS
# ============================================================
#
# What this test proves:
# - V5.32 provider candidate visibility boundary is frozen.
# - Provider candidate intake can enter runtime-handler space.
# - Runtime can make candidate material visible through explicit handler.
# - Visibility can run through one-step executor.
# - Visibility remains untrusted and non-consuming.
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


def test_v5_32_provider_candidate_visibility_freeze_contract_exists() -> None:
    import objective_agent_v5_32_provider_candidate_visibility_freeze

    source = inspect.getsource(
        objective_agent_v5_32_provider_candidate_visibility_freeze
    )

    assert (
        OBJECTIVE_AGENT_V5_32_PROVIDER_CANDIDATE_VISIBILITY_FREEZE_VERSION
        == "v5_32_5_provider_candidate_runtime_visibility_boundary_freeze"
    )

    assert "class ObjectiveAgentV532ProviderCandidateVisibilityFreezeModuleRecord" in source
    assert "class ObjectiveAgentV532ProviderCandidateVisibilityFreezeReport" in source
    assert "def build_objective_agent_v5_32_provider_candidate_visibility_module_inventory" in source
    assert "def objective_agent_v5_32_provider_candidate_visibility_freeze_boundary_summary" in source
    assert "def run_objective_agent_v5_32_provider_candidate_visibility_freeze_validation" in source
    assert "def format_objective_agent_v5_32_provider_candidate_visibility_freeze_report" in source

    print("PASS: v5_32_provider_candidate_visibility_freeze_contract_exists")
    print()


def test_v5_32_provider_candidate_visibility_module_inventory_lists_layers() -> None:
    inventory = build_objective_agent_v5_32_provider_candidate_visibility_module_inventory()

    labels = [record.slice_label for record in inventory]
    modules = [record.module_name for record in inventory]
    versions = [record.version for record in inventory]

    assert len(inventory) == 4
    assert labels == [
        "V5.32.1",
        "V5.32.2",
        "V5.32.3",
        "V5.32.4",
    ]

    assert "objective_agent_provider_candidate_runtime_visibility_handler.py" in modules
    assert "objective_agent_provider_candidate_visibility_registry_adapter.py" in modules
    assert "objective_agent_provider_candidate_visibility_executor_proof.py" in modules
    assert "objective_agent_provider_candidate_visibility_executor_trace_matrix.py" in modules

    assert "v5_32_1_provider_candidate_runtime_visibility_handler" in versions
    assert "v5_32_2_provider_candidate_visibility_registry_adapter" in versions
    assert "v5_32_3_provider_candidate_visibility_executor_proof" in versions
    assert "v5_32_4_provider_candidate_visibility_executor_trace_matrix" in versions

    print("PASS: v5_32_provider_candidate_visibility_module_inventory_lists_layers")
    print()


def test_v5_32_provider_candidate_visibility_freeze_boundary_summary_states_rules() -> None:
    summary = objective_agent_v5_32_provider_candidate_visibility_freeze_boundary_summary()
    text = "\n".join(summary)

    assert "provider candidate runtime visibility boundary" in text
    assert "runtime-handler space" in text
    assert "visibility handler contract" in text
    assert "runtime handler registry" in text
    assert "one-step executor" in text
    assert "runtime-visible provider candidate material" in text
    assert "provider output remains untrusted" in text
    assert "later runtime handler" in text
    assert "visibility is not child-answer consumption" in text
    assert "visibility is not child-question prerequisite completion" in text
    assert "visibility is not prerequisite readiness rollup" in text
    assert "visibility is not workflow-ready marking" in text
    assert "visibility is not trusted-state mutation" in text
    assert "trace matrix passes" in text
    assert "does not run a runtime loop" in text
    assert "does not scan runtime state" in text
    assert "does not mutate workflow or node metadata" in text
    assert "does not create RuntimeTasks" in text
    assert "does not call live Ollama/provider" in text
    assert "does not enable organic growth" in text

    print("PASS: v5_32_provider_candidate_visibility_freeze_boundary_summary_states_rules")
    print()


def test_v5_32_provider_candidate_visibility_freeze_validation_passes() -> None:
    report = run_objective_agent_v5_32_provider_candidate_visibility_freeze_validation(
        report_id="v5_32_5_provider_candidate_visibility_freeze_report",
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_V5_32_PROVIDER_CANDIDATE_VISIBILITY_FREEZE_VERSION
    assert report.status == OBJECTIVE_AGENT_V5_32_PROVIDER_CANDIDATE_VISIBILITY_FREEZE_STATUS_PASSED
    assert report.report_id == "v5_32_5_provider_candidate_visibility_freeze_report"

    assert report.module_inventory_count == 4
    assert len(report.module_records) == 4

    assert report.visibility_handler_valid is True
    assert report.visibility_handler_built is True

    assert report.registry_adapter_valid is True
    assert report.registry_adapter_built is True
    assert report.registry_adapter_status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_STATUS_READY
    assert report.registry_handler_registered is True
    assert report.registry_handler_callable is True
    assert report.registry_exported_handler_callable is True

    assert report.executor_proof_passed is True
    assert report.executor_proof_status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_STATUS_PASSED
    assert report.executor_used is True
    assert report.executed_exactly_one_step is True
    assert report.holder_has_visible_material is True
    assert report.visible_material_status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE
    assert report.provider_output_remains_untrusted is True
    assert report.requires_later_runtime_handler_for_consumption is True

    assert report.trace_matrix_passed is True
    assert report.trace_matrix_status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_STATUS_PASSED
    assert report.trace_matrix_record_count == 4
    assert report.trace_matrix_success_record_count == 2
    assert report.trace_matrix_blocked_safety_record_count == 2
    assert report.trace_matrix_visible_material_record_count == 2
    assert report.trace_matrix_non_consuming_record_count == 3
    assert report.trace_matrix_non_mutating_record_count == 3

    assert report.freezes_visibility_handler is True
    assert report.freezes_visibility_registry_adapter is True
    assert report.freezes_visibility_executor_proof is True
    assert report.freezes_visibility_trace_matrix is True

    assert report.provider_candidate_intake_can_enter_runtime_handler_space is True
    assert report.runtime_can_make_candidate_visible is True
    assert report.visibility_created_by_explicit_handler is True
    assert report.visibility_can_execute_through_one_step_executor is True
    assert report.visibility_is_not_consumption is True
    assert report.later_handler_required_for_consumption is True
    assert report.provider_output_untrusted_after_visibility is True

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

    assert report.runs_runtime_loop is False
    assert report.scans_runtime_state is False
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

    print("PASS: v5_32_provider_candidate_visibility_freeze_validation_passes")
    print(format_objective_agent_v5_32_provider_candidate_visibility_freeze_report(report))
    print()


def test_v5_32_provider_candidate_visibility_freeze_serializes_to_plain_dict() -> None:
    report = run_objective_agent_v5_32_provider_candidate_visibility_freeze_validation(
        report_id="v5_32_5_serialization_report",
    )

    payload = report.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_V5_32_PROVIDER_CANDIDATE_VISIBILITY_FREEZE_VERSION
    assert payload["report_id"] == "v5_32_5_serialization_report"
    assert payload["module_inventory_count"] == 4
    assert payload["provider_candidate_intake_can_enter_runtime_handler_space"] is True
    assert payload["runtime_can_make_candidate_visible"] is True
    assert payload["visibility_is_not_consumption"] is True
    assert payload["later_handler_required_for_consumption"] is True
    assert payload["provider_output_untrusted_after_visibility"] is True
    assert payload["proves_no_child_answer_consumption"] is True
    assert payload["proves_no_prerequisite_completion"] is True
    assert payload["proves_no_trusted_state_mutation"] is True
    assert payload["runs_runtime_loop"] is False
    assert payload["mutates_workflow"] is False
    assert payload["mutates_node_metadata"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: v5_32_provider_candidate_visibility_freeze_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_v5_32_provider_candidate_visibility_freeze_contract_exists()
    test_v5_32_provider_candidate_visibility_module_inventory_lists_layers()
    test_v5_32_provider_candidate_visibility_freeze_boundary_summary_states_rules()
    test_v5_32_provider_candidate_visibility_freeze_validation_passes()
    test_v5_32_provider_candidate_visibility_freeze_serializes_to_plain_dict()