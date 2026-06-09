from __future__ import annotations

from crankshaft_v541_smoke_signoff import (
    CRANKSHAFT_V541_SMOKE_SIGNOFF_STATUS_READY,
    CRANKSHAFT_V541_SMOKE_SIGNOFF_VERSION,
    V541_REQUIRED_SMOKE_ENTRIES,
    V541_TARGETED_UI_TESTS_NOT_REQUIRED_IN_SMOKE,
    build_v541_smoke_signoff_report,
    validate_v541_smoke_signoff_report,
)
from smoke_all import SMOKE_TESTS


def test_v5_41_7_smoke_entries_are_declared():
    report = build_v541_smoke_signoff_report(
        discovered_smoke_entries=list(SMOKE_TESTS),
    )
    blockers = validate_v541_smoke_signoff_report(report)

    assert report.version == CRANKSHAFT_V541_SMOKE_SIGNOFF_VERSION
    assert report.ready is True
    assert report.status == CRANKSHAFT_V541_SMOKE_SIGNOFF_STATUS_READY
    assert blockers == []


def test_v5_41_7_runtime_bridge_is_smoke_integrated():
    report = build_v541_smoke_signoff_report(
        discovered_smoke_entries=list(SMOKE_TESTS),
    )

    assert V541_REQUIRED_SMOKE_ENTRIES[0] in report.discovered_smoke_entries
    assert report.runtime_bridge_smoke_integrated is True


def test_v5_41_7_smoke_signoff_is_smoke_integrated():
    report = build_v541_smoke_signoff_report(
        discovered_smoke_entries=list(SMOKE_TESTS),
    )

    assert V541_REQUIRED_SMOKE_ENTRIES[1] in report.discovered_smoke_entries
    assert report.smoke_signoff_integrated is True


def test_v5_41_7_ui_tests_remain_targeted_manual_not_smoke():
    smoke_files = {
        test_file
        for _, test_file in SMOKE_TESTS
    }

    for ui_test_file in V541_TARGETED_UI_TESTS_NOT_REQUIRED_IN_SMOKE:
        assert ui_test_file not in smoke_files

    report = build_v541_smoke_signoff_report(
        discovered_smoke_entries=list(SMOKE_TESTS),
    )

    assert report.ui_tests_kept_targeted_manual is True
    assert report.ui_tests_excluded_from_smoke_by_policy is True


def test_v5_41_7_preserves_boundaries():
    report = build_v541_smoke_signoff_report(
        discovered_smoke_entries=list(SMOKE_TESTS),
    )

    assert report.imports_pyqt6 is False
    assert report.opens_ui is False
    assert report.calls_live_provider is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.creates_runtime_tasks is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False


def test_v5_41_7_points_to_next_architecture_step():
    report = build_v541_smoke_signoff_report(
        discovered_smoke_entries=list(SMOKE_TESTS),
    )

    assert report.metadata["v5_41_slice"] == "V5.41.7"
    assert report.metadata["v5_41_complete_when_smoke_all_passes"] is True
    assert report.metadata["next_milestone"] == (
        "V5.42 Phase 3 visibility expansion or next architecture directive"
    )


def run_all_tests():
    tests = [
        test_v5_41_7_smoke_entries_are_declared,
        test_v5_41_7_runtime_bridge_is_smoke_integrated,
        test_v5_41_7_smoke_signoff_is_smoke_integrated,
        test_v5_41_7_ui_tests_remain_targeted_manual_not_smoke,
        test_v5_41_7_preserves_boundaries,
        test_v5_41_7_points_to_next_architecture_step,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.41.7 Smoke Integration")


if __name__ == "__main__":
    run_all_tests()