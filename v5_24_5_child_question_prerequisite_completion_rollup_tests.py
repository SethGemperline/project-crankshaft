from __future__ import annotations

import inspect
from dataclasses import replace

from objective_agent_child_answer_consumption_runtime import (
    consume_child_answer_packets_at_asking_node,
)
from objective_agent_child_answer_packet_runtime import (
    build_child_answer_packets_for_pending_contexts,
)
from objective_agent_child_question_answer_context import (
    build_pending_child_question_answer_context_report,
)
from objective_agent_child_question_completion import (
    build_child_question_completion_contract_report,
)
from objective_agent_child_question_prerequisite_completion import (
    OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_STATUS_BLOCKED,
    OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_STATUS_READY,
    OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_VERSION,
    complete_child_question_prerequisites_from_consumed_answers,
    format_child_question_prerequisite_completion_result,
    objective_agent_child_question_prerequisite_completion_boundary_summary,
    validate_child_question_prerequisite_completion_inputs,
)
from objective_agent_child_question_route_execution import (
    execute_planned_child_question_routing_one_layer,
)
from objective_agent_downhill_propagation_plan import (
    build_downhill_propagation_plan_for_target_agent,
)
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_router import build_and_route_downhill_question
from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
    build_bidirectional_growth_workflow_unit_from_v522_plans,
)
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
    build_question_response_strategy_for_target_agent,
)
from objective_agent_registry import make_objective_agent_registry
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.24.5
# CHILD QUESTION PREREQUISITE COMPLETION ROLLUP TESTS
# ============================================================
#
# What this test proves:
# - V5.24.4 consumed child answers can complete child-question prerequisites.
# - The workflow readiness rebuilds after child-answer consumption.
# - Child-question prerequisites complete after asking-node consumption, not route.
# - The child-question path is now symmetrical with the leaf path.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No child routing in this runtime.
# - No child answer generation in this runtime.
# - No child answer packet building in this runtime.
# - No asking-node answer consumption in this runtime.
# - No leaf task creation/execution/consumption.
# - No original parent uphill answer generation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No Judgment routing/control.


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def child_ids_snapshot(tree) -> dict[str, list[str]]:
    return {
        node_id: list(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }


def prepare_consumed_child_answers_and_workflow():
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")
    antagonist = find_node_by_label(tree, "Antagonist / Opposition")
    supporting_cast = find_node_by_label(tree, "Supporting Cast")

    registry = make_objective_agent_registry()

    registry, build_result, route_result = build_and_route_downhill_question(
        tree=tree,
        registry=registry,
        source_node_id=story_outline.objective_node_id,
        target_node_id=character_system.objective_node_id,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_text=(
            "Ask child character nodes, consume their answers, then complete prerequisites."
        ),
        reason="V5.24.5 needs consumed child answers and a workflow.",
        requested_output="Complete child-question prerequisites after answer consumption.",
        context_summary="Character System should complete child-question prerequisites.",
        question_id="v5_24_5_child_prereq_completion_parent_question",
        created_at="2026-06-05T20:00:00+00:00",
        routed_at="2026-06-05T20:01:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_24_5_child_prereq_completion_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-05T20:02:00+00:00",
    )

    assert strategy_result.built is True
    assert strategy_result.strategy is not None

    plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_24_5_child_prereq_completion_parent_question",
        plan_id="v5_24_5_character_child_question_plan",
        built_at="2026-06-05T20:03:00+00:00",
    )

    assert plan_result.built is True
    assert plan_result.plan is not None
    assert plan_result.plan.planned_question_count == 3

    workflow = build_bidirectional_growth_workflow_unit_from_v522_plans(
        child_question_plan=plan_result.plan,
        workflow_id="v5_24_5_child_question_only_workflow",
        created_at="2026-06-05T20:04:00+00:00",
    )

    assert workflow.status == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING
    assert workflow.ready_to_answer_uphill is False
    assert workflow.child_question_count == 3
    assert workflow.pending_prerequisite_count == 3

    registry, route_execution_result = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=plan_result.plan,
        execution_id="v5_24_5_child_route_execution",
        preview_report_id="v5_24_5_child_route_preview",
        routed_at="2026-06-05T20:05:00+00:00",
    )

    assert route_execution_result.executed is True
    assert route_execution_result.routed_route_count == 3

    completion_report = build_child_question_completion_contract_report(
        tree=tree,
        registry=registry,
        route_execution_result=route_execution_result,
        report_id="v5_24_5_child_question_completion_contract",
    )

    assert completion_report.built is True

    answer_context_report = build_pending_child_question_answer_context_report(
        tree=tree,
        registry=registry,
        completion_report=completion_report,
        report_id="v5_24_5_pending_child_answer_context",
    )

    assert answer_context_report.built is True

    registry, child_answer_result = build_child_answer_packets_for_pending_contexts(
        tree=tree,
        registry=registry,
        answer_context_report=answer_context_report,
        result_id="v5_24_5_child_answer_packet_runtime",
        answer_packet_id_prefix="v5_24_5_child_answer_packet",
        built_at="2026-06-05T20:06:00+00:00",
        answered_at="2026-06-05T20:07:00+00:00",
    )

    assert child_answer_result.built is True
    assert child_answer_result.built_answer_count == 3

    registry, child_answer_consumption_result = consume_child_answer_packets_at_asking_node(
        tree=tree,
        registry=registry,
        child_answer_result=child_answer_result,
        result_id="v5_24_5_child_answer_consumption_runtime",
    )

    assert child_answer_consumption_result.consumed is True
    assert child_answer_consumption_result.consumed_answer_count == 3
    assert len(child_answer_consumption_result.prerequisite_ids_ready_for_completion) == 3

    return (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        workflow,
        route_execution_result,
        completion_report,
        answer_context_report,
        child_answer_result,
        child_answer_consumption_result,
    )


def test_child_question_prerequisite_completion_contract_exists() -> None:
    import objective_agent_child_question_prerequisite_completion

    source = inspect.getsource(objective_agent_child_question_prerequisite_completion)

    assert (
        OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_VERSION
        == "v5_24_5_child_question_prerequisite_completion_rollup"
    )
    assert "class ObjectiveAgentChildQuestionPrerequisiteCompletionRecord" in source
    assert "class ObjectiveAgentChildQuestionPrerequisiteCompletionResult" in source
    assert "def validate_child_question_prerequisite_completion_inputs" in source
    assert "def complete_child_question_prerequisites_from_consumed_answers" in source
    assert "def format_child_question_prerequisite_completion_result" in source
    assert "def objective_agent_child_question_prerequisite_completion_boundary_summary" in source

    print("PASS: child_question_prerequisite_completion_contract_exists")
    print()


def test_child_question_prerequisite_completion_boundary_summary_states_rollup_only_rules() -> None:
    summary = objective_agent_child_question_prerequisite_completion_boundary_summary()
    text = "\n".join(summary)

    assert "completes child-question prerequisites from consumed child answers" in text
    assert "reads V5.24.4 asking-node child-answer consumption results" in text
    assert "marks matching child-question workflow prerequisites complete" in text
    assert "rebuilds V5.23.1 workflow readiness" in text
    assert "routing alone is not final" in text
    assert "child answer packet build alone is not final" in text
    assert "completion event is asking-node consumption" in text
    assert "does not route child questions" in text
    assert "does not answer child questions" in text
    assert "does not build child answer packets" in text
    assert "does not consume child answers" in text
    assert "does not create leaf tasks" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: child_question_prerequisite_completion_boundary_summary_states_rollup_only_rules")
    print()


def test_validate_child_question_prerequisite_completion_inputs_accepts_consumed_child_answers() -> None:
    (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        workflow,
        route_execution_result,
        completion_report,
        answer_context_report,
        child_answer_result,
        child_answer_consumption_result,
    ) = prepare_consumed_child_answers_and_workflow()

    blockers = validate_child_question_prerequisite_completion_inputs(
        workflow=workflow,
        child_answer_consumption_result=child_answer_consumption_result,
    )

    assert blockers == []

    missing_result = validate_child_question_prerequisite_completion_inputs(
        workflow=workflow,
        child_answer_consumption_result=None,
    )

    assert "missing_child_answer_consumption_result" in missing_result

    print("PASS: validate_child_question_prerequisite_completion_inputs_accepts_consumed_child_answers")
    print()


def test_consumed_child_answers_complete_child_question_prerequisites_and_ready_workflow() -> None:
    (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        workflow,
        route_execution_result,
        completion_report,
        answer_context_report,
        child_answer_result,
        child_answer_consumption_result,
    ) = prepare_consumed_child_answers_and_workflow()

    structure_before = child_ids_snapshot(tree)

    result = complete_child_question_prerequisites_from_consumed_answers(
        workflow=workflow,
        child_answer_consumption_result=child_answer_consumption_result,
        result_id="v5_24_5_child_question_prerequisite_completion",
    )

    assert result.completed is True
    assert result.version == OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_VERSION
    assert result.status == OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_STATUS_READY
    assert result.result_id == "v5_24_5_child_question_prerequisite_completion"
    assert result.workflow_id == "v5_24_5_child_question_only_workflow"
    assert result.asking_node_label == "Character System"
    assert result.child_answer_consumption_result_id == (
        "v5_24_5_child_answer_consumption_runtime"
    )
    assert result.parent_question_id == "v5_24_5_child_prereq_completion_parent_question"
    assert result.source_route_execution_id == "v5_24_5_child_route_execution"

    assert result.child_question_prerequisite_count == 3
    assert result.consumed_child_answer_count == 3
    assert result.attempted_completion_count == 3
    assert result.completed_prerequisite_count == 3
    assert result.blocked_completion_count == 0
    assert len(result.completed_prerequisite_ids) == 3
    assert len(result.completion_records) == 3

    assert result.complete_prerequisite_count_before == 0
    assert result.complete_prerequisite_count_after == 3
    assert result.pending_prerequisite_count_before == 3
    assert result.pending_prerequisite_count_after == 0
    assert result.blocked_prerequisite_count_before == 0
    assert result.blocked_prerequisite_count_after == 0
    assert result.ready_to_answer_uphill_before is False
    assert result.ready_to_answer_uphill_after is True
    assert result.all_required_prerequisites_complete_after is True

    updated = result.updated_workflow

    assert updated is not None
    assert updated.status == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY
    assert updated.ready_to_answer_uphill is True
    assert updated.all_required_prerequisites_complete is True
    assert updated.complete_prerequisite_count == 3
    assert updated.pending_prerequisite_count == 0

    child_refs = [
        ref
        for ref in updated.prerequisite_refs
        if ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION
    ]

    assert len(child_refs) == 3
    assert all(ref.status == OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE for ref in child_refs)
    assert all(record.result_ref for record in result.completion_records)

    labels = [record.child_node_label for record in result.completion_records]
    assert "Protagonist" in labels
    assert "Antagonist / Opposition" in labels
    assert "Supporting Cast" in labels

    for record in result.completion_records:
        assert record.completion_attempted is True
        assert record.completed is True
        assert record.prerequisite_id in result.completed_prerequisite_ids
        assert record.planned_question_id
        assert record.routed_question_id
        assert record.child_node_label in labels
        assert record.asking_node_label == "Character System"
        assert record.answer_packet_id.startswith("v5_24_5_child_answer_packet_")
        assert record.status_before != OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE
        assert record.status_after == OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE
        assert record.result_ref == record.answer_packet_id
        assert record.source_consumption_ref == "v5_24_5_child_answer_consumption_runtime"
        assert record.blocking_flags == []

    # V5.24.5 intended mutation.
    assert result.marks_child_question_prerequisites_complete is True
    assert result.rolls_up_workflow_readiness is True

    # V5.24.5 protected boundaries.
    assert result.routes_child_questions is False
    assert result.answers_child_questions is False
    assert result.builds_child_answer_packets is False
    assert result.consumes_child_answers_at_asking_node is False
    assert result.creates_leaf_tasks is False
    assert result.executes_leaf_tasks is False
    assert result.consumes_leaf_results is False
    assert result.builds_original_parent_uphill_answer is False
    assert result.consumes_original_parent_uphill_answer is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False
    assert result.recursive_execution_started is False
    assert result.calls_live_provider is False
    assert result.judgment_control_enabled is False

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: consumed_child_answers_complete_child_question_prerequisites_and_ready_workflow")
    print(format_child_question_prerequisite_completion_result(result))
    print()


def test_child_question_prerequisite_completion_blocks_missing_consumption_result() -> None:
    (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        workflow,
        route_execution_result,
        completion_report,
        answer_context_report,
        child_answer_result,
        child_answer_consumption_result,
    ) = prepare_consumed_child_answers_and_workflow()

    result = complete_child_question_prerequisites_from_consumed_answers(
        workflow=workflow,
        child_answer_consumption_result=None,
        result_id="v5_24_5_missing_consumption_result",
    )

    assert result.completed is False
    assert result.status == OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_STATUS_BLOCKED
    assert "missing_child_answer_consumption_result" in result.blocking_flags
    assert result.marks_child_question_prerequisites_complete is False
    assert result.rolls_up_workflow_readiness is False

    print("PASS: child_question_prerequisite_completion_blocks_missing_consumption_result")
    print()


def test_child_question_prerequisite_completion_blocks_unconsumed_child_answers() -> None:
    (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        workflow,
        route_execution_result,
        completion_report,
        answer_context_report,
        child_answer_result,
        child_answer_consumption_result,
    ) = prepare_consumed_child_answers_and_workflow()

    unconsumed = replace(
        child_answer_consumption_result,
        consumed=False,
        status="child_answer_consumption_blocked",
    )

    result = complete_child_question_prerequisites_from_consumed_answers(
        workflow=workflow,
        child_answer_consumption_result=unconsumed,
        result_id="v5_24_5_unconsumed_child_answers",
    )

    assert result.completed is False
    assert result.status == OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_STATUS_BLOCKED
    assert "child_answer_consumption_result_not_consumed" in result.blocking_flags
    assert "child_answer_consumption_status_not_consumed" in result.blocking_flags
    assert result.marks_child_question_prerequisites_complete is False
    assert result.rolls_up_workflow_readiness is False

    print("PASS: child_question_prerequisite_completion_blocks_unconsumed_child_answers")
    print()


def test_child_question_prerequisite_completion_blocks_missing_workflow() -> None:
    result = complete_child_question_prerequisites_from_consumed_answers(
        workflow=None,
        child_answer_consumption_result=None,
        result_id="v5_24_5_missing_workflow",
    )

    assert result.completed is False
    assert result.status == OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_STATUS_BLOCKED
    assert "missing_bidirectional_workflow" in result.blocking_flags
    assert result.marks_child_question_prerequisites_complete is False
    assert result.rolls_up_workflow_readiness is False

    print("PASS: child_question_prerequisite_completion_blocks_missing_workflow")
    print()


if __name__ == "__main__":
    test_child_question_prerequisite_completion_contract_exists()
    test_child_question_prerequisite_completion_boundary_summary_states_rollup_only_rules()
    test_validate_child_question_prerequisite_completion_inputs_accepts_consumed_child_answers()
    test_consumed_child_answers_complete_child_question_prerequisites_and_ready_workflow()
    test_child_question_prerequisite_completion_blocks_missing_consumption_result()
    test_child_question_prerequisite_completion_blocks_unconsumed_child_answers()
    test_child_question_prerequisite_completion_blocks_missing_workflow()