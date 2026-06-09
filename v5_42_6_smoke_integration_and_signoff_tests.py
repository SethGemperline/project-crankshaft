from __future__ import annotations

from crankshaft_v542_smoke_signoff import (
    CRANKSHAFT_V542_SMOKE_SIGNOFF_STATUS_READY,
    CRANKSHAFT_V542_SMOKE_SIGNOFF_VERSION,
    V542_REQUIRED_SMOKE_ENTRIES,
    build_v542_smoke_signoff_report,
    validate_v542_smoke_signoff_report,
)
from smoke_all import SMOKE_TESTS


def test_v5_42_6_smoke_signoff_passes():
    report = build_v542_smoke_signoff_report(
        discovered_smoke_entries=list(SMOKE_TESTS),
    )
    blockers = validate_v542_smoke_signoff_report(report)

    assert report.version == CRANKSHAFT_V542_SMOKE_SIGNOFF_VERSION
    assert report.ready is True
    assert report.status == CRANKSHAFT_V542_SMOKE_SIGNOFF_STATUS_READY
    assert blockers == []


def test_v5_42_6_all_required_smoke_entries_are_declared():
    report = build_v542_smoke_signoff_report(
        discovered_smoke_entries=list(SMOKE_TESTS),
    )

    assert report.required_smoke_entries == V542_REQUIRED_SMOKE_ENTRIES
    assert report.required_entry_count == 5
    assert report.discovered_required_entry_count == 5
    assert report.missing_required_entries == []
    assert report.all_required_smoke_entries_declared is True


def test_v5_42_6_confirms_each_v542_slice_is_smoke_integrated():
    report = build_v542_smoke_signoff_report(
        discovered_smoke_entries=list(SMOKE_TESTS),
    )

    assert report.workflow_bootstrap_smoke_integrated is True
    assert report.bootstrap_bridge_smoke_integrated is True
    assert report.trace_registry_smoke_integrated is True
    assert report.trace_ui_wiring_smoke_integrated is True
    assert report.registry_lifecycle_smoke_integrated is True


def test_v5_42_6_declares_v542_ready_for_v543():
    report = build_v542_smoke_signoff_report(
        discovered_smoke_entries=list(SMOKE_TESTS),
    )

    assert report.v542_bootstrap_complete is True
    assert report.v542_trace_ownership_complete is True
    assert report.v542_registry_lifecycle_complete is True
    assert report.v542_ready_for_v543_visibility_expansion is True
    assert report.metadata["next_milestone"] == "V5.43 visibility expansion"


def test_v5_42_6_signoff_is_report_only():
    report = build_v542_smoke_signoff_report(
        discovered_smoke_entries=list(SMOKE_TESTS),
    )

    assert report.imports_pyqt6 is False
    assert report.opens_ui is False
    assert report.runs_smoke_all_internally is False
    assert report.runs_runtime_bridge is False


def test_v5_42_6_preserves_boundaries():
    report = build_v542_smoke_signoff_report(
        discovered_smoke_entries=list(SMOKE_TESTS),
    )

    assert report.calls_live_provider is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.creates_runtime_tasks is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False


def run_all_tests():
    tests = [
        test_v5_42_6_smoke_signoff_passes,
        test_v5_42_6_all_required_smoke_entries_are_declared,
        test_v5_42_6_confirms_each_v542_slice_is_smoke_integrated,
        test_v5_42_6_declares_v542_ready_for_v543,
        test_v5_42_6_signoff_is_report_only,
        test_v5_42_6_preserves_boundaries,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("PASS: V5.42.6 smoke integration and signoff")


if __name__ == "__main__":
    run_all_tests()