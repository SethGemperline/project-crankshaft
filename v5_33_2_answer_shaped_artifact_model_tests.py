from __future__ import annotations

from dataclasses import replace

from objective_agent_answer_shaped_artifact import (
    OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_SCHEMA_STATUS_INVALID,
    OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_SCHEMA_STATUS_VALID,
    OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED,
    OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_TRUST_LEVEL_NORMALIZED_UNCONSUMED,
    OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_VERSION,
    build_answer_shaped_artifact,
    validate_answer_shaped_artifact,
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
        visible_material_id="v5_33_2_visible_provider_candidate",
        visible_material_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_KIND,
        status=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE,
        intake_id="v5_33_2_runtime_intake_packet",
        intake_version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION,
        runtime_target=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
        intended_runtime_handler="v5_33_provider_candidate_consumption_handler",
        candidate_material_id="v5_33_2_candidate_material",
        review_id="v5_33_2_review_gate",
        review_decision="accept_for_runtime_consideration",
        probe_report_id="v5_33_2_probe_report",
        provider_mode="deterministic",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        provider_result_id="v5_33_2_provider_result",
        provider_result_status="provider_result_success",
        provider_safety_reason="none",
        budget_trace_id="v5_33_2_budget_trace",
        provider_text_preview="Provider-derived candidate answer text that should normalize into an artifact.",
        structured_payload_keys=["answer", "summary"],
        prompt_token_estimate=88,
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


def test_v5_33_2_answer_shaped_artifact_builds_from_visible_material():
    visible_material = _make_visible_material()

    artifact = build_answer_shaped_artifact(
        artifact_id="v5_33_2_answer_artifact",
        visible_material=visible_material,
    )

    validation = validate_answer_shaped_artifact(artifact)

    assert artifact.version == OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_VERSION
    assert artifact.built is True
    assert artifact.status == OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED
    assert artifact.schema_status == OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_SCHEMA_STATUS_VALID
    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert artifact.source_visible_material_id == visible_material.visible_material_id
    assert artifact.source_candidate_material_id == visible_material.candidate_material_id
    assert artifact.source_review_id == visible_material.review_id
    assert artifact.intake_id == visible_material.intake_id
    assert artifact.provider_result_id == visible_material.provider_result_id
    assert artifact.provider_safety_reason == visible_material.provider_safety_reason
    assert artifact.budget_trace_id == visible_material.budget_trace_id


def test_v5_33_2_answer_shaped_artifact_contains_normalized_answer_fields():
    artifact = build_answer_shaped_artifact(
        artifact_id="v5_33_2_answer_fields_artifact",
        visible_material=_make_visible_material(),
        normalized_answer_text="Normalized provider-derived answer body.",
        normalized_answer_summary="Normalized provider-derived answer summary.",
    )

    assert artifact.normalized_answer_text == "Normalized provider-derived answer body."
    assert artifact.normalized_answer_summary == "Normalized provider-derived answer summary."
    assert artifact.trust_level == (
        OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_TRUST_LEVEL_NORMALIZED_UNCONSUMED
    )
    assert artifact.structured_payload_keys == ["answer", "summary"]


def test_v5_33_2_answer_shaped_artifact_preserves_provenance_chain():
    artifact = build_answer_shaped_artifact(
        artifact_id="v5_33_2_provenance_artifact",
        visible_material=_make_visible_material(),
    )

    assert "v5_33_2_runtime_intake_packet" in artifact.provenance_chain
    assert "v5_33_2_review_gate" in artifact.provenance_chain
    assert "v5_33_2_candidate_material" in artifact.provenance_chain
    assert "v5_33_2_provider_result" in artifact.provenance_chain
    assert "v5_33_2_budget_trace" in artifact.provenance_chain


def test_v5_33_2_answer_shaped_artifact_blocks_missing_visible_material():
    artifact = build_answer_shaped_artifact(
        artifact_id="v5_33_2_missing_visible_artifact",
        visible_material=None,
        normalized_answer_text="Cannot normalize without a source.",
        normalized_answer_summary="Blocked missing source.",
    )

    validation = validate_answer_shaped_artifact(artifact)

    assert artifact.built is False
    assert artifact.status == OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_BLOCKED
    assert artifact.schema_status == OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_SCHEMA_STATUS_INVALID
    assert validation.is_valid is False
    assert "missing_runtime_visible_provider_candidate_material" in artifact.blocking_flags


def test_v5_33_2_answer_shaped_artifact_blocks_empty_answer_text():
    visible_material = replace(
        _make_visible_material(),
        provider_text_preview="",
    )

    artifact = build_answer_shaped_artifact(
        artifact_id="v5_33_2_empty_answer_text_artifact",
        visible_material=visible_material,
        normalized_answer_text="",
        normalized_answer_summary="",
    )

    assert artifact.built is False
    assert "missing_normalized_answer_text" in artifact.blocking_flags
    assert "missing_normalized_answer_summary" in artifact.blocking_flags


def test_v5_33_2_answer_shaped_artifact_blocks_already_trusted_source():
    visible_material = replace(
        _make_visible_material(),
        accepted_as_trusted_state=True,
    )

    artifact = build_answer_shaped_artifact(
        artifact_id="v5_33_2_trusted_source_artifact",
        visible_material=visible_material,
    )

    assert artifact.built is False
    assert "answer_shaped_artifact_source_may_not_be_trusted_state" in artifact.blocking_flags


def test_v5_33_2_answer_shaped_artifact_does_not_packetize_or_consume():
    artifact = build_answer_shaped_artifact(
        artifact_id="v5_33_2_boundary_artifact",
        visible_material=_make_visible_material(),
    )

    assert artifact.answer_shaped_artifact_only is True
    assert artifact.requires_later_packet_builder_for_child_answer_packet is True
    assert artifact.requires_later_consumption_for_child_answer_consumption is True
    assert artifact.provider_output_remains_untrusted_until_later_consumption is True

    assert artifact.accepted_as_trusted_state is False
    assert artifact.creates_child_answer_packet is False
    assert artifact.consumes_child_answers is False
    assert artifact.completes_child_question_prerequisites is False
    assert artifact.rolls_prerequisite_readiness is False
    assert artifact.builds_uphill_answers is False
    assert artifact.consumes_uphill_answers is False
    assert artifact.marks_workflow_ready is False

    assert artifact.mutates_trusted_state is False
    assert artifact.mutates_agent_registry is False
    assert artifact.mutates_workflow is False
    assert artifact.mutates_node_metadata is False
    assert artifact.creates_runtime_tasks is False
    assert artifact.mutates_runtime_topology is False
    assert artifact.mutates_objective_tree_structure is False
    assert artifact.recursive_execution_started is False
    assert artifact.calls_live_provider is False
    assert artifact.routes_or_controls_judgment is False
    assert artifact.organic_growth_enabled is False


def run_all_tests():
    tests = [
        test_v5_33_2_answer_shaped_artifact_builds_from_visible_material,
        test_v5_33_2_answer_shaped_artifact_contains_normalized_answer_fields,
        test_v5_33_2_answer_shaped_artifact_preserves_provenance_chain,
        test_v5_33_2_answer_shaped_artifact_blocks_missing_visible_material,
        test_v5_33_2_answer_shaped_artifact_blocks_empty_answer_text,
        test_v5_33_2_answer_shaped_artifact_blocks_already_trusted_source,
        test_v5_33_2_answer_shaped_artifact_does_not_packetize_or_consume,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.33.2 answer-shaped artifact model")


if __name__ == "__main__":
    run_all_tests()