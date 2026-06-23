from __future__ import annotations

from dataclasses import dataclass, field

from crankshaft_runtime_bridge import (
    bootstrap_crankshaft_workflow,
    run_crankshaft_one_step,
    validate_crankshaft_runtime_bridge_result,
)
from crankshaft_trace_registry import (
    CRANKSHAFT_TRACE_REGISTRY_VERSION,
    CrankshaftCanonicalTraceRecord,
    get_latest_result_ref,
    get_latest_trace,
    make_crankshaft_trace_registry,
    set_latest_result_ref,
    set_latest_trace,
    update_trace_registry_after_step,
    validate_crankshaft_trace_registry,
)
from objective_agent_registry import make_objective_agent_registry
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


@dataclass(frozen=True)
class _FakeTraceRecord:
    trace_id: str = "trace_fake_ws_2"
    node_id: str = "WS-2"
    selected_step_type: str = "route_child_question"
    result_ref: str = "child_question_route_execution_result"
    result_summary: str = "Fake trace for WS-2."
    blocking_flags: list[str] = field(default_factory=list)


def test_v5_42_3_trace_registry_builds_and_validates():
    registry = make_crankshaft_trace_registry()
    blockers = validate_crankshaft_trace_registry(registry)

    assert registry.version == CRANKSHAFT_TRACE_REGISTRY_VERSION
    assert blockers == []
    assert registry.latest_trace_by_node_id == {}
    assert registry.latest_result_ref_by_node_id == {}


def test_v5_42_3_trace_registry_stores_latest_trace_per_node():
    registry = make_crankshaft_trace_registry()
    trace = _FakeTraceRecord()

    update = set_latest_trace(
        registry=registry,
        node_id="WS-2",
        trace_record=trace,
    )

    assert update.updated is True, update.blocking_flags
    assert update.trace_stored is True
    assert get_latest_trace(update.updated_registry, "WS-2") is trace
    assert get_latest_trace(update.updated_registry, "WS-1") is None


def test_v5_42_3_trace_registry_stores_latest_result_ref_per_node():
    registry = make_crankshaft_trace_registry()

    update = set_latest_result_ref(
        registry=registry,
        node_id="WS-2",
        result_ref="child_question_route_execution_result",
    )

    assert update.updated is True, update.blocking_flags
    assert update.result_ref_stored is True
    assert (
        get_latest_result_ref(update.updated_registry, "WS-2")
        == "child_question_route_execution_result"
    )
    assert get_latest_result_ref(update.updated_registry, "WS-1") == ""


def test_v5_42_3_trace_registry_update_replaces_entries_immutably():
    registry = make_crankshaft_trace_registry()

    first_trace = _FakeTraceRecord(
        trace_id="trace_first",
        node_id="WS-2",
        result_ref="first_result",
    )
    second_trace = _FakeTraceRecord(
        trace_id="trace_second",
        node_id="WS-2",
        result_ref="second_result",
    )

    first_update = update_trace_registry_after_step(
        registry=registry,
        trace_record=first_trace,
    )
    second_update = update_trace_registry_after_step(
        registry=first_update.updated_registry,
        trace_record=second_trace,
    )

    assert first_update.updated_registry is not registry
    assert second_update.updated_registry is not first_update.updated_registry
    assert get_latest_trace(second_update.updated_registry, "WS-2") is second_trace
    assert get_latest_result_ref(second_update.updated_registry, "WS-2") == "second_result"


def test_v5_42_3_bridge_updates_trace_registry_after_step():
    tree = build_default_novel_objective_tree_static()
    agent_registry = make_objective_agent_registry()
    trace_registry = make_crankshaft_trace_registry()

    bootstrap_result = bootstrap_crankshaft_workflow(
        tree=tree,
        registry=agent_registry,
    )

    result = run_crankshaft_one_step(
        tree=tree,
        registry=bootstrap_result.updated_registry,
        workflow=bootstrap_result.workflow,
        child_question_plan=bootstrap_result.child_question_plan,
        trace_registry=trace_registry,
    )
    blockers = validate_crankshaft_runtime_bridge_result(result)

    assert result.ran is True, result.blocking_flags
    assert blockers == []
    assert result.updated_trace_registry is not None
    assert result.updated_trace_registry is not trace_registry

    owner_node_id = bootstrap_result.child_node_id

    latest_trace = get_latest_trace(result.updated_trace_registry, owner_node_id)
    latest_result_ref = get_latest_result_ref(
        result.updated_trace_registry,
        owner_node_id,
    )

    assert latest_trace is not None
    assert latest_trace.node_id == owner_node_id
    assert latest_trace.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert latest_result_ref == "child_question_route_execution_result"


def test_v5_42_3_bridge_does_not_assign_trace_to_root_fallback():
    tree = build_default_novel_objective_tree_static()
    agent_registry = make_objective_agent_registry()

    bootstrap_result = bootstrap_crankshaft_workflow(
        tree=tree,
        registry=agent_registry,
    )

    result = run_crankshaft_one_step(
        tree=tree,
        registry=bootstrap_result.updated_registry,
        workflow=bootstrap_result.workflow,
        child_question_plan=bootstrap_result.child_question_plan,
        trace_registry=make_crankshaft_trace_registry(),
    )

    root_trace = get_latest_trace(
        result.updated_trace_registry,
        bootstrap_result.root_node_id,
    )
    child_trace = get_latest_trace(
        result.updated_trace_registry,
        bootstrap_result.child_node_id,
    )

    assert root_trace is None
    assert child_trace is not None
    assert child_trace.node_id == bootstrap_result.child_node_id


def test_v5_42_3_trace_registry_preserves_boundaries():
    registry = make_crankshaft_trace_registry()

    assert registry.calls_runtime_bridge is False
    assert registry.imports_pyqt6 is False
    assert registry.executes_runtime_step is False
    assert registry.calls_live_provider is False
    assert registry.mutates_objective_tree_structure is False
    assert registry.mutates_runtime_topology is False
    assert registry.creates_runtime_tasks is False
    assert registry.routes_or_controls_judgment is False
    assert registry.organic_growth_enabled is False


def run_all_tests():
    tests = [
        test_v5_42_3_trace_registry_builds_and_validates,
        test_v5_42_3_trace_registry_stores_latest_trace_per_node,
        test_v5_42_3_trace_registry_stores_latest_result_ref_per_node,
        test_v5_42_3_trace_registry_update_replaces_entries_immutably,
        test_v5_42_3_bridge_updates_trace_registry_after_step,
        test_v5_42_3_bridge_does_not_assign_trace_to_root_fallback,
        test_v5_42_3_trace_registry_preserves_boundaries,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.42.3 trace ownership registry")


if __name__ == "__main__":
    run_all_tests()