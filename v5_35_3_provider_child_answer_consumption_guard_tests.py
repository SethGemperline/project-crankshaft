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
    build_provider_prerequisite_completion_binding,
)
from objective_agent_provider_child_answer_consumption_guard import (
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_STATUS_ALLOWED,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_VERSION,
    build_provider_child_answer_consumption_guard,
    validate_provider_child_answer_consumption_guard,
)


def _make_artifact():
    return build_answer_shaped_artifact(
        artifact_id="v5_35_3_answer_shaped_artifact",
        visible_material=make_provider_candidate_consumption_non_completion_visible_material_fixture(
            visible_material_id="v5_35_3_visible_provider_candidate"
        ),
    )


def _make_packet_contract(**overrides):
    values = {
        "contract_id": "v5_35_3_answer_packet_contract",
        "artifact": _make_artifact(),
        "source_node_id": "parent_node",
        "source_node_label": "Parent Node",
        "target_node_id": "child_node",
        "target_node_label": "Child Node",
        "question_id": "question_035_003",
        "question_ref": "routed_question_ref_035_003",
        "question_text": "What should the child answer for V5.35.3?",
        "prerequisite_ref": "prerequisite_ref_035_003",
    }
    values.update(overrides)

    return build_provider_answer_packet_contract(**values)


def _make_answer_binding(**overrides):
    values = {
        "binding_id": "v5_35_3_question_prerequisite_binding",
        "contract": _make_packet_contract(),
        "metadata": {"tree_id": "v5_35_3_tree"},
    }
    values.update(overrides)

    return build_provider_answer_ref_binding(**values)


def _make_packet(binding=None):
    actual_binding = binding or _make_answer_binding()

    return build_provider_derived_child_answer_packet_from_binding(
        binding=actual_binding,
        answer_packet_id="v5_35_3_child_answer_packet",
        tree_id="v5_35_3_tree",
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_consumption_contract(**overrides):
    answer_binding = overrides.pop("answer_binding", _make_answer_binding())
    packet = overrides.pop("packet", _make_packet(answer_binding))

    values = {
        "contract_id": "v5_35_3_child_answer_consumption_contract",
        "packet": packet,
        "binding": answer_binding,
    }
    values.update(overrides)

    return build_provider_child_answer_consumption_contract(**values)


def _make_prerequisite_binding(**overrides):
    values = {
        "binding_id": "v5_35_3_specific_prerequisite_completion_binding",
        "consumption_contract": _make_consumption_contract(),
    }
    values.update(overrides)

    return build_provider_prerequisite_completion_binding(**values)


def _make_guard(**overrides):
    values = {
        "guard_id": "v5_35_3_consumption_guard",
        "prerequisite_binding": _make_prerequisite_binding(),
        "expected_tree_id": "v5_35_3_tree",
        "expected_parent_node_id": "parent_node",
        "expected_child_node_id": "child_node",
        "expected_question_ref": "routed_question_ref_035_003",
        "expected_prerequisite_ref": "prerequisite_ref_035_003",
    }
    values.update(overrides)

    return build_provider_child_answer_consumption_guard(**values)


def test_v5_35_3_consumption_guard_allows_clean_binding():
    guard = _make_guard()
    validation = validate_provider_child_answer_consumption_guard(guard)

    assert guard.version == OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_VERSION
    assert guard.allowed is True
    assert guard.status == OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_STATUS_ALLOWED
    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert guard.packet_id == "v5_35_3_child_answer_packet"
    assert guard.tree_id == "v5_35_3_tree"
    assert guard.parent_node_id == "parent_node"
    assert guard.child_node_id == "child_node"


def test_v5_35_3_consumption_guard_preserves_question_prerequisite_refs():
    guard = _make_guard()

    assert guard.question_id == "question_035_003"
    assert guard.question_ref == "routed_question_ref_035_003"
    assert guard.question_text == "What should the child answer for V5.35.3?"
    assert guard.prerequisite_ref == "prerequisite_ref_035_003"
    assert guard.prerequisite_completion_target_ref == "prerequisite_ref_035_003"


def test_v5_35_3_consumption_guard_preserves_provider_provenance():
    guard = _make_guard()

    assert guard.source_artifact_id == "v5_35_3_answer_shaped_artifact"
    assert guard.source_visible_material_id == "v5_35_3_visible_provider_candidate"
    assert guard.source_candidate_material_id
    assert guard.source_review_id
    assert guard.intake_id
    assert guard.provider_result_id
    assert guard.provider_safety_reason
    assert guard.budget_trace_id
    assert guard.provenance_chain


def test_v5_35_3_consumption_guard_blocks_duplicate_packet():
    guard = _make_guard(
        already_consumed_packet_ids=["v5_35_3_child_answer_packet"],
    )
    validation = validate_provider_child_answer_consumption_guard(guard)

    assert guard.allowed is False
    assert guard.status == OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_STATUS_BLOCKED
    assert validation.is_valid is False
    assert guard.packet_already_consumed is True
    assert guard.duplicate_consumption_detected is True
    assert "provider_child_answer_packet_already_consumed" in guard.blocking_flags


def test_v5_35_3_consumption_guard_blocks_stale_tree_id():
    guard = _make_guard(expected_tree_id="wrong_tree")
    validation = validate_provider_child_answer_consumption_guard(guard)

    assert guard.allowed is False
    assert guard.stale_packet_detected is True
    assert validation.is_valid is False
    assert "provider_child_answer_consumption_guard_stale_tree_id" in (
        guard.blocking_flags
    )


def test_v5_35_3_consumption_guard_blocks_stale_parent_child_pair():
    guard = _make_guard(
        expected_parent_node_id="wrong_parent",
        expected_child_node_id="wrong_child",
    )

    assert guard.allowed is False
    assert guard.stale_packet_detected is True
    assert "provider_child_answer_consumption_guard_stale_parent_node_id" in (
        guard.blocking_flags
    )
    assert "provider_child_answer_consumption_guard_stale_child_node_id" in (
        guard.blocking_flags
    )


def test_v5_35_3_consumption_guard_blocks_stale_question_or_prerequisite_ref():
    guard = _make_guard(
        expected_question_ref="wrong_question_ref",
        expected_prerequisite_ref="wrong_prerequisite_ref",
    )

    assert guard.allowed is False
    assert guard.stale_packet_detected is True
    assert "provider_child_answer_consumption_guard_stale_question_ref" in (
        guard.blocking_flags
    )
    assert "provider_child_answer_consumption_guard_stale_prerequisite_ref" in (
        guard.blocking_flags
    )


def test_v5_35_3_consumption_guard_blocks_missing_prerequisite_binding():
    guard = build_provider_child_answer_consumption_guard(
        guard_id="v5_35_3_missing_binding_guard",
        prerequisite_binding=None,
    )

    assert guard.allowed is False
    assert "missing_provider_prerequisite_completion_binding" in guard.blocking_flags


def test_v5_35_3_consumption_guard_blocks_source_binding_that_already_consumes():
    prerequisite_binding = replace(
        _make_prerequisite_binding(),
        consumes_child_answers=True,
    )

    guard = build_provider_child_answer_consumption_guard(
        guard_id="v5_35_3_already_consuming_binding_guard",
        prerequisite_binding=prerequisite_binding,
    )

    assert guard.allowed is False
    assert (
        "provider_prerequisite_completion_binding:prerequisite_completion_binding_may_not_consumes_child_answers"
        in guard.blocking_flags
    )
    assert (
        "source_prerequisite_binding_may_not_already_consume_child_answers"
        in guard.blocking_flags
    )


def test_v5_35_3_consumption_guard_preserves_no_consumption_boundary():
    guard = _make_guard()

    assert guard.guard_only is True
    assert guard.detects_stale_packet is True
    assert guard.detects_duplicate_consumption is True
    assert guard.allows_later_parent_consumption_when_clear is True
    assert guard.later_parent_consumption_handler_required is True
    assert guard.later_prerequisite_completion_handler_required is True
    assert guard.later_readiness_rollup_handler_required is True

    assert guard.consumes_child_answers is False
    assert guard.completes_child_question_prerequisites is False
    assert guard.rolls_prerequisite_readiness is False
    assert guard.builds_uphill_answers is False
    assert guard.consumes_uphill_answers is False
    assert guard.marks_workflow_ready is False

    assert guard.accepts_provider_output_as_trusted_state is False
    assert guard.mutates_trusted_state is False
    assert guard.mutates_agent_registry is False
    assert guard.mutates_workflow is False
    assert guard.mutates_node_metadata is False
    assert guard.creates_runtime_tasks is False
    assert guard.mutates_runtime_topology is False
    assert guard.mutates_objective_tree_structure is False
    assert guard.recursive_execution_started is False
    assert guard.calls_live_provider is False
    assert guard.routes_or_controls_judgment is False
    assert guard.organic_growth_enabled is False


def run_all_tests():
    tests = [
        test_v5_35_3_consumption_guard_allows_clean_binding,
        test_v5_35_3_consumption_guard_preserves_question_prerequisite_refs,
        test_v5_35_3_consumption_guard_preserves_provider_provenance,
        test_v5_35_3_consumption_guard_blocks_duplicate_packet,
        test_v5_35_3_consumption_guard_blocks_stale_tree_id,
        test_v5_35_3_consumption_guard_blocks_stale_parent_child_pair,
        test_v5_35_3_consumption_guard_blocks_stale_question_or_prerequisite_ref,
        test_v5_35_3_consumption_guard_blocks_missing_prerequisite_binding,
        test_v5_35_3_consumption_guard_blocks_source_binding_that_already_consumes,
        test_v5_35_3_consumption_guard_preserves_no_consumption_boundary,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.35.3 provider child-answer consumption guard")


if __name__ == "__main__":
    run_all_tests()