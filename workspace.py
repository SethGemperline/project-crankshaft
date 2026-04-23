from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

from history import build_packet_history_for_node


@dataclass
class WorkspaceView:
    selected_node_id: str
    selected_node_label: str
    role_type: str
    current_status: str
    current_health: Optional[str]
    current_stage: Optional[str]
    objective_ref: str
    parent_ref: Optional[str]
    sibling_refs: List[str] = field(default_factory=list)
    last_packet_ref: Optional[str] = None
    artifact_ref: Optional[str] = None
    warning_flags: List[str] = field(default_factory=list)
    recent_packets: List[str] = field(default_factory=list)
    recent_events: List[str] = field(default_factory=list)
    recent_interventions: List[str] = field(default_factory=list)
    maintenance_session_id: Optional[str] = None
    maintenance_session_status: str = "no_session"
    node_intervention_count: int = 0
    last_node_intervention_action: Optional[str] = None
    available_actions: List[str] = field(default_factory=list)
    latest_report_id: Optional[str] = None
    latest_report_role: Optional[str] = None
    latest_task_interpretation: Optional[str] = None
    latest_turn_contribution: Optional[str] = None
    latest_state_update: Optional[str] = None
    latest_handoff_to_next: Optional[str] = None
    latest_risks_uncertainties: Optional[str] = None
    latest_self_assessment: Optional[str] = None
    latest_raw_report_text: Optional[str] = None
    summary: str = ""


def get_node_by_id(cycle, node_id: str):
    for node in cycle.nodes:
        if node.node_id == node_id:
            return node
    return None


def build_available_actions(cycle, node) -> List[str]:
    actions = [
        "inspect_packet_history",
        "open_reports_stream",
        "clear_selection",
    ]

    if cycle.cycle_state.stage.value == "PAUSED":
        actions.extend(
            [
                "run_this_agent",
                "resume_system",
            ]
        )
    else:
        actions.extend(
            [
                "request_maintenance_mode",
                "pause_at_next_checkpoint",
            ]
        )

    if node.warning_flags:
        actions.append("inspect_health_flags")

    return actions


def build_workspace_summary(node) -> str:
    health = node.latest_health or "UNKNOWN"
    warnings = ", ".join(node.warning_flags) if node.warning_flags else "none"

    return (
        f"{node.label} is currently {node.status} with health state {health}. "
        f"Current warnings: {warnings}."
    )


def build_workspace_view(cycle, selected_node_id: str, intervention_log=None) -> WorkspaceView:
    node = get_node_by_id(cycle, selected_node_id)
    if node is None:
        raise ValueError(f"No node found for selected_node_id={selected_node_id}")

    node_history = build_packet_history_for_node(cycle, selected_node_id)
    recent_packets = [entry.packet_id for entry in node_history.packet_history[-3:]]
    recent_events = [
        f"{event.event_type}: {event.message}"
        for event in cycle.event_log.get_events_for_node(selected_node_id, limit=5)
    ]

    latest_report = None
    if hasattr(cycle, "reports"):
        for report in reversed(cycle.reports):
            if report.node_ref == selected_node_id:
                latest_report = report
                break

    recent_interventions = []
    maintenance_session_id = None
    maintenance_session_status = "no_session"
    node_intervention_count = 0
    last_node_intervention_action = None

    if intervention_log is not None:
        node_intervention_records = intervention_log.get_records_for_target(
            selected_node_id,
            limit=50,
        )

        recent_interventions = [
            f"{record.action_type}: {record.human_note}"
            for record in node_intervention_records[-5:]
        ]

        if node_intervention_records:
            maintenance_session_id = node_intervention_records[-1].maintenance_session_id

            session_records = intervention_log.get_records_for_session(
                maintenance_session_id
            )
            node_session_records = [
                record
                for record in session_records
                if record.target_ref == selected_node_id
            ]

            node_intervention_count = len(node_session_records)

            if node_session_records:
                last_node_intervention_action = node_session_records[-1].action_type

            if intervention_log.active_session_id == maintenance_session_id:
                maintenance_session_status = "active"
            else:
                maintenance_session_status = "completed"

    available_actions = build_available_actions(cycle, node)
    summary = build_workspace_summary(node)

    return WorkspaceView(
        selected_node_id=node.node_id,
        selected_node_label=node.label,
        role_type=node.role_type,
        current_status=node.status,
        current_health=node.latest_health,
        current_stage=node.current_cycle_state,
        objective_ref=node.objective_ref,
        parent_ref=node.parent_ref,
        sibling_refs=node.sibling_refs,
        last_packet_ref=node.last_packet_ref,
        artifact_ref=node.artifact_ref,
        warning_flags=node.warning_flags,
        recent_packets=recent_packets,
        recent_events=recent_events,
        recent_interventions=recent_interventions,
        maintenance_session_id=maintenance_session_id,
        maintenance_session_status=maintenance_session_status,
        node_intervention_count=node_intervention_count,
        last_node_intervention_action=last_node_intervention_action,
        available_actions=build_available_actions(cycle, node),
        latest_report_id=latest_report.report_id if latest_report else None,
        latest_report_role=latest_report.role_name if latest_report else None,
        latest_task_interpretation=latest_report.current_task_interpretation if latest_report else None,
        latest_turn_contribution=latest_report.turn_contribution if latest_report else None,
        latest_state_update=latest_report.state_update if latest_report else None,
        latest_handoff_to_next=latest_report.handoff_to_next_node if latest_report else None,
        latest_risks_uncertainties=latest_report.risks_uncertainties if latest_report else None,
        latest_self_assessment=latest_report.self_assessment if latest_report else None,
        latest_raw_report_text=latest_report.raw_report_text if latest_report else None,
        summary=build_workspace_summary(node),
    )