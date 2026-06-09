from __future__ import annotations

import sys
from dataclasses import asdict, dataclass, field
from typing import Any, Optional
from crankshaft_ui_map_panel import CrankshaftObjectiveAgentMapPanel
from crankshaft_ui_diagnostic_panel import CrankshaftNodeDiagnosticPanel

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)


# ============================================================
# PROJECT CRANKSHAFT V5.41.2
# PYQT6 APPLICATION SHELL
# ============================================================
#
# What this module does:
# - Creates the first PyQt6 Project Crankshaft application window.
# - Establishes the permanent V5.41 three-region layout:
#     top run-control bar
#     left Objective Agent Map panel
#     right Node Diagnostic panel
#     bottom status bar
# - Uses placeholder labels only.
#
# Boundary:
# - UI shell only.
# - No runtime bridge calls.
# - No ObjectiveTree data loading.
# - No ObjectiveAgentRegistry reads.
# - No live provider calls.
# - No parent/root completion logic.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No RuntimeTask creation.
# - No AJ integration.
# - No organic growth.


CRANKSHAFT_UI_VERSION = "v5_41_2_pyqt6_application_shell"
CRANKSHAFT_UI_WINDOW_TITLE = "Project Crankshaft — V5.41 Thin Visibility"


@dataclass(frozen=True)
class CrankshaftUiShellReport:
    version: str
    built: bool

    window_title: str
    top_bar_present: bool
    left_map_panel_present: bool
    right_diagnostic_panel_present: bool
    bottom_status_bar_present: bool

    play_button_present: bool
    pause_button_present: bool
    step_button_present: bool
    refresh_button_present: bool

    placeholder_only: bool = True
    pyqt6_shell_created: bool = True
    runtime_bridge_connected: bool = False
    objective_tree_data_connected: bool = False
    diagnostic_data_connected: bool = False
    run_controls_connected: bool = False

    # Protected boundaries.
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


class CrankshaftTopBar(QFrame):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setObjectName("crankshaft_top_bar")
        self.setFixedHeight(56)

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
        self.play_button.setEnabled(False)

        self.pause_button = QPushButton("Pause")
        self.pause_button.setObjectName("crankshaft_pause_button")
        self.pause_button.setEnabled(False)

        self.step_button = QPushButton("Step")
        self.step_button.setObjectName("crankshaft_step_button")
        self.step_button.setEnabled(False)

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.setObjectName("crankshaft_refresh_button")
        self.refresh_button.setEnabled(False)

        self.clock_label = QLabel("Runtime: 00:00")
        self.clock_label.setObjectName("crankshaft_runtime_clock_label")

        self.agent_count_label = QLabel("Agents: 0")
        self.agent_count_label.setObjectName("crankshaft_agent_count_label")

        layout.addWidget(self.title_label)
        layout.addWidget(self.play_button)
        layout.addWidget(self.pause_button)
        layout.addWidget(self.step_button)
        layout.addWidget(self.refresh_button)
        layout.addWidget(self.clock_label)
        layout.addWidget(self.agent_count_label)

        self.setLayout(layout)


class CrankshaftMapPlaceholderPanel(QFrame):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setObjectName("crankshaft_map_panel")
        self.setMinimumWidth(320)

        layout = QVBoxLayout()
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        self.heading_label = QLabel("Objective Agent Map")
        self.heading_label.setObjectName("crankshaft_map_heading_label")

        self.placeholder_label = QLabel(
            "V5.41.2 placeholder.\n\n"
            "V5.41.3 will populate this panel with real ObjectiveTree nodes, "
            "agent status badges, and current backbone stage labels."
        )
        self.placeholder_label.setObjectName("crankshaft_map_placeholder_label")
        self.placeholder_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.placeholder_label.setWordWrap(True)

        layout.addWidget(self.heading_label)
        layout.addWidget(self.placeholder_label)
        layout.addStretch(1)

        self.setLayout(layout)


class CrankshaftDiagnosticPlaceholderPanel(QFrame):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setObjectName("crankshaft_diagnostic_panel")

        layout = QVBoxLayout()
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        self.heading_label = QLabel("Node Diagnostic")
        self.heading_label.setObjectName("crankshaft_diagnostic_heading_label")

        self.placeholder_label = QLabel(
            "V5.41.2 placeholder.\n\n"
            "V5.41.4 will populate this panel from selected node data, "
            "ObjectiveAgentState, runtime trace records, result refs, "
            "pending prerequisites, blocking flags, and parent consumption refs."
        )
        self.placeholder_label.setObjectName(
            "crankshaft_diagnostic_placeholder_label"
        )
        self.placeholder_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.placeholder_label.setWordWrap(True)

        layout.addWidget(self.heading_label)
        layout.addWidget(self.placeholder_label)
        layout.addStretch(1)

        self.setLayout(layout)


class CrankshaftMainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("crankshaft_main_window")
        self.setWindowTitle(CRANKSHAFT_UI_WINDOW_TITLE)
        self.resize(1200, 760)

        self.top_bar = CrankshaftTopBar()
        self.map_panel = CrankshaftObjectiveAgentMapPanel()
        self.diagnostic_panel = CrankshaftNodeDiagnosticPanel(
            tree=self.map_panel.tree,
            registry=self.map_panel.registry,
        )
        self.map_panel.node_selected.connect(self.handle_map_node_selected)

        self.content_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.content_splitter.setObjectName("crankshaft_content_splitter")
        self.content_splitter.addWidget(self.map_panel)
        self.content_splitter.addWidget(self.diagnostic_panel)
        self.content_splitter.setStretchFactor(0, 1)
        self.content_splitter.setStretchFactor(1, 2)

        central = QWidget()
        central.setObjectName("crankshaft_central_widget")

        central_layout = QVBoxLayout()
        central_layout.setContentsMargins(0, 0, 0, 0)
        central_layout.setSpacing(0)
        central_layout.addWidget(self.top_bar)
        central_layout.addWidget(self.content_splitter)

        central.setLayout(central_layout)
        self.setCentralWidget(central)

        self.status_bar = QStatusBar()
        self.status_bar.setObjectName("crankshaft_bottom_status_bar")
        self.status_bar.showMessage("System: V5.41.2 shell loaded — no runtime connected.")
        self.setStatusBar(self.status_bar)

        self.apply_dark_shell_theme()

    def apply_dark_shell_theme(self) -> None:
        self.setStyleSheet(
            """
            QMainWindow {
                background-color: #202124;
                color: #E8EAED;
            }

            QFrame#crankshaft_top_bar {
                background-color: #2B2D31;
                border-bottom: 1px solid #3A3D42;
            }

            QFrame#crankshaft_map_panel,
            QFrame#crankshaft_diagnostic_panel {
                background-color: #25272B;
                border: 1px solid #3A3D42;
            }

            QScrollArea#crankshaft_diagnostic_scroll_area,
            QWidget#crankshaft_diagnostic_form_widget {
                background-color: #25272B;
                color: #E8EAED;
                border: none;
            }

            QScrollArea#crankshaft_diagnostic_scroll_area QLabel,
            QWidget#crankshaft_diagnostic_form_widget QLabel {
                background-color: #25272B;
                color: #E8EAED;
            }

            QLabel {
                color: #E8EAED;
                font-size: 13px;
            }

            QLabel#crankshaft_title_label,
            QLabel#crankshaft_map_heading_label,
            QLabel#crankshaft_diagnostic_heading_label {
                font-size: 16px;
                font-weight: 700;
            }

            QPushButton {
                background-color: #3A3D42;
                color: #E8EAED;
                border: 1px solid #555A60;
                border-radius: 6px;
                padding: 6px 12px;
            }

            QPushButton:disabled {
                color: #888888;
                background-color: #2F3237;
                border: 1px solid #44484E;
            }

            QSplitter::handle {
                background-color: #3A3D42;
            }

            QStatusBar {
                background-color: #1F2023;
                color: #C9CCD1;
                border-top: 1px solid #3A3D42;
            }
            """
        )

    def handle_map_node_selected(self, node_id: str) -> None:
        self.diagnostic_panel.select_node(node_id)
        self.status_bar.showMessage(f"Selected node: {node_id}")

def build_crankshaft_main_window() -> CrankshaftMainWindow:
    return CrankshaftMainWindow()


def inspect_crankshaft_ui_shell(
    window: CrankshaftMainWindow,
) -> CrankshaftUiShellReport:
    top_bar = window.findChild(QFrame, "crankshaft_top_bar")
    map_panel = window.findChild(QFrame, "crankshaft_map_panel")
    diagnostic_panel = window.findChild(QFrame, "crankshaft_diagnostic_panel")
    status_bar = window.findChild(QStatusBar, "crankshaft_bottom_status_bar")

    play_button = window.findChild(QPushButton, "crankshaft_play_button")
    pause_button = window.findChild(QPushButton, "crankshaft_pause_button")
    step_button = window.findChild(QPushButton, "crankshaft_step_button")
    refresh_button = window.findChild(QPushButton, "crankshaft_refresh_button")

    blocking_flags: list[str] = []

    if top_bar is None:
        blocking_flags.append("missing_top_bar")

    if map_panel is None:
        blocking_flags.append("missing_left_map_panel")

    if diagnostic_panel is None:
        blocking_flags.append("missing_right_diagnostic_panel")

    if status_bar is None:
        blocking_flags.append("missing_bottom_status_bar")

    if play_button is None:
        blocking_flags.append("missing_play_button")

    if pause_button is None:
        blocking_flags.append("missing_pause_button")

    if step_button is None:
        blocking_flags.append("missing_step_button")

    if refresh_button is None:
        blocking_flags.append("missing_refresh_button")

    return CrankshaftUiShellReport(
        version=CRANKSHAFT_UI_VERSION,
        built=not blocking_flags,
        window_title=window.windowTitle(),
        top_bar_present=top_bar is not None,
        left_map_panel_present=map_panel is not None,
        right_diagnostic_panel_present=diagnostic_panel is not None,
        bottom_status_bar_present=status_bar is not None,
        play_button_present=play_button is not None,
        pause_button_present=pause_button is not None,
        step_button_present=step_button is not None,
        refresh_button_present=refresh_button is not None,
        placeholder_only=True,
        pyqt6_shell_created=True,
        runtime_bridge_connected=False,
        objective_tree_data_connected=False,
        diagnostic_data_connected=False,
        run_controls_connected=False,
        calls_live_provider=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        creates_runtime_tasks=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        blocking_flags=blocking_flags,
        metadata={
            "v5_41_slice": "V5.41.2",
            "next_milestone": "V5.41.3 Objective Agent Map Panel",
            "manual_verification_required": True,
        },
    )


def validate_crankshaft_ui_shell_report(
    report: Optional[CrankshaftUiShellReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_crankshaft_ui_shell_report"]

    if report.version != CRANKSHAFT_UI_VERSION:
        blockers.append("invalid_crankshaft_ui_shell_version")

    if not report.built:
        blockers.append("crankshaft_ui_shell_not_built")

    if report.window_title != CRANKSHAFT_UI_WINDOW_TITLE:
        blockers.append("invalid_crankshaft_ui_window_title")

    required_true_flags = {
        "top_bar_present": report.top_bar_present,
        "left_map_panel_present": report.left_map_panel_present,
        "right_diagnostic_panel_present": report.right_diagnostic_panel_present,
        "bottom_status_bar_present": report.bottom_status_bar_present,
        "play_button_present": report.play_button_present,
        "pause_button_present": report.pause_button_present,
        "step_button_present": report.step_button_present,
        "refresh_button_present": report.refresh_button_present,
        "placeholder_only": report.placeholder_only,
        "pyqt6_shell_created": report.pyqt6_shell_created,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"crankshaft_ui_shell_requires_{flag_name}")

    forbidden_true_flags = {
        "runtime_bridge_connected": report.runtime_bridge_connected,
        "objective_tree_data_connected": report.objective_tree_data_connected,
        "diagnostic_data_connected": report.diagnostic_data_connected,
        "run_controls_connected": report.run_controls_connected,
        "calls_live_provider": report.calls_live_provider,
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"crankshaft_ui_shell_may_not_{flag_name}")

    blockers.extend(report.blocking_flags)

    return blockers


def main() -> int:
    app = QApplication(sys.argv)

    window = build_crankshaft_main_window()
    window.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())