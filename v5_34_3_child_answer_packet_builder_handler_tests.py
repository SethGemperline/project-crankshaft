from __future__ import annotations

from dataclasses import replace

from objective_agent_answer_shaped_artifact import (
    build_answer_shaped_artifact,
)
from objective_agent_downhill_answer import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_PACKET_KIND,
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT,
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION,
)
from objective_agent_provider_answer_packet_builder import (
    DEFAULT_PROVIDER_ANSWER_REF_BINDING_HOLDER_KEY,
    DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BUILDER_HANDLER_ID,
    build_provider_derived_child_answer_packet_from_binding,
    make_provider_child_answer_packet_builder_handler,
    validate_provider_derived_child_answer_packet,
)
from objective_agent_provider_answer_packet_builder import (
    build_provider_answer_packet_contract,
)
from objective_agent_provider_answer_ref_binding import (
    build_provider_answer_ref_binding,
)
from objective_agent_provider_candidate_consumption_non_completion_proof import (
    make_provider_candidate_consumption_non_completion_visible_material_fixture,
)


class RuntimeStepFixture:
    step_id = "v5_34_3_runtime_step"
    step_type = "answer_child_question"
    created_at = "2026-06-07T00:00:00+00:00"


def _make_artifact():
    return build_answer_shaped_artifact(
        artifact_id="v5_34_3_answer_shaped_artifact",
        visible_material=make_provider_candidate_consumption_non_completion_visible_material_fixture(
            visible_material_id="v5_34_3_visible_provider_candidate"
        ),
    )


def _make_contract(**overrides):
    values = {
        "contract_id": "v5_34_3_answer_packet_contract",
        "artifact": _make_artifact(),
        "source_node_id": "parent_node",
        "source_node_label": "Parent Node",
        "target_node_id": "child_node",
        "target_node_label": "Child Node",
        "question_id": "question_003",
        "question_ref": "routed_question_ref_003",
        "question_text": "What should the child answer for V5.34.3?",
        "prerequisite_ref": "prerequisite_ref_003",
    }
    values.update(overrides)

    return build_provider_answer_packet_contract(**values)


def _make_binding(**overrides):
    values = {
        "binding_id": "v5_34_3_question_prerequisite_binding",
        "contract": _make_contract(),
        "metadata": {"tree_id": "v5_34_3_tree"},
    }
    values.update(overrides)

    return build_provider_answer_ref_binding(**values)


def test_v5_34_3_builds_packet_from_binding_directly():
    binding = _make_binding()

    packet = build_provider_derived_child_answer_packet_from_binding(
        binding=binding,
        answer_packet_id="v5_34_3_child_answer_packet",
        tree_id="v5_34_3_tree",
        created_at="2026-06-07T00:00:00+00:00",
    )
    blockers = validate_provider_derived_child_answer_packet(packet)

    assert blockers == []
    assert packet.version == OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION
    assert packet.packet_kind == OBJECTIVE_AGENT_DOWNHILL_ANSWER_PACKET_KIND
    assert packet.status == OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT
    assert packet.answer_packet_id == "v5_34_3_child_answer_packet"
    assert packet.tree_id == "v5_34_3_tree"


def test_v5_34_3_packet_preserves_question_node_and_answer_fields():
    binding = _make_binding()

    packet = build_provider_derived_child_answer_packet_from_binding(
        binding=binding,
        answer_packet_id="v5_34_3_child_answer_packet",
        tree_id="v5_34_3_tree",
    )

    assert packet.question_id == "question_003"
    assert packet.question_text == "What should the child answer for V5.34.3?"
    assert packet.source_node_id == "parent_node"
    assert packet.source_node_label == "Parent Node"
    assert packet.target_node_id == "child_node"
    assert packet.target_node_label == "Child Node"
    assert packet.answer_text == binding.answer_text
    assert packet.answer_summary == binding.answer_summary
    assert packet.source_question_direction == "downhill"
    assert packet.answer_direction == "uphill"
    assert packet.child_latest_artifact_ref == "v5_34_3_answer_shaped_artifact"


def test_v5_34_3_handler_builds_and_stores_packet():
    holder = {
        DEFAULT_PROVIDER_ANSWER_REF_BINDING_HOLDER_KEY: _make_binding(),
    }

    handler = make_provider_child_answer_packet_builder_handler(holder=holder)
    result = handler(RuntimeStepFixture())

    assert result.succeeded is True
    assert result.handler_id == OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BUILDER_HANDLER_ID
    assert DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY in holder

    packet = holder[DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY]

    assert packet.status == OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT
    assert packet.question_id == "question_003"
    assert packet.answer_text
    assert result.metadata["creates_child_answer_packet"] is True
    assert result.metadata["packet_creation_is_not_consumption"] is True


def test_v5_34_3_handler_blocks_missing_binding():
    holder = {}

    handler = make_provider_child_answer_packet_builder_handler(holder=holder)
    result = handler(RuntimeStepFixture())

    assert result.succeeded is False
    assert DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY not in holder
    assert "missing_provider_answer_ref_binding" in result.blocking_flags
    assert result.metadata["creates_child_answer_packet"] is False


def test_v5_34_3_handler_blocks_invalid_binding_without_packet():
    bad_binding = replace(
        _make_binding(),
        question_ref="",
    )

    holder = {
        DEFAULT_PROVIDER_ANSWER_REF_BINDING_HOLDER_KEY: bad_binding,
    }

    handler = make_provider_child_answer_packet_builder_handler(holder=holder)
    result = handler(RuntimeStepFixture())

    assert result.succeeded is False
    assert DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY not in holder
    assert any("question_ref" in flag for flag in result.blocking_flags)


def test_v5_34_3_packet_creation_does_not_consume_or_complete():
    holder = {
        DEFAULT_PROVIDER_ANSWER_REF_BINDING_HOLDER_KEY: _make_binding(),
    }

    handler = make_provider_child_answer_packet_builder_handler(holder=holder)
    result = handler(RuntimeStepFixture())

    assert result.succeeded is True

    assert result.metadata["creates_child_answer_packet"] is True
    assert result.metadata["consumes_child_answers"] is False
    assert result.metadata["completes_child_question_prerequisites"] is False
    assert result.metadata["rolls_prerequisite_readiness"] is False
    assert result.metadata["marks_workflow_ready"] is False
    assert result.metadata["builds_uphill_answers"] is False
    assert result.metadata["consumes_uphill_answers"] is False

    assert result.mutated_agent_registry is False
    assert result.mutated_workflow is False
    assert result.mutated_node_metadata is False
    assert result.created_runtime_tasks is False
    assert result.mutated_runtime_topology is False
    assert result.mutated_objective_tree_structure is False
    assert result.started_recursive_execution is False
    assert result.called_live_provider is False
    assert result.routed_or_controlled_judgment is False


def run_all_tests():
    tests = [
        test_v5_34_3_builds_packet_from_binding_directly,
        test_v5_34_3_packet_preserves_question_node_and_answer_fields,
        test_v5_34_3_handler_builds_and_stores_packet,
        test_v5_34_3_handler_blocks_missing_binding,
        test_v5_34_3_handler_blocks_invalid_binding_without_packet,
        test_v5_34_3_packet_creation_does_not_consume_or_complete,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.34.3 child-answer packet builder handler")


if __name__ == "__main__":
    run_all_tests()