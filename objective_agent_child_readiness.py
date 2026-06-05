from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

from objective_agent_parent_bridge import latest_child_agent_output_packet_from_node
from objective_agent_policy_packet_bridge import (
    OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.18.2
# IMMEDIATE CHILD PACKET READINESS AGGREGATOR
# ============================================================
#
# What this module does:
# - Given a selected parent ObjectiveTree node, inspect its immediate children.
# - Check whether each immediate child has a parent-readable packet attached.
# - Collect child packet summaries, artifact refs, packet ids, and state hints.
# - Return a parent-level readiness report for later parent consumption.
#
# What this module does NOT do:
# - It does not create child packets.
# - It does not run child agents.
# - It does not make the parent consume packets.
# - It does not run parent synthesis.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_CHILD_READINESS_VERSION = (
    "v5_18_2_immediate_child_packet_readiness_aggregator"
)

OBJECTIVE_AGENT_CHILD_READINESS_STATUS_READY = "ready"
OBJECTIVE_AGENT_CHILD_READINESS_STATUS_MISSING_PACKET = "missing_packet"
OBJECTIVE_AGENT_CHILD_READINESS_STATUS_BLOCKED = "blocked"
OBJECTIVE_AGENT_CHILD_READINESS_STATUS_UNKNOWN = "unknown"


@dataclass(frozen=True)
class ObjectiveAgentImmediateChildReadinessRecord:
    child_node_id: str
    child_node_label: str

    has_packet: bool = False
    packet_ready: bool = False
    trusted_packet: bool = False

    readiness_status: str = OBJECTIVE_AGENT_CHILD_READINESS_STATUS_UNKNOWN

    packet_id: str = ""
    parent_ready_summary: str = ""
    latest_agent_artifact_ref: str = ""

    agent_state_present: bool = False
    agent_id: str = ""
    agent_status: str = ""
    agent_cycle_index: int = 0

    policy_packet_bridge_version: str = ""
    policy_packet_status: str = ""
    policy_packet_attached: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentImmediateChildReadinessReport:
    version: str
    built: bool

    tree_id: str
    parent_node_id: str
    parent_node_label: str

    immediate_child_count: int = 0
    ready_child_count: int = 0
    missing_child_count: int = 0
    blocked_child_count: int = 0
    unknown_child_count: int = 0

    all_children_ready: bool = False

    child_records: list[ObjectiveAgentImmediateChildReadinessRecord] = field(
        default_factory=list
    )

    ready_child_node_ids: list[str] = field(default_factory=list)
    missing_child_node_ids: list[str] = field(default_factory=list)
    blocked_child_node_ids: list[str] = field(default_factory=list)
    unknown_child_node_ids: list[str] = field(default_factory=list)

    parent_consumption_ready: bool = False
    parent_consumption_summary: str = ""

    registry_valid: bool = False
    registry_state_count: int = 0

    built_at: str = ""

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _node_label(tree: Any, node_id: str) -> str:
    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ""

    if node_id not in tree.nodes_by_id:
        return ""

    node = tree.get_node(node_id)
    return _clean_text(getattr(node, "label", "")) or node_id


def _child_ids_for_parent(tree: Any, parent_node_id: str) -> list[str]:
    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return []

    if parent_node_id not in tree.nodes_by_id:
        return []

    parent_node = tree.get_node(parent_node_id)

    return list(getattr(parent_node, "child_objective_node_ids", []) or [])


def _blocked_report(
    *,
    tree: Any = None,
    parent_node_id: str = "",
    parent_node_label: str = "",
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
    built_at: Optional[str] = None,
) -> ObjectiveAgentImmediateChildReadinessReport:
    cleaned_parent_id = _clean_text(parent_node_id)

    return ObjectiveAgentImmediateChildReadinessReport(
        version=OBJECTIVE_AGENT_CHILD_READINESS_VERSION,
        built=False,
        tree_id=_tree_id(tree),
        parent_node_id=cleaned_parent_id,
        parent_node_label=(
            _clean_text(parent_node_label)
            or _node_label(tree, cleaned_parent_id)
        ),
        built_at=_clean_text(built_at) or _utc_now_iso(),
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def build_immediate_child_readiness_record(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    child_node_id: str,
) -> ObjectiveAgentImmediateChildReadinessRecord:
    """
    Build one readiness record for a parent's immediate child.

    This reads existing packet/state metadata only. It does not create, rerun,
    or mutate the child agent.
    """

    child_label = _node_label(tree, child_node_id)
    child_node = tree.get_node(child_node_id) if child_node_id in tree.nodes_by_id else None

    packet = (
        latest_child_agent_output_packet_from_node(child_node)
        if child_node is not None
        else None
    )

    state = None

    if registry is not None:
        state = get_objective_agent_state_for_node(
            registry,
            child_node_id,
        )

    state_metadata = dict(getattr(state, "metadata", {}) or {}) if state is not None else {}

    has_packet = packet is not None
    packet_id = _clean_text(getattr(packet, "packet_id", "")) if packet is not None else ""
    parent_ready_summary = (
        _clean_text(getattr(packet, "parent_ready_summary", ""))
        if packet is not None
        else ""
    )
    latest_artifact_ref = (
        _clean_text(getattr(packet, "latest_agent_artifact_ref", ""))
        if packet is not None
        else ""
    )

    policy_bridge_version = _clean_text(
        state_metadata.get("policy_packet_bridge_version", "")
    )
    policy_packet_status = _clean_text(
        state_metadata.get("policy_packet_status", "")
    )
    policy_packet_attached = bool(state_metadata.get("policy_packet_attached", False))

    trusted_packet = bool(
        has_packet
        and packet_id
        and parent_ready_summary
        and policy_bridge_version == OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION
    )

    packet_ready = bool(has_packet and packet_id and parent_ready_summary)

    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if not has_packet:
        readiness_status = OBJECTIVE_AGENT_CHILD_READINESS_STATUS_MISSING_PACKET
        blocking_flags.append("child_missing_packet")
    elif not packet_ready:
        readiness_status = OBJECTIVE_AGENT_CHILD_READINESS_STATUS_BLOCKED
        blocking_flags.append("child_packet_incomplete")
    elif not trusted_packet:
        readiness_status = OBJECTIVE_AGENT_CHILD_READINESS_STATUS_UNKNOWN
        warning_flags.append("child_packet_present_but_not_policy_trusted")
    else:
        readiness_status = OBJECTIVE_AGENT_CHILD_READINESS_STATUS_READY

    return ObjectiveAgentImmediateChildReadinessRecord(
        child_node_id=child_node_id,
        child_node_label=child_label,
        has_packet=has_packet,
        packet_ready=packet_ready,
        trusted_packet=trusted_packet,
        readiness_status=readiness_status,
        packet_id=packet_id,
        parent_ready_summary=parent_ready_summary,
        latest_agent_artifact_ref=latest_artifact_ref,
        agent_state_present=state is not None,
        agent_id=_clean_text(getattr(state, "agent_id", "")) if state is not None else "",
        agent_status=_clean_text(getattr(state, "status", "")) if state is not None else "",
        agent_cycle_index=int(getattr(state, "cycle_index", 0) or 0) if state is not None else 0,
        policy_packet_bridge_version=policy_bridge_version,
        policy_packet_status=policy_packet_status,
        policy_packet_attached=policy_packet_attached,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def build_parent_consumption_summary_from_child_records(
    *,
    parent_node_label: str,
    child_records: list[ObjectiveAgentImmediateChildReadinessRecord],
) -> str:
    ready_records = [
        record
        for record in child_records
        if record.readiness_status == OBJECTIVE_AGENT_CHILD_READINESS_STATUS_READY
    ]

    if not ready_records:
        return f"{parent_node_label} has no ready immediate child packets."

    lines = [
        f"{parent_node_label} has {len(ready_records)} ready immediate child packet(s)."
    ]

    for record in ready_records:
        summary = _clean_text(record.parent_ready_summary)
        artifact_ref = _clean_text(record.latest_agent_artifact_ref)

        line = f"- {record.child_node_label}: {summary}"

        if artifact_ref:
            line += f" Latest artifact: {artifact_ref}."

        lines.append(line)

    return "\n".join(lines).strip()


def build_immediate_child_packet_readiness_report(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    parent_node_id: str,
    built_at: Optional[str] = None,
) -> ObjectiveAgentImmediateChildReadinessReport:
    """
    Build a readiness report for a parent node's immediate children.

    This is the parent-side scanner. It only reads child packet state.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_parent_id = _clean_text(parent_node_id)
    actual_built_at = _clean_text(built_at) or _utc_now_iso()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return _blocked_report(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            message="Cannot build child readiness report: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
            built_at=actual_built_at,
        )

    if cleaned_parent_id not in tree.nodes_by_id:
        return _blocked_report(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            message="Cannot build child readiness report: parent node missing.",
            blocking_flags=["parent_node_missing"],
            built_at=actual_built_at,
        )

    parent_label = _node_label(tree, cleaned_parent_id)
    child_ids = _child_ids_for_parent(tree, cleaned_parent_id)

    if not child_ids:
        return _blocked_report(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            parent_node_label=parent_label,
            message="Cannot build child readiness report: parent has no immediate children.",
            blocking_flags=["parent_has_no_immediate_children"],
            built_at=actual_built_at,
        )

    child_records = [
        build_immediate_child_readiness_record(
            tree=tree,
            registry=registry,
            child_node_id=child_node_id,
        )
        for child_node_id in child_ids
    ]

    ready_child_node_ids = [
        record.child_node_id
        for record in child_records
        if record.readiness_status == OBJECTIVE_AGENT_CHILD_READINESS_STATUS_READY
    ]

    missing_child_node_ids = [
        record.child_node_id
        for record in child_records
        if record.readiness_status == OBJECTIVE_AGENT_CHILD_READINESS_STATUS_MISSING_PACKET
    ]

    blocked_child_node_ids = [
        record.child_node_id
        for record in child_records
        if record.readiness_status == OBJECTIVE_AGENT_CHILD_READINESS_STATUS_BLOCKED
    ]

    unknown_child_node_ids = [
        record.child_node_id
        for record in child_records
        if record.readiness_status == OBJECTIVE_AGENT_CHILD_READINESS_STATUS_UNKNOWN
    ]

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    for record in child_records:
        warning_flags.extend(
            f"{record.child_node_label}:{flag}"
            for flag in record.warning_flags
        )
        blocking_flags.extend(
            f"{record.child_node_label}:{flag}"
            for flag in record.blocking_flags
        )

    registry_validation = validate_objective_agent_registry(registry)
    warning_flags.extend(registry_validation.warning_flags)
    blocking_flags.extend(registry_validation.blocking_flags)

    ready_count = len(ready_child_node_ids)
    missing_count = len(missing_child_node_ids)
    blocked_count = len(blocked_child_node_ids)
    unknown_count = len(unknown_child_node_ids)

    all_children_ready = (
        ready_count == len(child_ids)
        and missing_count == 0
        and blocked_count == 0
        and unknown_count == 0
    )

    parent_consumption_summary = build_parent_consumption_summary_from_child_records(
        parent_node_label=parent_label,
        child_records=child_records,
    )

    parent_consumption_ready = bool(
        all_children_ready
        and registry_validation.is_valid
        and not blocking_flags
    )

    built = bool(registry_validation.is_valid)

    return ObjectiveAgentImmediateChildReadinessReport(
        version=OBJECTIVE_AGENT_CHILD_READINESS_VERSION,
        built=built,
        tree_id=_tree_id(tree),
        parent_node_id=cleaned_parent_id,
        parent_node_label=parent_label,
        immediate_child_count=len(child_ids),
        ready_child_count=ready_count,
        missing_child_count=missing_count,
        blocked_child_count=blocked_count,
        unknown_child_count=unknown_count,
        all_children_ready=all_children_ready,
        child_records=child_records,
        ready_child_node_ids=ready_child_node_ids,
        missing_child_node_ids=missing_child_node_ids,
        blocked_child_node_ids=blocked_child_node_ids,
        unknown_child_node_ids=unknown_child_node_ids,
        parent_consumption_ready=parent_consumption_ready,
        parent_consumption_summary=parent_consumption_summary,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        built_at=actual_built_at,
        message=(
            f"{parent_label} immediate child packets are ready for parent consumption."
            if parent_consumption_ready
            else f"{parent_label} immediate child packets are not ready for parent consumption."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_immediate_child_packet_readiness_report(
    report: ObjectiveAgentImmediateChildReadinessReport,
) -> str:
    lines = [
        "IMMEDIATE CHILD PACKET READINESS REPORT",
        "=======================================",
        f"Version: {report.version}",
        f"Built: {report.built}",
        f"Parent: {report.parent_node_label} [{report.parent_node_id}]",
        f"Immediate children: {report.immediate_child_count}",
        f"Ready children: {report.ready_child_count}",
        f"Missing children: {report.missing_child_count}",
        f"Blocked children: {report.blocked_child_count}",
        f"Unknown children: {report.unknown_child_count}",
        f"All children ready: {report.all_children_ready}",
        f"Parent consumption ready: {report.parent_consumption_ready}",
        f"Registry valid: {report.registry_valid}",
        f"Registry state count: {report.registry_state_count}",
        f"Built at: {report.built_at}",
    ]

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.child_records:
        lines.extend(["", "Child readiness:"])
        for record in report.child_records:
            lines.append(
                f"- {record.child_node_label}: "
                f"status={record.readiness_status}, "
                f"trusted={record.trusted_packet}, "
                f"packet_id={record.packet_id}"
            )

            if record.parent_ready_summary:
                lines.append(f"  summary: {record.parent_ready_summary}")

    if report.parent_consumption_summary:
        lines.extend(
            [
                "",
                "Parent consumption summary:",
                report.parent_consumption_summary,
            ]
        )

    if report.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    return "\n".join(lines).strip()