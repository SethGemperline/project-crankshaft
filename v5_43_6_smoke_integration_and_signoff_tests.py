from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from dataclasses import dataclass, field
from typing import Any

from PyQt6.QtWidgets import QApplication, QLabel

from crankshaft_runtime_history import (
    CRANKSHAFT_RUNTIME_HISTORY_KIND,
    CRANKSHAFT_RUNTIME_HISTORY_VERSION,
    CrankshaftRuntimeHistoryEntry,
    append_runtime_history_entry,
    make_initial_runtime_history_state,
    validate_runtime_history_state,
)
from crankshaft_step_carryforward import make_initial_step_carryforward_state
from crankshaft_ui_diagnostic_panel import (
    CrankshaftNodeDiagnosticPanel,
    validate_crankshaft_diagnostic_panel_report,
)
from crankshaft_ui_map_panel import (
    AGENT_STATUS_BLOCKED,
    build_map_node_records,
    validate_crankshaft_map_panel_report,
)
from crankshaft_ui_run_controls import (
    CrankshaftRunControlsBar,
    validate_crankshaft_run_controls_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.43.6
# SMOKE INTEGRATION AND SIGNOFF TESTS
# ============================================================
#
# V5.43 signoff confirms:
# - V5.43.1 step carryforward is present.
# - V5.43.2 runtime history list is present.
# - V5.43.3 map stage/blocking visibility is present.
# - V5.43.4 top bar step counter is present.
# - V5.43.5 Play semantics are present.
# - V5.43 remains visibility/control-semantics only.
# - No provider, completion/root logic, topology mutation, runtime-task creation,
#   judgment routing, or organic growth is introduced by this visibility layer.


_TEST_APP = None


def _app():
    global _TEST_APP

    app = QApplication.instance()

    if app is None:
        _TEST_APP = QApplication([])
        app = _TEST_APP
    else:
        _TEST_APP = app

    return app


@dataclass(frozen=True)
class FakeObjectiveNode:
    objective_node_id: str
    label: str
    parent_objective_node_id: str = ""
    depth: int = 0
    status: str = "active"
    child_objective_node_ids: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class FakeObjectiveTree:
    tree_id: str = "v5_43_6_tree"
    label: str = "V5.43.6 Tree"
    root_objective_node_id: str = "root"
    nodes_by_id: dict[str, FakeObjectiveNode] = field(
        default_factory=lambda: {
            "root": FakeObjectiveNode(
                objective_node_id="root",
                label="Root",
                child_objective_node_ids=["child"],
            ),
            "child": FakeObjectiveNode(
                objective_node_id="child",
                label="Child",
                parent_objective_node_id="root",
                depth=1,
            ),
        }
    )


@dataclass(frozen=True)
class FakeAgentState:
    agent_id: str = "agent_child"
    status: str = "ready"
    role: str = "producer"


@dataclass(frozen=True)
class FakeRegistry:
    states_by_node_id: dict[str, FakeAgentState] = field(
        default_factory=lambda: {
            "child": FakeAgentState(),
        }
    )


@dataclass(frozen=True)
class FakeTrace:
    trace_id: str = "trace_child"
    selected_step_type: str = "answer_uphill"
    step_type: str = ""
    current_stage_name: str = ""
    result_ref: str = "ready_answer_result"
    result_summary: str = "Ready answer built."
    blocking_flags: list[str] = field(default_factory=list)


def _record_by_node_id(records: list[Any], node_id: str) -> Any:
    for record in records:
        if record.node_id == node_id:
            return record

    raise AssertionError(f"missing record for node_id={node_id}")


def test_v5_43_6_step_carryforward_state_is_present_and_protected() -> None:
    state = make_initial_step_carryforward_state()

    assert state.step_count == 0
    assert state.calls_runtime_bridge is False
    assert state.executes_runtime_step is False
    assert state.calls_live_provider is False
    assert state.mutates_runtime_topology is False
    assert state.mutates_objective_tree_structure is False
    assert state.creates_runtime_tasks is False
    assert state.routes_or_controls_judgment is False
    assert state.organic_growth_enabled is False


def test_v5_43_6_runtime_history_state_is_session_only_and_protected() -> None:
    state = make_initial_runtime_history_state()

    entry = CrankshaftRuntimeHistoryEntry(
        version=CRANKSHAFT_RUNTIME_HISTORY_VERSION,
        entry_kind=CRANKSHAFT_RUNTIME_HISTORY_KIND,
        step_number=1,
        step_type="route_child_question",
        node_id="child",
        result_ref="child_route_execution_result",
        timestamp="2026-06-09T00:00:00+00:00",
    )

    state = append_runtime_history_entry(state=state, entry=entry)

    assert len(state.entries) == 1
    assert state.entries[0].to_display_text() == (
        "#1 | child | ↓ route_child_question | child_route_execution_result"
    )
    assert state.session_only is True
    assert state.persists_history is False
    assert state.calls_runtime_bridge is False
    assert state.executes_runtime_step is False
    assert state.calls_live_provider is False
    assert state.mutates_runtime_topology is False
    assert state.mutates_objective_tree_structure is False
    assert state.creates_runtime_tasks is False
    assert state.routes_or_controls_judgment is False
    assert state.organic_growth_enabled is False
    assert validate_runtime_history_state(state) == []


def test_v5_43_6_diagnostic_panel_renders_runtime_history_list() -> None:
    _app()

    history_state = append_runtime_history_entry(
        state=make_initial_runtime_history_state(),
        entry=CrankshaftRuntimeHistoryEntry(
            version=CRANKSHAFT_RUNTIME_HISTORY_VERSION,
            entry_kind=CRANKSHAFT_RUNTIME_HISTORY_KIND,
            step_number=2,
            step_type="consume_child_answer",
            node_id="child",
            result_ref="child_answer_consumption_result",
            timestamp="2026-06-09T00:00:01+00:00",
        ),
    )

    panel = CrankshaftNodeDiagnosticPanel(
        tree=FakeObjectiveTree(),
        registry=FakeRegistry(),
        runtime_history_state=history_state,
    )

    history_heading = panel.findChild(QLabel, "crankshaft_runtime_history_heading_label")
    assert history_heading is not None
    assert panel.history_list.count() == 1

    report = panel.inspect_panel()
    blockers = validate_crankshaft_diagnostic_panel_report(report)

    assert report.runtime_history_present is True
    assert report.runtime_history_entry_count == 1
    assert report.runtime_history_session_only is True
    assert report.persists_runtime_history is False
    assert report.calls_live_provider is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.creates_runtime_tasks is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False
    assert blockers == []

def test_v5_43_6_map_panel_records_stage_result_and_blocking_visibility() -> None:
    records = build_map_node_records(
        tree=FakeObjectiveTree(),
        registry=FakeRegistry(),
        latest_trace_by_node_id={
            "child": FakeTrace(
                selected_step_type="answer_uphill",
                result_ref="ready_answer_result",
                blocking_flags=["demo_blocker"],
            )
        },
    )

    child_record = _record_by_node_id(records, "child")

    assert child_record.current_backbone_stage == "answer_uphill"
    assert child_record.latest_result_ref == "ready_answer_result"
    assert child_record.blocking_state == "blocked"
    assert child_record.agent_status == AGENT_STATUS_BLOCKED
    assert child_record.is_blocked is True
    assert child_record.is_paused is False
    assert child_record.map_stage_display == (
        "BLOCKED — answer_uphill | result=ready_answer_result"
    )


def test_v5_43_6_map_panel_report_validates_visibility_flags() -> None:
    _app()

    from crankshaft_ui_map_panel import CrankshaftObjectiveAgentMapPanel

    panel = CrankshaftObjectiveAgentMapPanel(
        tree=FakeObjectiveTree(),
        registry=FakeRegistry(),
        latest_trace_by_node_id={
            "child": FakeTrace(
                selected_step_type="pause_report",
                result_ref="pause_report_result",
            )
        },
    )

    report = panel.inspect_panel()
    blockers = validate_crankshaft_map_panel_report(report)

    assert report.stage_visibility_enhanced is True
    assert report.blocking_visibility_enhanced is True
    assert report.result_ref_visibility_enhanced is True
    assert report.calls_live_provider is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.creates_runtime_tasks is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False
    assert blockers == []


def test_v5_43_6_run_controls_show_step_counter_and_play_semantics() -> None:
    _app()

    controls = CrankshaftRunControlsBar(interval_ms=50)
    controls.set_step_count(4)

    report = controls.inspect_controls()
    blockers = validate_crankshaft_run_controls_report(report)

    assert controls.findChild(QLabel, "crankshaft_step_count_label") is not None
    assert controls.step_count_label.text() == "Steps: 4"
    assert report.step_count_present is True
    assert report.current_step_count == 4
    assert report.shows_step_counter is True
    assert report.play_is_repeated_step_timer is True
    assert report.play_timer_available is True
    assert report.emits_step_signal is True
    assert report.calls_runtime_bridge_directly is False
    assert report.calls_live_provider is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.creates_runtime_tasks is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False
    assert blockers == []


def test_v5_43_6_play_start_pause_and_runtime_stop_semantics() -> None:
    _app()

    controls = CrankshaftRunControlsBar(interval_ms=50)

    controls.start_play()
    assert controls.is_playing() is True
    assert controls.clock_label.text() == "State: playing"
    assert controls.step_button.isEnabled() is False

    controls.pause_play()
    assert controls.is_playing() is False
    assert controls.clock_label.text() == "State: paused"
    assert controls.step_button.isEnabled() is True

    controls.start_play()
    controls.stop_play_for_runtime_stop("blocked")
    assert controls.is_playing() is False
    assert controls.clock_label.text() == "State: blocked"
    assert controls.step_button.isEnabled() is True

    controls.start_play()
    controls.stop_play_for_runtime_stop("paused")
    assert controls.is_playing() is False
    assert controls.clock_label.text() == "State: paused"
    assert controls.step_button.isEnabled() is True


def run_all_tests() -> None:
    test_v5_43_6_step_carryforward_state_is_present_and_protected()
    test_v5_43_6_runtime_history_state_is_session_only_and_protected()
    test_v5_43_6_diagnostic_panel_renders_runtime_history_list()
    test_v5_43_6_map_panel_records_stage_result_and_blocking_visibility()
    test_v5_43_6_map_panel_report_validates_visibility_flags()
    test_v5_43_6_run_controls_show_step_counter_and_play_semantics()
    test_v5_43_6_play_start_pause_and_runtime_stop_semantics()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_43_6_smoke_integration_and_signoff_tests")