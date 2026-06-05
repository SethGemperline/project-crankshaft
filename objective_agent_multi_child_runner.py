from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

from objective_agent_parent_bridge import latest_child_agent_output_packet_from_node
from objective_agent_policy_checked_cycle import (
    OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_TRUSTED,
)
from objective_agent_policy_packet_bridge import (
    OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION,
    ObjectiveAgentPolicyChildPacketBridgeResult,
    run_policy_checked_child_packet_bridge,
)
from objective_agent_provider_contract import ObjectiveAgentProviderProfile
from objective_agent_provider_runtime import ObjectiveAgentProviderAdapter
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.18.1
# MULTI-CHILD TRUSTED PACKET RUNNER
# ============================================================
#
# What this module does:
# - Given a selected parent ObjectiveTree node, find its immediate children.
# - Run the V5.17.9 policy-checked child packet bridge for each child.
# - Return a parent-level report showing which immediate children now have
#   trusted packets available for later parent consumption.
#
# What this module does NOT do:
# - It does not make the parent consume those packets.
# - It does not run parent synthesis.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama by default.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_MULTI_CHILD_RUNNER_VERSION = (
    "v5_18_1_multi_child_trusted_packet_runner"
)


@dataclass(frozen=True)
class ObjectiveAgentChildPacketRunRecord:
    child_node_id: str
    child_node_label: str

    attempted: bool = False
    packet_ready: bool = False
    trusted: bool = False

    packet_id: str = ""
    parent_ready_summary: str = ""
    latest_agent_artifact_ref: str = ""

    bridge_result: Optional[ObjectiveAgentPolicyChildPacketBridgeResult] = None

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.bridge_result is not None:
            payload["bridge_result"] = self.bridge_result.to_dict()

        return payload


@dataclass(frozen=True)
class ObjectiveAgentMultiChildPacketRunReport:
    version: str
    ran: bool

    tree_id: str
    parent_node_id: str
    parent_node_label: str

    immediate_child_count: int = 0
    attempted_child_count: int = 0
    trusted_child_count: int = 0
    packet_ready_child_count: int = 0
    blocked_child_count: int = 0

    child_records: list[ObjectiveAgentChildPacketRunRecord] = field(
        default_factory=list
    )

    trusted_child_node_ids: list[str] = field(default_factory=list)
    missing_child_node_ids: list[str] = field(default_factory=list)
    blocked_child_node_ids: list[str] = field(default_factory=list)

    registry_valid: bool = False
    registry_state_count: int = 0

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
) -> ObjectiveAgentMultiChildPacketRunReport:
    cleaned_parent_id = _clean_text(parent_node_id)

    return ObjectiveAgentMultiChildPacketRunReport(
        version=OBJECTIVE_AGENT_MULTI_CHILD_RUNNER_VERSION,
        ran=False,
        tree_id=_tree_id(tree),
        parent_node_id=cleaned_parent_id,
        parent_node_label=(
            _clean_text(parent_node_label)
            or _node_label(tree, cleaned_parent_id)
        ),
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def build_child_packet_run_record_from_bridge_result(
    *,
    tree: Any,
    child_node_id: str,
    bridge_result: ObjectiveAgentPolicyChildPacketBridgeResult,
) -> ObjectiveAgentChildPacketRunRecord:
    child_label = _node_label(tree, child_node_id)

    packet_ready = bool(
        bridge_result.bridged
        and bridge_result.packet_attached
        and bridge_result.packet_id
    )

    trusted = bool(
        bridge_result.policy_checked_trusted
        and bridge_result.trusted_status == OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_TRUSTED
    )

    return ObjectiveAgentChildPacketRunRecord(
        child_node_id=child_node_id,
        child_node_label=child_label,
        attempted=True,
        packet_ready=packet_ready,
        trusted=trusted,
        packet_id=bridge_result.packet_id,
        parent_ready_summary=bridge_result.parent_ready_summary,
        latest_agent_artifact_ref=bridge_result.packet_artifact_ref,
        bridge_result=bridge_result,
        warning_flags=list(bridge_result.warning_flags),
        blocking_flags=list(bridge_result.blocking_flags),
    )


def run_trusted_packet_bridge_for_immediate_children(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    parent_node_id: str,
    provider_profile: Optional[ObjectiveAgentProviderProfile] = None,
    adapter: Optional[ObjectiveAgentProviderAdapter] = None,
    request_id_prefix: str = "v5_18_1_child_packet",
    request_note: str = "",
    max_calls: int = 1,
    max_steps: int = 1,
    max_tokens: int = 0,
    temperature: float = 0.2,
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentMultiChildPacketRunReport]:
    """
    Run the trusted child packet bridge for each immediate child of a parent.

    This prepares child packets for future parent consumption, but it does not
    make the parent consume those packets.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_parent_id = _clean_text(parent_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, _blocked_report(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            message="Cannot run multi-child packet runner: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_parent_id not in tree.nodes_by_id:
        return registry, _blocked_report(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            message="Cannot run multi-child packet runner: parent node missing.",
            blocking_flags=["parent_node_missing"],
        )

    parent_label = _node_label(tree, cleaned_parent_id)
    child_ids = _child_ids_for_parent(tree, cleaned_parent_id)

    if not child_ids:
        return registry, _blocked_report(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            parent_node_label=parent_label,
            message="Cannot run multi-child packet runner: parent has no immediate children.",
            blocking_flags=["parent_has_no_immediate_children"],
        )

    actual_started_at = _clean_text(started_at) or _utc_now_iso()
    actual_completed_at = _clean_text(completed_at) or actual_started_at

    child_records: list[ObjectiveAgentChildPacketRunRecord] = []
    warnings: list[str] = []
    blockers: list[str] = []

    for index, child_node_id in enumerate(child_ids):
        child_label = _node_label(tree, child_node_id)
        request_id = f"{request_id_prefix}_{index}_{child_node_id}"

        registry, bridge_result = run_policy_checked_child_packet_bridge(
            tree=tree,
            registry=registry,
            objective_node_id=child_node_id,
            provider_profile=provider_profile,
            adapter=adapter,
            request_id=request_id,
            request_note=request_note,
            max_calls=max_calls,
            max_steps=max_steps,
            max_tokens=max_tokens,
            temperature=temperature,
            started_at=actual_started_at,
            completed_at=actual_completed_at,
        )

        record = build_child_packet_run_record_from_bridge_result(
            tree=tree,
            child_node_id=child_node_id,
            bridge_result=bridge_result,
        )

        child_records.append(record)
        warnings.extend(record.warning_flags)

        if not record.packet_ready:
            blockers.append(f"child_packet_not_ready:{child_label}:{child_node_id}")
            blockers.extend(record.blocking_flags)

    trusted_child_node_ids = [
        record.child_node_id
        for record in child_records
        if record.trusted and record.packet_ready
    ]

    blocked_child_node_ids = [
        record.child_node_id
        for record in child_records
        if not record.packet_ready
    ]

    missing_child_node_ids = []

    for child_node_id in child_ids:
        child_node = tree.get_node(child_node_id)
        latest_packet = latest_child_agent_output_packet_from_node(child_node)

        if latest_packet is None:
            missing_child_node_ids.append(child_node_id)

    registry_validation = validate_objective_agent_registry(registry)
    warnings.extend(registry_validation.warning_flags)
    blockers.extend(registry_validation.blocking_flags)

    attempted_child_count = len(child_records)
    packet_ready_child_count = len(
        [
            record
            for record in child_records
            if record.packet_ready
        ]
    )
    trusted_child_count = len(trusted_child_node_ids)
    blocked_child_count = len(blocked_child_node_ids)

    ran = (
        attempted_child_count == len(child_ids)
        and packet_ready_child_count == len(child_ids)
        and trusted_child_count == len(child_ids)
        and not missing_child_node_ids
        and registry_validation.is_valid
        and not blockers
    )

    return registry, ObjectiveAgentMultiChildPacketRunReport(
        version=OBJECTIVE_AGENT_MULTI_CHILD_RUNNER_VERSION,
        ran=ran,
        tree_id=_tree_id(tree),
        parent_node_id=cleaned_parent_id,
        parent_node_label=parent_label,
        immediate_child_count=len(child_ids),
        attempted_child_count=attempted_child_count,
        trusted_child_count=trusted_child_count,
        packet_ready_child_count=packet_ready_child_count,
        blocked_child_count=blocked_child_count,
        child_records=child_records,
        trusted_child_node_ids=trusted_child_node_ids,
        missing_child_node_ids=missing_child_node_ids,
        blocked_child_node_ids=blocked_child_node_ids,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        message=(
            f"{parent_label} immediate children all produced trusted packets."
            if ran
            else f"{parent_label} immediate child packet run is incomplete."
        ),
        warning_flags=warnings,
        blocking_flags=blockers,
    )


def format_multi_child_packet_run_report(
    report: ObjectiveAgentMultiChildPacketRunReport,
) -> str:
    lines = [
        "MULTI-CHILD TRUSTED PACKET RUN REPORT",
        "=====================================",
        f"Version: {report.version}",
        f"Ran: {report.ran}",
        f"Parent: {report.parent_node_label} [{report.parent_node_id}]",
        f"Immediate children: {report.immediate_child_count}",
        f"Attempted children: {report.attempted_child_count}",
        f"Trusted children: {report.trusted_child_count}",
        f"Packet-ready children: {report.packet_ready_child_count}",
        f"Blocked children: {report.blocked_child_count}",
        f"Registry valid: {report.registry_valid}",
        f"Registry state count: {report.registry_state_count}",
    ]

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.child_records:
        lines.extend(["", "Child records:"])
        for record in report.child_records:
            lines.append(
                f"- {record.child_node_label}: "
                f"trusted={record.trusted}, "
                f"packet_ready={record.packet_ready}, "
                f"packet_id={record.packet_id}"
            )

            if record.parent_ready_summary:
                lines.append(f"  summary: {record.parent_ready_summary}")

    if report.missing_child_node_ids:
        lines.extend(["", "Missing child packets:"])
        lines.extend(f"- {node_id}" for node_id in report.missing_child_node_ids)

    if report.blocked_child_node_ids:
        lines.extend(["", "Blocked children:"])
        lines.extend(f"- {node_id}" for node_id in report.blocked_child_node_ids)

    if report.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    return "\n".join(lines).strip()