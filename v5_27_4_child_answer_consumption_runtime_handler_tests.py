from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_agent_child_answer_consumption_runtime import (
    OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_VERSION,
    format_child_answer_consumption_runtime_result,
)
from objective_agent_child_answer_consumption_runtime_handler import (
    OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION,
    build_child_answer_consumption_runtime_handler_report,
    format_child_answer_consumption_runtime_handler_report,
    make_child_answer_consumption_runtime_handler,
    objective_agent_child_answer_consumption_runtime_handler_boundary_summary,
    validate_child_answer_consumption_runtime_handler_report,
)
from objective_agent_child_answer_packet_runtime_handler import (
    make_child_answer_packet_runtime_handler,
)
from objective_agent_child_question_answer_context import (
    OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_STATUS_READY,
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
from objective_agent_runtime_handler_registry import (
    export_executor_step_handler_map,
    make_runtime_handler_registry,
    register_runtime_step_handler_direct,
    validate_runtime_handler_registry,
)
from objective_agent_runtime_scanner import scan_runtime_eligible_steps
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.27.4
# CHILD ANSWER CONSUMPTION RUNTIME HANDLER TESTS
# ============================================================
#
# What this test proves:
# - V5.27.4 does not overwrite the existing V5.24.4 consumption runtime.
# - V5.27.4 wraps the existing backend in an executor-compatible handler.
# - The handler consumes child answer packets at the asking node.
# - The result is scanner-compatible for complete_child_question_prerequisite.
#
# Boundary:
# - No child answer packet build inside this handler.
# - No child-question prerequisite completion.
# - No readiness rollup.
# - No uphill answer build/consumption.
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No Judgment routing/control.
# - No organic growth.


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def child_ids_snapshot(tree):
    return {
        node_id: list(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }


def prepare_child_answer_packet_result():
    tree = build_default_novel_objective_tree_static()

    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")

    child_nodes = [
        tree.get_node(child_id)
        for child_id in character_system.child_objective_node_ids
    ]

    registry = make_objective_agent_registry()

    registry, build_result, route_result = build_and_route_downhill_question(
        tree=tree,
        registry=registry,
        source_node_id=story_outline.objective_node_id,
        target_node_id=character_system.objective_node_id,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_text=(
            "Ask immediate child character nodes for deterministic local "
            "answers before Character System answers uphill."
        ),
        reason="V5.27.4 child answer consumption runtime handler test.",
        requested_output="Consume child answer packets at asking node.",
        context_summary="Runtime should consume child answer packets only.",
        question_id="v5_27_4_parent_question",
        created_at="2026-06-06T15:40:00+00:00",
        routed_at="2026-06-06T15:41:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_27_4_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-06T15:42:00+00:00",
    )

    assert strategy_result.built is True

    plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_27_4_parent_question",
        plan_id="v5_27_4_child_question_plan",
        built_at="2026-06-06T15:43:00+00:00",
    )

    assert plan_result.built is True
    assert plan_result.plan is not None

    registry, route_execution = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=plan_result.plan,
        execution_id="v5_27_4_route_child_question_execution",
        preview_report_id="v5_27_4_route_child_question_preview",
        routed_at="2026-06-06T15:44:00+00:00",
    )

    assert route_execution.executed is True
    assert route_execution.routed_route_count == 3

    asking_state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    contexts = []

    for index, child in enumerate(child_nodes, start=1):
        child_state = get_objective_agent_state_for_node(
            registry,
            child.objective_node_id,
        )

        assert child_state is not None

        pending_questions = get_pending_downhill_questions_from_state(child_state)

        assert len(pending_questions) == 1

        routed_question = pending_questions[0]
        routed_question_id = routed_question["question_id"]

        contexts.append(
            SimpleNamespace(
                planned_question_id=(
                    f"planned_question_v5_27_4_{index}_{child.objective_node_id}"
                ),
                routed_question_id=routed_question_id,
                prerequisite_id=f"prereq_child_question_{routed_question_id}",
                completion_target_id=f"completion_target_{routed_question_id}",
                answer_context_id=f"answer_context_{routed_question_id}",
                asking_node_id=character_system.objective_node_id,
                asking_node_label=character_system.label,
                asking_agent_id=getattr(asking_state, "agent_id", ""),
                child_node_id=child.objective_node_id,
                child_node_label=child.label,
                child_agent_id=getattr(child_state, "agent_id", ""),
                expected_parent_consumption_ref=(
                    f"expected_parent_consumption_{routed_question_id}"
                ),
                expected_completion_event="asking_node_consumes_child_answer",
            )
        )

    answer_context_report = SimpleNamespace(
        version="v5_24_2_pending_child_question_answer_context",
        built=True,
        report_id="v5_27_4_pending_child_question_answer_context_report",
        status=OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_STATUS_READY,
        tree_id=getattr(tree, "tree_id", ""),
        asking_node_id=character_system.objective_node_id,
        asking_node_label=character_system.label,
        asking_agent_id=getattr(asking_state, "agent_id", ""),
        source_route_execution_id=route_execution.execution_id,
        parent_question_id="v5_27_4_parent_question",
        answer_context_count=len(contexts),
        ready_answer_context_count=len(contexts),
        answer_contexts=contexts,
    )

    holder = {
        "registry": registry,
        "answer_context_report": answer_context_report,
    }

    packet_handler = make_child_answer_packet_runtime_handler(
        tree=tree,
        registry_holder=holder,
        result_id="v5_27_4_child_answer_packet_runtime_result",
        answer_packet_id_prefix="v5_27_4_child_answer_packet",
        built_at="2026-06-06T15:45:00+00:00",
        answered_at="2026-06-06T15:46:00+00:00",
    )

    packet_step = SimpleNamespace(
        step_id="v5_27_4_answer_child_question_step",
        step_type="answer_child_question",
    )

    packet_handler_result = packet_handler(packet_step)

    assert packet_handler_result.succeeded is True
    assert holder["child_answer_result"].built is True
    assert holder["child_answer_result"].built_answer_count == 3

    return tree, holder["registry"], story_outline, character_system, child_nodes, holder["child_answer_result"]


def test_child_answer_consumption_runtime_handler_contract_exists() -> None:
    import objective_agent_child_answer_consumption_runtime_handler

    source = inspect.getsource(objective_agent_child_answer_consumption_runtime_handler)

    assert (
        OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION
        == "v5_27_4_child_answer_consumption_runtime_handler"
    )
    assert "def make_child_answer_consumption_runtime_handler" in source
    assert "def build_child_answer_consumption_runtime_handler_report" in source
    assert "def validate_child_answer_consumption_runtime_handler_report" in source
    assert "def objective_agent_child_answer_consumption_runtime_handler_boundary_summary" in source

    print("PASS: child_answer_consumption_runtime_handler_contract_exists")
    print()


def test_child_answer_consumption_runtime_handler_preserves_existing_backend_file() -> None:
    assert (
        OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_VERSION
        == "v5_24_4_asking_node_consumes_child_answers"
    )

    report = build_child_answer_consumption_runtime_handler_report(
        report_id="v5_27_4_handler_report",
    )

    assert validate_child_answer_consumption_runtime_handler_report(report) == []
    assert report.wrapped_backend_version == OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_VERSION
    assert report.wraps_existing_backend is True
    assert report.replaces_existing_backend is False

    print("PASS: child_answer_consumption_runtime_handler_preserves_existing_backend_file")
    print(format_child_answer_consumption_runtime_handler_report(report))
    print()


def test_child_answer_consumption_runtime_handler_boundary_summary_states_adapter_only_rules() -> None:
    summary = objective_agent_child_answer_consumption_runtime_handler_boundary_summary()
    text = "\n".join(summary)

    assert "executor-compatible adapter" in text
    assert "existing child answer consumption runtime" in text
    assert "instead of replacing it" in text
    assert "consume_child_answer_packets_at_asking_node" in text
    assert "stores child_answer_consumption_result" in text
    assert "does not build child answer packets" in text
    assert "does not answer child questions" in text
    assert "does not complete child-question prerequisites" in text
    assert "does not roll prerequisite readiness" in text
    assert "does not build or consume uphill answers" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text
    assert "No organic growth" in text

    print("PASS: child_answer_consumption_runtime_handler_boundary_summary_states_adapter_only_rules")
    print()


def test_child_answer_consumption_runtime_handler_consumes_three_answer_packets() -> None:
    tree, registry, story_outline, character_system, child_nodes, child_answer_result = (
        prepare_child_answer_packet_result()
    )

    structure_before = child_ids_snapshot(tree)

    holder = {
        "registry": registry,
        "child_answer_result": child_answer_result,
    }

    handler = make_child_answer_consumption_runtime_handler(
        tree=tree,
        registry_holder=holder,
        result_id="v5_27_4_child_answer_consumption_runtime_result",
    )

    step = SimpleNamespace(
        step_id="v5_27_4_consume_child_answer_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    )

    handler_result = handler(step)
    result = holder["child_answer_consumption_result"]
    registry = holder["registry"]

    assert handler_result.succeeded is True
    assert handler_result.handler_id == "v5_27_4_child_answer_consumption_runtime_handler"
    assert handler_result.result_ref == "v5_27_4_child_answer_consumption_runtime_result"
    assert handler_result.mutated_agent_registry is True
    assert handler_result.mutated_node_metadata is True
    assert handler_result.created_runtime_tasks is False
    assert handler_result.mutated_runtime_topology is False
    assert handler_result.mutated_objective_tree_structure is False
    assert handler_result.called_live_provider is False
    assert handler_result.routed_or_controlled_judgment is False
    assert handler_result.blocking_flags == []

    assert result.version == OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_VERSION
    assert result.consumed is True
    assert result.result_id == "v5_27_4_child_answer_consumption_runtime_result"
    assert result.asking_node_id == character_system.objective_node_id
    assert result.asking_node_label == "Character System"
    assert result.parent_question_id == "v5_27_4_parent_question"
    assert result.child_answer_record_count == 3
    assert result.attempted_consumption_count == 3
    assert result.consumed_answer_count == 3
    assert result.blocked_consumption_count == 0
    assert len(result.consumed_answer_packet_ids) == 3
    assert len(result.prerequisite_ids_ready_for_completion) == 3
    assert len(result.consumption_records) == 3

    labels = [
        record.child_node_label
        for record in result.consumption_records
    ]

    assert labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    for record in result.consumption_records:
        assert record.consumption_attempted is True
        assert record.consumed is True
        assert record.answer_packet_id.startswith("v5_27_4_child_answer_packet_")
        assert record.routed_question_id.startswith("planned_downhill_question_")
        assert record.prerequisite_id.startswith("prereq_child_question_")
        assert record.prerequisite_completion_ready is True
        assert record.prerequisite_completion_deferred is True
        assert record.readiness_rollup_deferred is True
        assert record.would_mark_prerequisite_complete_now is False
        assert record.blocking_flags == []

    assert result.consumes_child_answers_at_asking_node is True
    assert result.mutates_asking_node_state is True
    assert result.marks_child_answer_packets_consumed is True
    assert result.stores_consumed_answers_on_asking_node is True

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
    assert result.calls_live_provider is False
    assert result.judgment_control_enabled is False

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: child_answer_consumption_runtime_handler_consumes_three_answer_packets")
    print(format_child_answer_consumption_runtime_result(result))
    print()


def test_child_answer_consumption_runtime_handler_result_is_scanner_compatible() -> None:
    tree, registry, story_outline, character_system, child_nodes, child_answer_result = (
        prepare_child_answer_packet_result()
    )

    holder = {
        "registry": registry,
        "child_answer_result": child_answer_result,
    }

    handler = make_child_answer_consumption_runtime_handler(
        tree=tree,
        registry_holder=holder,
        result_id="v5_27_4_scanner_compatible_child_answer_consumption_result",
    )

    step = SimpleNamespace(
        step_id="v5_27_4_consume_child_answer_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    )

    handler(step)

    child_answer_consumption_result = holder["child_answer_consumption_result"]

    scan_report = scan_runtime_eligible_steps(
        scan_id="v5_27_4_complete_child_question_prerequisite_scan",
        workflow=None,
        child_answer_result=child_answer_result,
        child_answer_consumption_result=child_answer_consumption_result,
    )

    assert scan_report.eligible_step_count == 1
    assert scan_report.eligible_steps[0].step_type == (
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE
    )
    assert scan_report.eligible_steps[0].expected_mutation.expected_result_ref == (
        "child_question_prerequisite_completion_result"
    )
    assert scan_report.eligible_steps[0].boundary.may_mutate_workflow is True
    assert scan_report.eligible_steps[0].boundary.may_mutate_node_metadata is False

    print("PASS: child_answer_consumption_runtime_handler_result_is_scanner_compatible")
    print()


def test_child_answer_consumption_runtime_handler_registers_through_handler_registry() -> None:
    tree, registry, story_outline, character_system, child_nodes, child_answer_result = (
        prepare_child_answer_packet_result()
    )

    holder = {
        "registry": registry,
        "child_answer_result": child_answer_result,
    }

    handler = make_child_answer_consumption_runtime_handler(
        tree=tree,
        registry_holder=holder,
        result_id="v5_27_4_registered_handler_consumption_result",
    )

    registry_contract = make_runtime_handler_registry(
        registry_id="v5_27_4_child_answer_consumption_handler_registry",
    )

    registry_contract = register_runtime_step_handler_direct(
        registry=registry_contract,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
        handler_id="v5_27_4_child_answer_consumption_handler",
        handler=handler,
        description="Consume child answer packets using existing V5.24.4 backend.",
        expected_result_ref="child_answer_consumption_runtime_result",
        may_mutate_agent_registry=True,
        may_mutate_node_metadata=True,
    )

    assert validate_runtime_handler_registry(registry_contract) == []

    handler_map = export_executor_step_handler_map(registry=registry_contract)

    assert OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER in handler_map

    step = SimpleNamespace(
        step_id="v5_27_4_registered_consume_child_answer_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    )

    handler_result = handler_map[OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER](
        step
    )

    assert handler_result.succeeded is True
    assert holder["child_answer_consumption_result"].consumed is True
    assert holder["child_answer_consumption_result"].consumed_answer_count == 3

    print("PASS: child_answer_consumption_runtime_handler_registers_through_handler_registry")
    print()


def test_child_answer_consumption_runtime_handler_blocks_missing_child_answer_result() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    holder = {
        "registry": registry,
    }

    handler = make_child_answer_consumption_runtime_handler(
        tree=tree,
        registry_holder=holder,
        result_id="v5_27_4_missing_child_answer_consumption_result",
    )

    step = SimpleNamespace(
        step_id="v5_27_4_missing_child_answer_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    )

    handler_result = handler(step)
    result = holder["child_answer_consumption_result"]

    assert handler_result.succeeded is False
    assert result.consumed is False
    assert "missing_child_answer_packet_runtime_result" in result.blocking_flags
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False

    print("PASS: child_answer_consumption_runtime_handler_blocks_missing_child_answer_result")
    print()


def test_child_answer_consumption_runtime_handler_serializes_report_to_plain_dict() -> None:
    report = build_child_answer_consumption_runtime_handler_report(
        report_id="v5_27_4_serialization_handler_report",
    )

    payload = report.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION
    assert payload["report_id"] == "v5_27_4_serialization_handler_report"
    assert payload["wraps_existing_backend"] is True
    assert payload["replaces_existing_backend"] is False
    assert payload["creates_runtime_tasks"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: child_answer_consumption_runtime_handler_serializes_report_to_plain_dict")
    print()


if __name__ == "__main__":
    test_child_answer_consumption_runtime_handler_contract_exists()
    test_child_answer_consumption_runtime_handler_preserves_existing_backend_file()
    test_child_answer_consumption_runtime_handler_boundary_summary_states_adapter_only_rules()
    test_child_answer_consumption_runtime_handler_consumes_three_answer_packets()
    test_child_answer_consumption_runtime_handler_result_is_scanner_compatible()
    test_child_answer_consumption_runtime_handler_registers_through_handler_registry()
    test_child_answer_consumption_runtime_handler_blocks_missing_child_answer_result()
    test_child_answer_consumption_runtime_handler_serializes_report_to_plain_dict()