from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional


# ============================================================
# PROJECT CRANKSHAFT V5.47.4 / V5.47.5
# RUN CAPTURE MODULE + JSON SAVE
# ============================================================
#
# What this module does:
# - Builds a read-only run capture packet from current UI/runtime session state.
# - Captures runtime history, trace registry, carryforward state, and latest
#   bridge result into one serializable packet.
# - Provides a validation surface for later UI save/export work.
#
# Boundary:
# - Backend-only capture assembly.
# - Does not save files.
# - Does not call the runtime bridge.
# - Does not scan, plan, execute, or trace.
# - Does not call live provider.
# - Does not mutate ObjectiveTree structure.
# - Does not mutate RuntimeTopology.
# - Does not create RuntimeTasks.
# - Does not route/control Judgment.
# - Does not enable organic growth.


CRANKSHAFT_RUN_CAPTURE_VERSION = "v5_47_4_run_capture_module"
CRANKSHAFT_RUN_CAPTURE_KIND = "crankshaft_run_capture"

CRANKSHAFT_RUN_CAPTURE_STATUS_CAPTURED = "run_capture_captured"
CRANKSHAFT_RUN_CAPTURE_STATUS_BLOCKED = "run_capture_blocked"


@dataclass(frozen=True)
class CrankshaftRunCapturePacket:
    version: str
    packet_kind: str

    capture_id: str
    status: str
    captured: bool
    timestamp: str

    runtime_history_entry_count: int = 0
    trace_count: int = 0
    result_ref_count: int = 0

    step_count: int = 0
    last_step_type: str = ""
    last_result_ref: str = ""
    last_owner_node_id: str = ""

    latest_bridge_selected_step_type: str = ""
    latest_bridge_result_ref: str = ""
    latest_bridge_stop_reason: str = ""
    latest_bridge_status: str = ""

    source_runtime_history_available: bool = False
    source_trace_registry_available: bool = False
    source_carryforward_available: bool = False
    source_bridge_result_available: bool = False

    payload: dict[str, Any] = field(default_factory=dict)

    read_only_capture: bool = True
    serializable_packet: bool = True
    save_deferred_to_v5_47_5: bool = True

    # Protected boundaries.
    saves_files: bool = False
    calls_runtime_bridge: bool = False
    scans_runtime_state: bool = False
    executes_runtime_step: bool = False
    calls_live_provider: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    creates_runtime_tasks: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CrankshaftRunCaptureValidationResult:
    version: str
    valid: bool

    capture_id: str = ""
    packet_kind: str = ""

    read_only_capture: bool = False
    serializable_packet: bool = False
    save_deferred_to_v5_47_5: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass(frozen=True)
class CrankshaftRunCaptureSaveResult:
    version: str
    saved: bool

    capture_id: str = ""
    output_path: str = ""
    output_directory: str = ""
    filename: str = ""

    packet_valid: bool = False
    json_written: bool = False

    # V5.47.5 boundary.
    saves_files: bool = True
    calls_runtime_bridge: bool = False
    scans_runtime_state: bool = False
    executes_runtime_step: bool = False
    calls_live_provider: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    creates_runtime_tasks: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _utc_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()

def _safe_filename_part(value: Any) -> str:
    cleaned = _clean_text(value).lower()

    if not cleaned:
        return "capture"

    safe_chars: list[str] = []

    for char in cleaned:
        if char.isalnum() or char in {"-", "_"}:
            safe_chars.append(char)
        elif char in {" ", ".", ":", "/"}:
            safe_chars.append("_")

    safe = "".join(safe_chars).strip("_")

    while "__" in safe:
        safe = safe.replace("__", "_")

    return safe or "capture"


def _default_capture_filename(packet: Any) -> str:
    try:
        step_count = int(getattr(packet, "step_count", 0) or 0)
    except (TypeError, ValueError):
        step_count = 0

    timestamp = _safe_filename_part(getattr(packet, "timestamp", ""))

    if timestamp:
        return f"TOD_{step_count}_{timestamp}.json"

    return f"TOD_{step_count}.json"

def _object_to_dict(value: Any) -> Any:
    if value is None:
        return None

    if hasattr(value, "to_dict") and callable(value.to_dict):
        return value.to_dict()

    if hasattr(value, "__dataclass_fields__"):
        return asdict(value)

    if isinstance(value, dict):
        return {
            str(key): _object_to_dict(nested_value)
            for key, nested_value in value.items()
        }

    if isinstance(value, list):
        return [_object_to_dict(item) for item in value]

    if isinstance(value, tuple):
        return [_object_to_dict(item) for item in value]

    if isinstance(value, (str, int, float, bool)):
        return value

    return repr(value)


def _list_value(value: Any) -> list[Any]:
    try:
        return list(value or [])
    except TypeError:
        return []


def _history_entry_count(runtime_history_state: Any) -> int:
    return len(_list_value(getattr(runtime_history_state, "entries", [])))


def _trace_count(trace_registry: Any) -> int:
    traces = getattr(trace_registry, "latest_trace_by_node_id", {}) or {}

    if isinstance(traces, dict):
        return len(traces)

    return 0


def _result_ref_count(trace_registry: Any) -> int:
    result_refs = getattr(trace_registry, "latest_result_ref_by_node_id", {}) or {}

    if isinstance(result_refs, dict):
        return len(result_refs)

    return 0


def _bridge_field(latest_bridge_result: Any, field_name: str) -> str:
    return _clean_text(getattr(latest_bridge_result, field_name, ""))


def make_crankshaft_run_capture(
    *,
    runtime_history_state: Any = None,
    trace_registry: Any = None,
    step_carryforward_state: Any = None,
    latest_bridge_result: Any = None,
    capture_id: str = "",
    timestamp: Optional[str] = None,
    metadata: Optional[dict[str, Any]] = None,
    global_session_history: Optional[list[dict[str, Any]]] = None,
    global_step_count: int = 0,
) -> CrankshaftRunCapturePacket:
    cleaned_capture_id = _clean_text(capture_id) or "v5_47_4_run_capture"
    captured_at = _clean_text(timestamp) or _utc_timestamp()

    warning_flags: list[str] = []

    if runtime_history_state is None:
        warning_flags.append("run_capture_missing_runtime_history_state")

    if trace_registry is None:
        warning_flags.append("run_capture_missing_trace_registry")

    if step_carryforward_state is None:
        warning_flags.append("run_capture_missing_step_carryforward_state")

    if latest_bridge_result is None:
        warning_flags.append("run_capture_missing_latest_bridge_result")

    step_count = int(getattr(step_carryforward_state, "step_count", 0) or 0)
    last_step_type = _clean_text(getattr(step_carryforward_state, "last_step_type", ""))
    last_result_ref = _clean_text(getattr(step_carryforward_state, "last_result_ref", ""))
    last_owner_node_id = _clean_text(
        getattr(step_carryforward_state, "last_owner_node_id", "")
    )

    payload = {
        "runtime_history_state": _object_to_dict(runtime_history_state),
        "trace_registry": _object_to_dict(trace_registry),
        "step_carryforward_state": _object_to_dict(step_carryforward_state),
        "latest_bridge_result": _object_to_dict(latest_bridge_result),
        "global_session_history": _object_to_dict(global_session_history or []),
        "global_step_count": int(global_step_count or 0),
    }

    return CrankshaftRunCapturePacket(
        version=CRANKSHAFT_RUN_CAPTURE_VERSION,
        packet_kind=CRANKSHAFT_RUN_CAPTURE_KIND,
        capture_id=cleaned_capture_id,
        status=CRANKSHAFT_RUN_CAPTURE_STATUS_CAPTURED,
        captured=True,
        timestamp=captured_at,
        runtime_history_entry_count=_history_entry_count(runtime_history_state),
        trace_count=_trace_count(trace_registry),
        result_ref_count=_result_ref_count(trace_registry),
        step_count=step_count,
        last_step_type=last_step_type,
        last_result_ref=last_result_ref,
        last_owner_node_id=last_owner_node_id,
        latest_bridge_selected_step_type=_bridge_field(
            latest_bridge_result,
            "selected_step_type",
        ),
        latest_bridge_result_ref=_bridge_field(
            latest_bridge_result,
            "last_result_ref",
        ),
        latest_bridge_stop_reason=_bridge_field(
            latest_bridge_result,
            "final_stop_reason",
        ),
        latest_bridge_status=_bridge_field(
            latest_bridge_result,
            "status",
        ),
        source_runtime_history_available=runtime_history_state is not None,
        source_trace_registry_available=trace_registry is not None,
        source_carryforward_available=step_carryforward_state is not None,
        source_bridge_result_available=latest_bridge_result is not None,
        payload=payload,
        warning_flags=warning_flags,
        metadata={
            "created_by": CRANKSHAFT_RUN_CAPTURE_VERSION,
            "capture_boundary": "backend_read_only_packet",
            "save_ui_deferred": True,
            **dict(metadata or {}),
        },
    )


def validate_crankshaft_run_capture_packet(
    packet: Any,
) -> CrankshaftRunCaptureValidationResult:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if packet is None:
        blocking_flags.append("run_capture_packet_missing")

        return CrankshaftRunCaptureValidationResult(
            version=CRANKSHAFT_RUN_CAPTURE_VERSION,
            valid=False,
            blocking_flags=blocking_flags,
        )

    capture_id = _clean_text(getattr(packet, "capture_id", ""))
    packet_kind = _clean_text(getattr(packet, "packet_kind", ""))

    if _clean_text(getattr(packet, "version", "")) != CRANKSHAFT_RUN_CAPTURE_VERSION:
        blocking_flags.append("run_capture_packet_wrong_version")

    if packet_kind != CRANKSHAFT_RUN_CAPTURE_KIND:
        blocking_flags.append("run_capture_packet_wrong_kind")

    if not capture_id:
        blocking_flags.append("run_capture_packet_missing_capture_id")

    if getattr(packet, "captured", False) is not True:
        blocking_flags.append("run_capture_packet_not_marked_captured")

    if not isinstance(getattr(packet, "payload", None), dict):
        blocking_flags.append("run_capture_packet_payload_must_be_dict")

    if getattr(packet, "read_only_capture", False) is not True:
        blocking_flags.append("run_capture_packet_must_be_read_only")

    if getattr(packet, "serializable_packet", False) is not True:
        blocking_flags.append("run_capture_packet_must_be_serializable")

    if getattr(packet, "save_deferred_to_v5_47_5", False) is not True:
        blocking_flags.append("run_capture_save_must_be_deferred")

    protected_true_fields = [
        "saves_files",
        "calls_runtime_bridge",
        "scans_runtime_state",
        "executes_runtime_step",
        "calls_live_provider",
        "mutates_runtime_topology",
        "mutates_objective_tree_structure",
        "creates_runtime_tasks",
        "routes_or_controls_judgment",
        "organic_growth_enabled",
    ]

    for field_name in protected_true_fields:
        if getattr(packet, field_name, False) is True:
            blocking_flags.append(f"run_capture_forbidden_boundary:{field_name}")

    if getattr(packet, "runtime_history_entry_count", 0) <= 0:
        warning_flags.append("run_capture_contains_no_runtime_history_entries")

    if getattr(packet, "trace_count", 0) <= 0:
        warning_flags.append("run_capture_contains_no_trace_records")

    if getattr(packet, "source_bridge_result_available", False) is not True:
        warning_flags.append("run_capture_missing_latest_bridge_result")

    return CrankshaftRunCaptureValidationResult(
        version=CRANKSHAFT_RUN_CAPTURE_VERSION,
        valid=not blocking_flags,
        capture_id=capture_id,
        packet_kind=packet_kind,
        read_only_capture=bool(getattr(packet, "read_only_capture", False)),
        serializable_packet=bool(getattr(packet, "serializable_packet", False)),
        save_deferred_to_v5_47_5=bool(
            getattr(packet, "save_deferred_to_v5_47_5", False)
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )

def save_crankshaft_run_capture_json(
    *,
    packet: Any,
    output_directory: str | Path = "corpse_folder",
    filename: str = "",
) -> CrankshaftRunCaptureSaveResult:
    validation = validate_crankshaft_run_capture_packet(packet)

    if not validation.valid:
        return CrankshaftRunCaptureSaveResult(
            version=CRANKSHAFT_RUN_CAPTURE_VERSION,
            saved=False,
            capture_id=validation.capture_id,
            packet_valid=False,
            blocking_flags=[
                f"run_capture_validation:{flag}"
                for flag in validation.blocking_flags
            ],
            warning_flags=list(validation.warning_flags),
        )

    output_dir = Path(output_directory)
    output_dir.mkdir(parents=True, exist_ok=True)

    cleaned_filename = _clean_text(filename) or _default_capture_filename(packet)

    if not cleaned_filename.endswith(".json"):
        cleaned_filename = f"{cleaned_filename}.json"

    output_path = output_dir / cleaned_filename

    try:
        output_path.write_text(
            json.dumps(packet.to_dict(), indent=2, sort_keys=True),
            encoding="utf-8",
        )
    except OSError as exc:
        return CrankshaftRunCaptureSaveResult(
            version=CRANKSHAFT_RUN_CAPTURE_VERSION,
            saved=False,
            capture_id=validation.capture_id,
            output_directory=str(output_dir),
            filename=cleaned_filename,
            packet_valid=True,
            json_written=False,
            blocking_flags=[f"run_capture_json_write_failed:{exc}"],
            warning_flags=list(validation.warning_flags),
        )

    return CrankshaftRunCaptureSaveResult(
        version=CRANKSHAFT_RUN_CAPTURE_VERSION,
        saved=True,
        capture_id=validation.capture_id,
        output_path=str(output_path),
        output_directory=str(output_dir),
        filename=cleaned_filename,
        packet_valid=True,
        json_written=True,
        warning_flags=list(validation.warning_flags),
    )