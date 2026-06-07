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
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE,
    validate_provider_candidate_runtime_visible_material,
)
from objective_agent_provider_candidate_visibility_registry_adapter import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_STATUS_READY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_VERSION,
    build_provider_candidate_visibility_registry_adapter_report,
    format_provider_candidate_visibility_registry_adapter_report,
    make_provider_candidate_visibility_handler_registry,
    objective_agent_provider_candidate_visibility_registry_adapter_boundary_summary,
    validate_provider_candidate_visibility_registry_adapter_report,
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
from objective_agent_runtime_handler_registry import (
    OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_READY,
    export_executor_step_handler_map,
    get_runtime_step_handler,
    validate_runtime_handler_registry,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    make_objective_agent_runtime_step,
    make_runtime_step_boundary,
    make_runtime_step_expected_mutation,
)


# ============================================================
# PROJECT CRANKSHAFT V5.32.2
# PROVIDER CANDIDATE VISIBILITY REGISTRY ADAPTER TESTS
# ============================================================
#
# What this test proves:
# - V5.32.1 visibility handler can be registered in runtime handler registry.
# - Registered handler can be retrieved by lookup.
# - Registered handler can be exported in executor handler map.
# - Registry wiring does not execute runtime loop or mutate workflow/node state.
#
# Boundary:
# - No runtime loop execution.
# - No child-answer consumption.
# - No child-question prerequisite completion.
# - No workflow readiness rollup.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree mutation.
# - No live provider call.
# - No Judgment routing/control.
# - No organic growth.


def make_test_runtime_intake_packet():
    config = make_deterministic_provider_mode_config(
        config_id="v5_32_2_deterministic_provider_config",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        max_output_chars=2500,
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_32_2_registry_prompt_snapshot",
        prompt_text=(
            "You are answering as Character System. Produce provider candidate "
            "material for registry adapter testing."
        ),
        prompt_purpose="Provider candidate visibility registry adapter test prompt.",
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
        context_summary="Candidate intake will be exposed through registry handler.",
        constraints_summary="Do not consume child answers or complete prerequisites.",
        expected_output_shape="Candidate child-answer material.",
        validation_contract_ref="v5_32_2_registry_validation_ref",
        trace_id="trace_v5_32_2_registry_adapter",
        runtime_step_id="runtime_step_provider_candidate_registry_adapter",
        loop_id="loop_v5_32_2_registry_adapter",
    )

    request = build_provider_probe_request(
        request_id="v5_32_2_deterministic_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    fixture = make_deterministic_provider_probe_fixture(
        fixture_id="v5_32_2_registry_fixture",
        fixture_text=(
            "Character System provider candidate material is available to a "
            "registered runtime visibility handler."
        ),
        structured_payload={
            "candidate_scope": "Character System",
            "candidate_type": "child_answer_material",
            "registry": "visibility_handler",
        },
        raw_output=(
            "Character System provider candidate material is available to a "
            "registered runtime visibility handler."
        ),
        elapsed_ms=2,
        validation_passed=True,
        trusted_state_update_allowed=False,
    )

    probe_report = build_deterministic_provider_probe_report(
        report_id="v5_32_2_deterministic_probe_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        fixture=fixture,
    )

    material = build_provider_output_candidate_material(
        material_id="v5_32_2_candidate_material",
        provider_probe_report=probe_report,
        candidate_role=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER,
    )

    review = build_provider_candidate_review_gate(
        review_id="v5_32_2_candidate_review_gate",
        candidate_material=material,
        decision=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME,
        reviewer_id="operator",
        review_reason="Accepted only for registered runtime visibility.",
        review_summary="Still requires later consumption handler.",
    )

    return build_provider_candidate_runtime_intake_packet(
        intake_id="v5_32_2_runtime_intake_packet",
        candidate_material=material,
        review_gate=review,
        runtime_target=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
        intended_runtime_handler="future_provider_candidate_child_answer_handler",
        intake_reason="Accepted review is ready for registered runtime visibility.",
        intake_summary="Registry adapter only; no consumption.",
    )


def make_test_runtime_step():
    return make_objective_agent_runtime_step(
        step_id="v5_32_2_registry_visibility_runtime_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        title="Make provider candidate visible through registry",
        rationale=(
            "Accepted provider candidate runtime intake is available and should "
            "be made runtime-visible through an explicitly registered handler."
        ),
        source_refs=[],
        target_refs=[],
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="provider_candidate_visibility_registry_adapter",
            mutation_summary=(
                "Use registered visibility handler to make provider candidate "
                "material visible only."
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
        created_at="2026-06-06T23:32:02+00:00",
    )


def test_provider_candidate_visibility_registry_adapter_contract_exists() -> None:
    import objective_agent_provider_candidate_visibility_registry_adapter

    source = inspect.getsource(
        objective_agent_provider_candidate_visibility_registry_adapter
    )

    assert (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_VERSION
        == "v5_32_2_provider_candidate_visibility_registry_adapter"
    )

    assert "class ObjectiveAgentProviderCandidateVisibilityRegistryAdapterReport" in source
    assert "def make_provider_candidate_visibility_handler_registry" in source
    assert "def build_provider_candidate_visibility_registry_adapter_report" in source
    assert "def validate_provider_candidate_visibility_registry_adapter_report" in source
    assert "def objective_agent_provider_candidate_visibility_registry_adapter_boundary_summary" in source
    assert "def format_provider_candidate_visibility_registry_adapter_report" in source

    print("PASS: provider_candidate_visibility_registry_adapter_contract_exists")
    print()


def test_provider_candidate_visibility_registry_adapter_boundary_summary_states_rules() -> None:
    summary = objective_agent_provider_candidate_visibility_registry_adapter_boundary_summary()
    text = "\n".join(summary)

    assert "registers the provider candidate runtime visibility handler" in text
    assert "existing runtime handler registry" in text
    assert "executor-compatible handler map" in text
    assert "callable through registry lookup" in text
    assert "callable through handler-map export" in text
    assert "registry-adapter only" in text
    assert "does not execute runtime steps" in text
    assert "does not run a runtime loop" in text
    assert "does not consume child answers" in text
    assert "does not complete child-question prerequisites" in text
    assert "does not roll prerequisite readiness" in text
    assert "does not mark workflow ready" in text
    assert "does not mutate workflow or node metadata" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not call live Ollama/provider" in text
    assert "does not enable organic growth" in text

    print("PASS: provider_candidate_visibility_registry_adapter_boundary_summary_states_rules")
    print()


def test_visibility_registry_adapter_report_is_valid() -> None:
    holder = {
        DEFAULT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_HOLDER_KEY: make_test_runtime_intake_packet(),
    }

    report = build_provider_candidate_visibility_registry_adapter_report(
        report_id="v5_32_2_visibility_registry_adapter_report",
        holder=holder,
    )

    validation = validate_provider_candidate_visibility_registry_adapter_report(report)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert report.built is True
    assert report.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_STATUS_READY
    assert report.registry_status == OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_READY
    assert report.registry_valid is True

    assert report.registered_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION
    assert report.handler_registered is True
    assert report.handler_callable is True
    assert report.lookup_handler_callable is True
    assert report.exported_handler_map_count == 1
    assert report.exported_handler_map_contains_step is True
    assert report.exported_handler_callable is True

    assert report.registers_visibility_handler is True
    assert report.exports_executor_handler_map is True
    assert report.uses_existing_runtime_handler_registry is True
    assert report.requires_explicit_handler is True
    assert report.registry_adapter_only is True

    assert report.may_mutate_agent_registry is False
    assert report.may_mutate_leaf_registry is False
    assert report.may_mutate_workflow is False
    assert report.may_mutate_node_metadata is False
    assert report.may_create_runtime_tasks is False
    assert report.may_mutate_runtime_topology is False
    assert report.may_mutate_objective_tree_structure is False
    assert report.may_call_live_provider is False

    assert report.executes_runtime_step is False
    assert report.runs_runtime_loop is False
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

    print("PASS: visibility_registry_adapter_report_is_valid")
    print(format_provider_candidate_visibility_registry_adapter_report(report))
    print()


def test_visibility_handler_registers_and_exports_callable_handler() -> None:
    holder = {
        DEFAULT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_HOLDER_KEY: make_test_runtime_intake_packet(),
    }

    registry = make_provider_candidate_visibility_handler_registry(
        holder=holder,
        registry_id="v5_32_2_callable_visibility_registry",
    )

    registry_blockers = validate_runtime_handler_registry(registry)

    assert registry_blockers == []
    assert registry.status == OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_READY
    assert OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION in (
        registry.registrations_by_step_type
    )

    registration = registry.registrations_by_step_type[
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION
    ]

    assert registration.handler is not None
    assert callable(registration.handler)
    assert registration.enabled is True
    assert registration.requires_explicit_handler is True
    assert registration.may_mutate_agent_registry is False
    assert registration.may_mutate_leaf_registry is False
    assert registration.may_mutate_workflow is False
    assert registration.may_mutate_node_metadata is False
    assert registration.may_create_runtime_tasks is False
    assert registration.may_mutate_runtime_topology is False
    assert registration.may_mutate_objective_tree_structure is False
    assert registration.may_call_live_provider is False

    lookup_handler = get_runtime_step_handler(
        registry=registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    )

    handler_map = export_executor_step_handler_map(registry=registry)

    assert callable(lookup_handler)
    assert OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION in handler_map
    assert callable(handler_map[OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION])

    print("PASS: visibility_handler_registers_and_exports_callable_handler")
    print()


def test_exported_visibility_handler_runs_without_consumption_or_mutation() -> None:
    intake = make_test_runtime_intake_packet()
    holder = {
        DEFAULT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_HOLDER_KEY: intake,
    }

    registry = make_provider_candidate_visibility_handler_registry(
        holder=holder,
        registry_id="v5_32_2_exported_handler_registry",
    )

    handler_map = export_executor_step_handler_map(registry=registry)
    handler = handler_map[OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION]

    result = handler(make_test_runtime_step())

    assert result.succeeded is True
    assert result.result_ref.startswith("visible_provider_candidate_")
    assert result.mutated_agent_registry is False
    assert result.mutated_leaf_registry is False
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
    visible_validation = validate_provider_candidate_runtime_visible_material(
        visible_material
    )

    assert visible_validation.is_valid is True
    assert visible_material.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE
    assert visible_material.provider_output_remains_untrusted is True
    assert visible_material.consumes_child_answers is False
    assert visible_material.completes_child_question_prerequisites is False
    assert visible_material.rolls_prerequisite_readiness is False
    assert visible_material.marks_workflow_ready is False
    assert visible_material.mutates_workflow is False
    assert visible_material.mutates_node_metadata is False
    assert visible_material.creates_runtime_tasks is False
    assert visible_material.mutates_runtime_topology is False
    assert visible_material.mutates_objective_tree_structure is False

    print("PASS: exported_visibility_handler_runs_without_consumption_or_mutation")
    print()


def test_provider_candidate_visibility_registry_adapter_serializes_to_plain_dict() -> None:
    holder = {
        DEFAULT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_HOLDER_KEY: make_test_runtime_intake_packet(),
    }

    report = build_provider_candidate_visibility_registry_adapter_report(
        report_id="v5_32_2_serialization_report",
        holder=holder,
    )

    payload = report.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_VERSION
    assert payload["report_id"] == "v5_32_2_serialization_report"
    assert payload["registry_valid"] is True
    assert payload["handler_registered"] is True
    assert payload["handler_callable"] is True
    assert payload["exported_handler_map_contains_step"] is True
    assert payload["registry_adapter_only"] is True
    assert payload["executes_runtime_step"] is False
    assert payload["consumes_child_answers"] is False
    assert payload["completes_child_question_prerequisites"] is False
    assert payload["mutates_workflow"] is False
    assert payload["mutates_node_metadata"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: provider_candidate_visibility_registry_adapter_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_provider_candidate_visibility_registry_adapter_contract_exists()
    test_provider_candidate_visibility_registry_adapter_boundary_summary_states_rules()
    test_visibility_registry_adapter_report_is_valid()
    test_visibility_handler_registers_and_exports_callable_handler()
    test_exported_visibility_handler_runs_without_consumption_or_mutation()
    test_provider_candidate_visibility_registry_adapter_serializes_to_plain_dict()