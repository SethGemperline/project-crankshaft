from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

from objective_agent_any_node_upward_packet import (
    OBJECTIVE_AGENT_ANY_NODE_UPWARD_PACKET_VERSION,
)
from objective_agent_node_family_resolver import (
    OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION,
    ObjectiveAgentNodeFamilyResolution,
    resolve_objective_agent_node_family,
)
from objective_agent_parent_bridge import latest_child_agent_output_packet_from_node
from objective_agent_parent_packet_bridge import (
    OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.20.1
# WORKSTREAM PACKET READINESS AGGREGATOR
# ============================================================
#
# What this module does:
# - Given a higher/root ObjectiveTree node, inspect its immediate children as
#   workstream children.
# - Check whether each immediate workstream child has an upward-visible packet.
# - Return a readiness report for later higher/root consumption.
#
# What this module does NOT do:
# - It does not create workstream packets.
# - It does not run lower child agents.
# - It does not run intermediate parent consumption.
# - It does not run higher/root consumption.
# - It does not build higher/root output.
# - It does not scrape grandchildren.
# - It does not gather raw descendant leaf task internals.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_WORKSTREAM_READINESS_VERSION = (
    "v5_20_1_workstream_packet_readiness_aggregator"
)

OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_READY = "ready"
OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_MISSING_PACKET = "missing_packet"
OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_BLOCKED = "blocked"
OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_UNKNOWN = "unknown"


@dataclass(frozen=True)
class ObjectiveAgentWorkstreamReadinessRecord:
    workstream_node_id: str
    workstream_node_label: str
    workstream_depth: int = 0
    workstream_child_count: int = 0

    has_packet: bool = False
    packet_ready: bool = False
    trusted_workstream_packet: bool = False

    readiness_status: str = OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_UNKNOWN

    packet_id: str = ""
    workstream_ready_summary: str = ""
    latest_agent_artifact_ref: str = ""

    agent_state_present: bool = False
    agent_id: str = ""
    agent_status: str = ""
    agent_cycle_index: int = 0

    parent_packet_bridge_version: str = ""
    any_node_upward_packet_version: str = ""
    parent_packet_attached: bool = False
    node_can_now_act_as_workstream_child: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentWorkstreamReadinessReport:
    version: str
    built: bool

    tree_id: str
    higher_node_id: str
    higher_node_label: str

    family_resolved: bool = False
    higher_node_depth: int = 0
    higher_node_has_children: bool = False
    higher_node_can_consume_workstreams: bool = False

    immediate_workstream_count: int = 0
    ready_workstream_count: int = 0
    missing_workstream_count: int = 0
    blocked_workstream_count: int = 0
    unknown_workstream_count: int = 0

    all_workstreams_ready: bool = False
    partial_workstream_readiness: bool = False
    higher_consumption_ready: bool = False

    workstream_records: list[ObjectiveAgentWorkstreamReadinessRecord] = field(
        default_factory=list
    )

    ready_workstream_node_ids: list[str] = field(default_factory=list)
    missing_workstream_node_ids: list[str] = field(default_factory=list)
    blocked_workstream_node_ids: list[str] = field(default_factory=list)
    unknown_workstream_node_ids: list[str] = field(default_factory=list)

    higher_consumption_summary: str = ""

    node_family_resolver_version: str = OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION
    parent_packet_bridge_version: str = OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION
    any_node_upward_packet_version: str = OBJECTIVE_AGENT_ANY_NODE_UPWARD_PACKET_VERSION

    family_resolution: Optional[ObjectiveAgentNodeFamilyResolution] = None

    registry_valid: bool = False
    registry_state_count: int = 0

    built_at: str = ""

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.family_resolution is not None:
            payload["family_resolution"] = self.family_resolution.to_dict()

        return payload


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


def _child_ids(node: Any) -> list[str]:
    return list(getattr(node, "child_objective_node_ids", []) or [])


def _blocked_report(
    *,
    tree: Any = None,
    higher_node_id: str = "",
    higher_node_label: str = "",
    family_resolution: Optional[ObjectiveAgentNodeFamilyResolution] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
    built_at: Optional[str] = None,
) -> ObjectiveAgentWorkstreamReadinessReport:
    return ObjectiveAgentWorkstreamReadinessReport(
        version=OBJECTIVE_AGENT_WORKSTREAM_READINESS_VERSION,
        built=False,
        tree_id=_tree_id(tree),
        higher_node_id=_clean_text(higher_node_id),
        higher_node_label=(
            _clean_text(higher_node_label)
            or _clean_text(getattr(family_resolution, "selected_node_label", ""))
        ),
        family_resolved=(
            bool(family_resolution.resolved)
            if family_resolution is not None
            else False
        ),
        higher_node_depth=(
            int(getattr(family_resolution, "selected_depth", 0) or 0)
            if family_resolution is not None
            else 0
        ),
        higher_node_has_children=(
            bool(getattr(family_resolution, "immediate_child_count", 0))
            if family_resolution is not None
            else False
        ),
        immediate_workstream_count=(
            int(getattr(family_resolution, "immediate_child_count", 0) or 0)
            if family_resolution is not None
            else 0
        ),
        family_resolution=family_resolution,
        built_at=_clean_text(built_at) or _utc_now_iso(),
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def build_workstream_readiness_record(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    workstream_node_id: str,
) -> ObjectiveAgentWorkstreamReadinessRecord:
    """
    Build one readiness record for a higher node's immediate workstream child.

    This reads existing upward packet state only. It does not create or rerun
    the workstream node.
    """

    workstream_label = _node_label(tree, workstream_node_id)
    workstream_node = (
        tree.get_node(workstream_node_id)
        if tree is not None
        and isinstance(getattr(tree, "nodes_by_id", None), dict)
        and workstream_node_id in tree.nodes_by_id
        else None
    )

    packet = (
        latest_child_agent_output_packet_from_node(workstream_node)
        if workstream_node is not None
        else None
    )

    state = None

    if registry is not None:
        state = get_objective_agent_state_for_node(
            registry,
            workstream_node_id,
        )

    state_metadata = dict(getattr(state, "metadata", {}) or {}) if state is not None else {}

    has_packet = packet is not None
    packet_id = _clean_text(getattr(packet, "packet_id", "")) if packet is not None else ""
    ready_summary = (
        _clean_text(getattr(packet, "parent_ready_summary", ""))
        if packet is not None
        else ""
    )
    latest_artifact_ref = (
        _clean_text(getattr(packet, "latest_agent_artifact_ref", ""))
        if packet is not None
        else ""
    )

    parent_packet_bridge_version = _clean_text(
        state_metadata.get("parent_packet_bridge_version", "")
    )
    any_node_upward_packet_version = _clean_text(
        state_metadata.get("any_node_upward_packet_version", "")
    )
    parent_packet_attached = bool(
        state_metadata.get("parent_packet_attached", False)
        or state_metadata.get("parent_packet_id", "")
    )
    node_can_now_act_as_workstream_child = bool(
        state_metadata.get("node_can_now_act_as_workstream_child", False)
    )

    trusted_workstream_packet = bool(
        has_packet
        and packet_id
        and ready_summary
        and parent_packet_bridge_version == OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION
        and node_can_now_act_as_workstream_child
    )

    packet_ready = bool(has_packet and packet_id and ready_summary)

    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if not has_packet:
        readiness_status = OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_MISSING_PACKET
        blocking_flags.append("workstream_missing_packet")
    elif not packet_ready:
        readiness_status = OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_BLOCKED
        blocking_flags.append("workstream_packet_incomplete")
    elif not trusted_workstream_packet:
        readiness_status = OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_UNKNOWN
        warning_flags.append("workstream_packet_present_but_not_trusted")
    else:
        readiness_status = OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_READY

    return ObjectiveAgentWorkstreamReadinessRecord(
        workstream_node_id=workstream_node_id,
        workstream_node_label=workstream_label,
        workstream_depth=(
            int(getattr(workstream_node, "depth", 0) or 0)
            if workstream_node is not None
            else 0
        ),
        workstream_child_count=(
            len(_child_ids(workstream_node))
            if workstream_node is not None
            else 0
        ),
        has_packet=has_packet,
        packet_ready=packet_ready,
        trusted_workstream_packet=trusted_workstream_packet,
        readiness_status=readiness_status,
        packet_id=packet_id,
        workstream_ready_summary=ready_summary,
        latest_agent_artifact_ref=latest_artifact_ref,
        agent_state_present=state is not None,
        agent_id=_clean_text(getattr(state, "agent_id", "")) if state is not None else "",
        agent_status=_clean_text(getattr(state, "status", "")) if state is not None else "",
        agent_cycle_index=int(getattr(state, "cycle_index", 0) or 0) if state is not None else 0,
        parent_packet_bridge_version=parent_packet_bridge_version,
        any_node_upward_packet_version=any_node_upward_packet_version,
        parent_packet_attached=parent_packet_attached,
        node_can_now_act_as_workstream_child=node_can_now_act_as_workstream_child,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def build_higher_consumption_summary_from_workstream_records(
    *,
    higher_node_label: str,
    workstream_records: list[ObjectiveAgentWorkstreamReadinessRecord],
) -> str:
    ready_records = [
        record
        for record in workstream_records
        if record.readiness_status == OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_READY
    ]

    if not ready_records:
        return f"{higher_node_label} has no ready immediate workstream packets."

    lines = [
        f"{higher_node_label} has {len(ready_records)} ready immediate workstream packet(s)."
    ]

    for record in ready_records:
        line = f"- {record.workstream_node_label}: {record.workstream_ready_summary}"

        if record.latest_agent_artifact_ref:
            line += f" Latest artifact: {record.latest_agent_artifact_ref}."

        lines.append(line)

    return "\n".join(lines).strip()


def build_workstream_packet_readiness_report(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    higher_node_id: str,
    built_at: Optional[str] = None,
    require_all_workstreams_ready: bool = False,
) -> ObjectiveAgentWorkstreamReadinessReport:
    """
    Build workstream packet readiness for a higher/root node.

    This only reads immediate child/workstream packets.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_higher_id = _clean_text(higher_node_id)
    actual_built_at = _clean_text(built_at) or _utc_now_iso()

    family_resolution = resolve_objective_agent_node_family(
        tree=tree,
        selected_node_id=cleaned_higher_id,
    )

    if not family_resolution.resolved:
        return _blocked_report(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            family_resolution=family_resolution,
            built_at=actual_built_at,
            message="Cannot build workstream readiness: higher node family did not resolve.",
            warning_flags=list(family_resolution.warning_flags),
            blocking_flags=list(
                family_resolution.blocking_flags
                or ["higher_node_family_not_resolved"]
            ),
        )

    profile = family_resolution.role_profile

    if profile is None:
        return _blocked_report(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            higher_node_label=family_resolution.selected_node_label,
            family_resolution=family_resolution,
            built_at=actual_built_at,
            message="Cannot build workstream readiness: higher node role profile missing.",
            warning_flags=list(family_resolution.warning_flags),
            blocking_flags=["missing_higher_node_role_profile"],
        )

    if not profile.has_children:
        return _blocked_report(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            higher_node_label=family_resolution.selected_node_label,
            family_resolution=family_resolution,
            built_at=actual_built_at,
            message="Cannot build workstream readiness: higher node has no immediate workstream children.",
            warning_flags=list(family_resolution.warning_flags),
            blocking_flags=["higher_node_has_no_immediate_workstreams"],
        )

    workstream_records = [
        build_workstream_readiness_record(
            tree=tree,
            registry=registry,
            workstream_node_id=workstream_node_id,
        )
        for workstream_node_id in family_resolution.immediate_child_node_ids
    ]

    ready_workstream_node_ids = [
        record.workstream_node_id
        for record in workstream_records
        if record.readiness_status == OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_READY
    ]

    missing_workstream_node_ids = [
        record.workstream_node_id
        for record in workstream_records
        if record.readiness_status
        == OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_MISSING_PACKET
    ]

    blocked_workstream_node_ids = [
        record.workstream_node_id
        for record in workstream_records
        if record.readiness_status == OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_BLOCKED
    ]

    unknown_workstream_node_ids = [
        record.workstream_node_id
        for record in workstream_records
        if record.readiness_status == OBJECTIVE_AGENT_WORKSTREAM_READINESS_STATUS_UNKNOWN
    ]

    warning_flags: list[str] = list(family_resolution.warning_flags)
    blocking_flags: list[str] = []

    for record in workstream_records:
        warning_flags.extend(
            f"{record.workstream_node_label}:{flag}"
            for flag in record.warning_flags
        )
        blocking_flags.extend(
            f"{record.workstream_node_label}:{flag}"
            for flag in record.blocking_flags
        )

    registry_validation = validate_objective_agent_registry(registry)
    warning_flags.extend(registry_validation.warning_flags)
    blocking_flags.extend(registry_validation.blocking_flags)

    ready_count = len(ready_workstream_node_ids)
    missing_count = len(missing_workstream_node_ids)
    blocked_count = len(blocked_workstream_node_ids)
    unknown_count = len(unknown_workstream_node_ids)

    all_workstreams_ready = (
        ready_count == len(workstream_records)
        and missing_count == 0
        and blocked_count == 0
        and unknown_count == 0
    )

    partial_workstream_readiness = ready_count > 0

    if require_all_workstreams_ready:
        higher_consumption_ready = all_workstreams_ready
    else:
        higher_consumption_ready = partial_workstream_readiness

    higher_consumption_ready = bool(
        higher_consumption_ready
        and profile.can_consume_child_packets
        and registry_validation.is_valid
    )

    if not require_all_workstreams_ready:
        blocking_flags = [
            flag
            for flag in blocking_flags
            if "workstream_missing_packet" not in flag
        ]

    if require_all_workstreams_ready and not all_workstreams_ready:
        if "not_all_workstreams_ready" not in blocking_flags:
            blocking_flags.append("not_all_workstreams_ready")

    built = bool(family_resolution.resolved and registry_validation.is_valid)

    higher_consumption_summary = build_higher_consumption_summary_from_workstream_records(
        higher_node_label=family_resolution.selected_node_label,
        workstream_records=workstream_records,
    )

    return ObjectiveAgentWorkstreamReadinessReport(
        version=OBJECTIVE_AGENT_WORKSTREAM_READINESS_VERSION,
        built=built,
        tree_id=family_resolution.tree_id,
        higher_node_id=cleaned_higher_id,
        higher_node_label=family_resolution.selected_node_label,
        family_resolved=family_resolution.resolved,
        higher_node_depth=family_resolution.selected_depth,
        higher_node_has_children=profile.has_children,
        higher_node_can_consume_workstreams=profile.can_consume_child_packets,
        immediate_workstream_count=len(workstream_records),
        ready_workstream_count=ready_count,
        missing_workstream_count=missing_count,
        blocked_workstream_count=blocked_count,
        unknown_workstream_count=unknown_count,
        all_workstreams_ready=all_workstreams_ready,
        partial_workstream_readiness=partial_workstream_readiness,
        higher_consumption_ready=higher_consumption_ready,
        workstream_records=workstream_records,
        ready_workstream_node_ids=ready_workstream_node_ids,
        missing_workstream_node_ids=missing_workstream_node_ids,
        blocked_workstream_node_ids=blocked_workstream_node_ids,
        unknown_workstream_node_ids=unknown_workstream_node_ids,
        higher_consumption_summary=higher_consumption_summary,
        family_resolution=family_resolution,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        built_at=actual_built_at,
        message=(
            f"{family_resolution.selected_node_label} has workstream packet input ready for higher/root consumption."
            if higher_consumption_ready
            else f"{family_resolution.selected_node_label} does not yet have workstream packet input ready for higher/root consumption."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_workstream_packet_readiness_report(
    report: ObjectiveAgentWorkstreamReadinessReport,
) -> str:
    lines = [
        "WORKSTREAM PACKET READINESS REPORT",
        "==================================",
        f"Version: {report.version}",
        f"Built: {report.built}",
        f"Higher node: {report.higher_node_label} [{report.higher_node_id}]",
        f"Family resolved: {report.family_resolved}",
        f"Higher node depth: {report.higher_node_depth}",
        f"Higher node has children: {report.higher_node_has_children}",
        f"Higher node can consume workstreams: {report.higher_node_can_consume_workstreams}",
        f"Immediate workstreams: {report.immediate_workstream_count}",
        f"Ready workstreams: {report.ready_workstream_count}",
        f"Missing workstreams: {report.missing_workstream_count}",
        f"Blocked workstreams: {report.blocked_workstream_count}",
        f"Unknown workstreams: {report.unknown_workstream_count}",
        f"All workstreams ready: {report.all_workstreams_ready}",
        f"Partial workstream readiness: {report.partial_workstream_readiness}",
        f"Higher consumption ready: {report.higher_consumption_ready}",
        f"Registry valid: {report.registry_valid}",
        f"Registry state count: {report.registry_state_count}",
        f"Built at: {report.built_at}",
    ]

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.workstream_records:
        lines.extend(["", "Workstream readiness:"])
        for record in report.workstream_records:
            lines.append(
                f"- {record.workstream_node_label}: "
                f"status={record.readiness_status}, "
                f"trusted={record.trusted_workstream_packet}, "
                f"packet_id={record.packet_id}"
            )

            if record.workstream_ready_summary:
                lines.append(f"  summary: {record.workstream_ready_summary}")

    if report.higher_consumption_summary:
        lines.extend(
            [
                "",
                "Higher consumption summary:",
                report.higher_consumption_summary,
            ]
        )

    if report.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    return "\n".join(lines).strip()