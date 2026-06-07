from __future__ import annotations

from dataclasses import replace

from objective_agent_answer_shaped_artifact import (
    build_answer_shaped_artifact,
)
from objective_agent_provider_answer_consumption_contract import (
    build_provider_child_answer_consumption_contract,
)
from objective_agent_provider_answer_packet_builder import (
    build_provider_answer_packet_contract,
    build_provider_derived_child_answer_packet_from_binding,
)
from objective_agent_provider_answer_ref_binding import (
    build_provider_answer_ref_binding,
)
from objective_agent_provider_candidate_consumption_non_completion_proof import (
    make_provider_candidate_consumption_non_completion_visible_material_fixture,
)
from objective_agent_provider_prerequisite_completion_binding import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_STATUS_BOUND,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_VERSION,
    build_provider_prerequisite_completion_binding,
    validate_provider_prerequisite_completion_binding,
)


def _make_artifact():
    return build_answer_shaped_artifact(
        artifact_id="v5_35_2_answer_shaped_artifact",
        visible_material=make_provider_candidate_consumption_non_completion_visible_material_fixture(
            visible_material_id="v5_35_2_visible_provider_candidate"
        ),
    )


def _make_packet_contract(**overrides):
    values = {
        "contract_id": "v5_35_2_answer_packet_contract",
        "artifact": _make_artifact(),
        "source_node_id": "parent_node",
        "source_node_label": "Parent Node",
        "target_node_id": "child_node",
        "target_node_label": "Child Node",
        "question_id": "question_035_002",
        "question_ref": "routed_question_ref_035_002",
        "question_text": "What should the child answer for V5.35.2?",
        "prerequisite_ref": "prerequisite_ref_035_002",
    }
    values.update(overrides)

    return build_provider_answer_packet_contract(**values)


def _make_answer_binding(**overrides):
    values = {
        "binding_id": "v5_35_2_question_prerequisite_binding",
        "contract": _make_packet_contract(),
        "metadata": {"tree_id": "v5_35_2_tree"},
    }
    values.update(overrides)

    return build_provider_answer_ref_binding(**values)


def _make_packet(binding=None):
    actual_binding = binding or _make_answer_binding()

    return build_provider_derived_child_answer_packet_from_binding(
        binding=actual_binding,
        answer_packet_id="v5_35_2_child_answer_packet",
        tree_id="v5_35_2_tree",
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_consumption_contract(**overrides):
    answer_binding = overrides.pop("answer_binding", _make_answer_binding())
    packet = overrides.pop("packet", _make_packet(answer_binding))

    values = {
        "contract_id": "v5_35_2_child_answer_consumption_contract",
        "packet": packet,
        "binding": answer_binding,
    }
    values.update(overrides)

    return build_provider_child_answer_consumption_contract(**values)


def _make_binding(**overrides):
    values = {
        "binding_id": "v5_35_2_specific_prerequisite_completion_binding",
        "consumption_contract": _make_consumption_contract(),
    }
    values.update(overrides)

    return build_provider_prerequisite_completion_binding(**values)


def test_v5_35_2_prerequisite_completion_binding_builds_from_consumption_contract():
    binding = _make_binding()
    validation = validate_provider_prerequisite_completion_binding(binding)

    assert binding.version == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_VERSION
    )
    assert binding.built is True
    assert binding.status == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_STATUS_BOUND
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert binding.source_consumption_contract_id == (
        "v5_35_2_child_answer_consumption_contract"
    )
    assert binding.packet_id == "v5_35_2_child_answer_packet"
    assert binding.tree_id == "v5_35_2_tree"


def test_v5_35_2_binding_preserves_exact_question_and_prerequisite_refs():
    binding = _make_binding()

    assert binding.question_id == "question_035_002"
    assert binding.question_ref == "routed_question_ref_035_002"
    assert binding.question_text == "What should the child answer for V5.35.2?"
    assert binding.prerequisite_ref == "prerequisite_ref_035_002"
    assert binding.prerequisite_completion_target_ref == "prerequisite_ref_035_002"


def test_v5_35_2_binding_preserves_parent_child_packet_and_provider_refs():
    binding = _make_binding()

    assert binding.parent_node_id == "parent_node"
    assert binding.parent_node_label == "Parent Node"
    assert binding.child_node_id == "child_node"
    assert binding.child_node_label == "Child Node"

    assert binding.source_artifact_id == "v5_35_2_answer_shaped_artifact"
    assert binding.source_visible_material_id == "v5_35_2_visible_provider_candidate"
    assert binding.source_candidate_material_id
    assert binding.source_review_id
    assert binding.intake_id
    assert binding.provider_result_id
    assert binding.provider_safety_reason
    assert binding.budget_trace_id
    assert binding.provenance_chain


def test_v5_35_2_binding_blocks_wrong_completion_target_ref():
    binding = _make_binding(
        prerequisite_completion_target_ref="wrong_prerequisite_ref"
    )
    validation = validate_provider_prerequisite_completion_binding(binding)

    assert binding.built is False
    assert binding.status == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_STATUS_BLOCKED
    )
    assert validation.is_valid is False
    assert (
        "prerequisite_completion_target_ref_must_match_bound_prerequisite_ref"
        in binding.blocking_flags
    )


def test_v5_35_2_binding_blocks_missing_consumption_contract():
    binding = build_provider_prerequisite_completion_binding(
        binding_id="v5_35_2_missing_contract_binding",
        consumption_contract=None,
    )
    validation = validate_provider_prerequisite_completion_binding(binding)

    assert binding.built is False
    assert binding.status == (
        OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_STATUS_BLOCKED
    )
    assert validation.is_valid is False
    assert "missing_provider_child_answer_consumption_contract" in (
        binding.blocking_flags
    )


def test_v5_35_2_binding_blocks_contract_missing_prerequisite_ref():
    contract = replace(
        _make_consumption_contract(),
        prerequisite_ref="",
    )

    binding = build_provider_prerequisite_completion_binding(
        binding_id="v5_35_2_contract_missing_prerequisite_binding",
        consumption_contract=contract,
    )

    assert binding.built is False
    assert any("prerequisite_ref" in flag for flag in binding.blocking_flags)


def test_v5_35_2_binding_blocks_source_contract_that_already_completes():
    contract = replace(
        _make_consumption_contract(),
        completes_child_question_prerequisites=True,
    )

    binding = build_provider_prerequisite_completion_binding(
        binding_id="v5_35_2_already_complete_contract_binding",
        consumption_contract=contract,
    )

    assert binding.built is False
    assert (
        "provider_child_answer_consumption_contract:child_answer_consumption_contract_may_not_completes_child_question_prerequisites"
        in binding.blocking_flags
    )
    assert (
        "source_consumption_contract_may_not_already_complete_prerequisites"
        in binding.blocking_flags
    )


def test_v5_35_2_binding_declares_later_handlers_required():
    binding = _make_binding()

    assert binding.prerequisite_completion_binding_only is True
    assert binding.binds_specific_prerequisite_ref is True
    assert binding.binds_specific_question_ref is True
    assert binding.binds_specific_packet_id is True
    assert binding.binds_specific_parent_child_pair is True

    assert binding.completion_target_must_match_bound_prerequisite_ref is True
    assert binding.later_completion_handler_required is True
    assert binding.later_consumption_handler_required is True
    assert binding.later_stale_packet_detection_required is True
    assert binding.later_duplicate_consumption_guard_required is True
    assert binding.readiness_rollup_requires_later_handler is True
    assert binding.workflow_ready_marking_requires_later_handler is True


def test_v5_35_2_binding_preserves_no_completion_or_readiness_boundary():
    binding = _make_binding()

    assert binding.consumes_child_answers is False
    assert binding.completes_child_question_prerequisites is False
    assert binding.rolls_prerequisite_readiness is False
    assert binding.builds_uphill_answers is False
    assert binding.consumes_uphill_answers is False
    assert binding.marks_workflow_ready is False

    assert binding.accepts_provider_output_as_trusted_state is False
    assert binding.mutates_trusted_state is False
    assert binding.mutates_agent_registry is False
    assert binding.mutates_workflow is False
    assert binding.mutates_node_metadata is False
    assert binding.creates_runtime_tasks is False
    assert binding.mutates_runtime_topology is False
    assert binding.mutates_objective_tree_structure is False
    assert binding.recursive_execution_started is False
    assert binding.calls_live_provider is False
    assert binding.routes_or_controls_judgment is False
    assert binding.organic_growth_enabled is False


def run_all_tests():
    tests = [
        test_v5_35_2_prerequisite_completion_binding_builds_from_consumption_contract,
        test_v5_35_2_binding_preserves_exact_question_and_prerequisite_refs,
        test_v5_35_2_binding_preserves_parent_child_packet_and_provider_refs,
        test_v5_35_2_binding_blocks_wrong_completion_target_ref,
        test_v5_35_2_binding_blocks_missing_consumption_contract,
        test_v5_35_2_binding_blocks_contract_missing_prerequisite_ref,
        test_v5_35_2_binding_blocks_source_contract_that_already_completes,
        test_v5_35_2_binding_declares_later_handlers_required,
        test_v5_35_2_binding_preserves_no_completion_or_readiness_boundary,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.35.2 specific prerequisite completion binding")


if __name__ == "__main__":
    run_all_tests()