from __future__ import annotations

import inspect

from objective_agent_deterministic_provider_probe import (
    build_deterministic_provider_probe_report,
    make_deterministic_provider_probe_fixture,
)
from objective_agent_provider_candidate_review_gate import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_PENDING,
    build_provider_candidate_review_gate,
)
from objective_agent_provider_candidate_runtime_intake import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BUILT,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
    ObjectiveAgentProviderCandidateRuntimeIntakePacket,
    build_provider_candidate_runtime_intake_packet,
    format_provider_candidate_runtime_intake_packet,
    objective_agent_provider_candidate_runtime_intake_boundary_summary,
    validate_provider_candidate_runtime_intake_packet,
)
from objective_agent_provider_modes import (
    make_deterministic_provider_mode_config,
)
from objective_agent_provider_output_candidate_material import (
    OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER,
    build_provider_output_candidate_material,
)
from objective_agent_provider_probe import (
    build_provider_probe_request,
)
from objective_agent_provider_prompt_snapshot import (
    build_provider_prompt_snapshot,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
)


# ============================================================
# PROJECT CRANKSHAFT V5.31.3
# PROVIDER CANDIDATE RUNTIME INTAKE TESTS
# ============================================================
#
# What this test proves:
# - Accepted candidate review can become runtime-intake packet.
# - Runtime-intake packet is eligible for later runtime handler only.
# - Runtime-intake packet does not consume child answers or complete prerequisites.
# - Runtime-intake packet does not mutate workflow/node/runtime state.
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


def make_candidate_material_and_review(decision=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME):
    config = make_deterministic_provider_mode_config(
        config_id="v5_31_3_deterministic_provider_config",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        max_output_chars=2500,
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_31_3_runtime_intake_prompt_snapshot",
        prompt_text=(
            "You are answering as Character System. Produce candidate child-answer "
            "material for runtime intake testing."
        ),
        prompt_purpose="Provider candidate runtime intake test prompt.",
        provider_mode_config=config,
        objective_tree_id="objective_tree_novel_demo",
        node_id="character_system_node",
        node_label="Character System",
        node_depth=2,
        node_path=[
            "root_novel",
            "story_outline_node",
            "character_system_node",
        ],
        node_path_labels=[
            "Novel Project",
            "Story Outline",
            "Character System",
        ],
        context_summary="Candidate material is accepted for runtime consideration only.",
        constraints_summary="Do not complete prerequisites.",
        expected_output_shape="Candidate child-answer material.",
        validation_contract_ref="v5_31_3_runtime_intake_validation_ref",
        trace_id="trace_v5_31_3_runtime_intake",
        runtime_step_id="runtime_step_provider_candidate_intake",
        loop_id="loop_v5_31_3_runtime_intake",
    )

    request = build_provider_probe_request(
        request_id="v5_31_3_deterministic_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    fixture = make_deterministic_provider_probe_fixture(
        fixture_id="v5_31_3_runtime_intake_fixture",
        fixture_text=(
            "Character System runtime intake candidate: protagonist, antagonist, "
            "and supporting cast material is accepted for later handler consideration."
        ),
        structured_payload={
            "candidate_scope": "Character System",
            "candidate_type": "child_answer_material",
            "review_hint": "accepted for runtime consideration",
        },
        raw_output=(
            "Character System runtime intake candidate: protagonist, antagonist, "
            "and supporting cast material is accepted for later handler consideration."
        ),
        elapsed_ms=2,
        validation_passed=True,
        trusted_state_update_allowed=False,
    )

    report = build_deterministic_provider_probe_report(
        report_id="v5_31_3_deterministic_probe_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        fixture=fixture,
    )

    material = build_provider_output_candidate_material(
        material_id="v5_31_3_character_system_candidate_material",
        provider_probe_report=report,
        candidate_role=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER,
    )

    review = build_provider_candidate_review_gate(
        review_id="v5_31_3_candidate_review_gate",
        candidate_material=material,
        decision=decision,
        reviewer_id="operator",
        review_reason="Runtime intake test review.",
        review_summary="Candidate material reviewed.",
    )

    return material, review


def test_provider_candidate_runtime_intake_contract_exists() -> None:
    import objective_agent_provider_candidate_runtime_intake

    source = inspect.getsource(objective_agent_provider_candidate_runtime_intake)

    assert (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION
        == "v5_31_3_provider_candidate_runtime_intake_packet"
    )

    assert "class ObjectiveAgentProviderCandidateRuntimeIntakePacket" in source
    assert "class ObjectiveAgentProviderCandidateRuntimeIntakeValidation" in source
    assert "def build_provider_candidate_runtime_intake_packet" in source
    assert "def validate_provider_candidate_runtime_intake_packet" in source
    assert "def objective_agent_provider_candidate_runtime_intake_boundary_summary" in source
    assert "def format_provider_candidate_runtime_intake_packet" in source

    print("PASS: provider_candidate_runtime_intake_contract_exists")
    print()


def test_provider_candidate_runtime_intake_boundary_summary_states_intake_rules() -> None:
    summary = objective_agent_provider_candidate_runtime_intake_boundary_summary()
    text = "\n".join(summary)

    assert "provider candidate runtime intake packet" in text
    assert "accepted provider candidate review" in text
    assert "accept-for-runtime-consideration review decision" in text
    assert "eligible for a later runtime handler" in text
    assert "review refs" in text
    assert "candidate material refs" in text
    assert "provider result refs" in text
    assert "provider safety refs" in text
    assert "budget trace refs" in text
    assert "provider output untrusted" in text
    assert "later runtime handler" in text
    assert "does not consume child answers" in text
    assert "does not complete child-question prerequisites" in text
    assert "does not roll prerequisite readiness" in text
    assert "does not build or consume uphill answers" in text
    assert "does not mark workflow ready" in text
    assert "does not execute runtime steps" in text
    assert "does not mutate workflow or node metadata" in text
    assert "does not make provider output trusted state" in text

    print("PASS: provider_candidate_runtime_intake_boundary_summary_states_intake_rules")
    print()


def test_accepted_review_builds_runtime_intake_packet_without_state_mutation() -> None:
    material, review = make_candidate_material_and_review()

    intake = build_provider_candidate_runtime_intake_packet(
        intake_id="v5_31_3_runtime_intake_packet",
        candidate_material=material,
        review_gate=review,
        runtime_target=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
        intended_runtime_handler="future_provider_candidate_child_answer_handler",
        intake_reason="Accepted review is ready for later runtime handler consideration.",
        intake_summary="Packet created without consuming material.",
    )

    validation = validate_provider_candidate_runtime_intake_packet(intake)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert intake.version == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION
    assert intake.built is True
    assert intake.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BUILT
    assert intake.intake_id == "v5_31_3_runtime_intake_packet"

    assert intake.runtime_target == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER
    assert intake.intended_runtime_handler == "future_provider_candidate_child_answer_handler"

    assert intake.review_id == review.review_id
    assert intake.review_decision == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME
    assert intake.accepted_review_required is True
    assert intake.accepted_review_observed is True

    assert intake.candidate_material_id == material.material_id
    assert intake.candidate_role == material.candidate_role
    assert intake.probe_report_id == material.probe_report_id
    assert intake.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert intake.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert intake.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
    assert intake.budget_trace_id == material.budget_trace_id
    assert intake.prompt_token_estimate == material.prompt_token_estimate
    assert "candidate_scope" in intake.structured_payload_keys

    assert intake.eligible_for_later_runtime_handler is True
    assert intake.runtime_handler_required_for_state_change is True
    assert intake.intake_packet_only is True
    assert intake.provider_output_remains_untrusted is True

    assert intake.preserves_review_refs is True
    assert intake.preserves_candidate_material_refs is True
    assert intake.preserves_provider_result_refs is True
    assert intake.preserves_provider_safety_refs is True
    assert intake.preserves_budget_trace_refs is True

    assert intake.accepted_as_trusted_state is False
    assert intake.consumes_child_answers is False
    assert intake.completes_child_question_prerequisites is False
    assert intake.rolls_prerequisite_readiness is False
    assert intake.builds_uphill_answers is False
    assert intake.consumes_uphill_answers is False
    assert intake.marks_workflow_ready is False

    assert intake.executes_runtime_step is False
    assert intake.scans_runtime_state is False
    assert intake.plans_runtime_step is False
    assert intake.runs_runtime_loop is False
    assert intake.mutates_trusted_state is False
    assert intake.mutates_agent_registry is False
    assert intake.mutates_workflow is False
    assert intake.mutates_node_metadata is False
    assert intake.creates_runtime_tasks is False
    assert intake.mutates_runtime_topology is False
    assert intake.mutates_objective_tree_structure is False
    assert intake.recursive_execution_started is False
    assert intake.calls_live_provider is False
    assert intake.routes_or_controls_judgment is False
    assert intake.organic_growth_enabled is False

    print("PASS: accepted_review_builds_runtime_intake_packet_without_state_mutation")
    print(format_provider_candidate_runtime_intake_packet(intake))
    print()


def test_runtime_intake_blocks_pending_review() -> None:
    material, pending_review = make_candidate_material_and_review(
        decision=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_PENDING,
    )

    intake = build_provider_candidate_runtime_intake_packet(
        intake_id="v5_31_3_pending_review_intake_packet",
        candidate_material=material,
        review_gate=pending_review,
    )

    validation = validate_provider_candidate_runtime_intake_packet(intake)

    assert intake.built is False
    assert intake.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BLOCKED
    assert validation.is_valid is False

    assert "provider_candidate_runtime_intake_requires_accepted_review" in (
        validation.blocking_flags
    )
    assert "provider_candidate_runtime_intake_requires_accept_flag" in (
        validation.blocking_flags
    )

    assert intake.eligible_for_later_runtime_handler is False
    assert intake.mutates_trusted_state is False
    assert intake.completes_child_question_prerequisites is False

    print("PASS: runtime_intake_blocks_pending_review")
    print()


def test_runtime_intake_validation_blocks_trust_or_prerequisite_side_effects() -> None:
    material, review = make_candidate_material_and_review()

    intake = build_provider_candidate_runtime_intake_packet(
        intake_id="v5_31_3_unsafe_intake_packet",
        candidate_material=material,
        review_gate=review,
    )

    unsafe_payload = intake.to_dict()

    unsafe_payload["accepted_as_trusted_state"] = True
    unsafe_payload["consumes_child_answers"] = True
    unsafe_payload["completes_child_question_prerequisites"] = True
    unsafe_payload["rolls_prerequisite_readiness"] = True
    unsafe_payload["marks_workflow_ready"] = True
    unsafe_payload["mutates_trusted_state"] = True
    unsafe_payload["mutates_workflow"] = True
    unsafe_payload["mutates_node_metadata"] = True

    unsafe_intake = ObjectiveAgentProviderCandidateRuntimeIntakePacket(**unsafe_payload)

    validation = validate_provider_candidate_runtime_intake_packet(unsafe_intake)

    assert validation.is_valid is False
    assert "v5_31_3_runtime_intake_may_not_accept_trusted_state" in (
        validation.blocking_flags
    )
    assert "v5_31_3_runtime_intake_may_not_consume_child_answers" in (
        validation.blocking_flags
    )
    assert (
        "v5_31_3_runtime_intake_may_not_complete_child_question_prerequisites"
        in validation.blocking_flags
    )
    assert "v5_31_3_runtime_intake_may_not_roll_prerequisite_readiness" in (
        validation.blocking_flags
    )
    assert "v5_31_3_runtime_intake_may_not_mark_workflow_ready" in (
        validation.blocking_flags
    )
    assert "v5_31_3_runtime_intake_may_not_mutate_trusted_state" in (
        validation.blocking_flags
    )
    assert "v5_31_3_runtime_intake_may_not_mutate_workflow" in (
        validation.blocking_flags
    )
    assert "v5_31_3_runtime_intake_may_not_mutate_node_metadata" in (
        validation.blocking_flags
    )

    print("PASS: runtime_intake_validation_blocks_trust_or_prerequisite_side_effects")
    print()


def test_provider_candidate_runtime_intake_serializes_to_plain_dict() -> None:
    material, review = make_candidate_material_and_review()

    intake = build_provider_candidate_runtime_intake_packet(
        intake_id="v5_31_3_serialization_intake_packet",
        candidate_material=material,
        review_gate=review,
        metadata={"serializable": True},
    )

    payload = intake.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION
    assert payload["intake_id"] == "v5_31_3_serialization_intake_packet"
    assert payload["runtime_target"] == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER
    assert payload["eligible_for_later_runtime_handler"] is True
    assert payload["runtime_handler_required_for_state_change"] is True
    assert payload["provider_output_remains_untrusted"] is True
    assert payload["accepted_as_trusted_state"] is False
    assert payload["completes_child_question_prerequisites"] is False
    assert payload["mutates_workflow"] is False
    assert payload["mutates_node_metadata"] is False
    assert payload["organic_growth_enabled"] is False
    assert payload["metadata"]["serializable"] is True

    print("PASS: provider_candidate_runtime_intake_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_provider_candidate_runtime_intake_contract_exists()
    test_provider_candidate_runtime_intake_boundary_summary_states_intake_rules()
    test_accepted_review_builds_runtime_intake_packet_without_state_mutation()
    test_runtime_intake_blocks_pending_review()
    test_runtime_intake_validation_blocks_trust_or_prerequisite_side_effects()
    test_provider_candidate_runtime_intake_serializes_to_plain_dict()