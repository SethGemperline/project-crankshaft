from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_agent_child_answer_consumption_runtime_handler import (
    make_child_answer_consumption_runtime_handler,
)
from objective_agent_child_answer_packet_runtime_handler import (
    make_child_answer_packet_runtime_handler,
)
from objective_agent_child_question_answer_context import (
    OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_STATUS_READY,
)
from objective_agent_child_question_prerequisite_completion import (
    OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_VERSION,
    format_child_question_prerequisite_completion_result,
)
from objective_agent_child_question_prerequisite_completion_runtime_handler import (
    OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_RUNTIME_HANDLER_VERSION,
    build_child_question_prerequisite_completion_runtime_handler_report,
    format_child_question_prerequisite_completion_runtime_handler_report,
    make_child_question_prerequisite_completion_runtime_handler,
    objective_agent_child_question_prerequisite_completion_runtime_handler_boundary_summary,
    validate_child_question_prerequisite_completion_runtime_handler_report,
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
from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
    build_bidirectional_growth_workflow_unit_from_v522_plans,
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
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.27.5
# CHILD QUESTION PREREQUISITE COMPLETION RUNTIME HANDLER TESTS
# ============================================================
#
# What this test proves:
# - V5.27.5 does not overwrite the existing V5.24.5 completion backend.
# - V5.27.5 wraps the existing backend in an executor-compatible handler.
# - The handler completes child-question prerequisites from consumed child answers.
# - The handler stores the updated workflow back into the runtime holder.
#
# Boundary:
# - No child question routing inside this handler.
# - No child answer packet build inside this handler.
# - No child answer consumption inside this handler.
# - No leaf work.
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


def prepare_child_answer_consumption_result_and_workflow():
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
        reason="V5.27.5 child-question prerequisite completion runtime handler test.",
        requested_output="Complete child-question prerequisites after consumed child answers.",
        context_summary="Runtime should complete child-question prerequisites only.",
        question_id="v5_27_5_parent_question",
        created_at="2026-06-06T16:00:00+00:00",
        routed_at="2026-06-06T16:01:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_27_5_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-06T16:02:00+00:00",
    )

    assert strategy_result.built is True

    plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_27_5_parent_question",
        plan_id="v5_27_5_child_question_plan",
        built_at="2026-06-06T16:03:00+00:00",
    )

    assert plan_result.built is True
    assert plan_result.plan is not None

    workflow = build_bidirectional_growth_workflow_unit_from_v522_plans(
        child_question_plan=plan_result.plan,
        workflow_id="v5_27_5_character_system_workflow",
        created_at="2026-06-06T16:03:30+00:00",
    )

    assert workflow.required_prerequisite_count == 3
    assert workflow.pending_prerequisite_count == 3

    registry, route_execution = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=plan_result.plan,
        execution_id="v5_27_5_route_child_question_execution",
        preview_report_id="v5_27_5_route_child_question_preview",
        routed_at="2026-06-06T16:04:00+00:00",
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
                    f"planned_question_v5_27_5_{index}_{child.objective_node_id}"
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
        report_id="v5_27_5_pending_child_question_answer_context_report",
        status=OBJECTIVE_AGENT_CHILD_QUESTION_ANSWER_CONTEXT_STATUS_READY,
        tree_id=getattr(tree, "tree_id", ""),
        asking_node_id=character_system.objective_node_id,
        asking_node_label=character_system.label,
        asking_agent_id=getattr(asking_state, "agent_id", ""),
        source_route_execution_id=route_execution.execution_id,
        parent_question_id="v5_27_5_parent_question",
        answer_context_count=len(contexts),
        ready_answer_context_count=len(contexts),
        answer_contexts=contexts,
    )

    holder = {
        "registry": registry,
        "workflow": workflow,
        "answer_context_report": answer_context_report,
    }

    packet_handler = make_child_answer_packet_runtime_handler(
        tree=tree,
        registry_holder=holder,
        result_id="v5_27_5_child_answer_packet_runtime_result",
        answer_packet_id_prefix="v5_27_5_child_answer_packet",
        built_at="2026-06-06T16:05:00+00:00",
        answered_at="2026-06-06T16:06:00+00:00",
    )

    packet_handler(
        SimpleNamespace(
            step_id="v5_27_5_answer_child_question_step",
            step_type="answer_child_question",
        )
    )

    assert holder["child_answer_result"].built is True
    assert holder["child_answer_result"].built_answer_count == 3

    consumption_handler = make_child_answer_consumption_runtime_handler(
        tree=tree,
        registry_holder=holder,
        result_id="v5_27_5_child_answer_consumption_runtime_result",
    )

    consumption_handler(
        SimpleNamespace(
            step_id="v5_27_5_consume_child_answer_step",
            step_type="consume_child_answer",
        )
    )

    assert holder["child_answer_consumption_result"].consumed is True
    assert holder["child_answer_consumption_result"].consumed_answer_count == 3

    return tree, holder, story_outline, character_system, child_nodes


def test_child_question_prerequisite_completion_runtime_handler_contract_exists() -> None:
    import objective_agent_child_question_prerequisite_completion_runtime_handler

    source = inspect.getsource(
        objective_agent_child_question_prerequisite_completion_runtime_handler
    )

    assert (
        OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_RUNTIME_HANDLER_VERSION
        == "v5_27_5_child_question_prerequisite_completion_runtime_handler"
    )
    assert "def make_child_question_prerequisite_completion_runtime_handler" in source
    assert "def build_child_question_prerequisite_completion_runtime_handler_report" in source
    assert "def validate_child_question_prerequisite_completion_runtime_handler_report" in source
    assert "def objective_agent_child_question_prerequisite_completion_runtime_handler_boundary_summary" in source

    print("PASS: child_question_prerequisite_completion_runtime_handler_contract_exists")
    print()


def test_child_question_prerequisite_completion_runtime_handler_preserves_existing_backend_file() -> None:
    assert (
        OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_VERSION
        == "v5_24_5_child_question_prerequisite_completion_rollup"
    )

    report = build_child_question_prerequisite_completion_runtime_handler_report(
        report_id="v5_27_5_handler_report",
    )

    assert validate_child_question_prerequisite_completion_runtime_handler_report(report) == []
    assert report.wrapped_backend_version == (
        OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_VERSION
    )
    assert report.wraps_existing_backend is True
    assert report.replaces_existing_backend is False

    print("PASS: child_question_prerequisite_completion_runtime_handler_preserves_existing_backend_file")
    print(format_child_question_prerequisite_completion_runtime_handler_report(report))
    print()


def test_child_question_prerequisite_completion_runtime_handler_boundary_summary_states_adapter_only_rules() -> None:
    summary = (
        objective_agent_child_question_prerequisite_completion_runtime_handler_boundary_summary()
    )
    text = "\n".join(summary)

    assert "executor-compatible adapter" in text
    assert "existing child-question prerequisite completion backend" in text
    assert "instead of replacing it" in text
    assert "complete_child_question_prerequisites_from_consumed_answers" in text
    assert "stores child_question_prerequisite_completion_result" in text
    assert "stores updated_workflow" in text
    assert "marks child-question prerequisites complete" in text
    assert "rebuilds workflow readiness" in text
    assert "does not route child questions" in text
    assert "does not answer child questions" in text
    assert "does not build child answer packets" in text
    assert "does not consume child answers" in text
    assert "does not create leaf tasks" in text
    assert "does not build or consume uphill answers" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text
    assert "No organic growth" in text

    print("PASS: child_question_prerequisite_completion_runtime_handler_boundary_summary_states_adapter_only_rules")
    print()


def test_child_question_prerequisite_completion_runtime_handler_completes_three_prerequisites() -> None:
    tree, holder, story_outline, character_system, child_nodes = (
        prepare_child_answer_consumption_result_and_workflow()
    )

    structure_before = child_ids_snapshot(tree)

    workflow_before = holder["workflow"]

    handler = make_child_question_prerequisite_completion_runtime_handler(
        registry_holder=holder,
        result_id="v5_27_5_child_question_prerequisite_completion_result",
    )

    step = SimpleNamespace(
        step_id="v5_27_5_complete_child_question_prerequisite_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    )

    handler_result = handler(step)
    result = holder["child_question_prerequisite_completion_result"]
    workflow_after = holder["workflow"]

    assert handler_result.succeeded is True
    assert handler_result.handler_id == (
        "v5_27_5_child_question_prerequisite_completion_runtime_handler"
    )
    assert handler_result.result_ref == (
        "v5_27_5_child_question_prerequisite_completion_result"
    )
    assert handler_result.mutated_workflow is True
    assert handler_result.mutated_node_metadata is False
    assert handler_result.created_runtime_tasks is False
    assert handler_result.mutated_runtime_topology is False
    assert handler_result.mutated_objective_tree_structure is False
    assert handler_result.called_live_provider is False
    assert handler_result.routed_or_controlled_judgment is False
    assert handler_result.blocking_flags == []

    assert result.version == OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_VERSION
    assert result.completed is True
    assert result.result_id == "v5_27_5_child_question_prerequisite_completion_result"
    assert result.workflow_id == "v5_27_5_character_system_workflow"
    assert result.asking_node_id == character_system.objective_node_id
    assert result.asking_node_label == "Character System"
    assert result.parent_question_id == "v5_27_5_parent_question"

    assert result.child_question_prerequisite_count == 3
    assert result.consumed_child_answer_count == 3
    assert result.attempted_completion_count == 3
    assert result.completed_prerequisite_count == 3
    assert result.blocked_completion_count == 0

    assert result.complete_prerequisite_count_before == 0
    assert result.complete_prerequisite_count_after == 3
    assert result.pending_prerequisite_count_before == 3
    assert result.pending_prerequisite_count_after == 0
    assert result.ready_to_answer_uphill_before is False
    assert result.ready_to_answer_uphill_after is True
    assert result.all_required_prerequisites_complete_after is True
    assert result.workflow_status_after == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY

    assert len(result.completed_prerequisite_ids) == 3
    assert len(result.completion_records) == 3

    labels = [
        record.child_node_label
        for record in result.completion_records
    ]

    assert labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    for record in result.completion_records:
        assert record.completion_attempted is True
        assert record.completed is True
        assert record.status_after == OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE
        assert record.answer_packet_id.startswith("v5_27_5_child_answer_packet_")
        assert record.blocking_flags == []

    assert workflow_before.ready_to_answer_uphill is False
    assert workflow_after.ready_to_answer_uphill is True
    assert workflow_after.complete_prerequisite_count == 3
    assert workflow_after.pending_prerequisite_count == 0

    assert result.marks_child_question_prerequisites_complete is True
    assert result.rolls_up_workflow_readiness is True

    assert result.routes_child_questions is False
    assert result.answers_child_questions is False
    assert result.builds_child_answer_packets is False
    assert result.consumes_child_answers_at_asking_node is False
    assert result.creates_leaf_tasks is False
    assert result.executes_leaf_tasks is False
    assert result.consumes_leaf_results is False
    assert result.builds_original_parent_uphill_answer is False
    assert result.consumes_original_parent_uphill_answer is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False
    assert result.calls_live_provider is False
    assert result.judgment_control_enabled is False

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: child_question_prerequisite_completion_runtime_handler_completes_three_prerequisites")
    print(format_child_question_prerequisite_completion_result(result))
    print()


def test_child_question_prerequisite_completion_runtime_handler_registers_through_handler_registry() -> None:
    tree, holder, story_outline, character_system, child_nodes = (
        prepare_child_answer_consumption_result_and_workflow()
    )

    handler = make_child_question_prerequisite_completion_runtime_handler(
        registry_holder=holder,
        result_id="v5_27_5_registered_handler_completion_result",
    )

    registry_contract = make_runtime_handler_registry(
        registry_id="v5_27_5_child_question_prerequisite_completion_handler_registry",
    )

    registry_contract = register_runtime_step_handler_direct(
        registry=registry_contract,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
        handler_id="v5_27_5_child_question_prerequisite_completion_handler",
        handler=handler,
        description="Complete child-question prerequisites using existing V5.24.5 backend.",
        expected_result_ref="child_question_prerequisite_completion_result",
        may_mutate_workflow=True,
    )

    assert validate_runtime_handler_registry(registry_contract) == []

    handler_map = export_executor_step_handler_map(registry=registry_contract)

    assert OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE in handler_map

    step = SimpleNamespace(
        step_id="v5_27_5_registered_completion_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    )

    handler_result = handler_map[
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE
    ](step)

    assert handler_result.succeeded is True
    assert holder["child_question_prerequisite_completion_result"].completed is True
    assert holder["workflow"].ready_to_answer_uphill is True

    print("PASS: child_question_prerequisite_completion_runtime_handler_registers_through_handler_registry")
    print()


def test_child_question_prerequisite_completion_runtime_handler_result_is_scanner_compatible() -> None:
    tree, holder, story_outline, character_system, child_nodes = (
        prepare_child_answer_consumption_result_and_workflow()
    )

    handler = make_child_question_prerequisite_completion_runtime_handler(
        registry_holder=holder,
        result_id="v5_27_5_scanner_compatible_completion_result",
    )

    step = SimpleNamespace(
        step_id="v5_27_5_scanner_completion_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    )

    handler(step)

    scan_report = scan_runtime_eligible_steps(
        scan_id="v5_27_5_ready_workflow_scan",
        workflow=holder["workflow"],
        child_answer_consumption_result=holder["child_answer_consumption_result"],
        child_question_completion_result=holder[
            "child_question_prerequisite_completion_result"
        ],
    )

    assert scan_report.candidate_step_count >= 1
    assert holder["workflow"].ready_to_answer_uphill is True

    print("PASS: child_question_prerequisite_completion_runtime_handler_result_is_scanner_compatible")
    print()


def test_child_question_prerequisite_completion_runtime_handler_blocks_missing_consumption_result() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")

    registry = make_objective_agent_registry()

    workflow = build_bidirectional_growth_workflow_unit_from_v522_plans(
        workflow_id="v5_27_5_missing_consumption_workflow",
        created_at="2026-06-06T16:09:00+00:00",
    )
    holder = {
        "registry": registry,
        "workflow": workflow,
    }

    handler = make_child_question_prerequisite_completion_runtime_handler(
        registry_holder=holder,
        result_id="v5_27_5_missing_consumption_completion_result",
    )

    step = SimpleNamespace(
        step_id="v5_27_5_missing_consumption_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    )

    handler_result = handler(step)
    result = holder["child_question_prerequisite_completion_result"]

    assert handler_result.succeeded is False
    assert result.completed is False
    assert "missing_child_answer_consumption_result" in result.blocking_flags
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False

    print("PASS: child_question_prerequisite_completion_runtime_handler_blocks_missing_consumption_result")
    print()


def test_child_question_prerequisite_completion_runtime_handler_serializes_report_to_plain_dict() -> None:
    report = build_child_question_prerequisite_completion_runtime_handler_report(
        report_id="v5_27_5_serialization_handler_report",
    )

    payload = report.to_dict()

    assert (
        payload["version"]
        == OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_RUNTIME_HANDLER_VERSION
    )
    assert payload["report_id"] == "v5_27_5_serialization_handler_report"
    assert payload["wraps_existing_backend"] is True
    assert payload["replaces_existing_backend"] is False
    assert payload["creates_runtime_tasks"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: child_question_prerequisite_completion_runtime_handler_serializes_report_to_plain_dict")
    print()


if __name__ == "__main__":
    test_child_question_prerequisite_completion_runtime_handler_contract_exists()
    test_child_question_prerequisite_completion_runtime_handler_preserves_existing_backend_file()
    test_child_question_prerequisite_completion_runtime_handler_boundary_summary_states_adapter_only_rules()
    test_child_question_prerequisite_completion_runtime_handler_completes_three_prerequisites()
    test_child_question_prerequisite_completion_runtime_handler_registers_through_handler_registry()
    test_child_question_prerequisite_completion_runtime_handler_result_is_scanner_compatible()
    test_child_question_prerequisite_completion_runtime_handler_blocks_missing_consumption_result()
    test_child_question_prerequisite_completion_runtime_handler_serializes_report_to_plain_dict()