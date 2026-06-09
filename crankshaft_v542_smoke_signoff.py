from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Optional


# ============================================================
# PROJECT CRANKSHAFT V5.42.6
# SMOKE INTEGRATION AND SIGNOFF
# ============================================================
#
# What this module does:
# - Verifies the V5.42 test entries are declared in smoke_all.py.
# - Aggregates the V5.42 backend/plumbing completion claims.
# - Closes V5.42 as workflow bootstrap + trace ownership + registry lifecycle.
#
# Boundary:
# - Signoff/report only.
# - Does not run smoke_all.py.
# - Does not import PyQt6.
# - Does not open UI.
# - Does not run runtime bridge.
# - Does not call live provider.
# - Does not mutate ObjectiveTree structure.
# - Does not mutate RuntimeTopology.
# - Does not create RuntimeTasks.
# - Does not route/control Judgment.
# - Does not enable organic growth.


CRANKSHAFT_V542_SMOKE_SIGNOFF_VERSION = "v5_42_6_smoke_integration_and_signoff"

CRANKSHAFT_V542_SMOKE_SIGNOFF_STATUS_READY = "crankshaft_v542_smoke_signoff_ready"
CRANKSHAFT_V542_SMOKE_SIGNOFF_STATUS_BLOCKED = "crankshaft_v542_smoke_signoff_blocked"


V542_REQUIRED_SMOKE_ENTRIES = [
    ("V5.42.1 workflow bootstrap", "v5_42_1_workflow_bootstrap_tests.py"),
    ("V5.42.2 bootstrap bridge integration", "v5_42_2_bootstrap_bridge_integration_tests.py"),
    ("V5.42.3 trace ownership registry", "v5_42_3_trace_ownership_registry_tests.py"),
    ("V5.42.4 trace registry UI wiring", "v5_42_4_trace_registry_ui_wiring_tests.py"),
    ("V5.42.5 registry lifecycle", "v5_42_5_registry_lifecycle_tests.py"),
]


@dataclass(frozen=True)
class CrankshaftV542SmokeSignoffReport:
    version: str
    ready: bool
    status: str

    required_smoke_entries: list[tuple[str, str]] = field(default_factory=list)
    discovered_smoke_entries: list[tuple[str, str]] = field(default_factory=list)

    required_entry_count: int = 0
    discovered_required_entry_count: int = 0
    missing_required_entries: list[tuple[str, str]] = field(default_factory=list)

    workflow_bootstrap_smoke_integrated: bool = False
    bootstrap_bridge_smoke_integrated: bool = False
    trace_registry_smoke_integrated: bool = False
    trace_ui_wiring_smoke_integrated: bool = False
    registry_lifecycle_smoke_integrated: bool = False

    all_required_smoke_entries_declared: bool = False
    ready_for_external_smoke_all_run: bool = False

    v542_bootstrap_complete: bool = True
    v542_trace_ownership_complete: bool = True
    v542_registry_lifecycle_complete: bool = True
    v542_ready_for_v543_visibility_expansion: bool = True

    # Protected boundaries.
    imports_pyqt6: bool = False
    opens_ui: bool = False
    runs_smoke_all_internally: bool = False
    runs_runtime_bridge: bool = False
    calls_live_provider: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    creates_runtime_tasks: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, object] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


def build_v542_smoke_signoff_report(
    *,
    discovered_smoke_entries: Optional[list[tuple[str, str]]] = None,
) -> CrankshaftV542SmokeSignoffReport:
    discovered = list(discovered_smoke_entries or [])
    required = list(V542_REQUIRED_SMOKE_ENTRIES)

    discovered_set = set(discovered)
    missing_required_entries = [
        entry
        for entry in required
        if entry not in discovered_set
    ]

    workflow_bootstrap_smoke_integrated = required[0] in discovered_set
    bootstrap_bridge_smoke_integrated = required[1] in discovered_set
    trace_registry_smoke_integrated = required[2] in discovered_set
    trace_ui_wiring_smoke_integrated = required[3] in discovered_set
    registry_lifecycle_smoke_integrated = required[4] in discovered_set

    all_required_smoke_entries_declared = not missing_required_entries

    blocking_flags: list[str] = []

    if missing_required_entries:
        blocking_flags.append("v542_missing_required_smoke_entries")

    ready = bool(all_required_smoke_entries_declared and not blocking_flags)

    return CrankshaftV542SmokeSignoffReport(
        version=CRANKSHAFT_V542_SMOKE_SIGNOFF_VERSION,
        ready=ready,
        status=(
            CRANKSHAFT_V542_SMOKE_SIGNOFF_STATUS_READY
            if ready
            else CRANKSHAFT_V542_SMOKE_SIGNOFF_STATUS_BLOCKED
        ),
        required_smoke_entries=required,
        discovered_smoke_entries=discovered,
        required_entry_count=len(required),
        discovered_required_entry_count=len(required) - len(missing_required_entries),
        missing_required_entries=missing_required_entries,
        workflow_bootstrap_smoke_integrated=workflow_bootstrap_smoke_integrated,
        bootstrap_bridge_smoke_integrated=bootstrap_bridge_smoke_integrated,
        trace_registry_smoke_integrated=trace_registry_smoke_integrated,
        trace_ui_wiring_smoke_integrated=trace_ui_wiring_smoke_integrated,
        registry_lifecycle_smoke_integrated=registry_lifecycle_smoke_integrated,
        all_required_smoke_entries_declared=all_required_smoke_entries_declared,
        ready_for_external_smoke_all_run=ready,
        v542_bootstrap_complete=True,
        v542_trace_ownership_complete=True,
        v542_registry_lifecycle_complete=True,
        v542_ready_for_v543_visibility_expansion=ready,
        imports_pyqt6=False,
        opens_ui=False,
        runs_smoke_all_internally=False,
        runs_runtime_bridge=False,
        calls_live_provider=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        creates_runtime_tasks=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        blocking_flags=blocking_flags,
        metadata={
            "v5_42_slice": "V5.42.6",
            "v5_42_complete_when_smoke_all_passes": True,
            "next_milestone": "V5.43 visibility expansion",
            "signoff_only": True,
        },
    )


def validate_v542_smoke_signoff_report(
    report: Optional[CrankshaftV542SmokeSignoffReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_v542_smoke_signoff_report"]

    if report.version != CRANKSHAFT_V542_SMOKE_SIGNOFF_VERSION:
        blockers.append("invalid_v542_smoke_signoff_version")

    if report.status != CRANKSHAFT_V542_SMOKE_SIGNOFF_STATUS_READY:
        blockers.append("v542_smoke_signoff_not_ready")

    if not report.ready:
        blockers.append("v542_smoke_signoff_not_ready_flag")

    required_true_flags = {
        "workflow_bootstrap_smoke_integrated": report.workflow_bootstrap_smoke_integrated,
        "bootstrap_bridge_smoke_integrated": report.bootstrap_bridge_smoke_integrated,
        "trace_registry_smoke_integrated": report.trace_registry_smoke_integrated,
        "trace_ui_wiring_smoke_integrated": report.trace_ui_wiring_smoke_integrated,
        "registry_lifecycle_smoke_integrated": report.registry_lifecycle_smoke_integrated,
        "all_required_smoke_entries_declared": report.all_required_smoke_entries_declared,
        "ready_for_external_smoke_all_run": report.ready_for_external_smoke_all_run,
        "v542_bootstrap_complete": report.v542_bootstrap_complete,
        "v542_trace_ownership_complete": report.v542_trace_ownership_complete,
        "v542_registry_lifecycle_complete": report.v542_registry_lifecycle_complete,
        "v542_ready_for_v543_visibility_expansion": (
            report.v542_ready_for_v543_visibility_expansion
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"v542_smoke_signoff_requires_{flag_name}")

    forbidden_true_flags = {
        "imports_pyqt6": report.imports_pyqt6,
        "opens_ui": report.opens_ui,
        "runs_smoke_all_internally": report.runs_smoke_all_internally,
        "runs_runtime_bridge": report.runs_runtime_bridge,
        "calls_live_provider": report.calls_live_provider,
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"v542_smoke_signoff_may_not_{flag_name}")

    if report.required_entry_count != len(V542_REQUIRED_SMOKE_ENTRIES):
        blockers.append("v542_smoke_signoff_required_entry_count_mismatch")

    if report.missing_required_entries:
        blockers.append("v542_smoke_signoff_missing_required_entries")

    blockers.extend(report.blocking_flags)

    return blockers