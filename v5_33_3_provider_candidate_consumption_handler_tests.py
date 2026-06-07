from __future__ import annotations

from dataclasses import replace

from objective_agent_answer_shaped_artifact import (
    OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED,
    OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_TRUST_LEVEL_NORMALIZED_UNCONSUMED,
    validate_answer_shaped_artifact,
)
from objective_agent_provider_candidate_consumption import (
    DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_HANDLER_ID,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_HANDLER_VERSION,
    make_provider_candidate_consumption_handler,
)
from objective_agent_provider_candidate_runtime_intake import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
)
from objective_agent_provider_candidate_runtime_visibility_handler import (
    DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_KIND,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_VERSION,
    ObjectiveAgentProviderCandidateRuntimeVisibleMaterial,
)


class RuntimeStepFixture:
    step_id = "v5_33_3_runtime_step"
    step_type = "answer_child_question"


def _make_visible_material() -> ObjectiveAgentProviderCandidateRuntimeVisibleMaterial:
    return ObjectiveAgentProviderCandidateRuntimeVisibleMaterial(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_VERSION,
        visible=True,
        visible_material_id="v5_33_3_visible_provider_candidate",
        visible_material_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_KIND,
        status=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE,
        intake_id="v5_33_3_runtime_intake_packet",
        intake_version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION,
        runtime_target=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
        intended_runtime_handler="v5_33_provider_candidate_consumption_handler",
        candidate_material_id="v5_33_3_candidate_material",
        review_id="v5_33_3_review_gate",
        review_decision="accept_for_runtime_consideration",
        probe_report_id="v5_33_3_probe_report",
        provider_mode="deterministic",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        provider_result_id="v5_33_3_provider_result",
        provider_result_status="provider_result_success",
        provider_safety_reason="none",
        budget_trace_id="v5_33_3_budget_trace",
        provider_text_preview=(
            "Provider-derived visible material that should normalize into "
            "an answer-shaped artifact."
        ),
        structured_payload_keys=["answer", "summary"],
        prompt_token_estimate=99,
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


def test_v5_33_3_handler_builds_and_stores_answer_shaped_artifact():
    holder = {
        DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY: _make_visible_material(),
    }

    handler = make_provider_candidate_consumption_handler(holder=holder)
    result = handler(RuntimeStepFixture())

    assert result.succeeded is True
    assert result.handler_id == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_HANDLER_ID
    assert result.result_ref.startswith("answer_shaped_artifact_")
    assert DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY in holder

    artifact = holder[DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY]
    validation = validate_answer_shaped_artifact(artifact)

    assert validation.is_valid is True
    assert artifact.built is True
    assert artifact.status == OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED
    assert artifact.source_visible_material_id == "v5_33_3_visible_provider_candidate"
    assert artifact.normalized_answer_text
    assert artifact.normalized_answer_summary


def test_v5_33_3_handler_preserves_refs_and_trust_level():
    holder = {
        DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY: _make_visible_material(),
    }

    handler = make_provider_candidate_consumption_handler(holder=holder)
    result = handler(RuntimeStepFixture())

    artifact = holder[DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY]

    assert result.succeeded is True
    assert artifact.source_candidate_material_id == "v5_33_3_candidate_material"
    assert artifact.source_review_id == "v5_33_3_review_gate"
    assert artifact.intake_id == "v5_33_3_runtime_intake_packet"
    assert artifact.provider_result_id == "v5_33_3_provider_result"
    assert artifact.provider_safety_reason == "none"
    assert artifact.budget_trace_id == "v5_33_3_budget_trace"
    assert artifact.trust_level == (
        OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_TRUST_LEVEL_NORMALIZED_UNCONSUMED
    )


def test_v5_33_3_handler_blocks_missing_visible_material():
    holder = {}

    handler = make_provider_candidate_consumption_handler(holder=holder)
    result = handler(RuntimeStepFixture())

    assert result.succeeded is False
    assert "missing_runtime_visible_provider_candidate_material" in result.blocking_flags
    assert DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY not in holder
    assert result.mutated_agent_registry is False
    assert result.mutated_workflow is False
    assert result.mutated_node_metadata is False
    assert result.created_runtime_tasks is False
    assert result.mutated_runtime_topology is False
    assert result.mutated_objective_tree_structure is False
    assert result.called_live_provider is False
    assert result.routed_or_controlled_judgment is False


def test_v5_33_3_handler_blocks_unsafe_visible_material_without_completion():
    unsafe_visible = replace(
        _make_visible_material(),
        accepted_as_trusted_state=True,
        consumes_child_answers=True,
        completes_child_question_prerequisites=True,
        rolls_prerequisite_readiness=True,
        marks_workflow_ready=True,
    )

    holder = {
        DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY: unsafe_visible,
    }

    handler = make_provider_candidate_consumption_handler(holder=holder)
    result = handler(RuntimeStepFixture())

    assert result.succeeded is False
    assert DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY in holder

    artifact = holder[DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY]

    assert artifact.built is False
    assert artifact.status == OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_BLOCKED
    assert "answer_shaped_artifact_source_may_not_be_trusted_state" in artifact.blocking_flags
    assert "answer_shaped_artifact_source_may_not_consume_child_answers" in artifact.blocking_flags
    assert "answer_shaped_artifact_source_may_not_complete_prerequisites" in artifact.blocking_flags
    assert "answer_shaped_artifact_source_may_not_roll_readiness" in artifact.blocking_flags
    assert "answer_shaped_artifact_source_may_not_mark_workflow_ready" in artifact.blocking_flags

    assert result.mutated_agent_registry is False
    assert result.mutated_workflow is False
    assert result.mutated_node_metadata is False
    assert result.created_runtime_tasks is False
    assert result.mutated_runtime_topology is False
    assert result.mutated_objective_tree_structure is False
    assert result.called_live_provider is False
    assert result.routed_or_controlled_judgment is False


def test_v5_33_3_handler_metadata_records_non_consumption_boundary():
    holder = {
        DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY: _make_visible_material(),
    }

    handler = make_provider_candidate_consumption_handler(holder=holder)
    result = handler(RuntimeStepFixture())

    assert result.succeeded is True
    assert result.metadata["handler_version"] == (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_HANDLER_VERSION
    )
    assert result.metadata["creates_child_answer_packet"] is False
    assert result.metadata["consumes_child_answers"] is False
    assert result.metadata["completes_child_question_prerequisites"] is False
    assert result.metadata["rolls_prerequisite_readiness"] is False
    assert result.metadata["marks_workflow_ready"] is False
    assert (
        result.metadata["provider_output_remains_untrusted_until_later_consumption"]
        is True
    )


def run_all_tests():
    tests = [
        test_v5_33_3_handler_builds_and_stores_answer_shaped_artifact,
        test_v5_33_3_handler_preserves_refs_and_trust_level,
        test_v5_33_3_handler_blocks_missing_visible_material,
        test_v5_33_3_handler_blocks_unsafe_visible_material_without_completion,
        test_v5_33_3_handler_metadata_records_non_consumption_boundary,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.33.3 provider candidate consumption handler")


if __name__ == "__main__":
    run_all_tests()