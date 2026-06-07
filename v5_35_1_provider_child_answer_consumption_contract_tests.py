from __future__ import annotations

from dataclasses import replace

from objective_agent_answer_shaped_artifact import (
    build_answer_shaped_artifact,
)
from objective_agent_downhill_answer import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BLOCKED,
)
from objective_agent_provider_answer_consumption_contract import (
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_STATUS_READY,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_VERSION,
    build_provider_child_answer_consumption_contract,
    validate_provider_child_answer_consumption_contract,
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


def _make_artifact():
    return build_answer_shaped_artifact(
        artifact_id="v5_35_1_answer_shaped_artifact",
        visible_material=make_provider_candidate_consumption_non_completion_visible_material_fixture(
            visible_material_id="v5_35_1_visible_provider_candidate"
        ),
    )


def _make_packet_contract(**overrides):
    values = {
        "contract_id": "v5_35_1_answer_packet_contract",
        "artifact": _make_artifact(),
        "source_node_id": "parent_node",
        "source_node_label": "Parent Node",
        "target_node_id": "child_node",
        "target_node_label": "Child Node",
        "question_id": "question_035_001",
        "question_ref": "routed_question_ref_035_001",
        "question_text": "What should the child answer for V5.35.1?",
        "prerequisite_ref": "prerequisite_ref_035_001",
    }
    values.update(overrides)

    return build_provider_answer_packet_contract(**values)


def _make_binding(**overrides):
    values = {
        "binding_id": "v5_35_1_question_prerequisite_binding",
        "contract": _make_packet_contract(),
        "metadata": {"tree_id": "v5_35_1_tree"},
    }
    values.update(overrides)

    return build_provider_answer_ref_binding(**values)


def _make_packet(binding=None):
    actual_binding = binding or _make_binding()

    return build_provider_derived_child_answer_packet_from_binding(
        binding=actual_binding,
        answer_packet_id="v5_35_1_child_answer_packet",
        tree_id="v5_35_1_tree",
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_contract(**overrides):
    binding = overrides.pop("binding", _make_binding())
    packet = overrides.pop("packet", _make_packet(binding))

    values = {
        "contract_id": "v5_35_1_child_answer_consumption_contract",
        "packet": packet,
        "binding": binding,
    }
    values.update(overrides)

    return build_provider_child_answer_consumption_contract(**values)


def test_v5_35_1_consumption_contract_builds_from_packet_and_binding():
    contract = _make_contract()
    validation = validate_provider_child_answer_consumption_contract(contract)

    assert contract.version == (
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_VERSION
    )
    assert contract.built is True
    assert contract.status == (
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_STATUS_READY
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert contract.packet_id == "v5_35_1_child_answer_packet"
    assert contract.source_binding_id == "v5_35_1_question_prerequisite_binding"
    assert contract.tree_id == "v5_35_1_tree"


def test_v5_35_1_consumption_contract_preserves_parent_child_question_prereq_refs():
    contract = _make_contract()

    assert contract.parent_node_id == "parent_node"
    assert contract.parent_node_label == "Parent Node"
    assert contract.child_node_id == "child_node"
    assert contract.child_node_label == "Child Node"

    assert contract.question_id == "question_035_001"
    assert contract.question_ref == "routed_question_ref_035_001"
    assert contract.question_text == "What should the child answer for V5.35.1?"
    assert contract.prerequisite_ref == "prerequisite_ref_035_001"


def test_v5_35_1_consumption_contract_preserves_provider_provenance_refs():
    contract = _make_contract()

    assert contract.source_artifact_id == "v5_35_1_answer_shaped_artifact"
    assert contract.source_visible_material_id == "v5_35_1_visible_provider_candidate"
    assert contract.source_candidate_material_id
    assert contract.source_review_id
    assert contract.intake_id

    assert contract.provider_result_id
    assert contract.provider_safety_reason
    assert contract.budget_trace_id
    assert contract.provenance_chain


def test_v5_35_1_consumption_contract_allows_later_consumption_without_consuming_now():
    contract = _make_contract()

    assert contract.defines_provider_child_answer_consumption_contract is True
    assert contract.requires_built_child_answer_packet is True
    assert contract.requires_bound_question_prerequisite_ref is True
    assert contract.requires_parent_child_node_binding is True
    assert contract.requires_existing_parent_consumption_path is True
    assert contract.allows_later_parent_consumption is True

    assert contract.consumes_child_answers is False
    assert contract.completes_child_question_prerequisites is False
    assert contract.rolls_prerequisite_readiness is False
    assert contract.marks_workflow_ready is False


def test_v5_35_1_consumption_contract_requires_stale_and_duplicate_guards_later():
    contract = _make_contract()

    assert contract.stale_packet_detection_required_before_consumption is True
    assert contract.duplicate_consumption_guard_required_before_consumption is True
    assert contract.prerequisite_completion_requires_later_handler is True
    assert contract.readiness_rollup_requires_later_handler is True
    assert contract.provider_output_trust_upgrade_requires_explicit_consumption is True


def test_v5_35_1_consumption_contract_blocks_missing_packet():
    binding = _make_binding()

    contract = build_provider_child_answer_consumption_contract(
        contract_id="v5_35_1_missing_packet_contract",
        packet=None,
        binding=binding,
    )
    validation = validate_provider_child_answer_consumption_contract(contract)

    assert contract.built is False
    assert contract.status == (
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_STATUS_BLOCKED
    )
    assert validation.is_valid is False
    assert "missing_provider_child_answer_packet" in contract.blocking_flags


def test_v5_35_1_consumption_contract_blocks_missing_binding():
    packet = _make_packet(_make_binding())

    contract = build_provider_child_answer_consumption_contract(
        contract_id="v5_35_1_missing_binding_contract",
        packet=packet,
        binding=None,
    )
    validation = validate_provider_child_answer_consumption_contract(contract)

    assert contract.built is False
    assert contract.status == (
        OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_CONTRACT_STATUS_BLOCKED
    )
    assert validation.is_valid is False
    assert "missing_provider_answer_ref_binding" in contract.blocking_flags


def test_v5_35_1_consumption_contract_blocks_packet_binding_mismatch():
    binding = _make_binding()
    packet = replace(
        _make_packet(binding),
        question_id="wrong_question_id",
    )

    contract = build_provider_child_answer_consumption_contract(
        contract_id="v5_35_1_mismatch_contract",
        packet=packet,
        binding=binding,
    )

    assert contract.built is False
    assert "provider_child_answer_consumption_mismatch_question_id" in (
        contract.blocking_flags
    )


def test_v5_35_1_consumption_contract_blocks_unbuilt_packet():
    binding = _make_binding()
    packet = replace(
        _make_packet(binding),
        status=OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BLOCKED,
    )

    contract = build_provider_child_answer_consumption_contract(
        contract_id="v5_35_1_unbuilt_packet_contract",
        packet=packet,
        binding=binding,
    )

    assert contract.built is False
    assert "provider_child_answer_consumption_requires_built_packet" in (
        contract.blocking_flags
    )


def test_v5_35_1_consumption_contract_preserves_protected_boundaries():
    contract = _make_contract()

    assert contract.accepts_provider_output_as_trusted_state is False
    assert contract.mutates_trusted_state is False
    assert contract.mutates_agent_registry is False
    assert contract.mutates_workflow is False
    assert contract.mutates_node_metadata is False
    assert contract.creates_runtime_tasks is False
    assert contract.mutates_runtime_topology is False
    assert contract.mutates_objective_tree_structure is False
    assert contract.recursive_execution_started is False
    assert contract.calls_live_provider is False
    assert contract.routes_or_controls_judgment is False
    assert contract.organic_growth_enabled is False


def run_all_tests():
    tests = [
        test_v5_35_1_consumption_contract_builds_from_packet_and_binding,
        test_v5_35_1_consumption_contract_preserves_parent_child_question_prereq_refs,
        test_v5_35_1_consumption_contract_preserves_provider_provenance_refs,
        test_v5_35_1_consumption_contract_allows_later_consumption_without_consuming_now,
        test_v5_35_1_consumption_contract_requires_stale_and_duplicate_guards_later,
        test_v5_35_1_consumption_contract_blocks_missing_packet,
        test_v5_35_1_consumption_contract_blocks_missing_binding,
        test_v5_35_1_consumption_contract_blocks_packet_binding_mismatch,
        test_v5_35_1_consumption_contract_blocks_unbuilt_packet,
        test_v5_35_1_consumption_contract_preserves_protected_boundaries,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.35.1 provider child-answer consumption contract")


if __name__ == "__main__":
    run_all_tests()