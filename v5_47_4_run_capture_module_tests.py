from __future__ import annotations

from dataclasses import dataclass

from crankshaft_run_capture import (
    CRANKSHAFT_RUN_CAPTURE_KIND,
    CRANKSHAFT_RUN_CAPTURE_VERSION,
    make_crankshaft_run_capture,
    validate_crankshaft_run_capture_packet,
)
from crankshaft_runtime_history import (
    CRANKSHAFT_RUNTIME_HISTORY_KIND,
    CRANKSHAFT_RUNTIME_HISTORY_VERSION,
    CrankshaftRuntimeHistoryEntry,
    CrankshaftRuntimeHistoryState,
)
from crankshaft_step_carryforward import CrankshaftStepCarryforwardState
from crankshaft_trace_registry import CrankshaftTraceRegistry


# ============================================================
# PROJECT CRANKSHAFT V5.47.4
# RUN CAPTURE MODULE TESTS
# ============================================================


@dataclass(frozen=True)
class _FakeBridgeResult:
    selected_step_type: str = "route_child_question"
    last_result_ref: str = "live_objective_interpretation_result"
    final_stop_reason: str = "budget_exhausted"
    status: str = "crankshaft_runtime_bridge_ready"

    def to_dict(self) -> dict:
        return {
            "selected_step_type": self.selected_step_type,
            "last_result_ref": self.last_result_ref,
            "final_stop_reason": self.final_stop_reason,
            "status": self.status,
        }


def _history_state() -> CrankshaftRuntimeHistoryState:
    entry = CrankshaftRuntimeHistoryEntry(
        version=CRANKSHAFT_RUNTIME_HISTORY_VERSION,
        entry_kind=CRANKSHAFT_RUNTIME_HISTORY_KIND,
        step_number=1,
        step_type="route_child_question",
        node_id="objective_node_story_foundation",
        result_ref="live_objective_interpretation_result",
        timestamp="2026-06-10T00:00:00+00:00",
        stop_reason="budget_exhausted",
        result_summary="Mock live interpretation captured.",
        trace_record_id="trace_1",
    )

    return CrankshaftRuntimeHistoryState(entries=[entry])


def _trace_registry() -> CrankshaftTraceRegistry:
    return CrankshaftTraceRegistry(
        latest_trace_by_node_id={
            "objective_node_story_foundation": {
                "trace_id": "trace_1",
                "node_id": "objective_node_story_foundation",
                "selected_step_type": "route_child_question",
                "result_ref": "live_objective_interpretation_result",
            }
        },
        latest_result_ref_by_node_id={
            "objective_node_story_foundation": "live_objective_interpretation_result"
        },
        update_count=1,
    )


def _carryforward_state() -> CrankshaftStepCarryforwardState:
    return CrankshaftStepCarryforwardState(
        step_count=1,
        last_step_type="route_child_question",
        last_result_ref="live_objective_interpretation_result",
        last_owner_node_id="objective_node_story_foundation",
    )


def test_v5_47_4_builds_read_only_run_capture_packet() -> None:
    packet = make_crankshaft_run_capture(
        runtime_history_state=_history_state(),
        trace_registry=_trace_registry(),
        step_carryforward_state=_carryforward_state(),
        latest_bridge_result=_FakeBridgeResult(),
        capture_id="v5_47_4_test_capture",
        timestamp="2026-06-10T00:00:01+00:00",
    )

    assert packet.version == CRANKSHAFT_RUN_CAPTURE_VERSION
    assert packet.packet_kind == CRANKSHAFT_RUN_CAPTURE_KIND
    assert packet.capture_id == "v5_47_4_test_capture"
    assert packet.captured is True
    assert packet.status == "run_capture_captured"

    assert packet.runtime_history_entry_count == 1
    assert packet.trace_count == 1
    assert packet.result_ref_count == 1

    assert packet.step_count == 1
    assert packet.last_step_type == "route_child_question"
    assert packet.last_result_ref == "live_objective_interpretation_result"
    assert packet.last_owner_node_id == "objective_node_story_foundation"

    assert packet.latest_bridge_selected_step_type == "route_child_question"
    assert packet.latest_bridge_result_ref == "live_objective_interpretation_result"
    assert packet.latest_bridge_stop_reason == "budget_exhausted"

    assert packet.read_only_capture is True
    assert packet.serializable_packet is True
    assert packet.save_deferred_to_v5_47_5 is True

    assert packet.saves_files is False
    assert packet.calls_runtime_bridge is False
    assert packet.executes_runtime_step is False
    assert packet.calls_live_provider is False
    assert packet.mutates_runtime_topology is False
    assert packet.mutates_objective_tree_structure is False
    assert packet.creates_runtime_tasks is False
    assert packet.routes_or_controls_judgment is False
    assert packet.organic_growth_enabled is False


def test_v5_47_4_capture_payload_contains_all_source_sections() -> None:
    packet = make_crankshaft_run_capture(
        runtime_history_state=_history_state(),
        trace_registry=_trace_registry(),
        step_carryforward_state=_carryforward_state(),
        latest_bridge_result=_FakeBridgeResult(),
        capture_id="v5_47_4_payload_capture",
        timestamp="2026-06-10T00:00:01+00:00",
    )

    payload = packet.payload

    assert "runtime_history_state" in payload
    assert "trace_registry" in payload
    assert "step_carryforward_state" in payload
    assert "latest_bridge_result" in payload

    assert payload["runtime_history_state"]["entries"][0]["step_number"] == 1
    assert payload["trace_registry"]["trace_count"] == 1
    assert payload["step_carryforward_state"]["step_count"] == 1
    assert payload["latest_bridge_result"]["last_result_ref"] == (
        "live_objective_interpretation_result"
    )


def test_v5_47_4_capture_to_dict_is_plain_serializable_payload() -> None:
    packet = make_crankshaft_run_capture(
        runtime_history_state=_history_state(),
        trace_registry=_trace_registry(),
        step_carryforward_state=_carryforward_state(),
        latest_bridge_result=_FakeBridgeResult(),
        capture_id="v5_47_4_dict_capture",
        timestamp="2026-06-10T00:00:01+00:00",
    )

    payload = packet.to_dict()

    assert isinstance(payload, dict)
    assert payload["capture_id"] == "v5_47_4_dict_capture"
    assert payload["payload"]["runtime_history_state"]["entries"][0]["node_id"] == (
        "objective_node_story_foundation"
    )
    assert payload["payload"]["trace_registry"]["tracked_node_ids"] == [
        "objective_node_story_foundation"
    ]


def test_v5_47_4_validate_capture_packet() -> None:
    packet = make_crankshaft_run_capture(
        runtime_history_state=_history_state(),
        trace_registry=_trace_registry(),
        step_carryforward_state=_carryforward_state(),
        latest_bridge_result=_FakeBridgeResult(),
        capture_id="v5_47_4_validation_capture",
        timestamp="2026-06-10T00:00:01+00:00",
    )

    validation = validate_crankshaft_run_capture_packet(packet)

    assert validation.valid is True
    assert validation.capture_id == "v5_47_4_validation_capture"
    assert validation.packet_kind == CRANKSHAFT_RUN_CAPTURE_KIND
    assert validation.read_only_capture is True
    assert validation.serializable_packet is True
    assert validation.save_deferred_to_v5_47_5 is True
    assert validation.blocking_flags == []


def test_v5_47_4_missing_sources_warn_but_do_not_execute_or_persist() -> None:
    packet = make_crankshaft_run_capture(
        capture_id="v5_47_4_empty_capture",
        timestamp="2026-06-10T00:00:01+00:00",
    )

    validation = validate_crankshaft_run_capture_packet(packet)

    assert packet.captured is True
    assert validation.valid is True
    assert packet.saves_files is False
    assert packet.calls_runtime_bridge is False
    assert packet.executes_runtime_step is False
    assert packet.calls_live_provider is False

    assert "run_capture_missing_runtime_history_state" in packet.warning_flags
    assert "run_capture_missing_trace_registry" in packet.warning_flags
    assert "run_capture_missing_step_carryforward_state" in packet.warning_flags
    assert "run_capture_missing_latest_bridge_result" in packet.warning_flags


def run_all_tests() -> None:
    test_v5_47_4_builds_read_only_run_capture_packet()
    test_v5_47_4_capture_payload_contains_all_source_sections()
    test_v5_47_4_capture_to_dict_is_plain_serializable_payload()
    test_v5_47_4_validate_capture_packet()
    test_v5_47_4_missing_sources_warn_but_do_not_execute_or_persist()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_47_4_run_capture_module_tests")