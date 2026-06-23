from __future__ import annotations

import inspect

from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_router import build_and_route_downhill_question
from objective_agent_mixed_question_handling_plan import (
    OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_KIND,
    OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_STATUS_BLOCKED,
    OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_STATUS_PLANNED,
    OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_VERSION,
    build_human_input_need_from_strategy,
    build_mixed_question_handling_plan,
    build_mixed_question_handling_plan_for_target_agent,
    format_mixed_question_handling_plan_build_result,
)
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN,
    build_question_response_strategy_for_target_agent,
)
from objective_agent_registry import make_objective_agent_registry
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.22.4
# MIXED QUESTION HANDLING PLAN TESTS
# ============================================================
#
# What this test proves:
# - A node can combine multiple prerequisite response branches before answering:
#     child questions
#     local leaf need
#     optional human input
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No recursive execution.
# - No question routing for planned child questions.
# - No leaf task creation.
# - No leaf task execution.
# - No human prompt UI.
# - No answer generation.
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


def prepare_character_system_mixed_question():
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
            "Before answering, ask child nodes for character details and create "
            "local leaf work for synthesis support."
        ),
        reason="V5.22.4 needs a mixed prerequisite plan.",
        requested_output="Plan child questions and local leaf work before answering.",
        context_summary="This is a mixed branch planning test.",
        question_id="v5_22_4_mixed_question",
        created_at="2026-06-05T14:20:00+00:00",
        routed_at="2026-06-05T14:21:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    return tree, registry, story_outline, character_system


def test_mixed_question_handling_plan_contract_exists() -> None:
    import objective_agent_mixed_question_handling_plan

    source = inspect.getsource(objective_agent_mixed_question_handling_plan)

    assert (
        OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_VERSION
        == "v5_22_4_mixed_question_handling_plan"
    )
    assert "class ObjectiveAgentHumanInputNeed" in source
    assert "class ObjectiveAgentMixedQuestionHandlingPlan" in source
    assert "class ObjectiveAgentMixedQuestionHandlingPlanBuildResult" in source
    assert "def build_mixed_question_handling_plan_for_target_agent" in source
    assert "def format_mixed_question_handling_plan_build_result" in source

    print("PASS: mixed_question_handling_plan_contract_exists")
    print()


def test_character_system_builds_mixed_child_and_leaf_plan() -> None:
    tree, registry, story_outline, character_system = (
        prepare_character_system_mixed_question()
    )
    structure_before = child_ids_snapshot(tree)

    result = build_mixed_question_handling_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_4_mixed_question",
        include_child_questions=True,
        include_leaf_need=True,
        include_human_input=False,
        plan_id="v5_22_4_character_system_mixed_plan",
        built_at="2026-06-05T14:22:00+00:00",
    )

    assert result.built is True
    assert result.version == OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_VERSION
    assert result.source_node_label == "Character System"
    assert result.parent_question_id == "v5_22_4_mixed_question"
    assert result.plan_id == "v5_22_4_character_system_mixed_plan"
    assert result.child_question_plan_built is True
    assert result.leaf_need_plan_built is True
    assert result.human_input_need_built is False
    assert result.mixed_plan_built is True
    assert result.prerequisite_plan_count == 2
    assert result.planned_child_question_count == 3
    assert result.planned_leaf_need_count == 1
    assert result.planned_human_input_count == 0
    assert result.registry_valid is True
    assert result.blocking_flags == []

    plan = result.plan

    assert plan is not None
    assert plan.built is True
    assert plan.plan_kind == OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_KIND
    assert plan.status == OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_STATUS_PLANNED
    assert plan.source_node_label == "Character System"
    assert plan.include_child_questions is True
    assert plan.include_leaf_need is True
    assert plan.include_human_input is False
    assert plan.child_question_plan is not None
    assert plan.leaf_need_plan is not None
    assert plan.human_input_need is None
    assert plan.execute_required_later is True
    assert plan.all_prerequisites_required_before_answer is True
    assert plan.expected_result_direction == "prerequisites_then_uphill"

    # Important V5.22.4 boundary: planning does not change tree structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: character_system_builds_mixed_child_and_leaf_plan")
    print(format_mixed_question_handling_plan_build_result(result))
    print()


def test_character_system_builds_mixed_plan_with_human_input() -> None:
    tree, registry, story_outline, character_system = (
        prepare_character_system_mixed_question()
    )

    result = build_mixed_question_handling_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_4_mixed_question",
        include_child_questions=True,
        include_leaf_need=True,
        include_human_input=True,
        plan_id="v5_22_4_character_system_mixed_human_plan",
        built_at="2026-06-05T14:23:00+00:00",
    )

    assert result.built is True
    assert result.child_question_plan_built is True
    assert result.leaf_need_plan_built is True
    assert result.human_input_need_built is True
    assert result.prerequisite_plan_count == 3
    assert result.planned_child_question_count == 3
    assert result.planned_leaf_need_count == 1
    assert result.planned_human_input_count == 1

    plan = result.plan

    assert plan is not None
    assert plan.human_input_need is not None
    assert plan.human_input_need.human_question
    assert plan.human_input_need.answer_required_before_uphill_response is True
    assert plan.human_input_need.expected_result_direction == (
        "human_then_local_then_uphill"
    )

    print("PASS: character_system_builds_mixed_plan_with_human_input")
    print()


def test_human_input_need_builder_uses_human_strategy() -> None:
    tree, registry, story_outline, character_system = (
        prepare_character_system_mixed_question()
    )

    human_strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_4_mixed_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN,
        built_at="2026-06-05T14:24:00+00:00",
    )

    assert human_strategy_result.built is True
    assert human_strategy_result.strategy is not None

    human_need = build_human_input_need_from_strategy(
        strategy=human_strategy_result.strategy,
        human_need_id="v5_22_4_human_need",
    )

    assert human_need.human_need_id == "v5_22_4_human_need"
    assert human_need.source_node_label == "Character System"
    assert human_need.parent_question_id == "v5_22_4_mixed_question"
    assert human_need.parent_source_node_label == "Story Outline"
    assert human_need.human_question
    assert human_need.requested_output
    assert human_need.context_summary
    assert human_need.blocking_flags == []

    print("PASS: human_input_need_builder_uses_human_strategy")
    print()


def test_direct_mixed_plan_blocks_with_no_prerequisites() -> None:
    tree, registry, story_outline, character_system = (
        prepare_character_system_mixed_question()
    )

    plan = build_mixed_question_handling_plan(
        tree=tree,
        source_node_id=character_system.objective_node_id,
        parent_question_id="v5_22_4_mixed_question",
        child_question_plan=None,
        leaf_need_plan=None,
        human_input_need=None,
        plan_id="v5_22_4_empty_plan",
    )

    assert plan.built is False
    assert plan.status == OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_STATUS_BLOCKED
    assert "no_mixed_prerequisites_planned" in plan.blocking_flags

    print("PASS: direct_mixed_plan_blocks_with_no_prerequisites")
    print()


def test_mixed_plan_builder_blocks_when_no_branches_requested() -> None:
    tree, registry, story_outline, character_system = (
        prepare_character_system_mixed_question()
    )

    result = build_mixed_question_handling_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_4_mixed_question",
        include_child_questions=False,
        include_leaf_need=False,
        include_human_input=False,
    )

    assert result.built is False
    assert "no_mixed_plan_branches_requested" in result.blocking_flags
    assert "no_mixed_prerequisites_planned" in result.blocking_flags

    print("PASS: mixed_plan_builder_blocks_when_no_branches_requested")
    print()


def test_mixed_plan_builder_blocks_missing_context() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    result = build_mixed_question_handling_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="missing_question",
    )

    assert result.built is False
    assert (
        "missing_target_agent_state" in result.blocking_flags
        or "downhill_answer_context_not_built" in result.blocking_flags
        or "question_response_strategy_not_built" in result.blocking_flags
        or "child_question_plan_not_built" in result.blocking_flags
        or "leaf_need_plan_not_built" in result.blocking_flags
    )

    print("PASS: mixed_plan_builder_blocks_missing_context")
    print()


def test_mixed_plan_builder_blocks_missing_tree_or_target() -> None:
    registry = make_objective_agent_registry()

    missing_tree = build_mixed_question_handling_plan_for_target_agent(
        tree=None,
        registry=registry,
        target_node_id="target",
    )

    assert missing_tree.built is False
    assert "missing_objective_tree" in missing_tree.blocking_flags

    tree = build_default_novel_objective_tree_static()

    missing_target = build_mixed_question_handling_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id="missing_target",
    )

    assert missing_target.built is False
    assert "target_node_missing" in missing_target.blocking_flags

    print("PASS: mixed_plan_builder_blocks_missing_tree_or_target")
    print()


def test_v5_22_4_preserves_architecture_boundaries() -> None:
    import objective_agent_mixed_question_handling_plan

    source = inspect.getsource(objective_agent_mixed_question_handling_plan)

    forbidden = [
        "from runtime_task import",
        "import runtime_task",
        "from runtime_topology import",
        "import runtime_topology",
        "RuntimeTask(",
        "RuntimeTopology(",
        "request_ai_decomposition_proposal",
        "request_grounded_node_ai_collaboration_turn",
        "OllamaAIDecompositionClient",
        "tk.",
        "messagebox",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle",
        "execute_and_update_objective_agent_leaf_task",
        "run_parent_agent_child_packet_cycle(",
        "run_higher_root_workstream_consumption_cycle(",
        "build_root_output_artifact_for_higher_node(",
        "build_downhill_answer_packet_for_target_agent(",
        "consume_downhill_answer_packet_at_parent(",
        "route_downhill_question_packet_to_target_agent(",
        "build_and_route_downhill_question(",
        "build_downhill_question_packet(",
        "realize_agent_chosen_leaf_request(",
        "execute_agent_chosen_leaf_request(",
        "cosine_similarity",
        "from embedding",
        "import embedding",
        "get_embedding",
        "build_embedding",
        "import requests",
        "from requests",
        "requests.get(",
        "requests.post(",
        "requests.request(",
        "urllib",
        "httpx",
        "aiohttp",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_22_4_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_mixed_question_handling_plan_contract_exists()
    test_character_system_builds_mixed_child_and_leaf_plan()
    test_character_system_builds_mixed_plan_with_human_input()
    test_human_input_need_builder_uses_human_strategy()
    test_direct_mixed_plan_blocks_with_no_prerequisites()
    test_mixed_plan_builder_blocks_when_no_branches_requested()
    test_mixed_plan_builder_blocks_missing_context()
    test_mixed_plan_builder_blocks_missing_tree_or_target()
    test_v5_22_4_preserves_architecture_boundaries()

    print("ALL V5.22.4 MIXED QUESTION HANDLING PLAN TESTS PASSED")