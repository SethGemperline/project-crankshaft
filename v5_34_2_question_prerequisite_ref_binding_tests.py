from __future__ import annotations

from dataclasses import replace

from objective_agent_answer_shaped_artifact import (
    build_answer_shaped_artifact,
)
from objective_agent_provider_answer_packet_builder import (
    build_provider_answer_packet_contract,
)
from objective_agent_provider_answer_ref_binding import (
    OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_STATUS_BOUND,
    OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_VERSION,
    build_provider_answer_ref_binding,
    validate_provider_answer_ref_binding,
)
from objective_agent_provider_candidate_consumption_non_completion_proof import (
    make_provider_candidate_consumption_non_completion_visible_material_fixture,
)


def _make_artifact():
    return build_answer_shaped_artifact(
        artifact_id="v5_34_2_answer_shaped_artifact",
        visible_material=make_provider_candidate_consumption_non_completion_visible_material_fixture(
            visible_material_id="v5_34_2_visible_provider_candidate"
        ),
    )


def _make_contract(**overrides):
    values = {
        "contract_id": "v5_34_2_answer_packet_contract",
        "artifact": _make_artifact(),
        "source_node_id": "parent_node",
        "source_node_label": "Parent Node",
        "target_node_id": "child_node",
        "target_node_label": "Child Node",
        "question_id": "question_002",
        "question_ref": "routed_question_ref_002",
        "question_text": "What should the child answer for V5.34.2?",
        "prerequisite_ref": "prerequisite_ref_002",
    }
    values.update(overrides)

    return build_provider_answer_packet_contract(**values)


def _make_binding(**overrides):
    values = {
        "binding_id": "v5_34_2_question_prerequisite_binding",
        "contract": _make_contract(),
    }
    values.update(overrides)

    return build_provider_answer_ref_binding(**values)


def test_v5_34_2_binding_builds_from_ready_contract():
    binding = _make_binding()
    validation = validate_provider_answer_ref_binding(binding)

    assert binding.version == OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_VERSION
    assert binding.built is True
    assert binding.status == OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_STATUS_BOUND
    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert binding.source_contract_id == "v5_34_2_answer_packet_contract"
    assert binding.source_artifact_id == "v5_34_2_answer_shaped_artifact"
    assert binding.source_visible_material_id == "v5_34_2_visible_provider_candidate"


def test_v5_34_2_binding_preserves_question_and_prerequisite_refs():
    binding = _make_binding()

    assert binding.source_node_id == "parent_node"
    assert binding.source_node_label == "Parent Node"
    assert binding.target_node_id == "child_node"
    assert binding.target_node_label == "Child Node"

    assert binding.question_id == "question_002"
    assert binding.question_ref == "routed_question_ref_002"
    assert binding.question_text == "What should the child answer for V5.34.2?"
    assert binding.prerequisite_ref == "prerequisite_ref_002"


def test_v5_34_2_binding_preserves_answer_and_provider_refs():
    binding = _make_binding()

    assert binding.answer_text
    assert binding.answer_summary
    assert binding.answer_direction == "uphill"
    assert binding.source_question_direction == "downhill"

    assert binding.source_candidate_material_id
    assert binding.source_review_id
    assert binding.intake_id
    assert binding.provider_result_id
    assert binding.provider_safety_reason
    assert binding.budget_trace_id
    assert binding.provenance_chain


def test_v5_34_2_binding_blocks_missing_contract():
    binding = build_provider_answer_ref_binding(
        binding_id="v5_34_2_missing_contract_binding",
        contract=None,
    )
    validation = validate_provider_answer_ref_binding(binding)

    assert binding.built is False
    assert binding.status == OBJECTIVE_AGENT_PROVIDER_ANSWER_REF_BINDING_STATUS_BLOCKED
    assert validation.is_valid is False
    assert "missing_provider_answer_packet_contract" in binding.blocking_flags


def test_v5_34_2_binding_blocks_contract_missing_question_ref():
    contract = _make_contract(question_ref="")

    binding = build_provider_answer_ref_binding(
        binding_id="v5_34_2_missing_question_ref_binding",
        contract=contract,
    )

    assert binding.built is False
    assert "provider_answer_packet_contract:missing_question_ref" in binding.blocking_flags


def test_v5_34_2_binding_blocks_contract_missing_prerequisite_ref():
    contract = _make_contract(prerequisite_ref="")

    binding = build_provider_answer_ref_binding(
        binding_id="v5_34_2_missing_prerequisite_ref_binding",
        contract=contract,
    )

    assert binding.built is False
    assert "provider_answer_packet_contract:missing_prerequisite_ref" in binding.blocking_flags


def test_v5_34_2_binding_blocks_contract_that_already_packetizes():
    contract = replace(
        _make_contract(),
        creates_child_answer_packet=True,
    )

    binding = build_provider_answer_ref_binding(
        binding_id="v5_34_2_packetizing_contract_binding",
        contract=contract,
    )

    assert binding.built is False
    assert (
        "provider_answer_packet_contract:answer_packet_contract_may_not_creates_child_answer_packet"
        in binding.blocking_flags
    )
    assert "answer_ref_binding_source_contract_may_not_create_packet" in binding.blocking_flags


def test_v5_34_2_binding_preserves_packet_only_boundary():
    binding = _make_binding()

    assert binding.binding_record_only is True
    assert binding.binds_to_specific_question_ref is True
    assert binding.binds_to_specific_prerequisite_ref is True
    assert binding.binds_to_specific_source_node is True
    assert binding.binds_to_specific_target_node is True

    assert binding.packet_builder_required_later is True
    assert binding.packet_creation_is_later_step is True
    assert binding.packet_consumption_is_later_step is True
    assert binding.prerequisite_completion_is_later_step is True
    assert binding.readiness_rollup_is_later_step is True

    assert binding.creates_child_answer_packet is False
    assert binding.consumes_child_answers is False
    assert binding.completes_child_question_prerequisites is False
    assert binding.rolls_prerequisite_readiness is False
    assert binding.builds_uphill_answers is False
    assert binding.consumes_uphill_answers is False
    assert binding.marks_workflow_ready is False

    assert binding.mutates_trusted_state is False
    assert binding.mutates_agent_registry is False
    assert binding.mutates_workflow is False
    assert binding.mutates_node_metadata is False
    assert binding.creates_runtime_tasks is False
    assert binding.mutates_runtime_topology is False
    assert binding.mutates_objective_tree_structure is False
    assert binding.calls_live_provider is False
    assert binding.routes_or_controls_judgment is False
    assert binding.organic_growth_enabled is False


def run_all_tests():
    tests = [
        test_v5_34_2_binding_builds_from_ready_contract,
        test_v5_34_2_binding_preserves_question_and_prerequisite_refs,
        test_v5_34_2_binding_preserves_answer_and_provider_refs,
        test_v5_34_2_binding_blocks_missing_contract,
        test_v5_34_2_binding_blocks_contract_missing_question_ref,
        test_v5_34_2_binding_blocks_contract_missing_prerequisite_ref,
        test_v5_34_2_binding_blocks_contract_that_already_packetizes,
        test_v5_34_2_binding_preserves_packet_only_boundary,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.34.2 question prerequisite ref binding")


if __name__ == "__main__":
    run_all_tests()