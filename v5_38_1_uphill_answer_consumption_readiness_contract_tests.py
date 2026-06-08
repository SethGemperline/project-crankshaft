from __future__ import annotations

from dataclasses import replace

from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
)
from objective_agent_uphill_answer_build import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT,
    ObjectiveAgentUphillAnswerPacket,
)
from objective_agent_uphill_answer_build_contract import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND,
)
from objective_agent_uphill_answer_consumption_readiness import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_STATUS_BLOCKED,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_STATUS_READY,
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_VERSION,
    build_uphill_answer_consumption_readiness_contract,
    validate_uphill_answer_consumption_readiness_contract,
)


def _make_uphill_packet(**overrides):
    values = {
        "version": OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION,
        "packet_id": "v5_38_1_uphill_answer_packet",
        "packet_kind": OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND,
        "build_status": OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT,
        "workflow_id": "v5_38_1_ready_workflow",
        "tree_id": "v5_38_1_tree",
        "source_node_id": "child_node",
        "source_node_label": "Child Node",
        "source_agent_id": "objective_agent_child_node",
        "parent_question_id": "parent_question_v5_38_1",
        "parent_source_node_id": "parent_node",
        "parent_source_node_label": "Parent Node",
        "answer_direction": "uphill",
        "answer_summary": "Child Node built an uphill answer for Parent Node.",
        "answer_body": "This is the V5.38.1 uphill answer packet body.",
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


def _make_contract(**overrides):
    values = {
        "contract_id": "v5_38_1_uphill_answer_consumption_readiness",
        "uphill_answer_packet": _make_uphill_packet(),
    }
    values.update(overrides)

    return build_uphill_answer_consumption_readiness_contract(**values)


def test_v5_38_1_consumption_readiness_builds_from_uphill_packet():
    contract = _make_contract()
    validation = validate_uphill_answer_consumption_readiness_contract(contract)

    assert contract.version == (
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_VERSION
    )
    assert contract.ready is True
    assert contract.status == (
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_STATUS_READY
    )
    assert validation.is_valid is True
    assert validation.blocking_flags == []


def test_v5_38_1_consumption_readiness_preserves_packet_refs():
    contract = _make_contract()

    assert contract.source_packet_id == "v5_38_1_uphill_answer_packet"
    assert contract.source_packet_kind == OBJECTIVE_AGENT_UPHILL_ANSWER_PACKET_KIND
    assert contract.source_packet_version == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION
    assert contract.source_packet_build_status == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT

    assert contract.workflow_id == "v5_38_1_ready_workflow"
    assert contract.tree_id == "v5_38_1_tree"


def test_v5_38_1_consumption_readiness_preserves_child_parent_question_refs():
    contract = _make_contract()

    assert contract.child_source_node_id == "child_node"
    assert contract.child_source_node_label == "Child Node"
    assert contract.child_source_agent_id == "objective_agent_child_node"

    assert contract.immediate_parent_node_id == "parent_node"
    assert contract.immediate_parent_node_label == "Parent Node"
    assert contract.parent_question_id == "parent_question_v5_38_1"


def test_v5_38_1_consumption_readiness_points_to_consume_uphill_step():
    contract = _make_contract()

    assert contract.next_runtime_step_type == (
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER
    )
    assert contract.next_runtime_step_type == "consume_uphill_answer"
    assert contract.next_expected_handler_boundary == (
        "uphill_answer_parent_consumption"
    )


def test_v5_38_1_consumption_readiness_blocks_missing_packet():
    contract = build_uphill_answer_consumption_readiness_contract(
        contract_id="v5_38_1_missing_packet_contract",
        uphill_answer_packet=None,
    )
    validation = validate_uphill_answer_consumption_readiness_contract(contract)

    assert contract.ready is False
    assert contract.status == (
        OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_READINESS_STATUS_BLOCKED
    )
    assert validation.is_valid is False
    assert "missing_uphill_answer_packet" in contract.blocking_flags


def test_v5_38_1_consumption_readiness_blocks_non_uphill_packet():
    packet = _make_uphill_packet(answer_direction="downhill")

    contract = _make_contract(uphill_answer_packet=packet)

    assert contract.ready is False
    assert "uphill_answer_consumption_requires_uphill_direction" in (
        contract.blocking_flags
    )


def test_v5_38_1_consumption_readiness_blocks_packet_not_ready_for_parent():
    packet = _make_uphill_packet(ready_for_parent_consumption=False)

    contract = _make_contract(uphill_answer_packet=packet)

    assert contract.ready is False
    assert "uphill_answer_packet_not_ready_for_parent_consumption" in (
        contract.blocking_flags
    )


def test_v5_38_1_consumption_readiness_blocks_already_consumed_packet():
    packet = _make_uphill_packet(consumed_at_parent=True)

    contract = _make_contract(uphill_answer_packet=packet)

    assert contract.ready is False
    assert "uphill_answer_packet_already_consumed" in contract.blocking_flags


def test_v5_38_1_consumption_readiness_blocks_packet_missing_parent_ref():
    packet = _make_uphill_packet(parent_source_node_id="")

    contract = _make_contract(uphill_answer_packet=packet)

    assert contract.ready is False
    assert "missing_uphill_answer_immediate_parent_node_id" in (
        contract.blocking_flags
    )


def test_v5_38_1_consumption_readiness_is_contract_only():
    contract = _make_contract()

    assert contract.defines_uphill_answer_consumption_readiness_contract is True
    assert contract.uses_v5_37_uphill_answer_packet is True
    assert contract.requires_built_uphill_packet is True
    assert contract.requires_unconsumed_packet is True
    assert contract.requires_ready_for_parent_consumption is True
    assert contract.requires_child_source_ref is True
    assert contract.requires_immediate_parent_ref is True
    assert contract.requires_parent_question_ref is True
    assert contract.parent_consumption_handler_required_next is True

    assert contract.consumes_uphill_answer_at_parent is False
    assert contract.marks_parent_or_root_complete is False
    assert contract.marks_workflow_ready is False
    assert contract.builds_uphill_answer is False
    assert contract.creates_uphill_answer_packet is False
    assert contract.consumes_child_answers is False
    assert contract.completes_child_question_prerequisites is False
    assert contract.rolls_prerequisite_readiness is False


def test_v5_38_1_consumption_readiness_preserves_runtime_boundaries():
    contract = _make_contract()

    assert contract.mutates_agent_registry is False
    assert contract.mutates_workflow is False
    assert contract.mutates_node_metadata is False
    assert contract.creates_runtime_tasks is False
    assert contract.mutates_runtime_topology is False
    assert contract.mutates_objective_tree_structure is False
    assert contract.executes_runtime_step is False
    assert contract.runs_runtime_loop is False
    assert contract.recursive_execution_started is False
    assert contract.calls_live_provider is False
    assert contract.routes_or_controls_judgment is False
    assert contract.organic_growth_enabled is False


def test_v5_38_1_consumption_readiness_points_to_consumption_contract_next():
    contract = _make_contract()

    assert contract.metadata["next_milestone"] == (
        "V5.38.2 immediate parent uphill answer consumption contract"
    )


def run_all_tests():
    tests = [
        test_v5_38_1_consumption_readiness_builds_from_uphill_packet,
        test_v5_38_1_consumption_readiness_preserves_packet_refs,
        test_v5_38_1_consumption_readiness_preserves_child_parent_question_refs,
        test_v5_38_1_consumption_readiness_points_to_consume_uphill_step,
        test_v5_38_1_consumption_readiness_blocks_missing_packet,
        test_v5_38_1_consumption_readiness_blocks_non_uphill_packet,
        test_v5_38_1_consumption_readiness_blocks_packet_not_ready_for_parent,
        test_v5_38_1_consumption_readiness_blocks_already_consumed_packet,
        test_v5_38_1_consumption_readiness_blocks_packet_missing_parent_ref,
        test_v5_38_1_consumption_readiness_is_contract_only,
        test_v5_38_1_consumption_readiness_preserves_runtime_boundaries,
        test_v5_38_1_consumption_readiness_points_to_consumption_contract_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.38.1 uphill answer consumption readiness contract")


if __name__ == "__main__":
    run_all_tests()