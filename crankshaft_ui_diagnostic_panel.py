from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFrame,
    QFormLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)
from crankshaft_trace_registry import (
    CrankshaftTraceRegistry,
    get_latest_result_ref,
    get_latest_trace,
)
from crankshaft_runtime_history import (
    CrankshaftRuntimeHistoryEntry,
    CrankshaftRuntimeHistoryState,
)
from crankshaft_canopy_tree import flatten_canopy_sequence


# ============================================================
# PROJECT CRANKSHAFT V5.41.4 / V5.43.2 / V5.45.7 / V5.46.1
# NODE DIAGNOSTIC PANEL + RUNTIME HISTORY LIST + READABLE LIVE CALL SECTION
# ============================================================
#
# What this module does:
# - Provides the right-side selected-node diagnostic panel.
# - Reads real ObjectiveTree node data for the selected node.
# - Reads ObjectiveAgentState fields when a registry state exists.
# - Reads workflow/trace/result fields when supplied.
# - Shows a session-only runtime history list.
# - Clicking a runtime history entry shows its step detail in the diagnostic fields.
#
# V5.43.2 runtime history boundary:
# - UI/session history only.
# - Read-only.
# - No runtime bridge calls.
# - No Step/Play/Pause ownership.
# - No persistent history storage.
# - No live provider calls.
# - No parent/root completion logic.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No RuntimeTask creation.
# - No AJ integration.
# - No organic growth.


CRANKSHAFT_UI_DIAGNOSTIC_PANEL_VERSION = (
    "v5_46_1_node_diagnostic_panel_readable_live_call_section"
)


@dataclass(frozen=True)
class CrankshaftNodeDiagnosticSnapshot:
    node_id: str
    node_label: str
    parent_node_id: str
    depth: int
    objective_status: str
    child_count: int

    agent_id: str
    agent_status: str
    agent_role: str
    readiness: str
    has_agent_state: bool

    current_stage: str
    last_result_ref: str
    last_trace_record: str
    pending_prerequisite_count: int
    blocking_flags: list[str]
    last_parent_consumption_ref: str

    source_fields_present: list[str] = field(default_factory=list)

    live_call_decision_point: str = ""
    live_call_status: str = ""
    live_call_prompt: str = ""
    live_call_raw_response: str = ""
    live_call_parsed_output: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CrankshaftDiagnosticPanelReport:
    version: str
    built: bool

    selected_node_id: str = ""
    selected_node_found: bool = False
    fields_rendered: bool = False
    reads_real_objective_tree_node: bool = False
    reads_registry_when_available: bool = True
    reads_runtime_trace_when_available: bool = True
    read_only: bool = True

    runtime_history_present: bool = True
    runtime_history_entry_count: int = 0
    runtime_history_session_only: bool = True

    live_call_section_present: bool = True
    live_call_fields_rendered: bool = True
    reads_live_call_metadata_when_available: bool = True

    diagnostic_text_wrapping_enabled: bool = True
    live_call_raw_response_truncates_long_text: bool = True
    live_call_empty_placeholder_visible: bool = True

    runtime_bridge_connected: bool = False
    run_controls_connected: bool = False

    # Protected boundaries.
    calls_live_provider: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    creates_runtime_tasks: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False
    persists_runtime_history: bool = False

    snapshot: Optional[CrankshaftNodeDiagnosticSnapshot] = None
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.snapshot is not None:
            payload["snapshot"] = self.snapshot.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()

LIVE_CALL_EMPTY_PLACEHOLDER = "No live call recorded for this node."
LIVE_CALL_RAW_RESPONSE_MAX_CHARS = 500
CANOPY_NODE_SELECTION_PREFIX = "canopy::"
CANOPY_PROSE_TYPE_TAG = "canopy_prose"


def _has_live_call_value(value: Any) -> bool:
    cleaned = _clean_text(value)

    return bool(cleaned and cleaned not in {"none", "—", LIVE_CALL_EMPTY_PLACEHOLDER})


def _truncate_live_raw_response(value: Any) -> str:
    cleaned = _clean_text(value)

    if not cleaned or cleaned == "none":
        return LIVE_CALL_EMPTY_PLACEHOLDER

    if len(cleaned) <= LIVE_CALL_RAW_RESPONSE_MAX_CHARS:
        return cleaned

    return (
        cleaned[:LIVE_CALL_RAW_RESPONSE_MAX_CHARS]
        + "\n[truncated after 500 characters]"
    )


def _soft_wrap_long_tokens(value: Any) -> str:
    """
    Make long diagnostic strings easier for QLabel word wrapping.

    This is display-only. It does not mutate stored runtime metadata.
    """

    cleaned = _clean_text(value)

    if not cleaned:
        return "—"

    return (
        cleaned.replace(",", ", ")
        .replace("|", " | ")
        .replace(";", "; ")
        .replace("/", "/ ")
        .replace("\\", "\\ ")
        .replace("_", "_\u200b")
    )


def _format_diagnostic_display_value(field_key: str, value: Any) -> str:
    if field_key == "live_call_raw_response":
        return _soft_wrap_long_tokens(_truncate_live_raw_response(value))

    if field_key in {
        "live_call_decision_point",
        "live_call_status",
        "source_fields_present",
    }:
        if field_key.startswith("live_call_") and not _has_live_call_value(value):
            return LIVE_CALL_EMPTY_PLACEHOLDER

        return _clean_text(value)

    if field_key.startswith("live_call_"):
        if not _has_live_call_value(value):
            return LIVE_CALL_EMPTY_PLACEHOLDER

        return _soft_wrap_long_tokens(value)

    if field_key == "blocking_flags":
        return _soft_wrap_long_tokens(value)

    return _soft_wrap_long_tokens(value)

def _dict_value(payload: Any, key: str, default: Any = "") -> Any:
    if not isinstance(payload, dict):
        return default

    return payload.get(key, default)


def _nested_dict_value(payload: Any, *keys: str, default: Any = "") -> Any:
    current = payload

    for key in keys:
        if not isinstance(current, dict):
            return default

        current = current.get(key)

    if current is None:
        return default

    return current


def _metadata_dict(source: Any) -> dict[str, Any]:
    metadata = getattr(source, "metadata", {}) or {}

    if isinstance(source, dict):
        metadata = source.get("metadata", {}) or {}

    if isinstance(metadata, dict):
        return dict(metadata)

    return {}


def _live_call_fields_from_metadata(metadata: Any) -> dict[str, str]:
    if not isinstance(metadata, dict):
        metadata = {}

    prompt_record = _dict_value(metadata, "prompt_record", {}) or {}
    prompt_build_result = _dict_value(metadata, "prompt_build_result", {}) or {}
    provider_result = _dict_value(metadata, "provider_result", {}) or {}
    provider_bridge_result = _dict_value(metadata, "provider_bridge_result", {}) or {}
    parsed_output = _dict_value(metadata, "parsed_output", {}) or {}

    decision_point = (
        _clean_text(metadata.get("v5_45_decision_point"))
        or _clean_text(_nested_dict_value(prompt_record, "prompt_type"))
        or "none"
    )

    parse_status = (
        _clean_text(_nested_dict_value(parsed_output, "parse_status"))
        or _clean_text(_nested_dict_value(provider_bridge_result, "status"))
        or _clean_text(_nested_dict_value(provider_result, "status"))
        or "none"
    )

    prompt_text = (
        _clean_text(_nested_dict_value(prompt_record, "prompt_text"))
        or _clean_text(_nested_dict_value(prompt_build_result, "prompt_text"))
        or "none"
    )

    raw_response = (
        _clean_text(_nested_dict_value(provider_result, "raw_output"))
        or _clean_text(_nested_dict_value(provider_result, "text"))
        or _clean_text(_nested_dict_value(provider_result, "response_text"))
        or _clean_text(_nested_dict_value(provider_bridge_result, "response_text"))
        or "none"
    )

    parsed_text = (
        _clean_text(_nested_dict_value(parsed_output, "parsed_text"))
        or _clean_text(metadata.get("parsed_leaf_output"))
        or _clean_text(metadata.get("objective_interpretation"))
        or _clean_text(metadata.get("child_proposal"))
        or _clean_text(metadata.get("answer_synthesis"))
        or "none"
    )

    return {
        "live_call_decision_point": decision_point,
        "live_call_status": parse_status,
        "live_call_prompt": prompt_text,
        "live_call_raw_response": raw_response,
        "live_call_parsed_output": parsed_text,
    }


def _live_call_fields_from_trace(trace: Any) -> dict[str, str]:
    return _live_call_fields_from_metadata(_metadata_dict(trace))


def _live_call_fields_from_history_entry(
    entry: CrankshaftRuntimeHistoryEntry,
) -> dict[str, str]:
    return _live_call_fields_from_metadata(_metadata_dict(entry))

def _is_canopy_selection_id(node_id: str) -> bool:
    return _clean_text(node_id).startswith(CANOPY_NODE_SELECTION_PREFIX)


def _canopy_node_id_from_selection(node_id: str) -> str:
    cleaned = _clean_text(node_id)

    if not cleaned.startswith(CANOPY_NODE_SELECTION_PREFIX):
        return cleaned

    return cleaned[len(CANOPY_NODE_SELECTION_PREFIX):]


def _latest_active_canopy_commitment_for_node(
    *,
    trunk_store: Any,
    node_id: str,
) -> Any:
    if trunk_store is None:
        return None

    try:
        commitments = list(trunk_store.read_all())
    except Exception:
        return None

    candidates = []

    for commitment in commitments:
        if _clean_text(getattr(commitment, "type_tag", "")) != CANOPY_PROSE_TYPE_TAG:
            continue

        if _clean_text(getattr(commitment, "superseded_by", "")):
            continue

        if _clean_text(getattr(commitment, "node_key", "")) != node_id:
            continue

        candidates.append(commitment)

    if not candidates:
        return None

    candidates.sort(
        key=lambda commitment: (
            _safe_int(getattr(commitment, "cycle", -1), -1),
            _clean_text(getattr(commitment, "commitment_id", "")),
        )
    )

    return candidates[-1]


def _safe_int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _canopy_node_depth(canopy_tree: Any, node: Any) -> int:
    depth = 0
    current = node
    visited_node_ids: set[str] = set()

    while _clean_text(getattr(current, "parent_id", "")):
        current_id = _clean_text(getattr(current, "node_id", ""))

        if current_id in visited_node_ids:
            return depth

        visited_node_ids.add(current_id)
        parent = canopy_tree.get_node(getattr(current, "parent_id", ""))

        if parent is None:
            return depth

        current = parent
        depth += 1

    return depth


def _canopy_global_sequence_index(
    *,
    canopy_tree: Any,
    node_id: str,
) -> int:
    try:
        flattened = flatten_canopy_sequence(canopy_tree)
    except Exception:
        return -1

    for global_index, node in enumerate(flattened):
        if _clean_text(getattr(node, "node_id", "")) == node_id:
            return global_index

    return -1

def _tree_nodes_by_id(tree: Any) -> dict[str, Any]:
    nodes = getattr(tree, "nodes_by_id", {}) or {}

    if isinstance(nodes, dict):
        return nodes

    return {}


def _node_id(node: Any) -> str:
    return _clean_text(getattr(node, "objective_node_id", ""))


def _node_label(node: Any) -> str:
    return _clean_text(getattr(node, "label", ""))


def _node_parent_id(node: Any) -> str:
    return _clean_text(getattr(node, "parent_objective_node_id", ""))


def _node_depth(node: Any) -> int:
    try:
        return max(0, int(getattr(node, "depth", 0)))
    except (TypeError, ValueError):
        return 0


def _node_status(node: Any) -> str:
    return _clean_text(getattr(node, "status", "")) or "unknown"


def _node_child_count(node: Any) -> int:
    return len(list(getattr(node, "child_objective_node_ids", []) or []))


def _registry_state_for_node(registry: Any, node_id: str) -> Any:
    states_by_node_id = getattr(registry, "states_by_node_id", {}) or {}

    if not isinstance(states_by_node_id, dict):
        return None

    return states_by_node_id.get(node_id)


def _agent_text(state: Any, field_name: str, default: str = "") -> str:
    if state is None:
        return default

    return _clean_text(getattr(state, field_name, default))


def _readiness_text(state: Any) -> str:
    if state is None:
        return "no agent state"

    readiness = _clean_text(getattr(state, "readiness", ""))

    if readiness:
        return readiness

    status = _clean_text(getattr(state, "status", ""))

    if status:
        return status

    return "unknown"


def _workflow_pending_prerequisite_count(workflow: Any) -> int:
    if workflow is None:
        return 0

    pending = getattr(workflow, "pending_prerequisite_count", None)

    if pending is not None:
        try:
            return max(0, int(pending))
        except (TypeError, ValueError):
            return 0

    required = getattr(workflow, "required_prerequisite_count", 0)
    complete = getattr(workflow, "complete_prerequisite_count", 0)

    try:
        return max(0, int(required or 0) - int(complete or 0))
    except (TypeError, ValueError):
        return 0


def _latest_trace_for_node(
    latest_trace_by_node_id: Any,
    node_id: str,
    trace_registry: Any = None,
) -> Any:
    if trace_registry is not None:
        trace = get_latest_trace(trace_registry, node_id)

        if trace is not None:
            return trace

    if not isinstance(latest_trace_by_node_id, dict):
        return None

    return latest_trace_by_node_id.get(node_id)


def _trace_current_stage(trace: Any) -> str:
    if trace is None:
        return "not started"

    current_stage = _clean_text(getattr(trace, "current_stage_name", ""))

    if current_stage:
        return current_stage

    selected_step_type = _clean_text(getattr(trace, "selected_step_type", ""))

    if selected_step_type:
        return selected_step_type

    step_type = _clean_text(getattr(trace, "step_type", ""))

    if step_type:
        return step_type

    return "not started"


def _trace_record_label(trace: Any) -> str:
    if trace is None:
        return "none"

    trace_id = _clean_text(getattr(trace, "trace_id", ""))
    step_type = _clean_text(getattr(trace, "selected_step_type", "")) or _clean_text(
        getattr(trace, "step_type", "")
    )
    summary = _clean_text(getattr(trace, "result_summary", ""))

    parts = [part for part in [trace_id, step_type, summary] if part]

    if not parts:
        return "available trace record"

    return " | ".join(parts)


def _trace_result_ref(
    trace: Any,
    node_id: str = "",
    trace_registry: Any = None,
) -> str:
    if trace_registry is not None and _clean_text(node_id):
        result_ref = get_latest_result_ref(trace_registry, node_id)

        if result_ref:
            return result_ref

    if trace is None:
        return ""

    return _clean_text(getattr(trace, "result_ref", ""))


def _trace_blocking_flags(trace: Any) -> list[str]:
    if trace is None:
        return []

    flags = getattr(trace, "blocking_flags", []) or []

    try:
        return [_clean_text(flag) for flag in list(flags) if _clean_text(flag)]
    except TypeError:
        return []


def _last_parent_consumption_ref(
    latest_parent_consumption_by_node_id: Any,
    node_id: str,
) -> str:
    if not isinstance(latest_parent_consumption_by_node_id, dict):
        return ""

    record = latest_parent_consumption_by_node_id.get(node_id)

    if record is None:
        return ""

    return (
        _clean_text(getattr(record, "consumption_ref", ""))
        or _clean_text(getattr(record, "consumption_record_id", ""))
        or _clean_text(getattr(record, "record_id", ""))
    )


def _history_entry_display_text(entry: CrankshaftRuntimeHistoryEntry) -> str:
    return entry.to_display_text()


def build_node_diagnostic_snapshot(
    *,
    tree: Any,
    node_id: str,
    registry: Any = None,
    workflow: Any = None,
    latest_trace_by_node_id: Optional[dict[str, Any]] = None,
    trace_registry: Optional[CrankshaftTraceRegistry] = None,
    latest_parent_consumption_by_node_id: Optional[dict[str, Any]] = None,
) -> Optional[CrankshaftNodeDiagnosticSnapshot]:
    cleaned_node_id = _clean_text(node_id)
    nodes = _tree_nodes_by_id(tree)

    if not cleaned_node_id or cleaned_node_id not in nodes:
        return None

    node = nodes[cleaned_node_id]
    state = _registry_state_for_node(registry, cleaned_node_id)
    trace = _latest_trace_for_node(
        latest_trace_by_node_id,
        cleaned_node_id,
        trace_registry=trace_registry,
    )

    source_fields_present: list[str] = ["objective_tree_node"]

    if state is not None:
        source_fields_present.append("objective_agent_state")

    if workflow is not None:
        source_fields_present.append("workflow")

    if trace is not None:
        source_fields_present.append("runtime_trace")

    live_call_fields = _live_call_fields_from_trace(trace)

    if live_call_fields.get("live_call_decision_point") not in ["", "none"]:
        source_fields_present.append("live_call_metadata")

    parent_consumption_ref = _last_parent_consumption_ref(
        latest_parent_consumption_by_node_id,
        cleaned_node_id,
    )

    if parent_consumption_ref:
        source_fields_present.append("parent_consumption_record")

    return CrankshaftNodeDiagnosticSnapshot(
        node_id=cleaned_node_id,
        node_label=_node_label(node),
        parent_node_id=_node_parent_id(node),
        depth=_node_depth(node),
        objective_status=_node_status(node),
        child_count=_node_child_count(node),
        agent_id=_agent_text(state, "agent_id"),
        agent_status=_agent_text(state, "status", "no agent"),
        agent_role=_agent_text(state, "role", "none"),
        readiness=_readiness_text(state),
        has_agent_state=state is not None,
        current_stage=_trace_current_stage(trace),
        last_result_ref=_trace_result_ref(
            trace,
            node_id=cleaned_node_id,
            trace_registry=trace_registry,
        ) or "none",
        last_trace_record=_trace_record_label(trace),
        pending_prerequisite_count=_workflow_pending_prerequisite_count(workflow),
        blocking_flags=_trace_blocking_flags(trace),
        last_parent_consumption_ref=parent_consumption_ref or "none",
        source_fields_present=source_fields_present,
        live_call_decision_point=live_call_fields["live_call_decision_point"],
        live_call_status=live_call_fields["live_call_status"],
        live_call_prompt=live_call_fields["live_call_prompt"],
        live_call_raw_response=live_call_fields["live_call_raw_response"],
        live_call_parsed_output=live_call_fields["live_call_parsed_output"],
    )


class CrankshaftNodeDiagnosticPanel(QFrame):
    def __init__(
        self,
        *,
        tree: Any = None,
        registry: Any = None,
        workflow: Any = None,
        latest_trace_by_node_id: Optional[dict[str, Any]] = None,
        trace_registry: Optional[CrankshaftTraceRegistry] = None,
        latest_parent_consumption_by_node_id: Optional[dict[str, Any]] = None,
        runtime_history_state: Optional[CrankshaftRuntimeHistoryState] = None,
        canopy_tree: Any = None,
        trunk_store: Any = None,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("crankshaft_diagnostic_panel")

        self.tree = tree
        self.registry = registry
        self.workflow = workflow
        self.latest_trace_by_node_id = dict(latest_trace_by_node_id or {})
        self.trace_registry = trace_registry
        self.latest_parent_consumption_by_node_id = dict(
            latest_parent_consumption_by_node_id or {}
        )
        self.runtime_history_state = runtime_history_state
        self.canopy_tree = canopy_tree
        self.trunk_store = trunk_store
        self.selected_node_id = ""
        self.current_snapshot: Optional[CrankshaftNodeDiagnosticSnapshot] = None
        self.current_canopy_snapshot: Optional[dict[str, Any]] = None
        self.selected_history_entry: Optional[CrankshaftRuntimeHistoryEntry] = None

        outer_layout = QVBoxLayout()
        outer_layout.setContentsMargins(12, 12, 12, 12)
        outer_layout.setSpacing(8)

        self.heading_label = QLabel("Node Diagnostic")
        self.heading_label.setObjectName("crankshaft_diagnostic_heading_label")

        self.selected_label = QLabel("Selected: none")
        self.selected_label.setObjectName("crankshaft_diagnostic_selected_label")
        self.selected_label.setWordWrap(True)

        self.history_heading_label = QLabel("Runtime History")
        self.history_heading_label.setObjectName(
            "crankshaft_runtime_history_heading_label"
        )

        self.history_list = QListWidget()
        self.history_list.setObjectName("crankshaft_runtime_history_list")
        self.history_list.setMaximumHeight(150)
        self.history_list.itemClicked.connect(self._handle_history_item_clicked)

        self.scroll_area = QScrollArea()
        self.scroll_area.setObjectName("crankshaft_diagnostic_scroll_area")
        self.scroll_area.setWidgetResizable(True)

        self.form_widget = QWidget()
        self.form_widget.setObjectName("crankshaft_diagnostic_form_widget")

        self.form_layout = QFormLayout()
        self.form_layout.setContentsMargins(0, 0, 0, 0)
        self.form_layout.setSpacing(8)

        self.value_labels: dict[str, QLabel] = {}

        fields = [
            ("selection_kind", "Selection Kind"),
            ("node_id", "Node ID"),
            ("node_label", "Node Label"),
            ("parent_node_id", "Parent Node ID"),
            ("depth", "Depth"),
            ("sequence_index", "Sequence Index"),
            ("unit_type", "Unit Type"),
            ("commitment_status", "Commitment Status"),
            ("objective_status", "Objective Status"),
            ("child_count", "Child Count"),
            ("agent_id", "Agent ID"),
            ("agent_status", "Agent Status"),
            ("agent_role", "Role"),
            ("readiness", "Readiness"),
            ("current_stage", "Current Stage"),
            ("last_result_ref", "Last Result Ref"),
            ("last_trace_record", "Last Trace Record"),
            ("pending_prerequisite_count", "Pending Prerequisites"),
            ("blocking_flags", "Blocking Flags"),
            ("last_parent_consumption_ref", "Last Parent Consumption Ref"),
            ("source_fields_present", "Source Fields Present"),
            ("live_call_decision_point", "Last Live Call — Decision Point"),
            ("live_call_status", "Last Live Call — Status"),
            ("live_call_prompt", "Last Live Call — Prompt"),
            ("live_call_raw_response", "Last Live Call — Raw Response"),
            ("live_call_parsed_output", "Last Live Call — Parsed Output"),
        ]

        for field_key, field_label in fields:
            label = QLabel("—")
            label.setObjectName(f"crankshaft_diagnostic_value_{field_key}")
            label.setTextInteractionFlags(
                Qt.TextInteractionFlag.TextSelectableByMouse
            )
            label.setWordWrap(True)
            label.setMinimumWidth(120)

            self.value_labels[field_key] = label
            self.form_layout.addRow(QLabel(field_label), label)

        self.form_widget.setLayout(self.form_layout)
        self.scroll_area.setWidget(self.form_widget)

        outer_layout.addWidget(self.heading_label)
        outer_layout.addWidget(self.selected_label)
        outer_layout.addWidget(self.history_heading_label)
        outer_layout.addWidget(self.history_list)
        outer_layout.addWidget(self.scroll_area)

        self.setLayout(outer_layout)
        self._render_runtime_history()
        self.clear_selection()

    def refresh_from_sources(
        self,
        *,
        tree: Any = None,
        registry: Any = None,
        workflow: Any = None,
        latest_trace_by_node_id: Optional[dict[str, Any]] = None,
        trace_registry: Optional[CrankshaftTraceRegistry] = None,
        latest_parent_consumption_by_node_id: Optional[dict[str, Any]] = None,
        runtime_history_state: Optional[CrankshaftRuntimeHistoryState] = None,
        canopy_tree: Any = None,
        trunk_store: Any = None,
    ) -> None:
        if tree is not None:
            self.tree = tree

        if registry is not None:
            self.registry = registry

        if workflow is not None:
            self.workflow = workflow

        if latest_trace_by_node_id is not None:
            self.latest_trace_by_node_id = dict(latest_trace_by_node_id)

        if trace_registry is not None:
            self.trace_registry = trace_registry

        if latest_parent_consumption_by_node_id is not None:
            self.latest_parent_consumption_by_node_id = dict(
                latest_parent_consumption_by_node_id
            )

        if runtime_history_state is not None:
            self.runtime_history_state = runtime_history_state

        if canopy_tree is not None:
            self.canopy_tree = canopy_tree

        if trunk_store is not None:
            self.trunk_store = trunk_store

        self._render_runtime_history()

        if self.selected_node_id:
            self.select_node(self.selected_node_id)

    def set_sources(
        self,
        *,
        tree: Any = None,
        registry: Any = None,
        workflow: Any = None,
        latest_trace_by_node_id: Optional[dict[str, Any]] = None,
        trace_registry: Optional[CrankshaftTraceRegistry] = None,
        latest_parent_consumption_by_node_id: Optional[dict[str, Any]] = None,
        runtime_history_state: Optional[CrankshaftRuntimeHistoryState] = None,
        canopy_tree: Any = None,
        trunk_store: Any = None,
    ) -> None:
        self.refresh_from_sources(
            tree=tree,
            registry=registry,
            workflow=workflow,
            latest_trace_by_node_id=latest_trace_by_node_id,
            trace_registry=trace_registry,
            latest_parent_consumption_by_node_id=latest_parent_consumption_by_node_id,
            runtime_history_state=runtime_history_state,
            canopy_tree=canopy_tree,
            trunk_store=trunk_store,
        )

    def set_runtime_history_state(
        self,
        runtime_history_state: Optional[CrankshaftRuntimeHistoryState],
    ) -> None:
        self.runtime_history_state = runtime_history_state
        self._render_runtime_history()

    def clear_runtime_history(self) -> None:
        self.runtime_history_state = None
        self.selected_history_entry = None
        self._render_runtime_history()

    def clear_selection(self) -> None:
        self.selected_node_id = ""
        self.current_snapshot = None
        self.current_canopy_snapshot = None
        self.selected_history_entry = None
        self.selected_label.setText("Selected: none")

        for field_key, label in self.value_labels.items():
            if field_key.startswith("live_call_"):
                label.setText(LIVE_CALL_EMPTY_PLACEHOLDER)
            else:
                label.setText("—")

    def select_node(self, node_id: str) -> None:
        cleaned_node_id = _clean_text(node_id)
        self.selected_node_id = cleaned_node_id
        self.selected_history_entry = None
        self.current_snapshot = None
        self.current_canopy_snapshot = None

        if _is_canopy_selection_id(cleaned_node_id):
            self._select_canopy_node(cleaned_node_id)
            return

        snapshot = build_node_diagnostic_snapshot(
            tree=self.tree,
            node_id=cleaned_node_id,
            registry=self.registry,
            workflow=self.workflow,
            latest_trace_by_node_id=self.latest_trace_by_node_id,
            trace_registry=self.trace_registry,
            latest_parent_consumption_by_node_id=(
                self.latest_parent_consumption_by_node_id
            ),
        )

        self.current_snapshot = snapshot

        if snapshot is None:
            self.selected_label.setText(f"Selected: {cleaned_node_id or 'none'}")
            self._show_missing_node(cleaned_node_id)
            return

        self.selected_label.setText(
            f"Selected: {snapshot.node_label} ({snapshot.node_id})"
        )
        self._show_snapshot(snapshot)

    def _select_canopy_node(self, selection_node_id: str) -> None:
        canopy_node_id = _canopy_node_id_from_selection(selection_node_id)
        canopy_tree = self.canopy_tree
        canopy_node = None

        if canopy_tree is not None:
            try:
                canopy_node = canopy_tree.get_node(canopy_node_id)
            except Exception:
                canopy_node = None

        if canopy_node is None:
            self.selected_label.setText(
                f"Selected canopy node: {canopy_node_id or 'none'}"
            )
            self._show_missing_node(selection_node_id)
            return

        commitment = _latest_active_canopy_commitment_for_node(
            trunk_store=self.trunk_store,
            node_id=canopy_node_id,
        )
        commitment_status = "not yet written"

        if commitment is not None:
            commitment_text = _clean_text(getattr(commitment, "text", ""))
            commitment_status = (
                f"written — {len(commitment_text)} chars, "
                f"cycle {_safe_int(getattr(commitment, 'cycle', -1), -1)}"
            )

        child_ids = list(getattr(canopy_node, "child_ids", []) or [])
        global_sequence_index = _canopy_global_sequence_index(
            canopy_tree=canopy_tree,
            node_id=canopy_node_id,
        )

        values = {
            "selection_kind": "canopy",
            "node_id": canopy_node_id,
            "node_label": _clean_text(getattr(canopy_node, "label", "")),
            "parent_node_id": (
                _clean_text(getattr(canopy_node, "parent_id", ""))
                or "none"
            ),
            "depth": str(_canopy_node_depth(canopy_tree, canopy_node)),
            "sequence_index": (
                str(global_sequence_index)
                if global_sequence_index >= 0
                else "structure node"
            ),
            "unit_type": _clean_text(getattr(canopy_node, "unit_type", "")),
            "commitment_status": commitment_status,
            "objective_status": "not applicable",
            "child_count": str(len(child_ids)),
            "agent_id": "not applicable",
            "agent_status": "canopy",
            "agent_role": "production structure",
            "readiness": "not applicable",
            "current_stage": (
                "written"
                if commitment is not None
                else "awaiting write"
            ),
            "last_result_ref": (
                _clean_text(getattr(commitment, "commitment_id", ""))
                if commitment is not None
                else "none"
            ),
            "last_trace_record": "canopy selection",
            "pending_prerequisite_count": "not applicable",
            "blocking_flags": "none",
            "last_parent_consumption_ref": "not applicable",
            "source_fields_present": "canopy_tree, trunk_store",
            "live_call_decision_point": "none",
            "live_call_status": "none",
            "live_call_prompt": "none",
            "live_call_raw_response": "none",
            "live_call_parsed_output": "none",
        }

        self.current_canopy_snapshot = dict(values)
        self.selected_label.setText(
            f"Selected canopy: {values['node_label']} ({canopy_node_id})"
        )

        for field_key, value in values.items():
            self._set_value_label(field_key, value)

    def _render_runtime_history(self) -> None:
        self.history_list.clear()

        entries = list(getattr(self.runtime_history_state, "entries", []) or [])

        if not entries:
            empty_item = QListWidgetItem("No runtime history yet.")
            empty_item.setData(Qt.ItemDataRole.UserRole, None)
            self.history_list.addItem(empty_item)
            return

        for entry in entries:
            item = QListWidgetItem(_history_entry_display_text(entry))
            item.setData(Qt.ItemDataRole.UserRole, entry)
            self.history_list.addItem(item)

    def _handle_history_item_clicked(self, item: QListWidgetItem) -> None:
        entry = item.data(Qt.ItemDataRole.UserRole)

        if entry is None:
            return

        self.selected_history_entry = entry
        self.selected_node_id = _clean_text(getattr(entry, "node_id", ""))
        self.current_snapshot = None
        self._show_history_entry(entry)

    def _set_value_label(self, field_key: str, value: Any) -> None:
        label = self.value_labels.get(field_key)

        if label is None:
            return

        label.setText(_format_diagnostic_display_value(field_key, value))

    def _show_history_entry(self, entry: CrankshaftRuntimeHistoryEntry) -> None:
        blocking_flags = list(getattr(entry, "blocking_flags", []) or [])
        warning_flags = list(getattr(entry, "warning_flags", []) or [])

        flag_text_parts = []

        if blocking_flags:
            flag_text_parts.append("blockers=" + ", ".join(blocking_flags))

        if warning_flags:
            flag_text_parts.append("warnings=" + ", ".join(warning_flags))

        self.selected_label.setText(
            f"History: #{entry.step_number} {entry.step_type or 'no step'}"
        )
        live_call_fields = _live_call_fields_from_history_entry(entry)

        values = {
            "selection_kind": "runtime history",
            "node_id": entry.node_id or "none",
            "node_label": "runtime history entry",
            "parent_node_id": "—",
            "depth": "—",
            "sequence_index": "—",
            "unit_type": "—",
            "commitment_status": "—",
            "objective_status": "—",
            "child_count": "—",
            "agent_id": "—",
            "agent_status": "—",
            "agent_role": "—",
            "readiness": "—",
            "current_stage": entry.step_type or "no step",
            "last_result_ref": entry.result_ref or "none",
            "last_trace_record": (
                entry.trace_record_id
                or entry.result_summary
                or entry.timestamp
                or "available history entry"
            ),
            "pending_prerequisite_count": "—",
            "blocking_flags": " | ".join(flag_text_parts) if flag_text_parts else "none",
            "last_parent_consumption_ref": "none",
            "source_fields_present": (
                "runtime_history_entry, live_call_metadata"
                if live_call_fields["live_call_decision_point"] != "none"
                else "runtime_history_entry"
            ),
            "live_call_decision_point": live_call_fields["live_call_decision_point"],
            "live_call_status": live_call_fields["live_call_status"],
            "live_call_prompt": live_call_fields["live_call_prompt"],
            "live_call_raw_response": live_call_fields["live_call_raw_response"],
            "live_call_parsed_output": live_call_fields["live_call_parsed_output"],
        }

        for field_key, value in values.items():
            self._set_value_label(field_key, value)

    def _show_missing_node(self, node_id: str) -> None:
        for field_key, label in self.value_labels.items():
            if field_key == "node_id":
                label.setText(node_id or "none")
            elif field_key == "blocking_flags":
                label.setText("selected node not found")
            elif field_key.startswith("live_call_"):
                label.setText(LIVE_CALL_EMPTY_PLACEHOLDER)
            else:
                label.setText("—")

    def _show_snapshot(self, snapshot: CrankshaftNodeDiagnosticSnapshot) -> None:
        values = {
            "selection_kind": "objective tree",
            "node_id": snapshot.node_id,
            "node_label": snapshot.node_label,
            "parent_node_id": snapshot.parent_node_id or "none",
            "depth": str(snapshot.depth),
            "sequence_index": "not applicable",
            "unit_type": "not applicable",
            "commitment_status": "not applicable",
            "objective_status": snapshot.objective_status,
            "child_count": str(snapshot.child_count),
            "agent_id": snapshot.agent_id or "none",
            "agent_status": snapshot.agent_status,
            "agent_role": snapshot.agent_role,
            "readiness": snapshot.readiness,
            "current_stage": snapshot.current_stage,
            "last_result_ref": snapshot.last_result_ref,
            "last_trace_record": snapshot.last_trace_record,
            "pending_prerequisite_count": str(snapshot.pending_prerequisite_count),
            "blocking_flags": (
                ", ".join(snapshot.blocking_flags)
                if snapshot.blocking_flags
                else "none"
            ),
            "last_parent_consumption_ref": snapshot.last_parent_consumption_ref,
            "source_fields_present": ", ".join(snapshot.source_fields_present),
            "live_call_decision_point": snapshot.live_call_decision_point or "none",
            "live_call_status": snapshot.live_call_status or "none",
            "live_call_prompt": snapshot.live_call_prompt or "none",
            "live_call_raw_response": snapshot.live_call_raw_response or "none",
            "live_call_parsed_output": snapshot.live_call_parsed_output or "none",
        }

        for field_key, value in values.items():
            self._set_value_label(field_key, value)

    def inspect_panel(self) -> CrankshaftDiagnosticPanelReport:
        blocking_flags: list[str] = []

        if self.tree is None:
            blocking_flags.append("missing_tree_source")

        selected_node_found = bool(
            self.current_snapshot is not None
            or self.current_canopy_snapshot is not None
        )

        if self.selected_node_id and not selected_node_found and self.selected_history_entry is None:
            blocking_flags.append("selected_node_not_found")

        fields_rendered = bool(self.value_labels)

        live_call_fields = [
            "live_call_decision_point",
            "live_call_status",
            "live_call_prompt",
            "live_call_raw_response",
            "live_call_parsed_output",
        ]
        live_call_fields_rendered = all(
            field_key in self.value_labels
            for field_key in live_call_fields
        )

        diagnostic_text_wrapping_enabled = all(
            label.wordWrap()
            for label in self.value_labels.values()
        )

        if not fields_rendered:
            blocking_flags.append("diagnostic_fields_not_rendered")

        if not live_call_fields_rendered:
            blocking_flags.append("live_call_fields_not_rendered")

        runtime_history_entry_count = len(
            list(getattr(self.runtime_history_state, "entries", []) or [])
        )

        if self.history_list is None:
            blocking_flags.append("missing_runtime_history_list")

        return CrankshaftDiagnosticPanelReport(
            version=CRANKSHAFT_UI_DIAGNOSTIC_PANEL_VERSION,
            built=not blocking_flags,
            selected_node_id=self.selected_node_id,
            selected_node_found=selected_node_found,
            fields_rendered=fields_rendered,
            reads_real_objective_tree_node=self.current_snapshot is not None,
            reads_registry_when_available=True,
            reads_runtime_trace_when_available=True,
            read_only=True,
            runtime_history_present=self.history_list is not None,
            runtime_history_entry_count=runtime_history_entry_count,
            runtime_history_session_only=True,
            live_call_section_present=live_call_fields_rendered,
            live_call_fields_rendered=live_call_fields_rendered,
            reads_live_call_metadata_when_available=True,
            diagnostic_text_wrapping_enabled=diagnostic_text_wrapping_enabled,
            live_call_raw_response_truncates_long_text=True,
            live_call_empty_placeholder_visible=True,
            runtime_bridge_connected=False,
            run_controls_connected=False,
            calls_live_provider=False,
            mutates_runtime_topology=False,
            mutates_objective_tree_structure=False,
            creates_runtime_tasks=False,
            routes_or_controls_judgment=False,
            organic_growth_enabled=False,
            persists_runtime_history=False,
            snapshot=self.current_snapshot,
            blocking_flags=blocking_flags,
                metadata={
                    "v5_41_slice": "V5.41.4",
                    "v5_43_slice": "V5.43.2",
                    "v5_45_slice": "V5.45.7",
                    "v5_46_slice": "V5.46.1",
                    "live_call_section_read_only": True,
                    "diagnostic_text_wrapping_enabled": diagnostic_text_wrapping_enabled,
                    "live_call_raw_response_max_chars": LIVE_CALL_RAW_RESPONSE_MAX_CHARS,
                    "next_milestone": "V5.46.2 Play Timer Live Mode",
                },
        )


def validate_crankshaft_diagnostic_panel_report(
    report: Optional[CrankshaftDiagnosticPanelReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_crankshaft_diagnostic_panel_report"]

    if report.version != CRANKSHAFT_UI_DIAGNOSTIC_PANEL_VERSION:
        blockers.append("invalid_crankshaft_diagnostic_panel_version")

    if not report.built:
        blockers.append("crankshaft_diagnostic_panel_not_built")

    if report.selected_node_id and not report.selected_node_found:
        if report.snapshot is not None:
            blockers.append("crankshaft_diagnostic_selected_node_snapshot_mismatch")

    required_true_flags = {
        "fields_rendered": report.fields_rendered,
        "reads_registry_when_available": report.reads_registry_when_available,
        "reads_runtime_trace_when_available": report.reads_runtime_trace_when_available,
        "read_only": report.read_only,
        "runtime_history_present": report.runtime_history_present,
        "runtime_history_session_only": report.runtime_history_session_only,
        "live_call_section_present": report.live_call_section_present,
        "live_call_fields_rendered": report.live_call_fields_rendered,
        "reads_live_call_metadata_when_available": (
            report.reads_live_call_metadata_when_available
        ),
        "diagnostic_text_wrapping_enabled": report.diagnostic_text_wrapping_enabled,
        "live_call_raw_response_truncates_long_text": (
            report.live_call_raw_response_truncates_long_text
        ),
        "live_call_empty_placeholder_visible": (
            report.live_call_empty_placeholder_visible
        ),
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"crankshaft_diagnostic_panel_requires_{flag_name}")

    if report.selected_node_id and report.snapshot is not None:
        if report.reads_real_objective_tree_node is not True:
            blockers.append(
                "crankshaft_diagnostic_panel_requires_real_objective_tree_node"
            )

    forbidden_true_flags = {
        "runtime_bridge_connected": report.runtime_bridge_connected,
        "run_controls_connected": report.run_controls_connected,
        "calls_live_provider": report.calls_live_provider,
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
        "persists_runtime_history": report.persists_runtime_history,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"crankshaft_diagnostic_panel_may_not_{flag_name}")

    blockers.extend(report.blocking_flags)

    return blockers