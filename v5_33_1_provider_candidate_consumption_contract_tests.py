from __future__ import annotations

from dataclasses import replace

from objective_agent_provider_candidate_consumption import (
    DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY,
    DEFAULT_PROVIDER_CANDIDATE_REJECTION_RECORD_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_STATUS_READY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_VERSION,
    build_provider_candidate_consumption_contract,
    provider_candidate_consumption_contract_boundary_summary,
    validate_provider_candidate_consumption_contract,
)
from objective_agent_provider_candidate_runtime_intake import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
)
from objective_agent_provider_candidate_runtime_visibility_handler import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_KIND,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_VERSION,
    ObjectiveAgentProviderCandidateRuntimeVisibleMaterial,
)


def _make_visible_material() -> ObjectiveAgentProviderCandidateRuntimeVisibleMaterial:
    return ObjectiveAgentProviderCandidateRuntimeVisibleMaterial(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_VERSION,
        visible=True,
        visible_material_id="v5_33_1_visible_provider_candidate",
        visible_material_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_KIND,
        status=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE,
        intake_id="v5_33_1_runtime_intake_packet",
        intake_version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION,
        runtime_target=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
        intended_runtime_handler="v5_33_provider_candidate_consumption_handler",
        candidate_material_id="v5_33_1_candidate_material",
        review_id="v5_33_1_review_gate",
        review_decision="accept_for_runtime_consideration",
        probe_report_id="v5_33_1_probe_report",
        provider_mode="deterministic",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        provider_result_id="v5_33_1_provider_result",
        provider_result_status="provider_result_success",
        provider_safety_reason="none",
        budget_trace_id="v5_33_1_budget_trace",
        provider_text_preview="Runtime-visible provider candidate text for V5.33.1.",
        structured_payload_keys=["candidate_scope", "candidate_type"],
        prompt_token_estimate=42,
        provider_was_called=False,
        eligible_for_later_runtime_handler=True,
        runtime_handler_required_for_state_change=True,
        provider_output_remains_untrusted=True,
        runtime_visible_material_only=True,
        visibility_created_by_explicit_handler=True,
        preserves_intake_refs=True,
        preserves_review_refs=True,
        preserves_candidate_material_refs=True,
        preserves_provider_result_refs=True,
        preserves_provider_safety_refs=True,
        preserves_budget_trace_refs=True,
        requires_later_runtime_handler_for_consumption=True,
        accepted_as_trusted_state=False,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
        mutates_agent_registry=False,
        mutates_workflow=False,
        mutates_node_metadata=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message="Runtime-visible provider candidate material fixture.",
    )


def test_v5_33_1_consumption_contract_builds_from_visible_material():
    visible_material = _make_visible_material()

    contract = build_provider_candidate_consumption_contract(
        contract_id="v5_33_1_consumption_contract",
        visible_material=visible_material,
    )

    validation = validate_provider_candidate_consumption_contract(contract)

    assert contract.version == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_VERSION
    assert contract.built is True
    assert contract.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_STATUS_READY
    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert contract.source_visible_material_id == visible_material.visible_material_id
    assert contract.source_visible_material_version == visible_material.version
    assert contract.source_visible_material_status == visible_material.status

    assert contract.intake_id == visible_material.intake_id
    assert contract.candidate_material_id == visible_material.candidate_material_id
    assert contract.review_id == visible_material.review_id
    assert contract.provider_result_id == visible_material.provider_result_id
    assert contract.provider_safety_reason == visible_material.provider_safety_reason
    assert contract.budget_trace_id == visible_material.budget_trace_id


def test_v5_33_1_consumption_contract_defines_next_safe_holder_refs():
    contract = build_provider_candidate_consumption_contract(
        contract_id="v5_33_1_holder_contract",
        visible_material=_make_visible_material(),
    )

    assert contract.answer_shaped_artifact_holder_key == (
        DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY
    )
    assert contract.rejection_record_holder_key == (
        DEFAULT_PROVIDER_CANDIDATE_REJECTION_RECORD_HOLDER_KEY
    )

    assert contract.defines_provider_candidate_consumption_contract is True
    assert contract.requires_runtime_visible_material is True
    assert contract.requires_valid_visible_material is True
    assert contract.requires_explicit_runtime_handler is True
    assert contract.defines_normalization_boundary is True
    assert contract.normalizes_into_answer_shaped_artifact_later is True
    assert contract.stores_artifact_only_in_safe_holder is True
    assert contract.failed_normalization_must_create_rejection_record is True
    assert contract.failed_normalization_must_not_be_silent is True


def test_v5_33_1_consumption_contract_blocks_missing_visible_material():
    contract = build_provider_candidate_consumption_contract(
        contract_id="v5_33_1_missing_visible_material_contract",
        visible_material=None,
    )

    validation = validate_provider_candidate_consumption_contract(contract)

    assert contract.built is False
    assert contract.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_CONTRACT_STATUS_BLOCKED
    assert validation.is_valid is False
    assert "missing_runtime_visible_provider_candidate_material" in contract.blocking_flags


def test_v5_33_1_consumption_contract_blocks_non_visible_source():
    unsafe_source = replace(
        _make_visible_material(),
        visible=False,
    )

    contract = build_provider_candidate_consumption_contract(
        contract_id="v5_33_1_non_visible_source_contract",
        visible_material=unsafe_source,
    )

    assert contract.built is False
    assert (
        "provider_candidate_consumption_requires_visible_material_flag"
        in contract.blocking_flags
    )


def test_v5_33_1_consumption_contract_blocks_already_consuming_source():
    unsafe_source = replace(
        _make_visible_material(),
        consumes_child_answers=True,
    )

    contract = build_provider_candidate_consumption_contract(
        contract_id="v5_33_1_consuming_source_contract",
        visible_material=unsafe_source,
    )

    assert contract.built is False
    assert (
        "provider_candidate_consumption_source_may_not_consume_child_answers"
        in contract.blocking_flags
    )


def test_v5_33_1_consumption_contract_preserves_non_completion_boundary():
    contract = build_provider_candidate_consumption_contract(
        contract_id="v5_33_1_non_completion_boundary_contract",
        visible_material=_make_visible_material(),
    )

    assert contract.accepted_as_trusted_state is False
    assert contract.consumes_child_answers is False
    assert contract.completes_child_question_prerequisites is False
    assert contract.rolls_prerequisite_readiness is False
    assert contract.builds_uphill_answers is False
    assert contract.consumes_uphill_answers is False
    assert contract.marks_workflow_ready is False

    assert contract.mutates_trusted_state is False
    assert contract.mutates_agent_registry is False
    assert contract.mutates_workflow is False
    assert contract.mutates_node_metadata is False
    assert contract.creates_runtime_tasks is False
    assert contract.mutates_runtime_topology is False
    assert contract.mutates_objective_tree_structure is False
    assert contract.recursive_execution_started is False
    assert contract.calls_live_provider is False
    assert contract.routes_or_controls_judgment is False
    assert contract.organic_growth_enabled is False


def test_v5_33_1_boundary_summary_names_required_boundaries():
    summary = provider_candidate_consumption_contract_boundary_summary()

    joined = "\n".join(summary)

    assert "does not consume child answers" in joined
    assert "does not complete child-question prerequisites" in joined
    assert "does not roll prerequisite readiness" in joined
    assert "does not mark workflow ready" in joined
    assert "does not mutate ObjectiveTree structure" in joined
    assert "does not call live Ollama/provider" in joined
    assert "does not route or control Artificial Judgment" in joined
    assert "does not enable organic growth" in joined


def run_all_tests():
    tests = [
        test_v5_33_1_consumption_contract_builds_from_visible_material,
        test_v5_33_1_consumption_contract_defines_next_safe_holder_refs,
        test_v5_33_1_consumption_contract_blocks_missing_visible_material,
        test_v5_33_1_consumption_contract_blocks_non_visible_source,
        test_v5_33_1_consumption_contract_blocks_already_consuming_source,
        test_v5_33_1_consumption_contract_preserves_non_completion_boundary,
        test_v5_33_1_boundary_summary_names_required_boundaries,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.33.1 provider candidate consumption contract")


if __name__ == "__main__":
    run_all_tests()