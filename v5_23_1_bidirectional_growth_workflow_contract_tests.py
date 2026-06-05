from objective_agent_downhill_propagation_plan import (
    OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_KIND,
    OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_STATUS_PLANNED,
    OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION,
    ObjectiveAgentDownhillPropagationPlan,
    ObjectiveAgentPlannedDownhillChildQuestion,
)
from objective_agent_leaf_need_plan import (
    OBJECTIVE_AGENT_LEAF_NEED_PLAN_KIND,
    OBJECTIVE_AGENT_LEAF_NEED_PLAN_STATUS_PLANNED,
    OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION,
    ObjectiveAgentLeafNeedPlan,
    ObjectiveAgentPlannedLeafNeed,
)
from objective_agent_mixed_question_handling_plan import (
    OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_KIND,
    OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_STATUS_PLANNED,
    OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_VERSION,
    ObjectiveAgentHumanInputNeed,
    ObjectiveAgentMixedQuestionHandlingPlan,
)
from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_BLOCKED,
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
    OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_BLOCKED_CONTEXT,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_HUMAN_INPUT,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED,
    build_bidirectional_growth_workflow_unit_from_v522_plans,
    mark_bidirectional_workflow_prerequisite_complete,
    validate_bidirectional_growth_workflow_unit,
)


def _planned_child_question(index: int) -> ObjectiveAgentPlannedDownhillChildQuestion:
    return ObjectiveAgentPlannedDownhillChildQuestion(
        planned_question_id=f"planned_child_question_{index}",
        source_node_id="character_system",
        source_node_label="Character System",
        target_node_id=f"child_{index}",
        target_node_label=f"Child {index}",
        parent_question_id="question_root_to_character",
        parent_source_node_id="story_outline",
        parent_source_node_label="Story Outline",
        question_kind="clarification",
        question_text=f"What should Child {index} contribute?",
        reason="Need immediate child perspective before answering uphill.",
        requested_output="Return one bounded answer packet.",
        context_summary="Planned only; not routed yet.",
    )


def _child_question_plan() -> ObjectiveAgentDownhillPropagationPlan:
    planned_questions = [
        _planned_child_question(1),
        _planned_child_question(2),
    ]

    return ObjectiveAgentDownhillPropagationPlan(
        version=OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION,
        built=True,
        plan_id="child_question_plan_character_system",
        plan_kind=OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_KIND,
        status=OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_STATUS_PLANNED,
        tree_id="tree_story",
        source_node_id="character_system",
        source_node_label="Character System",
        source_agent_id="agent_character_system",
        parent_question_id="question_root_to_character",
        parent_source_node_id="story_outline",
        parent_source_node_label="Story Outline",
        parent_question_text="What character foundation is needed?",
        strategy_id="strategy_ask_child",
        strategy_decision="ask_child_question",
        immediate_child_count=2,
        planned_question_count=len(planned_questions),
        planned_questions=planned_questions,
        execute_required_later=True,
        routing_required_later=True,
        expected_answer_direction="uphill",
        built_at="2026-01-01T00:00:00+00:00",
    )


def _planned_leaf_need() -> ObjectiveAgentPlannedLeafNeed:
    return ObjectiveAgentPlannedLeafNeed(
        planned_leaf_id="planned_leaf_need_character_motive",
        source_node_id="character_system",
        source_node_label="Character System",
        parent_question_id="question_root_to_character",
        parent_source_node_id="story_outline",
        parent_source_node_label="Story Outline",
        leaf_summary="Need a bounded local motive sketch.",
        leaf_instruction="Draft a compact character motive artifact.",
        expected_artifact_kind="local_question_support_artifact",
        reason="Character System needs local support before answering uphill.",
        requested_output="Return a compact local artifact.",
        context_summary="Planned only; not realized as a leaf task yet.",
        execute_required_later=True,
        artifact_required_for_answer=True,
        expected_result_direction="local_then_uphill",
    )


def _leaf_need_plan() -> ObjectiveAgentLeafNeedPlan:
    planned_leaf_needs = [_planned_leaf_need()]

    return ObjectiveAgentLeafNeedPlan(
        version=OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION,
        built=True,
        plan_id="leaf_need_plan_character_system",
        plan_kind=OBJECTIVE_AGENT_LEAF_NEED_PLAN_KIND,
        status=OBJECTIVE_AGENT_LEAF_NEED_PLAN_STATUS_PLANNED,
        tree_id="tree_story",
        source_node_id="character_system",
        source_node_label="Character System",
        source_agent_id="agent_character_system",
        parent_question_id="question_root_to_character",
        parent_source_node_id="story_outline",
        parent_source_node_label="Story Outline",
        parent_question_text="What character foundation is needed?",
        strategy_id="strategy_spawn_leaf",
        strategy_decision="spawn_leaf_request",
        planned_leaf_count=len(planned_leaf_needs),
        planned_leaf_needs=planned_leaf_needs,
        execute_required_later=True,
        leaf_realization_required_later=True,
        expected_result_direction="local_then_uphill",
        built_at="2026-01-01T00:00:00+00:00",
    )


def _human_input_need() -> ObjectiveAgentHumanInputNeed:
    return ObjectiveAgentHumanInputNeed(
        human_need_id="human_need_tone_boundary",
        source_node_id="character_system",
        source_node_label="Character System",
        parent_question_id="question_root_to_character",
        parent_source_node_id="story_outline",
        parent_source_node_label="Story Outline",
        human_question="Clarify tone boundary later if Maintenance Mode is opened.",
        reason="Human clarification may improve quality later.",
        requested_output="Future maintenance clarification only.",
        context_summary="Visible need; not asked during V5.23.1 runtime.",
        answer_required_before_uphill_response=True,
        expected_result_direction="human_then_local_then_uphill",
    )


def _mixed_plan() -> ObjectiveAgentMixedQuestionHandlingPlan:
    child_plan = _child_question_plan()
    leaf_plan = _leaf_need_plan()
    human_need = _human_input_need()

    return ObjectiveAgentMixedQuestionHandlingPlan(
        version=OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_VERSION,
        built=True,
        plan_id="mixed_plan_character_system",
        plan_kind=OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_KIND,
        status=OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_STATUS_PLANNED,
        tree_id="tree_story",
        source_node_id="character_system",
        source_node_label="Character System",
        source_agent_id="agent_character_system",
        parent_question_id="question_root_to_character",
        parent_source_node_id="story_outline",
        parent_source_node_label="Story Outline",
        parent_question_text="What character foundation is needed?",
        include_child_questions=True,
        include_leaf_need=True,
        include_human_input=True,
        child_question_plan=child_plan,
        leaf_need_plan=leaf_plan,
        human_input_need=human_need,
        prerequisite_plan_count=3,
        planned_child_question_count=2,
        planned_leaf_need_count=1,
        planned_human_input_count=1,
        execute_required_later=True,
        all_prerequisites_required_before_answer=True,
        expected_result_direction="prerequisites_then_uphill",
        built_at="2026-01-01T00:00:00+00:00",
    )


def test_v5_23_1_workflow_contract_represents_mixed_prerequisites_without_execution():
    workflow = build_bidirectional_growth_workflow_unit_from_v522_plans(
        mixed_plan=_mixed_plan(),
        created_at="2026-01-01T00:00:00+00:00",
    )

    assert workflow.version == OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION
    assert workflow.built is True
    assert workflow.status == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING

    assert workflow.prerequisite_count == 4
    assert workflow.required_prerequisite_count == 4
    assert workflow.complete_prerequisite_count == 0
    assert workflow.pending_prerequisite_count == 4

    assert workflow.child_question_count == 2
    assert workflow.leaf_need_count == 1
    assert workflow.human_input_count == 1
    assert workflow.blocked_context_count == 0

    assert workflow.has_child_question_prerequisites is True
    assert workflow.has_leaf_need_prerequisites is True
    assert workflow.has_human_input_prerequisites is True

    assert workflow.ready_to_answer_uphill is False
    assert workflow.all_required_prerequisites_complete is False

    assert workflow.safe_pause_required is True
    assert workflow.one_layer_only is True

    assert workflow.mutates_objective_tree is False
    assert workflow.mutates_runtime_topology is False
    assert workflow.creates_runtime_tasks is False

    assert workflow.routes_questions is False
    assert workflow.realizes_leaves is False
    assert workflow.executes_leaves is False
    assert workflow.consumes_leaf_results is False
    assert workflow.builds_uphill_answer is False
    assert workflow.consumes_uphill_answer_at_parent is False
    assert workflow.asks_human_now is False


def test_v5_23_1_prerequisite_refs_preserve_types_and_pending_state():
    workflow = build_bidirectional_growth_workflow_unit_from_v522_plans(
        mixed_plan=_mixed_plan(),
        created_at="2026-01-01T00:00:00+00:00",
    )

    types = [ref.prerequisite_type for ref in workflow.prerequisite_refs]
    statuses = [ref.status for ref in workflow.prerequisite_refs]

    assert types.count(OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION) == 2
    assert types.count(OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED) == 1
    assert types.count(OBJECTIVE_AGENT_PREREQUISITE_TYPE_HUMAN_INPUT) == 1
    assert all(status == OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING for status in statuses)


def test_v5_23_1_human_need_is_visible_but_not_default_runtime_action():
    workflow = build_bidirectional_growth_workflow_unit_from_v522_plans(
        mixed_plan=_mixed_plan(),
        created_at="2026-01-01T00:00:00+00:00",
    )

    human_refs = [
        ref
        for ref in workflow.prerequisite_refs
        if ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_HUMAN_INPUT
    ]

    assert len(human_refs) == 1
    assert human_refs[0].human_input_deferred_to_maintenance is True
    assert human_refs[0].metadata["human_need_visible"] is True
    assert human_refs[0].metadata["ask_human_not_executed"] is True
    assert workflow.asks_human_now is False


def test_v5_23_1_readiness_turns_true_after_required_prerequisites_complete():
    workflow = build_bidirectional_growth_workflow_unit_from_v522_plans(
        child_question_plan=_child_question_plan(),
        leaf_need_plan=_leaf_need_plan(),
        created_at="2026-01-01T00:00:00+00:00",
    )

    assert workflow.prerequisite_count == 3
    assert workflow.ready_to_answer_uphill is False

    for ref in workflow.prerequisite_refs:
        workflow = mark_bidirectional_workflow_prerequisite_complete(
            workflow=workflow,
            prerequisite_id=ref.prerequisite_id,
            result_ref=f"completed_{ref.prerequisite_id}",
        )

    assert workflow.status == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY
    assert workflow.complete_prerequisite_count == 3
    assert workflow.pending_prerequisite_count == 0
    assert workflow.all_required_prerequisites_complete is True
    assert workflow.ready_to_answer_uphill is True

    assert all(
        ref.status == OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE
        for ref in workflow.prerequisite_refs
    )


def test_v5_23_1_blocked_context_prevents_uphill_answer_readiness():
    workflow = build_bidirectional_growth_workflow_unit_from_v522_plans(
        leaf_need_plan=_leaf_need_plan(),
        blocked_context_summary="Missing source canon for the requested answer.",
        created_at="2026-01-01T00:00:00+00:00",
    )

    assert workflow.status == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_BLOCKED
    assert workflow.ready_to_answer_uphill is False
    assert workflow.blocked_context_count == 1
    assert workflow.has_blocked_context_prerequisites is True

    blocked_refs = [
        ref
        for ref in workflow.prerequisite_refs
        if ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_BLOCKED_CONTEXT
    ]

    assert len(blocked_refs) == 1
    assert blocked_refs[0].blocked_context_summary == (
        "Missing source canon for the requested answer."
    )


def test_v5_23_1_validation_enforces_safe_pause_and_no_mutation_boundaries():
    workflow = build_bidirectional_growth_workflow_unit_from_v522_plans(
        mixed_plan=_mixed_plan(),
        created_at="2026-01-01T00:00:00+00:00",
    )

    validation = validate_bidirectional_growth_workflow_unit(workflow)

    assert validation.is_valid is True
    assert validation.safe_pause_required is True
    assert validation.one_layer_only is True
    assert validation.mutates_objective_tree is False
    assert validation.mutates_runtime_topology is False
    assert validation.creates_runtime_tasks is False
    assert validation.blocking_flags == []

if __name__ == "__main__":
    test_v5_23_1_workflow_contract_represents_mixed_prerequisites_without_execution()
    print("PASS: workflow_contract_represents_mixed_prerequisites_without_execution")

    test_v5_23_1_prerequisite_refs_preserve_types_and_pending_state()
    print("PASS: prerequisite_refs_preserve_types_and_pending_state")

    test_v5_23_1_human_need_is_visible_but_not_default_runtime_action()
    print("PASS: human_need_is_visible_but_not_default_runtime_action")

    test_v5_23_1_readiness_turns_true_after_required_prerequisites_complete()
    print("PASS: readiness_turns_true_after_required_prerequisites_complete")

    test_v5_23_1_blocked_context_prevents_uphill_answer_readiness()
    print("PASS: blocked_context_prevents_uphill_answer_readiness")

    test_v5_23_1_validation_enforces_safe_pause_and_no_mutation_boundaries()
    print("PASS: validation_enforces_safe_pause_and_no_mutation_boundaries")