from __future__ import annotations

from dataclasses import replace

from objective_agent_answer_shaped_artifact import (
    build_answer_shaped_artifact,
)
from objective_agent_provider_answer_packet_builder import (
    build_provider_answer_packet_contract,
    build_provider_derived_child_answer_packet_from_binding,
)
from objective_agent_provider_answer_packet_validation import (
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_STATUS_VALID,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_VERSION,
    validate_provider_child_answer_packet_shape,
    validate_provider_child_answer_packet_shape_report,
)
from objective_agent_provider_answer_ref_binding import (
    build_provider_answer_ref_binding,
)
from objective_agent_provider_candidate_consumption_non_completion_proof import (
    make_provider_candidate_consumption_non_completion_visible_material_fixture,
)


def _make_artifact():
    return build_answer_shaped_artifact(
        artifact_id="v5_34_4_answer_shaped_artifact",
        visible_material=make_provider_candidate_consumption_non_completion_visible_material_fixture(
            visible_material_id="v5_34_4_visible_provider_candidate"
        ),
    )


def _make_contract(**overrides):
    values = {
        "contract_id": "v5_34_4_answer_packet_contract",
        "artifact": _make_artifact(),
        "source_node_id": "parent_node",
        "source_node_label": "Parent Node",
        "target_node_id": "child_node",
        "target_node_label": "Child Node",
        "question_id": "question_004",
        "question_ref": "routed_question_ref_004",
        "question_text": "What should the child answer for V5.34.4?",
        "prerequisite_ref": "prerequisite_ref_004",
    }
    values.update(overrides)

    return build_provider_answer_packet_contract(**values)


def _make_binding(**overrides):
    values = {
        "binding_id": "v5_34_4_question_prerequisite_binding",
        "contract": _make_contract(),
        "metadata": {"tree_id": "v5_34_4_tree"},
    }
    values.update(overrides)

    return build_provider_answer_ref_binding(**values)


def _make_packet(binding=None):
    actual_binding = binding or _make_binding()

    return build_provider_derived_child_answer_packet_from_binding(
        binding=actual_binding,
        answer_packet_id="v5_34_4_child_answer_packet",
        tree_id="v5_34_4_tree",
        created_at="2026-06-07T00:00:00+00:00",
    )


def test_v5_34_4_packet_shape_validation_passes():
    binding = _make_binding()
    packet = _make_packet(binding)

    report = validate_provider_child_answer_packet_shape(
        report_id="v5_34_4_packet_shape_validation",
        packet=packet,
        binding=binding,
    )
    validation = validate_provider_child_answer_packet_shape_report(report)

    assert report.version == (
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_VERSION
    )
    assert report.passed is True
    assert report.status == (
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_STATUS_VALID
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_34_4_packet_shape_validation_confirms_required_refs():
    binding = _make_binding()
    packet = _make_packet(binding)

    report = validate_provider_child_answer_packet_shape(
        report_id="v5_34_4_required_refs_validation",
        packet=packet,
        binding=binding,
    )

    assert report.packet_id == "v5_34_4_child_answer_packet"
    assert report.binding_id == "v5_34_4_question_prerequisite_binding"

    assert report.source_artifact_id == "v5_34_4_answer_shaped_artifact"
    assert report.source_visible_material_id == "v5_34_4_visible_provider_candidate"
    assert report.source_candidate_material_id
    assert report.source_review_id
    assert report.intake_id

    assert report.provider_result_id
    assert report.provider_safety_reason
    assert report.budget_trace_id

    assert report.question_id == "question_004"
    assert report.question_ref == "routed_question_ref_004"
    assert report.prerequisite_ref == "prerequisite_ref_004"


def test_v5_34_4_packet_shape_validation_confirms_packet_body_and_direction():
    binding = _make_binding()
    packet = _make_packet(binding)

    report = validate_provider_child_answer_packet_shape(
        report_id="v5_34_4_body_direction_validation",
        packet=packet,
        binding=binding,
    )

    assert report.answer_text_present is True
    assert report.answer_summary_present is True
    assert report.source_question_direction == "downhill"
    assert report.answer_direction == "uphill"
    assert report.provenance_chain


def test_v5_34_4_packet_shape_validation_blocks_missing_packet():
    binding = _make_binding()

    report = validate_provider_child_answer_packet_shape(
        report_id="v5_34_4_missing_packet_validation",
        packet=None,
        binding=binding,
    )
    validation = validate_provider_child_answer_packet_shape_report(report)

    assert report.passed is False
    assert report.status == (
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_SHAPE_VALIDATION_STATUS_BLOCKED
    )
    assert validation.is_valid is False
    assert "provider_child_answer_packet:missing_provider_derived_child_answer_packet" in (
        report.blocking_flags
    )


def test_v5_34_4_packet_shape_validation_blocks_missing_question_ref():
    binding = replace(
        _make_binding(),
        question_ref="",
    )
    packet = _make_packet(binding)

    report = validate_provider_child_answer_packet_shape(
        report_id="v5_34_4_missing_question_ref_validation",
        packet=packet,
        binding=binding,
    )

    assert report.passed is False
    assert any("question_ref" in flag for flag in report.blocking_flags)


def test_v5_34_4_packet_shape_validation_blocks_packet_binding_mismatch():
    binding = _make_binding()
    packet = replace(
        _make_packet(binding),
        question_id="wrong_question",
    )

    report = validate_provider_child_answer_packet_shape(
        report_id="v5_34_4_packet_mismatch_validation",
        packet=packet,
        binding=binding,
    )

    assert report.passed is False
    assert "packet_binding_mismatch_question_id" in report.blocking_flags


def test_v5_34_4_packet_shape_validation_does_not_consume_or_complete():
    binding = _make_binding()
    packet = _make_packet(binding)

    report = validate_provider_child_answer_packet_shape(
        report_id="v5_34_4_boundary_validation",
        packet=packet,
        binding=binding,
    )

    assert report.validates_packet_shape_only is True
    assert report.requires_question_ref is True
    assert report.requires_prerequisite_ref is True
    assert report.packet_consumption_is_later_step is True
    assert report.prerequisite_completion_is_later_step is True
    assert report.readiness_rollup_is_later_step is True

    assert report.creates_child_answer_packet is False
    assert report.consumes_child_answers is False
    assert report.completes_child_question_prerequisites is False
    assert report.rolls_prerequisite_readiness is False
    assert report.builds_uphill_answers is False
    assert report.consumes_uphill_answers is False
    assert report.marks_workflow_ready is False

    assert report.mutates_trusted_state is False
    assert report.mutates_agent_registry is False
    assert report.mutates_workflow is False
    assert report.mutates_node_metadata is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.calls_live_provider is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False


def run_all_tests():
    tests = [
        test_v5_34_4_packet_shape_validation_passes,
        test_v5_34_4_packet_shape_validation_confirms_required_refs,
        test_v5_34_4_packet_shape_validation_confirms_packet_body_and_direction,
        test_v5_34_4_packet_shape_validation_blocks_missing_packet,
        test_v5_34_4_packet_shape_validation_blocks_missing_question_ref,
        test_v5_34_4_packet_shape_validation_blocks_packet_binding_mismatch,
        test_v5_34_4_packet_shape_validation_does_not_consume_or_complete,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.34.4 packet shape validation")


if __name__ == "__main__":
    run_all_tests()