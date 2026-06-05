from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4

from objective_agent_child_readiness import (
    OBJECTIVE_AGENT_CHILD_READINESS_VERSION,
    ObjectiveAgentImmediateChildReadinessRecord,
    ObjectiveAgentImmediateChildReadinessReport,
    build_immediate_child_packet_readiness_report,
)
from objective_agent_provider_contract import (
    ObjectiveAgentProviderProfile,
    build_deterministic_objective_agent_provider_profile,
)
from objective_agent_registry import ObjectiveAgentRegistry, make_objective_agent_registry


# ============================================================
# PROJECT CRANKSHAFT V5.18.3
# PARENT CHILD-PACKET CONSUMPTION CONTRACT
# ============================================================
#
# What this module does:
# - Given a selected parent ObjectiveTree node, build a parent consumption
#   context from immediate child packet readiness.
# - Convert that context into a provider-ready parent request payload.
# - Preserve the rule that parents consume immediate child packets only.
#
# What this module does NOT do:
# - It does not run parent synthesis.
# - It does not execute a provider/model.
# - It does not create child packets.
# - It does not run child agents.
# - It does not scrape grandchildren.
# - It does not gather raw descendant leaf task internals.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_PARENT_CONSUMPTION_VERSION = (
    "v5_18_3_parent_child_packet_consumption_contract"
)

OBJECTIVE_AGENT_PARENT_CONSUMPTION_REQUEST_KIND = (
    "parent_child_packet_consumption_request"
)


@dataclass(frozen=True)
class ObjectiveAgentParentChildPacketInput:
    child_node_id: str
    child_node_label: str

    packet_id: str
    parent_ready_summary: str
    latest_agent_artifact_ref: str = ""

    agent_id: str = ""
    agent_status: str = ""
    agent_cycle_index: int = 0

    policy_packet_status: str = ""
    policy_packet_bridge_version: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentParentConsumptionContext:
    version: str
    built: bool

    tree_id: str
    parent_node_id: str
    parent_node_label: str

    request_id: str = ""
    request_kind: str = OBJECTIVE_AGENT_PARENT_CONSUMPTION_REQUEST_KIND

    immediate_child_count: int = 0
    ready_child_count: int = 0

    child_packet_inputs: list[ObjectiveAgentParentChildPacketInput] = field(
        default_factory=list
    )

    parent_objective_summary: str = ""
    parent_consumption_summary: str = ""

    child_readiness_version: str = OBJECTIVE_AGENT_CHILD_READINESS_VERSION
    child_readiness_report: Optional[ObjectiveAgentImmediateChildReadinessReport] = None

    built_at: str = ""

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.child_readiness_report is not None:
            payload["child_readiness_report"] = self.child_readiness_report.to_dict()

        return payload


@dataclass(frozen=True)
class ObjectiveAgentParentProviderRequest:
    version: str
    built: bool

    request_id: str
    request_kind: str

    tree_id: str
    parent_node_id: str
    parent_node_label: str

    provider_profile: ObjectiveAgentProviderProfile

    instruction: str
    parent_objective_summary: str
    parent_consumption_summary: str

    child_packet_inputs: list[ObjectiveAgentParentChildPacketInput] = field(
        default_factory=list
    )

    allowed_parent_actions: list[str] = field(default_factory=list)

    max_calls: int = 1
    max_steps: int = 1
    max_tokens: int = 0
    temperature: float = 0.2

    context: Optional[ObjectiveAgentParentConsumptionContext] = None

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["provider_profile"] = self.provider_profile.to_dict()

        if self.context is not None:
            payload["context"] = self.context.to_dict()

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


def _node_assignment_summary(tree: Any, node_id: str) -> str:
    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ""

    if node_id not in tree.nodes_by_id:
        return ""

    node = tree.get_node(node_id)

    parts = [
        _clean_text(getattr(node, "label", "")),
        _clean_text(getattr(node, "description", "")),
        _clean_text(getattr(node, "assignment", "")),
    ]

    return " — ".join(part for part in parts if part)


def _blocked_context(
    *,
    tree: Any = None,
    parent_node_id: str = "",
    parent_node_label: str = "",
    request_id: str = "",
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
    built_at: Optional[str] = None,
) -> ObjectiveAgentParentConsumptionContext:
    cleaned_parent_id = _clean_text(parent_node_id)

    return ObjectiveAgentParentConsumptionContext(
        version=OBJECTIVE_AGENT_PARENT_CONSUMPTION_VERSION,
        built=False,
        tree_id=_tree_id(tree),
        parent_node_id=cleaned_parent_id,
        parent_node_label=(
            _clean_text(parent_node_label)
            or _node_label(tree, cleaned_parent_id)
        ),
        request_id=_clean_text(request_id),
        built_at=_clean_text(built_at) or _utc_now_iso(),
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def _blocked_request(
    *,
    context: Optional[ObjectiveAgentParentConsumptionContext],
    provider_profile: Optional[ObjectiveAgentProviderProfile] = None,
    request_id: str = "",
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentParentProviderRequest:
    profile = provider_profile or build_deterministic_objective_agent_provider_profile()

    return ObjectiveAgentParentProviderRequest(
        version=OBJECTIVE_AGENT_PARENT_CONSUMPTION_VERSION,
        built=False,
        request_id=_clean_text(request_id),
        request_kind=OBJECTIVE_AGENT_PARENT_CONSUMPTION_REQUEST_KIND,
        tree_id=_clean_text(getattr(context, "tree_id", "")) if context else "",
        parent_node_id=_clean_text(getattr(context, "parent_node_id", "")) if context else "",
        parent_node_label=_clean_text(getattr(context, "parent_node_label", "")) if context else "",
        provider_profile=profile,
        instruction="",
        parent_objective_summary="",
        parent_consumption_summary="",
        context=context,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def build_parent_child_packet_input_from_readiness_record(
    record: ObjectiveAgentImmediateChildReadinessRecord,
) -> ObjectiveAgentParentChildPacketInput:
    return ObjectiveAgentParentChildPacketInput(
        child_node_id=record.child_node_id,
        child_node_label=record.child_node_label,
        packet_id=record.packet_id,
        parent_ready_summary=record.parent_ready_summary,
        latest_agent_artifact_ref=record.latest_agent_artifact_ref,
        agent_id=record.agent_id,
        agent_status=record.agent_status,
        agent_cycle_index=record.agent_cycle_index,
        policy_packet_status=record.policy_packet_status,
        policy_packet_bridge_version=record.policy_packet_bridge_version,
    )


def build_parent_consumption_context_from_readiness_report(
    *,
    tree: Any,
    parent_node_id: str,
    readiness_report: ObjectiveAgentImmediateChildReadinessReport,
    request_id: Optional[str] = None,
    built_at: Optional[str] = None,
) -> ObjectiveAgentParentConsumptionContext:
    """
    Convert an immediate child readiness report into parent consumption context.

    This is a contract builder only. It does not run the parent agent.
    """

    cleaned_parent_id = _clean_text(parent_node_id)
    actual_request_id = _clean_text(request_id) or (
        f"parent_consumption_{cleaned_parent_id}_{uuid4().hex[:8]}"
    )
    actual_built_at = _clean_text(built_at) or _utc_now_iso()

    if readiness_report is None:
        return _blocked_context(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            request_id=actual_request_id,
            built_at=actual_built_at,
            message="Cannot build parent consumption context: readiness report is missing.",
            blocking_flags=["missing_readiness_report"],
        )

    if not readiness_report.built:
        return _blocked_context(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            parent_node_label=readiness_report.parent_node_label,
            request_id=actual_request_id,
            built_at=actual_built_at,
            message="Cannot build parent consumption context: readiness report was not built.",
            warning_flags=list(readiness_report.warning_flags),
            blocking_flags=list(
                readiness_report.blocking_flags
                or ["readiness_report_not_built"]
            ),
        )

    if not readiness_report.parent_consumption_ready:
        return _blocked_context(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            parent_node_label=readiness_report.parent_node_label,
            request_id=actual_request_id,
            built_at=actual_built_at,
            message="Cannot build parent consumption context: immediate child packets are not ready.",
            warning_flags=list(readiness_report.warning_flags),
            blocking_flags=list(
                readiness_report.blocking_flags
                or ["child_packets_not_ready_for_parent_consumption"]
            ),
        )

    child_packet_inputs = [
        build_parent_child_packet_input_from_readiness_record(record)
        for record in readiness_report.child_records
        if record.packet_ready and record.trusted_packet
    ]

    if len(child_packet_inputs) != readiness_report.immediate_child_count:
        return _blocked_context(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            parent_node_label=readiness_report.parent_node_label,
            request_id=actual_request_id,
            built_at=actual_built_at,
            message="Cannot build parent consumption context: child packet input count mismatch.",
            warning_flags=list(readiness_report.warning_flags),
            blocking_flags=["child_packet_input_count_mismatch"],
        )

    parent_objective_summary = _node_assignment_summary(tree, cleaned_parent_id)

    return ObjectiveAgentParentConsumptionContext(
        version=OBJECTIVE_AGENT_PARENT_CONSUMPTION_VERSION,
        built=True,
        tree_id=readiness_report.tree_id,
        parent_node_id=cleaned_parent_id,
        parent_node_label=readiness_report.parent_node_label,
        request_id=actual_request_id,
        immediate_child_count=readiness_report.immediate_child_count,
        ready_child_count=readiness_report.ready_child_count,
        child_packet_inputs=child_packet_inputs,
        parent_objective_summary=parent_objective_summary,
        parent_consumption_summary=readiness_report.parent_consumption_summary,
        child_readiness_report=readiness_report,
        built_at=actual_built_at,
        message=(
            f"{readiness_report.parent_node_label} parent consumption context "
            f"built from {len(child_packet_inputs)} trusted immediate child packet(s)."
        ),
        warning_flags=list(readiness_report.warning_flags),
        blocking_flags=[],
    )


def build_parent_consumption_context(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    parent_node_id: str,
    request_id: Optional[str] = None,
    built_at: Optional[str] = None,
) -> ObjectiveAgentParentConsumptionContext:
    """
    Build parent consumption context directly from tree + registry.

    This first scans immediate child readiness, then converts ready records into
    a parent-consumable context.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    readiness_report = build_immediate_child_packet_readiness_report(
        tree=tree,
        registry=registry,
        parent_node_id=parent_node_id,
        built_at=built_at,
    )

    return build_parent_consumption_context_from_readiness_report(
        tree=tree,
        parent_node_id=parent_node_id,
        readiness_report=readiness_report,
        request_id=request_id,
        built_at=built_at,
    )


def build_parent_provider_request_from_consumption_context(
    *,
    context: ObjectiveAgentParentConsumptionContext,
    provider_profile: Optional[ObjectiveAgentProviderProfile] = None,
    instruction: str = "",
    allowed_parent_actions: Optional[list[str]] = None,
    max_calls: int = 1,
    max_steps: int = 1,
    max_tokens: int = 0,
    temperature: float = 0.2,
) -> ObjectiveAgentParentProviderRequest:
    """
    Build a provider-ready parent request from parent child-packet context.

    This still does not execute the provider. It only prepares the request.
    """

    profile = provider_profile or build_deterministic_objective_agent_provider_profile()

    if context is None:
        return _blocked_request(
            context=None,
            provider_profile=profile,
            message="Cannot build parent provider request: context is missing.",
            blocking_flags=["missing_parent_consumption_context"],
        )

    if not context.built:
        return _blocked_request(
            context=context,
            provider_profile=profile,
            request_id=context.request_id,
            message="Cannot build parent provider request: context was not built.",
            warning_flags=list(context.warning_flags),
            blocking_flags=list(
                context.blocking_flags
                or ["parent_consumption_context_not_built"]
            ),
        )

    actual_instruction = _clean_text(instruction) or (
        "Consume the trusted immediate child packets and produce a parent-level "
        "synthesis state. Use only the provided immediate child packet summaries "
        "and parent objective summary. Do not scrape grandchildren or raw leaf "
        "task internals."
    )

    actions = list(
        allowed_parent_actions
        or [
            "consume_child_packets",
            "produce_parent_local_artifact",
            "packetize_upward",
            "ask_human",
            "request_child_clarification",
        ]
    )

    return ObjectiveAgentParentProviderRequest(
        version=OBJECTIVE_AGENT_PARENT_CONSUMPTION_VERSION,
        built=True,
        request_id=context.request_id,
        request_kind=context.request_kind,
        tree_id=context.tree_id,
        parent_node_id=context.parent_node_id,
        parent_node_label=context.parent_node_label,
        provider_profile=profile,
        instruction=actual_instruction,
        parent_objective_summary=context.parent_objective_summary,
        parent_consumption_summary=context.parent_consumption_summary,
        child_packet_inputs=list(context.child_packet_inputs),
        allowed_parent_actions=actions,
        max_calls=max_calls,
        max_steps=max_steps,
        max_tokens=max_tokens,
        temperature=temperature,
        context=context,
        message=(
            f"Parent provider request built for {context.parent_node_label} "
            f"from {len(context.child_packet_inputs)} immediate child packet(s)."
        ),
    )


def format_parent_consumption_context(
    context: ObjectiveAgentParentConsumptionContext,
) -> str:
    lines = [
        "PARENT CHILD-PACKET CONSUMPTION CONTEXT",
        "=======================================",
        f"Version: {context.version}",
        f"Built: {context.built}",
        f"Parent: {context.parent_node_label} [{context.parent_node_id}]",
        f"Request id: {context.request_id}",
        f"Immediate children: {context.immediate_child_count}",
        f"Ready children: {context.ready_child_count}",
        f"Child packet inputs: {len(context.child_packet_inputs)}",
        f"Built at: {context.built_at}",
    ]

    if context.message:
        lines.extend(["", "Message:", context.message])

    if context.parent_objective_summary:
        lines.extend(["", "Parent objective summary:", context.parent_objective_summary])

    if context.child_packet_inputs:
        lines.extend(["", "Child packet inputs:"])
        for child_input in context.child_packet_inputs:
            lines.append(
                f"- {child_input.child_node_label}: "
                f"packet={child_input.packet_id}, "
                f"artifact={child_input.latest_agent_artifact_ref}"
            )
            if child_input.parent_ready_summary:
                lines.append(f"  summary: {child_input.parent_ready_summary}")

    if context.parent_consumption_summary:
        lines.extend(
            [
                "",
                "Parent consumption summary:",
                context.parent_consumption_summary,
            ]
        )

    if context.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in context.warning_flags)

    if context.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in context.blocking_flags)

    return "\n".join(lines).strip()


def format_parent_provider_request(
    request: ObjectiveAgentParentProviderRequest,
) -> str:
    lines = [
        "PARENT PROVIDER REQUEST",
        "=======================",
        f"Version: {request.version}",
        f"Built: {request.built}",
        f"Request id: {request.request_id}",
        f"Request kind: {request.request_kind}",
        f"Parent: {request.parent_node_label} [{request.parent_node_id}]",
        f"Provider: {request.provider_profile.provider_kind} / {request.provider_profile.provider_name}",
        f"Model: {request.provider_profile.model_name}",
        f"Child packet inputs: {len(request.child_packet_inputs)}",
        f"Max calls: {request.max_calls}",
        f"Max steps: {request.max_steps}",
        f"Max tokens: {request.max_tokens}",
        f"Temperature: {request.temperature}",
    ]

    if request.message:
        lines.extend(["", "Message:", request.message])

    if request.instruction:
        lines.extend(["", "Instruction:", request.instruction])

    if request.allowed_parent_actions:
        lines.extend(["", "Allowed parent actions:"])
        lines.extend(f"- {action}" for action in request.allowed_parent_actions)

    if request.parent_consumption_summary:
        lines.extend(
            [
                "",
                "Parent consumption summary:",
                request.parent_consumption_summary,
            ]
        )

    if request.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in request.warning_flags)

    if request.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in request.blocking_flags)

    return "\n".join(lines).strip()