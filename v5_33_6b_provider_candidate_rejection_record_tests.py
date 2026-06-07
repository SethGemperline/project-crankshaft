from __future__ import annotations

from dataclasses import replace

from objective_agent_answer_shaped_artifact import (
    build_answer_shaped_artifact,
)
from objective_agent_provider_candidate_rejection import (
    DEFAULT_PROVIDER_CANDIDATE_REJECTION_RECORD_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_FAILURE_CLASS_MALFORMED_SHAPE,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_FAILURE_CLASS_UNSAFE_SOURCE,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_HANDLER_ID,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_STATUS_REJECTED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_VERSION,
    build_provider_candidate_rejection_record,
    make_provider_candidate_rejection_record_handler,
    validate_provider_candidate_rejection_record,
)
from objective_agent_provider_candidate_consumption import (
    DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY,
)
from objective_agent_provider_candidate_consumption_non_completion_proof import (
    make_provider_candidate_consumption_non_completion_visible_material_fixture,
)


class RuntimeStepFixture:
    step_id = "v5_33_6b_rejection_step"
    step_type = "answer_child_question"


def _make_malformed_artifact():
    visible = replace(
        make_provider_candidate_consumption_non_completion_visible_material_fixture(),
        provider_text_preview="",
    )

    return build_answer_shaped_artifact(
        artifact_id="v5_33_6b_malformed_artifact",
        visible_material=visible,
    )


def _make_unsafe_artifact():
    visible = replace(
        make_provider_candidate_consumption_non_completion_visible_material_fixture(),
        accepted_as_trusted_state=True,
        consumes_child_answers=True,
        completes_child_question_prerequisites=True,
        rolls_prerequisite_readiness=True,
        marks_workflow_ready=True,
    )

    return build_answer_shaped_artifact(
        artifact_id="v5_33_6b_unsafe_artifact",
        visible_material=visible,
    )


def test_v5_33_6b_rejection_record_builds_from_malformed_artifact():
    artifact = _make_malformed_artifact()

    rejection = build_provider_candidate_rejection_record(
        rejection_id="v5_33_6b_malformed_rejection",
        artifact=artifact,
    )
    validation = validate_provider_candidate_rejection_record(rejection)

    assert rejection.version == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_VERSION
    assert rejection.built is True
    assert rejection.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_STATUS_REJECTED
    assert rejection.failure_class == (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_FAILURE_CLASS_MALFORMED_SHAPE
    )
    assert rejection.source_artifact_id == artifact.artifact_id
    assert rejection.source_visible_material_id == artifact.source_visible_material_id
    assert rejection.source_candidate_material_id == artifact.source_candidate_material_id
    assert rejection.rejection_reason
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_33_6b_rejection_record_builds_from_unsafe_artifact():
    artifact = _make_unsafe_artifact()

    rejection = build_provider_candidate_rejection_record(
        rejection_id="v5_33_6b_unsafe_rejection",
        artifact=artifact,
    )

    assert rejection.built is True
    assert rejection.failure_class == (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_FAILURE_CLASS_UNSAFE_SOURCE
    )
    assert any(
        "may_not_be_trusted_state" in flag
        for flag in rejection.artifact_blocking_flags
    )


def test_v5_33_6b_rejection_record_handler_stores_record_in_holder():
    artifact = _make_malformed_artifact()

    holder = {
        DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY: artifact,
    }

    handler = make_provider_candidate_rejection_record_handler(holder=holder)
    result = handler(RuntimeStepFixture())

    assert result.succeeded is True
    assert result.handler_id == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_HANDLER_ID
    assert DEFAULT_PROVIDER_CANDIDATE_REJECTION_RECORD_HOLDER_KEY in holder

    rejection = holder[DEFAULT_PROVIDER_CANDIDATE_REJECTION_RECORD_HOLDER_KEY]

    assert rejection.built is True
    assert rejection.source_artifact_id == artifact.artifact_id
    assert result.metadata["normalization_failure_recorded"] is True
    assert result.metadata["failed_normalization_not_silent"] is True
    assert result.metadata["readiness_visible_blocked_state"] is True


def test_v5_33_6b_rejection_record_handler_records_missing_artifact():
    holder = {}

    handler = make_provider_candidate_rejection_record_handler(holder=holder)
    result = handler(RuntimeStepFixture())

    assert result.succeeded is False
    assert DEFAULT_PROVIDER_CANDIDATE_REJECTION_RECORD_HOLDER_KEY in holder

    rejection = holder[DEFAULT_PROVIDER_CANDIDATE_REJECTION_RECORD_HOLDER_KEY]

    assert rejection.built is True
    assert rejection.failure_class == "missing_answer_shaped_artifact"
    assert rejection.status == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_STATUS_REJECTED
    assert "missing_answer_shaped_artifact" in rejection.artifact_blocking_flags
    assert "built_rejection_record_missing_source_artifact_id" in result.blocking_flags

    assert rejection.normalization_failure_recorded is True
    assert rejection.failed_normalization_not_silent is True
    assert rejection.readiness_visible_blocked_state is True


def test_v5_33_6b_rejection_record_preserves_non_completion_boundaries():
    rejection = build_provider_candidate_rejection_record(
        rejection_id="v5_33_6b_boundary_rejection",
        artifact=_make_malformed_artifact(),
    )

    assert rejection.readiness_visible_blocked_state is True
    assert rejection.normalization_failure_recorded is True
    assert rejection.failed_normalization_not_silent is True
    assert rejection.source_candidate_ref_preserved is True

    assert rejection.creates_answer_shaped_artifact is False
    assert rejection.creates_child_answer_packet is False
    assert rejection.consumes_child_answers is False
    assert rejection.completes_child_question_prerequisites is False
    assert rejection.rolls_prerequisite_readiness is False
    assert rejection.builds_uphill_answers is False
    assert rejection.consumes_uphill_answers is False
    assert rejection.marks_workflow_ready is False

    assert rejection.accepts_provider_output_as_trusted_state is False
    assert rejection.mutates_trusted_state is False
    assert rejection.mutates_agent_registry is False
    assert rejection.mutates_workflow is False
    assert rejection.mutates_node_metadata is False
    assert rejection.creates_runtime_tasks is False
    assert rejection.mutates_runtime_topology is False
    assert rejection.mutates_objective_tree_structure is False
    assert rejection.recursive_execution_started is False
    assert rejection.calls_live_provider is False
    assert rejection.routes_or_controls_judgment is False
    assert rejection.organic_growth_enabled is False


def run_all_tests():
    tests = [
        test_v5_33_6b_rejection_record_builds_from_malformed_artifact,
        test_v5_33_6b_rejection_record_builds_from_unsafe_artifact,
        test_v5_33_6b_rejection_record_handler_stores_record_in_holder,
        test_v5_33_6b_rejection_record_handler_records_missing_artifact,
        test_v5_33_6b_rejection_record_preserves_non_completion_boundaries,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.33.6b provider candidate rejection record")


if __name__ == "__main__":
    run_all_tests()