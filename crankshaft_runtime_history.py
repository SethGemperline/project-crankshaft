from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional


# ============================================================
# PROJECT CRANKSHAFT V5.43.2
# RUNTIME HISTORY LIST
# ============================================================
#
# What this module does:
# - Defines a session-only runtime history entry.
# - Builds history entries from CrankshaftRuntimeBridgeResult objects.
# - Stores newest entries at the top for UI display.
# - Provides helper functions for appending, clearing, and validating history.
#
# Boundary:
# - UI/session history only.
# - Does not call the runtime bridge.
# - Does not scan, plan, execute, or trace.
# - Does not persist history to disk.
# - Does not call live provider.
# - Does not mutate ObjectiveTree structure.
# - Does not mutate RuntimeTopology.
# - Does not create RuntimeTasks.
# - Does not route/control Judgment.
# - Does not enable organic growth.


CRANKSHAFT_RUNTIME_HISTORY_VERSION = "v5_43_2_runtime_history_list"
CRANKSHAFT_RUNTIME_HISTORY_KIND = "crankshaft_runtime_history"


@dataclass(frozen=True)
class CrankshaftRuntimeHistoryEntry:
    version: str
    entry_kind: str

    step_number: int
    step_type: str
    node_id: str
    result_ref: str
    timestamp: str

    node_label: str = ""

    stop_reason: str = ""
    result_summary: str = ""
    trace_record_id: str = ""
    blocking_flags: list[str] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)

    source_bridge_result_available: bool = True
    session_only: bool = True

    # Protected boundaries.
    calls_runtime_bridge: bool = False
    scans_runtime_state: bool = False
    executes_runtime_step: bool = False
    calls_live_provider: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    creates_runtime_tasks: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False
    persists_history: bool = False

    metadata: dict[str, Any] = field(default_factory=dict)

    def to_display_text(self) -> str:
        node_display = self.node_label or self.node_id or "no node"
        phase = _phase_prefix(self.step_type)
        step_display = f"{phase}{self.step_type}" if phase else (
            self.step_type or "no step"
        )

        parts = [
            f"#{self.step_number}",
            node_display,
            step_display,
            self.result_ref or "no result",
        ]

        return " | ".join(parts)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CrankshaftRuntimeHistoryState:
    version: str = CRANKSHAFT_RUNTIME_HISTORY_VERSION
    state_kind: str = CRANKSHAFT_RUNTIME_HISTORY_KIND

    entries: list[CrankshaftRuntimeHistoryEntry] = field(default_factory=list)
    newest_first: bool = True
    session_only: bool = True

    # Protected boundaries.
    calls_runtime_bridge: bool = False
    scans_runtime_state: bool = False
    executes_runtime_step: bool = False
    calls_live_provider: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    creates_runtime_tasks: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False
    persists_history: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["entries"] = [entry.to_dict() for entry in self.entries]
        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _utc_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def _list_text(values: Any) -> list[str]:
    try:
        return [_clean_text(value) for value in list(values or []) if _clean_text(value)]
    except TypeError:
        return []

def _phase_prefix(step_type: str) -> str:
    st = _clean_text(step_type)

    if "answer_uphill" in st or "consume_uphill" in st:
        return "↑ "

    if "route_child" in st or "answer_child" in st or "consume_child" in st:
        return "↓ "

    if "prerequisite" in st or "readiness" in st:
        return "→ "

    return ""

def _bridge_one_step_result(bridge_result: Any) -> Any:
    loop_run_report = getattr(bridge_result, "loop_run_report", None)
    one_step_results = getattr(loop_run_report, "one_step_results", []) or []

    if not one_step_results:
        return None

    return one_step_results[-1]


def _trace_report_from_one_step_result(one_step_result: Any) -> Any:
    if one_step_result is None:
        return None

    return getattr(one_step_result, "trace_report", None)

def _metadata_from_source(source: Any) -> dict[str, Any]:
    if source is None:
        return {}

    metadata = getattr(source, "metadata", {}) or {}

    if isinstance(source, dict):
        metadata = source.get("metadata", {}) or {}

    if isinstance(metadata, dict):
        return dict(metadata)

    return {}


def _handler_result_from_one_step_result(one_step_result: Any) -> Any:
    if one_step_result is None:
        return None

    direct_handler_result = getattr(one_step_result, "handler_result", None)

    if direct_handler_result is not None:
        return direct_handler_result

    execution_result = getattr(one_step_result, "execution_result", None)

    if execution_result is not None:
        handler_result = getattr(execution_result, "handler_result", None)

        if handler_result is not None:
            return handler_result

    return None


def _live_call_metadata_from_bridge_result(
    *,
    bridge_result: Any,
    one_step_result: Any,
) -> dict[str, Any]:
    """
    Copy read-only V5.45 live-call metadata into the UI/session history entry.

    This does not execute, trust, mutate, or reinterpret provider output. It only
    preserves existing handler metadata so the diagnostic panel can display the
    prompt/raw/parsed live call record after a Step.
    """

    trace_report = _trace_report_from_one_step_result(one_step_result)
    execution_result = getattr(one_step_result, "execution_result", None)
    handler_result = _handler_result_from_one_step_result(one_step_result)

    for candidate in [
        handler_result,
        execution_result,
        one_step_result,
        trace_report,
        bridge_result,
    ]:
        metadata = _metadata_from_source(candidate)

        if not metadata:
            continue

        if (
            _clean_text(metadata.get("v5_45_decision_point"))
            or isinstance(metadata.get("prompt_record"), dict)
            or isinstance(metadata.get("provider_result"), dict)
            or isinstance(metadata.get("provider_bridge_result"), dict)
            or isinstance(metadata.get("parsed_output"), dict)
        ):
            return metadata

    return {}


def _node_from_refs(refs: Any) -> str:
    try:
        ref_list = list(refs or [])
    except TypeError:
        return ""

    for ref in ref_list:
        ref_id = _clean_text(getattr(ref, "ref_id", ""))

        if ref_id:
            return ref_id

        if isinstance(ref, dict):
            ref_id = _clean_text(ref.get("ref_id", ""))

            if ref_id:
                return ref_id

    return ""


def _node_id_from_bridge_result(
    *,
    bridge_result: Any,
    one_step_result: Any,
    fallback_node_id: str = "",
) -> str:
    trace_report = _trace_report_from_one_step_result(one_step_result)

    for candidate in [
        bridge_result,
        one_step_result,
        trace_report,
    ]:
        for field_name in [
            "node_id",
            "objective_node_id",
            "agent_node_id",
            "target_node_id",
            "source_node_id",
            "owner_node_id",
        ]:
            value = _clean_text(getattr(candidate, field_name, ""))

            if value:
                return value

    execution_result = getattr(one_step_result, "execution_result", None)

    for candidate in [
        getattr(one_step_result, "executed_step", None),
        getattr(one_step_result, "selected_step", None),
        getattr(execution_result, "executed_step", None),
        getattr(execution_result, "selected_step", None),
    ]:
        node_id = (
            _node_from_refs(getattr(candidate, "target_refs", []))
            or _node_from_refs(getattr(candidate, "source_refs", []))
        )

        if node_id:
            return node_id

    return _clean_text(fallback_node_id)


def make_runtime_history_entry_from_bridge_result(
    *,
    bridge_result: Any,
    step_number: int,
    fallback_node_id: str = "",
    fallback_node_label: str = "",
    timestamp: Optional[str] = None,
) -> CrankshaftRuntimeHistoryEntry:
    one_step_result = _bridge_one_step_result(bridge_result)
    trace_report = _trace_report_from_one_step_result(one_step_result)

    step_type = (
        _clean_text(getattr(bridge_result, "selected_step_type", ""))
        or _clean_text(getattr(one_step_result, "selected_step_type", ""))
        or _clean_text(getattr(trace_report, "selected_step_type", ""))
        or _clean_text(getattr(trace_report, "step_type", ""))
    )

    result_ref = (
        _clean_text(getattr(bridge_result, "last_result_ref", ""))
        or _clean_text(getattr(one_step_result, "result_ref", ""))
        or _clean_text(getattr(trace_report, "result_ref", ""))
    )

    result_summary = (
        _clean_text(getattr(bridge_result, "last_result_summary", ""))
        or _clean_text(getattr(one_step_result, "result_summary", ""))
        or _clean_text(getattr(trace_report, "result_summary", ""))
    )

    trace_record_id = (
        _clean_text(getattr(trace_report, "trace_id", ""))
        or _clean_text(getattr(trace_report, "trace_record_id", ""))
    )

    node_id = _node_id_from_bridge_result(
        bridge_result=bridge_result,
        one_step_result=one_step_result,
        fallback_node_id=fallback_node_id,
    )

    live_call_metadata = _live_call_metadata_from_bridge_result(
        bridge_result=bridge_result,
        one_step_result=one_step_result,
    )

    history_metadata = {
        "v5_43_slice": "V5.43.2",
        "v5_46_slice": "V5.46.3",
        "ui_only_runtime_history": True,
        "live_call_metadata_copied_for_diagnostic_display": bool(live_call_metadata),
    }
    history_metadata.update(live_call_metadata)

    return CrankshaftRuntimeHistoryEntry(
        version=CRANKSHAFT_RUNTIME_HISTORY_VERSION,
        entry_kind=CRANKSHAFT_RUNTIME_HISTORY_KIND,
        step_number=max(0, int(step_number or 0)),
        step_type=step_type,
        node_id=node_id,
        result_ref=result_ref,
        timestamp=timestamp or _utc_timestamp(),
        node_label=_clean_text(fallback_node_label),
        stop_reason=_clean_text(getattr(bridge_result, "final_stop_reason", "")),
        result_summary=result_summary,
        trace_record_id=trace_record_id,
        blocking_flags=_list_text(getattr(bridge_result, "blocking_flags", [])),
        warning_flags=_list_text(getattr(bridge_result, "warning_flags", [])),
        source_bridge_result_available=bridge_result is not None,
        session_only=True,
        calls_runtime_bridge=False,
        scans_runtime_state=False,
        executes_runtime_step=False,
        calls_live_provider=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        creates_runtime_tasks=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        persists_history=False,
        metadata=history_metadata,
    )


def make_initial_runtime_history_state() -> CrankshaftRuntimeHistoryState:
    return CrankshaftRuntimeHistoryState()


def append_runtime_history_entry(
    *,
    state: Optional[CrankshaftRuntimeHistoryState],
    entry: CrankshaftRuntimeHistoryEntry,
) -> CrankshaftRuntimeHistoryState:
    if state is None:
        state = make_initial_runtime_history_state()

    entries = [entry] + list(state.entries)

    return CrankshaftRuntimeHistoryState(
        entries=entries,
        newest_first=True,
        session_only=True,
        calls_runtime_bridge=False,
        scans_runtime_state=False,
        executes_runtime_step=False,
        calls_live_provider=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        creates_runtime_tasks=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        persists_history=False,
        warning_flags=list(state.warning_flags),
        blocking_flags=list(state.blocking_flags),
    )


def append_runtime_history_from_bridge_result(
    *,
    state: Optional[CrankshaftRuntimeHistoryState],
    bridge_result: Any,
    step_number: int,
    fallback_node_id: str = "",
    fallback_node_label: str = "",
) -> CrankshaftRuntimeHistoryState:
    entry = make_runtime_history_entry_from_bridge_result(
        bridge_result=bridge_result,
        step_number=step_number,
        fallback_node_id=fallback_node_id,
        fallback_node_label=fallback_node_label,
    )

    return append_runtime_history_entry(
        state=state,
        entry=entry,
    )


def clear_runtime_history_state() -> CrankshaftRuntimeHistoryState:
    return make_initial_runtime_history_state()


def validate_runtime_history_state(
    state: Optional[CrankshaftRuntimeHistoryState],
) -> list[str]:
    blockers: list[str] = []

    if state is None:
        return ["missing_runtime_history_state"]

    if state.version != CRANKSHAFT_RUNTIME_HISTORY_VERSION:
        blockers.append("invalid_runtime_history_version")

    if state.state_kind != CRANKSHAFT_RUNTIME_HISTORY_KIND:
        blockers.append("invalid_runtime_history_kind")

    if state.newest_first is not True:
        blockers.append("runtime_history_must_be_newest_first")

    if state.session_only is not True:
        blockers.append("runtime_history_must_be_session_only")

    forbidden_true_flags = {
        "calls_runtime_bridge": state.calls_runtime_bridge,
        "scans_runtime_state": state.scans_runtime_state,
        "executes_runtime_step": state.executes_runtime_step,
        "calls_live_provider": state.calls_live_provider,
        "mutates_runtime_topology": state.mutates_runtime_topology,
        "mutates_objective_tree_structure": state.mutates_objective_tree_structure,
        "creates_runtime_tasks": state.creates_runtime_tasks,
        "routes_or_controls_judgment": state.routes_or_controls_judgment,
        "organic_growth_enabled": state.organic_growth_enabled,
        "persists_history": state.persists_history,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"runtime_history_may_not_{flag_name}")

    for index, entry in enumerate(state.entries):
        if entry.version != CRANKSHAFT_RUNTIME_HISTORY_VERSION:
            blockers.append(f"runtime_history_entry_{index}_invalid_version")

        if entry.entry_kind != CRANKSHAFT_RUNTIME_HISTORY_KIND:
            blockers.append(f"runtime_history_entry_{index}_invalid_kind")

        if entry.session_only is not True:
            blockers.append(f"runtime_history_entry_{index}_must_be_session_only")

        if entry.persists_history is True:
            blockers.append(f"runtime_history_entry_{index}_may_not_persist_history")

    blockers.extend(state.blocking_flags)

    return blockers