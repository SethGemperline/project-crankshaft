from __future__ import annotations

import inspect

from objective_agent_deterministic_provider_probe import (
    build_deterministic_provider_probe_report,
    make_deterministic_provider_probe_fixture,
)
from objective_agent_provider_candidate_review_gate import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_DEFER,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_PENDING,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_REJECT,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_STATUS_READY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_VERSION,
    ObjectiveAgentProviderCandidateReviewGate,
    build_provider_candidate_review_gate,
    format_provider_candidate_review_gate,
    objective_agent_provider_candidate_review_gate_boundary_summary,
    validate_provider_candidate_review_gate,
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
# PROJECT CRANKSHAFT V5.31.2
# PROVIDER CANDIDATE REVIEW GATE TESTS
# ============================================================
#
# What this test proves:
# - Candidate material can be reviewed.
# - Review decisions do not make provider output trusted state.
# - Accept-for-runtime-consideration still requires a later runtime handler.
# - Review gate does not consume child answers or complete prerequisites.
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


def make_successful_candidate_material():
    config = make_deterministic_provider_mode_config(
        config_id="v5_31_2_deterministic_provider_config",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        max_output_chars=2500,
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_31_2_candidate_review_prompt_snapshot",
        prompt_text=(
            "You are answering as Character System. Produce candidate child-answer "
            "material for review gate testing."
        ),
        prompt_purpose="Provider candidate review gate test prompt.",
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
        context_summary="Candidate material is available for review only.",
        constraints_summary="Do not complete prerequisites.",
        expected_output_shape="Candidate child-answer material.",
        validation_contract_ref="v5_31_2_candidate_review_validation_ref",
        trace_id="trace_v5_31_2_candidate_review",
        runtime_step_id="runtime_step_provider_candidate_review",
        loop_id="loop_v5_31_2_candidate_review",
    )

    request = build_provider_probe_request(
        request_id="v5_31_2_deterministic_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    fixture = make_deterministic_provider_probe_fixture(
        fixture_id="v5_31_2_candidate_review_fixture",
        fixture_text=(
            "Character System candidate review material: protagonist, antagonist, "
            "and supporting cast details are ready for review."
        ),
        structured_payload={
            "candidate_scope": "Character System",
            "candidate_type": "child_answer_material",
            "review_hint": "ready for runtime consideration",
        },
        raw_output=(
            "Character System candidate review material: protagonist, antagonist, "
            "and supporting cast details are ready for review."
        ),
        elapsed_ms=2,
        validation_passed=True,
        trusted_state_update_allowed=False,
    )

    report = build_deterministic_provider_probe_report(
        report_id="v5_31_2_deterministic_probe_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        fixture=fixture,
    )

    return build_provider_output_candidate_material(
        material_id="v5_31_2_character_system_candidate_material",
        provider_probe_report=report,
        candidate_role=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER,
    )


def test_provider_candidate_review_gate_contract_exists() -> None:
    import objective_agent_provider_candidate_review_gate

    source = inspect.getsource(objective_agent_provider_candidate_review_gate)

    assert (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_VERSION
        == "v5_31_2_provider_candidate_review_gate"
    )

    assert "class ObjectiveAgentProviderCandidateReviewGate" in source
    assert "class ObjectiveAgentProviderCandidateReviewGateValidation" in source
    assert "def build_provider_candidate_review_gate" in source
    assert "def validate_provider_candidate_review_gate" in source
    assert "def objective_agent_provider_candidate_review_gate_boundary_summary" in source
    assert "def format_provider_candidate_review_gate" in source

    print("PASS: provider_candidate_review_gate_contract_exists")
    print()


def test_provider_candidate_review_gate_boundary_summary_states_review_rules() -> None:
    summary = objective_agent_provider_candidate_review_gate_boundary_summary()
    text = "\n".join(summary)

    assert "provider candidate review gate" in text
    assert "without accepting it as trusted state" in text
    assert "pending" in text
    assert "accept-for-runtime-consideration" in text
    assert "reject" in text
    assert "defer" in text
    assert "candidate material refs" in text
    assert "provider result refs" in text
    assert "provider safety refs" in text
    assert "budget trace refs" in text
    assert "requires a later runtime handler" in text
    assert "does not consume child answers" in text
    assert "does not complete child-question prerequisites" in text
    assert "does not roll prerequisite readiness" in text
    assert "does not build or consume uphill answers" in text
    assert "does not mark workflow ready" in text
    assert "does not execute runtime steps" in text
    assert "does not mutate workflow or node metadata" in text
    assert "does not make provider output trusted state" in text

    print("PASS: provider_candidate_review_gate_boundary_summary_states_review_rules")
    print()


def test_candidate_review_gate_pending_review_preserves_refs_without_mutation() -> None:
    material = make_successful_candidate_material()

    review = build_provider_candidate_review_gate(
        review_id="v5_31_2_pending_review_gate",
        candidate_material=material,
        decision=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_PENDING,
        reviewer_id="operator",
        review_reason="Initial pending review.",
        review_summary="Candidate material is visible but not accepted.",
    )

    validation = validate_provider_candidate_review_gate(review)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert review.version == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_VERSION
    assert review.built is True
    assert review.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_STATUS_READY
    assert review.review_id == "v5_31_2_pending_review_gate"
    assert review.decision == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_PENDING

    assert review.pending_review is True
    assert review.accepted_for_runtime_consideration is False
    assert review.rejected is False
    assert review.deferred is False

    assert review.candidate_material_id == material.material_id
    assert review.probe_report_id == material.probe_report_id
    assert review.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert review.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert review.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
    assert review.budget_trace_id == material.budget_trace_id
    assert review.prompt_token_estimate == material.prompt_token_estimate
    assert "candidate_scope" in review.structured_payload_keys

    assert review.review_gate_only is True
    assert review.preserves_candidate_material_refs is True
    assert review.preserves_provider_result_refs is True
    assert review.preserves_provider_safety_refs is True
    assert review.preserves_budget_trace_refs is True
    assert review.requires_later_runtime_handler_for_state_change is True
    assert review.accepted_candidate_remains_untrusted is True

    assert review.accepted_as_trusted_state is False
    assert review.consumes_child_answers is False
    assert review.completes_child_question_prerequisites is False
    assert review.rolls_prerequisite_readiness is False
    assert review.builds_uphill_answers is False
    assert review.consumes_uphill_answers is False
    assert review.marks_workflow_ready is False

    assert review.executes_runtime_step is False
    assert review.scans_runtime_state is False
    assert review.plans_runtime_step is False
    assert review.runs_runtime_loop is False
    assert review.mutates_trusted_state is False
    assert review.mutates_agent_registry is False
    assert review.mutates_workflow is False
    assert review.mutates_node_metadata is False
    assert review.creates_runtime_tasks is False
    assert review.mutates_runtime_topology is False
    assert review.mutates_objective_tree_structure is False
    assert review.recursive_execution_started is False
    assert review.calls_live_provider is False
    assert review.routes_or_controls_judgment is False
    assert review.organic_growth_enabled is False

    print("PASS: candidate_review_gate_pending_review_preserves_refs_without_mutation")
    print(format_provider_candidate_review_gate(review))
    print()


def test_candidate_review_gate_accept_for_runtime_consideration_remains_untrusted() -> None:
    material = make_successful_candidate_material()

    review = build_provider_candidate_review_gate(
        review_id="v5_31_2_accept_review_gate",
        candidate_material=material,
        decision=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME,
        reviewer_id="operator",
        review_reason="Candidate is coherent enough for later runtime handler.",
        review_summary="Accepted for runtime consideration only.",
    )

    validation = validate_provider_candidate_review_gate(review)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert review.decision == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME
    assert review.accepted_for_runtime_consideration is True
    assert review.pending_review is False
    assert review.rejected is False
    assert review.deferred is False

    assert review.accepted_candidate_remains_untrusted is True
    assert review.requires_later_runtime_handler_for_state_change is True
    assert review.accepted_as_trusted_state is False
    assert review.mutates_trusted_state is False
    assert review.completes_child_question_prerequisites is False
    assert review.consumes_child_answers is False
    assert review.marks_workflow_ready is False

    print("PASS: candidate_review_gate_accept_for_runtime_consideration_remains_untrusted")
    print()


def test_candidate_review_gate_reject_and_defer_decisions_are_review_only() -> None:
    material = make_successful_candidate_material()

    reject_review = build_provider_candidate_review_gate(
        review_id="v5_31_2_reject_review_gate",
        candidate_material=material,
        decision=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_REJECT,
        reviewer_id="operator",
        review_reason="Candidate needs regeneration.",
    )

    defer_review = build_provider_candidate_review_gate(
        review_id="v5_31_2_defer_review_gate",
        candidate_material=material,
        decision=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_DEFER,
        reviewer_id="operator",
        review_reason="Wait for more context.",
    )

    reject_validation = validate_provider_candidate_review_gate(reject_review)
    defer_validation = validate_provider_candidate_review_gate(defer_review)

    assert reject_validation.is_valid is True
    assert defer_validation.is_valid is True

    assert reject_review.rejected is True
    assert reject_review.accepted_for_runtime_consideration is False
    assert reject_review.mutates_trusted_state is False
    assert reject_review.completes_child_question_prerequisites is False

    assert defer_review.deferred is True
    assert defer_review.accepted_for_runtime_consideration is False
    assert defer_review.mutates_trusted_state is False
    assert defer_review.completes_child_question_prerequisites is False

    print("PASS: candidate_review_gate_reject_and_defer_decisions_are_review_only")
    print()


def test_candidate_review_gate_validation_blocks_trust_or_prerequisite_side_effects() -> None:
    material = make_successful_candidate_material()

    review = build_provider_candidate_review_gate(
        review_id="v5_31_2_unsafe_review_gate",
        candidate_material=material,
        decision=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME,
    )

    unsafe_payload = review.to_dict()

    unsafe_payload["accepted_as_trusted_state"] = True
    unsafe_payload["consumes_child_answers"] = True
    unsafe_payload["completes_child_question_prerequisites"] = True
    unsafe_payload["rolls_prerequisite_readiness"] = True
    unsafe_payload["marks_workflow_ready"] = True
    unsafe_payload["mutates_trusted_state"] = True
    unsafe_payload["mutates_workflow"] = True
    unsafe_payload["mutates_node_metadata"] = True

    unsafe_review = ObjectiveAgentProviderCandidateReviewGate(**unsafe_payload)

    validation = validate_provider_candidate_review_gate(unsafe_review)

    assert validation.is_valid is False
    assert "v5_31_2_provider_candidate_review_may_not_accept_trusted_state" in (
        validation.blocking_flags
    )
    assert "v5_31_2_provider_candidate_review_may_not_consume_child_answers" in (
        validation.blocking_flags
    )
    assert (
        "v5_31_2_provider_candidate_review_may_not_complete_child_question_prerequisites"
        in validation.blocking_flags
    )
    assert "v5_31_2_provider_candidate_review_may_not_roll_prerequisite_readiness" in (
        validation.blocking_flags
    )
    assert "v5_31_2_provider_candidate_review_may_not_mark_workflow_ready" in (
        validation.blocking_flags
    )
    assert "v5_31_2_provider_candidate_review_may_not_mutate_trusted_state" in (
        validation.blocking_flags
    )
    assert "v5_31_2_provider_candidate_review_may_not_mutate_workflow" in (
        validation.blocking_flags
    )
    assert "v5_31_2_provider_candidate_review_may_not_mutate_node_metadata" in (
        validation.blocking_flags
    )

    print("PASS: candidate_review_gate_validation_blocks_trust_or_prerequisite_side_effects")
    print()


def test_provider_candidate_review_gate_serializes_to_plain_dict() -> None:
    material = make_successful_candidate_material()

    review = build_provider_candidate_review_gate(
        review_id="v5_31_2_serialization_review_gate",
        candidate_material=material,
        decision=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME,
        metadata={"serializable": True},
    )

    payload = review.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_VERSION
    assert payload["review_id"] == "v5_31_2_serialization_review_gate"
    assert payload["decision"] == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME
    assert payload["accepted_for_runtime_consideration"] is True
    assert payload["accepted_as_trusted_state"] is False
    assert payload["completes_child_question_prerequisites"] is False
    assert payload["mutates_workflow"] is False
    assert payload["mutates_node_metadata"] is False
    assert payload["organic_growth_enabled"] is False
    assert payload["metadata"]["serializable"] is True

    print("PASS: provider_candidate_review_gate_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_provider_candidate_review_gate_contract_exists()
    test_provider_candidate_review_gate_boundary_summary_states_review_rules()
    test_candidate_review_gate_pending_review_preserves_refs_without_mutation()
    test_candidate_review_gate_accept_for_runtime_consideration_remains_untrusted()
    test_candidate_review_gate_reject_and_defer_decisions_are_review_only()
    test_candidate_review_gate_validation_blocks_trust_or_prerequisite_side_effects()
    test_provider_candidate_review_gate_serializes_to_plain_dict()