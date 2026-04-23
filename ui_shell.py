from __future__ import annotations
import time
import threading

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from tkinter.scrolledtext import ScrolledText
from typing import Optional, Callable

from microcycle import build_demo_microcycle
from system_state import SystemController, build_demo_system_state
from selection import SelectionController
from workspace import build_workspace_view
from triad_workspace import build_triad_workspace_view
from reports import (
    format_recent_events,
    format_workspace_summary,
    format_triad_workspace_summary,
    format_maintenance_session_report,
)
from interventions import InterventionLog


class CrankshaftUIShell:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Project Crankshaft V2 - Dashboard Shell")
        self.root.geometry("1550x950")
        self.root.minsize(1280, 800)

        self.cycle = build_demo_microcycle()
        self.system_state = build_demo_system_state()
        self.controller = SystemController(self.system_state)
        self.selection = SelectionController()
        self.intervention_log = InterventionLog()
        self.maintenance_session_id: Optional[str] = None
        self.runtime_task_active = False

        self.runtime_stage_delay_seconds = 0.20

        self.run_button: Optional[ttk.Button] = None
        self.request_maintenance_button: Optional[ttk.Button] = None
        self.resume_button: Optional[ttk.Button] = None
        self.step_button: Optional[ttk.Button] = None
        self.refresh_button: Optional[ttk.Button] = None

        self.selection_mode = "node"
        self.drawer_lines: list[str] = []

        self.selection.select_node("node_a")
        self.controller.sync_from_microcycle(self.cycle)

        self.status_var = tk.StringVar(value="Ready.")
        self.selected_target_var = tk.StringVar(value="Target: Agent A")
        self.runtime_var = tk.StringVar(value="")
        self.stage_var = tk.StringVar(value="")
        self.cycle_var = tk.StringVar(value="")
        self.drawer_target_var = tk.StringVar(value="Target: Agent A")

        self.map_canvas: Optional[tk.Canvas] = None
        self.inspector_text: Optional[ScrolledText] = None
        self.drawer_text: Optional[ScrolledText] = None
        self.command_entry: Optional[ttk.Entry] = None

        self.node_canvas_refs: dict[str, tuple[int, int]] = {}
        self.triad_canvas_items: list[int] = []

        self._configure_styles()
        self._build_ui()
        self.refresh_views("UI shell initialized.")

    # ============================================================
    # UI BUILD
    # ============================================================

    def _configure_styles(self) -> None:
        self.root.configure(bg="#11161d")

        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        bg_main = "#11161d"
        bg_panel = "#1a212b"
        bg_panel_alt = "#202938"
        fg_main = "#e6edf3"
        fg_muted = "#aeb8c2"
        border = "#2a3441"
        button_bg = "#263242"
        button_active = "#314257"
        entry_bg = "#0f141a"

        style.configure(
            ".",
            background=bg_main,
            foreground=fg_main,
            fieldbackground=entry_bg,
        )

        style.configure(
            "TFrame",
            background=bg_main,
        )

        style.configure(
            "TLabel",
            background=bg_main,
            foreground=fg_main,
        )

        style.configure(
            "TLabelframe",
            background=bg_panel,
            bordercolor=border,
            relief="solid",
        )
        style.configure(
            "TLabelframe.Label",
            background=bg_panel,
            foreground=fg_main,
        )

        style.configure(
            "TButton",
            background=button_bg,
            foreground=fg_main,
            bordercolor=border,
            focusthickness=1,
            focuscolor=border,
            padding=6,
        )
        style.map(
            "TButton",
            background=[
                ("active", button_active),
                ("pressed", "#3b4d66"),
            ],
            foreground=[
                ("disabled", "#7f8a96"),
                ("active", fg_main),
            ],
        )

        style.configure(
            "Dark.TFrame",
            background=bg_panel,
        )

        style.configure(
            "Dark.TLabel",
            background=bg_panel,
            foreground=fg_main,
        )

        style.configure(
            "Dark.TLabelframe",
            background=bg_panel,
            bordercolor=border,
            relief="solid",
        )
        style.configure(
            "Dark.TLabelframe.Label",
            background=bg_panel,
            foreground=fg_main,
        )

        style.configure(
            "DarkAlt.TLabelframe",
            background=bg_panel_alt,
            bordercolor=border,
            relief="solid",
        )
        style.configure(
            "DarkAlt.TLabelframe.Label",
            background=bg_panel_alt,
            foreground=fg_main,
        )

        style.configure(
            "Dark.TButton",
            background=button_bg,
            foreground=fg_main,
            bordercolor=border,
            padding=6,
        )
        style.map(
            "Dark.TButton",
            background=[
                ("active", button_active),
                ("pressed", "#3b4d66"),
            ],
            foreground=[
                ("disabled", "#7f8a96"),
                ("active", fg_main),
            ],
        )

        style.configure(
            "Dark.TEntry",
            fieldbackground=entry_bg,
            foreground=fg_main,
            insertcolor=fg_main,
            bordercolor=border,
        )

        self.colors = {
            "bg_main": bg_main,
            "bg_panel": bg_panel,
            "bg_panel_alt": bg_panel_alt,
            "fg_main": fg_main,
            "fg_muted": fg_muted,
            "border": border,
            "button_bg": button_bg,
            "button_active": button_active,
            "entry_bg": entry_bg,
        }

    def _build_ui(self) -> None:
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(2, weight=1)
        self.root.rowconfigure(3, weight=0)

        self._build_menu_strip()
        self._build_runtime_strip()
        self._build_main_body()
        self._build_bottom_drawer()

    def _build_menu_strip(self) -> None:
        menu_strip = ttk.Frame(self.root, padding=(10, 6), style="Dark.TFrame")
        menu_strip.grid(row=0, column=0, sticky="ew")
        for col in range(7):
            menu_strip.columnconfigure(col, weight=0)
        menu_strip.columnconfigure(7, weight=1)

        labels = ["File", "Edit", "View", "Runtime", "System", "Tools"]
        for idx, label in enumerate(labels):
            ttk.Label(menu_strip, text=label, style="Dark.TLabel").grid(row=0, column=idx, padx=(0, 18), sticky="w")

        ttk.Label(
            menu_strip,
            text="Project Crankshaft V2 — Dashboard Shell",
            style="Dark.TLabel",
        ).grid(row=0, column=7, sticky="e")

    def _build_runtime_strip(self) -> None:
        runtime_strip = ttk.LabelFrame(self.root, text="Runtime Belt", padding=8, style="Dark.TLabelframe")
        runtime_strip.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 8))

        runtime_strip.columnconfigure(0, weight=0)
        runtime_strip.columnconfigure(1, weight=0)
        runtime_strip.columnconfigure(2, weight=0)
        runtime_strip.columnconfigure(3, weight=0)
        runtime_strip.columnconfigure(4, weight=0)
        runtime_strip.columnconfigure(5, weight=1)

        button_frame = ttk.Frame(runtime_strip, style="Dark.TFrame")
        button_frame.grid(row=0, column=0, columnspan=5, sticky="w")

        self.run_button = ttk.Button(button_frame, text="Run", command=self.run_full_cycle, style="Dark.TButton")
        self.run_button.grid(row=0, column=0, padx=4, pady=2)

        self.request_maintenance_button = ttk.Button(
            button_frame,
            text="Request Maintenance",
            command=self.request_maintenance,
            style="Dark.TButton",
        )
        self.request_maintenance_button.grid(row=0, column=1, padx=4, pady=2)

        self.resume_button = ttk.Button(button_frame, text="Resume", command=self.resume_system, style="Dark.TButton")
        self.resume_button.grid(row=0, column=2, padx=4, pady=2)

        self.step_button = ttk.Button(button_frame, text="Step", command=self.step_once, style="Dark.TButton")
        self.step_button.grid(row=0, column=3, padx=4, pady=2)

        self.refresh_button = ttk.Button(
            button_frame,
            text="Refresh",
            command=lambda: self.refresh_views("Manual refresh."),
            style="Dark.TButton",
        )
        self.refresh_button.grid(row=0, column=4, padx=4, pady=2)

        info_frame = ttk.Frame(runtime_strip, style="Dark.TFrame")
        info_frame.grid(row=0, column=5, sticky="e")

        ttk.Label(info_frame, textvariable=self.runtime_var, style="Dark.TLabel").grid(row=0, column=0, padx=(12, 16), sticky="e")
        ttk.Label(info_frame, textvariable=self.stage_var, style="Dark.TLabel").grid(row=0, column=1, padx=(0, 16), sticky="e")
        ttk.Label(info_frame, textvariable=self.cycle_var, style="Dark.TLabel").grid(row=0, column=2, padx=(0, 16), sticky="e")
        ttk.Label(info_frame, textvariable=self.selected_target_var, style="Dark.TLabel").grid(row=0, column=3, sticky="e")

    def _build_main_body(self) -> None:
        main_frame = ttk.Frame(self.root, padding=(10, 0, 10, 8), style="Dark.TFrame")
        main_frame.grid(row=2, column=0, sticky="nsew")
        main_frame.columnconfigure(0, weight=0, minsize=210)
        main_frame.columnconfigure(1, weight=4, minsize=720)
        main_frame.columnconfigure(2, weight=2, minsize=420)
        main_frame.rowconfigure(0, weight=1)

        self._build_left_rail(main_frame)
        self._build_center_map(main_frame)
        self._build_right_inspector(main_frame)

    def _build_left_rail(self, parent: ttk.Frame) -> None:
        left_frame = ttk.LabelFrame(parent, text="Tools & Actions", padding=8, style="Dark.TLabelframe")
        left_frame.grid(row=0, column=0, sticky="ns", padx=(0, 8))
        left_frame.configure(width=250)
        left_frame.columnconfigure(0, weight=1)

        select_frame = ttk.LabelFrame(left_frame, text="Selection", padding=6, style="DarkAlt.TLabelframe")
        select_frame.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        select_frame.columnconfigure(0, weight=1)

        ttk.Button(select_frame, text="Agent A", command=lambda: self.select_node("node_a"), style="Dark.TButton").grid(row=0, column=0, sticky="ew", pady=2)
        ttk.Button(select_frame, text="Agent B", command=lambda: self.select_node("node_b"), style="Dark.TButton").grid(row=1, column=0, sticky="ew", pady=2)
        ttk.Button(select_frame, text="Agent C", command=lambda: self.select_node("node_c"), style="Dark.TButton").grid(row=2, column=0, sticky="ew", pady=2)
        ttk.Button(select_frame, text="Triad View", command=self.select_triad, style="Dark.TButton").grid(row=3, column=0, sticky="ew", pady=2)

        action_frame = ttk.LabelFrame(left_frame, text="Maintenance Actions", padding=6, style="DarkAlt.TLabelframe")
        action_frame.grid(row=1, column=0, sticky="ew", pady=(0, 0))
        action_frame.columnconfigure(0, weight=1)

        ttk.Button(action_frame, text="Inspect Node", command=self.inspect_selected_node, style="Dark.TButton").grid(row=0, column=0, sticky="ew", pady=2)
        ttk.Button(action_frame, text="Inspect Triad", command=self.inspect_triad, style="Dark.TButton").grid(row=1, column=0, sticky="ew", pady=2)
        ttk.Button(action_frame, text="Run Agent", command=self.run_selected_agent, style="Dark.TButton").grid(row=2, column=0, sticky="ew", pady=2)
        ttk.Button(action_frame, text="Add Note", command=self.add_note_to_selected_node, style="Dark.TButton").grid(row=3, column=0, sticky="ew", pady=2)


    def _build_center_map(self, parent: ttk.Frame) -> None:
        center_frame = ttk.LabelFrame(parent, text="Triad Map", padding=8, style="Dark.TLabelframe")
        center_frame.grid(row=0, column=1, sticky="nsew", padx=8)
        center_frame.columnconfigure(0, weight=1)
        center_frame.rowconfigure(0, weight=1)

        self.map_canvas = tk.Canvas(
            center_frame,
            bg="#0b1220",
            highlightthickness=0,
            bd=0,
        )
        self.map_canvas.grid(row=0, column=0, sticky="nsew")
        self.map_canvas.bind("<Configure>", self._on_canvas_resize)

    def _build_right_inspector(self, parent: ttk.Frame) -> None:
        right_frame = ttk.LabelFrame(parent, text="Inspector Panel", padding=8, style="Dark.TLabelframe")
        right_frame.grid(row=0, column=2, sticky="nsew", padx=(8, 0))
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(0, weight=1)

        self.inspector_text = self._make_text_widget(right_frame)

    def _build_bottom_drawer(self) -> None:
        drawer_frame = ttk.LabelFrame(self.root, text="Command / Report Drawer", padding=8, style="Dark.TLabelframe")
        drawer_frame.grid(row=3, column=0, sticky="ew", padx=10, pady=(0, 10))
        drawer_frame.columnconfigure(0, weight=0, minsize=150)
        drawer_frame.columnconfigure(1, weight=1)
        drawer_frame.columnconfigure(2, weight=0)
        drawer_frame.columnconfigure(3, weight=0)
        drawer_frame.rowconfigure(0, weight=1)

        self.drawer_text = ScrolledText(
            drawer_frame,
            wrap=tk.WORD,
            height=12,
            font=("Consolas", 11),
            bg="#0f141a",
            fg="#e6edf3",
            insertbackground="#e6edf3",
            relief="flat",
            bd=0,
        )
        self.drawer_text.grid(row=0, column=0, columnspan=4, sticky="ew")
        self.drawer_text.config(state="disabled")

        ttk.Label(drawer_frame, textvariable=self.drawer_target_var, style="Dark.TLabel").grid(row=1, column=0, sticky="w", pady=(10, 0))

        self.command_entry = tk.Entry(
            drawer_frame,
            font=("Segoe UI", 11),
            bg="#0f141a",
            fg="#e6edf3",
            insertbackground="#e6edf3",
            relief="flat",
            bd=6,
        )
        self.command_entry.grid(row=1, column=1, sticky="ew", padx=10, pady=(10, 0), ipady=6)
        self.command_entry.bind("<Return>", lambda event: self.send_drawer_message())

        ttk.Button(drawer_frame, text="Send", command=self.send_drawer_message, style="Dark.TButton").grid(row=1, column=2, padx=(0, 8), pady=(10, 0), ipadx=10, ipady=4)
        ttk.Button(drawer_frame, text="Clear Drawer", command=self.clear_drawer, style="Dark.TButton").grid(row=1, column=3, pady=(10, 0), ipadx=10, ipady=4)

        status_frame = ttk.Frame(drawer_frame, style="Dark.TFrame")
        status_frame.grid(row=2, column=0, columnspan=4, sticky="ew", pady=(8, 0))
        ttk.Label(status_frame, textvariable=self.status_var, style="Dark.TLabel").pack(side="left")

    # ============================================================
    # GENERIC HELPERS
    # ============================================================

    def _make_text_widget(self, parent: ttk.Frame) -> ScrolledText:
        text = ScrolledText(
            parent,
            wrap=tk.WORD,
            font=("Consolas", 10),
            bg="#0f141a",
            fg="#e6edf3",
            insertbackground="#e6edf3",
            relief="flat",
            bd=0,
        )
        text.grid(row=0, column=0, sticky="nsew")
        text.config(state="disabled")
        return text

    def _set_text(self, widget: ScrolledText, content: str) -> None:
        widget.config(state="normal")
        widget.delete("1.0", tk.END)
        widget.insert(tk.END, content)
        widget.config(state="disabled")

    def _append_drawer_line(self, line: str) -> None:
        self.drawer_lines.append(line)
        if len(self.drawer_lines) > 200:
            self.drawer_lines = self.drawer_lines[-200:]

    def _queue_status_refresh(self, status_message: str) -> None:
        self.root.after(0, lambda: self.refresh_views(status_message))

    def _queue_drawer_progress(self, line: str, status_message: str) -> None:
        def apply_update() -> None:
            self._append_drawer_line(line)
            self.refresh_views(status_message)
        self.root.after(0, apply_update)

    def _run_progressive_cycle(
        self,
        *,
        drawer_prefix: str,
        status_prefix: str,
    ) -> None:
        starting_cycle_id = self.cycle.cycle_state.cycle_id

        while True:
            if self.cycle.cycle_state.stage.value == "PAUSED":
                break

            current_stage = self.cycle.cycle_state.stage.value
            self._queue_status_refresh(f"{status_prefix} {current_stage}...")

            message = self.cycle.step()

            current_target = self._current_selected_label()
            current_stage_after_step = self.cycle.cycle_state.stage.value
            progress_line = f"{drawer_prefix} {message}"
            progress_status = f"{status_prefix} {current_stage_after_step}... Target: {current_target}"

            self._queue_drawer_progress(progress_line, progress_status)
            time.sleep(self.runtime_stage_delay_seconds)

            if self.cycle.cycle_state.stage.value == "PAUSED":
                break

            if self.cycle.cycle_state.cycle_id != starting_cycle_id:
                break

    def _current_selected_node_id(self) -> str:
        return self.selection.get_selected_node_id(self.cycle)

    def _current_selected_label(self) -> str:
        if self.selection_mode == "triad":
            return self.cycle.triad.label

        node_id = self._current_selected_node_id()
        node = next((n for n in self.cycle.nodes if n.node_id == node_id), None)
        if node is None:
            return node_id
        return node.label

    def _health_color(self, health: Optional[str]) -> str:
        color_map = {
            "GREEN": "#2ecc71",
            "YELLOW": "#f1c40f",
            "PINK": "#ff6fae",
            "RED": "#e74c3c",
            "PAUSED": "#95a5a6",
            "BLOCKED": "#9b59b6",
            "HANDOFF_READY": "#1abc9c",
        }
        return color_map.get(health or "", "#7f8c8d")
    
    def _format_node_inspector(self, node_workspace) -> str:
        lines = [
            "SELECTED TARGET",
            "---------------",
            f"Type: Node",
            f"Node ID: {node_workspace.selected_node_id}",
            f"Label: {node_workspace.selected_node_label}",
            f"Role: {node_workspace.role_type}",
            "",
            "CURRENT STATE",
            "-------------",
            f"Status: {node_workspace.current_status}",
            f"Health: {node_workspace.current_health}",
            f"Stage: {node_workspace.current_stage}",
            f"Objective: {node_workspace.objective_ref}",
            f"Parent Ref: {node_workspace.parent_ref}",
            f"Siblings: {', '.join(node_workspace.sibling_refs) if node_workspace.sibling_refs else 'none'}",
            f"Warnings: {', '.join(node_workspace.warning_flags) if node_workspace.warning_flags else 'none'}",
            "",
            "PACKETS / ARTIFACTS",
            "-------------------",
            f"Last Packet Ref: {node_workspace.last_packet_ref}",
            f"Artifact Ref: {node_workspace.artifact_ref}",
            f"Recent Packets: {', '.join(node_workspace.recent_packets) if node_workspace.recent_packets else 'none'}",
            "",
            "RECENT EVENTS",
            "-------------",
        ]

        if node_workspace.recent_events:
            lines.extend([f"- {event}" for event in node_workspace.recent_events])
        else:
            lines.append("none")

        lines.extend(
            [
                "",
                "MAINTENANCE",
                "-----------",
                f"Session ID: {node_workspace.maintenance_session_id}",
                f"Session Status: {node_workspace.maintenance_session_status}",
                f"Node Intervention Count: {node_workspace.node_intervention_count}",
                f"Last Intervention Action: {node_workspace.last_node_intervention_action}",
                "Recent Interventions:",
            ]
        )

        if node_workspace.recent_interventions:
            lines.extend([f"- {item}" for item in node_workspace.recent_interventions])
        else:
            lines.append("none")

        lines.extend(
            [
                "",
                "AVAILABLE ACTIONS",
                "-----------------",
            ]
        )

        if node_workspace.available_actions:
            lines.extend([f"- {action}" for action in node_workspace.available_actions])
        else:
            lines.append("none")

        lines.extend(
            [
                "",
                "SUMMARY",
                "-------",
                node_workspace.summary,
            ]
        )

        return "\n".join(lines)

    def _format_triad_inspector(self, triad_workspace) -> str:
        lines = [
            "SELECTED TARGET",
            "---------------",
            "Type: Triad",
            f"Triad ID: {triad_workspace.triad_id}",
            f"Label: {triad_workspace.triad_label}",
            "",
            "CURRENT STATE",
            "-------------",
            f"Status: {triad_workspace.current_status}",
            f"Health: {triad_workspace.current_health}",
            f"Active Cycle ID: {triad_workspace.current_cycle_id}",
            f"Last Completed Cycle ID: {triad_workspace.last_completed_cycle_id}",
            f"Current Turn: {triad_workspace.current_turn}",
            f"Objective Ref: {triad_workspace.objective_ref}",
            f"Node Refs: {', '.join(triad_workspace.node_refs) if triad_workspace.node_refs else 'none'}",
            f"Warnings: {', '.join(triad_workspace.warning_flags) if triad_workspace.warning_flags else 'none'}",
            "",
            "VALIDATION / TRIAD STATE",
            "------------------------",
            f"Last Validation Ref: {triad_workspace.last_validation_ref}",
            f"Latest Validation Health: {triad_workspace.latest_validation_health}",
            f"Latest Recommended Action: {triad_workspace.latest_recommended_action}",
            f"Recent Validation IDs: {', '.join(triad_workspace.recent_validation_ids) if triad_workspace.recent_validation_ids else 'none'}",
            "",
            "RECENT EVENTS",
            "-------------",
        ]

        if triad_workspace.recent_events:
            lines.extend([f"- {event}" for event in triad_workspace.recent_events])
        else:
            lines.append("none")

        lines.extend(
            [
                "",
                "MAINTENANCE",
                "-----------",
                f"Session ID: {triad_workspace.maintenance_session_id}",
                f"Session Status: {triad_workspace.maintenance_session_status}",
                f"Maintenance Intervention Count: {triad_workspace.maintenance_intervention_count}",
                f"Last Intervention Action: {triad_workspace.last_intervention_action}",
                f"Triad Intervention Count: {triad_workspace.triad_intervention_count}",
                f"Node Intervention Count: {triad_workspace.node_intervention_count}",
                f"Intervened Nodes: {', '.join(triad_workspace.intervened_nodes) if triad_workspace.intervened_nodes else 'none'}",
                "Recent Interventions:",
            ]
        )

        if triad_workspace.recent_interventions:
            lines.extend([f"- {item}" for item in triad_workspace.recent_interventions])
        else:
            lines.append("none")

        lines.extend(
            [
                "",
                "AVAILABLE ACTIONS",
                "-----------------",
            ]
        )

        if triad_workspace.available_actions:
            lines.extend([f"- {action}" for action in triad_workspace.available_actions])
        else:
            lines.append("none")

        lines.extend(
            [
                "",
                "SUMMARY",
                "-------",
                triad_workspace.summary,
            ]
        )

        return "\n".join(lines)

    # ============================================================
    # REFRESH
    # ============================================================

    def refresh_views(self, status_message: str) -> None:
        self.controller.sync_from_microcycle(self.cycle)

        selected_node_id = self._current_selected_node_id()
        triad_workspace = build_triad_workspace_view(self.cycle, self.intervention_log)
        node_workspace = build_workspace_view(
            self.cycle,
            selected_node_id,
            self.intervention_log,
        )

        self._refresh_runtime_labels()
        self._refresh_inspector(triad_workspace, node_workspace)
        self._refresh_drawer()
        self._draw_triad_map()

        self.status_var.set(status_message)

    def _refresh_runtime_labels(self) -> None:
        self.runtime_var.set(f"Status: {self.cycle.cycle_state.status}")
        self.stage_var.set(f"Stage: {self.cycle.cycle_state.stage.value}")
        self.cycle_var.set(f"Cycle: {self.cycle.cycle_state.cycle_id}")

        selected_label = self._current_selected_label()
        if self.selection_mode == "triad":
            target_text = f"Target: {selected_label} (Triad)"
        else:
            target_text = f"Target: {selected_label}"
        self.selected_target_var.set(target_text)
        self.drawer_target_var.set(target_text)

    def _refresh_inspector(self, triad_workspace, node_workspace) -> None:
        if self.inspector_text is None:
            return

        if self.selection_mode == "triad":
            content = self._format_triad_inspector(triad_workspace)
        else:
            content = self._format_node_inspector(node_workspace)

        self._set_text(self.inspector_text, content)
        if self.inspector_text is None:
            return

        recent_events = format_recent_events(self.cycle.event_log, limit=10)
        maintenance_report = format_maintenance_session_report(
            self.intervention_log,
            self.maintenance_session_id,
        )

        if self.selection_mode == "triad":
            content = (
                "=== TRIAD INSPECTOR ===\n\n"
                + format_triad_workspace_summary(triad_workspace)
                + "\n\n=== RECENT EVENTS ===\n"
                + recent_events
                + "\n\n=== MAINTENANCE SESSION ===\n"
                + maintenance_report
            )
        else:
            content = (
                "=== NODE INSPECTOR ===\n\n"
                + format_workspace_summary(node_workspace)
                + "\n\n=== RECENT EVENTS ===\n"
                + recent_events
                + "\n\n=== MAINTENANCE SESSION ===\n"
                + maintenance_report
            )

        self._set_text(self.inspector_text, content)

    def _refresh_drawer(self) -> None:
        if self.drawer_text is None:
            return

        if not self.drawer_lines:
            recent_events = self.cycle.event_log.get_recent_events(limit=6)
            if recent_events:
                self.drawer_lines = [
                    f"[event] {event.event_type} | {event.message}"
                    for event in recent_events
                ]
            else:
                self.drawer_lines = [
                    "[system] Drawer ready.",
                    "[system] Click node = inspect node | Inspect Triad = triad view.",
                    "[system] Maintenance actions require an active maintenance session.",
                ]

        self._set_text(self.drawer_text, "\n".join(self.drawer_lines))

    def _set_runtime_buttons_enabled(self, enabled: bool) -> None:
        state = "normal" if enabled else "disabled"
        for button in [
            self.run_button,
            self.request_maintenance_button,
            self.resume_button,
            self.step_button,
            self.refresh_button,
        ]:
            if button is not None:
                button.config(state=state)

    def _start_runtime_task(self, busy_message: str, worker: Callable[[], dict]) -> None:
        if self.runtime_task_active:
            messagebox.showinfo(
                "Runtime Busy",
                "A runtime task is already in progress. Please wait for it to finish.",
            )
            return

        self.runtime_task_active = True
        self._set_runtime_buttons_enabled(False)
        self.status_var.set(busy_message)
        self.root.config(cursor="watch")
        self.refresh_views(busy_message)

        def background_worker() -> None:
            try:
                result = worker()
                self.root.after(0, lambda: self._finish_runtime_task(result=result, error=None))
            except Exception as exc:
                self.root.after(0, lambda: self._finish_runtime_task(result=None, error=exc))

        threading.Thread(target=background_worker, daemon=True).start()

    def _finish_runtime_task(self, result: Optional[dict], error: Optional[Exception]) -> None:
        self.runtime_task_active = False
        self._set_runtime_buttons_enabled(True)
        self.root.config(cursor="")

        if error is not None:
            self._append_drawer_line(f"[error] {error}")
            self.refresh_views("Runtime task failed.")
            messagebox.showerror("Runtime Error", str(error))
            return

        if result is None:
            self.refresh_views("Runtime task finished with no result.")
            return

        drawer_prefix = result.get("drawer_prefix")
        lines = result.get("lines", [])
        status_message = result.get("status_message", "Runtime task complete.")
        start_session = result.get("start_maintenance_session", False)

        if drawer_prefix and lines:
            for line in lines:
                self._append_drawer_line(f"{drawer_prefix} {line}")

        extra_lines = result.get("extra_lines", [])
        for line in extra_lines:
            self._append_drawer_line(line)

        if start_session:
            self.maintenance_session_id = self.intervention_log.begin_session(
                cycle_id=self.cycle.cycle_state.cycle_id,
                triad_ref=self.cycle.triad.triad_id,
                reason="manual_request",
            )

        if result.get("end_maintenance_session", False):
            self.intervention_log.end_session()

        self.refresh_views(status_message)

    # ============================================================
    # CANVAS / MAP
    # ============================================================

    def _on_canvas_resize(self, event=None) -> None:
        self._draw_triad_map()

    def _draw_triad_map(self) -> None:
        if self.map_canvas is None:
            return

        canvas = self.map_canvas
        canvas.delete("all")
        self.node_canvas_refs.clear()
        self.triad_canvas_items.clear()

        width = max(canvas.winfo_width(), 600)
        height = max(canvas.winfo_height(), 400)

        cx = width // 2
        cy = height // 2

        points = {
            "node_a": (cx, max(90, cy - 140)),
            "node_b": (max(120, cx - 160), min(height - 110, cy + 120)),
            "node_c": (min(width - 120, cx + 160), min(height - 110, cy + 120)),
        }

        self._draw_background_status(width, height)
        self._draw_triad_connections(points)
        self._draw_nodes(points)

        triad_label = self.cycle.triad.label
        status_text = f"Triad: {triad_label} | Status: {self.cycle.triad.status} | Health: {self.cycle.triad.latest_health or 'UNKNOWN'}"
        canvas.create_text(
            cx,
            22,
            text=status_text,
            fill="white",
            font=("Segoe UI", 12, "bold"),
        )

        canvas.create_text(
            cx,
            height - 18,
            text="Click node = inspect node | Inspect Triad = triad view",
            fill="#c7d0d9",
            font=("Segoe UI", 9),
        )

    def _draw_background_status(self, width: int, height: int) -> None:
        if self.map_canvas is None:
            return

        banner_text = None
        banner_fill = "#34495e"

        if self.cycle.cycle_state.stage.value == "PAUSED":
            banner_text = "MAINTENANCE ACTIVE / PAUSED"
            banner_fill = "#7f8c8d"
        elif self.cycle.maintenance.state.requested:
            banner_text = "MAINTENANCE REQUESTED"
            banner_fill = "#b9770e"

        if banner_text:
            self.map_canvas.create_rectangle(14, 14, width - 14, 48, fill=banner_fill, outline="")
            self.map_canvas.create_text(
                width // 2,
                31,
                text=banner_text,
                fill="white",
                font=("Segoe UI", 11, "bold"),
            )

    def _draw_triad_connections(self, points: dict[str, tuple[int, int]]) -> None:
        if self.map_canvas is None:
            return

        a = points["node_a"]
        b = points["node_b"]
        c = points["node_c"]

        self.map_canvas.create_line(a[0], a[1], b[0], b[1], fill="#607086", width=3)
        self.map_canvas.create_line(b[0], b[1], c[0], c[1], fill="#607086", width=3)
        self.map_canvas.create_line(c[0], c[1], a[0], a[1], fill="#607086", width=3)

    def _draw_nodes(self, points: dict[str, tuple[int, int]]) -> None:
        if self.map_canvas is None:
            return

        active_node = self.cycle.get_active_node()
        active_node_id = active_node.node_id if active_node is not None else None
        selected_node_id = self._current_selected_node_id() if self.selection_mode == "node" else None

        for node in self.cycle.nodes:
            x, y = points[node.node_id]
            radius = 38

            fill = self._health_color(node.latest_health)
            outline = "white"
            outline_width = 2

            if node.node_id == active_node_id:
                outline = "#5dade2"
                outline_width = 5

            if node.node_id == selected_node_id:
                outline = "#f8f9f9"
                outline_width = 6

            oval_id = self.map_canvas.create_oval(
                x - radius,
                y - radius,
                x + radius,
                y + radius,
                fill=fill,
                outline=outline,
                width=outline_width,
            )

            short_label = node.label.replace("Agent ", "")
            text_id = self.map_canvas.create_text(
                x,
                y,
                text=short_label,
                fill="black",
                font=("Segoe UI", 11, "bold"),
            )

            health_text = node.latest_health or "UNKNOWN"
            status_text = node.status[:12] if node.status else "idle"
            subtext = f"{health_text} / {status_text}"

            self.map_canvas.create_text(
                x,
                y + 56,
                text=subtext,
                fill="#eaecee",
                font=("Segoe UI", 9),
            )

            self.node_canvas_refs[node.node_id] = (oval_id, text_id)
            self.map_canvas.tag_bind(oval_id, "<Button-1>", lambda event, nid=node.node_id: self.select_node(nid))
            self.map_canvas.tag_bind(text_id, "<Button-1>", lambda event, nid=node.node_id: self.select_node(nid))

    # ============================================================
    # SELECTION
    # ============================================================

    def select_node(self, node_id: str) -> None:
        self.selection.select_node(node_id)
        self.selection_mode = "node"
        self.refresh_views(f"Selected {node_id}.")

    def select_triad(self) -> None:
        self.selection.select_triad(self.cycle.triad.triad_id)
        self.selection_mode = "triad"
        self.refresh_views(f"Selected triad {self.cycle.triad.triad_id}.")

    # ============================================================
    # RUNTIME ACTIONS
    # ============================================================

    def run_full_cycle(self) -> None:
        if self.cycle.cycle_state.stage.value == "PAUSED":
            messagebox.showinfo(
                "System Paused",
                "The system is paused. Use Resume instead.",
            )
            return

        def worker() -> dict:
            self._run_progressive_cycle(
                drawer_prefix="[run]",
                status_prefix="Running",
            )

            return {
                "status_message": "Ran until pause or cycle completion.",
            }  

        self._start_runtime_task("Running cycle...", worker)

    def step_once(self) -> None:
        if self.cycle.cycle_state.stage.value == "PAUSED":
            messagebox.showinfo(
                "System Paused",
                "The system is paused. Resume or inspect maintenance state.",
            )
            return

        def worker() -> dict:
            current_stage = self.cycle.cycle_state.stage.value
            self._queue_status_refresh(f"Stepping {current_stage}...")

            message = self.cycle.step()
            self._queue_drawer_progress(f"[step] {message}", "Executed one step.")

            return {
                "status_message": "Executed one step.",
            }

        self._start_runtime_task("Executing one step...", worker)

    def request_maintenance(self) -> None:
        if self.cycle.cycle_state.stage.value == "PAUSED":
            messagebox.showinfo(
                "Already Paused",
                "Maintenance is already active.",
            )
            return

        def worker() -> dict:
            self.cycle.request_maintenance_mode()

            self._run_progressive_cycle(
                drawer_prefix="[maintenance-request]",
                status_prefix="Requesting maintenance",
            )

            paused = self.cycle.cycle_state.stage.value == "PAUSED"

            extra_lines = []
            if paused:
                extra_lines.append("[system] Maintenance requested and session started.")

            return {
                "status_message": (
                    "Maintenance requested and session started."
                    if paused
                    else "Maintenance requested."
                ),
                "start_maintenance_session": paused,
                "extra_lines": extra_lines,
            }

        self._start_runtime_task("Requesting maintenance...", worker)

    def resume_system(self) -> None:
        if self.cycle.cycle_state.stage.value != "PAUSED":
            messagebox.showinfo(
                "System Not Paused",
                "The system is not paused.",
            )
            return

        def worker() -> dict:
            if self.intervention_log.active_session_id is not None:
                self.intervention_log.add_record(
                    maintenance_session_id=self.intervention_log.active_session_id,
                    cycle_id=self.cycle.cycle_state.cycle_id,
                    triad_ref=self.cycle.triad.triad_id,
                    target_ref=self.cycle.triad.triad_id,
                    target_type="triad",
                    action_type="resume_system",
                    human_note="Resuming system after maintenance review.",
                )

            resume_message = self.cycle.resume()
            self._queue_drawer_progress(f"[resume] {resume_message}", resume_message)

            self._run_progressive_cycle(
                drawer_prefix="[run]",
                status_prefix="Running",
            )

            return {
                "status_message": resume_message,
                "end_maintenance_session": True,
            }

        self._start_runtime_task("Resuming runtime...", worker)

    # ============================================================
    # MAINTENANCE ACTIONS
    # ============================================================

    def inspect_triad(self) -> None:
        if self.intervention_log.active_session_id is None:
            messagebox.showinfo(
                "No Active Maintenance Session",
                "Request maintenance first.",
            )
            return

        self.intervention_log.add_record(
            maintenance_session_id=self.intervention_log.active_session_id,
            cycle_id=self.cycle.cycle_state.cycle_id,
            triad_ref=self.cycle.triad.triad_id,
            target_ref=self.cycle.triad.triad_id,
            target_type="triad",
            action_type="inspect_triad",
            human_note="Reviewed triad state during maintenance.",
        )

        self._append_drawer_line("[maintenance] Triad inspection recorded.")
        self.selection_mode = "triad"
        self.refresh_views("Recorded triad inspection.")

    def inspect_selected_node(self) -> None:
        if self.intervention_log.active_session_id is None:
            messagebox.showinfo(
                "No Active Maintenance Session",
                "Request maintenance first.",
            )
            return

        node_id = self._current_selected_node_id()

        self.intervention_log.add_record(
            maintenance_session_id=self.intervention_log.active_session_id,
            cycle_id=self.cycle.cycle_state.cycle_id,
            triad_ref=self.cycle.triad.triad_id,
            target_ref=node_id,
            target_type="node",
            action_type="inspect_node",
            human_note=f"Inspected {node_id} during maintenance.",
        )

        self._append_drawer_line(f"[maintenance] Node inspection recorded for {node_id}.")
        self.refresh_views(f"Recorded node inspection for {node_id}.")

    def run_selected_agent(self) -> None:
        if self.intervention_log.active_session_id is None:
            messagebox.showinfo(
                "No Active Maintenance Session",
                "Request maintenance first.",
            )
            return

        node_id = self._current_selected_node_id()

        self.intervention_log.add_record(
            maintenance_session_id=self.intervention_log.active_session_id,
            cycle_id=self.cycle.cycle_state.cycle_id,
            triad_ref=self.cycle.triad.triad_id,
            target_ref=node_id,
            target_type="node",
            action_type="run_this_agent",
            human_note=f"Simulated direct maintenance interaction with {node_id}.",
        )

        self._append_drawer_line(f"[maintenance] Simulated direct run for {node_id}.")
        self.refresh_views(f"Recorded simulated run for {node_id}.")

    def add_note_to_selected_node(self) -> None:
        if self.intervention_log.active_session_id is None:
            messagebox.showinfo(
                "No Active Maintenance Session",
                "Request maintenance first.",
            )
            return

        target_label = self._current_selected_label()
        target_ref = self.cycle.triad.triad_id if self.selection_mode == "triad" else self._current_selected_node_id()
        target_type = "triad" if self.selection_mode == "triad" else "node"

        note = simpledialog.askstring(
            "Maintenance Note",
            f"Enter a note for {target_label}:",
            parent=self.root,
        )

        if note is None:
            self.refresh_views("Note entry cancelled.")
            return

        note = note.strip()
        if not note:
            note = f"No note entered for {target_label}."

        self.intervention_log.add_record(
            maintenance_session_id=self.intervention_log.active_session_id,
            cycle_id=self.cycle.cycle_state.cycle_id,
            triad_ref=self.cycle.triad.triad_id,
            target_ref=target_ref,
            target_type=target_type,
            action_type="note_added",
            human_note=note,
        )

        if hasattr(self.cycle, "job") and self.cycle.job is not None:
            self.cycle.job.last_operator_guidance = note

        self._append_drawer_line(f"[note] {target_label}: {note}")
        self.refresh_views(f"Recorded note for {target_label}.")

    # ============================================================
    # DRAWER / COMMAND INPUT
    # ============================================================

    def send_drawer_message(self) -> None:
        if self.command_entry is None:
            return

        message = self.command_entry.get().strip()
        if not message:
            self.refresh_views("No drawer message entered.")
            return

        target_label = self._current_selected_label()
        self._append_drawer_line(f"[operator -> {target_label}] {message}")

        if self.intervention_log.active_session_id is not None:
            target_ref = self.cycle.triad.triad_id if self.selection_mode == "triad" else self._current_selected_node_id()
            target_type = "triad" if self.selection_mode == "triad" else "node"

            self.intervention_log.add_record(
                maintenance_session_id=self.intervention_log.active_session_id,
                cycle_id=self.cycle.cycle_state.cycle_id,
                triad_ref=self.cycle.triad.triad_id,
                target_ref=target_ref,
                target_type=target_type,
                action_type="note_added",
                human_note=message,
            )

            if hasattr(self.cycle, "job") and self.cycle.job is not None:
                self.cycle.job.last_operator_guidance = message

        self.command_entry.delete(0, tk.END)
        self.refresh_views(f"Sent drawer message to {target_label}.")

    def clear_drawer(self) -> None:
        self.drawer_lines = ["[system] Drawer cleared."]
        self.refresh_views("Drawer cleared.")

def main() -> None:
    root = tk.Tk()
    app = CrankshaftUIShell(root)
    root.mainloop()


if __name__ == "__main__":
    main()