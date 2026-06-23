from __future__ import annotations

import inspect

from objective_agent_downhill_propagation_plan import (
    build_downhill_propagation_plan_for_target_agent,
)
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_router import build_and_route_downhill_question
from objective_agent_leaf_need_plan import build_leaf_need_plan_for_target_agent
from objective_agent_mixed_question_handling_plan import (
    build_mixed_question_handling_plan_for_target_agent,
)
from objective_agent_plan_inspector import (
    OBJECTIVE_AGENT_PLAN_INSPECTOR_STATUS_REPORTED,
    OBJECTIVE_AGENT_PLAN_INSPECTOR_VERSION,
    build_plan_inspection_report_from_v522_plans,
    format_objective_agent_plan_inspection_report,
    objective_agent_plan_inspector_boundary_summary,
)
from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
)
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
    build_question_response_strategy_for_target_agent,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    update_objective_agent_state_in_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.23.2
# PLAN INSPECTOR / REPORT LAYER TESTS
# ============================================================
#
# What this test proves:
# - V5.22/V5.23 plans can be inspected before execution.
# - The report layer exposes answer-from-state, planned child questions,
#   planned leaf needs, human needs, blocked context, and mixed prerequisites.
# - The report remains read-only and does not mutate ObjectiveTree,
#   RuntimeTopology, RuntimeTask state, leaf records, or human UI.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No planned question routing.
# - No leaf task creation.
# - No leaf task execution.
# - No leaf result consumption.
# - No answer generation.
# - No parent answer consumption.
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


def prepare_character_system_question():
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, build_result, route_result = build_and_route_downhill_question(
        tree=tree,
        registry=registry,
        source_node_id=story_outline.objective_node_id,
        target_node_id=character_system.objective_node_id,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_text=(
            "Before answering, inspect any child questions and local leaf work "
            "needed for the Character System."
        ),
        reason="V5.23.2 needs a visible plan inspection target.",
        requested_output="Inspect prerequisite plan before execution.",
        context_summary="This is a V5.23.2 plan inspector test.",
        question_id="v5_23_2_inspector_question",
        created_at="2026-06-05T15:00:00+00:00",
        routed_at="2026-06-05T15:01:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    return tree, registry, story_outline, character_system


def build_child_question_plan():
    tree, registry, story_outline, character_system = prepare_character_system_question()

    result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_2_inspector_question",
        plan_id="v5_23_2_child_question_plan",
        built_at="2026-06-05T15:02:00+00:00",
    )

    assert result.built is True
    assert result.plan is not None

    return tree, registry, story_outline, character_system, result.plan


def build_leaf_need_plan():
    tree, registry, story_outline, character_system = prepare_character_system_question()

    result = build_leaf_need_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_2_inspector_question",
        plan_id="v5_23_2_leaf_need_plan",
        built_at="2026-06-05T15:03:00+00:00",
    )

    assert result.built is True
    assert result.plan is not None

    return tree, registry, story_outline, character_system, result.plan


def build_mixed_plan():
    tree, registry, story_outline, character_system = prepare_character_system_question()

    result = build_mixed_question_handling_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_2_inspector_question",
        include_child_questions=True,
        include_leaf_need=True,
        include_human_input=True,
        plan_id="v5_23_2_mixed_plan",
        built_at="2026-06-05T15:04:00+00:00",
    )

    assert result.built is True
    assert result.plan is not None

    return tree, registry, story_outline, character_system, result.plan


def test_plan_inspector_contract_exists() -> None:
    import objective_agent_plan_inspector

    source = inspect.getsource(objective_agent_plan_inspector)

    assert (
        OBJECTIVE_AGENT_PLAN_INSPECTOR_VERSION
        == "v5_23_2_plan_inspector_report_layer"
    )
    assert "class ObjectiveAgentPlanInspectorLine" in source
    assert "class ObjectiveAgentPlanInspectionReport" in source
    assert "def build_plan_inspection_report_from_strategy" in source
    assert "def build_plan_inspection_report_from_workflow" in source
    assert "def build_plan_inspection_report_from_v522_plans" in source
    assert "def format_objective_agent_plan_inspection_report" in source
    assert "def objective_agent_plan_inspector_boundary_summary" in source

    print("PASS: plan_inspector_contract_exists")
    print()


def test_plan_inspector_boundary_summary_states_report_only_rules() -> None:
    summary = objective_agent_plan_inspector_boundary_summary()
    text = "\n".join(summary)

    assert "plan inspector and report layer" in text
    assert "answer_from_state" in text
    assert "child-question plans" in text
    assert "leaf-need plans" in text
    assert "human needs" in text
    assert "blocked context" in text
    assert "mixed prerequisites" in text
    assert "does not route planned child questions" in text
    assert "does not create or realize leaf task records" in text
    assert "does not execute leaf tasks" in text
    assert "does not ask the human through UI" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not start recursive execution" in text

    print("PASS: plan_inspector_boundary_summary_states_report_only_rules")
    print()


def test_plan_inspector_reports_child_question_plan_without_routing_it() -> None:
    tree, registry, story_outline, character_system, child_plan = (
        build_child_question_plan()
    )
    structure_before = child_ids_snapshot(tree)

    report = build_plan_inspection_report_from_v522_plans(
        child_question_plan=child_plan,
        workflow_id="v5_23_2_child_question_workflow",
        created_at="2026-06-05T15:05:00+00:00",
    )

    assert report.built is True
    assert report.version == OBJECTIVE_AGENT_PLAN_INSPECTOR_VERSION
    assert report.status == OBJECTIVE_AGENT_PLAN_INSPECTOR_STATUS_REPORTED
    assert report.source_node_label == "Character System"
    assert report.workflow_status == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING
    assert report.has_child_question_plan is True
    assert report.has_leaf_need_plan is False
    assert report.has_human_input_need is False
    assert report.has_mixed_prerequisites is False
    assert report.planned_child_question_count == 3
    assert report.prerequisite_count == 3
    assert report.pending_prerequisite_count == 3
    assert report.routes_questions is False
    assert report.realizes_leaves is False
    assert report.executes_leaves is False
    assert report.asks_human_now is False
    assert report.recursive_execution_started is False
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: plan_inspector_reports_child_question_plan_without_routing_it")
    print(format_objective_agent_plan_inspection_report(report))
    print()


def test_plan_inspector_reports_leaf_need_plan_without_realizing_leaf_task() -> None:
    tree, registry, story_outline, character_system, leaf_plan = build_leaf_need_plan()
    structure_before = child_ids_snapshot(tree)

    report = build_plan_inspection_report_from_v522_plans(
        leaf_need_plan=leaf_plan,
        workflow_id="v5_23_2_leaf_need_workflow",
        created_at="2026-06-05T15:06:00+00:00",
    )

    assert report.built is True
    assert report.has_child_question_plan is False
    assert report.has_leaf_need_plan is True
    assert report.has_human_input_need is False
    assert report.planned_leaf_need_count == 1
    assert report.prerequisite_count == 1
    assert report.pending_prerequisite_count == 1
    assert report.realizes_leaves is False
    assert report.executes_leaves is False
    assert report.creates_runtime_tasks is False
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: plan_inspector_reports_leaf_need_plan_without_realizing_leaf_task")
    print(format_objective_agent_plan_inspection_report(report))
    print()


def test_plan_inspector_reports_mixed_prerequisites_and_deferred_human_need() -> None:
    tree, registry, story_outline, character_system, mixed_plan = build_mixed_plan()
    structure_before = child_ids_snapshot(tree)

    report = build_plan_inspection_report_from_v522_plans(
        mixed_plan=mixed_plan,
        workflow_id="v5_23_2_mixed_workflow",
        created_at="2026-06-05T15:07:00+00:00",
    )

    assert report.built is True
    assert report.has_child_question_plan is True
    assert report.has_leaf_need_plan is True
    assert report.has_human_input_need is True
    assert report.has_mixed_prerequisites is True
    assert report.planned_child_question_count == 3
    assert report.planned_leaf_need_count == 1
    assert report.human_input_need_count == 1
    assert report.prerequisite_count == 5
    assert report.required_prerequisite_count == 5
    assert report.pending_prerequisite_count == 5
    assert report.asks_human_now is False
    assert report.routes_questions is False
    assert report.realizes_leaves is False
    assert report.recursive_execution_started is False
    assert child_ids_snapshot(tree) == structure_before

    human_lines = [
        line
        for line in report.inspection_lines
        if line.prerequisite_type == "human_input"
    ]

    assert len(human_lines) == 1
    assert human_lines[0].execution_deferred is True

    print("PASS: plan_inspector_reports_mixed_prerequisites_and_deferred_human_need")
    print(format_objective_agent_plan_inspection_report(report))
    print()


def test_plan_inspector_reports_blocked_context_without_fake_answer() -> None:
    tree, registry, story_outline, character_system, leaf_plan = build_leaf_need_plan()

    report = build_plan_inspection_report_from_v522_plans(
        leaf_need_plan=leaf_plan,
        blocked_context_summary="Missing canon needed before answering uphill.",
        workflow_id="v5_23_2_blocked_context_workflow",
        created_at="2026-06-05T15:08:00+00:00",
    )

    assert report.built is False
    assert report.has_blocked_context is True
    assert report.blocked_context_count == 1
    assert report.ready_to_answer_uphill is False
    assert report.builds_uphill_answer is False
    assert report.routes_questions is False
    assert report.realizes_leaves is False

    print("PASS: plan_inspector_reports_blocked_context_without_fake_answer")
    print(format_objective_agent_plan_inspection_report(report))
    print()


def test_plan_inspector_can_report_answer_from_state_strategy() -> None:
    from objective_agent_plan_inspector import build_plan_inspection_report_from_strategy

    tree, registry, story_outline, character_system = prepare_character_system_question()

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state is not None

    updated_state = state.__class__(
        **{
            **state.to_dict(),
            "local_state_summary": "Character System has enough state to answer.",
            "latest_agent_artifact_ref": "artifact_character_state_ready",
        }
    )

    registry = update_objective_agent_state_in_registry(
        registry=registry,
        state=updated_state,
    )

    result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_2_inspector_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE,
        built_at="2026-06-05T15:09:00+00:00",
    )

    assert result.built is True
    assert result.strategy is not None
    assert result.decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE

    report = build_plan_inspection_report_from_strategy(strategy=result.strategy)

    assert report.built is True
    assert report.can_answer_from_state is True
    assert report.ready_to_answer_uphill is True
    assert report.prerequisite_count == 0
    assert report.routes_questions is False
    assert report.realizes_leaves is False
    assert report.executes_leaves is False

    print("PASS: plan_inspector_can_report_answer_from_state_strategy")
    print(format_objective_agent_plan_inspection_report(report))
    print()


if __name__ == "__main__":
    test_plan_inspector_contract_exists()
    test_plan_inspector_boundary_summary_states_report_only_rules()
    test_plan_inspector_reports_child_question_plan_without_routing_it()
    test_plan_inspector_reports_leaf_need_plan_without_realizing_leaf_task()
    test_plan_inspector_reports_mixed_prerequisites_and_deferred_human_need()
    test_plan_inspector_reports_blocked_context_without_fake_answer()
    test_plan_inspector_can_report_answer_from_state_strategy()