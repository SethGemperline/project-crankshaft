from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from typing import Any, Optional


# ============================================================
# PROJECT CRANKSHAFT V5.42.3
# CANONICAL TRACE OWNERSHIP REGISTRY
# ============================================================
#
# What this module does:
# - Stores the latest runtime trace record per ObjectiveAgent node_id.
# - Stores the latest result ref per ObjectiveAgent node_id.
# - Provides a canonical backend-owned trace lookup surface for UI panels.
#
# Boundary:
# - Backend registry only.
# - Does not call the runtime bridge.
# - Does not call PyQt6.
# - Does not execute runtime steps.
# - Does not mutate ObjectiveTree structure.
# - Does not mutate RuntimeTopology.
# - Does not create RuntimeTasks.
# - Does not call a live provider.
# - Does not route or control Judgment.
# - Does not enable organic growth.


CRANKSHAFT_TRACE_REGISTRY_VERSION = "v5_42_3_trace_ownership_registry"
CRANKSHAFT_TRACE_REGISTRY_KIND = "crankshaft_trace_registry"

CRANKSHAFT_TRACE_REGISTRY_STATUS_EMPTY = "crankshaft_trace_registry_empty"
CRANKSHAFT_TRACE_REGISTRY_STATUS_READY = "crankshaft_trace_registry_ready"


@dataclass(frozen=True)
class CrankshaftTraceRegistry:
    version: str = CRANKSHAFT_TRACE_REGISTRY_VERSION
    registry_kind: str = CRANKSHAFT_TRACE_REGISTRY_KIND

    latest_trace_by_node_id: dict[str, Any] = field(default_factory=dict)
    latest_result_ref_by_node_id: dict[str, str] = field(default_factory=dict)

    update_count: int = 0

    stores_latest_trace_per_node: bool = True
    stores_latest_result_ref_per_node: bool = True
    immutable_entry_updates: bool = True

    # Protected boundaries.
    calls_runtime_bridge: bool = False
    imports_pyqt6: bool = False
    executes_runtime_step: bool = False
    calls_live_provider: bool = False
    mutates_objective_tree_structure: bool = False
    mutates_runtime_topology: bool = False
    creates_runtime_tasks: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "registry_kind": self.registry_kind,
            "latest_trace_by_node_id": {
                node_id: _trace_to_dict(trace)
                for node_id, trace in self.latest_trace_by_node_id.items()
            },
            "latest_result_ref_by_node_id": dict(self.latest_result_ref_by_node_id),
            "tracked_node_ids": sorted(
                set(self.latest_trace_by_node_id.keys())
                | set(self.latest_result_ref_by_node_id.keys())
            ),
            "trace_count": len(self.latest_trace_by_node_id),
            "result_ref_count": len(self.latest_result_ref_by_node_id),
            "update_count": self.update_count,
            "stores_latest_trace_per_node": self.stores_latest_trace_per_node,
            "stores_latest_result_ref_per_node": self.stores_latest_result_ref_per_node,
            "immutable_entry_updates": self.immutable_entry_updates,
            "calls_runtime_bridge": self.calls_runtime_bridge,
            "imports_pyqt6": self.imports_pyqt6,
            "executes_runtime_step": self.executes_runtime_step,
            "calls_live_provider": self.calls_live_provider,
            "mutates_objective_tree_structure": self.mutates_objective_tree_structure,
            "mutates_runtime_topology": self.mutates_runtime_topology,
            "creates_runtime_tasks": self.creates_runtime_tasks,
            "routes_or_controls_judgment": self.routes_or_controls_judgment,
            "organic_growth_enabled": self.organic_growth_enabled,
            "warning_flags": list(self.warning_flags),
            "blocking_flags": list(self.blocking_flags),
        }


@dataclass(frozen=True)
class CrankshaftCanonicalTraceRecord:
    trace_id: str
    node_id: str
    selected_step_type: str = ""
    step_type: str = ""
    result_ref: str = ""
    result_summary: str = ""
    current_stage_name: str = ""
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CrankshaftTraceRegistryUpdateResult:
    version: str
    updated: bool

    node_id: str
    trace_stored: bool
    result_ref_stored: bool

    updated_registry: CrankshaftTraceRegistry

    latest_result_ref: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["updated_registry"] = self.updated_registry.to_dict()
        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _trace_to_dict(trace: Any) -> Any:
    if trace is None:
        return None

    if hasattr(trace, "to_dict") and callable(trace.to_dict):
        return trace.to_dict()

    if hasattr(trace, "__dataclass_fields__"):
        return asdict(trace)

    if isinstance(trace, dict):
        return dict(trace)

    return {
        "trace_repr": repr(trace),
    }


def _attr_or_dict_value(obj: Any, field_name: str, default: Any = "") -> Any:
    if obj is None:
        return default

    if isinstance(obj, dict):
        return obj.get(field_name, default)

    return getattr(obj, field_name, default)


def _first_ref_id(refs: Any) -> str:
    try:
        ref_list = list(refs or [])
    except TypeError:
        return ""

    for ref in ref_list:
        ref_id = _clean_text(_attr_or_dict_value(ref, "ref_id", ""))
        if ref_id:
            return ref_id

    return ""


def infer_node_id_from_trace_record(trace_record: Any) -> str:
    direct_candidates = [
        "node_id",
        "objective_node_id",
        "agent_node_id",
        "source_node_id",
        "target_node_id",
    ]

    for field_name in direct_candidates:
        value = _clean_text(_attr_or_dict_value(trace_record, field_name, ""))
        if value:
            return value

    executed_step = _attr_or_dict_value(trace_record, "executed_step", None)
    selected_step = _attr_or_dict_value(trace_record, "selected_step", None)

    for step in [executed_step, selected_step, trace_record]:
        value = _first_ref_id(_attr_or_dict_value(step, "target_refs", []))
        if value:
            return value

        value = _first_ref_id(_attr_or_dict_value(step, "source_refs", []))
        if value:
            return value

    metadata = _attr_or_dict_value(trace_record, "metadata", {}) or {}

    if isinstance(metadata, dict):
        for field_name in direct_candidates:
            value = _clean_text(metadata.get(field_name, ""))
            if value:
                return value

    return ""


def infer_result_ref_from_trace_record(trace_record: Any) -> str:
    direct_candidates = [
        "result_ref",
        "last_result_ref",
        "selected_result_ref",
    ]

    for field_name in direct_candidates:
        value = _clean_text(_attr_or_dict_value(trace_record, field_name, ""))
        if value:
            return value

    handler_result = _attr_or_dict_value(trace_record, "handler_result", None)
    value = _clean_text(_attr_or_dict_value(handler_result, "result_ref", ""))

    if value:
        return value

    return ""


def make_crankshaft_trace_registry() -> CrankshaftTraceRegistry:
    return CrankshaftTraceRegistry()


def get_latest_trace(
    registry: Optional[CrankshaftTraceRegistry],
    node_id: str,
) -> Any:
    if registry is None:
        return None

    return registry.latest_trace_by_node_id.get(_clean_text(node_id))


def get_latest_result_ref(
    registry: Optional[CrankshaftTraceRegistry],
    node_id: str,
) -> str:
    if registry is None:
        return ""

    return registry.latest_result_ref_by_node_id.get(_clean_text(node_id), "")


def set_latest_trace(
    *,
    registry: Optional[CrankshaftTraceRegistry],
    node_id: str,
    trace_record: Any,
) -> CrankshaftTraceRegistryUpdateResult:
    if registry is None:
        registry = make_crankshaft_trace_registry()

    cleaned_node_id = _clean_text(node_id)
    blocking_flags: list[str] = []

    if not cleaned_node_id:
        blocking_flags.append("trace_registry_missing_node_id")

    if trace_record is None:
        blocking_flags.append("trace_registry_missing_trace_record")

    if blocking_flags:
        return CrankshaftTraceRegistryUpdateResult(
            version=CRANKSHAFT_TRACE_REGISTRY_VERSION,
            updated=False,
            node_id=cleaned_node_id,
            trace_stored=False,
            result_ref_stored=False,
            updated_registry=registry,
            blocking_flags=blocking_flags,
        )

    latest_trace_by_node_id = dict(registry.latest_trace_by_node_id)
    latest_trace_by_node_id[cleaned_node_id] = trace_record

    updated_registry = replace(
        registry,
        latest_trace_by_node_id=latest_trace_by_node_id,
        update_count=registry.update_count + 1,
    )

    return CrankshaftTraceRegistryUpdateResult(
        version=CRANKSHAFT_TRACE_REGISTRY_VERSION,
        updated=True,
        node_id=cleaned_node_id,
        trace_stored=True,
        result_ref_stored=False,
        updated_registry=updated_registry,
    )


def set_latest_result_ref(
    *,
    registry: Optional[CrankshaftTraceRegistry],
    node_id: str,
    result_ref: str,
) -> CrankshaftTraceRegistryUpdateResult:
    if registry is None:
        registry = make_crankshaft_trace_registry()

    cleaned_node_id = _clean_text(node_id)
    cleaned_result_ref = _clean_text(result_ref)
    blocking_flags: list[str] = []

    if not cleaned_node_id:
        blocking_flags.append("trace_registry_missing_node_id")

    if not cleaned_result_ref:
        blocking_flags.append("trace_registry_missing_result_ref")

    if blocking_flags:
        return CrankshaftTraceRegistryUpdateResult(
            version=CRANKSHAFT_TRACE_REGISTRY_VERSION,
            updated=False,
            node_id=cleaned_node_id,
            trace_stored=False,
            result_ref_stored=False,
            updated_registry=registry,
            blocking_flags=blocking_flags,
        )

    latest_result_ref_by_node_id = dict(registry.latest_result_ref_by_node_id)
    latest_result_ref_by_node_id[cleaned_node_id] = cleaned_result_ref

    updated_registry = replace(
        registry,
        latest_result_ref_by_node_id=latest_result_ref_by_node_id,
        update_count=registry.update_count + 1,
    )

    return CrankshaftTraceRegistryUpdateResult(
        version=CRANKSHAFT_TRACE_REGISTRY_VERSION,
        updated=True,
        node_id=cleaned_node_id,
        trace_stored=False,
        result_ref_stored=True,
        updated_registry=updated_registry,
        latest_result_ref=cleaned_result_ref,
    )


def update_trace_registry_after_step(
    *,
    registry: Optional[CrankshaftTraceRegistry],
    trace_record: Any,
    node_id: str = "",
    result_ref: str = "",
) -> CrankshaftTraceRegistryUpdateResult:
    if registry is None:
        registry = make_crankshaft_trace_registry()

    cleaned_node_id = _clean_text(node_id) or infer_node_id_from_trace_record(trace_record)
    cleaned_result_ref = _clean_text(result_ref) or infer_result_ref_from_trace_record(trace_record)

    blocking_flags: list[str] = []

    if not cleaned_node_id:
        blocking_flags.append("trace_registry_could_not_infer_node_id")

    if trace_record is None:
        blocking_flags.append("trace_registry_missing_trace_record")

    if not cleaned_result_ref:
        blocking_flags.append("trace_registry_missing_result_ref")

    if blocking_flags:
        return CrankshaftTraceRegistryUpdateResult(
            version=CRANKSHAFT_TRACE_REGISTRY_VERSION,
            updated=False,
            node_id=cleaned_node_id,
            trace_stored=False,
            result_ref_stored=False,
            updated_registry=registry,
            blocking_flags=blocking_flags,
        )

    latest_trace_by_node_id = dict(registry.latest_trace_by_node_id)
    latest_result_ref_by_node_id = dict(registry.latest_result_ref_by_node_id)

    latest_trace_by_node_id[cleaned_node_id] = trace_record
    latest_result_ref_by_node_id[cleaned_node_id] = cleaned_result_ref

    updated_registry = replace(
        registry,
        latest_trace_by_node_id=latest_trace_by_node_id,
        latest_result_ref_by_node_id=latest_result_ref_by_node_id,
        update_count=registry.update_count + 1,
    )

    return CrankshaftTraceRegistryUpdateResult(
        version=CRANKSHAFT_TRACE_REGISTRY_VERSION,
        updated=True,
        node_id=cleaned_node_id,
        trace_stored=True,
        result_ref_stored=True,
        updated_registry=updated_registry,
        latest_result_ref=cleaned_result_ref,
    )


def make_canonical_trace_record_from_step_result(
    *,
    step_result: Any,
    node_id: str = "",
) -> CrankshaftCanonicalTraceRecord:
    selected_step_type = _clean_text(
        _attr_or_dict_value(step_result, "selected_step_type", "")
    )
    result_ref = _clean_text(_attr_or_dict_value(step_result, "result_ref", ""))
    result_summary = _clean_text(_attr_or_dict_value(step_result, "result_summary", ""))

    trace_report = _attr_or_dict_value(step_result, "trace_report", None)
    executed_step = _attr_or_dict_value(step_result, "executed_step", None)

    inferred_node_id = (
        _clean_text(node_id)
        or infer_node_id_from_trace_record(trace_report)
        or infer_node_id_from_trace_record(step_result)
        or infer_node_id_from_trace_record(executed_step)
    )

    trace_id = (
        _clean_text(_attr_or_dict_value(trace_report, "trace_id", ""))
        or _clean_text(_attr_or_dict_value(step_result, "trace_id", ""))
        or _clean_text(_attr_or_dict_value(step_result, "one_step_id", ""))
        or _clean_text(_attr_or_dict_value(step_result, "result_id", ""))
        or f"trace_{selected_step_type or 'runtime_step'}_{inferred_node_id or 'unknown'}"
    )

    blocking_flags = _attr_or_dict_value(step_result, "blocking_flags", []) or []

    try:
        cleaned_blocking_flags = [
            _clean_text(flag)
            for flag in list(blocking_flags)
            if _clean_text(flag)
        ]
    except TypeError:
        cleaned_blocking_flags = []

    return CrankshaftCanonicalTraceRecord(
        trace_id=trace_id,
        node_id=inferred_node_id,
        selected_step_type=selected_step_type,
        step_type=selected_step_type,
        result_ref=result_ref,
        result_summary=result_summary,
        current_stage_name=selected_step_type,
        blocking_flags=cleaned_blocking_flags,
        metadata={
            "v5_42_slice": "V5.42.3",
            "source_trace_report_present": trace_report is not None,
            "source_step_result_type": type(step_result).__name__,
            "canonicalized_for_trace_registry": True,
        },
    )


def validate_crankshaft_trace_registry(
    registry: Optional[CrankshaftTraceRegistry],
) -> list[str]:
    blockers: list[str] = []

    if registry is None:
        return ["missing_crankshaft_trace_registry"]

    if registry.version != CRANKSHAFT_TRACE_REGISTRY_VERSION:
        blockers.append("invalid_trace_registry_version")

    if registry.registry_kind != CRANKSHAFT_TRACE_REGISTRY_KIND:
        blockers.append("invalid_trace_registry_kind")

    if not isinstance(registry.latest_trace_by_node_id, dict):
        blockers.append("trace_registry_latest_trace_store_must_be_dict")

    if not isinstance(registry.latest_result_ref_by_node_id, dict):
        blockers.append("trace_registry_latest_result_ref_store_must_be_dict")

    required_true_flags = {
        "stores_latest_trace_per_node": registry.stores_latest_trace_per_node,
        "stores_latest_result_ref_per_node": registry.stores_latest_result_ref_per_node,
        "immutable_entry_updates": registry.immutable_entry_updates,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"trace_registry_requires_{flag_name}")

    forbidden_true_flags = {
        "calls_runtime_bridge": registry.calls_runtime_bridge,
        "imports_pyqt6": registry.imports_pyqt6,
        "executes_runtime_step": registry.executes_runtime_step,
        "calls_live_provider": registry.calls_live_provider,
        "mutates_objective_tree_structure": registry.mutates_objective_tree_structure,
        "mutates_runtime_topology": registry.mutates_runtime_topology,
        "creates_runtime_tasks": registry.creates_runtime_tasks,
        "routes_or_controls_judgment": registry.routes_or_controls_judgment,
        "organic_growth_enabled": registry.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"trace_registry_may_not_{flag_name}")

    blockers.extend(registry.blocking_flags)

    return blockers