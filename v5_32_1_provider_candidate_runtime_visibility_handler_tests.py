from __future__ import annotations

import inspect

from objective_agent_deterministic_provider_probe import (
    build_deterministic_provider_probe_report,
    make_deterministic_provider_probe_fixture,
)
from objective_agent_provider_candidate_review_gate import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME,
    build_provider_candidate_review_gate,
)
from objective_agent_provider_candidate_runtime_intake import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
    build_provider_candidate_runtime_intake_packet,
)
from objective_agent_provider_candidate_runtime_visibility_handler import (
    DEFAULT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_HOLDER_KEY,
    DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_STATUS_READY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_VERSION,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE,
    build_provider_candidate_runtime_visible_material,
    build_provider_candidate_runtime_visibility_handler_report,
    make_provider_candidate_runtime_visibility_handler,
    objective_agent_provider_candidate_runtime_visibility_boundary_summary,
    validate_provider_candidate_runtime_visibility_handler_report,
    validate_provider_candidate_runtime_visible_material,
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
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    make_objective_agent_runtime_step,
    make_runtime_step_boundary,
    make_runtime_step_expected_mutation,
)


# ============================================================
# PROJECT CRANKSHAFT V5.32.1
# PROVIDER CANDIDATE RUNTIME VISIBILITY HANDLER TESTS
# ============================================================
#
# What this test proves:
# - Provider candidate runtime intake can be received by an explicit handler.
# - Handler creates runtime-visible material and stores it in holder.
# - Visible material remains untrusted and non-consuming.
# - No child answers are consumed.
# - No child-question prerequisites are completed.
# - No workflow/node/runtime state is mutated.
#
# Boundary:
# - No live Ollama/provider call.
# - No prerequisite completion.
# - No child-answer consumption.
# - No workflow readiness rollup.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree mutation.
# - No Judgment routing/control.
# - No organic growth.


def make_test_runtime_intake_packet():
    config = make_deterministic_provider_mode_config(
        config_id="v5_32_1_deterministic_provider_config",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        max_output_chars=2500,
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_32_1_visibility_prompt_snapshot",
        prompt_text=(
            "You are answering as Character System. Produce provider candidate "
            "material for runtime visibility testing."
        ),
        prompt_purpose="Provider candidate runtime visibility handler test prompt.",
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
        context_summary="Candidate intake will become runtime-visible only.",
        constraints_summary="Do not consume child answers or complete prerequisites.",
        expected_output_shape="Candidate child-answer material.",
        validation_contract_ref="v5_32_1_visibility_validation_ref",
        trace_id="trace_v5_32_1_visibility",
        runtime_step_id="runtime_step_provider_candidate_visibility",
        loop_id="loop_v5_32_1_visibility",
    )

    request = build_provider_probe_request(
        request_id="v5_32_1_deterministic_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    fixture = make_deterministic_provider_probe_fixture(
        fixture_id="v5_32_1_visibility_fixture",
        fixture_text=(
            "Character System provider candidate material is visible to runtime "
            "but remains untrusted and non-consuming."
        ),
        structured_payload={
            "candidate_scope": "Character System",
            "candidate_type": "child_answer_material",
            "visibility": "runtime_visible_only",
        },
        raw_output=(
            "Character System provider candidate material is visible to runtime "
            "but remains untrusted and non-consuming."
        ),
        elapsed_ms=2,
        validation_passed=True,
        trusted_state_update_allowed=False,
    )

    probe_report = build_deterministic_provider_probe_report(
        report_id="v5_32_1_deterministic_probe_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        fixture=fixture,
    )

    material = build_provider_output_candidate_material(
        material_id="v5_32_1_candidate_material",
        provider_probe_report=probe_report,
        candidate_role=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER,
    )

    review = build_provider_candidate_review_gate(
        review_id="v5_32_1_candidate_review_gate",
        candidate_material=material,
        decision=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME,
        reviewer_id="operator",
        review_reason="Accepted only for runtime visibility.",
        review_summary="Still requires later runtime consumption handler.",
    )

    return build_provider_candidate_runtime_intake_packet(
        intake_id="v5_32_1_runtime_intake_packet",
        candidate_material=material,
        review_gate=review,
        runtime_target=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
        intended_runtime_handler="future_provider_candidate_child_answer_handler",
        intake_reason="Accepted review is ready for runtime visibility.",
        intake_summary="Visibility only; no consumption.",
    )


def make_test_runtime_step():
    return make_objective_agent_runtime_step(
        step_id="v5_32_1_visibility_runtime_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        title="Make provider candidate visible",
        rationale=(
            "Accepted provider candidate runtime intake is available and should "
            "be made runtime-visible without consumption."
        ),
        source_refs=[],
        target_refs=[],
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="provider_candidate_visibility",
            mutation_summary=(
                "Make provider candidate material visible to runtime only; "
                "do not consume child answers or complete prerequisites."
            ),
            expected_result_ref="provider_candidate_runtime_visible_material",
            expected_completion_signal="provider_candidate_visible_only",
        ),
        boundary=make_runtime_step_boundary(),
        eligible=True,
        eligibility_reason="Provider candidate intake is available for visibility only.",
        priority=10,
        stop_behavior="pause_after_step",
        pause_after_step=True,
        created_at="2026-06-06T23:32:01+00:00",
    )


def test_provider_candidate_runtime_visibility_handler_contract_exists() -> None:
    import objective_agent_provider_candidate_runtime_visibility_handler

    source = inspect.getsource(
        objective_agent_provider_candidate_runtime_visibility_handler
    )

    assert (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_VERSION
        == "v5_32_1_provider_candidate_runtime_visibility_handler"
    )

    assert "class ObjectiveAgentProviderCandidateRuntimeVisibleMaterial" in source
    assert "class ObjectiveAgentProviderCandidateRuntimeVisibilityHandlerReport" in source
    assert "def build_provider_candidate_runtime_visible_material" in source
    assert "def validate_provider_candidate_runtime_visible_material" in source
    assert "def make_provider_candidate_runtime_visibility_handler" in source
    assert "def build_provider_candidate_runtime_visibility_handler_report" in source
    assert "def objective_agent_provider_candidate_runtime_visibility_boundary_summary" in source

    print("PASS: provider_candidate_runtime_visibility_handler_contract_exists")
    print()


def test_provider_candidate_runtime_visibility_boundary_summary_states_handler_rules() -> None:
    summary = objective_agent_provider_candidate_runtime_visibility_boundary_summary()
    text = "\n".join(summary)

    assert "provider candidate runtime visibility handler" in text
    assert "runtime intake packet from a runtime holder" in text
    assert "runtime-visible provider candidate material" in text
    assert "explicit handler" in text
    assert "stores visible material back into the holder" in text
    assert "executor-compatible handler result" in text
    assert "provider output untrusted" in text
    assert "later runtime handler" in text
    assert "does not consume child answers" in text
    assert "does not complete child-question prerequisites" in text
    assert "does not roll prerequisite readiness" in text
    assert "does not build or consume uphill answers" in text
    assert "does not mark workflow ready" in text
    assert "does not mutate workflow or node metadata" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not call live Ollama/provider" in text
    assert "does not make provider output trusted state" in text

    print("PASS: provider_candidate_runtime_visibility_boundary_summary_states_handler_rules")
    print()


def test_provider_candidate_runtime_visibility_handler_report_is_valid() -> None:
    report = build_provider_candidate_runtime_visibility_handler_report(
        report_id="v5_32_1_visibility_handler_report",
    )

    validation = validate_provider_candidate_runtime_visibility_handler_report(report)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert report.built is True
    assert report.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_STATUS_READY
    assert report.handler_id == "v5_32_1_provider_candidate_runtime_visibility_handler"
    assert report.intake_holder_key == DEFAULT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_HOLDER_KEY
    assert report.visible_material_holder_key == DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY
    assert report.exports_executor_handler is True
    assert report.reads_intake_from_holder is True
    assert report.stores_visible_material_in_holder is True
    assert report.returns_executor_handler_result is True

    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False
    assert report.rolls_prerequisite_readiness is False
    assert report.mutates_workflow is False
    assert report.mutates_node_metadata is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.calls_live_provider is False
    assert report.organic_growth_enabled is False

    print("PASS: provider_candidate_runtime_visibility_handler_report_is_valid")
    print()


def test_runtime_visible_material_preserves_intake_refs_without_consumption() -> None:
    intake = make_test_runtime_intake_packet()

    visible_material = build_provider_candidate_runtime_visible_material(
        visible_material_id="v5_32_1_visible_material",
        intake_packet=intake,
        metadata={"test": "direct_visibility_build"},
    )

    validation = validate_provider_candidate_runtime_visible_material(visible_material)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert visible_material.visible is True
    assert visible_material.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE
    assert visible_material.visible_material_id == "v5_32_1_visible_material"

    assert visible_material.intake_id == intake.intake_id
    assert visible_material.runtime_target == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER
    assert visible_material.candidate_material_id == intake.candidate_material_id
    assert visible_material.review_id == intake.review_id
    assert visible_material.probe_report_id == intake.probe_report_id

    assert visible_material.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert visible_material.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert visible_material.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
    assert visible_material.provider_output_remains_untrusted is True
    assert visible_material.requires_later_runtime_handler_for_consumption is True

    assert visible_material.runtime_visible_material_only is True
    assert visible_material.visibility_created_by_explicit_handler is True
    assert visible_material.preserves_intake_refs is True
    assert visible_material.preserves_review_refs is True
    assert visible_material.preserves_candidate_material_refs is True
    assert visible_material.preserves_provider_result_refs is True
    assert visible_material.preserves_provider_safety_refs is True
    assert visible_material.preserves_budget_trace_refs is True

    assert visible_material.accepted_as_trusted_state is False
    assert visible_material.consumes_child_answers is False
    assert visible_material.completes_child_question_prerequisites is False
    assert visible_material.rolls_prerequisite_readiness is False
    assert visible_material.builds_uphill_answers is False
    assert visible_material.consumes_uphill_answers is False
    assert visible_material.marks_workflow_ready is False

    assert visible_material.mutates_agent_registry is False
    assert visible_material.mutates_workflow is False
    assert visible_material.mutates_node_metadata is False
    assert visible_material.creates_runtime_tasks is False
    assert visible_material.mutates_runtime_topology is False
    assert visible_material.mutates_objective_tree_structure is False
    assert visible_material.recursive_execution_started is False
    assert visible_material.calls_live_provider is False
    assert visible_material.routes_or_controls_judgment is False
    assert visible_material.organic_growth_enabled is False

    print("PASS: runtime_visible_material_preserves_intake_refs_without_consumption")
    print()


def test_visibility_handler_reads_intake_and_stores_visible_material_in_holder() -> None:
    intake = make_test_runtime_intake_packet()
    holder = {
        DEFAULT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_HOLDER_KEY: intake,
    }

    handler = make_provider_candidate_runtime_visibility_handler(holder=holder)
    step = make_test_runtime_step()

    result = handler(step)

    assert result.succeeded is True
    assert result.handler_id == "v5_32_1_provider_candidate_runtime_visibility_handler"
    assert result.result_ref.startswith("visible_provider_candidate_")
    assert "runtime-visible" in result.result_summary
    assert result.mutated_agent_registry is False
    assert result.mutated_workflow is False
    assert result.mutated_node_metadata is False
    assert result.created_runtime_tasks is False
    assert result.mutated_runtime_topology is False
    assert result.mutated_objective_tree_structure is False
    assert result.started_recursive_execution is False
    assert result.called_live_provider is False
    assert result.routed_or_controlled_judgment is False
    assert result.blocking_flags == []

    assert DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY in holder

    visible_material = holder[DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY]
    validation = validate_provider_candidate_runtime_visible_material(visible_material)

    assert validation.is_valid is True
    assert visible_material.visible is True
    assert visible_material.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE
    assert visible_material.intake_id == intake.intake_id
    assert visible_material.provider_output_remains_untrusted is True
    assert visible_material.consumes_child_answers is False
    assert visible_material.completes_child_question_prerequisites is False
    assert visible_material.mutates_workflow is False
    assert visible_material.mutates_node_metadata is False

    print("PASS: visibility_handler_reads_intake_and_stores_visible_material_in_holder")
    print()


def test_visibility_handler_blocks_missing_intake_without_mutation() -> None:
    holder = {}
    handler = make_provider_candidate_runtime_visibility_handler(holder=holder)
    step = make_test_runtime_step()

    result = handler(step)

    assert result.succeeded is False
    assert result.result_ref == ""
    assert "missing" in result.result_summary
    assert "missing_provider_candidate_runtime_intake_packet" in result.blocking_flags
    assert result.mutated_agent_registry is False
    assert result.mutated_workflow is False
    assert result.mutated_node_metadata is False
    assert result.created_runtime_tasks is False
    assert result.mutated_runtime_topology is False
    assert result.mutated_objective_tree_structure is False
    assert result.called_live_provider is False

    assert DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY not in holder

    print("PASS: visibility_handler_blocks_missing_intake_without_mutation")
    print()


def test_visible_material_validation_blocks_consumption_or_mutation_flags() -> None:
    intake = make_test_runtime_intake_packet()

    visible_material = build_provider_candidate_runtime_visible_material(
        visible_material_id="v5_32_1_unsafe_visible_material",
        intake_packet=intake,
    )

    unsafe_payload = visible_material.to_dict()

    unsafe_payload["accepted_as_trusted_state"] = True
    unsafe_payload["consumes_child_answers"] = True
    unsafe_payload["completes_child_question_prerequisites"] = True
    unsafe_payload["rolls_prerequisite_readiness"] = True
    unsafe_payload["marks_workflow_ready"] = True
    unsafe_payload["mutates_workflow"] = True
    unsafe_payload["mutates_node_metadata"] = True

    from objective_agent_provider_candidate_runtime_visibility_handler import (
        ObjectiveAgentProviderCandidateRuntimeVisibleMaterial,
    )

    unsafe_material = ObjectiveAgentProviderCandidateRuntimeVisibleMaterial(
        **unsafe_payload
    )

    validation = validate_provider_candidate_runtime_visible_material(
        unsafe_material
    )

    assert validation.is_valid is False
    assert "v5_32_1_visible_material_may_not_accept_trusted_state" in (
        validation.blocking_flags
    )
    assert "v5_32_1_visible_material_may_not_consume_child_answers" in (
        validation.blocking_flags
    )
    assert (
        "v5_32_1_visible_material_may_not_complete_child_question_prerequisites"
        in validation.blocking_flags
    )
    assert "v5_32_1_visible_material_may_not_roll_prerequisite_readiness" in (
        validation.blocking_flags
    )
    assert "v5_32_1_visible_material_may_not_mark_workflow_ready" in (
        validation.blocking_flags
    )
    assert "v5_32_1_visible_material_may_not_mutate_workflow" in (
        validation.blocking_flags
    )
    assert "v5_32_1_visible_material_may_not_mutate_node_metadata" in (
        validation.blocking_flags
    )

    print("PASS: visible_material_validation_blocks_consumption_or_mutation_flags")
    print()


if __name__ == "__main__":
    test_provider_candidate_runtime_visibility_handler_contract_exists()
    test_provider_candidate_runtime_visibility_boundary_summary_states_handler_rules()
    test_provider_candidate_runtime_visibility_handler_report_is_valid()
    test_runtime_visible_material_preserves_intake_refs_without_consumption()
    test_visibility_handler_reads_intake_and_stores_visible_material_in_holder()
    test_visibility_handler_blocks_missing_intake_without_mutation()
    test_visible_material_validation_blocks_consumption_or_mutation_flags()