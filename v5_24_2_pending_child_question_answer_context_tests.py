from __future__ import annotations

import inspect

from objective_agent_child_question_answer_context import (
    OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_STATUS_READY,
    OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_VERSION,
    build_pending_child_question_answer_context_report,
    format_pending_child_question_answer_context_report,
    objective_agent_child_question_answer_context_boundary_summary,
    validate_pending_child_question_answer_context_inputs,
)
from objective_agent_child_question_completion import (
    build_child_question_completion_contract_report,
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
from objective_agent_downhill_question_router import (
    build_and_route_downhill_question,
    get_pending_downhill_questions_from_state,
)
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
    build_question_response_strategy_for_target_agent,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.24.2
# PENDING CHILD QUESTION ANSWER CONTEXT TESTS
# ============================================================
#
# What this test proves:
# - V5.24.1 completion targets can load real pending child questions.
# - Each child question becomes an answerable context.
# - The context preserves prerequisite linkage.
# - Child answer packet generation remains deferred.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No child answer generation.
# - No child answer packet building.
# - No parent/asking-node answer consumption.
# - No prerequisite completion mutation.
# - No workflow readiness rollup.
# - No leaf task creation/execution/consumption.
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


def prepare_child_question_completion_report():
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
            "Ask immediate child character nodes what they need to answer."
        ),
        reason="V5.24.2 needs routed planned child questions.",
        requested_output="Build pending answer contexts without answering.",
        context_summary="Character System should prepare child answer contexts.",
        question_id="v5_24_2_answer_context_parent_question",
        created_at="2026-06-05T19:00:00+00:00",
        routed_at="2026-06-05T19:01:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_24_2_answer_context_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-05T19:02:00+00:00",
    )

    assert strategy_result.built is True
    assert strategy_result.strategy is not None

    plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_24_2_answer_context_parent_question",
        plan_id="v5_24_2_character_child_question_plan",
        built_at="2026-06-05T19:03:00+00:00",
    )

    assert plan_result.built is True
    assert plan_result.plan is not None
    assert plan_result.plan.planned_question_count == 3

    registry, route_execution_result = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=plan_result.plan,
        execution_id="v5_24_2_child_route_execution",
        preview_report_id="v5_24_2_child_route_preview",
        routed_at="2026-06-05T19:04:00+00:00",
    )

    assert route_execution_result.executed is True
    assert route_execution_result.routed_route_count == 3

    completion_report = build_child_question_completion_contract_report(
        tree=tree,
        registry=registry,
        route_execution_result=route_execution_result,
        report_id="v5_24_2_child_question_completion_contract",
    )

    assert completion_report.built is True
    assert completion_report.completion_target_count == 3

    return (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        route_execution_result,
        completion_report,
    )


def test_child_question_answer_context_contract_exists() -> None:
    import objective_agent_child_question_answer_context

    source = inspect.getsource(objective_agent_child_question_answer_context)

    assert (
        OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_VERSION
        == "v5_24_2_pending_child_question_answer_context"
    )
    assert "class ObjectiveAgentPendingChildQuestionAnswerContext" in source
    assert "class ObjectiveAgentPendingChildQuestionAnswerContextReport" in source
    assert "def validate_pending_child_question_answer_context_inputs" in source
    assert "def build_pending_child_question_answer_context" in source
    assert "def build_pending_child_question_answer_context_report" in source
    assert "def format_pending_child_question_answer_context_report" in source
    assert "def objective_agent_child_question_answer_context_boundary_summary" in source

    print("PASS: child_question_answer_context_contract_exists")
    print()


def test_child_question_answer_context_boundary_summary_states_context_only_rules() -> None:
    summary = objective_agent_child_question_answer_context_boundary_summary()
    text = "\n".join(summary)

    assert "builds answer contexts for pending routed child questions" in text
    assert "reads V5.24.1 child-question completion targets" in text
    assert "loads the pending routed downhill question" in text
    assert "planned question id, routed question id, and prerequisite id" in text
    assert "next slice to build child answer packets" in text
    assert "does not answer child questions" in text
    assert "does not build child answer packets" in text
    assert "does not consume child answers" in text
    assert "does not mark workflow prerequisites complete" in text
    assert "does not roll up workflow readiness" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not start recursive execution" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: child_question_answer_context_boundary_summary_states_context_only_rules")
    print()


def test_validate_pending_child_question_answer_context_inputs_accepts_completion_report() -> None:
    (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        route_execution_result,
        completion_report,
    ) = prepare_child_question_completion_report()

    blockers = validate_pending_child_question_answer_context_inputs(
        tree=tree,
        registry=registry,
        completion_report=completion_report,
    )

    assert blockers == []

    missing_report = validate_pending_child_question_answer_context_inputs(
        tree=tree,
        registry=registry,
        completion_report=None,
    )

    assert "missing_child_question_completion_contract_report" in missing_report

    print("PASS: validate_pending_child_question_answer_context_inputs_accepts_completion_report")
    print()


def test_answer_context_report_builds_three_ready_child_contexts_without_answering() -> None:
    (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        route_execution_result,
        completion_report,
    ) = prepare_child_question_completion_report()

    structure_before = child_ids_snapshot(tree)
    registry_state_count_before = len(registry.states_by_node_id)

    report = build_pending_child_question_answer_context_report(
        tree=tree,
        registry=registry,
        completion_report=completion_report,
        report_id="v5_24_2_pending_child_question_answer_context",
    )

    assert report.built is True
    assert report.version == OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_VERSION
    assert report.status == OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_STATUS_READY
    assert report.report_id == "v5_24_2_pending_child_question_answer_context"
    assert report.asking_node_label == "Character System"
    assert report.completion_contract_report_id == (
        "v5_24_2_child_question_completion_contract"
    )
    assert report.source_route_execution_id == "v5_24_2_child_route_execution"
    assert report.parent_question_id == "v5_24_2_answer_context_parent_question"

    assert report.completion_target_count == 3
    assert report.answer_context_count == 3
    assert report.ready_answer_context_count == 3
    assert report.blocked_answer_context_count == 0
    assert len(report.answer_contexts) == 3

    labels = [context.child_node_label for context in report.answer_contexts]
    assert "Protagonist" in labels
    assert "Antagonist / Opposition" in labels
    assert "Supporting Cast" in labels

    for context in report.answer_contexts:
        assert context.planned_question_id
        assert context.routed_question_id
        assert context.prerequisite_id == (
            f"prereq_child_question_{context.planned_question_id}"
        )
        assert context.completion_target_id
        assert context.asking_node_label == "Character System"
        assert context.child_node_label in labels
        assert context.parent_question_id == "v5_24_2_answer_context_parent_question"
        assert context.routed_prerequisite_ref.startswith("planned_child_question:")
        assert context.source_route_execution_id == "v5_24_2_child_route_execution"
        assert context.question_kind == OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION
        assert context.question_text
        assert context.reason
        assert context.requested_output
        assert context.context_summary
        assert context.child_state_present is True
        assert context.pending_question_found is True
        assert context.child_needs_answer_cycle is True
        assert context.expected_answer_direction == "uphill"
        assert context.expected_answer_packet_ref == (
            f"expected_child_answer_packet_for_{context.routed_question_id}"
        )
        assert context.expected_parent_consumption_ref == (
            f"expected_parent_consumption_for_{context.routed_question_id}"
        )
        assert context.expected_completion_event == "asking_node_consumes_child_answer"
        assert context.ready_for_child_answer_packet is True
        assert context.answer_generation_deferred is True
        assert context.parent_consumption_deferred is True
        assert context.prerequisite_completion_deferred is True
        assert context.readiness_rollup_deferred is True
        assert context.route_execution_is_sufficient_for_completion is False
        assert context.would_mark_prerequisite_complete_now is False
        assert context.blocking_flags == []

    # V5.24.2 protected boundary: context only.
    assert report.answers_child_questions is False
    assert report.builds_child_answer_packets is False
    assert report.consumes_child_answers_at_asking_node is False
    assert report.marks_prerequisites_complete is False
    assert report.rolls_up_workflow_readiness is False
    assert report.creates_leaf_tasks is False
    assert report.executes_leaf_tasks is False
    assert report.consumes_leaf_results is False
    assert report.builds_original_parent_uphill_answer is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.recursive_execution_started is False
    assert report.calls_live_provider is False
    assert report.judgment_control_enabled is False

    assert child_ids_snapshot(tree) == structure_before
    assert len(registry.states_by_node_id) == registry_state_count_before

    print("PASS: answer_context_report_builds_three_ready_child_contexts_without_answering")
    print(format_pending_child_question_answer_context_report(report))
    print()


def test_answer_context_report_matches_child_pending_question_payloads() -> None:
    (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        route_execution_result,
        completion_report,
    ) = prepare_child_question_completion_report()

    report = build_pending_child_question_answer_context_report(
        tree=tree,
        registry=registry,
        completion_report=completion_report,
        report_id="v5_24_2_pending_payload_match_report",
    )

    assert report.built is True

    contexts_by_child = {
        context.child_node_label: context
        for context in report.answer_contexts
    }

    for child in [protagonist, antagonist, supporting_cast]:
        state = get_objective_agent_state_for_node(
            registry,
            child.objective_node_id,
        )

        assert state is not None

        pending_questions = get_pending_downhill_questions_from_state(state)
        pending_by_id = {
            question.get("question_id", ""): question
            for question in pending_questions
        }

        context = contexts_by_child[child.label]
        pending = pending_by_id[context.routed_question_id]

        assert context.question_text == pending["question_text"]
        assert context.reason == pending["reason"]
        assert context.requested_output == pending["requested_output"]
        assert context.context_summary == pending["context_summary"]
        assert context.pending_question_found is True
        assert state.metadata["needs_downhill_answer_cycle"] is True

    print("PASS: answer_context_report_matches_child_pending_question_payloads")
    print()


def test_answer_context_report_blocks_if_pending_questions_missing() -> None:
    (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        route_execution_result,
        completion_report,
    ) = prepare_child_question_completion_report()

    empty_registry = make_objective_agent_registry()

    report = build_pending_child_question_answer_context_report(
        tree=tree,
        registry=empty_registry,
        completion_report=completion_report,
        report_id="v5_24_2_missing_pending_answer_context_report",
    )

    assert report.built is False
    assert report.status == OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_STATUS_BLOCKED
    assert report.answer_context_count == 3
    assert report.ready_answer_context_count == 0
    assert report.blocked_answer_context_count == 3
    assert any(
        flag.startswith("missing_child_agent_state:")
        for flag in report.blocking_flags
    )
    assert any(
        flag.startswith("pending_child_question_not_found:")
        for flag in report.blocking_flags
    )
    assert report.answers_child_questions is False
    assert report.builds_child_answer_packets is False
    assert report.consumes_child_answers_at_asking_node is False
    assert report.marks_prerequisites_complete is False

    print("PASS: answer_context_report_blocks_if_pending_questions_missing")
    print()


def test_answer_context_report_blocks_missing_completion_report() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    report = build_pending_child_question_answer_context_report(
        tree=tree,
        registry=registry,
        completion_report=None,
        report_id="v5_24_2_missing_completion_report",
    )

    assert report.built is False
    assert report.status == OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_STATUS_BLOCKED
    assert "missing_child_question_completion_contract_report" in report.blocking_flags
    assert report.answers_child_questions is False
    assert report.builds_child_answer_packets is False
    assert report.consumes_child_answers_at_asking_node is False
    assert report.marks_prerequisites_complete is False

    print("PASS: answer_context_report_blocks_missing_completion_report")
    print()


if __name__ == "__main__":
    test_child_question_answer_context_contract_exists()
    test_child_question_answer_context_boundary_summary_states_context_only_rules()
    test_validate_pending_child_question_answer_context_inputs_accepts_completion_report()
    test_answer_context_report_builds_three_ready_child_contexts_without_answering()
    test_answer_context_report_matches_child_pending_question_payloads()
    test_answer_context_report_blocks_if_pending_questions_missing()
    test_answer_context_report_blocks_missing_completion_report()