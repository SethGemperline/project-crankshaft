from __future__ import annotations

import inspect

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_router import build_and_route_downhill_question
from objective_agent_leaf_execution_runtime import (
    OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_STATUS_BLOCKED,
    OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_STATUS_EXECUTED,
    OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_VERSION,
    execute_owner_leaf_tasks_one_layer,
    format_leaf_execution_runtime_result,
    objective_agent_leaf_execution_runtime_boundary_summary,
    validate_leaf_execution_runtime_inputs,
)
from objective_agent_leaf_need_plan import build_leaf_need_plan_for_target_agent
from objective_agent_leaf_need_realization import realize_planned_leaf_needs_one_layer
from objective_agent_leaf_task import (
    OBJECTIVE_AGENT_LEAF_ARTIFACT_KIND_RESULT,
    OBJECTIVE_AGENT_LEAF_EXECUTION_VERSION,
    OBJECTIVE_AGENT_LEAF_STATUS_COMPLETE,
    OBJECTIVE_AGENT_LEAF_STATUS_PROPOSED,
    make_objective_agent_leaf_task_registry,
)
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
# PROJECT CRANKSHAFT V5.23.7
# LEAF EXECUTION / RESULT CAPTURE TESTS
# ============================================================
#
# What this test proves:
# - A realized pending leaf task can execute deterministically.
# - The leaf task registry stores the completed leaf result artifact.
# - The owning ObjectiveAgent does not consume the result yet.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No leaf result consumption.
# - No owner agent artifact/state update from the result.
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


def prepare_realized_character_system_leaf():
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    registry, build_result, route_result = build_and_route_downhill_question(
        tree=tree,
        registry=registry,
        source_node_id=story_outline.objective_node_id,
        target_node_id=character_system.objective_node_id,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_text=(
            "Create local leaf work before answering the character-system question."
        ),
        reason="V5.23.7 needs a realized leaf to execute.",
        requested_output="Execute one pending leaf task.",
        context_summary="Character System should execute bounded local leaf work.",
        question_id="v5_23_7_leaf_execution_parent_question",
        created_at="2026-06-05T16:40:00+00:00",
        routed_at="2026-06-05T16:41:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_7_leaf_execution_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
        built_at="2026-06-05T16:42:00+00:00",
    )

    assert strategy_result.built is True
    assert strategy_result.strategy is not None

    plan_result = build_leaf_need_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_7_leaf_execution_parent_question",
        plan_id="v5_23_7_character_system_leaf_need_plan",
        built_at="2026-06-05T16:43:00+00:00",
    )

    assert plan_result.built is True
    assert plan_result.plan is not None

    registry, leaf_registry, realization_result = realize_planned_leaf_needs_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        plan=plan_result.plan,
        realization_id="v5_23_7_character_leaf_need_realization",
        preview_report_id="v5_23_7_leaf_preview_for_realization",
        created_at="2026-06-05T16:44:00+00:00",
        refreshed_at="2026-06-05T16:45:00+00:00",
    )

    assert realization_result.realized is True
    assert len(realization_result.created_leaf_task_ids) == 1

    leaf_task_id = realization_result.created_leaf_task_ids[0]

    return tree, registry, leaf_registry, story_outline, character_system, leaf_task_id


def test_leaf_execution_runtime_contract_exists() -> None:
    import objective_agent_leaf_execution_runtime

    source = inspect.getsource(objective_agent_leaf_execution_runtime)

    assert (
        OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_VERSION
        == "v5_23_7_leaf_execution_result_capture"
    )
    assert "class ObjectiveAgentLeafExecutionRuntimeRecord" in source
    assert "class ObjectiveAgentLeafExecutionRuntimeResult" in source
    assert "def validate_leaf_execution_runtime_inputs" in source
    assert "def execute_owner_leaf_tasks_one_layer" in source
    assert "def format_leaf_execution_runtime_result" in source
    assert "def objective_agent_leaf_execution_runtime_boundary_summary" in source

    print("PASS: leaf_execution_runtime_contract_exists")
    print()


def test_leaf_execution_runtime_boundary_summary_states_result_capture_only_rules() -> None:
    summary = objective_agent_leaf_execution_runtime_boundary_summary()
    text = "\n".join(summary)

    assert "executes realized leaf tasks" in text
    assert "deterministic V5.16.7 leaf task executor" in text
    assert "updates ObjectiveAgentLeafTask records to complete" in text
    assert "stores produced artifact refs" in text
    assert "mutates the leaf task registry only" in text
    assert "does not consume leaf results" in text
    assert "does not mark leaf tasks consumed" in text
    assert "does not attach result artifacts to ObjectiveAgent state" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not start recursive execution" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: leaf_execution_runtime_boundary_summary_states_result_capture_only_rules")
    print()


def test_validate_leaf_execution_runtime_inputs_accepts_realized_leaf() -> None:
    tree, registry, leaf_registry, story_outline, character_system, leaf_task_id = (
        prepare_realized_character_system_leaf()
    )

    blockers = validate_leaf_execution_runtime_inputs(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=[leaf_task_id],
    )

    assert blockers == []

    missing_leaf = validate_leaf_execution_runtime_inputs(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=["missing_leaf_task"],
    )

    assert "leaf_task_not_attached_to_owner:missing_leaf_task" in missing_leaf
    assert "missing_leaf_task:missing_leaf_task" in missing_leaf

    print("PASS: validate_leaf_execution_runtime_inputs_accepts_realized_leaf")
    print()


def test_character_system_executes_realized_leaf_and_captures_result_artifact() -> None:
    tree, registry, leaf_registry, story_outline, character_system, leaf_task_id = (
        prepare_realized_character_system_leaf()
    )

    structure_before = child_ids_snapshot(tree)

    owner_state_before = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert owner_state_before is not None
    assert owner_state_before.leaf_task_refs == [leaf_task_id]
    assert owner_state_before.consumed_leaf_task_refs == []
    assert owner_state_before.owned_artifact_refs == []
    assert owner_state_before.latest_agent_artifact_ref == ""

    leaf_before = leaf_registry.leaf_tasks_by_id[leaf_task_id]

    assert leaf_before.status == OBJECTIVE_AGENT_LEAF_STATUS_PROPOSED
    assert leaf_before.produced_artifact_ref == ""
    assert leaf_before.produced_summary == ""

    registry, leaf_registry, result = execute_owner_leaf_tasks_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=[leaf_task_id],
        execution_id="v5_23_7_character_leaf_execution",
        executed_at="2026-06-05T16:46:00+00:00",
    )

    owner_state_after = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    leaf_after = leaf_registry.leaf_tasks_by_id[leaf_task_id]

    assert result.executed is True
    assert result.version == OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_VERSION
    assert result.status == OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_STATUS_EXECUTED
    assert result.execution_id == "v5_23_7_character_leaf_execution"
    assert result.owner_node_label == "Character System"
    assert result.owner_agent_id == owner_state_before.agent_id

    assert result.requested_leaf_task_ids == [leaf_task_id]
    assert result.attempted_leaf_count == 1
    assert result.executed_leaf_count == 1
    assert result.blocked_leaf_count == 0
    assert result.completed_leaf_task_ids == [leaf_task_id]
    assert len(result.artifact_refs) == 1
    assert result.artifact_refs[0] == f"leaf_artifact_{leaf_task_id}"
    assert len(result.execution_records) == 1

    record = result.execution_records[0]

    assert record.execution_attempted is True
    assert record.executed is True
    assert record.leaf_task_id == leaf_task_id
    assert record.owner_agent_id == owner_state_before.agent_id
    assert record.owner_node_id == character_system.objective_node_id
    assert record.owner_node_label == "Character System"
    assert record.status_before == OBJECTIVE_AGENT_LEAF_STATUS_PROPOSED
    assert record.status_after == OBJECTIVE_AGENT_LEAF_STATUS_COMPLETE
    assert record.artifact_ref == f"leaf_artifact_{leaf_task_id}"
    assert record.artifact_kind == OBJECTIVE_AGENT_LEAF_ARTIFACT_KIND_RESULT
    assert record.produced_summary
    assert record.produced_content
    assert record.execution_result is not None
    assert record.execution_result.version == OBJECTIVE_AGENT_LEAF_EXECUTION_VERSION
    assert record.blocking_flags == []

    assert leaf_after.status == OBJECTIVE_AGENT_LEAF_STATUS_COMPLETE
    assert leaf_after.produced_artifact_ref == f"leaf_artifact_{leaf_task_id}"
    assert leaf_after.produced_summary
    assert leaf_after.metadata["leaf_execution_version"] == (
        OBJECTIVE_AGENT_LEAF_EXECUTION_VERSION
    )
    assert leaf_after.metadata["executor_ref"]
    assert leaf_after.metadata["artifact_kind"] == OBJECTIVE_AGENT_LEAF_ARTIFACT_KIND_RESULT
    assert leaf_after.metadata["produced_content"]
    assert leaf_after.metadata["does_not_create_runtime_task"] is True
    assert leaf_after.metadata["does_not_mutate_runtime_topology"] is True

    # V5.23.7 intended mutation.
    assert result.executes_leaf_tasks is True
    assert result.captures_leaf_result_artifacts is True
    assert result.mutates_leaf_task_registry is True

    # V5.23.7 protected boundaries.
    assert result.consumes_leaf_results is False
    assert result.marks_leaf_tasks_consumed is False
    assert result.mutates_owner_agent_state is False
    assert result.attaches_artifacts_to_owner_agent_state is False
    assert result.routes_child_questions is False
    assert result.builds_uphill_answer is False
    assert result.consumes_uphill_answer_at_parent is False
    assert result.mutates_runtime_topology is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_objective_tree_structure is False
    assert result.recursive_execution_started is False
    assert result.calls_live_provider is False
    assert result.judgment_control_enabled is False

    assert result.agent_registry_state_count_before == result.agent_registry_state_count_after
    assert result.leaf_registry_task_count_before == result.leaf_registry_task_count_after
    assert result.owner_leaf_ref_count_before == 1
    assert result.owner_leaf_ref_count_after == 1
    assert result.owner_consumed_leaf_ref_count_before == 0
    assert result.owner_consumed_leaf_ref_count_after == 0

    assert owner_state_after is not None
    assert owner_state_after.leaf_task_refs == [leaf_task_id]
    assert owner_state_after.consumed_leaf_task_refs == []
    assert owner_state_after.owned_artifact_refs == []
    assert owner_state_after.latest_agent_artifact_ref == ""

    node_payload = character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]
    assert node_payload["direct_leaf_count"] == 1
    assert node_payload["consumed_leaf_count"] == 0

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: character_system_executes_realized_leaf_and_captures_result_artifact")
    print(format_leaf_execution_runtime_result(result))
    print()


def test_leaf_execution_runtime_can_auto_select_owner_pending_leaves() -> None:
    tree, registry, leaf_registry, story_outline, character_system, leaf_task_id = (
        prepare_realized_character_system_leaf()
    )

    registry, leaf_registry, result = execute_owner_leaf_tasks_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        execution_id="v5_23_7_auto_select_leaf_execution",
        executed_at="2026-06-05T16:47:00+00:00",
    )

    assert result.executed is True
    assert result.requested_leaf_task_ids == [leaf_task_id]
    assert result.completed_leaf_task_ids == [leaf_task_id]

    print("PASS: leaf_execution_runtime_can_auto_select_owner_pending_leaves")
    print()


def test_leaf_execution_runtime_blocks_already_completed_leaf_without_consuming() -> None:
    tree, registry, leaf_registry, story_outline, character_system, leaf_task_id = (
        prepare_realized_character_system_leaf()
    )

    registry, leaf_registry, first_result = execute_owner_leaf_tasks_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=[leaf_task_id],
        execution_id="v5_23_7_first_leaf_execution",
        executed_at="2026-06-05T16:48:00+00:00",
    )

    assert first_result.executed is True

    registry, leaf_registry, second_result = execute_owner_leaf_tasks_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=[leaf_task_id],
        execution_id="v5_23_7_second_leaf_execution",
        executed_at="2026-06-05T16:49:00+00:00",
    )

    assert second_result.executed is False
    assert second_result.status == OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_STATUS_BLOCKED
    assert f"leaf_task_already_complete:{leaf_task_id}" in second_result.blocking_flags
    assert second_result.consumes_leaf_results is False
    assert second_result.mutates_owner_agent_state is False

    print("PASS: leaf_execution_runtime_blocks_already_completed_leaf_without_consuming")
    print()


def test_leaf_execution_runtime_blocks_missing_owner_state() -> None:
    tree, registry, leaf_registry, story_outline, character_system, leaf_task_id = (
        prepare_realized_character_system_leaf()
    )

    empty_registry = make_objective_agent_registry()

    empty_registry, leaf_registry, result = execute_owner_leaf_tasks_one_layer(
        tree=tree,
        agent_registry=empty_registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=[leaf_task_id],
        execution_id="v5_23_7_missing_owner_state_execution",
    )

    assert result.executed is False
    assert result.status == OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_STATUS_BLOCKED
    assert "missing_owner_agent_state" in result.blocking_flags
    assert result.executes_leaf_tasks is False
    assert result.mutates_leaf_task_registry is False
    assert result.consumes_leaf_results is False

    print("PASS: leaf_execution_runtime_blocks_missing_owner_state")
    print()


def test_leaf_execution_runtime_blocks_missing_leaf_task() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    registry, leaf_registry, result = execute_owner_leaf_tasks_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=["missing_leaf_task"],
        execution_id="v5_23_7_missing_leaf_task_execution",
    )

    assert result.executed is False
    assert result.status == OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_STATUS_BLOCKED
    assert "missing_owner_agent_state" in result.blocking_flags
    assert "leaf_task_not_attached_to_owner:missing_leaf_task" not in result.blocking_flags

    print("PASS: leaf_execution_runtime_blocks_missing_leaf_task")
    print()


if __name__ == "__main__":
    test_leaf_execution_runtime_contract_exists()
    test_leaf_execution_runtime_boundary_summary_states_result_capture_only_rules()
    test_validate_leaf_execution_runtime_inputs_accepts_realized_leaf()
    test_character_system_executes_realized_leaf_and_captures_result_artifact()
    test_leaf_execution_runtime_can_auto_select_owner_pending_leaves()
    test_leaf_execution_runtime_blocks_already_completed_leaf_without_consuming()
    test_leaf_execution_runtime_blocks_missing_owner_state()
    test_leaf_execution_runtime_blocks_missing_leaf_task()