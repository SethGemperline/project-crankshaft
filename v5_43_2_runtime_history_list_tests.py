from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from crankshaft_runtime_history import (
    CRANKSHAFT_RUNTIME_HISTORY_KIND,
    CRANKSHAFT_RUNTIME_HISTORY_VERSION,
    CrankshaftRuntimeHistoryEntry,
    append_runtime_history_entry,
    append_runtime_history_from_bridge_result,
    clear_runtime_history_state,
    make_initial_runtime_history_state,
    make_runtime_history_entry_from_bridge_result,
    validate_runtime_history_state,
)


# ============================================================
# PROJECT CRANKSHAFT V5.43.2
# RUNTIME HISTORY LIST TESTS
# ============================================================


@dataclass(frozen=True)
class FakeTraceReport:
    trace_id: str = "trace_001"
    selected_step_type: str = "route_child_question"
    result_ref: str = "route_result_001"
    result_summary: str = "Routed child question."
    target_node_id: str = "child_node_001"


@dataclass(frozen=True)
class FakeOneStepResult:
    selected_step_type: str = "route_child_question"
    result_ref: str = "route_result_001"
    trace_report: FakeTraceReport = field(default_factory=FakeTraceReport)


@dataclass(frozen=True)
class FakeLoopRunReport:
    one_step_results: list[Any] = field(default_factory=lambda: [FakeOneStepResult()])


@dataclass(frozen=True)
class FakeBridgeResult:
    selected_step_type: str = "route_child_question"
    last_result_ref: str = "route_result_001"
    final_stop_reason: str = "step_limit"
    blocking_flags: list[str] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)
    loop_run_report: FakeLoopRunReport = field(default_factory=FakeLoopRunReport)


def test_v5_43_2_initial_runtime_history_state_validates() -> None:
    state = make_initial_runtime_history_state()

    assert state.version == CRANKSHAFT_RUNTIME_HISTORY_VERSION
    assert state.state_kind == CRANKSHAFT_RUNTIME_HISTORY_KIND
    assert state.entries == []
    assert state.newest_first is True
    assert state.session_only is True

    assert state.calls_runtime_bridge is False
    assert state.scans_runtime_state is False
    assert state.executes_runtime_step is False
    assert state.calls_live_provider is False
    assert state.mutates_runtime_topology is False
    assert state.mutates_objective_tree_structure is False
    assert state.creates_runtime_tasks is False
    assert state.routes_or_controls_judgment is False
    assert state.organic_growth_enabled is False
    assert state.persists_history is False

    assert validate_runtime_history_state(state) == []


def test_v5_43_2_builds_history_entry_from_bridge_result() -> None:
    bridge_result = FakeBridgeResult()

    entry = make_runtime_history_entry_from_bridge_result(
        bridge_result=bridge_result,
        step_number=1,
        fallback_node_id="fallback_node",
        timestamp="2026-06-09T00:00:00+00:00",
    )

    assert entry.version == CRANKSHAFT_RUNTIME_HISTORY_VERSION
    assert entry.entry_kind == CRANKSHAFT_RUNTIME_HISTORY_KIND
    assert entry.step_number == 1
    assert entry.step_type == "route_child_question"
    assert entry.node_id == "child_node_001"
    assert entry.result_ref == "route_result_001"
    assert entry.timestamp == "2026-06-09T00:00:00+00:00"
    assert entry.stop_reason == "step_limit"
    assert entry.trace_record_id == "trace_001"
    assert entry.result_summary == "Routed child question."
    assert entry.session_only is True
    assert entry.persists_history is False
    assert entry.to_display_text() == (
        "#1 | child_node_001 | ↓ route_child_question | route_result_001"
    )


def test_v5_43_2_append_history_keeps_newest_first() -> None:
    state = make_initial_runtime_history_state()

    first = CrankshaftRuntimeHistoryEntry(
        version=CRANKSHAFT_RUNTIME_HISTORY_VERSION,
        entry_kind=CRANKSHAFT_RUNTIME_HISTORY_KIND,
        step_number=1,
        step_type="route_child_question",
        node_id="node_a",
        result_ref="result_a",
        timestamp="2026-06-09T00:00:01+00:00",
    )
    second = CrankshaftRuntimeHistoryEntry(
        version=CRANKSHAFT_RUNTIME_HISTORY_VERSION,
        entry_kind=CRANKSHAFT_RUNTIME_HISTORY_KIND,
        step_number=2,
        step_type="answer_child_question",
        node_id="node_b",
        result_ref="result_b",
        timestamp="2026-06-09T00:00:02+00:00",
    )

    state = append_runtime_history_entry(state=state, entry=first)
    state = append_runtime_history_entry(state=state, entry=second)

    assert len(state.entries) == 2
    assert state.entries[0].step_number == 2
    assert state.entries[1].step_number == 1
    assert state.newest_first is True
    assert validate_runtime_history_state(state) == []


def test_v5_43_2_append_from_bridge_result_records_step() -> None:
    state = make_initial_runtime_history_state()

    state = append_runtime_history_from_bridge_result(
        state=state,
        bridge_result=FakeBridgeResult(),
        step_number=3,
        fallback_node_id="fallback_node",
    )

    assert len(state.entries) == 1

    entry = state.entries[0]
    assert entry.step_number == 3
    assert entry.step_type == "route_child_question"
    assert entry.node_id == "child_node_001"
    assert entry.result_ref == "route_result_001"

    assert validate_runtime_history_state(state) == []


def test_v5_43_2_clear_history_returns_empty_valid_state() -> None:
    state = append_runtime_history_from_bridge_result(
        state=make_initial_runtime_history_state(),
        bridge_result=FakeBridgeResult(),
        step_number=1,
        fallback_node_id="fallback_node",
    )

    assert len(state.entries) == 1

    cleared = clear_runtime_history_state()

    assert cleared.entries == []
    assert validate_runtime_history_state(cleared) == []


def test_v5_43_2_runtime_history_boundaries_remain_protected() -> None:
    state = append_runtime_history_from_bridge_result(
        state=make_initial_runtime_history_state(),
        bridge_result=FakeBridgeResult(),
        step_number=1,
        fallback_node_id="fallback_node",
    )

    entry = state.entries[0]

    assert entry.calls_runtime_bridge is False
    assert entry.scans_runtime_state is False
    assert entry.executes_runtime_step is False
    assert entry.calls_live_provider is False
    assert entry.mutates_runtime_topology is False
    assert entry.mutates_objective_tree_structure is False
    assert entry.creates_runtime_tasks is False
    assert entry.routes_or_controls_judgment is False
    assert entry.organic_growth_enabled is False
    assert entry.persists_history is False

    assert state.calls_runtime_bridge is False
    assert state.scans_runtime_state is False
    assert state.executes_runtime_step is False
    assert state.calls_live_provider is False
    assert state.mutates_runtime_topology is False
    assert state.mutates_objective_tree_structure is False
    assert state.creates_runtime_tasks is False
    assert state.routes_or_controls_judgment is False
    assert state.organic_growth_enabled is False
    assert state.persists_history is False


def run_all_tests() -> None:
    test_v5_43_2_initial_runtime_history_state_validates()
    test_v5_43_2_builds_history_entry_from_bridge_result()
    test_v5_43_2_append_history_keeps_newest_first()
    test_v5_43_2_append_from_bridge_result_records_step()
    test_v5_43_2_clear_history_returns_empty_valid_state()
    test_v5_43_2_runtime_history_boundaries_remain_protected()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_43_2_runtime_history_list_tests")