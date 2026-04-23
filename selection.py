from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class SelectionState:
    selected_node_id: Optional[str] = None
    selected_triad_id: Optional[str] = None


class SelectionController:
    def __init__(self, selection_state: SelectionState | None = None) -> None:
        self.selection_state = selection_state or SelectionState()

    def select_node(self, node_id: str) -> None:
        self.selection_state.selected_node_id = node_id
        self.selection_state.selected_triad_id = None

    def select_triad(self, triad_id: str) -> None:
        self.selection_state.selected_triad_id = triad_id
        self.selection_state.selected_node_id = None

    def clear_selection(self) -> None:
        self.selection_state.selected_node_id = None
        self.selection_state.selected_triad_id = None

    def get_selected_node_id(self, cycle) -> str:
        if self.selection_state.selected_node_id:
            return self.selection_state.selected_node_id

        active_node = cycle.get_active_node()
        if active_node is not None:
            return active_node.node_id

        return cycle.nodes[0].node_id

    def get_selected_triad_id(self, cycle) -> str:
        if self.selection_state.selected_triad_id:
            return self.selection_state.selected_triad_id

        return cycle.triad.triad_id