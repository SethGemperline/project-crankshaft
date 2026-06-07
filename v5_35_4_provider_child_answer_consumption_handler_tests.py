from __future__ import annotations

from objective_agent_answer_shaped_artifact import build_answer_shaped_artifact
from objective_agent_downhill_answer_consumption import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED,
)
from objective_agent_provider_answer_consumption_contract import (
    build_provider_child_answer_consumption_contract,
)
from objective_agent_provider_answer_packet_builder import (
    DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY,
    build_provider_answer_packet_contract,
    build_provider_derived_child_answer_packet_from_binding,
)
from objective_agent_provider_answer_ref_binding import build_provider_answer_ref_binding
from objective_agent_provider_candidate_consumption_non_completion_proof import (
    make_provider_candidate_consumption_non_completion_visible_material_fixture,
)
from objective_agent_provider_child_answer_consumption_guard import (
    build_provider_child_answer_consumption_guard,
)
from objective_agent_provider_child_answer_consumption_handler import (
    DEFAULT_OBJECTIVE_AGENT_REGISTRY_HOLDER_KEY,
    DEFAULT_OBJECTIVE_AGENT_TREE_HOLDER_KEY,
    DEFAULT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_HOLDER_KEY,
    DEFAULT_PROVIDER_CHILD_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_HANDLER_ID,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_HANDLER_VERSION,
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_STATUS_CONSUMED,
    consume_provider_child_answer_packet_at_parent,
    make_provider_child_answer_consumption_handler,
    validate_provider_child_answer_consumption_handler_result,
)
from objective_agent_provider_prerequisite_completion_binding import (
    build_provider_prerequisite_completion_binding,
)
from objective_agent_registry import make_objective_agent_registry
from objective_tree import ObjectiveTree, ObjectiveTreeNode


class RuntimeStepFixture:
    step_id = "v5_35_4_runtime_step"
    step_type = "consume_child_answer"
    created_at = "2026-06-07T00:00:00+00:00"


def _make_tree():
    parent = ObjectiveTreeNode(
        objective_node_id="parent_node",
        label="Parent Node",
        description="Parent objective.",
        parent_objective_node_id=None,
        child_objective_node_ids=["child_node"],
        depth=0,
        status="active",
    )
    child = ObjectiveTreeNode(
        objective_node_id="child_node",
        label="Child Node",
        description="Child objective.",
        parent_objective_node_id="parent_node",
        child_objective_node_ids=[],
        depth=1,
        status="active",
    )

    return ObjectiveTree(
        tree_id="v5_35_4_tree",
        label="V5.35.4 Tree",
        root_objective_node_id="parent_node",
        nodes_by_id={
            "parent_node": parent,
            "child_node": child,
        },
    )


def _make_artifact():
    return build_answer_shaped_artifact(
        artifact_id="v5_35_4_answer_shaped_artifact",
        visible_material=make_provider_candidate_consumption_non_completion_visible_material_fixture(
            visible_material_id="v5_35_4_visible_provider_candidate"
        ),
    )


def _make_packet_contract():
    return build_provider_answer_packet_contract(
        contract_id="v5_35_4_answer_packet_contract",
        artifact=_make_artifact(),
        source_node_id="parent_node",
        source_node_label="Parent Node",
        target_node_id="child_node",
        target_node_label="Child Node",
        question_id="question_035_004",
        question_ref="routed_question_ref_035_004",
        question_text="What should the child answer for V5.35.4?",
        prerequisite_ref="prerequisite_ref_035_004",
    )


def _make_answer_binding():
    return build_provider_answer_ref_binding(
        binding_id="v5_35_4_question_prerequisite_binding",
        contract=_make_packet_contract(),
        metadata={"tree_id": "v5_35_4_tree"},
    )


def _make_packet(binding=None):
    actual_binding = binding or _make_answer_binding()

    return build_provider_derived_child_answer_packet_from_binding(
        binding=actual_binding,
        answer_packet_id="v5_35_4_child_answer_packet",
        tree_id="v5_35_4_tree",
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_consumption_contract(binding=None, packet=None):
    actual_binding = binding or _make_answer_binding()
    actual_packet = packet or _make_packet(actual_binding)

    return build_provider_child_answer_consumption_contract(
        contract_id="v5_35_4_child_answer_consumption_contract",
        packet=actual_packet,
        binding=actual_binding,
    )


def _make_prerequisite_binding():
    return build_provider_prerequisite_completion_binding(
        binding_id="v5_35_4_specific_prerequisite_completion_binding",
        consumption_contract=_make_consumption_contract(),
    )


def _make_guard():
    return build_provider_child_answer_consumption_guard(
        guard_id="v5_35_4_consumption_guard",
        prerequisite_binding=_make_prerequisite_binding(),
        expected_tree_id="v5_35_4_tree",
        expected_parent_node_id="parent_node",
        expected_child_node_id="child_node",
        expected_question_ref="routed_question_ref_035_004",
        expected_prerequisite_ref="prerequisite_ref_035_004",
    )


def test_v5_35_4_consumes_provider_child_answer_packet_directly():
    result = consume_provider_child_answer_packet_at_parent(
        tree=_make_tree(),
        registry=make_objective_agent_registry(),
        guard=_make_guard(),
        packet=_make_packet(),
        result_id="v5_35_4_direct_consumption",
        consumed_at="2026-06-07T00:00:00+00:00",
    )
    validation = validate_provider_child_answer_consumption_handler_result(result)

    assert result.version == OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_HANDLER_VERSION
    assert result.consumed is True
    assert result.status == OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_STATUS_CONSUMED
    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert result.packet_id == "v5_35_4_child_answer_packet"
    assert result.question_id == "question_035_004"
    assert result.question_ref == "routed_question_ref_035_004"
    assert result.prerequisite_ref == "prerequisite_ref_035_004"


def test_v5_35_4_consumption_updates_parent_and_child_agent_state():
    result = consume_provider_child_answer_packet_at_parent(
        tree=_make_tree(),
        registry=make_objective_agent_registry(),
        guard=_make_guard(),
        packet=_make_packet(),
        result_id="v5_35_4_state_update_consumption",
        consumed_at="2026-06-07T00:00:00+00:00",
    )

    assert result.consumed is True
    assert result.parent_state_updated is True
    assert result.child_state_updated is True
    assert result.parent_node_metadata_refreshed is True
    assert result.child_node_metadata_refreshed is True
    assert result.registry_valid is True
    assert result.registry_state_count >= 2
    assert result.parent_cycle_index_after >= 1


def test_v5_35_4_consumption_uses_existing_parent_consumption_path():
    result = consume_provider_child_answer_packet_at_parent(
        tree=_make_tree(),
        registry=make_objective_agent_registry(),
        guard=_make_guard(),
        packet=_make_packet(),
        result_id="v5_35_4_existing_path_consumption",
        consumed_at="2026-06-07T00:00:00+00:00",
    )

    assert result.answer_consumption_result is not None
    assert result.existing_consumption_result_version
    assert result.existing_consumption_status == (
        OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
    )
    assert result.uses_existing_parent_consumption_path is True
    assert result.stages_provider_packet_on_child_state is True


def test_v5_35_4_handler_consumes_and_stores_result_in_holder():
    holder = {
        DEFAULT_OBJECTIVE_AGENT_TREE_HOLDER_KEY: _make_tree(),
        DEFAULT_OBJECTIVE_AGENT_REGISTRY_HOLDER_KEY: make_objective_agent_registry(),
        DEFAULT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_HOLDER_KEY: _make_guard(),
        DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY: _make_packet(),
    }

    handler = make_provider_child_answer_consumption_handler(holder=holder)
    handler_result = handler(RuntimeStepFixture())

    assert handler_result.succeeded is True
    assert handler_result.handler_id == OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_CONSUMPTION_HANDLER_ID
    assert DEFAULT_PROVIDER_CHILD_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY in holder

    result = holder[DEFAULT_PROVIDER_CHILD_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY]

    assert result.consumed is True
    assert result.packet_id == "v5_35_4_child_answer_packet"
    assert handler_result.metadata["consumes_child_answers"] is True
    assert handler_result.metadata["completes_child_question_prerequisites"] is False
    assert handler_result.metadata["rolls_prerequisite_readiness"] is False


def test_v5_35_4_handler_blocks_missing_guard():
    holder = {
        DEFAULT_OBJECTIVE_AGENT_TREE_HOLDER_KEY: _make_tree(),
        DEFAULT_OBJECTIVE_AGENT_REGISTRY_HOLDER_KEY: make_objective_agent_registry(),
        DEFAULT_PROVIDER_CHILD_ANSWER_PACKET_HOLDER_KEY: _make_packet(),
    }

    handler = make_provider_child_answer_consumption_handler(holder=holder)
    handler_result = handler(RuntimeStepFixture())

    assert handler_result.succeeded is False
    assert any("guard" in flag for flag in handler_result.blocking_flags)


def test_v5_35_4_handler_blocks_missing_packet():
    holder = {
        DEFAULT_OBJECTIVE_AGENT_TREE_HOLDER_KEY: _make_tree(),
        DEFAULT_OBJECTIVE_AGENT_REGISTRY_HOLDER_KEY: make_objective_agent_registry(),
        DEFAULT_PROVIDER_CHILD_ANSWER_CONSUMPTION_GUARD_HOLDER_KEY: _make_guard(),
    }

    handler = make_provider_child_answer_consumption_handler(holder=holder)
    handler_result = handler(RuntimeStepFixture())

    assert handler_result.succeeded is False
    assert any("packet" in flag for flag in handler_result.blocking_flags)


def test_v5_35_4_consumption_blocks_wrong_packet_id():
    wrong_packet = _make_packet()
    wrong_packet = type(wrong_packet)(
        **{
            **wrong_packet.to_dict(),
            "answer_packet_id": "wrong_packet_id",
        }
    )

    result = consume_provider_child_answer_packet_at_parent(
        tree=_make_tree(),
        registry=make_objective_agent_registry(),
        guard=_make_guard(),
        packet=wrong_packet,
        result_id="v5_35_4_wrong_packet_consumption",
        consumed_at="2026-06-07T00:00:00+00:00",
    )

    assert result.consumed is False
    assert "provider_child_answer_consumption_packet_id_mismatch" in (
        result.blocking_flags
    )


def test_v5_35_4_consumption_does_not_complete_or_roll_readiness():
    result = consume_provider_child_answer_packet_at_parent(
        tree=_make_tree(),
        registry=make_objective_agent_registry(),
        guard=_make_guard(),
        packet=_make_packet(),
        result_id="v5_35_4_boundary_consumption",
        consumed_at="2026-06-07T00:00:00+00:00",
    )

    assert result.consumed is True
    assert result.consumes_child_answers is True

    assert result.completes_child_question_prerequisites is False
    assert result.rolls_prerequisite_readiness is False
    assert result.builds_uphill_answers is False
    assert result.consumes_uphill_answers is False
    assert result.marks_workflow_ready is False

    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False
    assert result.recursive_execution_started is False
    assert result.calls_live_provider is False
    assert result.routes_or_controls_judgment is False
    assert result.organic_growth_enabled is False


def test_v5_35_4_consumption_points_to_prerequisite_completion_next():
    result = consume_provider_child_answer_packet_at_parent(
        tree=_make_tree(),
        registry=make_objective_agent_registry(),
        guard=_make_guard(),
        packet=_make_packet(),
        result_id="v5_35_4_next_consumption",
        consumed_at="2026-06-07T00:00:00+00:00",
    )

    assert result.metadata["next_milestone"] == (
        "V5.35.5 exact prerequisite completion handler"
    )


def run_all_tests():
    tests = [
        test_v5_35_4_consumes_provider_child_answer_packet_directly,
        test_v5_35_4_consumption_updates_parent_and_child_agent_state,
        test_v5_35_4_consumption_uses_existing_parent_consumption_path,
        test_v5_35_4_handler_consumes_and_stores_result_in_holder,
        test_v5_35_4_handler_blocks_missing_guard,
        test_v5_35_4_handler_blocks_missing_packet,
        test_v5_35_4_consumption_blocks_wrong_packet_id,
        test_v5_35_4_consumption_does_not_complete_or_roll_readiness,
        test_v5_35_4_consumption_points_to_prerequisite_completion_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.35.4 provider child-answer consumption handler")


if __name__ == "__main__":
    run_all_tests()