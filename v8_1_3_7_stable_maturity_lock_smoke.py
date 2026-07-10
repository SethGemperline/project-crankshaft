from __future__ import annotations

import inspect
from types import MethodType
from typing import Any

from crankshaft_ui import (
    CrankshaftMainWindow,
    V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD,
)


class SyntheticWindow:
    def __init__(self) -> None:
        self._v8_1_3_7_stable_maturity_lock_report = MethodType(
            CrankshaftMainWindow._v8_1_3_7_stable_maturity_lock_report,
            self,
        )


def test_lock_report_blocks_at_threshold() -> None:
    window = SyntheticWindow()

    report = window._v8_1_3_7_stable_maturity_lock_report(
        maturity_stability_reading={
            "recursive_tree_mature": True,
            "stable_readings": V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD,
            "recommended_threshold": V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD,
        }
    )

    assert report["v8_1_3_7_stable_maturity_lock"] is True
    assert report["locked"] is True
    assert report["reason"] == "stable_recursive_maturity_threshold_met"
    assert report["suppresses_seed_provider_call"] is True
    assert report["suppresses_seed_growth_application"] is True
    assert report["ready_for_manual_production_switch"] is True
    assert report["manual_production_switch_required"] is True
    assert report["auto_switch_to_production"] is False


def test_lock_report_does_not_block_below_threshold() -> None:
    window = SyntheticWindow()

    report = window._v8_1_3_7_stable_maturity_lock_report(
        maturity_stability_reading={
            "recursive_tree_mature": True,
            "stable_readings": V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD - 1,
            "recommended_threshold": V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD,
        }
    )

    assert report["locked"] is False
    assert report["reason"] == "stable_recursive_maturity_threshold_not_met"
    assert report["suppresses_seed_provider_call"] is False
    assert report["ready_for_manual_production_switch"] is False


def test_lock_report_does_not_block_when_tree_is_not_mature() -> None:
    window = SyntheticWindow()

    report = window._v8_1_3_7_stable_maturity_lock_report(
        maturity_stability_reading={
            "recursive_tree_mature": False,
            "stable_readings": V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD,
            "recommended_threshold": V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD,
        }
    )

    assert report["locked"] is False
    assert report["suppresses_seed_provider_call"] is False
    assert report["ready_for_manual_production_switch"] is False


def test_seed_check_locks_before_seed_provider_worker_can_start() -> None:
    source = inspect.getsource(
        CrankshaftMainWindow._handle_v6_18_seed_check_result_if_needed
    )

    lock_index = source.index("_v8_1_3_7_stable_maturity_lock_report")
    worker_index = source.index("_start_seed_conductor_worker")

    assert lock_index < worker_index
    assert "v8_1_seed_growth_suppressed_by_stable_maturity_lock" in source
    assert "v8_1_ready_for_manual_production_switch" in source
    assert "v8_1_auto_switch_to_production" in source
    assert "Stable recursive maturity reached" in source

    lock_branch_start = source.index(
        'if bool(stable_maturity_lock_report.get("locked", False)):'
    )
    lock_branch_end = source.index(
        'seed_node_id = getattr(seed_node, "objective_node_id", "") or ""'
    )
    lock_branch = source[lock_branch_start:lock_branch_end]

    assert "_start_seed_conductor_worker" not in lock_branch
    assert "_apply_seed_conductor_payload" not in lock_branch
    assert "_v8_1_switch_to_production" not in lock_branch
    assert "stop_play_for_runtime_stop" in lock_branch


def test_run_capture_exposes_stable_maturity_lock_state() -> None:
    source = inspect.getsource(CrankshaftMainWindow._build_current_run_capture_packet)

    assert "v8_1_3_7_stable_maturity_lock_result" in source
    assert "v8_1_3_7_stable_maturity_locked" in source


def run_all() -> None:
    test_lock_report_blocks_at_threshold()
    test_lock_report_does_not_block_below_threshold()
    test_lock_report_does_not_block_when_tree_is_not_mature()
    test_seed_check_locks_before_seed_provider_worker_can_start()
    test_run_capture_exposes_stable_maturity_lock_state()

    print("PASS: v8_1_3_7_stable_maturity_lock_smoke")


if __name__ == "__main__":
    run_all()