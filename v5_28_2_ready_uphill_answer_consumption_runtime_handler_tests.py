from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_agent_ready_uphill_answer_consumption import (
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_VERSION,
    format_ready_uphill_answer_consumption_result,
)
from objective_agent_ready_uphill_answer_consumption_runtime_handler import (
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION,
    build_ready_uphill_answer_consumption_runtime_handler_report,
    format_ready_uphill_answer_consumption_runtime_handler_report,
    make_ready_uphill_answer_consumption_runtime_handler,
    objective_agent_ready_uphill_answer_consumption_runtime_handler_boundary_summary,
    validate_ready_uphill_answer_consumption_runtime_handler_report,
)
from objective_agent_registry import get_objective_agent_state_for_node
from objective_agent_runtime_handler_registry import (
    export_executor_step_handler_map,
    make_runtime_handler_registry,
    register_runtime_step_handler_direct,
    validate_runtime_handler_registry,
)
from objective_agent_runtime_scanner import scan_runtime_eligible_steps
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static
from v5_23_11_parent_consumes_ready_uphill_answer_tests import (
    prepare_built_ready_uphill_answer,
)


# ============================================================
# PROJECT CRANKSHAFT V5.28.2
# READY UPHILL ANSWER CONSUMPTION RUNTIME HANDLER TESTS
# ============================================================
#
# What this test proves:
# - V5.28.2 does not overwrite the existing V5.23.11 parent-consumption backend.
# - V5.28.2 wraps the existing backend in an executor-compatible handler.
# - The handler consumes a ready uphill answer packet at the parent/source node.
# - The consumed result suppresses further consume_uphill_answer scanner eligibility.
#
# Boundary:
# - No new answer generation.
# - No child question routing.
# - No descendant child answering.
# - No leaf work.
# - No parent/higher packet build.
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No Judgment routing/control.
# - No organic growth.


def child_ids_snapshot(tree):
    return {
        node_id: list(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }


def test_ready_uphill_answer_consumption_runtime_handler_contract_exists() -> None:
    import objective_agent_ready_uphill_answer_consumption_runtime_handler

    source = inspect.getsource(
        objective_agent_ready_uphill_answer_consumption_runtime_handler
    )

    assert (
        OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION
        == "v5_28_2_ready_uphill_answer_consumption_runtime_handler"
    )
    assert "def make_ready_uphill_answer_consumption_runtime_handler" in source
    assert "def build_ready_uphill_answer_consumption_runtime_handler_report" in source
    assert "def validate_ready_uphill_answer_consumption_runtime_handler_report" in source
    assert "def objective_agent_ready_uphill_answer_consumption_runtime_handler_boundary_summary" in source

    print("PASS: ready_uphill_answer_consumption_runtime_handler_contract_exists")
    print()


def test_ready_uphill_answer_consumption_runtime_handler_preserves_existing_backend_file() -> None:
    assert (
        OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_VERSION
        == "v5_23_11_parent_consumes_ready_uphill_answer"
    )

    report = build_ready_uphill_answer_consumption_runtime_handler_report(
        report_id="v5_28_2_handler_report",
    )

    assert validate_ready_uphill_answer_consumption_runtime_handler_report(report) == []
    assert report.wrapped_backend_version == (
        OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_VERSION
    )
    assert report.wraps_existing_backend is True
    assert report.replaces_existing_backend is False

    print("PASS: ready_uphill_answer_consumption_runtime_handler_preserves_existing_backend_file")
    print(format_ready_uphill_answer_consumption_runtime_handler_report(report))
    print()


def test_ready_uphill_answer_consumption_runtime_handler_boundary_summary_states_adapter_only_rules() -> None:
    summary = objective_agent_ready_uphill_answer_consumption_runtime_handler_boundary_summary()
    text = "\n".join(summary)

    assert "executor-compatible adapter" in text
    assert "existing ready uphill answer consumption backend" in text
    assert "instead of replacing it" in text
    assert "consume_ready_uphill_answer_at_parent" in text
    assert "stores ready_answer_consumption_result" in text
    assert "already-built uphill answer" in text
    assert "parent/source node" in text
    assert "marks the child/workstream answer packet consumed" in text
    assert "does not generate a new answer" in text
    assert "does not route child questions" in text
    assert "does not answer descendant child questions" in text
    assert "does not create leaf tasks" in text
    assert "does not execute leaf tasks" in text
    assert "does not consume leaf results" in text
    assert "does not build parent/higher packets" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text
    assert "No organic growth" in text

    print("PASS: ready_uphill_answer_consumption_runtime_handler_boundary_summary_states_adapter_only_rules")
    print()


def test_ready_uphill_answer_consumption_runtime_handler_consumes_ready_answer_at_parent() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        workflow,
        readiness_result,
        ready_answer_result,
    ) = prepare_built_ready_uphill_answer()

    structure_before = child_ids_snapshot(tree)

    holder = {
        "registry": registry,
        "workflow": workflow,
        "ready_answer_result": ready_answer_result,
    }

    handler = make_ready_uphill_answer_consumption_runtime_handler(
        tree=tree,
        registry_holder=holder,
        consumption_id="v5_28_2_ready_uphill_answer_consumption_result",
        consumed_at="2026-06-06T17:20:00+00:00",
    )

    step = SimpleNamespace(
        step_id="v5_28_2_consume_uphill_answer_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
    )

    handler_result = handler(step)
    result = holder["ready_answer_consumption_result"]
    registry = holder["registry"]

    assert handler_result.succeeded is True
    assert handler_result.handler_id == (
        "v5_28_2_ready_uphill_answer_consumption_runtime_handler"
    )
    assert handler_result.result_ref == "v5_28_2_ready_uphill_answer_consumption_result"
    assert handler_result.mutated_agent_registry is True
    assert handler_result.mutated_node_metadata is True
    assert handler_result.created_runtime_tasks is False
    assert handler_result.mutated_runtime_topology is False
    assert handler_result.mutated_objective_tree_structure is False
    assert handler_result.called_live_provider is False
    assert handler_result.routed_or_controlled_judgment is False
    assert handler_result.blocking_flags == []

    assert result.version == OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_VERSION
    assert result.consumed is True
    assert result.consumption_id == "v5_28_2_ready_uphill_answer_consumption_result"
    assert result.workflow_id == workflow.workflow_id
    assert result.workflow_status == workflow.status

    assert result.parent_node_id == story_outline.objective_node_id
    assert result.parent_node_label == "Story Outline"
    assert result.child_node_id == character_system.objective_node_id
    assert result.child_node_label == "Character System"

    assert result.ready_answer_id == ready_answer_result.answer_id
    assert result.ready_answer_status == ready_answer_result.status
    assert result.answer_packet_id == ready_answer_result.answer_packet_id
    assert result.question_id == workflow.parent_question_id
    assert result.consumed_answer_count == 1

    assert result.consumes_uphill_answer_at_parent is True
    assert result.mutates_parent_agent_state is True
    assert result.marks_child_answer_packet_consumed is True
    assert result.stores_consumed_answer_on_parent_state is True

    assert result.generates_new_answer is False
    assert result.routes_child_questions is False
    assert result.answers_descendant_child_questions is False
    assert result.realizes_leaf_tasks is False
    assert result.executes_leaf_tasks is False
    assert result.consumes_leaf_results is False
    assert result.builds_parent_or_higher_packets is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False
    assert result.calls_live_provider is False
    assert result.judgment_control_enabled is False

    parent_state = get_objective_agent_state_for_node(
        registry,
        story_outline.objective_node_id,
    )
    child_state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert parent_state is not None
    assert child_state is not None
    assert result.parent_state_updated is True
    assert result.child_state_updated is True
    assert result.parent_node_metadata_refreshed is True
    assert result.child_node_metadata_refreshed is True

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: ready_uphill_answer_consumption_runtime_handler_consumes_ready_answer_at_parent")
    print(format_ready_uphill_answer_consumption_result(result))
    print()


def test_ready_uphill_answer_consumption_runtime_handler_result_suppresses_scanner_candidate() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        workflow,
        readiness_result,
        ready_answer_result,
    ) = prepare_built_ready_uphill_answer()

    holder = {
        "registry": registry,
        "workflow": workflow,
        "ready_answer_result": ready_answer_result,
    }

    handler = make_ready_uphill_answer_consumption_runtime_handler(
        tree=tree,
        registry_holder=holder,
        consumption_id="v5_28_2_scanner_compatible_consumption_result",
    )

    step = SimpleNamespace(
        step_id="v5_28_2_consume_uphill_answer_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
    )

    handler(step)

    scan_report = scan_runtime_eligible_steps(
        scan_id="v5_28_2_after_consume_uphill_answer_scan",
        workflow=workflow,
        ready_answer_result=ready_answer_result,
        ready_answer_consumption_result=holder["ready_answer_consumption_result"],
    )

    assert holder["ready_answer_consumption_result"].consumed is True
    assert scan_report.eligible_step_count == 0
    assert OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER not in (
        scan_report.candidate_step_types
    )

    print("PASS: ready_uphill_answer_consumption_runtime_handler_result_suppresses_scanner_candidate")
    print()


def test_ready_uphill_answer_consumption_runtime_handler_registers_through_handler_registry() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        workflow,
        readiness_result,
        ready_answer_result,
    ) = prepare_built_ready_uphill_answer()

    holder = {
        "registry": registry,
        "workflow": workflow,
        "ready_answer_result": ready_answer_result,
    }

    handler = make_ready_uphill_answer_consumption_runtime_handler(
        tree=tree,
        registry_holder=holder,
        consumption_id="v5_28_2_registered_consumption_result",
    )

    registry_contract = make_runtime_handler_registry(
        registry_id="v5_28_2_ready_uphill_answer_consumption_handler_registry",
    )

    registry_contract = register_runtime_step_handler_direct(
        registry=registry_contract,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
        handler_id="v5_28_2_ready_uphill_answer_consumption_handler",
        handler=handler,
        description="Consume ready uphill answer using existing V5.23.11 backend.",
        expected_result_ref="ready_uphill_answer_consumption_result",
        may_mutate_agent_registry=True,
        may_mutate_node_metadata=True,
    )

    assert validate_runtime_handler_registry(registry_contract) == []

    handler_map = export_executor_step_handler_map(registry=registry_contract)

    assert OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER in handler_map

    step = SimpleNamespace(
        step_id="v5_28_2_registered_consume_uphill_answer_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
    )

    handler_result = handler_map[
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER
    ](step)

    assert handler_result.succeeded is True
    assert holder["ready_answer_consumption_result"].consumed is True
    assert holder["ready_answer_consumption_result"].consumed_answer_count == 1

    print("PASS: ready_uphill_answer_consumption_runtime_handler_registers_through_handler_registry")
    print()


def test_ready_uphill_answer_consumption_runtime_handler_blocks_missing_ready_answer() -> None:
    tree = build_default_novel_objective_tree_static()

    holder = {
        "registry": None,
        "workflow": None,
    }

    handler = make_ready_uphill_answer_consumption_runtime_handler(
        tree=tree,
        registry_holder=holder,
        consumption_id="v5_28_2_missing_ready_answer_consumption_result",
    )

    step = SimpleNamespace(
        step_id="v5_28_2_missing_ready_answer_consume_uphill_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
    )

    handler_result = handler(step)
    result = holder["ready_answer_consumption_result"]

    assert handler_result.succeeded is False
    assert result.consumed is False
    assert "missing_bidirectional_workflow" in result.blocking_flags
    assert result.generates_new_answer is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False

    print("PASS: ready_uphill_answer_consumption_runtime_handler_blocks_missing_ready_answer")
    print()


def test_ready_uphill_answer_consumption_runtime_handler_serializes_report_to_plain_dict() -> None:
    report = build_ready_uphill_answer_consumption_runtime_handler_report(
        report_id="v5_28_2_serialization_handler_report",
    )

    payload = report.to_dict()

    assert (
        payload["version"]
        == OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION
    )
    assert payload["report_id"] == "v5_28_2_serialization_handler_report"
    assert payload["wraps_existing_backend"] is True
    assert payload["replaces_existing_backend"] is False
    assert payload["creates_runtime_tasks"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: ready_uphill_answer_consumption_runtime_handler_serializes_report_to_plain_dict")
    print()


if __name__ == "__main__":
    test_ready_uphill_answer_consumption_runtime_handler_contract_exists()
    test_ready_uphill_answer_consumption_runtime_handler_preserves_existing_backend_file()
    test_ready_uphill_answer_consumption_runtime_handler_boundary_summary_states_adapter_only_rules()
    test_ready_uphill_answer_consumption_runtime_handler_consumes_ready_answer_at_parent()
    test_ready_uphill_answer_consumption_runtime_handler_result_suppresses_scanner_candidate()
    test_ready_uphill_answer_consumption_runtime_handler_registers_through_handler_registry()
    test_ready_uphill_answer_consumption_runtime_handler_blocks_missing_ready_answer()
    test_ready_uphill_answer_consumption_runtime_handler_serializes_report_to_plain_dict()