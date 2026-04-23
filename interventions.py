from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
import uuid


def make_intervention_id() -> str:
    return f"intervention_{uuid.uuid4().hex[:8]}"


def make_maintenance_session_id() -> str:
    return f"maintenance_{uuid.uuid4().hex[:8]}"


@dataclass
class InterventionRecord:
    intervention_id: str
    maintenance_session_id: str
    cycle_id: Optional[str]
    triad_ref: Optional[str]
    target_ref: Optional[str]
    target_type: str
    action_type: str
    human_note: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())


class InterventionLog:
    def __init__(self) -> None:
        self.records: List[InterventionRecord] = []
        self.active_session_id: Optional[str] = None

    def begin_session(
        self,
        cycle_id: Optional[str],
        triad_ref: Optional[str],
        reason: str = "manual_request",
    ) -> str:
        session_id = make_maintenance_session_id()
        self.active_session_id = session_id

        self.add_record(
            maintenance_session_id=session_id,
            cycle_id=cycle_id,
            triad_ref=triad_ref,
            target_ref=triad_ref,
            target_type="triad",
            action_type="session_started",
            human_note=reason,
        )

        return session_id

    def add_record(
        self,
        maintenance_session_id: str,
        cycle_id: Optional[str],
        triad_ref: Optional[str],
        target_ref: Optional[str],
        target_type: str,
        action_type: str,
        human_note: Optional[str] = None,
    ) -> InterventionRecord:
        record = InterventionRecord(
            intervention_id=make_intervention_id(),
            maintenance_session_id=maintenance_session_id,
            cycle_id=cycle_id,
            triad_ref=triad_ref,
            target_ref=target_ref,
            target_type=target_type,
            action_type=action_type,
            human_note=human_note,
        )
        self.records.append(record)
        return record

    def end_session(self) -> None:
        self.active_session_id = None

    def get_recent_records(self, limit: int = 10) -> List[InterventionRecord]:
        return self.records[-limit:]

    def get_records_for_target(
        self,
        target_ref: str,
        limit: Optional[int] = None,
    ) -> List[InterventionRecord]:
        matches = [record for record in self.records if record.target_ref == target_ref]
        return matches if limit is None else matches[-limit:]

    def get_records_for_session(
        self,
        maintenance_session_id: str,
    ) -> List[InterventionRecord]:
        return [
            record
            for record in self.records
            if record.maintenance_session_id == maintenance_session_id
        ]