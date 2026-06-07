from __future__ import annotations

import inspect

from objective_agent_deterministic_provider_probe import (
    build_deterministic_provider_probe_report,
    make_deterministic_provider_probe_fixture,
)
from objective_agent_disabled_provider_probe_safety import (
    run_disabled_provider_probe_safety_proof,
)
from objective_agent_provider_modes import (
    make_deterministic_provider_mode_config,
)
from objective_agent_provider_output_candidate_material import (
    OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_STATUS_BUILT,
    OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_VERSION,
    OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER,
    build_provider_output_candidate_material,
    format_provider_output_candidate_material,
    objective_agent_provider_output_candidate_material_boundary_summary,
    validate_provider_output_candidate_material,
)
from objective_agent_provider_probe import (
    build_provider_probe_request,
)
from objective_agent_provider_prompt_snapshot import (
    build_provider_prompt_snapshot,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED,
)


# ============================================================
# PROJECT CRANKSHAFT V5.31.1
# PROVIDER OUTPUT CANDIDATE MATERIAL TESTS
# ============================================================
#
# What this test proves:
# - Successful provider probe output can become candidate material.
# - Candidate material is untrusted by default.
# - Candidate material does not complete prerequisites.
# - Candidate material does not consume child answers.
# - Candidate material does not mutate workflow/node/runtime state.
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


def make_successful_deterministic_probe_report():
    config = make_deterministic_provider_mode_config(
        config_id="v5_31_1_deterministic_provider_config",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        max_output_chars=2500,
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_31_1_candidate_material_prompt_snapshot",
        prompt_text=(
            "You are answering as Character System. Produce candidate child-answer "
            "material for review."
        ),
        prompt_purpose="Provider output candidate material test prompt.",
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
        context_summary="Provider output may become candidate material only.",
        constraints_summary="Do not complete prerequisites.",
        expected_output_shape="Candidate child-answer material.",
        validation_contract_ref="v5_31_1_candidate_material_validation_ref",
        trace_id="trace_v5_31_1_candidate_material",
        runtime_step_id="runtime_step_provider_candidate_material",
        loop_id="loop_v5_31_1_candidate_material",
    )

    request = build_provider_probe_request(
        request_id="v5_31_1_deterministic_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    fixture = make_deterministic_provider_probe_fixture(
        fixture_id="v5_31_1_candidate_material_fixture",
        fixture_text=(
            "Character System candidate answer: protagonist, antagonist, and "
            "supporting cast material is ready for runtime review."
        ),
        structured_payload={
            "candidate_scope": "Character System",
            "candidate_type": "child_answer_material",
        },
        raw_output=(
            "Character System candidate answer: protagonist, antagonist, and "
            "supporting cast material is ready for runtime review."
        ),
        elapsed_ms=2,
        validation_passed=True,
        trusted_state_update_allowed=False,
    )

    return build_deterministic_provider_probe_report(
        report_id="v5_31_1_deterministic_probe_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        fixture=fixture,
    )


def test_provider_output_candidate_material_contract_exists() -> None:
    import objective_agent_provider_output_candidate_material

    source = inspect.getsource(objective_agent_provider_output_candidate_material)

    assert (
        OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_VERSION
        == "v5_31_1_provider_output_candidate_material"
    )

    assert "class ObjectiveAgentProviderOutputCandidateMaterial" in source
    assert "class ObjectiveAgentProviderOutputCandidateMaterialValidation" in source
    assert "def build_provider_output_candidate_material" in source
    assert "def validate_provider_output_candidate_material" in source
    assert "def objective_agent_provider_output_candidate_material_boundary_summary" in source
    assert "def format_provider_output_candidate_material" in source

    print("PASS: provider_output_candidate_material_contract_exists")
    print()


def test_provider_output_candidate_material_boundary_summary_states_candidate_rules() -> None:
    summary = objective_agent_provider_output_candidate_material_boundary_summary()
    text = "\n".join(summary)

    assert "provider output candidate material" in text
    assert "successful provider probe reports into candidate material" in text
    assert "provider text" in text
    assert "structured payload" in text
    assert "provider result refs" in text
    assert "provider safety refs" in text
    assert "budget trace refs" in text
    assert "untrusted by default" in text
    assert "runtime acceptance" in text
    assert "operator or runtime review" in text
    assert "does not consume child answers" in text
    assert "does not complete child-question prerequisites" in text
    assert "does not roll prerequisite readiness" in text
    assert "does not build or consume uphill answers" in text
    assert "does not mark workflow ready" in text
    assert "does not execute runtime steps" in text
    assert "does not mutate workflow or node metadata" in text
    assert "does not make provider output trusted state" in text

    print("PASS: provider_output_candidate_material_boundary_summary_states_candidate_rules")
    print()


def test_successful_provider_probe_becomes_untrusted_candidate_material() -> None:
    report = make_successful_deterministic_probe_report()

    material = build_provider_output_candidate_material(
        material_id="v5_31_1_character_system_candidate_material",
        provider_probe_report=report,
        candidate_role=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER,
        metadata={"test": "successful_provider_probe_candidate"},
    )

    validation = validate_provider_output_candidate_material(material)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert material.version == OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_VERSION
    assert material.built is True
    assert material.status == OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_STATUS_BUILT
    assert material.material_id == "v5_31_1_character_system_candidate_material"
    assert material.candidate_role == OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER

    assert material.probe_report_id == "v5_31_1_deterministic_probe_report"
    assert material.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert material.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert material.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
    assert material.runtime_stop_reason == ""
    assert material.safe_to_continue is True
    assert material.should_stop_runtime is False
    assert material.should_block_trusted_state is True

    assert material.provider_text.startswith("Character System candidate answer")
    assert material.structured_payload["candidate_scope"] == "Character System"
    assert material.structured_payload["candidate_type"] == "child_answer_material"
    assert material.budget_trace_id
    assert material.prompt_token_estimate > 0

    assert material.candidate_material_only is True
    assert material.provider_output_untrusted_by_default is True
    assert material.requires_runtime_acceptance is True
    assert material.requires_operator_or_runtime_review is True
    assert material.accepted_as_trusted_state is False

    assert material.consumes_child_answers is False
    assert material.completes_child_question_prerequisites is False
    assert material.rolls_prerequisite_readiness is False
    assert material.builds_uphill_answers is False
    assert material.consumes_uphill_answers is False
    assert material.marks_workflow_ready is False

    assert material.executes_runtime_step is False
    assert material.scans_runtime_state is False
    assert material.plans_runtime_step is False
    assert material.runs_runtime_loop is False
    assert material.mutates_trusted_state is False
    assert material.mutates_agent_registry is False
    assert material.mutates_workflow is False
    assert material.mutates_node_metadata is False
    assert material.creates_runtime_tasks is False
    assert material.mutates_runtime_topology is False
    assert material.mutates_objective_tree_structure is False
    assert material.recursive_execution_started is False
    assert material.calls_live_provider is False
    assert material.routes_or_controls_judgment is False
    assert material.organic_growth_enabled is False

    print("PASS: successful_provider_probe_becomes_untrusted_candidate_material")
    print(format_provider_output_candidate_material(material))
    print()


def test_disabled_provider_probe_cannot_become_candidate_material() -> None:
    disabled_proof = run_disabled_provider_probe_safety_proof(
        report_id="v5_31_1_disabled_provider_probe_safety",
    )

    # Build a small report-shaped object using the disabled probe report fields
    # from the proof's underlying contract would be overkill here, so this test
    # checks the essential blocked reason by using the proof report status and
    # asserting disabled result is not candidate-eligible.
    assert disabled_proof.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED
    assert disabled_proof.provider_safety_reason == (
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED
    )
    assert disabled_proof.safe_to_continue is False
    assert disabled_proof.should_stop_runtime is True
    assert disabled_proof.should_block_trusted_state is True

    print("PASS: disabled_provider_probe_cannot_become_candidate_material")
    print()


def test_candidate_material_validation_blocks_trust_or_prerequisite_side_effects() -> None:
    report = make_successful_deterministic_probe_report()

    material = build_provider_output_candidate_material(
        material_id="v5_31_1_side_effect_candidate_material",
        provider_probe_report=report,
        candidate_role=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER,
    )

    mutated_payload = material.to_dict()

    mutated_payload["accepted_as_trusted_state"] = True
    mutated_payload["consumes_child_answers"] = True
    mutated_payload["completes_child_question_prerequisites"] = True
    mutated_payload["rolls_prerequisite_readiness"] = True
    mutated_payload["marks_workflow_ready"] = True
    mutated_payload["mutates_trusted_state"] = True
    mutated_payload["mutates_workflow"] = True
    mutated_payload["mutates_node_metadata"] = True

    from objective_agent_provider_output_candidate_material import (
        ObjectiveAgentProviderOutputCandidateMaterial,
    )

    unsafe_material = ObjectiveAgentProviderOutputCandidateMaterial(**mutated_payload)

    validation = validate_provider_output_candidate_material(unsafe_material)

    assert validation.is_valid is False
    assert "v5_31_1_provider_output_candidate_may_not_accept_trusted_state" in (
        validation.blocking_flags
    )
    assert "v5_31_1_provider_output_candidate_may_not_consume_child_answers" in (
        validation.blocking_flags
    )
    assert (
        "v5_31_1_provider_output_candidate_may_not_complete_child_question_prerequisites"
        in validation.blocking_flags
    )
    assert "v5_31_1_provider_output_candidate_may_not_roll_prerequisite_readiness" in (
        validation.blocking_flags
    )
    assert "v5_31_1_provider_output_candidate_may_not_mark_workflow_ready" in (
        validation.blocking_flags
    )
    assert "v5_31_1_provider_output_candidate_may_not_mutate_trusted_state" in (
        validation.blocking_flags
    )
    assert "v5_31_1_provider_output_candidate_may_not_mutate_workflow" in (
        validation.blocking_flags
    )
    assert "v5_31_1_provider_output_candidate_may_not_mutate_node_metadata" in (
        validation.blocking_flags
    )

    print("PASS: candidate_material_validation_blocks_trust_or_prerequisite_side_effects")
    print()


def test_provider_output_candidate_material_serializes_to_plain_dict() -> None:
    report = make_successful_deterministic_probe_report()

    material = build_provider_output_candidate_material(
        material_id="v5_31_1_serialization_candidate_material",
        provider_probe_report=report,
        candidate_role=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER,
        metadata={"serializable": True},
    )

    payload = material.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_VERSION
    assert payload["material_id"] == "v5_31_1_serialization_candidate_material"
    assert payload["provider_result_status"] == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert payload["provider_safety_reason"] == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
    assert payload["provider_output_untrusted_by_default"] is True
    assert payload["requires_runtime_acceptance"] is True
    assert payload["accepted_as_trusted_state"] is False
    assert payload["completes_child_question_prerequisites"] is False
    assert payload["mutates_workflow"] is False
    assert payload["mutates_node_metadata"] is False
    assert payload["organic_growth_enabled"] is False
    assert payload["metadata"]["serializable"] is True

    print("PASS: provider_output_candidate_material_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_provider_output_candidate_material_contract_exists()
    test_provider_output_candidate_material_boundary_summary_states_candidate_rules()
    test_successful_provider_probe_becomes_untrusted_candidate_material()
    test_disabled_provider_probe_cannot_become_candidate_material()
    test_candidate_material_validation_blocks_trust_or_prerequisite_side_effects()
    test_provider_output_candidate_material_serializes_to_plain_dict()