from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

from alerts import Alert, build_alert, severity_from_health, should_create_alert


@dataclass
class SystemState:
    system_id: str
    root_objective_ref: str
    triad_refs: List[str]
    selected_ref: Optional[str] = None
    maintenance_mode: bool = False
    global_status: str = "idle"
    active_cycle_refs: List[str] = field(default_factory=list)
    last_completed_cycle_ref: Optional[str] = None
    alert_refs: List[str] = field(default_factory=list)
    last_event_ref: Optional[str] = None
    session_timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())


class SystemController:
    """
    V1 top-level controller for the prototype.

    Right now it does three simple things:
    - tracks overall system state
    - watches the active triad runtime
    - creates alerts when triad health becomes serious
    """

    def __init__(self, system_state: SystemState) -> None:
        self.system_state = system_state
        self.alerts: List[Alert] = []

    def sync_from_microcycle(self, cycle) -> None:
        self.system_state.maintenance_mode = cycle.maintenance.state.active or cycle.maintenance.state.requested
        self.system_state.global_status = cycle.cycle_state.status
        self.system_state.active_cycle_refs = [cycle.cycle_state.cycle_id]
        self.system_state.last_completed_cycle_ref = (
            cycle.validations[-1].cycle_id if cycle.validations else None
        )
        self.system_state.last_event_ref = cycle.triad.last_validation_ref or cycle.triad.summary_packet_ref

        triad_id = cycle.triad.triad_id
        if triad_id not in self.system_state.triad_refs:
            self.system_state.triad_refs.append(triad_id)

        latest_health = cycle.triad.latest_health
        latest_validation_ref = cycle.triad.last_validation_ref

        if latest_health and should_create_alert(latest_health):
            if not self._already_has_open_alert_for_validation(latest_validation_ref):
                alert = build_alert(
                    source_ref=triad_id,
                    severity=severity_from_health(latest_health),
                    message=f"Triad entered {latest_health} state.",
                    related_validation_ref=latest_validation_ref,
                    recommended_action="inspect_triad",
                )
                self.alerts.append(alert)
                self.system_state.alert_refs.append(alert.alert_id)

    def acknowledge_alert(self, alert_id: str) -> bool:
        for alert in self.alerts:
            if alert.alert_id == alert_id:
                alert.acknowledged = True
                return True
        return False

    def get_unacknowledged_alerts(self) -> List[Alert]:
        return [alert for alert in self.alerts if not alert.acknowledged]

    def _already_has_open_alert_for_validation(self, validation_ref: Optional[str]) -> bool:
        if validation_ref is None:
            return False

        for alert in self.alerts:
            if (
                alert.related_validation_ref == validation_ref
                and not alert.acknowledged
            ):
                return True
        return False


def build_demo_system_state() -> SystemState:
    return SystemState(
        system_id="system_001",
        root_objective_ref="Demonstrate one simulated V1 triad microcycle.",
        triad_refs=["triad_001"],
        selected_ref="triad_001",
        maintenance_mode=False,
        global_status="idle",
    )