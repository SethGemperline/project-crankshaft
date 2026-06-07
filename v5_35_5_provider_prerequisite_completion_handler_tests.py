from __future__ import annotations

from dataclasses import replace

from objective_agent_answer_shaped_artifact import build_answer_shaped_artifact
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
    consume_provider_child_answer_packet_at_parent,
)
from objective_agent_provider_prerequisite_completion_binding import (
    build_provider_prerequisite_completion_binding,
)
from objective_agent_provider_prerequisite_completion_handler import (
    DEFAULT_BIDIRECTIONAL_WORKFLOW_HOLDER_KEY,
    DEFAULT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_HOLDER_KEY,
    DEFAULT_PROVIDER_PREREQUISITE_COMPLETION_RESULT_HOLDER_KEY,
    DEFAULT_PROVIDER_UPDATED_WORKFLOW_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_ID,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_VERSION,
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_COMPLETE,
    complete_exact_provider_child_question_prerequisite,
    make_provider_prerequisite_completion_handler,
    validate_provider_prerequisite_completion_result,
)
from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED,
    ObjectiveAgentPrerequisiteRuntimeRef,
    build_bidirectional_growth_workflow_unit,
)
from objective_agent_registry import make_objective_agent_registry
from objective_tree import ObjectiveTree, ObjectiveTreeNode


class RuntimeStepFixture:
    step_id = "v5_35_5_runtime_step"
    step_type = "complete_child_question_prerequisite"
    created_at = "2026-06-07T00:00:00+00:00"


def _make_tree():
    parent = ObjectiveTreeNode(
        objective_node_id="parent_node",
        label="Parent Node",
        parent_objective_node_id=None,
        child_objective_node_ids=["child_node"],
        depth=0,
        status="active",
    )
    child = ObjectiveTreeNode(
        objective_node_id="child_node",
        label="Child Node",
        parent_objective_node_id="parent_node",
        child_objective_node_ids=[],
        depth=1,
        status="active",
    )

    return ObjectiveTree(
        tree_id="v5_35_5_tree",
        label="V5.35.5 Tree",
        root_objective_node_id="parent_node",
        nodes_by_id={
            "parent_node": parent,
            "child_node": child,
        },
    )


def _make_artifact():
    return build_answer_shaped_artifact(
        artifact_id="v5_35_5_answer_shaped_artifact",
        visible_material=make_provider_candidate_consumption_non_completion_visible_material_fixture(
            visible_material_id="v5_35_5_visible_provider_candidate"
        ),
    )


def _make_packet_contract():
    return build_provider_answer_packet_contract(
        contract_id="v5_35_5_answer_packet_contract",
        artifact=_make_artifact(),
        source_node_id="parent_node",
        source_node_label="Parent Node",
        target_node_id="child_node",
        target_node_label="Child Node",
        question_id="question_035_005",
        question_ref="routed_question_ref_035_005",
        question_text="What should the child answer for V5.35.5?",
        prerequisite_ref="prereq_child_question_v5_35_5_planned_question",
    )


def _make_answer_binding():
    return build_provider_answer_ref_binding(
        binding_id="v5_35_5_question_prerequisite_binding",
        contract=_make_packet_contract(),
        metadata={"tree_id": "v5_35_5_tree"},
    )


def _make_packet(binding=None):
    actual_binding = binding or _make_answer_binding()

    return build_provider_derived_child_answer_packet_from_binding(
        binding=actual_binding,
        answer_packet_id="v5_35_5_child_answer_packet",
        tree_id="v5_35_5_tree",
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_consumption_contract(binding=None, packet=None):
    actual_binding = binding or _make_answer_binding()
    actual_packet = packet or _make_packet(actual_binding)

    return build_provider_child_answer_consumption_contract(
        contract_id="v5_35_5_child_answer_consumption_contract",
        packet=actual_packet,
        binding=actual_binding,
    )


def _make_prerequisite_binding():
    return build_provider_prerequisite_completion_binding(
        binding_id="v5_35_5_specific_prerequisite_completion_binding",
        consumption_contract=_make_consumption_contract(),
    )


def _make_guard():
    return build_provider_child_answer_consumption_guard(
        guard_id="v5_35_5_consumption_guard",
        prerequisite_binding=_make_prerequisite_binding(),
        expected_tree_id="v5_35_5_tree",
        expected_parent_node_id="parent_node",
        expected_child_node_id="child_node",
        expected_question_ref="routed_question_ref_035_005",
        expected_prerequisite_ref="prereq_child_question_v5_35_5_planned_question",
    )


def _make_workflow():
    child_ref = ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id="prereq_child_question_v5_35_5_planned_question",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
        status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
        owner_node_id="parent_node",
        owner_node_label="Parent Node",
        target_node_id="child_node",
        target_node_label="Child Node",
        source_planned_ref_id="v5_35_5_planned_question",
        expected_direction="downhill_then_uphill_answer",
        summary="Provider child-answer prerequisite.",
        created_at="2026-06-07T00:00:00+00:00",
    )
    leaf_ref = ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id="prereq_leaf_need_v5_35_5_other_need",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED,
        status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
        owner_node_id="parent_node",
        owner_node_label="Parent Node",
        summary="Keep workflow pending so V5.35.5 cannot imply full readiness.",
        required_before_uphill_answer=True,
        created_at="2026-06-07T00:00:00+00:00",
    )

    return build_bidirectional_growth_workflow_unit(
        tree_id="v5_35_5_tree",
        source_node_id="parent_node",
        source_node_label="Parent Node",
        source_agent_id="objective_agent_parent_node",
        parent_question_id="root_question",
        parent_source_node_id="root_node",
        parent_source_node_label="Root Node",
        parent_question_text="Original parent question.",
        strategy_decision="ask_child_question",
        prerequisite_refs=[child_ref, leaf_ref],
        workflow_id="v5_35_5_workflow",
        created_at="2026-06-07T00:00:00+00:00",
    )


def _make_consumption_result():
    return consume_provider_child_answer_packet_at_parent(
        tree=_make_tree(),
        registry=make_objective_agent_registry(),
        guard=_make_guard(),
        packet=_make_packet(),
        result_id="v5_35_5_provider_child_answer_consumption",
        consumed_at="2026-06-07T00:00:00+00:00",
    )


def test_v5_35_5_completes_exact_bound_prerequisite():
    result = complete_exact_provider_child_question_prerequisite(
        workflow=_make_workflow(),
        binding=_make_prerequisite_binding(),
        consumption_result=_make_consumption_result(),
        result_id="v5_35_5_exact_completion",
    )
    validation = validate_provider_prerequisite_completion_result(result)

    assert result.version == OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_VERSION
    assert result.completed is True
    assert result.status == OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_STATUS_COMPLETE
    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert result.completed_prerequisite_count == 1
    assert result.completed_prerequisite_ids == [
        "prereq_child_question_v5_35_5_planned_question"
    ]


def test_v5_35_5_completion_updates_workflow_prerequisite_ref_only():
    result = complete_exact_provider_child_question_prerequisite(
        workflow=_make_workflow(),
        binding=_make_prerequisite_binding(),
        consumption_result=_make_consumption_result(),
        result_id="v5_35_5_workflow_update",
    )

    assert result.updated_workflow is not None
    assert result.complete_prerequisite_count_before == 0
    assert result.complete_prerequisite_count_after == 1
    assert result.pending_prerequisite_count_before == 2
    assert result.pending_prerequisite_count_after == 1
    assert result.workflow_status_after == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING

    refs_by_id = {
        ref.prerequisite_id: ref
        for ref in result.updated_workflow.prerequisite_refs
    }

    assert refs_by_id[
        "prereq_child_question_v5_35_5_planned_question"
    ].status == OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE
    assert refs_by_id[
        "prereq_leaf_need_v5_35_5_other_need"
    ].status == OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING


def test_v5_35_5_completion_record_preserves_packet_question_and_consumption_refs():
    result = complete_exact_provider_child_question_prerequisite(
        workflow=_make_workflow(),
        binding=_make_prerequisite_binding(),
        consumption_result=_make_consumption_result(),
        result_id="v5_35_5_record_refs",
    )

    record = result.completion_record

    assert record is not None
    assert record.completed is True
    assert record.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION
    assert record.packet_id == "v5_35_5_child_answer_packet"
    assert record.question_id == "question_035_005"
    assert record.question_ref == "routed_question_ref_035_005"
    assert record.prerequisite_ref == "prereq_child_question_v5_35_5_planned_question"
    assert record.source_consumption_result_id == "v5_35_5_provider_child_answer_consumption"


def test_v5_35_5_handler_stores_result_and_updated_workflow():
    holder = {
        DEFAULT_BIDIRECTIONAL_WORKFLOW_HOLDER_KEY: _make_workflow(),
        DEFAULT_PROVIDER_PREREQUISITE_COMPLETION_BINDING_HOLDER_KEY: (
            _make_prerequisite_binding()
        ),
        DEFAULT_PROVIDER_CHILD_ANSWER_CONSUMPTION_RESULT_HOLDER_KEY: (
            _make_consumption_result()
        ),
    }

    handler = make_provider_prerequisite_completion_handler(holder=holder)
    handler_result = handler(RuntimeStepFixture())

    assert handler_result.succeeded is True
    assert handler_result.handler_id == OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_COMPLETION_HANDLER_ID
    assert DEFAULT_PROVIDER_PREREQUISITE_COMPLETION_RESULT_HOLDER_KEY in holder
    assert DEFAULT_PROVIDER_UPDATED_WORKFLOW_HOLDER_KEY in holder

    result = holder[DEFAULT_PROVIDER_PREREQUISITE_COMPLETION_RESULT_HOLDER_KEY]

    assert result.completed is True
    assert handler_result.metadata["completed_prerequisite_ids"] == [
        "prereq_child_question_v5_35_5_planned_question"
    ]
    assert handler_result.metadata["consumes_child_answers"] is False
    assert handler_result.metadata["rolls_prerequisite_readiness"] is False


def test_v5_35_5_blocks_missing_workflow():
    result = complete_exact_provider_child_question_prerequisite(
        workflow=None,
        binding=_make_prerequisite_binding(),
        consumption_result=_make_consumption_result(),
        result_id="v5_35_5_missing_workflow",
    )

    assert result.completed is False
    assert "missing_bidirectional_workflow" in result.blocking_flags


def test_v5_35_5_blocks_unconsumed_provider_result():
    consumption = replace(
        _make_consumption_result(),
        consumed=False,
        status="provider_child_answer_consumption_blocked",
    )

    result = complete_exact_provider_child_question_prerequisite(
        workflow=_make_workflow(),
        binding=_make_prerequisite_binding(),
        consumption_result=consumption,
        result_id="v5_35_5_unconsumed_result",
    )

    assert result.completed is False
    assert "provider_child_answer_consumption_result_not_consumed" in (
        result.blocking_flags
    )


def test_v5_35_5_blocks_wrong_consumption_packet_ref():
    consumption = replace(
        _make_consumption_result(),
        packet_id="wrong_packet",
    )

    result = complete_exact_provider_child_question_prerequisite(
        workflow=_make_workflow(),
        binding=_make_prerequisite_binding(),
        consumption_result=consumption,
        result_id="v5_35_5_wrong_packet",
    )

    assert result.completed is False
    assert "provider_prerequisite_completion_consumption_mismatch_packet_id" in (
        result.blocking_flags
    )


def test_v5_35_5_blocks_missing_target_prerequisite():
    workflow = replace(
        _make_workflow(),
        prerequisite_refs=[
            ref
            for ref in _make_workflow().prerequisite_refs
            if ref.prerequisite_id != "prereq_child_question_v5_35_5_planned_question"
        ],
    )

    result = complete_exact_provider_child_question_prerequisite(
        workflow=workflow,
        binding=_make_prerequisite_binding(),
        consumption_result=_make_consumption_result(),
        result_id="v5_35_5_missing_target",
    )

    assert result.completed is False
    assert "provider_prerequisite_completion_target_not_in_workflow" in (
        result.blocking_flags
    )


def test_v5_35_5_does_not_consume_or_roll_readiness_or_build_uphill():
    result = complete_exact_provider_child_question_prerequisite(
        workflow=_make_workflow(),
        binding=_make_prerequisite_binding(),
        consumption_result=_make_consumption_result(),
        result_id="v5_35_5_boundary",
    )

    assert result.completed is True
    assert result.completes_child_question_prerequisites is True

    assert result.consumes_child_answers is False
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


def test_v5_35_5_points_to_trace_matrix_next():
    result = complete_exact_provider_child_question_prerequisite(
        workflow=_make_workflow(),
        binding=_make_prerequisite_binding(),
        consumption_result=_make_consumption_result(),
        result_id="v5_35_5_next",
    )

    assert result.metadata["next_milestone"] == (
        "V5.35.6 consumption and completion trace matrix"
    )


def run_all_tests():
    tests = [
        test_v5_35_5_completes_exact_bound_prerequisite,
        test_v5_35_5_completion_updates_workflow_prerequisite_ref_only,
        test_v5_35_5_completion_record_preserves_packet_question_and_consumption_refs,
        test_v5_35_5_handler_stores_result_and_updated_workflow,
        test_v5_35_5_blocks_missing_workflow,
        test_v5_35_5_blocks_unconsumed_provider_result,
        test_v5_35_5_blocks_wrong_consumption_packet_ref,
        test_v5_35_5_blocks_missing_target_prerequisite,
        test_v5_35_5_does_not_consume_or_roll_readiness_or_build_uphill,
        test_v5_35_5_points_to_trace_matrix_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.35.5 provider prerequisite completion handler")


if __name__ == "__main__":
    run_all_tests()