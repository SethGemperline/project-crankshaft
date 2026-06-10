from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from crankshaft_ui_map_panel import (
    AGENT_STATUS_BLOCKED,
    CrankshaftMapPanelReport,
    build_map_node_records,
    validate_crankshaft_map_panel_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.43.3
# MAP STAGE + BLOCKING VISIBILITY TESTS
# ============================================================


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
    tree_id: str = "fake_tree"
    label: str = "Fake Tree"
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
    selected_step_type: str = "consume_child_answer"
    step_type: str = ""
    current_stage_name: str = ""
    result_ref: str = "child_answer_consumption_result"
    blocking_flags: list[str] = field(default_factory=list)


def _record_by_node_id(records: list[Any], node_id: str) -> Any:
    for record in records:
        if record.node_id == node_id:
            return record

    raise AssertionError(f"missing record for node_id={node_id}")


def test_v5_43_3_map_record_exposes_stage_result_and_clear_state() -> None:
    tree = FakeObjectiveTree()
    registry = FakeRegistry()
    latest_trace_by_node_id = {
        "child": FakeTrace(
            selected_step_type="consume_child_answer",
            result_ref="child_answer_consumption_result",
        )
    }

    records = build_map_node_records(
        tree=tree,
        registry=registry,
        latest_trace_by_node_id=latest_trace_by_node_id,
    )

    child_record = _record_by_node_id(records, "child")

    assert child_record.current_backbone_stage == "consume_child_answer"
    assert child_record.latest_result_ref == "child_answer_consumption_result"
    assert child_record.blocking_state == "clear"
    assert child_record.map_stage_display == (
        "consume_child_answer | result=child_answer_consumption_result"
    )
    assert child_record.is_blocked is False
    assert child_record.is_paused is False
    assert child_record.blocking_flags == []


def test_v5_43_3_map_record_marks_pause_report_as_paused() -> None:
    tree = FakeObjectiveTree()
    latest_trace_by_node_id = {
        "child": FakeTrace(
            selected_step_type="pause_report",
            result_ref="pause_report_result",
        )
    }

    records = build_map_node_records(
        tree=tree,
        registry=FakeRegistry(),
        latest_trace_by_node_id=latest_trace_by_node_id,
    )

    child_record = _record_by_node_id(records, "child")

    assert child_record.current_backbone_stage == "pause_report"
    assert child_record.blocking_state == "paused"
    assert child_record.is_paused is True
    assert child_record.is_blocked is False
    assert child_record.map_stage_display == (
        "PAUSED — pause_report | result=pause_report_result"
    )


def test_v5_43_3_map_record_marks_blocking_flags_as_blocked() -> None:
    tree = FakeObjectiveTree()
    latest_trace_by_node_id = {
        "child": FakeTrace(
            selected_step_type="answer_uphill",
            result_ref="ready_answer_result",
            blocking_flags=["missing_handler"],
        )
    }

    records = build_map_node_records(
        tree=tree,
        registry=FakeRegistry(),
        latest_trace_by_node_id=latest_trace_by_node_id,
    )

    child_record = _record_by_node_id(records, "child")

    assert child_record.current_backbone_stage == "answer_uphill"
    assert child_record.latest_result_ref == "ready_answer_result"
    assert child_record.blocking_state == "blocked"
    assert child_record.agent_status == AGENT_STATUS_BLOCKED
    assert child_record.is_blocked is True
    assert child_record.is_paused is False
    assert child_record.blocking_flags == ["missing_handler"]
    assert child_record.map_stage_display == (
        "BLOCKED — answer_uphill | result=ready_answer_result"
    )


def test_v5_43_3_map_panel_report_requires_enhanced_visibility_flags() -> None:
    report = CrankshaftMapPanelReport(
        version="v5_41_3_objective_agent_map_panel",
        built=True,
        tree_id="fake_tree",
        tree_label="Fake Tree",
        root_node_id="root",
        node_count=2,
        rendered_node_count=2,
        uses_real_objective_tree_data=True,
        hierarchy_rendered=True,
        status_badges_rendered=True,
        node_selection_signal_available=True,
        stage_visibility_enhanced=True,
        blocking_visibility_enhanced=True,
        result_ref_visibility_enhanced=True,
    )

    assert validate_crankshaft_map_panel_report(report) == []


def test_v5_43_3_map_panel_report_blocks_missing_visibility_flags() -> None:
    report = CrankshaftMapPanelReport(
        version="v5_41_3_objective_agent_map_panel",
        built=True,
        tree_id="fake_tree",
        tree_label="Fake Tree",
        root_node_id="root",
        node_count=2,
        rendered_node_count=2,
        uses_real_objective_tree_data=True,
        hierarchy_rendered=True,
        status_badges_rendered=True,
        node_selection_signal_available=True,
        stage_visibility_enhanced=False,
        blocking_visibility_enhanced=False,
        result_ref_visibility_enhanced=False,
    )

    blockers = validate_crankshaft_map_panel_report(report)

    assert "crankshaft_map_panel_requires_stage_visibility_enhanced" in blockers
    assert "crankshaft_map_panel_requires_blocking_visibility_enhanced" in blockers
    assert "crankshaft_map_panel_requires_result_ref_visibility_enhanced" in blockers


def run_all_tests() -> None:
    test_v5_43_3_map_record_exposes_stage_result_and_clear_state()
    test_v5_43_3_map_record_marks_pause_report_as_paused()
    test_v5_43_3_map_record_marks_blocking_flags_as_blocked()
    test_v5_43_3_map_panel_report_requires_enhanced_visibility_flags()
    test_v5_43_3_map_panel_report_blocks_missing_visibility_flags()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_43_3_map_stage_blocking_visibility_tests")