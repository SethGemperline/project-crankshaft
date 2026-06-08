from __future__ import annotations

from dataclasses import replace

from objective_agent_uphill_answer_build import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT,
    ObjectiveAgentUphillAnswerPacket,
)
from objective_agent_uphill_answer_build_contract import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND,
)
from objective_agent_uphill_answer_consumption import (
    DEFAULT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_HOLDER_KEY,
    DEFAULT_UPHILL_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY,
    DEFAULT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_HOLDER_KEY,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_ID,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_VERSION,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED,
    consume_uphill_answer_at_immediate_parent,
    make_uphill_answer_consumption_handler,
    validate_uphill_answer_consumption_result,
)
from objective_agent_uphill_answer_consumption_contract import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_KIND,
    build_uphill_answer_consumption_contract,
)
from objective_agent_uphill_answer_consumption_readiness import (
    build_uphill_answer_consumption_readiness_contract,
)


class RuntimeStepFixture:
    step_id = "v5_38_3_runtime_step"
    step_type = "consume_uphill_answer"
    created_at = "2026-06-07T00:00:00+00:00"


def _make_uphill_packet(**overrides):
    values = {
        "version": OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION,
        "packet_id": "v5_38_3_uphill_answer_packet",
        "packet_kind": OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND,
        "build_status": OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT,
        "workflow_id": "v5_38_3_ready_workflow",
        "tree_id": "v5_38_3_tree",
        "source_node_id": "child_node",
        "source_node_label": "Child Node",
        "source_agent_id": "objective_agent_child_node",
        "parent_question_id": "parent_question_v5_38_3",
        "parent_source_node_id": "parent_node",
        "parent_source_node_label": "Parent Node",
        "answer_direction": "uphill",
        "answer_summary": "Child Node built an uphill answer for Parent Node.",
        "answer_body": "This is the V5.38.3 uphill answer packet body.",
        "source_contract_id": "v5_37_3_uphill_answer_build_contract",
        "source_build_status_record_id": "v5_37_2_uphill_answer_build_status",
        "provenance": {
            "packet_only_boundary": True,
            "parent_consumption_deferred": True,
        },
        "is_packet_only": True,
        "ready_for_parent_consumption": True,
        "consumed_at_parent": False,
        "parent_or_root_completed": False,
        "workflow_ready_shortcut_used": False,
    }
    values.update(overrides)

    return ObjectiveAgentUphillAnswerPacket(**values)


def _make_readiness_contract(**overrides):
    values = {
        "contract_id": "v5_38_3_uphill_answer_consumption_readiness",
        "uphill_answer_packet": _make_uphill_packet(),
    }
    values.update(overrides)

    return build_uphill_answer_consumption_readiness_contract(**values)


def _make_consumption_contract(**overrides):
    values = {
        "contract_id": "v5_38_3_uphill_answer_consumption_contract",
        "readiness_contract": _make_readiness_contract(),
    }
    values.update(overrides)

    return build_uphill_answer_consumption_contract(**values)


def test_v5_38_3_consumption_handler_consumes_from_contract():
    result = consume_uphill_answer_at_immediate_parent(
        contract=_make_consumption_contract(),
        result_id="v5_38_3_consumption_result",
    )
    validation = validate_uphill_answer_consumption_result(result)

    assert result.version == OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_VERSION
    assert result.consumed is True
    assert result.status == OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_38_3_consumption_handler_creates_parent_consumption_record():
    result = consume_uphill_answer_at_immediate_parent(
        contract=_make_consumption_contract(),
        result_id="v5_38_3_record_result",
    )
    record = result.parent_consumption_record

    assert record is not None
    assert result.parent_consumption_record_id == (
        "v5_38_3_parent_consumption_record_v5_38_3_uphill_answer_packet"
    )
    assert result.parent_consumption_record_kind == (
        OBJECTIVE_AGENT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_KIND
    )
    assert record.consumed_at_parent is True
    assert record.parent_or_root_completed is False
    assert record.workflow_ready_shortcut_used is False


def test_v5_38_3_consumption_handler_preserves_packet_child_parent_refs():
    result = consume_uphill_answer_at_immediate_parent(
        contract=_make_consumption_contract(),
        result_id="v5_38_3_refs_result",
    )

    assert result.source_packet_id == "v5_38_3_uphill_answer_packet"
    assert result.workflow_id == "v5_38_3_ready_workflow"
    assert result.tree_id == "v5_38_3_tree"

    assert result.child_source_node_id == "child_node"
    assert result.child_source_node_label == "Child Node"
    assert result.child_source_agent_id == "objective_agent_child_node"

    assert result.immediate_parent_node_id == "parent_node"
    assert result.immediate_parent_node_label == "Parent Node"
    assert result.parent_question_id == "parent_question_v5_38_3"


def test_v5_38_3_consumption_handler_blocks_missing_contract():
    result = consume_uphill_answer_at_immediate_parent(
        contract=None,
        result_id="v5_38_3_missing_contract",
    )

    assert result.consumed is False
    assert "missing_uphill_answer_consumption_contract" in result.blocking_flags


def test_v5_38_3_consumption_handler_blocks_unready_contract():
    packet = _make_uphill_packet(consumed_at_parent=True)
    readiness = _make_readiness_contract(uphill_answer_packet=packet)
    contract = _make_consumption_contract(readiness_contract=readiness)

    result = consume_uphill_answer_at_immediate_parent(
        contract=contract,
        result_id="v5_38_3_unready_contract",
    )

    assert result.consumed is False
    assert "uphill_answer_consumption_handler_requires_ready_contract" in (
        result.blocking_flags
    )


def test_v5_38_3_consumption_handler_blocks_contract_that_already_completes_parent():
    contract = replace(
        _make_consumption_contract(),
        marks_parent_or_root_complete=True,
    )

    result = consume_uphill_answer_at_immediate_parent(
        contract=contract,
        result_id="v5_38_3_parent_completion_contract",
    )

    assert result.consumed is False
    assert "source_contract_may_not_already_complete_parent_or_root" in (
        result.blocking_flags
    )


def test_v5_38_3_consumption_handler_stores_result_and_record_in_holder():
    holder = {
        DEFAULT_UPHILL_ANSWER_CONSUMPTION_CONTRACT_HOLDER_KEY: (
            _make_consumption_contract()
        ),
    }

    handler = make_uphill_answer_consumption_handler(holder=holder)
    handler_result = handler(RuntimeStepFixture())

    assert handler_result.succeeded is True
    assert handler_result.handler_id == OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_HANDLER_ID

    assert DEFAULT_UPHILL_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY in holder
    assert DEFAULT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_HOLDER_KEY in holder

    result = holder[DEFAULT_UPHILL_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY]
    record = holder[DEFAULT_UPHILL_ANSWER_PARENT_CONSUMPTION_RECORD_HOLDER_KEY]

    assert result.consumed is True
    assert record.record_id == result.parent_consumption_record_id

    assert handler_result.metadata["consumes_uphill_answer_at_parent"] is True
    assert handler_result.metadata["creates_parent_consumption_record"] is True
    assert handler_result.metadata["immediate_parent_consumption_boundary"] is True


def test_v5_38_3_consumption_handler_consumes_but_does_not_complete_parent():
    result = consume_uphill_answer_at_immediate_parent(
        contract=_make_consumption_contract(),
        result_id="v5_38_3_boundary_result",
    )

    assert result.consumes_uphill_answer_at_parent is True
    assert result.creates_parent_consumption_record is True
    assert result.immediate_parent_consumption_boundary is True
    assert result.parent_root_completion_requires_later_boundary is True

    assert result.marks_parent_or_root_complete is False
    assert result.marks_workflow_ready is False


def test_v5_38_3_consumption_handler_does_not_reopen_build_or_lower_boundaries():
    result = consume_uphill_answer_at_immediate_parent(
        contract=_make_consumption_contract(),
        result_id="v5_38_3_lower_boundary_result",
    )

    assert result.builds_uphill_answer is False
    assert result.creates_uphill_answer_packet is False
    assert result.consumes_child_answers is False
    assert result.completes_child_question_prerequisites is False
    assert result.rolls_prerequisite_readiness is False


def test_v5_38_3_consumption_handler_preserves_runtime_boundaries():
    result = consume_uphill_answer_at_immediate_parent(
        contract=_make_consumption_contract(),
        result_id="v5_38_3_runtime_boundary_result",
    )

    assert result.mutates_agent_registry is False
    assert result.mutates_workflow is False
    assert result.mutates_node_metadata is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False
    assert result.runs_runtime_loop is False
    assert result.recursive_execution_started is False
    assert result.calls_live_provider is False
    assert result.routes_or_controls_judgment is False
    assert result.organic_growth_enabled is False


def test_v5_38_3_consumption_handler_points_to_registry_adapter_next():
    result = consume_uphill_answer_at_immediate_parent(
        contract=_make_consumption_contract(),
        result_id="v5_38_3_next_result",
    )

    assert result.metadata["next_milestone"] == (
        "V5.38.4 uphill answer consumption registry adapter"
    )


def run_all_tests():
    tests = [
        test_v5_38_3_consumption_handler_consumes_from_contract,
        test_v5_38_3_consumption_handler_creates_parent_consumption_record,
        test_v5_38_3_consumption_handler_preserves_packet_child_parent_refs,
        test_v5_38_3_consumption_handler_blocks_missing_contract,
        test_v5_38_3_consumption_handler_blocks_unready_contract,
        test_v5_38_3_consumption_handler_blocks_contract_that_already_completes_parent,
        test_v5_38_3_consumption_handler_stores_result_and_record_in_holder,
        test_v5_38_3_consumption_handler_consumes_but_does_not_complete_parent,
        test_v5_38_3_consumption_handler_does_not_reopen_build_or_lower_boundaries,
        test_v5_38_3_consumption_handler_preserves_runtime_boundaries,
        test_v5_38_3_consumption_handler_points_to_registry_adapter_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.38.3 uphill answer consumption handler")


if __name__ == "__main__":
    run_all_tests()