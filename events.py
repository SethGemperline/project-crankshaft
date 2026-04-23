from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
import uuid


def make_event_id() -> str:
    return f"event_{uuid.uuid4().hex[:8]}"


@dataclass
class EventRecord:
    event_id: str
    event_type: str
    source_ref: str
    cycle_id: Optional[str]
    triad_ref: Optional[str]
    node_ref: Optional[str] = None
    message: str = ""
    related_packet_ref: Optional[str] = None
    related_validation_ref: Optional[str] = None
    metadata: dict = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())


class EventLog:
    def __init__(self) -> None:
        self.events: List[EventRecord] = []

    def add_event(
        self,
        event_type: str,
        source_ref: str,
        cycle_id: Optional[str],
        triad_ref: Optional[str],
        node_ref: Optional[str] = None,
        message: str = "",
        related_packet_ref: Optional[str] = None,
        related_validation_ref: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> EventRecord:
        event = EventRecord(
            event_id=make_event_id(),
            event_type=event_type,
            source_ref=source_ref,
            cycle_id=cycle_id,
            triad_ref=triad_ref,
            node_ref=node_ref,
            message=message,
            related_packet_ref=related_packet_ref,
            related_validation_ref=related_validation_ref,
            metadata=metadata or {},
        )
        self.events.append(event)
        return event

    def get_recent_events(self, limit: int = 10) -> List[EventRecord]:
        return self.events[-limit:]

    def get_events_for_node(self, node_id: str, limit: Optional[int] = None) -> List[EventRecord]:
        matches = [event for event in self.events if event.node_ref == node_id]
        return matches if limit is None else matches[-limit:]

    def get_events_for_triad(self, triad_id: str, limit: Optional[int] = None) -> List[EventRecord]:
        matches = [event for event in self.events if event.triad_ref == triad_id]
        return matches if limit is None else matches[-limit:]

    def get_events_by_type(self, event_type: str, limit: Optional[int] = None) -> List[EventRecord]:
        matches = [event for event in self.events if event.event_type == event_type]
        return matches if limit is None else matches[-limit:]