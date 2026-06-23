from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_agent_ready_uphill_answer import (
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_VERSION,
    format_ready_workflow_uphill_answer_result,
)
from objective_agent_ready_uphill_answer_runtime_handler import (
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_RUNTIME_HANDLER_VERSION,
    build_ready_uphill_answer_runtime_handler_report,
    format_ready_uphill_answer_runtime_handler_report,
    make_ready_uphill_answer_runtime_handler,
    objective_agent_ready_uphill_answer_runtime_handler_boundary_summary,
    validate_ready_uphill_answer_runtime_handler_report,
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
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
)
from objective_tree_metadata import OBJECTIVE_TREE_METADATA_KEY
from objective_tree_demo_templates import build_default_novel_objective_tree_static
from v5_23_10_ready_workflow_uphill_answer_tests import (
    prepare_ready_character_system_workflow,
)


# ============================================================
# PROJECT CRANKSHAFT V5.28.1
# READY UPHILL ANSWER RUNTIME HANDLER TESTS
# ============================================================
#
# What this test proves:
# - V5.28.1 does not overwrite the existing V5.23.10 ready uphill answer backend.
# - V5.28.1 wraps the existing backend in an executor-compatible handler.
# - The handler builds a ready uphill answer packet from a ready workflow.
# - The result is scanner-compatible for consume_uphill_answer.
#
# Boundary:
# - No uphill answer consumption at parent.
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


def test_ready_uphill_answer_runtime_handler_contract_exists() -> None:
    import objective_agent_ready_uphill_answer_runtime_handler

    source = inspect.getsource(objective_agent_ready_uphill_answer_runtime_handler)

    assert (
        OBJECTIVE_AGENT_READY_UPHILL_ANSWER_RUNTIME_HANDLER_VERSION
        == "v5_28_1_ready_uphill_answer_runtime_handler"
    )
    assert "def make_ready_uphill_answer_runtime_handler" in source
    assert "def build_ready_uphill_answer_runtime_handler_report" in source
    assert "def validate_ready_uphill_answer_runtime_handler_report" in source
    assert "def objective_agent_ready_uphill_answer_runtime_handler_boundary_summary" in source

    print("PASS: ready_uphill_answer_runtime_handler_contract_exists")
    print()


def test_ready_uphill_answer_runtime_handler_preserves_existing_backend_file() -> None:
    assert (
        OBJECTIVE_AGENT_READY_UPHILL_ANSWER_VERSION
        == "v5_23_10_ready_workflow_uphill_answer"
    )

    report = build_ready_uphill_answer_runtime_handler_report(
        report_id="v5_28_1_handler_report",
    )

    assert validate_ready_uphill_answer_runtime_handler_report(report) == []
    assert report.wrapped_backend_version == OBJECTIVE_AGENT_READY_UPHILL_ANSWER_VERSION
    assert report.wraps_existing_backend is True
    assert report.replaces_existing_backend is False

    print("PASS: ready_uphill_answer_runtime_handler_preserves_existing_backend_file")
    print(format_ready_uphill_answer_runtime_handler_report(report))
    print()


def test_ready_uphill_answer_runtime_handler_boundary_summary_states_adapter_only_rules() -> None:
    summary = objective_agent_ready_uphill_answer_runtime_handler_boundary_summary()
    text = "\n".join(summary)

    assert "executor-compatible adapter" in text
    assert "existing ready uphill answer backend" in text
    assert "instead of replacing it" in text
    assert "build_ready_workflow_uphill_answer_packet" in text
    assert "stores ready_answer_result" in text
    assert "builds the ready uphill answer packet" in text
    assert "marks the original parent downhill question answered" in text
    assert "does not consume the uphill answer at the parent" in text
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

    print("PASS: ready_uphill_answer_runtime_handler_boundary_summary_states_adapter_only_rules")
    print()


def test_ready_uphill_answer_runtime_handler_builds_ready_answer_packet() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        workflow,
        readiness_result,
    ) = prepare_ready_character_system_workflow()

    structure_before = child_ids_snapshot(tree)

    holder = {
        "registry": registry,
        "workflow": workflow,
        "readiness_result": readiness_result,
    }

    handler = make_ready_uphill_answer_runtime_handler(
        tree=tree,
        registry_holder=holder,
        answer_id="v5_28_1_ready_uphill_answer_result",
        answer_packet_id="v5_28_1_character_system_uphill_answer_packet",
        built_at="2026-06-06T17:00:00+00:00",
        answered_at="2026-06-06T17:01:00+00:00",
    )

    step = SimpleNamespace(
        step_id="v5_28_1_answer_uphill_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    )

    handler_result = handler(step)
    result = holder["ready_answer_result"]
    registry = holder["registry"]

    assert handler_result.succeeded is True
    assert handler_result.handler_id == "v5_28_1_ready_uphill_answer_runtime_handler"
    assert handler_result.result_ref == "v5_28_1_ready_uphill_answer_result"
    assert handler_result.mutated_agent_registry is True
    assert handler_result.mutated_node_metadata is True
    assert handler_result.created_runtime_tasks is False
    assert handler_result.mutated_runtime_topology is False
    assert handler_result.mutated_objective_tree_structure is False
    assert handler_result.called_live_provider is False
    assert handler_result.routed_or_controlled_judgment is False
    assert handler_result.blocking_flags == []

    assert result.version == OBJECTIVE_AGENT_READY_UPHILL_ANSWER_VERSION
    assert result.built is True
    assert result.answer_id == "v5_28_1_ready_uphill_answer_result"
    assert result.answer_packet_id == "v5_28_1_character_system_uphill_answer_packet"
    assert result.workflow_id == workflow.workflow_id
    assert result.source_node_id == character_system.objective_node_id
    assert result.source_node_label == "Character System"
    assert result.parent_source_node_id == story_outline.objective_node_id
    assert result.parent_source_node_label == "Story Outline"
    assert result.answer_direction == "uphill"

    assert result.builds_uphill_answer is True
    assert result.mutates_answering_agent_state is True
    assert result.marks_parent_question_answered is True
    assert result.stores_answer_packet_on_agent_state is True

    assert result.consumes_uphill_answer_at_parent is False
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

    state_after = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state_after is not None
    assert state_after.metadata["pending_downhill_answer_count"] == 0
    assert len(state_after.metadata["downhill_answer_packets"]) >= 1

    downhill_answer_packets = state_after.metadata["downhill_answer_packets"]

    assert any(
        packet["answer_packet_id"] == "v5_28_1_character_system_uphill_answer_packet"
        for packet in downhill_answer_packets
    )
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: ready_uphill_answer_runtime_handler_builds_ready_answer_packet")
    print(format_ready_workflow_uphill_answer_result(result))
    print()


def test_ready_uphill_answer_runtime_handler_result_is_scanner_compatible() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        workflow,
        readiness_result,
    ) = prepare_ready_character_system_workflow()

    holder = {
        "registry": registry,
        "workflow": workflow,
        "readiness_result": readiness_result,
    }

    handler = make_ready_uphill_answer_runtime_handler(
        tree=tree,
        registry_holder=holder,
        answer_id="v5_28_1_scanner_compatible_ready_answer",
        answer_packet_id="v5_28_1_scanner_compatible_uphill_packet",
    )

    step = SimpleNamespace(
        step_id="v5_28_1_answer_uphill_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    )

    handler(step)

    ready_answer_result = holder["ready_answer_result"]

    scan_report = scan_runtime_eligible_steps(
        scan_id="v5_28_1_consume_uphill_answer_scan",
        workflow=workflow,
        ready_answer_result=ready_answer_result,
        ready_answer_consumption_result=None,
    )

    assert scan_report.eligible_step_count == 1
    assert scan_report.eligible_steps[0].step_type == (
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER
    )
    assert scan_report.eligible_steps[0].expected_mutation.expected_result_ref == (
        "ready_uphill_answer_consumption_result"
    )
    assert scan_report.eligible_steps[0].boundary.may_mutate_agent_registry is True
    assert scan_report.eligible_steps[0].boundary.may_mutate_node_metadata is True

    print("PASS: ready_uphill_answer_runtime_handler_result_is_scanner_compatible")
    print()


def test_ready_uphill_answer_runtime_handler_registers_through_handler_registry() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        workflow,
        readiness_result,
    ) = prepare_ready_character_system_workflow()

    holder = {
        "registry": registry,
        "workflow": workflow,
        "readiness_result": readiness_result,
    }

    handler = make_ready_uphill_answer_runtime_handler(
        tree=tree,
        registry_holder=holder,
        answer_id="v5_28_1_registered_ready_answer",
        answer_packet_id="v5_28_1_registered_uphill_packet",
    )

    registry_contract = make_runtime_handler_registry(
        registry_id="v5_28_1_ready_uphill_answer_handler_registry",
    )

    registry_contract = register_runtime_step_handler_direct(
        registry=registry_contract,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
        handler_id="v5_28_1_ready_uphill_answer_handler",
        handler=handler,
        description="Build ready uphill answer packet using existing V5.23.10 backend.",
        expected_result_ref="ready_uphill_answer_result",
        may_mutate_agent_registry=True,
        may_mutate_node_metadata=True,
    )

    assert validate_runtime_handler_registry(registry_contract) == []

    handler_map = export_executor_step_handler_map(registry=registry_contract)

    assert OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL in handler_map

    step = SimpleNamespace(
        step_id="v5_28_1_registered_answer_uphill_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    )

    handler_result = handler_map[OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL](
        step
    )

    assert handler_result.succeeded is True
    assert holder["ready_answer_result"].built is True
    assert holder["ready_answer_result"].answer_packet_id == (
        "v5_28_1_registered_uphill_packet"
    )

    print("PASS: ready_uphill_answer_runtime_handler_registers_through_handler_registry")
    print()


def test_ready_uphill_answer_runtime_handler_blocks_missing_workflow() -> None:
    tree = build_default_novel_objective_tree_static()

    holder = {
        "registry": None,
    }

    handler = make_ready_uphill_answer_runtime_handler(
        tree=tree,
        registry_holder=holder,
        answer_id="v5_28_1_missing_workflow_ready_answer",
    )

    step = SimpleNamespace(
        step_id="v5_28_1_missing_workflow_answer_uphill_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    )

    handler_result = handler(step)
    result = holder["ready_answer_result"]

    assert handler_result.succeeded is False
    assert result.built is False
    assert "missing_bidirectional_workflow" in result.blocking_flags
    assert result.consumes_uphill_answer_at_parent is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False

    print("PASS: ready_uphill_answer_runtime_handler_blocks_missing_workflow")
    print()


def test_ready_uphill_answer_runtime_handler_serializes_report_to_plain_dict() -> None:
    report = build_ready_uphill_answer_runtime_handler_report(
        report_id="v5_28_1_serialization_handler_report",
    )

    payload = report.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_READY_UPHILL_ANSWER_RUNTIME_HANDLER_VERSION
    assert payload["report_id"] == "v5_28_1_serialization_handler_report"
    assert payload["wraps_existing_backend"] is True
    assert payload["replaces_existing_backend"] is False
    assert payload["creates_runtime_tasks"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: ready_uphill_answer_runtime_handler_serializes_report_to_plain_dict")
    print()


if __name__ == "__main__":
    test_ready_uphill_answer_runtime_handler_contract_exists()
    test_ready_uphill_answer_runtime_handler_preserves_existing_backend_file()
    test_ready_uphill_answer_runtime_handler_boundary_summary_states_adapter_only_rules()
    test_ready_uphill_answer_runtime_handler_builds_ready_answer_packet()
    test_ready_uphill_answer_runtime_handler_result_is_scanner_compatible()
    test_ready_uphill_answer_runtime_handler_registers_through_handler_registry()
    test_ready_uphill_answer_runtime_handler_blocks_missing_workflow()
    test_ready_uphill_answer_runtime_handler_serializes_report_to_plain_dict()