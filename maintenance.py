from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from models import Stage


@dataclass
class MaintenanceState:
    requested: bool = False
    active: bool = False
    pause_at_checkpoint: bool = False
    reason: Optional[str] = None
    selected_target_ref: Optional[str] = None


class MaintenanceController:
    def __init__(self, state: MaintenanceState | None = None) -> None:
        self.state = state or MaintenanceState()

    def request_maintenance(
        self,
        reason: str = "manual_request",
        selected_target_ref: Optional[str] = None,
    ) -> None:
        self.state.requested = True
        self.state.pause_at_checkpoint = True
        self.state.reason = reason
        self.state.selected_target_ref = selected_target_ref

    def should_pause_at_checkpoint(self, stage: Stage, is_safe_checkpoint: bool) -> bool:
        return self.state.pause_at_checkpoint and is_safe_checkpoint

    def activate_maintenance(self) -> None:
        self.state.active = True

    def clear_request(self) -> None:
        self.state.requested = False
        self.state.pause_at_checkpoint = False

    def resume_runtime(self) -> None:
        self.state.requested = False
        self.state.active = False
        self.state.pause_at_checkpoint = False
        self.state.reason = None
        self.state.selected_target_ref = None

    def get_status_label(self) -> str:
        if self.state.active:
            return "maintenance_active"
        if self.state.requested:
            return "maintenance_pending"
        return "normal_runtime"