from __future__ import annotations

import inspect

from objective_agent_child_question_completion import (
    OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_STATUS_BLOCKED,
    OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_STATUS_READY,
    OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_VERSION,
    build_child_question_completion_contract_report,
    format_child_question_completion_contract_report,
    objective_agent_child_question_completion_boundary_summary,
    validate_child_question_completion_contract_inputs,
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
# PROJECT CRANKSHAFT V5.24.1
# CHILD QUESTION COMPLETION CONTRACT TESTS
# ============================================================
#
# What this test proves:
# - V5.23.4 routed planned child questions can become completion targets.
# - Each target maps back to the planned child-question prerequisite id.
# - Routing alone is not final prerequisite completion.
# - Child answer generation and parent consumption are deferred.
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


def prepare_character_system_routed_child_questions():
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
        reason="V5.24.1 needs routed planned child questions.",
        requested_output="Build child-question completion targets without answering.",
        context_summary="Character System should route child questions first.",
        question_id="v5_24_1_completion_contract_parent_question",
        created_at="2026-06-05T18:50:00+00:00",
        routed_at="2026-06-05T18:51:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_24_1_completion_contract_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-05T18:52:00+00:00",
    )

    assert strategy_result.built is True
    assert strategy_result.strategy is not None

    plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_24_1_completion_contract_parent_question",
        plan_id="v5_24_1_character_child_question_plan",
        built_at="2026-06-05T18:53:00+00:00",
    )

    assert plan_result.built is True
    assert plan_result.plan is not None
    assert plan_result.plan.planned_question_count == 3

    registry, route_execution_result = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=plan_result.plan,
        execution_id="v5_24_1_child_route_execution",
        preview_report_id="v5_24_1_child_route_preview",
        routed_at="2026-06-05T18:54:00+00:00",
    )

    assert route_execution_result.executed is True
    assert route_execution_result.routed_route_count == 3

    return (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        route_execution_result,
    )


def test_child_question_completion_contract_exists() -> None:
    import objective_agent_child_question_completion

    source = inspect.getsource(objective_agent_child_question_completion)

    assert (
        OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_VERSION
        == "v5_24_1_child_question_completion_contract"
    )
    assert "class ObjectiveAgentChildQuestionCompletionTarget" in source
    assert "class ObjectiveAgentChildQuestionCompletionContractReport" in source
    assert "def validate_child_question_completion_contract_inputs" in source
    assert "def build_child_question_completion_target" in source
    assert "def build_child_question_completion_contract_report" in source
    assert "def format_child_question_completion_contract_report" in source
    assert "def objective_agent_child_question_completion_boundary_summary" in source

    print("PASS: child_question_completion_contract_exists")
    print()


def test_child_question_completion_boundary_summary_states_contract_only_rules() -> None:
    summary = objective_agent_child_question_completion_boundary_summary()
    text = "\n".join(summary)

    assert "completion contract for routed planned child questions" in text
    assert "reads V5.23.4 child-question route execution results" in text
    assert "maps routed child questions back to prerequisite ids" in text
    assert "routing alone is not final" in text
    assert "completes only after the child answer is consumed" in text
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

    print("PASS: child_question_completion_boundary_summary_states_contract_only_rules")
    print()


def test_validate_child_question_completion_contract_inputs_accepts_route_execution() -> None:
    (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        route_execution_result,
    ) = prepare_character_system_routed_child_questions()

    blockers = validate_child_question_completion_contract_inputs(
        tree=tree,
        registry=registry,
        route_execution_result=route_execution_result,
    )

    assert blockers == []

    missing_result = validate_child_question_completion_contract_inputs(
        tree=tree,
        registry=registry,
        route_execution_result=None,
    )

    assert "missing_child_question_route_execution_result" in missing_result

    print("PASS: validate_child_question_completion_contract_inputs_accepts_route_execution")
    print()


def test_completion_contract_builds_three_targets_without_answering_or_completing() -> None:
    (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        route_execution_result,
    ) = prepare_character_system_routed_child_questions()

    structure_before = child_ids_snapshot(tree)
    registry_state_count_before = len(registry.states_by_node_id)

    report = build_child_question_completion_contract_report(
        tree=tree,
        registry=registry,
        route_execution_result=route_execution_result,
        report_id="v5_24_1_child_question_completion_contract",
    )

    assert report.built is True
    assert report.version == OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_VERSION
    assert report.status == OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_STATUS_READY
    assert report.report_id == "v5_24_1_child_question_completion_contract"
    assert report.asking_node_label == "Character System"
    assert report.parent_question_id == "v5_24_1_completion_contract_parent_question"
    assert report.source_route_execution_id == "v5_24_1_child_route_execution"

    assert report.routed_child_question_count == 3
    assert report.completion_target_count == 3
    assert report.blocked_completion_target_count == 0
    assert report.child_answer_required_count == 3
    assert report.parent_consumption_required_count == 3
    assert report.route_only_completion_count == 0
    assert len(report.completion_targets) == 3

    labels = [target.child_node_label for target in report.completion_targets]
    assert "Protagonist" in labels
    assert "Antagonist / Opposition" in labels
    assert "Supporting Cast" in labels

    for target in report.completion_targets:
        assert target.planned_question_id
        assert target.routed_question_id
        assert target.prerequisite_id == (
            f"prereq_child_question_{target.planned_question_id}"
        )
        assert target.routed_prerequisite_ref.startswith("planned_child_question:")
        assert target.child_question_is_routed is True
        assert target.child_question_pending_on_child is True
        assert target.child_is_current_immediate_child is True
        assert target.child_answer_required is True
        assert target.child_answer_packet_expected is True
        assert target.asking_node_consumption_required is True
        assert target.expected_child_answer_direction == "uphill"
        assert target.expected_completion_event == "asking_node_consumes_child_answer"
        assert target.expected_answer_packet_ref == (
            f"expected_child_answer_packet_for_{target.routed_question_id}"
        )
        assert target.expected_parent_consumption_ref == (
            f"expected_parent_consumption_for_{target.routed_question_id}"
        )
        assert target.route_execution_is_sufficient_for_completion is False
        assert target.would_mark_prerequisite_complete_now is False
        assert target.child_answer_generation_deferred is True
        assert target.parent_consumption_deferred is True
        assert target.readiness_rollup_deferred is True
        assert target.blocking_flags == []

    # V5.24.1 protected boundary: contract only.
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

    print("PASS: completion_contract_builds_three_targets_without_answering_or_completing")
    print(format_child_question_completion_contract_report(report))
    print()


def test_completion_contract_targets_match_pending_child_questions() -> None:
    (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        route_execution_result,
    ) = prepare_character_system_routed_child_questions()

    report = build_child_question_completion_contract_report(
        tree=tree,
        registry=registry,
        route_execution_result=route_execution_result,
        report_id="v5_24_1_pending_child_question_match_report",
    )

    assert report.built is True

    targets_by_child = {
        target.child_node_label: target
        for target in report.completion_targets
    }

    for child in [protagonist, antagonist, supporting_cast]:
        state = get_objective_agent_state_for_node(
            registry,
            child.objective_node_id,
        )

        assert state is not None

        pending_questions = get_pending_downhill_questions_from_state(state)
        pending_ids = [
            question.get("question_id", "")
            for question in pending_questions
        ]

        target = targets_by_child[child.label]

        assert target.routed_question_id in pending_ids
        assert target.child_question_pending_on_child is True
        assert state.metadata["needs_downhill_answer_cycle"] is True

    print("PASS: completion_contract_targets_match_pending_child_questions")
    print()


def test_completion_contract_blocks_if_child_question_is_not_pending_on_child() -> None:
    (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        route_execution_result,
    ) = prepare_character_system_routed_child_questions()

    empty_registry = make_objective_agent_registry()

    report = build_child_question_completion_contract_report(
        tree=tree,
        registry=empty_registry,
        route_execution_result=route_execution_result,
        report_id="v5_24_1_missing_pending_child_questions_report",
    )

    assert report.built is False
    assert report.status == OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_STATUS_BLOCKED
    assert report.completion_target_count == 3
    assert report.blocked_completion_target_count == 3
    assert any(
        flag.startswith("routed_question_not_pending_on_child:")
        for flag in report.blocking_flags
    )
    assert report.answers_child_questions is False
    assert report.builds_child_answer_packets is False
    assert report.consumes_child_answers_at_asking_node is False
    assert report.marks_prerequisites_complete is False

    print("PASS: completion_contract_blocks_if_child_question_is_not_pending_on_child")
    print()


def test_completion_contract_blocks_missing_route_execution_result() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    report = build_child_question_completion_contract_report(
        tree=tree,
        registry=registry,
        route_execution_result=None,
        report_id="v5_24_1_missing_route_execution_report",
    )

    assert report.built is False
    assert report.status == OBJECTIVE_AGENT_CHILD_QUESTION_COMPLETION_STATUS_BLOCKED
    assert "missing_child_question_route_execution_result" in report.blocking_flags
    assert report.answers_child_questions is False
    assert report.builds_child_answer_packets is False
    assert report.consumes_child_answers_at_asking_node is False
    assert report.marks_prerequisites_complete is False

    print("PASS: completion_contract_blocks_missing_route_execution_result")
    print()


if __name__ == "__main__":
    test_child_question_completion_contract_exists()
    test_child_question_completion_boundary_summary_states_contract_only_rules()
    test_validate_child_question_completion_contract_inputs_accepts_route_execution()
    test_completion_contract_builds_three_targets_without_answering_or_completing()
    test_completion_contract_targets_match_pending_child_questions()
    test_completion_contract_blocks_if_child_question_is_not_pending_on_child()
    test_completion_contract_blocks_missing_route_execution_result()