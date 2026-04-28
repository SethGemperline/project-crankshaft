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
from agent_runtime import build_operator_context_view, get_assignment_for_node
from completion_layer import format_completion_decision_for_operator
from judgment_observer import format_pairwise_judgment_observations_for_operator
from judgment_local_structure import format_local_structure_judgment_compact_rows
from judgment_discrete_packet_temporal import (
    format_discrete_packet_temporal_observations_compact,
)
from judgment_history import format_judgment_history_summary_for_operator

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


def print_current_context(
    cycle,
    title: str,
) -> None:
    """
    V2.1 context visibility helper.

    This lets the operator see the context package currently available
    to the triad: latest artifact, latest review, latest handoff,
    operator guidance, available context summary, and recent compact records.
    """
    print(format_header(title))

    active_node = cycle.get_active_node()
    active_node_id = active_node.node_id if active_node is not None else None

    active_role_name = None
    if active_node_id is not None:
        try:
            assignment = get_assignment_for_node(cycle.job, active_node_id)
            active_role_name = assignment.role_name
        except ValueError:
            active_role_name = None

    print(
        build_operator_context_view(
            cycle.job,
            cycle.reports,
            active_node_id=active_node_id,
            active_role_name=active_role_name,
        )
    )


def print_latest_completion_decision(
    cycle,
    title: str,
) -> None:
    """
    V2.1 completion visibility helper.

    Shows the latest structured completion decision produced by
    completion_layer.py.
    """
    print(format_header(title))

    if not hasattr(cycle, "completion_decisions"):
        print("Completion decision storage is not available on this cycle.")
        return

    if not cycle.completion_decisions:
        print("No completion decisions have been created yet.")
        return

    latest_decision = cycle.completion_decisions[-1]
    print(format_completion_decision_for_operator(latest_decision))

def print_latest_judgment_observations(
    cycle,
    title: str,
) -> None:
    """
    V3.2 judgment visibility helper.

    Shows read-only Artificial Judgment diagnostics:
    - V3.0 pairwise flow
    - V3.1 completed A/B/C local structure
    - V3.2 discrete packet temporal comparison

    This does not affect completion, routing, runtime state, or operator authority.
    """

    print(format_header(title))

    if not hasattr(cycle, "judgment_history"):
        print("Judgment history storage is not available on this cycle.")
        return

    print(format_judgment_history_summary_for_operator(cycle.judgment_history))
    print()

    pairwise_observations = cycle.judgment_history.get_recent_pairwise_observations(
        limit=6
    )

    print("RECENT PAIRWISE FLOW")
    print("--------------------")
    print(format_pairwise_judgment_observations_for_operator(pairwise_observations))
    print()

    local_structure_observations = (
        cycle.judgment_history.get_recent_local_structure_observations(limit=6)
    )

    print("RECENT LOCAL TRIAD STRUCTURE")
    print("---------------------------")
    print(format_local_structure_judgment_compact_rows(local_structure_observations))
    print()

    packet_temporal_observations = (
        cycle.judgment_history.get_recent_discrete_packet_temporal_observations(limit=6)
    )

    print("RECENT DISCRETE PACKET TEMPORAL")
    print("-------------------------------")
    print(format_discrete_packet_temporal_observations_compact(
        packet_temporal_observations
    ))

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

    print(format_header("PROJECT CRANKSHAFT V2.1 - CONTEXT + COMPLETION VISIBILITY TEST"))

    # ============================================================
    # RUN 1 — COMPLETE FIRST MICROCYCLE
    # ============================================================

    print(format_header("RUN 1 - COMPLETE ONE FULL MICROCYCLE"))
    run_and_print(cycle, controller)

    print(format_cycle_summary(cycle))
    print(format_system_summary(controller))
    print(format_recent_events(cycle.event_log))

    print_triad_workspace(
        cycle,
        intervention_log,
        "TRIAD WORKSPACE AFTER RUN 1",
    )

    print_current_context(
        cycle,
        "CURRENT CONTEXT VIEW AFTER RUN 1",
    )

    print_latest_completion_decision(
        cycle,
        "COMPLETION DECISION AFTER RUN 1",
    )

    print_latest_judgment_observations(
        cycle,
        "ARTIFICIAL JUDGMENT DIAGNOSTICS AFTER RUN 1",
    )

    selection.select_node("node_a")
    print_workspace(
        cycle,
        selection,
        intervention_log,
        "WORKSPACE - AGENT A AFTER RUN 1",
    )

    selection.select_node("node_b")
    print_workspace(
        cycle,
        selection,
        intervention_log,
        "WORKSPACE - AGENT B AFTER RUN 1",
    )

    selection.select_node("node_c")
    print_workspace(
        cycle,
        selection,
        intervention_log,
        "WORKSPACE - AGENT C AFTER RUN 1",
    )

    # ============================================================
    # RUN 2 — REQUEST MAINTENANCE MODE
    # ============================================================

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

    print_current_context(
        cycle,
        "CURRENT CONTEXT VIEW DURING MAINTENANCE",
    )

    print_latest_completion_decision(
        cycle,
        "LATEST COMPLETION DECISION DURING MAINTENANCE",
    )

    print_maintenance_session_report(
        intervention_log,
        maintenance_session_id,
        "MAINTENANCE SESSION REPORT DURING MAINTENANCE",
    )

    # ============================================================
    # MAINTENANCE INSPECTION / INTERVENTION RECORDS
    # ============================================================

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
        human_note="Agent B inspected during maintenance; continue observing after resume.",
    )

    selection.select_node("node_b")
    print_workspace(
        cycle,
        selection,
        intervention_log,
        "WORKSPACE - AGENT B AFTER INTERVENTION",
    )

    print_current_context(
        cycle,
        "CURRENT CONTEXT VIEW AFTER MAINTENANCE INTERVENTION",
    )

    print_latest_completion_decision(
        cycle,
        "LATEST COMPLETION DECISION AFTER MAINTENANCE INTERVENTION",
    )

    # ============================================================
    # RESUME RUNTIME
    # ============================================================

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

    print_current_context(
        cycle,
        "CURRENT CONTEXT VIEW AFTER RESUME",
    )

    print_latest_completion_decision(
        cycle,
        "COMPLETION DECISION AFTER RESUME",
    )

    print_latest_judgment_observations(
        cycle,
        "ARTIFICIAL JUDGMENT DIAGNOSTICS AFTER RESUME",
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