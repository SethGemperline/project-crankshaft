from __future__ import annotations

import inspect

from objective_agent_child_answer_context_runtime import (
    OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_STATUS_BLOCKED,
    OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_STATUS_BUILT,
    OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_VERSION,
    build_child_answer_context_runtime_report_for_targets,
    format_child_answer_context_runtime_result,
    make_child_answer_context_runtime_handler,
    objective_agent_child_answer_context_runtime_boundary_summary,
    validate_child_answer_context_runtime_result,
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
)
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
    build_question_response_strategy_for_target_agent,
)
from objective_agent_registry import make_objective_agent_registry
from objective_agent_runtime_executor import make_runtime_step_handler_result
from objective_agent_runtime_handler_registry import (
    export_executor_step_handler_map,
    make_runtime_handler_registry,
    register_runtime_step_handler_direct,
    validate_runtime_handler_registry,
)
from objective_agent_runtime_scanner import scan_runtime_eligible_steps
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.27.2
# CHILD ANSWER CONTEXT RUNTIME HANDLER TESTS
# ============================================================
#
# What this test proves:
# - Runtime can build child answer contexts from routed child questions.
# - The result shape is scanner-compatible as answer_context_report.
# - The handler can be registered through the V5.27.1 handler registry.
#
# Boundary:
# - No child answer packet build.
# - No child answer consumption.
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


def prepare_routed_child_questions_for_character_system():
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
            "Ask immediate child character nodes for the local details needed "
            "before Character System answers uphill."
        ),
        reason="V5.27.2 child answer context runtime handler test.",
        requested_output="Prepare routed child answer contexts.",
        context_summary="Runtime should prepare child answer contexts only.",
        question_id="v5_27_2_parent_question",
        created_at="2026-06-06T15:00:00+00:00",
        routed_at="2026-06-06T15:01:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_27_2_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-06T15:02:00+00:00",
    )

    assert strategy_result.built is True

    plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_27_2_parent_question",
        plan_id="v5_27_2_child_question_plan",
        built_at="2026-06-06T15:03:00+00:00",
    )

    assert plan_result.built is True
    assert plan_result.plan is not None

    registry, route_execution = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=plan_result.plan,
        execution_id="v5_27_2_route_child_question_execution",
        preview_report_id="v5_27_2_route_child_question_preview",
        routed_at="2026-06-06T15:04:00+00:00",
    )

    assert route_execution.executed is True
    assert route_execution.routed_route_count == 3

    return tree, registry, story_outline, character_system, child_nodes, route_execution


def test_child_answer_context_runtime_contract_exists() -> None:
    import objective_agent_child_answer_context_runtime

    source = inspect.getsource(objective_agent_child_answer_context_runtime)

    assert (
        OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_VERSION
        == "v5_27_2_child_answer_context_runtime_handler"
    )
    assert "class ObjectiveAgentChildAnswerContextRecord" in source
    assert "class ObjectiveAgentChildAnswerContextRuntimeResult" in source
    assert "def build_child_answer_context_runtime_report_for_targets" in source
    assert "def make_child_answer_context_runtime_handler" in source
    assert "def validate_child_answer_context_runtime_result" in source
    assert "def format_child_answer_context_runtime_result" in source
    assert "def objective_agent_child_answer_context_runtime_boundary_summary" in source

    print("PASS: child_answer_context_runtime_contract_exists")
    print()


def test_child_answer_context_runtime_boundary_summary_states_context_only_rules() -> None:
    summary = objective_agent_child_answer_context_runtime_boundary_summary()
    text = "\n".join(summary)

    assert "child answer contexts" in text
    assert "routed child downhill questions" in text
    assert "V5.21.3 downhill question intake backend" in text
    assert "answer-readiness metadata" in text
    assert "scanner-compatible answer_context_report" in text
    assert "executor-compatible runtime handler" in text
    assert "does not build child answer packets" in text
    assert "does not consume child answers" in text
    assert "does not complete child-question prerequisites" in text
    assert "does not roll prerequisite readiness" in text
    assert "does not build or consume uphill answers" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text
    assert "No organic growth" in text

    print("PASS: child_answer_context_runtime_boundary_summary_states_context_only_rules")
    print()


def test_child_answer_context_runtime_builds_three_ready_contexts() -> None:
    tree, registry, story_outline, character_system, child_nodes, route_execution = (
        prepare_routed_child_questions_for_character_system()
    )

    structure_before = child_ids_snapshot(tree)

    registry, result = build_child_answer_context_runtime_report_for_targets(
        tree=tree,
        registry=registry,
        target_node_ids=[
            child.objective_node_id
            for child in child_nodes
        ],
        report_id="v5_27_2_child_answer_context_report",
        built_at="2026-06-06T15:05:00+00:00",
        applied_at="2026-06-06T15:06:00+00:00",
    )

    blockers = validate_child_answer_context_runtime_result(result)

    assert blockers == []
    assert result.version == OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_VERSION
    assert result.built is True
    assert result.status == OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_STATUS_BUILT
    assert result.report_id == "v5_27_2_child_answer_context_report"

    assert result.asking_node_id == character_system.objective_node_id
    assert result.asking_node_label == "Character System"

    assert result.answer_context_count == 3
    assert result.ready_answer_context_count == 3
    assert result.blocked_answer_context_count == 0
    assert len(result.context_records) == 3

    labels = [
        record.target_node_label
        for record in result.context_records
    ]

    assert labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    for record in result.context_records:
        assert record.applied is True
        assert record.answer_context_ready is True
        assert record.target_state_updated is True
        assert record.node_metadata_refreshed is True
        assert record.source_node_id == character_system.objective_node_id
        assert record.source_node_label == "Character System"
        assert record.selected_question_id.startswith("planned_downhill_question_")
        assert record.answer_context is not None
        assert record.answer_context.expected_answer_direction == "uphill"
        assert record.blocking_flags == []

    assert result.mutates_agent_registry is True
    assert result.mutates_node_metadata is True

    assert result.builds_child_answer_packets is False
    assert result.consumes_child_answers is False
    assert result.completes_child_question_prerequisites is False
    assert result.rolls_prerequisite_readiness is False
    assert result.builds_uphill_answers is False
    assert result.consumes_uphill_answers is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False
    assert result.calls_live_provider is False
    assert result.judgment_control_enabled is False
    assert result.organic_growth_enabled is False

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: child_answer_context_runtime_builds_three_ready_contexts")
    print(format_child_answer_context_runtime_result(result))
    print()


def test_child_answer_context_runtime_result_is_scanner_compatible() -> None:
    tree, registry, story_outline, character_system, child_nodes, route_execution = (
        prepare_routed_child_questions_for_character_system()
    )

    registry, result = build_child_answer_context_runtime_report_for_targets(
        tree=tree,
        registry=registry,
        target_node_ids=[
            child.objective_node_id
            for child in child_nodes
        ],
        report_id="v5_27_2_scanner_compatible_context_report",
    )

    scan_report = scan_runtime_eligible_steps(
        scan_id="v5_27_2_answer_child_question_scan",
        workflow=None,
        answer_context_report=result,
        child_answer_result=None,
    )

    assert scan_report.eligible_step_count == 1
    assert scan_report.eligible_steps[0].step_type == (
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION
    )
    assert scan_report.eligible_steps[0].expected_mutation.expected_result_ref == (
        "child_answer_packet_runtime_result"
    )
    assert scan_report.eligible_steps[0].boundary.may_mutate_agent_registry is True
    assert scan_report.eligible_steps[0].boundary.may_mutate_node_metadata is True

    print("PASS: child_answer_context_runtime_result_is_scanner_compatible")
    print()


def test_child_answer_context_runtime_handler_registers_and_executes_without_packet_build() -> None:
    tree, registry, story_outline, character_system, child_nodes, route_execution = (
        prepare_routed_child_questions_for_character_system()
    )

    holder = {
        "registry": registry,
    }

    handler = make_child_answer_context_runtime_handler(
        tree=tree,
        registry_holder=holder,
        target_node_ids=[
            child.objective_node_id
            for child in child_nodes
        ],
        report_id="v5_27_2_handler_context_report",
        built_at="2026-06-06T15:07:00+00:00",
        applied_at="2026-06-06T15:08:00+00:00",
    )

    registry_contract = make_runtime_handler_registry(
        registry_id="v5_27_2_context_handler_registry",
    )

    registry_contract = register_runtime_step_handler_direct(
        registry=registry_contract,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        handler_id="v5_27_2_child_answer_context_handler",
        handler=handler,
        description="Prepare child answer contexts before packet build.",
        expected_result_ref="answer_context_report",
        may_mutate_agent_registry=True,
        may_mutate_node_metadata=True,
    )

    assert validate_runtime_handler_registry(registry_contract) == []

    handler_map = export_executor_step_handler_map(registry=registry_contract)

    assert OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION in handler_map

    step = type(
        "RuntimeStepStub",
        (),
        {
            "step_id": "v5_27_2_answer_child_question_step",
            "step_type": OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        },
    )()

    handler_result = handler_map[OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION](
        step
    )

    result = holder["answer_context_report"]

    assert handler_result.succeeded is True
    assert handler_result.handler_id == "v5_27_2_child_answer_context_runtime_handler"
    assert handler_result.result_ref == "v5_27_2_handler_context_report"
    assert handler_result.mutated_agent_registry is True
    assert handler_result.mutated_node_metadata is True
    assert handler_result.created_runtime_tasks is False
    assert handler_result.mutated_runtime_topology is False
    assert handler_result.mutated_objective_tree_structure is False
    assert handler_result.called_live_provider is False
    assert handler_result.routed_or_controlled_judgment is False
    assert handler_result.blocking_flags == []

    assert result.built is True
    assert result.ready_answer_context_count == 3
    assert result.builds_child_answer_packets is False

    print("PASS: child_answer_context_runtime_handler_registers_and_executes_without_packet_build")
    print()


def test_child_answer_context_runtime_blocks_missing_targets() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, result = build_child_answer_context_runtime_report_for_targets(
        tree=tree,
        registry=registry,
        target_node_ids=[],
        report_id="v5_27_2_missing_targets_context_report",
    )

    assert result.built is False
    assert result.status == OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_STATUS_BLOCKED
    assert "missing_target_node_ids" in result.blocking_flags
    assert result.mutates_agent_registry is False
    assert result.mutates_node_metadata is False

    print("PASS: child_answer_context_runtime_blocks_missing_targets")
    print()


def test_child_answer_context_runtime_serializes_to_plain_dict() -> None:
    tree, registry, story_outline, character_system, child_nodes, route_execution = (
        prepare_routed_child_questions_for_character_system()
    )

    registry, result = build_child_answer_context_runtime_report_for_targets(
        tree=tree,
        registry=registry,
        target_node_ids=[
            child.objective_node_id
            for child in child_nodes
        ],
        report_id="v5_27_2_serialization_context_report",
    )

    payload = result.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_VERSION
    assert payload["report_id"] == "v5_27_2_serialization_context_report"
    assert payload["built"] is True
    assert payload["answer_context_count"] == 3
    assert payload["ready_answer_context_count"] == 3
    assert payload["context_records"][0]["answer_context"]["expected_answer_direction"] == "uphill"
    assert payload["builds_child_answer_packets"] is False
    assert payload["creates_runtime_tasks"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: child_answer_context_runtime_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_child_answer_context_runtime_contract_exists()
    test_child_answer_context_runtime_boundary_summary_states_context_only_rules()
    test_child_answer_context_runtime_builds_three_ready_contexts()
    test_child_answer_context_runtime_result_is_scanner_compatible()
    test_child_answer_context_runtime_handler_registers_and_executes_without_packet_build()
    test_child_answer_context_runtime_blocks_missing_targets()
    test_child_answer_context_runtime_serializes_to_plain_dict()