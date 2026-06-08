from __future__ import annotations

from dataclasses import replace

from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
    ObjectiveAgentPrerequisiteRuntimeRef,
    build_bidirectional_growth_workflow_unit,
)
from objective_agent_uphill_answer_build import (
    DEFAULT_UPHILL_ANSWER_BUILD_CONTRACT_HOLDER_KEY,
    DEFAULT_UPHILL_ANSWER_BUILD_RESULT_HOLDER_KEY,
    DEFAULT_UPHILL_ANSWER_PACKET_HOLDER_KEY,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_ID,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT,
    build_uphill_answer_from_contract,
    make_uphill_answer_build_handler,
    validate_uphill_answer_build_result,
)
from objective_agent_uphill_answer_build_contract import (
    build_uphill_answer_build_contract,
)
from objective_agent_uphill_answer_build_status import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED,
    build_uphill_answer_build_status_record,
)
from objective_agent_uphill_answer_readiness import (
    build_uphill_answer_readiness_contract,
)


class RuntimeStepFixture:
    step_id = "v5_37_4_runtime_step"
    step_type = "answer_uphill"
    created_at = "2026-06-07T00:00:00+00:00"


def _make_ready_workflow():
    child_ref = ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id="prereq_child_question_v5_37_4_ready",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
        status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
        owner_node_id="child_node",
        owner_node_label="Child Node",
        target_node_id="grandchild_node",
        target_node_label="Grandchild Node",
        routed_question_id="v5_37_4_answer_packet",
        source_planned_ref_id="v5_37_4_planned_question",
        expected_direction="downhill_then_uphill_answer",
        summary="Completed prerequisite for uphill answer build handler.",
        created_at="2026-06-07T00:00:00+00:00",
    )

    return build_bidirectional_growth_workflow_unit(
        tree_id="v5_37_4_tree",
        source_node_id="child_node",
        source_node_label="Child Node",
        source_agent_id="objective_agent_child_node",
        parent_question_id="parent_question_v5_37_4",
        parent_source_node_id="parent_node",
        parent_source_node_label="Parent Node",
        parent_question_text="What did the child workstream conclude?",
        strategy_decision="answer_uphill_after_prerequisites",
        prerequisite_refs=[child_ref],
        workflow_id="v5_37_4_ready_workflow",
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_pending_workflow():
    workflow = _make_ready_workflow()

    return replace(
        workflow,
        status=OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
        ready_to_answer_uphill=False,
        all_required_prerequisites_complete=False,
        complete_prerequisite_count=0,
        pending_prerequisite_count=1,
    )


def _make_readiness_contract(**overrides):
    values = {
        "contract_id": "v5_37_4_uphill_answer_readiness_contract",
        "workflow": _make_ready_workflow(),
    }
    values.update(overrides)

    return build_uphill_answer_readiness_contract(**values)


def _make_status_record(**overrides):
    values = {
        "status_record_id": "v5_37_4_uphill_answer_build_status",
        "readiness_contract": _make_readiness_contract(),
    }
    values.update(overrides)

    return build_uphill_answer_build_status_record(**values)


def _make_build_contract(**overrides):
    values = {
        "contract_id": "v5_37_4_uphill_answer_build_contract",
        "build_status_record": _make_status_record(),
    }
    values.update(overrides)

    return build_uphill_answer_build_contract(**values)


def test_v5_37_4_build_handler_builds_packet_from_contract():
    result = build_uphill_answer_from_contract(
        contract=_make_build_contract(),
        result_id="v5_37_4_build_result",
    )
    validation = validate_uphill_answer_build_result(result)

    assert result.version == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_VERSION
    assert result.built is True
    assert result.status == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT
    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert result.answer_packet is not None
    assert result.answer_packet_id == "v5_37_4_uphill_answer_packet_v5_37_4_ready_workflow"


def test_v5_37_4_build_handler_packet_preserves_source_and_parent_refs():
    result = build_uphill_answer_from_contract(
        contract=_make_build_contract(),
        result_id="v5_37_4_refs_result",
    )
    packet = result.answer_packet

    assert packet is not None
    assert packet.workflow_id == "v5_37_4_ready_workflow"
    assert packet.tree_id == "v5_37_4_tree"

    assert packet.source_node_id == "child_node"
    assert packet.source_node_label == "Child Node"
    assert packet.source_agent_id == "objective_agent_child_node"

    assert packet.parent_question_id == "parent_question_v5_37_4"
    assert packet.parent_source_node_id == "parent_node"
    assert packet.parent_source_node_label == "Parent Node"
    assert packet.answer_direction == "uphill"


def test_v5_37_4_build_handler_blocks_missing_contract():
    result = build_uphill_answer_from_contract(
        contract=None,
        result_id="v5_37_4_missing_contract",
    )

    assert result.built is False
    assert "missing_uphill_answer_build_contract" in result.blocking_flags


def test_v5_37_4_build_handler_blocks_unready_contract():
    readiness = _make_readiness_contract(workflow=_make_pending_workflow())
    status_record = _make_status_record(readiness_contract=readiness)
    contract = _make_build_contract(build_status_record=status_record)

    result = build_uphill_answer_from_contract(
        contract=contract,
        result_id="v5_37_4_unready_contract",
    )

    assert result.built is False
    assert "uphill_answer_build_handler_requires_ready_contract" in (
        result.blocking_flags
    )


def test_v5_37_4_build_handler_blocks_contract_that_already_consumes_parent():
    contract = replace(
        _make_build_contract(),
        consumes_uphill_answer_at_parent=True,
    )

    result = build_uphill_answer_from_contract(
        contract=contract,
        result_id="v5_37_4_parent_consumption_contract",
    )

    assert result.built is False
    assert "source_contract_may_not_consume_at_parent" in result.blocking_flags


def test_v5_37_4_build_handler_stores_result_and_packet_in_holder():
    holder = {
        DEFAULT_UPHILL_ANSWER_BUILD_CONTRACT_HOLDER_KEY: _make_build_contract(),
    }

    handler = make_uphill_answer_build_handler(holder=holder)
    handler_result = handler(RuntimeStepFixture())

    assert handler_result.succeeded is True
    assert handler_result.handler_id == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_HANDLER_ID

    assert DEFAULT_UPHILL_ANSWER_BUILD_RESULT_HOLDER_KEY in holder
    assert DEFAULT_UPHILL_ANSWER_PACKET_HOLDER_KEY in holder

    result = holder[DEFAULT_UPHILL_ANSWER_BUILD_RESULT_HOLDER_KEY]
    packet = holder[DEFAULT_UPHILL_ANSWER_PACKET_HOLDER_KEY]

    assert result.built is True
    assert packet.packet_id == result.answer_packet_id

    assert handler_result.metadata["builds_uphill_answer"] is True
    assert handler_result.metadata["creates_uphill_answer_packet"] is True
    assert handler_result.metadata["packet_only_boundary"] is True


def test_v5_37_4_build_handler_is_packet_only_not_parent_consumption():
    result = build_uphill_answer_from_contract(
        contract=_make_build_contract(),
        result_id="v5_37_4_packet_only_result",
    )

    assert result.builds_uphill_answer is True
    assert result.creates_uphill_answer_packet is True
    assert result.packet_only_boundary is True
    assert result.parent_consumption_requires_later_boundary is True

    assert result.consumes_uphill_answer_at_parent is False
    assert result.marks_parent_or_root_complete is False
    assert result.marks_workflow_ready is False


def test_v5_37_4_build_handler_preserves_runtime_boundaries():
    result = build_uphill_answer_from_contract(
        contract=_make_build_contract(),
        result_id="v5_37_4_boundary_result",
    )

    assert result.consumes_child_answers is False
    assert result.completes_child_question_prerequisites is False
    assert result.rolls_prerequisite_readiness is False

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


def test_v5_37_4_build_handler_points_to_registry_adapter_next():
    result = build_uphill_answer_from_contract(
        contract=_make_build_contract(),
        result_id="v5_37_4_next_result",
    )

    assert result.metadata["next_milestone"] == (
        "V5.37.5 uphill answer build registry adapter"
    )


def run_all_tests():
    tests = [
        test_v5_37_4_build_handler_builds_packet_from_contract,
        test_v5_37_4_build_handler_packet_preserves_source_and_parent_refs,
        test_v5_37_4_build_handler_blocks_missing_contract,
        test_v5_37_4_build_handler_blocks_unready_contract,
        test_v5_37_4_build_handler_blocks_contract_that_already_consumes_parent,
        test_v5_37_4_build_handler_stores_result_and_packet_in_holder,
        test_v5_37_4_build_handler_is_packet_only_not_parent_consumption,
        test_v5_37_4_build_handler_preserves_runtime_boundaries,
        test_v5_37_4_build_handler_points_to_registry_adapter_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.37.4 uphill answer build handler")


if __name__ == "__main__":
    run_all_tests()