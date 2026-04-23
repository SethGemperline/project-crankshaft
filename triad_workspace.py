from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

from history import build_validation_history_for_triad


@dataclass
class TriadWorkspaceView:
    triad_id: str
    triad_label: str
    current_status: str
    current_health: Optional[str]
    current_cycle_id: Optional[str]
    last_completed_cycle_id: Optional[str]
    current_turn: Optional[str]
    objective_ref: str
    node_refs: List[str] = field(default_factory=list)
    warning_flags: List[str] = field(default_factory=list)
    last_validation_ref: Optional[str] = None
    latest_validation_health: Optional[str] = None
    latest_recommended_action: Optional[str] = None
    maintenance_session_id: Optional[str] = None
    maintenance_intervention_count: int = 0
    last_intervention_action: Optional[str] = None
    maintenance_session_status: str = "no_session"
    triad_intervention_count: int = 0
    node_intervention_count: int = 0
    intervened_nodes: List[str] = field(default_factory=list)
    recent_validation_ids: List[str] = field(default_factory=list)
    recent_events: List[str] = field(default_factory=list)
    recent_interventions: List[str] = field(default_factory=list)
    available_actions: List[str] = field(default_factory=list)
    summary: str = ""


def build_triad_available_actions(cycle, triad) -> List[str]:
    actions = [
        "inspect_validation_history",
        "inspect_node_statuses",
        "open_reports_stream",
        "clear_selection",
    ]

    if cycle.cycle_state.stage.value == "PAUSED":
        actions.extend(
            [
                "resume_system",
                "inspect_during_maintenance",
            ]
        )
    else:
        actions.extend(
            [
                "request_maintenance_mode",
                "pause_at_next_checkpoint",
            ]
        )

    if triad.warning_flags:
        actions.append("inspect_triad_flags")

    return actions


def build_triad_workspace_summary(triad, latest_validation) -> str:
    health = triad.latest_health or "UNKNOWN"
    warnings = ", ".join(triad.warning_flags) if triad.warning_flags else "none"

    if latest_validation is None:
        return (
            f"{triad.label} is currently {triad.status} with health state {health}. "
            f"No validation history is available yet. Warning flags: {warnings}."
        )

    return (
        f"{triad.label} is currently {triad.status} with health state {health}. "
        f"Latest action is {latest_validation.recommended_action}. "
        f"Warning flags: {warnings}."
    )


def build_triad_workspace_view(cycle, intervention_log=None) -> TriadWorkspaceView:
    triad = cycle.triad
    triad_history = build_validation_history_for_triad(cycle, triad.triad_id)

    latest_validation = None
    if cycle.validations:
        latest_validation = cycle.validations[-1]

    recent_validation_ids = [
        entry.validation_id for entry in triad_history.validation_history[-3:]
    ]

    recent_events = [
        f"{event.event_type}: {event.message}"
        for event in cycle.event_log.get_events_for_triad(triad.triad_id, limit=5)
    ]

    recent_interventions = []
    maintenance_session_id = None
    maintenance_intervention_count = 0
    last_intervention_action = None
    maintenance_session_status = "no_session"
    triad_intervention_count = 0
    node_intervention_count = 0
    intervened_nodes = []

    if intervention_log is not None:
        triad_intervention_records = intervention_log.get_records_for_target(
            triad.triad_id,
            limit=50,
        )

        recent_interventions = [
            f"{record.action_type}: {record.human_note}"
            for record in triad_intervention_records[-5:]
        ]

        if triad_intervention_records:
            maintenance_session_id = triad_intervention_records[-1].maintenance_session_id
            session_records = intervention_log.get_records_for_session(
                maintenance_session_id
            )
            maintenance_intervention_count = len(session_records)

            if session_records:
                last_intervention_action = session_records[-1].action_type

                triad_intervention_count = sum(
                    1 for record in session_records if record.target_type == "triad"
                )
                node_intervention_count = sum(
                    1 for record in session_records if record.target_type == "node"
                )
                intervened_nodes = sorted(
                    {
                        record.target_ref
                        for record in session_records
                        if record.target_type == "node" and record.target_ref is not None
                    }
                )

                if last_intervention_action == "resume_system":
                    maintenance_session_status = "completed"
                else:
                    maintenance_session_status = "active"

    latest_validation_health = None
    latest_recommended_action = None
    last_completed_cycle_id = None

    if latest_validation is not None:
        latest_validation_health = latest_validation.health_state.value
        latest_recommended_action = latest_validation.recommended_action
        last_completed_cycle_id = latest_validation.cycle_id

    summary = build_triad_workspace_summary(triad, latest_validation)
    available_actions = build_triad_available_actions(cycle, triad)

    return TriadWorkspaceView(
        triad_id=triad.triad_id,
        triad_label=triad.label,
        current_status=triad.status,
        current_health=triad.latest_health,
        current_cycle_id=cycle.cycle_state.cycle_id,
        last_completed_cycle_id=last_completed_cycle_id,
        current_turn=triad.current_turn,
        objective_ref=triad.objective_ref,
        node_refs=triad.node_refs,
        warning_flags=triad.warning_flags,
        last_validation_ref=triad.last_validation_ref,
        latest_validation_health=latest_validation_health,
        latest_recommended_action=latest_recommended_action,
        maintenance_session_id=maintenance_session_id,
        maintenance_intervention_count=maintenance_intervention_count,
        last_intervention_action=last_intervention_action,
        maintenance_session_status=maintenance_session_status,
        triad_intervention_count=triad_intervention_count,
        node_intervention_count=node_intervention_count,
        intervened_nodes=intervened_nodes,
        recent_validation_ids=recent_validation_ids,
        recent_events=recent_events,
        recent_interventions=recent_interventions,
        available_actions=available_actions,
        summary=summary,
    )