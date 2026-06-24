from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from PyQt6.QtCore import QRect, QSize, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QBrush, QFont, QPainter, QPen
from PyQt6.QtWidgets import (
    QFrame,
    QLabel,
    QStyle,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)
from crankshaft_trace_registry import (
    CrankshaftTraceRegistry,
    get_latest_result_ref,
    get_latest_trace,
)

from objective_tree_demo_templates import build_default_novel_objective_tree


# ============================================================
# PROJECT CRANKSHAFT V5.41.3 / V5.43.3
# OBJECTIVE AGENT MAP PANEL
# ============================================================
#
# What this module does:
# - Provides the left Objective Agent Map panel for the PyQt6 shell.
# - Reads real ObjectiveTree node data.
# - Displays the hierarchy in a QTreeWidget.
# - Shows node label, agent/status badge, and current backbone stage text.
# - Shows clearer stage, blocking, pause, and result-ref visibility.
# - Emits a node_selected signal when the operator selects a node.
#
# Boundary:
# - Map panel only.
# - No runtime bridge calls.
# - No Step/Play/Pause wiring.
# - No diagnostic-panel ownership.
# - No live provider calls.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No RuntimeTask creation.
# - No AJ integration.
# - No organic growth.


CRANKSHAFT_UI_MAP_PANEL_VERSION = "v5_41_3_objective_agent_map_panel"


AGENT_STATUS_DORMANT = "dormant"
AGENT_STATUS_ACTIVE = "active"
AGENT_STATUS_READY = "ready"
AGENT_STATUS_BLOCKED = "blocked"
AGENT_STATUS_ERROR = "error"
AGENT_STATUS_NO_AGENT = "no_agent"


STATUS_BADGE_LABELS = {
    AGENT_STATUS_DORMANT: "dormant",
    AGENT_STATUS_ACTIVE: "active",
    AGENT_STATUS_READY: "ready",
    AGENT_STATUS_BLOCKED: "blocked",
    AGENT_STATUS_ERROR: "error",
    AGENT_STATUS_NO_AGENT: "(no agent)",
}


STATUS_BADGE_COLORS = {
    AGENT_STATUS_DORMANT: "#555566",
    AGENT_STATUS_ACTIVE: "#2E75B6",
    AGENT_STATUS_READY: "#27AE60",
    AGENT_STATUS_BLOCKED: "#E67E22",
    AGENT_STATUS_ERROR: "#C0392B",
    AGENT_STATUS_NO_AGENT: "#333333",
}

NODE_ID_ROLE = Qt.ItemDataRole.UserRole
AGENT_STATUS_ROLE = Qt.ItemDataRole.UserRole + 1
PHASE_TEXT_ROLE = Qt.ItemDataRole.UserRole + 2
STAGE_TEXT_ROLE = Qt.ItemDataRole.UserRole + 3
IS_ACTIVE_ROLE = Qt.ItemDataRole.UserRole + 4
DEPTH_ROLE = Qt.ItemDataRole.UserRole + 5
CONTEXT_PRESSURE_ROLE = Qt.ItemDataRole.UserRole + 6

CRANKSHAFT_CONTEXT_PRESSURE_CAP_CHARS: int = 2000


@dataclass(frozen=True)
class CrankshaftMapNodeRecord:
    node_id: str
    label: str
    depth: int
    parent_node_id: str
    child_count: int

    objective_status: str
    agent_status: str
    current_backbone_stage: str
    latest_result_ref: str
    blocking_state: str
    map_stage_display: str

    has_agent_state: bool
    is_blocked: bool = False
    is_paused: bool = False
    agent_id: str = ""
    role: str = ""

    context_chars: int = 0
    context_cap_chars: int = CRANKSHAFT_CONTEXT_PRESSURE_CAP_CHARS
    context_percent: int = 0
    context_display: str = "0%"
    context_source: str = "none"

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CrankshaftMapPanelReport:
    version: str
    built: bool

    tree_id: str
    tree_label: str
    root_node_id: str

    node_count: int
    rendered_node_count: int
    selected_node_id: str = ""

    uses_real_objective_tree_data: bool = True
    hierarchy_rendered: bool = True
    status_badges_rendered: bool = True
    node_selection_signal_available: bool = True
    stage_visibility_enhanced: bool = True
    blocking_visibility_enhanced: bool = True
    result_ref_visibility_enhanced: bool = True

    runtime_bridge_connected: bool = False
    diagnostic_panel_connected: bool = False
    run_controls_connected: bool = False

    # Protected boundaries.
    calls_live_provider: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    creates_runtime_tasks: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    node_records: list[CrankshaftMapNodeRecord] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_nodes_by_id(tree: Any) -> dict[str, Any]:
    nodes = getattr(tree, "nodes_by_id", {}) or {}

    if isinstance(nodes, dict):
        return nodes

    return {}


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _tree_label(tree: Any) -> str:
    return _clean_text(getattr(tree, "label", ""))


def _root_node_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "root_objective_node_id", ""))


def _node_id(node: Any) -> str:
    return _clean_text(getattr(node, "objective_node_id", ""))


def _node_label(node: Any) -> str:
    return _clean_text(getattr(node, "label", ""))


def _node_depth(node: Any) -> int:
    try:
        return max(0, int(getattr(node, "depth", 0)))
    except (TypeError, ValueError):
        return 0


def _node_status(node: Any) -> str:
    return _clean_text(getattr(node, "status", "")) or "unknown"


def _node_parent_id(node: Any) -> str:
    return _clean_text(getattr(node, "parent_objective_node_id", ""))


def _node_child_ids(node: Any) -> list[str]:
    return [
        _clean_text(child_id)
        for child_id in list(getattr(node, "child_objective_node_ids", []) or [])
        if _clean_text(child_id)
    ]


def _registry_state_for_node(registry: Any, node_id: str) -> Any:
    states_by_node_id = getattr(registry, "states_by_node_id", {}) or {}

    if not isinstance(states_by_node_id, dict):
        return None

    return states_by_node_id.get(node_id)


def _agent_status_for_node(registry: Any, node_id: str) -> str:
    state = _registry_state_for_node(registry, node_id)

    if state is None:
        return AGENT_STATUS_NO_AGENT

    status = _clean_text(getattr(state, "status", "")).lower()

    if status in STATUS_BADGE_COLORS:
        return status

    if status:
        return status

    return AGENT_STATUS_DORMANT


def _agent_id_for_node(registry: Any, node_id: str) -> str:
    state = _registry_state_for_node(registry, node_id)

    if state is None:
        return ""

    return _clean_text(getattr(state, "agent_id", ""))


def _agent_role_for_node(registry: Any, node_id: str) -> str:
    state = _registry_state_for_node(registry, node_id)

    if state is None:
        return ""

    return _clean_text(getattr(state, "role", ""))


def _latest_trace_for_node(
    latest_trace_by_node_id: Any,
    node_id: str,
    trace_registry: Any = None,
) -> Any:
    trace = None

    if trace_registry is not None:
        trace = get_latest_trace(trace_registry, node_id)

    if trace is None and isinstance(latest_trace_by_node_id, dict):
        trace = latest_trace_by_node_id.get(node_id)

    return trace


def _current_backbone_stage_from_trace(trace: Any) -> str:
    if trace is None:
        return "not started"

    stage = _clean_text(getattr(trace, "current_stage_name", ""))

    if stage:
        return stage

    step_type = _clean_text(getattr(trace, "selected_step_type", ""))

    if step_type:
        return step_type

    step_type = _clean_text(getattr(trace, "step_type", ""))

    if step_type:
        return step_type

    return "not started"


def _current_backbone_stage_for_node(
    latest_trace_by_node_id: Any,
    node_id: str,
    trace_registry: Any = None,
) -> str:
    trace = _latest_trace_for_node(
        latest_trace_by_node_id,
        node_id,
        trace_registry=trace_registry,
    )
    return _current_backbone_stage_from_trace(trace)


def _latest_result_ref_for_node(
    latest_trace_by_node_id: Any,
    node_id: str,
    trace_registry: Any = None,
) -> str:
    if trace_registry is not None:
        result_ref = get_latest_result_ref(trace_registry, node_id)

        if result_ref:
            return result_ref

    trace = _latest_trace_for_node(
        latest_trace_by_node_id,
        node_id,
        trace_registry=trace_registry,
    )

    if trace is None:
        return ""

    return (
        _clean_text(getattr(trace, "result_ref", ""))
        or _clean_text(getattr(trace, "last_result_ref", ""))
        or _clean_text(getattr(trace, "selected_result_ref", ""))
    )


def _blocking_flags_for_node(
    latest_trace_by_node_id: Any,
    node_id: str,
    trace_registry: Any = None,
) -> list[str]:
    trace = _latest_trace_for_node(
        latest_trace_by_node_id,
        node_id,
        trace_registry=trace_registry,
    )

    if trace is None:
        return []

    flags = getattr(trace, "blocking_flags", []) or []

    try:
        return [_clean_text(flag) for flag in list(flags) if _clean_text(flag)]
    except TypeError:
        return []


def _blocking_state_for_stage_and_flags(stage: str, blocking_flags: list[str]) -> str:
    cleaned_stage = _clean_text(stage)

    if blocking_flags:
        return "blocked"

    if cleaned_stage == "pause_report":
        return "paused"

    if cleaned_stage == "not started":
        return "not started"

    return "clear"


def _map_stage_display(
    *,
    stage: str,
    blocking_state: str,
    result_ref: str,
) -> str:
    cleaned_stage = _clean_text(stage) or "not started"
    cleaned_result_ref = _clean_text(result_ref)

    prefix = ""

    if blocking_state == "blocked":
        prefix = "BLOCKED — "
    elif blocking_state == "paused":
        prefix = "PAUSED — "

    display = f"{prefix}{cleaned_stage}"

    if cleaned_result_ref:
        display = f"{display} | result={cleaned_result_ref}"

    return display


def _stage_brush(blocking_state: str) -> QBrush:
    if blocking_state == "blocked":
        return QBrush(QColor(STATUS_BADGE_COLORS[AGENT_STATUS_BLOCKED]))

    if blocking_state == "paused":
        return QBrush(QColor("#6E56CF"))

    return QBrush(QColor("#2F3237"))


def _status_brush(agent_status: str) -> QBrush:
    color = STATUS_BADGE_COLORS.get(agent_status, STATUS_BADGE_COLORS[AGENT_STATUS_NO_AGENT])
    return QBrush(QColor(color))


def _status_label(agent_status: str) -> str:
    return STATUS_BADGE_LABELS.get(agent_status, agent_status or "(unknown)")

def _phase_label(record: CrankshaftMapNodeRecord) -> str:
    stage = record.current_backbone_stage or ""
    result = record.latest_result_ref or ""

    if record.is_blocked:
        return "blocked"

    if "answer_uphill" in stage or "synthesis" in result:
        return "↑ synthesizing"

    if "consume_uphill" in stage or "consume_uphill" in result:
        return "↑ consuming"

    if "route_child" in stage or "interpretation" in result or "proposal" in result:
        return "↓ routing"

    if "answer_child" in stage or "child_answer" in result:
        return "↓ answering"

    if "prerequisite" in stage or "readiness" in result:
        return "→ readiness"

    if record.agent_status == AGENT_STATUS_ACTIVE:
        return "active"

    if record.agent_status == AGENT_STATUS_DORMANT:
        return "dormant"

    return ""

def _phase_color(phase_text: str) -> str:
    if "↑" in phase_text:
        return "#27AE60"

    if "↓" in phase_text:
        return "#2E75B6"

    if "blocked" in phase_text:
        return "#E67E22"

    return "#888888"

def _phase_label_from_step_type(step_type: str) -> str:
    st = _clean_text(step_type)

    if "answer_uphill" in st or "consume_uphill" in st:
        return "↑ "

    if "route_child" in st or "answer_child" in st or "consume_child" in st:
        return "↓ "

    if "prerequisite" in st or "readiness" in st:
        return "→ "

    return ""


def _short_result(result_ref: str) -> str:
    r = _clean_text(result_ref)

    if "live_answer_synthesis" in r:
        return "synthesized"

    if "ready_uphill_answer_consumption" in r:
        return "consumed"

    if "readiness_rollup" in r:
        return "readiness done"

    if "route_execution" in r:
        return "route complete"

    if not r:
        return "not started"

    return r.replace("_result", "").replace("_", " ")[:30]


def _index_session_history(history: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    result: dict[str, list[dict[str, Any]]] = {}

    for entry in history:
        if not isinstance(entry, dict):
            continue

        node_id = _clean_text(entry.get("node_id", ""))

        if node_id:
            result.setdefault(node_id, []).append(entry)

    return result


def _safe_int(value: Any, default: int = 0) -> int:
    try:
        return int(value or default)
    except (TypeError, ValueError):
        return default


def _first_present(mapping: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in mapping and mapping.get(key) is not None:
            return mapping.get(key)

    return None


def _context_pressure_for_node(
    *,
    context_pressure_by_node_id: Optional[dict[str, Any]],
    node_id: str,
) -> dict[str, Any]:
    raw = {}

    if isinstance(context_pressure_by_node_id, dict):
        raw_value = context_pressure_by_node_id.get(node_id, {})

        if isinstance(raw_value, dict):
            raw = dict(raw_value)
        elif raw_value is not None:
            raw = {"chars": raw_value}

    cap_chars = _safe_int(
        _first_present(
            raw,
            "cap_chars",
            "context_cap_chars",
            "cap",
        ),
        CRANKSHAFT_CONTEXT_PRESSURE_CAP_CHARS,
    )

    if cap_chars <= 0:
        cap_chars = CRANKSHAFT_CONTEXT_PRESSURE_CAP_CHARS

    chars = _safe_int(
        _first_present(
            raw,
            "chars",
            "context_chars",
            "accumulated_chars",
            "v6_12_accumulated_chars",
        ),
        0,
    )

    explicit_percent = _first_present(
        raw,
        "percent",
        "context_percent",
        "pressure_percent",
    )
    ratio = _first_present(
        raw,
        "ratio",
        "pressure_ratio",
        "v6_12_pressure_ratio",
    )

    if explicit_percent is not None:
        percent = _safe_int(explicit_percent, 0)
    elif ratio is not None:
        try:
            percent = int(round(float(ratio) * 100))
        except (TypeError, ValueError):
            percent = int(round((chars / max(cap_chars, 1)) * 100))
    else:
        percent = int(round((chars / max(cap_chars, 1)) * 100))

    percent = max(0, min(100, percent))

    return {
        "chars": max(0, chars),
        "cap_chars": cap_chars,
        "percent": percent,
        "display": f"{percent}%",
        "source": _clean_text(raw.get("source", "")) or "none",
    }


def _context_pressure_color(percent: int) -> str:
    if percent >= 90:
        return "#C0392B"

    if percent >= 70:
        return "#E67E22"

    if percent >= 10:
        return "#27AE60"

    return "#888888"


class CrankshaftNodeRowDelegate(QStyledItemDelegate):
    """
    Paints only the node label column as a compact card accent.

    V5.58c fallback:
    - keep the left accent bar and dark row background
    - keep active node bold
    - let Agent / Stage / Phase columns render normally again
    """

    ACCENT_COLORS = {
        AGENT_STATUS_ACTIVE: "#2E75B6",
        AGENT_STATUS_READY: "#27AE60",
        AGENT_STATUS_DORMANT: "#4A4A5A",
        AGENT_STATUS_BLOCKED: "#E67E22",
        AGENT_STATUS_ERROR: "#C0392B",
        AGENT_STATUS_NO_AGENT: "#2A2A3A",
    }

    def paint(
        self,
        painter: QPainter,
        option: QStyleOptionViewItem,
        index,
    ) -> None:
        if index.column() != 0:
            super().paint(painter, option, index)
            return

        painter.save()

        is_selected = bool(option.state & QStyle.StateFlag.State_Selected)
        is_active = bool(index.data(IS_ACTIVE_ROLE))
        agent_status = index.data(AGENT_STATUS_ROLE) or AGENT_STATUS_NO_AGENT

        bg_color = QColor("#1E1E2E") if not is_selected else QColor("#2A3A5A")
        painter.fillRect(option.rect, QBrush(bg_color))

        accent_color = self.ACCENT_COLORS.get(
            agent_status,
            self.ACCENT_COLORS[AGENT_STATUS_NO_AGENT],
        )

        depth = index.data(DEPTH_ROLE) or 0

        try:
            depth = max(0, int(depth))
        except (TypeError, ValueError):
            depth = 0

        base_color = QColor(accent_color)

        if depth > 0:
            h, s, v, a = base_color.getHsvF()
            v = min(1.0, v + depth * 0.08)
            base_color.setHsvF(h, s, v, a)

        bar_rect = QRect(
            option.rect.left(),
            option.rect.top() + 2,
            4,
            option.rect.height() - 4,
        )
        painter.fillRect(bar_rect, QBrush(base_color))

        font = QFont("Segoe UI", 9)
        font.setBold(is_active)
        painter.setFont(font)
        painter.setPen(QPen(QColor("#E0E0F0")))

        label_rect = QRect(
            option.rect.left() + 12,
            option.rect.top(),
            option.rect.width() - 16,
            option.rect.height(),
        )
        painter.drawText(
            label_rect,
            Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
            index.data(Qt.ItemDataRole.DisplayRole) or "",
        )

        painter.restore()

    def sizeHint(self, option: QStyleOptionViewItem, index) -> QSize:
        return QSize(option.rect.width(), 28)
    

def build_map_node_records(
    *,
    tree: Any,
    registry: Any = None,
    latest_trace_by_node_id: Optional[dict[str, Any]] = None,
    trace_registry: Optional[CrankshaftTraceRegistry] = None,
    session_history_by_node_id: Optional[dict[str, list[dict[str, Any]]]] = None,
    active_node_id: str = "",
    context_pressure_by_node_id: Optional[dict[str, Any]] = None,
) -> list[CrankshaftMapNodeRecord]:
    records: list[CrankshaftMapNodeRecord] = []
    session_history_by_node_id = dict(session_history_by_node_id or {})
    active_node_id = _clean_text(active_node_id)

    for node in _tree_nodes_by_id(tree).values():
        node_id = _node_id(node)
        agent_status = _agent_status_for_node(registry, node_id)

        current_stage = _current_backbone_stage_for_node(
            latest_trace_by_node_id,
            node_id,
            trace_registry=trace_registry,
        )
        latest_result_ref = _latest_result_ref_for_node(
            latest_trace_by_node_id,
            node_id,
            trace_registry=trace_registry,
        )
        blocking_flags = _blocking_flags_for_node(
            latest_trace_by_node_id,
            node_id,
            trace_registry=trace_registry,
        )
        blocking_state = _blocking_state_for_stage_and_flags(
            current_stage,
            blocking_flags,
        )

        map_stage_display = _map_stage_display(
            stage=current_stage,
            blocking_state=blocking_state,
            result_ref=latest_result_ref,
        )

        node_history = session_history_by_node_id.get(node_id, [])

        if node_history:
            last_entry = node_history[-1]
            last_result = _clean_text(last_entry.get("result_ref", ""))
            step_type = _clean_text(last_entry.get("step_type", ""))

            if step_type:
                current_stage = step_type

            if last_result:
                latest_result_ref = last_result

            prefix = _phase_label_from_step_type(step_type)
            map_stage_display = f"{prefix}{_short_result(last_result)}"

            if "synthesis" in last_result or "uphill" in last_result:
                agent_status = AGENT_STATUS_READY
            elif agent_status == AGENT_STATUS_NO_AGENT:
                agent_status = AGENT_STATUS_DORMANT

        if blocking_state == "blocked":
            agent_status = AGENT_STATUS_BLOCKED
        elif active_node_id and node_id == active_node_id:
            agent_status = AGENT_STATUS_ACTIVE

        context_pressure = _context_pressure_for_node(
            context_pressure_by_node_id=context_pressure_by_node_id,
            node_id=node_id,
        )

        records.append(
            CrankshaftMapNodeRecord(
                node_id=node_id,
                label=_node_label(node),
                depth=_node_depth(node),
                parent_node_id=_node_parent_id(node),
                child_count=len(_node_child_ids(node)),
                objective_status=_node_status(node),
                agent_status=agent_status,
                current_backbone_stage=current_stage,
                latest_result_ref=latest_result_ref,
                blocking_state=blocking_state,
                map_stage_display=map_stage_display,
                has_agent_state=_registry_state_for_node(registry, node_id) is not None,
                is_blocked=blocking_state == "blocked",
                is_paused=blocking_state == "paused",
                agent_id=_agent_id_for_node(registry, node_id),
                role=_agent_role_for_node(registry, node_id),
                context_chars=context_pressure["chars"],
                context_cap_chars=context_pressure["cap_chars"],
                context_percent=context_pressure["percent"],
                context_display=context_pressure["display"],
                context_source=context_pressure["source"],
                blocking_flags=blocking_flags,
            )
        )

    return records

class CrankshaftObjectiveAgentMapPanel(QFrame):
    node_selected = pyqtSignal(str)

    def __init__(
        self,
        *,
        tree: Any = None,
        registry: Any = None,
        latest_trace_by_node_id: Optional[dict[str, Any]] = None,
        trace_registry: Optional[CrankshaftTraceRegistry] = None,
        context_pressure_by_node_id: Optional[dict[str, Any]] = None,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("crankshaft_map_panel")
        self.setMinimumWidth(320)

        self.tree = tree or build_default_novel_objective_tree()
        self.registry = registry
        self.latest_trace_by_node_id = dict(latest_trace_by_node_id or {})
        self.trace_registry = trace_registry
        self.selected_node_id = ""
        self.active_node_id = ""
        self.cycle_count: int = 0
        self.session_history_by_node_id: dict[str, list[dict[str, Any]]] = {}
        self.context_pressure_by_node_id: dict[str, Any] = dict(
            context_pressure_by_node_id or {}
        )

        layout = QVBoxLayout()
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        self.heading_label = QLabel("Objective Agent Map")
        self.heading_label.setObjectName("crankshaft_map_heading_label")

        self.summary_label = QLabel("")
        self.summary_label.setObjectName("crankshaft_map_summary_label")

        self.tree_widget = QTreeWidget()
        self.tree_widget.setObjectName("crankshaft_objective_agent_tree")
        self.tree_widget.setColumnCount(5)
        self.tree_widget.setHeaderLabels(["Node", "Agent", "Context", "Stage", "Phase"])

        self._row_delegate = CrankshaftNodeRowDelegate(self.tree_widget)
        self.tree_widget.setItemDelegate(self._row_delegate)
        self.tree_widget.setUniformRowHeights(True)
        self.tree_widget.setHeaderHidden(False)
        self.tree_widget.setStyleSheet(
            "QTreeWidget { background: #1A1A2E; border: none; }"
            "QTreeWidget::item { border-bottom: 1px solid #2A2A3A; }"
        )

        self.tree_widget.itemSelectionChanged.connect(self._emit_selected_node)

        layout.addWidget(self.heading_label)
        layout.addWidget(self.summary_label)
        layout.addWidget(self.tree_widget)

        self.setLayout(layout)

        self.refresh_from_sources()

    def refresh_from_sources(
        self,
        *,
        tree: Any = None,
        registry: Any = None,
        latest_trace_by_node_id: Optional[dict[str, Any]] = None,
        trace_registry: Optional[CrankshaftTraceRegistry] = None,
        active_node_id: str = "",
        session_history: Optional[list[dict[str, Any]]] = None,
        cycle_count: int = 0,
        context_pressure_by_node_id: Optional[dict[str, Any]] = None,
    ) -> None:
        if tree is not None:
            self.tree = tree

        if registry is not None:
            self.registry = registry

        if latest_trace_by_node_id is not None:
            self.latest_trace_by_node_id = dict(latest_trace_by_node_id)

        if trace_registry is not None:
            self.trace_registry = trace_registry

        self.active_node_id = _clean_text(active_node_id)

        try:
            self.cycle_count = max(0, int(cycle_count))
        except (TypeError, ValueError):
            self.cycle_count = 0

        self.session_history_by_node_id = _index_session_history(
            list(session_history or [])
        )

        if context_pressure_by_node_id is not None:
            self.context_pressure_by_node_id = dict(context_pressure_by_node_id)

        self._render_tree()

    def _render_tree(self) -> None:
        self.tree_widget.clear()

        nodes = _tree_nodes_by_id(self.tree)
        records_by_node_id = {
            record.node_id: record
            for record in build_map_node_records(
                tree=self.tree,
                registry=self.registry,
                latest_trace_by_node_id=self.latest_trace_by_node_id,
                trace_registry=self.trace_registry,
                session_history_by_node_id=self.session_history_by_node_id,
                active_node_id=self.active_node_id,
                context_pressure_by_node_id=self.context_pressure_by_node_id,
            )
        }

        items_by_node_id: dict[str, QTreeWidgetItem] = {}

        sorted_nodes = sorted(
            nodes.values(),
            key=lambda node: (_node_depth(node), _node_label(node), _node_id(node)),
        )

        for node in sorted_nodes:
            node_id = _node_id(node)
            record = records_by_node_id[node_id]

            phase_text = _phase_label(record)

            item = QTreeWidgetItem(
                [
                    record.label,
                    _status_label(record.agent_status),
                    record.context_display,
                    record.map_stage_display,
                    phase_text,
                ]
            )
            item.setData(0, NODE_ID_ROLE, node_id)
            item.setData(0, AGENT_STATUS_ROLE, record.agent_status)
            item.setData(0, DEPTH_ROLE, record.depth)
            item.setData(0, IS_ACTIVE_ROLE, node_id == self.active_node_id)
            item.setToolTip(0, f"{record.label}\n{node_id}")
            item.setToolTip(1, f"Agent status: {_status_label(record.agent_status)}")
            item.setToolTip(
                2,
                "Context pressure: "
                f"{record.context_display}\n"
                f"Chars: {record.context_chars}/{record.context_cap_chars}\n"
                f"Source: {record.context_source}",
            )
            item.setToolTip(
                3,
                "Current backbone stage: "
                f"{record.current_backbone_stage}\n"
                f"Blocking state: {record.blocking_state}\n"
                f"Latest result ref: {record.latest_result_ref or 'none'}\n"
                f"Blocking flags: {', '.join(record.blocking_flags) if record.blocking_flags else 'none'}",
            )
            item.setToolTip(
                4,
                f"Phase: {phase_text or 'none'}",
            )
            item.setBackground(1, _status_brush(record.agent_status))
            item.setForeground(
                2,
                QBrush(QColor(_context_pressure_color(record.context_percent))),
            )
            item.setBackground(3, _stage_brush(record.blocking_state))
            item.setForeground(4, QBrush(QColor(_phase_color(phase_text))))

            if node_id == self.active_node_id:
                font = item.font(0)
                font.setBold(True)
                item.setFont(0, font)
                item.setFont(1, font)
                item.setFont(2, font)
                item.setFont(3, font)
                item.setFont(4, font)

            items_by_node_id[node_id] = item

            parent_id = record.parent_node_id

            if parent_id and parent_id in items_by_node_id:
                items_by_node_id[parent_id].addChild(item)
            else:
                self.tree_widget.addTopLevelItem(item)

        self.tree_widget.expandAll()
        self.tree_widget.setColumnWidth(0, 280)
        self.tree_widget.setColumnWidth(1, 78)
        self.tree_widget.setColumnWidth(2, 72)
        self.tree_widget.setColumnWidth(3, 190)
        self.tree_widget.setColumnWidth(4, 130)

        cycle_str = (
            f" | Cycle {self.cycle_count}"
            if self.cycle_count > 0
            else ""
        )

        self.summary_label.setText(
            f"Tree: {_tree_label(self.tree) or 'Untitled'} | "
            f"Nodes: {len(nodes)} | "
            f"Selected: {self.selected_node_id or 'none'}"
            f"{cycle_str}"
        )

    def _emit_selected_node(self) -> None:
        selected_items = self.tree_widget.selectedItems()

        if not selected_items:
            return

        node_id = _clean_text(
            selected_items[0].data(0, NODE_ID_ROLE)
        )

        if not node_id:
            return

        self.selected_node_id = node_id
        cycle_str = (
            f" | Cycle {self.cycle_count}"
            if self.cycle_count > 0
            else ""
        )

        self.summary_label.setText(
            f"Tree: {_tree_label(self.tree) or 'Untitled'} | "
            f"Nodes: {len(_tree_nodes_by_id(self.tree))} | "
            f"Selected: {node_id}"
            f"{cycle_str}"
        )
        self.node_selected.emit(node_id)

    def inspect_panel(self) -> CrankshaftMapPanelReport:
        node_records = build_map_node_records(
            tree=self.tree,
            registry=self.registry,
            latest_trace_by_node_id=self.latest_trace_by_node_id,
            trace_registry=self.trace_registry,
            session_history_by_node_id=self.session_history_by_node_id,
            active_node_id=self.active_node_id,
        )

        tree_id = _tree_id(self.tree)
        root_node_id = _root_node_id(self.tree)
        nodes = _tree_nodes_by_id(self.tree)

        blocking_flags: list[str] = []

        if not tree_id:
            blocking_flags.append("missing_tree_id")

        if not root_node_id:
            blocking_flags.append("missing_root_node_id")

        if not nodes:
            blocking_flags.append("missing_objective_tree_nodes")

        if self.tree_widget.topLevelItemCount() <= 0:
            blocking_flags.append("map_tree_rendered_no_top_level_items")

        rendered_node_count = self._count_rendered_items()

        if rendered_node_count != len(nodes):
            blocking_flags.append("rendered_node_count_does_not_match_tree_node_count")

        return CrankshaftMapPanelReport(
            version=CRANKSHAFT_UI_MAP_PANEL_VERSION,
            built=not blocking_flags,
            tree_id=tree_id,
            tree_label=_tree_label(self.tree),
            root_node_id=root_node_id,
            node_count=len(nodes),
            rendered_node_count=rendered_node_count,
            selected_node_id=self.selected_node_id,
            uses_real_objective_tree_data=True,
            hierarchy_rendered=True,
            status_badges_rendered=True,
            node_selection_signal_available=True,
            stage_visibility_enhanced=True,
            blocking_visibility_enhanced=True,
            result_ref_visibility_enhanced=True,
            runtime_bridge_connected=False,
            diagnostic_panel_connected=False,
            run_controls_connected=False,
            calls_live_provider=False,
            mutates_runtime_topology=False,
            mutates_objective_tree_structure=False,
            creates_runtime_tasks=False,
            routes_or_controls_judgment=False,
            organic_growth_enabled=False,
            node_records=node_records,
            blocking_flags=blocking_flags,
            metadata={
                "v5_41_slice": "V5.41.3",
                "v5_43_slice": "V5.43.3",
                "next_milestone": "V5.43.4 Top Bar Step Counter",
            },
        )

    def _count_rendered_items(self) -> int:
        def count_item(item: QTreeWidgetItem) -> int:
            total = 1

            for index in range(item.childCount()):
                total += count_item(item.child(index))

            return total

        total = 0

        for index in range(self.tree_widget.topLevelItemCount()):
            total += count_item(self.tree_widget.topLevelItem(index))

        return total


def validate_crankshaft_map_panel_report(
    report: Optional[CrankshaftMapPanelReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_crankshaft_map_panel_report"]

    if report.version != CRANKSHAFT_UI_MAP_PANEL_VERSION:
        blockers.append("invalid_crankshaft_map_panel_version")

    if not report.built:
        blockers.append("crankshaft_map_panel_not_built")

    required_true_flags = {
        "uses_real_objective_tree_data": report.uses_real_objective_tree_data,
        "hierarchy_rendered": report.hierarchy_rendered,
        "status_badges_rendered": report.status_badges_rendered,
        "node_selection_signal_available": report.node_selection_signal_available,
        "stage_visibility_enhanced": report.stage_visibility_enhanced,
        "blocking_visibility_enhanced": report.blocking_visibility_enhanced,
        "result_ref_visibility_enhanced": report.result_ref_visibility_enhanced,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"crankshaft_map_panel_requires_{flag_name}")

    forbidden_true_flags = {
        "runtime_bridge_connected": report.runtime_bridge_connected,
        "diagnostic_panel_connected": report.diagnostic_panel_connected,
        "run_controls_connected": report.run_controls_connected,
        "calls_live_provider": report.calls_live_provider,
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"crankshaft_map_panel_may_not_{flag_name}")

    if report.node_count <= 0:
        blockers.append("crankshaft_map_panel_requires_nodes")

    if report.rendered_node_count != report.node_count:
        blockers.append("crankshaft_map_panel_rendered_node_count_mismatch")

    blockers.extend(report.blocking_flags)

    return blockers