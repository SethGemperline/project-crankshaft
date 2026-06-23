from __future__ import annotations

import inspect
from dataclasses import replace

from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_router import build_and_route_downhill_question
from objective_agent_leaf_need_plan import (
    OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION,
    build_leaf_need_plan_for_target_agent,
)
from objective_agent_leaf_need_preview import (
    OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_STATUS_BLOCKED,
    OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_STATUS_READY,
    OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_VERSION,
    build_leaf_need_preview_report,
    format_leaf_need_preview_report,
    objective_agent_leaf_need_preview_boundary_summary,
    validate_leaf_need_plan_for_preview,
)
from objective_agent_leaf_task import make_objective_agent_leaf_task_registry
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
    build_question_response_strategy_for_target_agent,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.23.5
# PLANNED LEAF NEED PREVIEW TESTS
# ============================================================
#
# What this test proves:
# - A V5.22.3 leaf need plan can be previewed before realization.
# - The preview reports which pending leaf task records would be created.
# - The preview preserves direct owner-agent leaf ownership.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No real ObjectiveAgentLeafTask records created.
# - No leaf task registry mutation.
# - No leaf refs attached to ObjectiveAgent state.
# - No leaf task execution.
# - No leaf result artifact creation.
# - No leaf result consumption.
# - No child question routing.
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


def prepare_character_system_leaf_need_plan():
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
            "Create local leaf work before answering the character-system question."
        ),
        reason="V5.23.5 needs a planned leaf preview target.",
        requested_output="Preview the leaf that would be realized later.",
        context_summary="Character System should plan bounded local leaf work.",
        question_id="v5_23_5_leaf_preview_parent_question",
        created_at="2026-06-05T16:00:00+00:00",
        routed_at="2026-06-05T16:01:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_5_leaf_preview_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
        built_at="2026-06-05T16:02:00+00:00",
    )

    assert strategy_result.built is True
    assert strategy_result.strategy is not None

    plan_result = build_leaf_need_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_5_leaf_preview_parent_question",
        plan_id="v5_23_5_character_system_leaf_need_plan",
        built_at="2026-06-05T16:03:00+00:00",
    )

    assert plan_result.built is True
    assert plan_result.plan is not None
    assert plan_result.plan.planned_leaf_count == 1

    return tree, registry, story_outline, character_system, plan_result.plan


def test_leaf_need_preview_contract_exists() -> None:
    import objective_agent_leaf_need_preview

    source = inspect.getsource(objective_agent_leaf_need_preview)

    assert (
        OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_VERSION
        == "v5_23_5_planned_leaf_need_preview"
    )
    assert "class ObjectiveAgentPlannedLeafNeedPreview" in source
    assert "class ObjectiveAgentLeafNeedPreviewReport" in source
    assert "def validate_leaf_need_plan_for_preview" in source
    assert "def build_planned_leaf_need_preview" in source
    assert "def build_leaf_need_preview_report" in source
    assert "def format_leaf_need_preview_report" in source
    assert "def objective_agent_leaf_need_preview_boundary_summary" in source

    print("PASS: leaf_need_preview_contract_exists")
    print()


def test_leaf_need_preview_boundary_summary_states_preview_only_rules() -> None:
    summary = objective_agent_leaf_need_preview_boundary_summary()
    text = "\n".join(summary)

    assert "previews planned leaf needs" in text
    assert "reads V5.22.3 leaf need plans" in text
    assert "pending leaf task records would be created" in text
    assert "direct ownership" in text
    assert "does not create real ObjectiveAgentLeafTask records" in text
    assert "does not mutate the leaf task registry" in text
    assert "does not attach leaf refs to ObjectiveAgent state" in text
    assert "does not execute leaf tasks" in text
    assert "does not create leaf result artifacts" in text
    assert "does not consume leaf results" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not start recursive execution" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: leaf_need_preview_boundary_summary_states_preview_only_rules")
    print()


def test_validate_leaf_need_plan_for_preview_accepts_built_plan() -> None:
    tree, registry, story_outline, character_system, plan = (
        prepare_character_system_leaf_need_plan()
    )

    blockers = validate_leaf_need_plan_for_preview(
        tree=tree,
        plan=plan,
    )

    assert blockers == []

    invalid_version = replace(
        plan,
        version="wrong_version",
    )

    assert "invalid_leaf_need_plan_version" in (
        validate_leaf_need_plan_for_preview(
            tree=tree,
            plan=invalid_version,
        )
    )

    not_built = replace(
        plan,
        built=False,
    )

    assert "leaf_need_plan_not_built" in (
        validate_leaf_need_plan_for_preview(
            tree=tree,
            plan=not_built,
        )
    )

    print("PASS: validate_leaf_need_plan_for_preview_accepts_built_plan")
    print()


def test_character_system_previews_leaf_need_without_realizing_leaf_task() -> None:
    tree, registry, story_outline, character_system, plan = (
        prepare_character_system_leaf_need_plan()
    )

    structure_before = child_ids_snapshot(tree)
    registry_state_count_before = len(registry.states_by_node_id)

    leaf_registry = make_objective_agent_leaf_task_registry()
    leaf_registry_count_before = len(leaf_registry.leaf_tasks_by_id)

    owner_state_before = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert owner_state_before is not None
    owner_leaf_refs_before = list(owner_state_before.leaf_task_refs)

    report = build_leaf_need_preview_report(
        tree=tree,
        plan=plan,
        preview_report_id="v5_23_5_character_leaf_need_preview",
    )

    owner_state_after = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert report.built is True
    assert report.version == OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_VERSION
    assert report.status == OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_STATUS_READY
    assert report.preview_report_id == "v5_23_5_character_leaf_need_preview"
    assert report.source_node_label == "Character System"
    assert report.plan_id == "v5_23_5_character_system_leaf_need_plan"
    assert report.plan_version == OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION
    assert report.parent_question_id == "v5_23_5_leaf_preview_parent_question"
    assert report.strategy_decision == (
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST
    )

    assert report.planned_leaf_need_count == 1
    assert report.previewed_leaf_count == 1
    assert report.blocked_leaf_preview_count == 0
    assert len(report.leaf_previews) == 1

    preview = report.leaf_previews[0]

    assert preview.owner_agent_id == plan.source_agent_id
    assert preview.owner_node_id == character_system.objective_node_id
    assert preview.owner_node_label == "Character System"
    assert preview.would_create_pending_leaf_record is True
    assert preview.would_attach_leaf_ref_to_owner_agent is True
    assert preview.realization_deferred is True
    assert preview.direct_owner_only is True
    assert preview.parent_must_not_consume_raw_leaf is True
    assert preview.objective_tree_node_would_be_created is False
    assert preview.runtime_task_would_be_created is False
    assert preview.leaf_instruction
    assert preview.expected_artifact_type

    # V5.23.5 boundary: preview does not realize or mutate.
    assert report.realizes_leaf_tasks is False
    assert report.creates_leaf_task_records is False
    assert report.mutates_leaf_task_registry is False
    assert report.attaches_leaf_refs_to_agent_state is False
    assert report.executes_leaf_tasks is False
    assert report.creates_leaf_result_artifacts is False
    assert report.consumes_leaf_results is False
    assert report.routes_child_questions is False
    assert report.mutates_objective_tree is False
    assert report.mutates_runtime_topology is False
    assert report.creates_runtime_tasks is False
    assert report.recursive_execution_started is False

    assert child_ids_snapshot(tree) == structure_before
    assert len(registry.states_by_node_id) == registry_state_count_before
    assert len(leaf_registry.leaf_tasks_by_id) == leaf_registry_count_before
    assert owner_state_after is not None
    assert owner_state_after.leaf_task_refs == owner_leaf_refs_before

    print("PASS: character_system_previews_leaf_need_without_realizing_leaf_task")
    print(format_leaf_need_preview_report(report))
    print()


def test_leaf_need_preview_blocks_invalid_planned_leaf_without_mutation() -> None:
    tree, registry, story_outline, character_system, plan = (
        prepare_character_system_leaf_need_plan()
    )

    changed_leaf_needs = list(plan.planned_leaf_needs)
    changed_leaf_needs[0] = replace(
        changed_leaf_needs[0],
        leaf_instruction="",
    )

    invalid_plan = replace(
        plan,
        planned_leaf_needs=changed_leaf_needs,
    )

    structure_before = child_ids_snapshot(tree)

    report = build_leaf_need_preview_report(
        tree=tree,
        plan=invalid_plan,
        preview_report_id="v5_23_5_invalid_leaf_need_preview",
    )

    assert report.built is False
    assert report.status == OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_STATUS_BLOCKED
    assert report.previewed_leaf_count == 0
    assert report.blocked_leaf_preview_count == 1
    assert "missing_leaf_instruction" in report.blocking_flags
    assert report.realizes_leaf_tasks is False
    assert report.creates_leaf_task_records is False
    assert report.mutates_leaf_task_registry is False
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: leaf_need_preview_blocks_invalid_planned_leaf_without_mutation")
    print()


def test_leaf_need_preview_blocks_missing_plan() -> None:
    tree = build_default_novel_objective_tree_static()

    report = build_leaf_need_preview_report(
        tree=tree,
        plan=None,
        preview_report_id="v5_23_5_missing_plan_preview",
    )

    assert report.built is False
    assert report.status == OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_STATUS_BLOCKED
    assert "missing_leaf_need_plan" in report.blocking_flags
    assert report.realizes_leaf_tasks is False
    assert report.creates_leaf_task_records is False
    assert report.mutates_leaf_task_registry is False

    print("PASS: leaf_need_preview_blocks_missing_plan")
    print()


if __name__ == "__main__":
    test_leaf_need_preview_contract_exists()
    test_leaf_need_preview_boundary_summary_states_preview_only_rules()
    test_validate_leaf_need_plan_for_preview_accepts_built_plan()
    test_character_system_previews_leaf_need_without_realizing_leaf_task()
    test_leaf_need_preview_blocks_invalid_planned_leaf_without_mutation()
    test_leaf_need_preview_blocks_missing_plan()