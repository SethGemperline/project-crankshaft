from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any, Optional

from PyQt6.QtWidgets import QLabel, QStatusBar, QWidget


# ============================================================
# PROJECT CRANKSHAFT V5.41.6 / V5.44.5
# STATUS BAR AND PROVIDER STATUS INDICATOR
# ============================================================
#
# What this module does:
# - Provides a dedicated bottom status bar for the PyQt6 operator shell.
# - Shows system status, last action, provider status, and timestamp.
# - Keeps the status surface readable and consistent.
# - Displays Ollama connection availability as a UI indicator only.
#
# Boundary:
# - UI status display only.
# - No runtime bridge calls.
# - No provider generation calls.
# - No agent decision wiring.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No RuntimeTask creation.
# - No AJ integration.
# - No organic growth.


CRANKSHAFT_UI_STATUS_BAR_VERSION = "v5_44_5_status_bar_provider_status"

CRANKSHAFT_STATUS_READY = "ready"
CRANKSHAFT_STATUS_RUNNING = "running"
CRANKSHAFT_STATUS_PAUSED = "paused"
CRANKSHAFT_STATUS_BLOCKED = "blocked"
CRANKSHAFT_STATUS_ERROR = "error"

CRANKSHAFT_PROVIDER_STATUS_UNKNOWN = "unknown"
CRANKSHAFT_PROVIDER_STATUS_CONNECTED = "connected"
CRANKSHAFT_PROVIDER_STATUS_OFFLINE = "offline"
CRANKSHAFT_PROVIDER_STATUS_DISABLED = "disabled"
CRANKSHAFT_PROVIDER_STATUS_UNAVAILABLE = "unavailable"
CRANKSHAFT_PROVIDER_STATUS_TIMEOUT = "timeout"
CRANKSHAFT_PROVIDER_STATUS_MALFORMED = "malformed"


@dataclass(frozen=True)
class CrankshaftStatusBarReport:
    version: str
    built: bool

    system_status: str
    last_action: str
    last_timestamp: str

    provider_status: str
    provider_detail: str
    provider_enabled: bool

    system_label_present: bool
    action_label_present: bool
    provider_label_present: bool
    timestamp_label_present: bool

    status_surface_only: bool = True
    runtime_bridge_connected_directly: bool = False
    provider_status_indicator_present: bool = True

    # Protected boundaries.
    calls_live_provider: bool = False
    wires_agent_decision_points: bool = False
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


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _timestamp_now() -> str:
    return datetime.now().strftime("%H:%M:%S")


def _normalize_provider_status(value: Any) -> str:
    cleaned = _clean_text(value).lower()

    allowed = {
        CRANKSHAFT_PROVIDER_STATUS_UNKNOWN,
        CRANKSHAFT_PROVIDER_STATUS_CONNECTED,
        CRANKSHAFT_PROVIDER_STATUS_OFFLINE,
        CRANKSHAFT_PROVIDER_STATUS_DISABLED,
        CRANKSHAFT_PROVIDER_STATUS_UNAVAILABLE,
        CRANKSHAFT_PROVIDER_STATUS_TIMEOUT,
        CRANKSHAFT_PROVIDER_STATUS_MALFORMED,
    }

    if cleaned in allowed:
        return cleaned

    return CRANKSHAFT_PROVIDER_STATUS_UNKNOWN


class CrankshaftStatusBar(QStatusBar):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)

        self.setObjectName("crankshaft_bottom_status_bar")

        self.system_status = CRANKSHAFT_STATUS_READY
        self.last_action = "Status bar initialized."
        self.last_timestamp = _timestamp_now()

        self.provider_status = CRANKSHAFT_PROVIDER_STATUS_UNKNOWN
        self.provider_detail = "Ollama status not checked."
        self.provider_enabled = False

        self.system_label = QLabel("System: ready")
        self.system_label.setObjectName("crankshaft_status_system_label")

        self.action_label = QLabel("Last action: Status bar initialized.")
        self.action_label.setObjectName("crankshaft_status_action_label")

        self.provider_label = QLabel("Ollama: unknown")
        self.provider_label.setObjectName("crankshaft_status_provider_label")
        self.provider_label.setToolTip(self.provider_detail)

        self.timestamp_label = QLabel(f"Updated: {self.last_timestamp}")
        self.timestamp_label.setObjectName("crankshaft_status_timestamp_label")

        self.addPermanentWidget(self.system_label, 0)
        self.addPermanentWidget(self.action_label, 1)
        self.addPermanentWidget(self.provider_label, 0)
        self.addPermanentWidget(self.timestamp_label, 0)

        self.show_action("V5.44.5 status bar ready.", status=CRANKSHAFT_STATUS_READY)

    def show_action(
        self,
        action: str,
        *,
        status: str = CRANKSHAFT_STATUS_READY,
    ) -> None:
        cleaned_status = _clean_text(status) or CRANKSHAFT_STATUS_READY
        cleaned_action = _clean_text(action) or "No action."

        self.system_status = cleaned_status
        self.last_action = cleaned_action
        self.last_timestamp = _timestamp_now()

        self.system_label.setText(f"System: {self.system_status}")
        self.action_label.setText(f"Last action: {self.last_action}")
        self.timestamp_label.setText(f"Updated: {self.last_timestamp}")

        # Also keep QStatusBar's normal message channel useful.
        super().showMessage(self.last_action)

    def set_provider_status(
        self,
        status: str,
        *,
        enabled: bool = False,
        detail: str = "",
    ) -> None:
        normalized = _normalize_provider_status(status)
        cleaned_detail = _clean_text(detail) or f"Ollama status: {normalized}"

        self.provider_status = normalized
        self.provider_enabled = bool(enabled)
        self.provider_detail = cleaned_detail
        self.last_timestamp = _timestamp_now()

        enabled_suffix = " enabled" if self.provider_enabled else ""
        self.provider_label.setText(f"Ollama: {self.provider_status}{enabled_suffix}")
        self.provider_label.setToolTip(self.provider_detail)
        self.timestamp_label.setText(f"Updated: {self.last_timestamp}")

    def show_ollama_connected(
        self,
        *,
        enabled: bool = False,
        detail: str = "Ollama connection check succeeded.",
    ) -> None:
        self.set_provider_status(
            CRANKSHAFT_PROVIDER_STATUS_CONNECTED,
            enabled=enabled,
            detail=detail,
        )

    def show_ollama_offline(
        self,
        *,
        enabled: bool = False,
        detail: str = "Ollama is offline or unreachable.",
    ) -> None:
        self.set_provider_status(
            CRANKSHAFT_PROVIDER_STATUS_OFFLINE,
            enabled=enabled,
            detail=detail,
        )

    def show_ollama_unavailable(
        self,
        *,
        enabled: bool = False,
        detail: str = "Ollama is unavailable.",
    ) -> None:
        self.set_provider_status(
            CRANKSHAFT_PROVIDER_STATUS_UNAVAILABLE,
            enabled=enabled,
            detail=detail,
        )

    def show_ollama_disabled(
        self,
        *,
        detail: str = "Live provider disabled by operator config.",
    ) -> None:
        self.set_provider_status(
            CRANKSHAFT_PROVIDER_STATUS_DISABLED,
            enabled=False,
            detail=detail,
        )

    def show_ready(self, action: str) -> None:
        self.show_action(action, status=CRANKSHAFT_STATUS_READY)

    def show_running(self, action: str) -> None:
        self.show_action(action, status=CRANKSHAFT_STATUS_RUNNING)

    def show_paused(self, action: str) -> None:
        self.show_action(action, status=CRANKSHAFT_STATUS_PAUSED)

    def show_blocked(self, action: str) -> None:
        self.show_action(action, status=CRANKSHAFT_STATUS_BLOCKED)

    def show_error(self, action: str) -> None:
        self.show_action(action, status=CRANKSHAFT_STATUS_ERROR)

    def inspect_status_bar(self) -> CrankshaftStatusBarReport:
        blocking_flags: list[str] = []

        if self.system_label is None:
            blocking_flags.append("missing_system_status_label")

        if self.action_label is None:
            blocking_flags.append("missing_last_action_label")

        if self.provider_label is None:
            blocking_flags.append("missing_provider_status_label")

        if self.timestamp_label is None:
            blocking_flags.append("missing_timestamp_label")

        return CrankshaftStatusBarReport(
            version=CRANKSHAFT_UI_STATUS_BAR_VERSION,
            built=not blocking_flags,
            system_status=self.system_status,
            last_action=self.last_action,
            last_timestamp=self.last_timestamp,
            provider_status=self.provider_status,
            provider_detail=self.provider_detail,
            provider_enabled=self.provider_enabled,
            system_label_present=self.system_label is not None,
            action_label_present=self.action_label is not None,
            provider_label_present=self.provider_label is not None,
            timestamp_label_present=self.timestamp_label is not None,
            status_surface_only=True,
            runtime_bridge_connected_directly=False,
            provider_status_indicator_present=self.provider_label is not None,
            calls_live_provider=False,
            wires_agent_decision_points=False,
            mutates_runtime_topology=False,
            mutates_objective_tree_structure=False,
            creates_runtime_tasks=False,
            routes_or_controls_judgment=False,
            organic_growth_enabled=False,
            blocking_flags=blocking_flags,
            metadata={
                "v5_41_slice": "V5.41.6",
                "v5_44_slice": "V5.44.5",
                "provider_status_surface": "ollama_status_indicator",
                "provider_generation_deferred": True,
                "agent_wiring_deferred_until_v5_45": True,
            },
        )


def validate_crankshaft_status_bar_report(
    report: Optional[CrankshaftStatusBarReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_crankshaft_status_bar_report"]

    if report.version != CRANKSHAFT_UI_STATUS_BAR_VERSION:
        blockers.append("invalid_crankshaft_status_bar_version")

    if not report.built:
        blockers.append("crankshaft_status_bar_not_built")

    required_true_flags = {
        "system_label_present": report.system_label_present,
        "action_label_present": report.action_label_present,
        "provider_label_present": report.provider_label_present,
        "timestamp_label_present": report.timestamp_label_present,
        "status_surface_only": report.status_surface_only,
        "provider_status_indicator_present": report.provider_status_indicator_present,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"crankshaft_status_bar_requires_{flag_name}")

    forbidden_true_flags = {
        "runtime_bridge_connected_directly": report.runtime_bridge_connected_directly,
        "calls_live_provider": report.calls_live_provider,
        "wires_agent_decision_points": report.wires_agent_decision_points,
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"crankshaft_status_bar_may_not_{flag_name}")

    if not _clean_text(report.system_status):
        blockers.append("crankshaft_status_bar_missing_system_status")

    if not _clean_text(report.last_action):
        blockers.append("crankshaft_status_bar_missing_last_action")

    if not _clean_text(report.provider_status):
        blockers.append("crankshaft_status_bar_missing_provider_status")

    if not _clean_text(report.last_timestamp):
        blockers.append("crankshaft_status_bar_missing_timestamp")

    blockers.extend(report.blocking_flags)

    return blockers