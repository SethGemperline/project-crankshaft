from __future__ import annotations

import inspect
from dataclasses import replace

from objective_agent_child_question_route_preview import (
    OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_STATUS_BLOCKED,
    OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_STATUS_READY,
    OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_VERSION,
    build_planned_child_question_route_preview_report,
    format_planned_child_question_route_preview_report,
    objective_agent_child_question_route_preview_boundary_summary,
    validate_downhill_propagation_plan_for_route_preview,
)
from objective_agent_downhill_propagation_plan import (
    OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION,
    build_downhill_propagation_plan_for_target_agent,
)
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_router import (
    get_pending_downhill_questions_from_state,
    build_and_route_downhill_question,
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
# PROJECT CRANKSHAFT V5.23.3
# PLANNED CHILD-QUESTION ROUTE PREVIEW TESTS
# ============================================================
#
# What this test proves:
# - A V5.22.2 downhill propagation plan can be previewed before routing.
# - The preview reports exactly which immediate child questions would route.
# - The preview validates planned packets and current immediate-child targets.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No planned question routing.
# - No target child state mutation.
# - No pending downhill question records created on target children.
# - No child answer generation.
# - No leaf task creation.
# - No leaf task execution.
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
        reason="V5.23.3 needs a planned child-question routing preview.",
        requested_output="Preview the planned child-question routing.",
        context_summary="Character System should inspect its immediate child routes.",
        question_id="v5_23_3_route_preview_parent_question",
        created_at="2026-06-05T15:20:00+00:00",
        routed_at="2026-06-05T15:21:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_3_route_preview_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-05T15:22:00+00:00",
    )

    assert strategy_result.built is True
    assert strategy_result.strategy is not None

    plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_3_route_preview_parent_question",
        plan_id="v5_23_3_character_system_child_question_plan",
        built_at="2026-06-05T15:23:00+00:00",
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


def test_child_question_route_preview_contract_exists() -> None:
    import objective_agent_child_question_route_preview

    source = inspect.getsource(objective_agent_child_question_route_preview)

    assert (
        OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_VERSION
        == "v5_23_3_planned_child_question_route_preview"
    )
    assert "class ObjectiveAgentPlannedChildQuestionRoutePreview" in source
    assert "class ObjectiveAgentChildQuestionRoutePreviewReport" in source
    assert "def validate_downhill_propagation_plan_for_route_preview" in source
    assert "def build_planned_child_question_route_preview" in source
    assert "def build_planned_child_question_route_preview_report" in source
    assert "def format_planned_child_question_route_preview_report" in source
    assert "def objective_agent_child_question_route_preview_boundary_summary" in source

    print("PASS: child_question_route_preview_contract_exists")
    print()


def test_child_question_route_preview_boundary_summary_states_preview_only_rules() -> None:
    summary = objective_agent_child_question_route_preview_boundary_summary()
    text = "\n".join(summary)

    assert "previews planned child-question routing" in text
    assert "reads V5.22.2 downhill propagation plans" in text
    assert "which immediate child questions would be routed" in text
    assert "does not route planned child questions" in text
    assert "does not mutate target child ObjectiveAgent state" in text
    assert "does not create pending downhill question records" in text
    assert "does not generate child answers" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not start recursive execution" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: child_question_route_preview_boundary_summary_states_preview_only_rules")
    print()


def test_validate_downhill_propagation_plan_for_route_preview_accepts_built_plan() -> None:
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

    blockers = validate_downhill_propagation_plan_for_route_preview(
        tree=tree,
        plan=plan,
    )

    assert blockers == []

    invalid_version = replace(
        plan,
        version="wrong_version",
    )

    assert "invalid_downhill_propagation_plan_version" in (
        validate_downhill_propagation_plan_for_route_preview(
            tree=tree,
            plan=invalid_version,
        )
    )

    not_built = replace(
        plan,
        built=False,
    )

    assert "downhill_propagation_plan_not_built" in (
        validate_downhill_propagation_plan_for_route_preview(
            tree=tree,
            plan=not_built,
        )
    )

    print("PASS: validate_downhill_propagation_plan_for_route_preview_accepts_built_plan")
    print()


def test_character_system_previews_three_child_question_routes_without_routing() -> None:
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

    report = build_planned_child_question_route_preview_report(
        tree=tree,
        plan=plan,
        preview_report_id="v5_23_3_character_route_preview",
    )

    pending_after = target_child_pending_question_counts(
        registry,
        protagonist,
        antagonist,
        supporting_cast,
    )

    assert report.built is True
    assert report.version == OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_VERSION
    assert report.status == OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_STATUS_READY
    assert report.preview_report_id == "v5_23_3_character_route_preview"
    assert report.source_node_label == "Character System"
    assert report.plan_id == "v5_23_3_character_system_child_question_plan"
    assert report.plan_version == OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION
    assert report.parent_question_id == "v5_23_3_route_preview_parent_question"
    assert report.strategy_decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION

    assert report.planned_question_count == 3
    assert report.previewed_route_count == 3
    assert report.blocked_route_count == 0
    assert len(report.route_previews) == 3

    labels = [preview.target_node_label for preview in report.route_previews]
    assert "Protagonist" in labels
    assert "Antagonist / Opposition" in labels
    assert "Supporting Cast" in labels

    for preview in report.route_previews:
        assert preview.planned_packet_present is True
        assert preview.planned_packet_valid_for_routing is True
        assert preview.target_is_current_immediate_child is True
        assert preview.would_route is True
        assert preview.would_create_pending_downhill_question is True
        assert preview.route_execution_deferred is True
        assert preview.expected_answer_direction == "uphill"
        assert preview.blocking_flags == []

    # V5.23.3 boundary: preview does not route or mutate.
    assert report.routes_questions is False
    assert report.mutates_target_child_state is False
    assert report.creates_pending_downhill_questions is False
    assert report.mutates_objective_tree is False
    assert report.mutates_runtime_topology is False
    assert report.creates_runtime_tasks is False
    assert report.recursive_execution_started is False

    assert child_ids_snapshot(tree) == structure_before
    assert pending_after == pending_before
    assert len(registry.states_by_node_id) == registry_state_count_before

    print("PASS: character_system_previews_three_child_question_routes_without_routing")
    print(format_planned_child_question_route_preview_report(report))
    print()


def test_route_preview_blocks_when_target_is_no_longer_immediate_child() -> None:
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
    changed_question = replace(
        changed_questions[0],
        target_node_id=story_outline.objective_node_id,
        target_node_label="Story Outline",
    )
    changed_questions[0] = changed_question

    invalid_plan = replace(
        plan,
        planned_questions=changed_questions,
    )

    report = build_planned_child_question_route_preview_report(
        tree=tree,
        plan=invalid_plan,
        preview_report_id="v5_23_3_invalid_target_preview",
    )

    assert report.built is False
    assert report.status == OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_STATUS_BLOCKED
    assert report.previewed_route_count == 2
    assert report.blocked_route_count == 1
    assert "target_not_current_immediate_child" in report.blocking_flags

    blocked = [
        preview
        for preview in report.route_previews
        if not preview.would_route
    ]

    assert len(blocked) == 1
    assert "target_not_current_immediate_child" in blocked[0].blocking_flags

    print("PASS: route_preview_blocks_when_target_is_no_longer_immediate_child")
    print()


def test_route_preview_blocks_missing_plan_or_missing_tree() -> None:
    missing_plan = build_planned_child_question_route_preview_report(
        tree=build_default_novel_objective_tree_static(),
        plan=None,
        preview_report_id="v5_23_3_missing_plan_preview",
    )

    assert missing_plan.built is False
    assert missing_plan.status == OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_STATUS_BLOCKED
    assert "missing_downhill_propagation_plan" in missing_plan.blocking_flags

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

    missing_tree = build_planned_child_question_route_preview_report(
        tree=None,
        plan=plan,
        preview_report_id="v5_23_3_missing_tree_preview",
    )

    assert missing_tree.built is False
    assert "missing_objective_tree" in missing_tree.blocking_flags

    print("PASS: route_preview_blocks_missing_plan_or_missing_tree")
    print()


if __name__ == "__main__":
    test_child_question_route_preview_contract_exists()
    test_child_question_route_preview_boundary_summary_states_preview_only_rules()
    test_validate_downhill_propagation_plan_for_route_preview_accepts_built_plan()
    test_character_system_previews_three_child_question_routes_without_routing()
    test_route_preview_blocks_when_target_is_no_longer_immediate_child()
    test_route_preview_blocks_missing_plan_or_missing_tree()