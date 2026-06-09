from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional


# ============================================================
# PROJECT CRANKSHAFT V5.41.7
# SMOKE INTEGRATION
# ============================================================
#
# What this module does:
# - Freezes the V5.41 smoke policy.
# - Confirms V5.41.1 runtime bridge is smoke-integrated.
# - Confirms PyQt6 UI tests remain targeted/manual for V5.41.
#
# Boundary:
# - Smoke/signoff report only.
# - Does not import PyQt6.
# - Does not open the UI.
# - Does not call live provider.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not route/control AJ.
# - Does not enable organic growth.


CRANKSHAFT_V541_SMOKE_SIGNOFF_VERSION = "v5_41_7_smoke_integration"

CRANKSHAFT_V541_SMOKE_SIGNOFF_STATUS_READY = "v541_smoke_integration_ready"
CRANKSHAFT_V541_SMOKE_SIGNOFF_STATUS_BLOCKED = "v541_smoke_integration_blocked"


V541_REQUIRED_SMOKE_ENTRIES = [
    (
        "V5.41.1 runtime bridge",
        "v5_41_1_runtime_bridge_tests.py",
    ),
    (
        "V5.41.7 smoke integration",
        "v5_41_7_smoke_integration_tests.py",
    ),
]


V541_TARGETED_UI_TESTS_NOT_REQUIRED_IN_SMOKE = [
    "v5_41_2_pyqt6_application_shell_tests.py",
    "v5_41_3_objective_agent_map_panel_tests.py",
    "v5_41_4_node_diagnostic_panel_tests.py",
    "v5_41_5_run_controls_wiring_tests.py",
    "v5_41_6_status_bar_and_polish_tests.py",
]


@dataclass(frozen=True)
class CrankshaftV541SmokeSignoffReport:
    version: str
    ready: bool

    status: str
    required_smoke_entries: list[tuple[str, str]]
    discovered_smoke_entries: list[tuple[str, str]]

    runtime_bridge_smoke_integrated: bool
    smoke_signoff_integrated: bool
    ui_tests_kept_targeted_manual: bool

    phase2_thin_visibility_opened: bool = True
    no_live_provider_required: bool = True
    ui_tests_excluded_from_smoke_by_policy: bool = True

    # Protected boundaries.
    imports_pyqt6: bool = False
    opens_ui: bool = False
    calls_live_provider: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    creates_runtime_tasks: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def build_v541_smoke_signoff_report(
    *,
    discovered_smoke_entries: Optional[list[tuple[str, str]]] = None,
) -> CrankshaftV541SmokeSignoffReport:
    entries = list(discovered_smoke_entries or [])

    required_entries_present = all(
        required_entry in entries
        for required_entry in V541_REQUIRED_SMOKE_ENTRIES
    )

    runtime_bridge_smoke_integrated = V541_REQUIRED_SMOKE_ENTRIES[0] in entries
    smoke_signoff_integrated = V541_REQUIRED_SMOKE_ENTRIES[1] in entries

    ui_tests_present = [
        test_file
        for _, test_file in entries
        if test_file in V541_TARGETED_UI_TESTS_NOT_REQUIRED_IN_SMOKE
    ]

    ui_tests_kept_targeted_manual = not ui_tests_present

    blocking_flags: list[str] = []

    if not runtime_bridge_smoke_integrated:
        blocking_flags.append("missing_v5_41_1_runtime_bridge_smoke_entry")

    if not smoke_signoff_integrated:
        blocking_flags.append("missing_v5_41_7_smoke_integration_entry")

    if ui_tests_present:
        blocking_flags.append(
            "v541_ui_tests_should_remain_targeted_manual_not_smoke"
        )

    ready = bool(
        required_entries_present
        and runtime_bridge_smoke_integrated
        and smoke_signoff_integrated
        and ui_tests_kept_targeted_manual
        and not blocking_flags
    )

    return CrankshaftV541SmokeSignoffReport(
        version=CRANKSHAFT_V541_SMOKE_SIGNOFF_VERSION,
        ready=ready,
        status=(
            CRANKSHAFT_V541_SMOKE_SIGNOFF_STATUS_READY
            if ready
            else CRANKSHAFT_V541_SMOKE_SIGNOFF_STATUS_BLOCKED
        ),
        required_smoke_entries=list(V541_REQUIRED_SMOKE_ENTRIES),
        discovered_smoke_entries=entries,
        runtime_bridge_smoke_integrated=runtime_bridge_smoke_integrated,
        smoke_signoff_integrated=smoke_signoff_integrated,
        ui_tests_kept_targeted_manual=ui_tests_kept_targeted_manual,
        phase2_thin_visibility_opened=True,
        no_live_provider_required=True,
        ui_tests_excluded_from_smoke_by_policy=True,
        imports_pyqt6=False,
        opens_ui=False,
        calls_live_provider=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        creates_runtime_tasks=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        blocking_flags=blocking_flags,
        metadata={
            "v5_41_slice": "V5.41.7",
            "v5_41_complete_when_smoke_all_passes": True,
            "next_milestone": "V5.42 Phase 3 visibility expansion or next architecture directive",
        },
    )


def validate_v541_smoke_signoff_report(
    report: Optional[CrankshaftV541SmokeSignoffReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_v541_smoke_signoff_report"]

    if report.version != CRANKSHAFT_V541_SMOKE_SIGNOFF_VERSION:
        blockers.append("invalid_v541_smoke_signoff_version")

    if not report.ready:
        blockers.append("v541_smoke_signoff_not_ready")

    if report.status != CRANKSHAFT_V541_SMOKE_SIGNOFF_STATUS_READY:
        blockers.append("v541_smoke_signoff_status_not_ready")

    required_true_flags = {
        "runtime_bridge_smoke_integrated": report.runtime_bridge_smoke_integrated,
        "smoke_signoff_integrated": report.smoke_signoff_integrated,
        "ui_tests_kept_targeted_manual": report.ui_tests_kept_targeted_manual,
        "phase2_thin_visibility_opened": report.phase2_thin_visibility_opened,
        "no_live_provider_required": report.no_live_provider_required,
        "ui_tests_excluded_from_smoke_by_policy": (
            report.ui_tests_excluded_from_smoke_by_policy
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"v541_smoke_signoff_requires_{flag_name}")

    forbidden_true_flags = {
        "imports_pyqt6": report.imports_pyqt6,
        "opens_ui": report.opens_ui,
        "calls_live_provider": report.calls_live_provider,
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"v541_smoke_signoff_may_not_{flag_name}")

    for required_entry in V541_REQUIRED_SMOKE_ENTRIES:
        if required_entry not in report.discovered_smoke_entries:
            blockers.append(f"missing_required_smoke_entry:{required_entry[1]}")

    ui_smoke_files = {
        test_file
        for _, test_file in report.discovered_smoke_entries
        if test_file in V541_TARGETED_UI_TESTS_NOT_REQUIRED_IN_SMOKE
    }

    if ui_smoke_files:
        blockers.append(
            "v541_ui_tests_present_in_smoke_all:"
            + ",".join(sorted(ui_smoke_files))
        )

    blockers.extend(report.blocking_flags)

    return blockers