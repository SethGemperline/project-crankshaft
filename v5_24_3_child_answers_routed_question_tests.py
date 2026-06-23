from __future__ import annotations

import inspect

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY, OBJECTIVE_AGENT_STATUS_READY
from objective_agent_child_answer_packet_runtime import (
    OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_STATUS_BLOCKED,
    OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_STATUS_BUILT,
    OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_VERSION,
    build_child_answer_packets_for_pending_contexts,
    format_child_answer_packet_runtime_result,
    objective_agent_child_answer_packet_runtime_boundary_summary,
    validate_child_answer_packet_runtime_inputs,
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
from objective_agent_downhill_answer import OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION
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
# PROJECT CRANKSHAFT V5.24.3
# CHILD ANSWERS ROUTED QUESTION TESTS
# ============================================================
#
# What this test proves:
# - V5.24.2 child answer contexts can build child answer packets.
# - Each child marks its routed pending question answered.
# - Answer packets preserve the planned-question/prerequisite linkage.
# - The asking node does not consume the child answers yet.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No parent/asking-node answer consumption.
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


def prepare_pending_child_answer_context_report():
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
        reason="V5.24.3 needs pending child answer contexts.",
        requested_output="Build child answer packets without parent consumption.",
        context_summary="Character System should receive child answers later.",
        question_id="v5_24_3_child_answer_parent_question",
        created_at="2026-06-05T19:20:00+00:00",
        routed_at="2026-06-05T19:21:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_24_3_child_answer_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-05T19:22:00+00:00",
    )

    assert strategy_result.built is True
    assert strategy_result.strategy is not None

    plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_24_3_child_answer_parent_question",
        plan_id="v5_24_3_character_child_question_plan",
        built_at="2026-06-05T19:23:00+00:00",
    )

    assert plan_result.built is True
    assert plan_result.plan is not None
    assert plan_result.plan.planned_question_count == 3

    registry, route_execution_result = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=plan_result.plan,
        execution_id="v5_24_3_child_route_execution",
        preview_report_id="v5_24_3_child_route_preview",
        routed_at="2026-06-05T19:24:00+00:00",
    )

    assert route_execution_result.executed is True
    assert route_execution_result.routed_route_count == 3

    completion_report = build_child_question_completion_contract_report(
        tree=tree,
        registry=registry,
        route_execution_result=route_execution_result,
        report_id="v5_24_3_child_question_completion_contract",
    )

    assert completion_report.built is True

    answer_context_report = build_pending_child_question_answer_context_report(
        tree=tree,
        registry=registry,
        completion_report=completion_report,
        report_id="v5_24_3_pending_child_answer_context",
    )

    assert answer_context_report.built is True
    assert answer_context_report.ready_answer_context_count == 3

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
    )


def test_child_answer_packet_runtime_contract_exists() -> None:
    import objective_agent_child_answer_packet_runtime

    source = inspect.getsource(objective_agent_child_answer_packet_runtime)

    assert (
        OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_VERSION
        == "v5_24_3_child_answers_routed_question"
    )
    assert "class ObjectiveAgentChildAnswerPacketRecord" in source
    assert "class ObjectiveAgentChildAnswerPacketRuntimeResult" in source
    assert "def validate_child_answer_packet_runtime_inputs" in source
    assert "def build_child_answer_packets_for_pending_contexts" in source
    assert "def format_child_answer_packet_runtime_result" in source
    assert "def objective_agent_child_answer_packet_runtime_boundary_summary" in source

    print("PASS: child_answer_packet_runtime_contract_exists")
    print()


def test_child_answer_packet_runtime_boundary_summary_states_answer_only_rules() -> None:
    summary = objective_agent_child_answer_packet_runtime_boundary_summary()
    text = "\n".join(summary)

    assert "builds child answer packets" in text
    assert "reads V5.24.2 pending child-question answer contexts" in text
    assert "existing V5.21.4 deterministic downhill answer packet builder" in text
    assert "marks routed child questions answered" in text
    assert "stores answer packets on child agent states" in text
    assert "preserves planned-question and prerequisite linkage" in text
    assert "does not consume child answers" in text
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

    print("PASS: child_answer_packet_runtime_boundary_summary_states_answer_only_rules")
    print()


def test_validate_child_answer_packet_runtime_inputs_accepts_ready_context_report() -> None:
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
    ) = prepare_pending_child_answer_context_report()

    blockers = validate_child_answer_packet_runtime_inputs(
        tree=tree,
        registry=registry,
        answer_context_report=answer_context_report,
    )

    assert blockers == []

    missing_report = validate_child_answer_packet_runtime_inputs(
        tree=tree,
        registry=registry,
        answer_context_report=None,
    )

    assert "missing_pending_child_question_answer_context_report" in missing_report

    print("PASS: validate_child_answer_packet_runtime_inputs_accepts_ready_context_report")
    print()


def test_child_answer_runtime_builds_three_child_answer_packets_without_parent_consumption() -> None:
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
    ) = prepare_pending_child_answer_context_report()

    structure_before = child_ids_snapshot(tree)
    registry_state_count_before = len(registry.states_by_node_id)

    pending_before = {}

    for child in [protagonist, antagonist, supporting_cast]:
        state = get_objective_agent_state_for_node(
            registry,
            child.objective_node_id,
        )
        assert state is not None

        pending_questions = get_pending_downhill_questions_from_state(state)
        pending_before[child.label] = len(pending_questions)

        assert len(pending_questions) == 1
        assert state.metadata["needs_downhill_answer_cycle"] is True

    registry, result = build_child_answer_packets_for_pending_contexts(
        tree=tree,
        registry=registry,
        answer_context_report=answer_context_report,
        result_id="v5_24_3_child_answer_packet_runtime",
        answer_packet_id_prefix="v5_24_3_child_answer_packet",
        built_at="2026-06-05T19:25:00+00:00",
        answered_at="2026-06-05T19:26:00+00:00",
    )

    assert result.built is True
    assert result.version == OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_VERSION
    assert result.status == OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_STATUS_BUILT
    assert result.result_id == "v5_24_3_child_answer_packet_runtime"
    assert result.asking_node_label == "Character System"
    assert result.answer_context_report_id == "v5_24_3_pending_child_answer_context"
    assert result.source_route_execution_id == "v5_24_3_child_route_execution"
    assert result.parent_question_id == "v5_24_3_child_answer_parent_question"

    assert result.answer_context_count == 3
    assert result.attempted_answer_count == 3
    assert result.built_answer_count == 3
    assert result.blocked_answer_count == 0
    assert len(result.answer_packet_ids) == 3
    assert len(result.answer_records) == 3
    assert result.registry_valid is True
    assert result.registry_state_count_before == registry_state_count_before
    assert result.registry_state_count_after == registry_state_count_before

    labels = [record.child_node_label for record in result.answer_records]
    assert "Protagonist" in labels
    assert "Antagonist / Opposition" in labels
    assert "Supporting Cast" in labels

    for record in result.answer_records:
        assert record.planned_question_id
        assert record.routed_question_id
        assert record.prerequisite_id == (
            f"prereq_child_question_{record.planned_question_id}"
        )
        assert record.completion_target_id
        assert record.answer_context_id
        assert record.asking_node_label == "Character System"
        assert record.child_node_label in labels
        assert record.answer_packet_id.startswith("v5_24_3_child_answer_packet_")
        assert record.answer_direction == "uphill"
        assert record.answer_summary
        assert record.child_pending_answer_count_before == 1
        assert record.child_pending_answer_count_after == 0
        assert record.answer_build_attempted is True
        assert record.answer_packet_built is True
        assert record.pending_question_marked_answered is True
        assert record.expected_completion_event == "asking_node_consumes_child_answer"
        assert record.prerequisite_completion_deferred is True
        assert record.parent_consumption_deferred is True
        assert record.readiness_rollup_deferred is True
        assert record.route_execution_is_sufficient_for_completion is False
        assert record.would_mark_prerequisite_complete_now is False
        assert record.answer_build_result is not None
        assert record.answer_build_result.version == OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION
        assert record.answer_build_result.answer_packet is not None
        assert record.blocking_flags == []

    for child in [protagonist, antagonist, supporting_cast]:
        state = get_objective_agent_state_for_node(
            registry,
            child.objective_node_id,
        )

        assert state is not None
        assert state.status == OBJECTIVE_AGENT_STATUS_READY
        stored_questions = get_pending_downhill_questions_from_state(state)

        assert len(stored_questions) == 1
        assert stored_questions[0]["answer_status"] == "answered"
        assert stored_questions[0]["answer_packet_id"].startswith(
            "v5_24_3_child_answer_packet_"
        )
        assert state.metadata.get("pending_downhill_answer_count", 0) == 0
        assert state.metadata["needs_downhill_answer_cycle"] is False
        assert state.metadata["latest_downhill_answer_packet_id"].startswith(
            "v5_24_3_child_answer_packet_"
        )
        assert state.metadata["latest_answered_downhill_question_id"]
        assert state.metadata["does_not_consume_answer_at_parent_yet"] is True

        node_payload = child.metadata[OBJECTIVE_AGENT_METADATA_KEY]
        assert node_payload["latest_downhill_answer_packet_id"].startswith(
            "v5_24_3_child_answer_packet_"
        )
        assert node_payload["pending_downhill_answer_count"] == 0

    parent_state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert parent_state is not None
    assert "latest_consumed_downhill_answer_packet_id" not in parent_state.metadata
    assert "consumed_downhill_answer_count" not in parent_state.metadata

    # V5.24.3 intended mutation.
    assert result.answers_child_questions is True
    assert result.builds_child_answer_packets is True
    assert result.mutates_child_agent_states is True
    assert result.marks_child_questions_answered is True

    # V5.24.3 protected boundaries.
    assert result.consumes_child_answers_at_asking_node is False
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

    print("PASS: child_answer_runtime_builds_three_child_answer_packets_without_parent_consumption")
    print(format_child_answer_packet_runtime_result(result))
    print()


def test_child_answer_runtime_blocks_missing_context_report() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, result = build_child_answer_packets_for_pending_contexts(
        tree=tree,
        registry=registry,
        answer_context_report=None,
        result_id="v5_24_3_missing_context_report_runtime",
    )

    assert result.built is False
    assert result.status == OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_STATUS_BLOCKED
    assert "missing_pending_child_question_answer_context_report" in result.blocking_flags
    assert result.answers_child_questions is False
    assert result.builds_child_answer_packets is False
    assert result.consumes_child_answers_at_asking_node is False
    assert result.marks_prerequisites_complete is False

    print("PASS: child_answer_runtime_blocks_missing_context_report")
    print()


def test_child_answer_runtime_blocks_if_context_report_not_ready() -> None:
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
    ) = prepare_pending_child_answer_context_report()

    empty_registry = make_objective_agent_registry()

    blocked_context_report = build_pending_child_question_answer_context_report(
        tree=tree,
        registry=empty_registry,
        completion_report=completion_report,
        report_id="v5_24_3_blocked_answer_context_report",
    )

    assert blocked_context_report.built is False

    registry, result = build_child_answer_packets_for_pending_contexts(
        tree=tree,
        registry=registry,
        answer_context_report=blocked_context_report,
        result_id="v5_24_3_blocked_context_runtime",
    )

    assert result.built is False
    assert result.status == OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_STATUS_BLOCKED
    assert "pending_child_question_answer_context_report_not_built" in result.blocking_flags
    assert "pending_child_question_answer_context_status_not_ready" in result.blocking_flags
    assert result.answers_child_questions is False
    assert result.builds_child_answer_packets is False
    assert result.consumes_child_answers_at_asking_node is False
    assert result.marks_prerequisites_complete is False

    print("PASS: child_answer_runtime_blocks_if_context_report_not_ready")
    print()


if __name__ == "__main__":
    test_child_answer_packet_runtime_contract_exists()
    test_child_answer_packet_runtime_boundary_summary_states_answer_only_rules()
    test_validate_child_answer_packet_runtime_inputs_accepts_ready_context_report()
    test_child_answer_runtime_builds_three_child_answer_packets_without_parent_consumption()
    test_child_answer_runtime_blocks_missing_context_report()
    test_child_answer_runtime_blocks_if_context_report_not_ready()