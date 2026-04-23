from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
import uuid


def make_alert_id() -> str:
    return f"alert_{uuid.uuid4().hex[:8]}"


@dataclass
class Alert:
    alert_id: str
    source_ref: str
    severity: str
    message: str
    related_validation_ref: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    acknowledged: bool = False
    recommended_action: Optional[str] = None


def build_alert(
    source_ref: str,
    severity: str,
    message: str,
    related_validation_ref: Optional[str] = None,
    recommended_action: Optional[str] = None,
) -> Alert:
    return Alert(
        alert_id=make_alert_id(),
        source_ref=source_ref,
        severity=severity,
        message=message,
        related_validation_ref=related_validation_ref,
        recommended_action=recommended_action,
    )


def should_create_alert(health_state: str) -> bool:
    return health_state in {"PINK", "RED", "BLOCKED"}


def severity_from_health(health_state: str) -> str:
    if health_state == "RED":
        return "critical"
    if health_state == "PINK":
        return "high"
    if health_state == "BLOCKED":
        return "high"
    if health_state == "YELLOW":
        return "medium"
    return "low"