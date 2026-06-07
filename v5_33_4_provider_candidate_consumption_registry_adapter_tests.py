from __future__ import annotations

from objective_agent_answer_shaped_artifact import (
    OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED,
)
from objective_agent_provider_candidate_consumption import (
    DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_HANDLER_ID,
)
from objective_agent_provider_candidate_consumption_registry_adapter import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_REGISTRY_ADAPTER_STATUS_READY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_REGISTRY_ADAPTER_VERSION,
    build_provider_candidate_consumption_registry_adapter_report,
    make_provider_candidate_consumption_handler_registry,
    validate_provider_candidate_consumption_registry_adapter_report,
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
from objective_agent_runtime_handler_registry import (
    OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_READY,
    export_executor_step_handler_map,
    get_runtime_step_handler,
    validate_runtime_handler_registry,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
)


class RuntimeStepFixture:
    step_id = "v5_33_4_runtime_step"
    step_type = OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION


def _make_visible_material() -> ObjectiveAgentProviderCandidateRuntimeVisibleMaterial:
    return ObjectiveAgentProviderCandidateRuntimeVisibleMaterial(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_VERSION,
        visible=True,
        visible_material_id="v5_33_4_visible_provider_candidate",
        visible_material_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_KIND,
        status=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE,
        intake_id="v5_33_4_runtime_intake_packet",
        intake_version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION,
        runtime_target=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
        intended_runtime_handler="v5_33_provider_candidate_consumption_handler",
        candidate_material_id="v5_33_4_candidate_material",
        review_id="v5_33_4_review_gate",
        review_decision="accept_for_runtime_consideration",
        probe_report_id="v5_33_4_probe_report",
        provider_mode="deterministic",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        provider_result_id="v5_33_4_provider_result",
        provider_result_status="provider_result_success",
        provider_safety_reason="none",
        budget_trace_id="v5_33_4_budget_trace",
        provider_text_preview=(
            "Provider-derived visible material registered through the V5.33.4 "
            "consumption adapter."
        ),
        structured_payload_keys=["answer", "summary"],
        prompt_token_estimate=123,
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


def test_v5_33_4_registry_adapter_registers_consumption_handler():
    holder = {
        DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY: _make_visible_material(),
    }

    registry = make_provider_candidate_consumption_handler_registry(holder=holder)
    blockers = validate_runtime_handler_registry(registry)

    assert blockers == []
    assert registry.status == OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_STATUS_READY
    assert OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION in (
        registry.registrations_by_step_type
    )

    registration = registry.registrations_by_step_type[
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION
    ]

    assert registration.handler_id == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_HANDLER_ID
    assert callable(registration.handler)
    assert registration.expected_result_ref == (
        DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY
    )
    assert registration.may_mutate_agent_registry is False
    assert registration.may_mutate_workflow is False
    assert registration.may_mutate_node_metadata is False
    assert registration.may_create_runtime_tasks is False
    assert registration.may_mutate_runtime_topology is False
    assert registration.may_mutate_objective_tree_structure is False
    assert registration.may_call_live_provider is False
    assert registration.may_route_or_control_judgment is False
    assert registration.may_enable_organic_growth is False


def test_v5_33_4_registry_adapter_exports_executor_handler_map():
    holder = {
        DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY: _make_visible_material(),
    }

    registry = make_provider_candidate_consumption_handler_registry(holder=holder)

    lookup_handler = get_runtime_step_handler(
        registry=registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    )
    handler_map = export_executor_step_handler_map(registry=registry)

    assert callable(lookup_handler)
    assert OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION in handler_map
    assert callable(handler_map[OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION])


def test_v5_33_4_exported_handler_builds_artifact_when_called():
    holder = {
        DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY: _make_visible_material(),
    }

    registry = make_provider_candidate_consumption_handler_registry(holder=holder)
    handler_map = export_executor_step_handler_map(registry=registry)

    handler = handler_map[OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION]
    result = handler(RuntimeStepFixture())

    assert result.succeeded is True
    assert result.handler_id == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_HANDLER_ID
    assert DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY in holder

    artifact = holder[DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY]

    assert artifact.status == OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED
    assert artifact.source_visible_material_id == "v5_33_4_visible_provider_candidate"
    assert artifact.creates_child_answer_packet is False
    assert artifact.consumes_child_answers is False
    assert artifact.completes_child_question_prerequisites is False
    assert artifact.rolls_prerequisite_readiness is False
    assert artifact.marks_workflow_ready is False


def test_v5_33_4_registry_adapter_report_validates_ready_state():
    report = build_provider_candidate_consumption_registry_adapter_report(
        holder={
            DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY: (
                _make_visible_material()
            ),
        }
    )

    validation = validate_provider_candidate_consumption_registry_adapter_report(
        report
    )

    assert report.version == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_REGISTRY_ADAPTER_VERSION
    assert report.built is True
    assert report.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_REGISTRY_ADAPTER_STATUS_READY
    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert report.registry_valid is True
    assert report.handler_registered is True
    assert report.handler_callable is True
    assert report.lookup_handler_callable is True
    assert report.exported_handler_map_contains_step is True
    assert report.exported_handler_callable is True
    assert report.expected_result_ref == (
        DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY
    )


def test_v5_33_4_registry_adapter_report_preserves_non_execution_boundary():
    report = build_provider_candidate_consumption_registry_adapter_report(
        holder={
            DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY: (
                _make_visible_material()
            ),
        }
    )

    assert report.registers_consumption_handler is True
    assert report.exports_executor_handler_map is True
    assert report.uses_existing_runtime_handler_registry is True
    assert report.requires_explicit_handler is True
    assert report.registry_adapter_only is True

    assert report.executes_runtime_step is False
    assert report.runs_runtime_loop is False
    assert report.creates_child_answer_packet is False
    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False
    assert report.rolls_prerequisite_readiness is False
    assert report.builds_uphill_answers is False
    assert report.consumes_uphill_answers is False
    assert report.marks_workflow_ready is False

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


def run_all_tests():
    tests = [
        test_v5_33_4_registry_adapter_registers_consumption_handler,
        test_v5_33_4_registry_adapter_exports_executor_handler_map,
        test_v5_33_4_exported_handler_builds_artifact_when_called,
        test_v5_33_4_registry_adapter_report_validates_ready_state,
        test_v5_33_4_registry_adapter_report_preserves_non_execution_boundary,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.33.4 provider candidate consumption registry adapter")


if __name__ == "__main__":
    run_all_tests()