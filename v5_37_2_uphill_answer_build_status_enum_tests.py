from __future__ import annotations

from dataclasses import replace

from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
    ObjectiveAgentPrerequisiteRuntimeRef,
    build_bidirectional_growth_workflow_unit,
)
from objective_agent_uphill_answer_build_status import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_CONSUMED_AT_PARENT,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_NOT_READY,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_READY_TO_BUILD,
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_VERSION,
    OBJECTIVE_AGENT_UPHILL_ANSWER_READY_NEXT_STEP_TYPE,
    build_uphill_answer_build_status_record,
    is_pre_build_uphill_answer_status,
    is_valid_uphill_answer_build_status,
    normalize_uphill_answer_build_status,
    validate_uphill_answer_build_status_record,
)
from objective_agent_uphill_answer_readiness import (
    build_uphill_answer_readiness_contract,
)


def _make_ready_workflow():
    child_ref = ObjectiveAgentPrerequisiteRuntimeRef(
        prerequisite_id="prereq_child_question_v5_37_2_ready",
        prerequisite_type=OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
        status=OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
        owner_node_id="child_node",
        owner_node_label="Child Node",
        target_node_id="grandchild_node",
        target_node_label="Grandchild Node",
        routed_question_id="v5_37_2_answer_packet",
        source_planned_ref_id="v5_37_2_planned_question",
        expected_direction="downhill_then_uphill_answer",
        summary="Completed prerequisite for uphill answer build status.",
        created_at="2026-06-07T00:00:00+00:00",
    )

    return build_bidirectional_growth_workflow_unit(
        tree_id="v5_37_2_tree",
        source_node_id="child_node",
        source_node_label="Child Node",
        source_agent_id="objective_agent_child_node",
        parent_question_id="parent_question_v5_37_2",
        parent_source_node_id="parent_node",
        parent_source_node_label="Parent Node",
        parent_question_text="What did the child workstream conclude?",
        strategy_decision="answer_uphill_after_prerequisites",
        prerequisite_refs=[child_ref],
        workflow_id="v5_37_2_ready_workflow",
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
        "contract_id": "v5_37_2_uphill_answer_readiness_contract",
        "workflow": _make_ready_workflow(),
    }
    values.update(overrides)

    return build_uphill_answer_readiness_contract(**values)


def _make_status_record(**overrides):
    values = {
        "status_record_id": "v5_37_2_uphill_answer_build_status",
        "readiness_contract": _make_readiness_contract(),
    }
    values.update(overrides)

    return build_uphill_answer_build_status_record(**values)


def test_v5_37_2_status_enum_contains_expected_values():
    assert is_valid_uphill_answer_build_status(
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_NOT_READY
    )
    assert is_valid_uphill_answer_build_status(
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_READY_TO_BUILD
    )
    assert is_valid_uphill_answer_build_status(
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED
    )
    assert is_valid_uphill_answer_build_status(
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT
    )
    assert is_valid_uphill_answer_build_status(
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_CONSUMED_AT_PARENT
    )


def test_v5_37_2_pre_build_statuses_exclude_built_and_consumed():
    assert is_pre_build_uphill_answer_status(
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_NOT_READY
    )
    assert is_pre_build_uphill_answer_status(
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_READY_TO_BUILD
    )
    assert is_pre_build_uphill_answer_status(
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED
    )

    assert not is_pre_build_uphill_answer_status(
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BUILT
    )
    assert not is_pre_build_uphill_answer_status(
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_CONSUMED_AT_PARENT
    )


def test_v5_37_2_normalizes_unknown_status_to_blocked():
    assert normalize_uphill_answer_build_status("not_a_real_status") == (
        OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED
    )


def test_v5_37_2_build_status_record_builds_from_ready_contract():
    record = _make_status_record()
    validation = validate_uphill_answer_build_status_record(record)

    assert record.version == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_VERSION
    assert record.built is True
    assert record.status == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_READY_TO_BUILD
    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert record.ready_to_build_uphill_answer is True
    assert record.next_runtime_step_type == OBJECTIVE_AGENT_UPHILL_ANSWER_READY_NEXT_STEP_TYPE
    assert record.next_runtime_step_type == "answer_uphill"


def test_v5_37_2_status_record_preserves_readiness_refs():
    record = _make_status_record()

    assert record.source_readiness_contract_id == (
        "v5_37_2_uphill_answer_readiness_contract"
    )
    assert record.workflow_id == "v5_37_2_ready_workflow"
    assert record.tree_id == "v5_37_2_tree"
    assert record.source_node_id == "child_node"
    assert record.parent_question_id == "parent_question_v5_37_2"
    assert record.parent_source_node_id == "parent_node"


def test_v5_37_2_status_record_blocks_missing_readiness_contract():
    record = build_uphill_answer_build_status_record(
        status_record_id="v5_37_2_missing_readiness_status",
        readiness_contract=None,
    )
    validation = validate_uphill_answer_build_status_record(record)

    assert record.built is False
    assert record.status == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED
    assert validation.is_valid is False
    assert "missing_uphill_answer_readiness_contract" in record.blocking_flags


def test_v5_37_2_status_record_blocks_unready_readiness_contract():
    readiness = _make_readiness_contract(workflow=_make_pending_workflow())
    record = _make_status_record(readiness_contract=readiness)

    assert record.built is False
    assert record.status == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_STATUS_BLOCKED
    assert "uphill_answer_build_status_requires_ready_readiness_contract" in (
        record.blocking_flags
    )


def test_v5_37_2_status_record_blocks_readiness_that_already_builds_uphill():
    readiness = replace(
        _make_readiness_contract(),
        builds_uphill_answer=True,
    )
    record = _make_status_record(readiness_contract=readiness)

    assert record.built is False
    assert "readiness_contract_may_not_already_build_uphill_answer" in (
        record.blocking_flags
    )


def test_v5_37_2_status_record_is_pre_build_only():
    record = _make_status_record()

    assert record.defines_uphill_answer_build_status_enum is True
    assert record.uses_v5_37_1_readiness_contract is True
    assert record.records_pre_build_status_only is True
    assert record.build_requires_later_handler is True
    assert record.parent_consumption_requires_later_boundary is True

    assert record.builds_uphill_answer is False
    assert record.consumes_uphill_answer_at_parent is False
    assert record.marks_workflow_ready is False
    assert record.consumes_child_answers is False
    assert record.completes_child_question_prerequisites is False
    assert record.rolls_prerequisite_readiness is False


def test_v5_37_2_status_record_preserves_runtime_boundaries():
    record = _make_status_record()

    assert record.mutates_agent_registry is False
    assert record.mutates_workflow is False
    assert record.mutates_node_metadata is False
    assert record.creates_runtime_tasks is False
    assert record.mutates_runtime_topology is False
    assert record.mutates_objective_tree_structure is False
    assert record.executes_runtime_step is False
    assert record.runs_runtime_loop is False
    assert record.recursive_execution_started is False
    assert record.calls_live_provider is False
    assert record.routes_or_controls_judgment is False
    assert record.organic_growth_enabled is False


def test_v5_37_2_status_record_points_to_build_contract_next():
    record = _make_status_record()

    assert record.metadata["next_milestone"] == (
        "V5.37.3 uphill answer build contract"
    )


def run_all_tests():
    tests = [
        test_v5_37_2_status_enum_contains_expected_values,
        test_v5_37_2_pre_build_statuses_exclude_built_and_consumed,
        test_v5_37_2_normalizes_unknown_status_to_blocked,
        test_v5_37_2_build_status_record_builds_from_ready_contract,
        test_v5_37_2_status_record_preserves_readiness_refs,
        test_v5_37_2_status_record_blocks_missing_readiness_contract,
        test_v5_37_2_status_record_blocks_unready_readiness_contract,
        test_v5_37_2_status_record_blocks_readiness_that_already_builds_uphill,
        test_v5_37_2_status_record_is_pre_build_only,
        test_v5_37_2_status_record_preserves_runtime_boundaries,
        test_v5_37_2_status_record_points_to_build_contract_next,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.37.2 uphill answer build status enum")


if __name__ == "__main__":
    run_all_tests()