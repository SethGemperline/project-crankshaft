def format_header(title: str) -> str:
    return "\n" + "=" * 60 + f"\n{title}\n" + "=" * 60


def format_cycle_summary(cycle) -> str:
    lines = [
        f"Current stage: {cycle.cycle_state.stage.value}",
        f"Current status: {cycle.cycle_state.status}",
        f"Packets created: {len(cycle.packets)}",
        f"Validations created: {len(cycle.validations)}",
    ]

    if cycle.validations:
        latest = cycle.validations[-1]
        lines.extend(
            [
                f"Triad health: {latest.health_state.value}",
                f"Recommended action: {latest.recommended_action}",
                f"Explanation: {latest.explanation_summary}",
            ]
        )

    lines.append("")
    lines.append("Node health states:")

    for node in cycle.nodes:
        lines.append(
            f"  {node.label}: "
            f"status={node.status}, "
            f"health={node.latest_health}, "
            f"warnings={node.warning_flags}"
        )

    return "\n".join(lines)


def format_system_summary(controller) -> str:
    system_state = controller.system_state
    lines = [
        "",
        "System state:",
        f"  Global status: {system_state.global_status}",
        f"  Maintenance mode: {system_state.maintenance_mode}",
        f"  Active cycle refs: {system_state.active_cycle_refs}",
        f"  Last completed cycle ref: {system_state.last_completed_cycle_ref}",
        f"  Last event ref: {system_state.last_event_ref}",
        f"  Alert refs: {system_state.alert_refs}",
    ]

    unacknowledged_alerts = controller.get_unacknowledged_alerts()

    if not unacknowledged_alerts:
        lines.append("  Active alerts: none")
    else:
        lines.append("  Active alerts:")
        for alert in unacknowledged_alerts:
            lines.append(
                f"    - [{alert.severity.upper()}] "
                f"{alert.message} "
                f"(source={alert.source_ref}, alert_id={alert.alert_id})"
            )

    return "\n".join(lines)


def format_workspace_summary(workspace) -> str:
    lines = [
        "SELECTED TARGET",
        "---------------",
        f"Type: Node",
        f"Node ID: {workspace.selected_node_id}",
        f"Label: {workspace.selected_node_label}",
        f"Role: {workspace.role_type}",
        "",
        "CURRENT STATE",
        "-------------",
        f"Status: {workspace.current_status}",
        f"Health: {workspace.current_health}",
        f"Stage: {workspace.current_stage}",
        f"Objective Ref: {workspace.objective_ref}",
        f"Parent Ref: {workspace.parent_ref}",
        f"Siblings: {', '.join(workspace.sibling_refs) if workspace.sibling_refs else 'none'}",
        f"Warnings: {', '.join(workspace.warning_flags) if workspace.warning_flags else 'none'}",
        "",
        "PACKETS / ARTIFACTS",
        "-------------------",
        f"Last Packet Ref: {workspace.last_packet_ref}",
        f"Artifact Ref: {workspace.artifact_ref}",
        f"Recent Packets: {', '.join(workspace.recent_packets) if workspace.recent_packets else 'none'}",
        "",
        "LATEST REPORT SNAPSHOT",
        "----------------------",
        f"Latest Report ID: {workspace.latest_report_id}",
        f"Latest Report Role: {workspace.latest_report_role}",
        "",
        "CURRENT TASK INTERPRETATION",
        "---------------------------",
        f"{workspace.latest_task_interpretation or 'none'}",
        "",
        "TURN CONTRIBUTION",
        "-----------------",
        f"{workspace.latest_turn_contribution or 'none'}",
        "",
        "STATE UPDATE",
        "------------",
        f"{workspace.latest_state_update or 'none'}",
        "",
        "HANDOFF TO NEXT NODE",
        "--------------------",
        f"{workspace.latest_handoff_to_next or 'none'}",
        "",
        "RISKS / UNCERTAINTIES",
        "---------------------",
        f"{workspace.latest_risks_uncertainties or 'none'}",
        "",
        "SELF-ASSESSMENT",
        "---------------",
        f"{workspace.latest_self_assessment or 'none'}",
        "",
        "RAW REPORT TEXT",
        "---------------",
        f"{workspace.latest_raw_report_text or 'none'}",
        "",
        "RECENT EVENTS",
        "-------------",
    ]

    if workspace.recent_events:
        lines.extend([f"- {event}" for event in workspace.recent_events])
    else:
        lines.append("none")

    lines.extend(
        [
            "",
            "MAINTENANCE",
            "-----------",
            f"Session ID: {workspace.maintenance_session_id}",
            f"Session Status: {workspace.maintenance_session_status}",
            f"Node Intervention Count: {workspace.node_intervention_count}",
            f"Last Node Intervention Action: {workspace.last_node_intervention_action}",
            "Recent Interventions:",
        ]
    )

    if workspace.recent_interventions:
        lines.extend([f"- {item}" for item in workspace.recent_interventions])
    else:
        lines.append("none")

    lines.extend(
        [
            "",
            "AVAILABLE ACTIONS",
            "-----------------",
        ]
    )

    if workspace.available_actions:
        lines.extend([f"- {action}" for action in workspace.available_actions])
    else:
        lines.append("none")

    lines.extend(
        [
            "",
            "SUMMARY",
            "-------",
            workspace.summary,
        ]
    )

    return "\n".join(lines)


def format_triad_workspace_summary(triad_workspace) -> str:
    lines = [
        "",
        "Triad workspace:",
        f"  Triad id: {triad_workspace.triad_id}",
        f"  Label: {triad_workspace.triad_label}",
        f"  Current status: {triad_workspace.current_status}",
        f"  Current health: {triad_workspace.current_health}",
        f"  Active cycle id: {triad_workspace.current_cycle_id}",
        f"  Last completed cycle id: {triad_workspace.last_completed_cycle_id}",
        f"  Current turn: {triad_workspace.current_turn}",
        f"  Objective ref: {triad_workspace.objective_ref}",
        f"  Node refs: {triad_workspace.node_refs}",
        f"  Warning flags: {triad_workspace.warning_flags}",
        f"  Last validation ref: {triad_workspace.last_validation_ref}",
        f"  Latest validation health: {triad_workspace.latest_validation_health}",
        f"  Latest recommended action: {triad_workspace.latest_recommended_action}",
        f"  Maintenance session id: {triad_workspace.maintenance_session_id}",
        f"  Maintenance intervention count: {triad_workspace.maintenance_intervention_count}",
        f"  Last intervention action: {triad_workspace.last_intervention_action}",
        f"  Maintenance session status: {triad_workspace.maintenance_session_status}",
        f"  Triad interventions count: {triad_workspace.triad_intervention_count}",
        f"  Node interventions count: {triad_workspace.node_intervention_count}",
        f"  Intervened nodes: {triad_workspace.intervened_nodes}",
        f"  Recent validation ids: {triad_workspace.recent_validation_ids}",
        f"  Recent events: {triad_workspace.recent_events}",
        f"  Recent interventions: {triad_workspace.recent_interventions}",
        f"  Available actions: {triad_workspace.available_actions}",
        f"  Summary: {triad_workspace.summary}",
    ]
    return "\n".join(lines)


def format_run_logs(logs: list[str]) -> str:
    return "\n".join(logs)
def format_recent_events(event_log, limit: int = 8) -> str:
    events = event_log.get_recent_events(limit=limit)

    lines = [
        "",
        "Recent events:",
    ]

    if not events:
        lines.append("  none")
        return "\n".join(lines)

    for event in events:
        lines.append(
            f"  - {event.event_type} | "
            f"source={event.source_ref} | "
            f"cycle={event.cycle_id} | "
            f"message={event.message}"
        )

    return "\n".join(lines)

def format_recent_events(event_log, limit: int = 8) -> str:
    events = event_log.get_recent_events(limit=limit)

    lines = [
        "",
        "Recent events:",
    ]

    if not events:
        lines.append("  none")
        return "\n".join(lines)

    for event in events:
        lines.append(
            f"  - {event.event_type} | "
            f"source={event.source_ref} | "
            f"cycle={event.cycle_id} | "
            f"message={event.message}"
        )

    return "\n".join(lines)

def format_maintenance_session_report(intervention_log, session_id: str | None) -> str:
    lines = [
        "",
        "Maintenance session report:",
    ]

    if session_id is None:
        lines.append("  No maintenance session.")
        return "\n".join(lines)

    session_records = intervention_log.get_records_for_session(session_id)

    if not session_records:
        lines.append(f"  Session id: {session_id}")
        lines.append("  No records found for this session.")
        return "\n".join(lines)

    total_interventions = len(session_records)
    triad_interventions = sum(
        1 for record in session_records if record.target_type == "triad"
    )
    node_interventions = sum(
        1 for record in session_records if record.target_type == "node"
    )

    intervened_nodes = sorted(
        {
            record.target_ref
            for record in session_records
            if record.target_type == "node" and record.target_ref is not None
        }
    )

    last_action = session_records[-1].action_type
    session_status = "completed" if last_action == "resume_system" else "active"

    lines.extend(
        [
            f"  Session id: {session_id}",
            f"  Session status: {session_status}",
            f"  Total interventions: {total_interventions}",
            f"  Triad interventions: {triad_interventions}",
            f"  Node interventions: {node_interventions}",
            f"  Intervened nodes: {intervened_nodes}",
            "  Ordered intervention trail:",
        ]
    )

    for record in session_records:
        lines.append(
            f"    - {record.action_type} | "
            f"target={record.target_type}:{record.target_ref} | "
            f"note={record.human_note}"
        )

    return "\n".join(lines)