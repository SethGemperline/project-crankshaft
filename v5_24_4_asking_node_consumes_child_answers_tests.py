from __future__ import annotations

import inspect
from dataclasses import replace

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY, OBJECTIVE_AGENT_STATUS_READY
from objective_agent_child_answer_consumption_runtime import (
    OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_STATUS_BLOCKED,
    OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_STATUS_CONSUMED,
    OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_VERSION,
    consume_child_answer_packets_at_asking_node,
    format_child_answer_consumption_runtime_result,
    objective_agent_child_answer_consumption_runtime_boundary_summary,
    validate_child_answer_consumption_runtime_inputs,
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
from objective_agent_child_question_route_execution import (
    execute_planned_child_question_routing_one_layer,
)
from objective_agent_downhill_answer_consumption import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED,
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION,
)
from objective_agent_downhill_propagation_plan import (
    build_downhill_propagation_plan_for_target_agent,
)
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_router import (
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
# PROJECT CRANKSHAFT V5.24.4
# ASKING NODE CONSUMES CHILD ANSWERS TESTS
# ============================================================
#
# What this test proves:
# - V5.24.3 child answer packets can be consumed by the asking node.
# - The asking node records all three consumed child answers.
# - Each child answer packet is marked consumed by the asking node.
# - Child-question prerequisites are ready for completion, but not completed yet.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No child answer generation in this runtime.
# - No child answer packet building in this runtime.
# - No prerequisite completion mutation.
# - No workflow readiness rollup.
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


def prepare_built_child_answer_packets():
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
        reason="V5.24.4 needs built child answers.",
        requested_output="Consume child answer packets at the asking node.",
        context_summary="Character System should consume child answers.",
        question_id="v5_24_4_child_answer_consumption_parent_question",
        created_at="2026-06-05T19:40:00+00:00",
        routed_at="2026-06-05T19:41:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_24_4_child_answer_consumption_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-05T19:42:00+00:00",
    )

    assert strategy_result.built is True
    assert strategy_result.strategy is not None

    plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_24_4_child_answer_consumption_parent_question",
        plan_id="v5_24_4_character_child_question_plan",
        built_at="2026-06-05T19:43:00+00:00",
    )

    assert plan_result.built is True
    assert plan_result.plan is not None
    assert plan_result.plan.planned_question_count == 3

    registry, route_execution_result = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=plan_result.plan,
        execution_id="v5_24_4_child_route_execution",
        preview_report_id="v5_24_4_child_route_preview",
        routed_at="2026-06-05T19:44:00+00:00",
    )

    assert route_execution_result.executed is True
    assert route_execution_result.routed_route_count == 3

    completion_report = build_child_question_completion_contract_report(
        tree=tree,
        registry=registry,
        route_execution_result=route_execution_result,
        report_id="v5_24_4_child_question_completion_contract",
    )

    assert completion_report.built is True

    answer_context_report = build_pending_child_question_answer_context_report(
        tree=tree,
        registry=registry,
        completion_report=completion_report,
        report_id="v5_24_4_pending_child_answer_context",
    )

    assert answer_context_report.built is True

    registry, child_answer_result = build_child_answer_packets_for_pending_contexts(
        tree=tree,
        registry=registry,
        answer_context_report=answer_context_report,
        result_id="v5_24_4_child_answer_packet_runtime",
        answer_packet_id_prefix="v5_24_4_child_answer_packet",
        built_at="2026-06-05T19:45:00+00:00",
        answered_at="2026-06-05T19:46:00+00:00",
    )

    assert child_answer_result.built is True
    assert child_answer_result.built_answer_count == 3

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
        answer_context_report,
        child_answer_result,
    )


def test_child_answer_consumption_runtime_contract_exists() -> None:
    import objective_agent_child_answer_consumption_runtime

    source = inspect.getsource(objective_agent_child_answer_consumption_runtime)

    assert (
        OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_VERSION
        == "v5_24_4_asking_node_consumes_child_answers"
    )
    assert "class ObjectiveAgentChildAnswerConsumptionRecord" in source
    assert "class ObjectiveAgentChildAnswerConsumptionRuntimeResult" in source
    assert "def validate_child_answer_consumption_runtime_inputs" in source
    assert "def consume_child_answer_packets_at_asking_node" in source
    assert "def format_child_answer_consumption_runtime_result" in source
    assert "def objective_agent_child_answer_consumption_runtime_boundary_summary" in source

    print("PASS: child_answer_consumption_runtime_contract_exists")
    print()


def test_child_answer_consumption_runtime_boundary_summary_states_consumption_only_rules() -> None:
    summary = objective_agent_child_answer_consumption_runtime_boundary_summary()
    text = "\n".join(summary)

    assert "consumes routed child answer packets" in text
    assert "reads V5.24.3 child answer packet runtime results" in text
    assert "existing V5.21.5 parent answer consumption helper" in text
    assert "applies child answer packets to the asking/source" in text
    assert "marks child answer packets consumed" in text
    assert "prerequisite ids are ready for completion" in text
    assert "does not build child answer packets" in text
    assert "does not answer child questions" in text
    assert "does not mark workflow prerequisites complete" in text
    assert "does not roll up workflow readiness" in text
    assert "does not create leaf tasks" in text
    assert "does not execute leaf tasks" in text
    assert "does not build uphill answers for the original parent" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: child_answer_consumption_runtime_boundary_summary_states_consumption_only_rules")
    print()


def test_validate_child_answer_consumption_runtime_inputs_accepts_built_child_answers() -> None:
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
        answer_context_report,
        child_answer_result,
    ) = prepare_built_child_answer_packets()

    blockers = validate_child_answer_consumption_runtime_inputs(
        tree=tree,
        registry=registry,
        child_answer_result=child_answer_result,
    )

    assert blockers == []

    missing_result = validate_child_answer_consumption_runtime_inputs(
        tree=tree,
        registry=registry,
        child_answer_result=None,
    )

    assert "missing_child_answer_packet_runtime_result" in missing_result

    print("PASS: validate_child_answer_consumption_runtime_inputs_accepts_built_child_answers")
    print()


def test_asking_node_consumes_three_child_answers_without_completing_prerequisites() -> None:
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
        answer_context_report,
        child_answer_result,
    ) = prepare_built_child_answer_packets()

    structure_before = child_ids_snapshot(tree)
    registry_state_count_before = len(registry.states_by_node_id)

    asking_state_before = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert asking_state_before is not None
    assert "consumed_downhill_answer_count" not in asking_state_before.metadata

    registry, result = consume_child_answer_packets_at_asking_node(
        tree=tree,
        registry=registry,
        child_answer_result=child_answer_result,
        result_id="v5_24_4_child_answer_consumption_runtime",
    )

    asking_state_after = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert result.consumed is True
    assert result.version == OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_VERSION
    assert result.status == OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_STATUS_CONSUMED
    assert result.result_id == "v5_24_4_child_answer_consumption_runtime"
    assert result.asking_node_label == "Character System"
    assert result.child_answer_runtime_result_id == "v5_24_4_child_answer_packet_runtime"
    assert result.source_route_execution_id == "v5_24_4_child_route_execution"
    assert result.parent_question_id == "v5_24_4_child_answer_consumption_parent_question"

    assert result.child_answer_record_count == 3
    assert result.attempted_consumption_count == 3
    assert result.consumed_answer_count == 3
    assert result.blocked_consumption_count == 0
    assert len(result.consumed_answer_packet_ids) == 3
    assert len(result.prerequisite_ids_ready_for_completion) == 3
    assert len(result.consumption_records) == 3
    assert result.registry_valid is True
    assert result.registry_state_count_before == registry_state_count_before
    assert result.registry_state_count_after == registry_state_count_before

    assert result.asking_consumed_answer_count_before == 0
    assert result.asking_consumed_answer_count_after == 3

    labels = [record.child_node_label for record in result.consumption_records]
    assert "Protagonist" in labels
    assert "Antagonist / Opposition" in labels
    assert "Supporting Cast" in labels

    for record in result.consumption_records:
        assert record.planned_question_id
        assert record.routed_question_id
        assert record.prerequisite_id == (
            f"prereq_child_question_{record.planned_question_id}"
        )
        assert record.completion_target_id
        assert record.answer_context_id
        assert record.asking_node_label == "Character System"
        assert record.child_node_label in labels
        assert record.answer_packet_id.startswith("v5_24_4_child_answer_packet_")
        assert record.consumption_attempted is True
        assert record.consumed is True
        assert record.parent_status_after == OBJECTIVE_AGENT_STATUS_READY
        assert record.consumed_answer_count_after >= 1
        assert record.asking_node_state_updated is True
        assert record.child_state_updated is True
        assert record.asking_node_metadata_refreshed is True
        assert record.child_node_metadata_refreshed is True
        assert record.expected_completion_event == "asking_node_consumes_child_answer"
        assert record.prerequisite_completion_ready is True
        assert record.prerequisite_completion_deferred is True
        assert record.readiness_rollup_deferred is True
        assert record.route_execution_is_sufficient_for_completion is False
        assert record.answer_packet_build_is_sufficient_for_completion is False
        assert record.would_mark_prerequisite_complete_now is False
        assert record.answer_consumption_result is not None
        assert record.answer_consumption_result.version == (
            OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION
        )
        assert record.answer_consumption_result.consumed is True
        assert record.answer_consumption_result.parent_state_updated is True
        assert record.answer_consumption_result.child_state_updated is True
        assert record.blocking_flags == []

    assert asking_state_after is not None
    assert asking_state_after.status == OBJECTIVE_AGENT_STATUS_READY
    assert asking_state_after.metadata["downhill_answer_consumption_status"] == (
        OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
    )
    assert asking_state_after.metadata["consumed_downhill_answer_count"] == 3
    assert asking_state_after.metadata["clarification_loop_answer_received"] is True
    assert asking_state_after.metadata["does_not_generate_new_answer"] is True
    assert asking_state_after.metadata["does_not_create_runtime_task"] is True

    asking_payload = character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]
    assert asking_payload["consumed_downhill_answer_count"] == 3

    for child in [protagonist, antagonist, supporting_cast]:
        child_state = get_objective_agent_state_for_node(
            registry,
            child.objective_node_id,
        )

        assert child_state is not None
        assert child_state.metadata["latest_downhill_answer_parent_consumption_status"] == (
            OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
        )
        assert child_state.metadata["latest_downhill_answer_consumed_by_parent_node_id"] == (
            character_system.objective_node_id
        )

        child_payload = child.metadata[OBJECTIVE_AGENT_METADATA_KEY]
        assert child_payload["latest_downhill_answer_parent_consumption_status"] == (
            OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
        )

    # V5.24.4 intended mutation.
    assert result.consumes_child_answers_at_asking_node is True
    assert result.mutates_asking_node_state is True
    assert result.marks_child_answer_packets_consumed is True
    assert result.stores_consumed_answers_on_asking_node is True

    # V5.24.4 protected boundaries.
    assert result.answers_child_questions is False
    assert result.builds_child_answer_packets is False
    assert result.marks_prerequisites_complete is False
    assert result.rolls_up_workflow_readiness is False
    assert result.creates_leaf_tasks is False
    assert result.executes_leaf_tasks is False
    assert result.consumes_leaf_results is False
    assert result.builds_original_parent_uphill_answer is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False
    assert result.recursive_execution_started is False
    assert result.calls_live_provider is False
    assert result.judgment_control_enabled is False

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: asking_node_consumes_three_child_answers_without_completing_prerequisites")
    print(format_child_answer_consumption_runtime_result(result))
    print()


def test_child_answer_consumption_blocks_missing_child_answer_result() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, result = consume_child_answer_packets_at_asking_node(
        tree=tree,
        registry=registry,
        child_answer_result=None,
        result_id="v5_24_4_missing_child_answer_result",
    )

    assert result.consumed is False
    assert result.status == OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_STATUS_BLOCKED
    assert "missing_child_answer_packet_runtime_result" in result.blocking_flags
    assert result.consumes_child_answers_at_asking_node is False
    assert result.marks_prerequisites_complete is False
    assert result.rolls_up_workflow_readiness is False

    print("PASS: child_answer_consumption_blocks_missing_child_answer_result")
    print()


def test_child_answer_consumption_blocks_if_child_answer_runtime_not_built() -> None:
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
        answer_context_report,
        child_answer_result,
    ) = prepare_built_child_answer_packets()

    blocked_child_answer_result = replace(
        child_answer_result,
        built=False,
        status="child_answer_packet_build_blocked",
    )

    registry, result = consume_child_answer_packets_at_asking_node(
        tree=tree,
        registry=registry,
        child_answer_result=blocked_child_answer_result,
        result_id="v5_24_4_blocked_child_answer_runtime",
    )

    assert result.consumed is False
    assert result.status == OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_STATUS_BLOCKED
    assert "child_answer_packet_runtime_not_built" in result.blocking_flags
    assert "child_answer_packet_runtime_status_not_built" in result.blocking_flags
    assert result.consumes_child_answers_at_asking_node is False
    assert result.marks_prerequisites_complete is False

    print("PASS: child_answer_consumption_blocks_if_child_answer_runtime_not_built")
    print()


if __name__ == "__main__":
    test_child_answer_consumption_runtime_contract_exists()
    test_child_answer_consumption_runtime_boundary_summary_states_consumption_only_rules()
    test_validate_child_answer_consumption_runtime_inputs_accepts_built_child_answers()
    test_asking_node_consumes_three_child_answers_without_completing_prerequisites()
    test_child_answer_consumption_blocks_missing_child_answer_result()
    test_child_answer_consumption_blocks_if_child_answer_runtime_not_built()