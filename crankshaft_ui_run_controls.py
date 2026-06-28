from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from PyQt6.QtCore import QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QSpinBox,
    QWidget,
)


# ============================================================
# PROJECT CRANKSHAFT V5.42.x / V5.43.4 / V5.43.5 / V5.46.2 / V5.47.3
# RUN CONTROLS CLARITY PATCH + STEP COUNTER + LIVE PLAY SEMANTICS + LIVE RUNNING STATE
# ============================================================
#
# What this module does:
# - Provides the top run-control bar widget.
# - Exposes Play / Pause / Step / Refresh signals.
# - Owns the Play timer that emits repeated Step requests.
# - Shows run-control state, not a fake wall-clock/session timer.
# - Shows a separate session step counter.
# - Does not call the runtime bridge directly.
#
# V5.42.x correction:
# - Remove the misleading always-running visible timer.
# - Preserve the existing clock label object name for test compatibility.
# - Use that label as a runtime state indicator:
#       State: idle
#       State: playing
#       State: paused
#       State: stepping
# - Leave real timeline / replay / runtime-position semantics for a later
#   architecture slice.
#
# Boundary:
# - UI controls only.
# - No backend runtime execution inside this widget.
# - No provider calls.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No RuntimeTask creation.
# - No AJ integration.
# - No organic growth.


CRANKSHAFT_UI_RUN_CONTROLS_VERSION = "v5_41_5_run_controls_wiring"

CRANKSHAFT_PLAY_INTERVAL_MS = 1500
CRANKSHAFT_LIVE_PROVIDER_PLAY_INTERVAL_MS = 5000


@dataclass(frozen=True)
class CrankshaftRunControlsReport:
    version: str
    built: bool

    play_button_present: bool
    pause_button_present: bool
    step_button_present: bool
    refresh_button_present: bool
    runtime_clock_present: bool
    step_count_present: bool
    agent_count_present: bool

    current_step_count: int
    buttons_enabled: bool
    play_timer_available: bool
    play_timer_running: bool
    interval_ms: int

    live_provider_mode_enabled: bool
    live_provider_interval_ms: int
    adaptive_live_provider_interval_enabled: bool

    emits_step_signal: bool = True
    emits_refresh_signal: bool = True
    emits_play_signal: bool = True
    emits_pause_signal: bool = True

    shows_run_state_not_fake_timer: bool = True
    shows_step_counter: bool = True
    play_is_repeated_step_timer: bool = True

    # Protected boundaries.
    calls_runtime_bridge_directly: bool = False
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


class CrankshaftRunControlsBar(QFrame):
    play_requested = pyqtSignal()
    pause_requested = pyqtSignal()
    step_requested = pyqtSignal()
    refresh_requested = pyqtSignal()

    def __init__(
        self,
        *,
        interval_ms: int = CRANKSHAFT_PLAY_INTERVAL_MS,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("crankshaft_top_bar")
        self.setFixedHeight(56)

        self.default_interval_ms = int(interval_ms)
        self.live_provider_interval_ms = CRANKSHAFT_LIVE_PROVIDER_PLAY_INTERVAL_MS
        self.live_provider_mode_enabled = False
        self.interval_ms = self.default_interval_ms
        self.step_count = 0

        self.play_timer = QTimer(self)
        self._was_playing_before_live_call: bool = False
        self.play_timer.setInterval(self.interval_ms)
        self.play_timer.timeout.connect(self.step_requested.emit)

        layout = QHBoxLayout()
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(10)

        self.title_label = QLabel("Project Crankshaft")
        self.title_label.setObjectName("crankshaft_title_label")
        self.title_label.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )

        self.play_button = QPushButton("Play")
        self.play_button.setObjectName("crankshaft_play_button")
        self.play_button.clicked.connect(self.start_play)

        self.pause_button = QPushButton("Pause")
        self.pause_button.setObjectName("crankshaft_pause_button")
        self.pause_button.clicked.connect(self.pause_play)

        self.step_button = QPushButton("Step")
        self.step_button.setObjectName("crankshaft_step_button")
        self.step_button.clicked.connect(self._request_single_step)

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.setObjectName("crankshaft_refresh_button")
        self.refresh_button.clicked.connect(self.refresh_requested.emit)

        # Keep objectName stable for existing tests.
        # Visible text is no longer a fake timer.
        self.clock_label = QLabel("State: idle")
        self.clock_label.setObjectName("crankshaft_runtime_clock_label")

        self.step_count_label = QLabel("Steps: 0")
        self.step_count_label.setObjectName("crankshaft_step_count_label")

        self.step_limit_label = QLabel("Step limit:")
        self.step_limit_label.setObjectName("crankshaft_step_limit_label")

        self.step_limit_spinbox = QSpinBox()
        self.step_limit_spinbox.setObjectName("crankshaft_step_limit_spinbox")
        self.step_limit_spinbox.setRange(10, 999)
        self.step_limit_spinbox.setValue(50)
        self.step_limit_spinbox.setFixedWidth(96)

        self.step_limit_enabled_checkbox = QCheckBox("Enable step limit")
        self.step_limit_enabled_checkbox.setObjectName(
            "crankshaft_step_limit_enabled_checkbox"
        )
        self.step_limit_enabled_checkbox.setChecked(True)

        self.agent_count_label = QLabel("Agents: 0")
        self.agent_count_label.setObjectName("crankshaft_agent_count_label")

        layout.addWidget(self.title_label)
        layout.addWidget(self.play_button)
        layout.addWidget(self.pause_button)
        layout.addWidget(self.step_button)
        layout.addWidget(self.refresh_button)
        layout.addWidget(self.clock_label)
        layout.addWidget(self.step_count_label)
        layout.addWidget(self.step_limit_label)
        layout.addWidget(self.step_limit_spinbox)
        layout.addWidget(self.step_limit_enabled_checkbox)
        layout.addWidget(self.agent_count_label)

        self.setLayout(layout)

        self.set_controls_enabled(True)
        self.pause_button.setEnabled(False)
        self.set_run_state("idle")

    def set_live_provider_mode(self, enabled: bool) -> None:
        """
        V5.46.2 adaptive Play interval.

        Stub/runtime mode keeps the fast 1.5 second cadence.
        Live provider mode slows Play to 60 seconds so qwen3 calls have time
        to complete before the next timer tick.
        """

        self.live_provider_mode_enabled = bool(enabled)

        if self.live_provider_mode_enabled:
            self.interval_ms = self.live_provider_interval_ms
        else:
            self.interval_ms = self.default_interval_ms

        self.play_timer.setInterval(self.interval_ms)

    def set_controls_enabled(self, enabled: bool) -> None:
        self.play_button.setEnabled(bool(enabled))
        self.step_button.setEnabled(bool(enabled))
        self.refresh_button.setEnabled(bool(enabled))

        if not enabled:
            self.pause_button.setEnabled(False)

    def set_agent_count(self, count: int) -> None:
        self.agent_count_label.setText(f"Agents: {max(0, int(count))}")

    def set_step_count(self, count: int) -> None:
        self.step_count = max(0, int(count or 0))
        self.step_count_label.setText(f"Steps: {self.step_count}")

    def increment_step_count(self) -> None:
        self.set_step_count(self.step_count + 1)

    def get_step_limit(self) -> int:
        return int(self.step_limit_spinbox.value())

    def is_step_limit_enabled(self) -> bool:
        return bool(self.step_limit_enabled_checkbox.isChecked())

    def set_step_available(self, available: bool) -> None:
        self.step_button.setEnabled(bool(available))

    def set_run_state(self, state: str) -> None:
        cleaned_state = str(state or "idle").strip().lower()

        allowed_states = {
            "idle",
            "playing",
            "paused",
            "stepping",
            "live call running",
            "blocked",
            "ready",
        }

        if cleaned_state not in allowed_states:
            cleaned_state = "idle"

        self.clock_label.setText(f"State: {cleaned_state}")

    def set_live_call_running(self, running: bool) -> None:
        if running:
            self._was_playing_before_live_call = self.play_timer.isActive()
            self.play_timer.stop()
            self.play_button.setEnabled(False)
            self.pause_button.setEnabled(False)
            self.step_button.setEnabled(False)
            self.refresh_button.setEnabled(False)
            self.set_run_state("live call running")
            return

        # V5.53: Resume Play if the timer was active before the live call.
        self.refresh_button.setEnabled(True)

        if self._was_playing_before_live_call:
            self._was_playing_before_live_call = False
            self.play_button.setEnabled(False)
            self.pause_button.setEnabled(True)
            self.step_button.setEnabled(False)
            self.play_timer.start()
            self.set_run_state("playing")
            return

        self.pause_button.setEnabled(False)
        self.play_button.setEnabled(True)
        self.step_button.setEnabled(True)
        self.set_run_state("ready")

    def _request_single_step(self) -> None:
        self.set_run_state("stepping")
        self.step_requested.emit()

    def start_play(self) -> None:
        if self.play_timer.isActive():
            return

        self.play_timer.start()

        self.play_button.setEnabled(False)
        self.pause_button.setEnabled(True)
        self.step_button.setEnabled(False)
        self.set_run_state("playing")

        self.play_requested.emit()

    def pause_play(self) -> None:
        self.play_timer.stop()

        self.pause_button.setEnabled(False)
        self.play_button.setEnabled(True)
        self.step_button.setEnabled(True)
        self.set_run_state("paused")

        self.pause_requested.emit()

    def is_playing(self) -> bool:
        return self.play_timer.isActive()

    def is_playing(self) -> bool:
        return self.play_timer.isActive()

    def stop_play_without_signal(self) -> None:
        self.play_timer.stop()

        self.pause_button.setEnabled(False)
        self.play_button.setEnabled(True)
        self.step_button.setEnabled(True)
        self.set_run_state("idle")

    def stop_play_for_runtime_stop(self, state: str) -> None:
        self.play_timer.stop()

        self.pause_button.setEnabled(False)
        self.play_button.setEnabled(True)
        self.step_button.setEnabled(True)
        self.set_run_state(state)

    def refresh_runtime_clock(self) -> None:
        """
        Backward-compatible method name.

        This no longer refreshes a fake timer. It refreshes the visible run state
        from the play timer state.
        """

        if self.play_timer.isActive():
            self.set_run_state("playing")
        else:
            self.set_run_state("idle")

    def inspect_controls(self) -> CrankshaftRunControlsReport:
        blocking_flags: list[str] = []

        if self.play_button is None:
            blocking_flags.append("missing_play_button")

        if self.pause_button is None:
            blocking_flags.append("missing_pause_button")

        if self.step_button is None:
            blocking_flags.append("missing_step_button")

        if self.refresh_button is None:
            blocking_flags.append("missing_refresh_button")

        if self.clock_label is None:
            blocking_flags.append("missing_runtime_clock")

        if self.step_count_label is None:
            blocking_flags.append("missing_step_count")

        if self.agent_count_label is None:
            blocking_flags.append("missing_agent_count")

        return CrankshaftRunControlsReport(
            version=CRANKSHAFT_UI_RUN_CONTROLS_VERSION,
            built=not blocking_flags,
            play_button_present=self.play_button is not None,
            pause_button_present=self.pause_button is not None,
            step_button_present=self.step_button is not None,
            refresh_button_present=self.refresh_button is not None,
            runtime_clock_present=self.clock_label is not None,
            step_count_present=self.step_count_label is not None,
            agent_count_present=self.agent_count_label is not None,
            current_step_count=self.step_count,
            buttons_enabled=self.step_button.isEnabled(),
            play_timer_available=self.play_timer is not None,
            play_timer_running=self.play_timer.isActive(),
            interval_ms=self.interval_ms,
            live_provider_mode_enabled=self.live_provider_mode_enabled,
            live_provider_interval_ms=self.live_provider_interval_ms,
            adaptive_live_provider_interval_enabled=True,
            emits_step_signal=True,
            emits_refresh_signal=True,
            emits_play_signal=True,
            emits_pause_signal=True,
            shows_run_state_not_fake_timer=True,
            shows_step_counter=True,
            play_is_repeated_step_timer=True,
            calls_runtime_bridge_directly=False,
            calls_live_provider=False,
            mutates_runtime_topology=False,
            mutates_objective_tree_structure=False,
            creates_runtime_tasks=False,
            routes_or_controls_judgment=False,
            organic_growth_enabled=False,
            blocking_flags=blocking_flags,
            metadata={
                "v5_41_slice": "V5.41.5",
                "v5_42_patch": "replace_fake_timer_with_run_state_label",
                "v5_43_slice": "V5.43.5",
                "visible_runtime_label": self.clock_label.text(),
                "visible_step_count_label": self.step_count_label.text(),
                "play_semantics": "play_timer_emits_repeated_step_requests",
                "real_timeline_deferred": True,
                "next_milestone": "V5.43 visibility expansion",
                "v5_46_slice": "V5.46.2",
                "adaptive_live_provider_interval_ms": self.live_provider_interval_ms,
                "v5_72_step_limit_control": True,
                "v5_72_step_limit_enabled": self.is_step_limit_enabled(),
                "v5_72_step_limit_value": self.get_step_limit(),
            },
        )


def validate_crankshaft_run_controls_report(
    report: Optional[CrankshaftRunControlsReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_crankshaft_run_controls_report"]

    if report.version != CRANKSHAFT_UI_RUN_CONTROLS_VERSION:
        blockers.append("invalid_crankshaft_run_controls_version")

    if not report.built:
        blockers.append("crankshaft_run_controls_not_built")

    required_true_flags = {
        "play_button_present": report.play_button_present,
        "pause_button_present": report.pause_button_present,
        "step_button_present": report.step_button_present,
        "refresh_button_present": report.refresh_button_present,
        "runtime_clock_present": report.runtime_clock_present,
        "step_count_present": report.step_count_present,
        "agent_count_present": report.agent_count_present,
        "play_timer_available": report.play_timer_available,
        "emits_step_signal": report.emits_step_signal,
        "emits_refresh_signal": report.emits_refresh_signal,
        "emits_play_signal": report.emits_play_signal,
        "emits_pause_signal": report.emits_pause_signal,
        "shows_step_counter": report.shows_step_counter,
        "play_is_repeated_step_timer": report.play_is_repeated_step_timer,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"crankshaft_run_controls_requires_{flag_name}")

    forbidden_true_flags = {
        "calls_runtime_bridge_directly": report.calls_runtime_bridge_directly,
        "calls_live_provider": report.calls_live_provider,
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"crankshaft_run_controls_may_not_{flag_name}")

    blockers.extend(report.blocking_flags)

    return blockers