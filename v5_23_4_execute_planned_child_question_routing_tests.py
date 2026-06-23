from __future__ import annotations

import inspect
from dataclasses import replace

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY, OBJECTIVE_AGENT_STATUS_READY
from objective_agent_child_question_route_execution import (
    OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_STATUS_BLOCKED,
    OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_STATUS_ROUTED,
    OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_VERSION,
    execute_planned_child_question_routing_one_layer,
    format_planned_child_question_routing_execution_result,
    objective_agent_child_question_route_execution_boundary_summary,
    validate_planned_child_question_routing_execution_inputs,
)
from objective_agent_downhill_propagation_plan import (
    OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION,
    build_downhill_propagation_plan_for_target_agent,
)
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_router import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION,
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
# PROJECT CRANKSHAFT V5.23.4
# EXECUTE PLANNED CHILD-QUESTION ROUTING TESTS
# ============================================================
#
# What this test proves:
# - A V5.22.2 planned child-question propagation plan can execute routing.
# - Planned child questions become pending downhill questions on immediate
#   child ObjectiveAgent states.
# - Execution is one-layer only and pauses before child answers/recursion.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No child answer generation.
# - No recursive child execution.
# - No leaf task creation.
# - No leaf task execution.
# - No uphill answer generation.
# - No parent answer consumption.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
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


def prepare_character_system_downhill_propagation_plan():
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
            "Ask immediate child character nodes what detail is needed before "
            "answering uphill."
        ),
        reason="V5.23.4 needs planned child-question routing execution.",
        requested_output="Execute planned child-question routing one layer down.",
        context_summary="Character System should route questions to immediate children.",
        question_id="v5_23_4_route_execution_parent_question",
        created_at="2026-06-05T15:40:00+00:00",
        routed_at="2026-06-05T15:41:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_4_route_execution_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-05T15:42:00+00:00",
    )

    assert strategy_result.built is True
    assert strategy_result.strategy is not None

    plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_4_route_execution_parent_question",
        plan_id="v5_23_4_character_system_child_question_plan",
        built_at="2026-06-05T15:43:00+00:00",
    )

    assert plan_result.built is True
    assert plan_result.plan is not None
    assert plan_result.plan.planned_question_count == 3

    return (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        plan_result.plan,
    )


def target_child_pending_question_counts(registry, *nodes) -> dict[str, int]:
    counts = {}

    for node in nodes:
        state = get_objective_agent_state_for_node(
            registry,
            node.objective_node_id,
        )

        counts[node.label] = len(get_pending_downhill_questions_from_state(state))

    return counts


def test_child_question_route_execution_contract_exists() -> None:
    import objective_agent_child_question_route_execution

    source = inspect.getsource(objective_agent_child_question_route_execution)

    assert (
        OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_VERSION
        == "v5_23_4_execute_planned_child_question_routing"
    )
    assert "class ObjectiveAgentPlannedChildQuestionRouteExecutionRecord" in source
    assert "class ObjectiveAgentPlannedChildQuestionRoutingExecutionResult" in source
    assert "def validate_planned_child_question_routing_execution_inputs" in source
    assert "def execute_planned_child_question_routing_one_layer" in source
    assert "def format_planned_child_question_routing_execution_result" in source
    assert "def objective_agent_child_question_route_execution_boundary_summary" in source

    print("PASS: child_question_route_execution_contract_exists")
    print()


def test_child_question_route_execution_boundary_summary_states_one_layer_rules() -> None:
    summary = objective_agent_child_question_route_execution_boundary_summary()
    text = "\n".join(summary)

    assert "executes planned child-question routing one layer down" in text
    assert "requires a V5.23.3 route preview before routing" in text
    assert "routes planned downhill question packets" in text
    assert "creates pending downhill question records" in text
    assert "records routed prerequisite refs" in text
    assert "does not answer child questions" in text
    assert "does not recursively execute child agents" in text
    assert "does not create leaf tasks" in text
    assert "does not execute leaf tasks" in text
    assert "does not build uphill answer packets" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: child_question_route_execution_boundary_summary_states_one_layer_rules")
    print()


def test_validate_planned_child_question_routing_execution_inputs_accepts_built_plan() -> None:
    (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        plan,
    ) = prepare_character_system_downhill_propagation_plan()

    blockers = validate_planned_child_question_routing_execution_inputs(
        tree=tree,
        registry=registry,
        plan=plan,
    )

    assert blockers == []

    invalid_version = replace(plan, version="wrong_version")

    assert "invalid_downhill_propagation_plan_version" in (
        validate_planned_child_question_routing_execution_inputs(
            tree=tree,
            registry=registry,
            plan=invalid_version,
        )
    )

    missing_registry = validate_planned_child_question_routing_execution_inputs(
        tree=tree,
        registry=None,
        plan=plan,
    )

    assert "missing_objective_agent_registry" in missing_registry

    print("PASS: validate_planned_child_question_routing_execution_inputs_accepts_built_plan")
    print()


def test_character_system_executes_three_planned_child_question_routes_one_layer() -> None:
    (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        plan,
    ) = prepare_character_system_downhill_propagation_plan()

    structure_before = child_ids_snapshot(tree)
    pending_before = target_child_pending_question_counts(
        registry,
        protagonist,
        antagonist,
        supporting_cast,
    )
    registry_state_count_before = len(registry.states_by_node_id)

    registry, result = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=plan,
        execution_id="v5_23_4_character_system_route_execution",
        preview_report_id="v5_23_4_character_system_route_preview_for_execution",
        routed_at="2026-06-05T15:44:00+00:00",
    )

    pending_after = target_child_pending_question_counts(
        registry,
        protagonist,
        antagonist,
        supporting_cast,
    )

    assert result.executed is True
    assert result.version == OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_VERSION
    assert result.status == OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_STATUS_ROUTED
    assert result.execution_id == "v5_23_4_character_system_route_execution"
    assert result.source_node_label == "Character System"
    assert result.plan_id == "v5_23_4_character_system_child_question_plan"
    assert result.plan_version == OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION
    assert result.parent_question_id == "v5_23_4_route_execution_parent_question"
    assert result.preview_built is True

    assert result.planned_question_count == 3
    assert result.attempted_route_count == 3
    assert result.routed_route_count == 3
    assert result.blocked_route_count == 0
    assert result.already_pending_count == 0
    assert len(result.routed_prerequisite_refs) == 3
    assert len(result.route_records) == 3

    assert result.registry_state_count_before == registry_state_count_before
    assert result.registry_state_count_after == registry_state_count_before + 3
    assert result.registry_valid is True

    assert pending_before == {
        "Protagonist": 0,
        "Antagonist / Opposition": 0,
        "Supporting Cast": 0,
    }
    assert pending_after == {
        "Protagonist": 1,
        "Antagonist / Opposition": 1,
        "Supporting Cast": 1,
    }

    for record in result.route_records:
        assert record.route_attempted is True
        assert record.routed is True
        assert record.question_id
        assert record.prerequisite_ref.startswith("planned_child_question:")
        assert record.target_agent_id
        assert record.target_state_updated is True
        assert record.target_pending_question_count == 1
        assert record.question_already_pending is False
        assert record.route_result is not None
        assert record.route_result.version == OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION
        assert record.blocking_flags == []

    for child in [protagonist, antagonist, supporting_cast]:
        state = get_objective_agent_state_for_node(
            registry,
            child.objective_node_id,
        )

        assert state is not None
        assert state.status == OBJECTIVE_AGENT_STATUS_READY
        assert state.metadata["needs_downhill_answer_cycle"] is True
        assert state.metadata["expected_answer_direction"] == "uphill"
        assert state.metadata["does_not_answer_question_yet"] is True
        assert state.metadata["does_not_create_runtime_task"] is True
        assert state.metadata["does_not_mutate_runtime_topology"] is True

        node_payload = child.metadata[OBJECTIVE_AGENT_METADATA_KEY]
        assert node_payload["downhill_question_router_version"] == (
            OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION
        )
        assert node_payload["needs_downhill_answer_cycle"] is True

    # V5.23.4 allowed mutation: target child ObjectiveAgent state.
    assert result.routes_questions is True
    assert result.mutates_target_child_state is True
    assert result.creates_pending_downhill_questions is True

    # V5.23.4 protected boundaries.
    assert result.answers_child_questions is False
    assert result.recursively_executes_children is False
    assert result.creates_leaf_tasks is False
    assert result.executes_leaf_tasks is False
    assert result.builds_uphill_answer is False
    assert result.consumes_uphill_answer_at_parent is False
    assert result.mutates_objective_tree is False
    assert result.mutates_runtime_topology is False
    assert result.creates_runtime_tasks is False
    assert result.calls_live_provider is False
    assert result.judgment_control_enabled is False

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: character_system_executes_three_planned_child_question_routes_one_layer")
    print(format_planned_child_question_routing_execution_result(result))
    print()


def test_planned_child_question_routing_execution_is_idempotent_for_same_plan() -> None:
    (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        plan,
    ) = prepare_character_system_downhill_propagation_plan()

    registry, first_result = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=plan,
        execution_id="v5_23_4_first_route_execution",
        routed_at="2026-06-05T15:45:00+00:00",
    )

    assert first_result.executed is True

    registry, second_result = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=plan,
        execution_id="v5_23_4_second_route_execution",
        routed_at="2026-06-05T15:46:00+00:00",
    )

    assert second_result.executed is True
    assert second_result.routed_route_count == 3
    assert second_result.already_pending_count == 3
    assert second_result.registry_state_count_after == second_result.registry_state_count_before

    pending_after = target_child_pending_question_counts(
        registry,
        protagonist,
        antagonist,
        supporting_cast,
    )

    assert pending_after == {
        "Protagonist": 1,
        "Antagonist / Opposition": 1,
        "Supporting Cast": 1,
    }

    for record in second_result.route_records:
        assert record.question_already_pending is True
        assert record.target_pending_question_count == 1

    print("PASS: planned_child_question_routing_execution_is_idempotent_for_same_plan")
    print()


def test_planned_child_question_routing_blocks_when_preview_is_invalid() -> None:
    (
        tree,
        registry,
        story_outline,
        character_system,
        protagonist,
        antagonist,
        supporting_cast,
        plan,
    ) = prepare_character_system_downhill_propagation_plan()

    changed_questions = list(plan.planned_questions)
    changed_questions[0] = replace(
        changed_questions[0],
        target_node_id=story_outline.objective_node_id,
        target_node_label="Story Outline",
    )

    invalid_plan = replace(
        plan,
        planned_questions=changed_questions,
    )

    pending_before = target_child_pending_question_counts(
        registry,
        protagonist,
        antagonist,
        supporting_cast,
    )

    registry, result = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=invalid_plan,
        execution_id="v5_23_4_invalid_preview_route_execution",
        routed_at="2026-06-05T15:47:00+00:00",
    )

    pending_after = target_child_pending_question_counts(
        registry,
        protagonist,
        antagonist,
        supporting_cast,
    )

    assert result.executed is False
    assert result.status == OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_STATUS_BLOCKED
    assert result.preview_built is False
    assert "target_not_current_immediate_child" in result.blocking_flags
    assert result.attempted_route_count == 0
    assert result.routed_route_count == 0
    assert result.routes_questions is False
    assert result.mutates_target_child_state is False
    assert pending_after == pending_before

    print("PASS: planned_child_question_routing_blocks_when_preview_is_invalid")
    print()


def test_planned_child_question_routing_blocks_missing_plan() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, result = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=None,
        execution_id="v5_23_4_missing_plan_route_execution",
    )

    assert result.executed is False
    assert result.status == OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_STATUS_BLOCKED
    assert "missing_downhill_propagation_plan" in result.blocking_flags
    assert result.routes_questions is False
    assert result.mutates_target_child_state is False
    assert result.creates_pending_downhill_questions is False

    print("PASS: planned_child_question_routing_blocks_missing_plan")
    print()


if __name__ == "__main__":
    test_child_question_route_execution_contract_exists()
    test_child_question_route_execution_boundary_summary_states_one_layer_rules()
    test_validate_planned_child_question_routing_execution_inputs_accepts_built_plan()
    test_character_system_executes_three_planned_child_question_routes_one_layer()
    test_planned_child_question_routing_execution_is_idempotent_for_same_plan()
    test_planned_child_question_routing_blocks_when_preview_is_invalid()
    test_planned_child_question_routing_blocks_missing_plan()