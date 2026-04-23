from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class PacketHistoryEntry:
    packet_id: str
    node_ref: str
    triad_ref: str
    cycle_id: str
    state_ref: str
    status: str
    timestamp: str
    delta_summary: str


@dataclass
class ValidationHistoryEntry:
    validation_id: str
    target_ref: str
    cycle_id: str
    health_state: str
    alignment_signal: float
    coherence_signal: float
    continuity_signal: float
    warning_flags: List[str]
    explanation_summary: str
    recommended_action: str
    timestamp: str


@dataclass
class NodeHistoryView:
    node_id: str
    packet_history: List[PacketHistoryEntry] = field(default_factory=list)
    latest_packet_id: Optional[str] = None


@dataclass
class TriadHistoryView:
    triad_id: str
    validation_history: List[ValidationHistoryEntry] = field(default_factory=list)
    latest_validation_id: Optional[str] = None


def build_packet_history_for_node(cycle, node_id: str) -> NodeHistoryView:
    entries: List[PacketHistoryEntry] = []

    for packet in cycle.packets:
        if packet.node_ref != node_id:
            continue

        entries.append(
            PacketHistoryEntry(
                packet_id=packet.packet_id,
                node_ref=packet.node_ref,
                triad_ref=packet.triad_ref,
                cycle_id=packet.cycle_id,
                state_ref=packet.state_ref,
                status=packet.status,
                timestamp=packet.timestamp,
                delta_summary=packet.delta_summary,
            )
        )

    latest_packet_id = entries[-1].packet_id if entries else None

    return NodeHistoryView(
        node_id=node_id,
        packet_history=entries,
        latest_packet_id=latest_packet_id,
    )


def build_validation_history_for_triad(cycle, triad_id: str) -> TriadHistoryView:
    entries: List[ValidationHistoryEntry] = []

    for validation in cycle.validations:
        if validation.target_ref != triad_id:
            continue

        entries.append(
            ValidationHistoryEntry(
                validation_id=validation.validation_id,
                target_ref=validation.target_ref,
                cycle_id=validation.cycle_id,
                health_state=validation.health_state.value,
                alignment_signal=validation.alignment_signal,
                coherence_signal=validation.coherence_signal,
                continuity_signal=validation.continuity_signal,
                warning_flags=validation.warning_flags,
                explanation_summary=validation.explanation_summary,
                recommended_action=validation.recommended_action,
                timestamp=validation.timestamp,
            )
        )

    latest_validation_id = entries[-1].validation_id if entries else None

    return TriadHistoryView(
        triad_id=triad_id,
        validation_history=entries,
        latest_validation_id=latest_validation_id,
    )