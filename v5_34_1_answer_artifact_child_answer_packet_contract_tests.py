from __future__ import annotations

from dataclasses import replace

from objective_agent_answer_shaped_artifact import (
    build_answer_shaped_artifact,
)
from objective_agent_provider_answer_packet_builder import (
    OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_STATUS_READY,
    OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_VERSION,
    build_provider_answer_packet_contract,
    validate_provider_answer_packet_contract,
)
from objective_agent_provider_candidate_consumption_non_completion_proof import (
    make_provider_candidate_consumption_non_completion_visible_material_fixture,
)


def _make_artifact():
    return build_answer_shaped_artifact(
        artifact_id="v5_34_1_answer_shaped_artifact",
        visible_material=make_provider_candidate_consumption_non_completion_visible_material_fixture(
            visible_material_id="v5_34_1_visible_provider_candidate"
        ),
    )


def _make_contract(**overrides):
    values = {
        "contract_id": "v5_34_1_answer_packet_contract",
        "artifact": _make_artifact(),
        "source_node_id": "parent_node",
        "source_node_label": "Parent Node",
        "target_node_id": "child_node",
        "target_node_label": "Child Node",
        "question_id": "question_001",
        "question_ref": "routed_question_ref_001",
        "question_text": "What should the child answer?",
        "prerequisite_ref": "prerequisite_ref_001",
    }
    values.update(overrides)

    return build_provider_answer_packet_contract(**values)


def test_v5_34_1_answer_packet_contract_builds_from_normalized_artifact():
    contract = _make_contract()
    validation = validate_provider_answer_packet_contract(contract)

    assert contract.version == OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_VERSION
    assert contract.built is True
    assert contract.status == OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_STATUS_READY
    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert contract.source_artifact_id == "v5_34_1_answer_shaped_artifact"
    assert contract.source_visible_material_id == "v5_34_1_visible_provider_candidate"
    assert contract.source_candidate_material_id
    assert contract.source_review_id
    assert contract.intake_id
    assert contract.provider_result_id
    assert contract.budget_trace_id


def test_v5_34_1_answer_packet_contract_binds_question_and_prerequisite_refs():
    contract = _make_contract()

    assert contract.source_node_id == "parent_node"
    assert contract.target_node_id == "child_node"
    assert contract.question_id == "question_001"
    assert contract.question_ref == "routed_question_ref_001"
    assert contract.question_text == "What should the child answer?"
    assert contract.prerequisite_ref == "prerequisite_ref_001"
    assert contract.answer_direction == "uphill"
    assert contract.source_question_direction == "downhill"


def test_v5_34_1_answer_packet_contract_carries_answer_text_without_packetizing():
    contract = _make_contract()

    assert contract.answer_text
    assert contract.answer_summary
    assert contract.packet_builder_required_later is True
    assert contract.packet_creation_is_later_step is True
    assert contract.creates_child_answer_packet is False


def test_v5_34_1_answer_packet_contract_blocks_missing_question_ref():
    contract = _make_contract(question_ref="")
    validation = validate_provider_answer_packet_contract(contract)

    assert contract.built is False
    assert contract.status == OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_STATUS_BLOCKED
    assert validation.is_valid is False
    assert "missing_question_ref" in contract.blocking_flags


def test_v5_34_1_answer_packet_contract_blocks_missing_prerequisite_ref():
    contract = _make_contract(prerequisite_ref="")
    validation = validate_provider_answer_packet_contract(contract)

    assert contract.built is False
    assert contract.status == OBJECTIVE_AGENT_PROVIDER_ANSWER_PACKET_CONTRACT_STATUS_BLOCKED
    assert validation.is_valid is False
    assert "missing_prerequisite_ref" in contract.blocking_flags


def test_v5_34_1_answer_packet_contract_blocks_blocked_artifact():
    blocked_artifact = build_answer_shaped_artifact(
        artifact_id="v5_34_1_blocked_artifact",
        visible_material=replace(
            make_provider_candidate_consumption_non_completion_visible_material_fixture(),
            provider_text_preview="",
        ),
    )

    contract = _make_contract(artifact=blocked_artifact)
    validation = validate_provider_answer_packet_contract(contract)

    assert contract.built is False
    assert validation.is_valid is False
    assert "provider_answer_packet_contract_requires_normalized_artifact" in (
        contract.blocking_flags
    )


def test_v5_34_1_answer_packet_contract_preserves_packet_only_boundary():
    contract = _make_contract()

    assert contract.defines_artifact_to_child_answer_packet_contract is True
    assert contract.requires_normalized_answer_shaped_artifact is True
    assert contract.requires_question_ref_binding is True
    assert contract.requires_prerequisite_ref_binding is True
    assert contract.requires_source_and_target_node_binding is True

    assert contract.creates_child_answer_packet is False
    assert contract.consumes_child_answers is False
    assert contract.completes_child_question_prerequisites is False
    assert contract.rolls_prerequisite_readiness is False
    assert contract.builds_uphill_answers is False
    assert contract.consumes_uphill_answers is False
    assert contract.marks_workflow_ready is False

    assert contract.mutates_trusted_state is False
    assert contract.mutates_agent_registry is False
    assert contract.mutates_workflow is False
    assert contract.mutates_node_metadata is False
    assert contract.creates_runtime_tasks is False
    assert contract.mutates_runtime_topology is False
    assert contract.mutates_objective_tree_structure is False
    assert contract.calls_live_provider is False
    assert contract.routes_or_controls_judgment is False
    assert contract.organic_growth_enabled is False


def run_all_tests():
    tests = [
        test_v5_34_1_answer_packet_contract_builds_from_normalized_artifact,
        test_v5_34_1_answer_packet_contract_binds_question_and_prerequisite_refs,
        test_v5_34_1_answer_packet_contract_carries_answer_text_without_packetizing,
        test_v5_34_1_answer_packet_contract_blocks_missing_question_ref,
        test_v5_34_1_answer_packet_contract_blocks_missing_prerequisite_ref,
        test_v5_34_1_answer_packet_contract_blocks_blocked_artifact,
        test_v5_34_1_answer_packet_contract_preserves_packet_only_boundary,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.34.1 answer artifact child-answer packet contract")


if __name__ == "__main__":
    run_all_tests()