from microcycle import build_demo_microcycle
from system_state import SystemController, build_demo_system_state
from reports import (
    format_cycle_summary,
    format_header,
    format_maintenance_session_report,
    format_recent_events,
    format_run_logs,
    format_system_summary,
    format_workspace_summary,
    format_triad_workspace_summary,
)
from workspace import build_workspace_view
from selection import SelectionController
from triad_workspace import build_triad_workspace_view
from interventions import InterventionLog


def run_and_print(cycle, controller: SystemController) -> None:
    logs = cycle.run_until_pause_or_complete()
    print(format_run_logs(logs))
    controller.sync_from_microcycle(cycle)


def print_workspace(
    cycle,
    selection: SelectionController,
    intervention_log: InterventionLog,
    title: str,
) -> None:
    selected_node_id = selection.get_selected_node_id(cycle)
    workspace = build_workspace_view(cycle, selected_node_id, intervention_log)
    print(format_header(title))
    print(format_workspace_summary(workspace))


def print_triad_workspace(
    cycle,
    intervention_log: InterventionLog,
    title: str,
) -> None:
    triad_workspace = build_triad_workspace_view(cycle, intervention_log)
    print(format_header(title))
    print(format_triad_workspace_summary(triad_workspace))


def print_intervention_records(
    intervention_log: InterventionLog,
    title: str,
) -> None:
    print(format_header(title))

    records = intervention_log.get_recent_records(limit=20)

    if not records:
        print("No intervention records.")
        return

    for record in records:
        print(
            f"- session={record.maintenance_session_id} | "
            f"target={record.target_type}:{record.target_ref} | "
            f"action={record.action_type} | "
            f"cycle={record.cycle_id} | "
            f"note={record.human_note}"
        )

def print_maintenance_session_report(
    intervention_log: InterventionLog,
    session_id: str | None,
    title: str,
) -> None:
    print(format_header(title))
    print(format_maintenance_session_report(intervention_log, session_id))


def main() -> None:
    cycle = build_demo_microcycle()
    system_state = build_demo_system_state()
    controller = SystemController(system_state)
    selection = SelectionController()
    intervention_log = InterventionLog()

    print(format_header("PROJECT CRANKSHAFT V1 - DEMO CONTROL SURFACE"))

    print(format_header("RUN 1 - COMPLETE ONE FULL MICROCYCLE"))
    run_and_print(cycle, controller)
    print(format_cycle_summary(cycle))
    print(format_system_summary(controller))
    print(format_recent_events(cycle.event_log))
    print_triad_workspace(cycle, intervention_log, "TRIAD WORKSPACE")

    selection.select_node("node_a")
    print_workspace(cycle, selection, intervention_log, "WORKSPACE - AGENT A")

    selection.select_node("node_b")
    print_workspace(cycle, selection, intervention_log, "WORKSPACE - AGENT B")

    selection.select_node("node_c")
    print_workspace(cycle, selection, intervention_log, "WORKSPACE - AGENT C")

    print(format_header("RUN 2 - REQUEST MAINTENANCE MODE"))
    cycle.request_maintenance_mode()
    run_and_print(cycle, controller)

    maintenance_session_id = intervention_log.begin_session(
        cycle_id=cycle.cycle_state.cycle_id,
        triad_ref=cycle.triad.triad_id,
        reason="manual_request",
    )

    print(format_cycle_summary(cycle))
    print(format_system_summary(controller))
    print(format_recent_events(cycle.event_log))
    print_triad_workspace(
        cycle,
        intervention_log,
        "TRIAD WORKSPACE DURING MAINTENANCE",
    )

    print_maintenance_session_report(
        intervention_log,
        maintenance_session_id,
        "MAINTENANCE SESSION REPORT DURING MAINTENANCE",
    )

    intervention_log.add_record(
        maintenance_session_id=maintenance_session_id,
        cycle_id=cycle.cycle_state.cycle_id,
        triad_ref=cycle.triad.triad_id,
        target_ref=cycle.triad.triad_id,
        target_type="triad",
        action_type="inspect_triad",
        human_note="Reviewed triad state during maintenance.",
    )

    selection.select_node("node_a")
    print_workspace(
        cycle,
        selection,
        intervention_log,
        "WORKSPACE - AGENT A DURING MAINTENANCE",
    )

    intervention_log.add_record(
        maintenance_session_id=maintenance_session_id,
        cycle_id=cycle.cycle_state.cycle_id,
        triad_ref=cycle.triad.triad_id,
        target_ref="node_a",
        target_type="node",
        action_type="inspect_node",
        human_note="Inspected Agent A during maintenance.",
    )

    selection.select_node("node_b")
    print_workspace(
        cycle,
        selection,
        intervention_log,
        "WORKSPACE - AGENT B DURING MAINTENANCE",
    )

    intervention_log.add_record(
        maintenance_session_id=maintenance_session_id,
        cycle_id=cycle.cycle_state.cycle_id,
        triad_ref=cycle.triad.triad_id,
        target_ref="node_b",
        target_type="node",
        action_type="inspect_node",
        human_note="Inspected Agent B during maintenance.",
    )

    intervention_log.add_record(
        maintenance_session_id=maintenance_session_id,
        cycle_id=cycle.cycle_state.cycle_id,
        triad_ref=cycle.triad.triad_id,
        target_ref="node_b",
        target_type="node",
        action_type="run_this_agent",
        human_note="Simulated direct maintenance interaction with Agent B.",
    )

    intervention_log.add_record(
        maintenance_session_id=maintenance_session_id,
        cycle_id=cycle.cycle_state.cycle_id,
        triad_ref=cycle.triad.triad_id,
        target_ref="node_b",
        target_type="node",
        action_type="note_added",
        human_note="Agent B remains yellow; continue observing after resume.",
    )

    selection.select_node("node_b")
    print_workspace(
        cycle,
        selection,
        intervention_log,
        "WORKSPACE - AGENT B AFTER INTERVENTION",
    )

    intervention_log.add_record(
        maintenance_session_id=maintenance_session_id,
        cycle_id=cycle.cycle_state.cycle_id,
        triad_ref=cycle.triad.triad_id,
        target_ref=cycle.triad.triad_id,
        target_type="triad",
        action_type="resume_system",
        human_note="Resuming system after maintenance review.",
    )

    print(format_header("RESUME AFTER MAINTENANCE PAUSE"))
    print(cycle.resume())
    run_and_print(cycle, controller)
    print(format_cycle_summary(cycle))
    print(format_system_summary(controller))
    print(format_recent_events(cycle.event_log))
    print_triad_workspace(
        cycle,
        intervention_log,
        "TRIAD WORKSPACE AFTER RESUME",
    )

    print_maintenance_session_report(
        intervention_log,
        maintenance_session_id,
        "MAINTENANCE SESSION REPORT AFTER RESUME",
    )

    selection.select_node("node_c")
    print_workspace(
        cycle,
        selection,
        intervention_log,
        "WORKSPACE - AGENT C AFTER RESUME",
    )

    print_intervention_records(
        intervention_log,
        "MAINTENANCE INTERVENTION RECORDS",
    )
    intervention_log.end_session()


if __name__ == "__main__":
    main()