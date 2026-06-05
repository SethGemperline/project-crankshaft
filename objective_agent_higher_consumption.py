from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4

from objective_agent_provider_contract import (
    ObjectiveAgentProviderProfile,
    build_deterministic_objective_agent_provider_profile,
)
from objective_agent_registry import ObjectiveAgentRegistry, make_objective_agent_registry
from objective_agent_workstream_readiness import (
    OBJECTIVE_AGENT_WORKSTREAM_READINESS_VERSION,
    ObjectiveAgentWorkstreamReadinessRecord,
    ObjectiveAgentWorkstreamReadinessReport,
    build_workstream_packet_readiness_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.20.2
# HIGHER / ROOT WORKSTREAM CONSUMPTION CONTRACT
# ============================================================
#
# What this module does:
# - Given a higher/root ObjectiveTree node, build a consumption context from
#   immediate workstream child packets.
# - Convert that context into a provider-ready higher/root request payload.
# - Preserve the rule that higher/root nodes consume immediate workstream
#   packets only.
#
# What this module does NOT do:
# - It does not run higher/root synthesis.
# - It does not execute a provider/model.
# - It does not create workstream packets.
# - It does not run lower child agents.
# - It does not scrape grandchildren.
# - It does not gather raw descendant leaf task internals.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_HIGHER_CONSUMPTION_VERSION = (
    "v5_20_2_higher_root_workstream_consumption_contract"
)

OBJECTIVE_AGENT_HIGHER_CONSUMPTION_REQUEST_KIND = (
    "higher_root_workstream_consumption_request"
)


@dataclass(frozen=True)
class ObjectiveAgentHigherWorkstreamPacketInput:
    workstream_node_id: str
    workstream_node_label: str

    packet_id: str
    workstream_ready_summary: str
    latest_agent_artifact_ref: str = ""

    agent_id: str = ""
    agent_status: str = ""
    agent_cycle_index: int = 0

    workstream_child_count: int = 0
    parent_packet_bridge_version: str = ""
    any_node_upward_packet_version: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentHigherConsumptionContext:
    version: str
    built: bool

    tree_id: str
    higher_node_id: str
    higher_node_label: str

    request_id: str = ""
    request_kind: str = OBJECTIVE_AGENT_HIGHER_CONSUMPTION_REQUEST_KIND

    immediate_workstream_count: int = 0
    ready_workstream_count: int = 0
    missing_workstream_count: int = 0

    require_all_workstreams_ready: bool = False
    partial_workstream_readiness: bool = False
    all_workstreams_ready: bool = False

    workstream_packet_inputs: list[ObjectiveAgentHigherWorkstreamPacketInput] = field(
        default_factory=list
    )

    higher_objective_summary: str = ""
    higher_consumption_summary: str = ""

    workstream_readiness_version: str = OBJECTIVE_AGENT_WORKSTREAM_READINESS_VERSION
    workstream_readiness_report: Optional[ObjectiveAgentWorkstreamReadinessReport] = None

    built_at: str = ""

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.workstream_readiness_report is not None:
            payload["workstream_readiness_report"] = (
                self.workstream_readiness_report.to_dict()
            )

        return payload


@dataclass(frozen=True)
class ObjectiveAgentHigherProviderRequest:
    version: str
    built: bool

    request_id: str
    request_kind: str

    tree_id: str
    higher_node_id: str
    higher_node_label: str

    provider_profile: ObjectiveAgentProviderProfile

    instruction: str
    higher_objective_summary: str
    higher_consumption_summary: str

    workstream_packet_inputs: list[ObjectiveAgentHigherWorkstreamPacketInput] = field(
        default_factory=list
    )

    allowed_higher_actions: list[str] = field(default_factory=list)

    max_calls: int = 1
    max_steps: int = 1
    max_tokens: int = 0
    temperature: float = 0.2

    context: Optional[ObjectiveAgentHigherConsumptionContext] = None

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


def _node_objective_summary(tree: Any, node_id: str) -> str:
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
    higher_node_id: str = "",
    higher_node_label: str = "",
    request_id: str = "",
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
    built_at: Optional[str] = None,
) -> ObjectiveAgentHigherConsumptionContext:
    cleaned_higher_id = _clean_text(higher_node_id)

    return ObjectiveAgentHigherConsumptionContext(
        version=OBJECTIVE_AGENT_HIGHER_CONSUMPTION_VERSION,
        built=False,
        tree_id=_tree_id(tree),
        higher_node_id=cleaned_higher_id,
        higher_node_label=(
            _clean_text(higher_node_label)
            or _node_label(tree, cleaned_higher_id)
        ),
        request_id=_clean_text(request_id),
        built_at=_clean_text(built_at) or _utc_now_iso(),
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def _blocked_request(
    *,
    context: Optional[ObjectiveAgentHigherConsumptionContext],
    provider_profile: Optional[ObjectiveAgentProviderProfile] = None,
    request_id: str = "",
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentHigherProviderRequest:
    profile = provider_profile or build_deterministic_objective_agent_provider_profile()

    return ObjectiveAgentHigherProviderRequest(
        version=OBJECTIVE_AGENT_HIGHER_CONSUMPTION_VERSION,
        built=False,
        request_id=_clean_text(request_id),
        request_kind=OBJECTIVE_AGENT_HIGHER_CONSUMPTION_REQUEST_KIND,
        tree_id=_clean_text(getattr(context, "tree_id", "")) if context else "",
        higher_node_id=_clean_text(getattr(context, "higher_node_id", "")) if context else "",
        higher_node_label=_clean_text(getattr(context, "higher_node_label", "")) if context else "",
        provider_profile=profile,
        instruction="",
        higher_objective_summary="",
        higher_consumption_summary="",
        context=context,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def build_higher_workstream_packet_input_from_readiness_record(
    record: ObjectiveAgentWorkstreamReadinessRecord,
) -> ObjectiveAgentHigherWorkstreamPacketInput:
    return ObjectiveAgentHigherWorkstreamPacketInput(
        workstream_node_id=record.workstream_node_id,
        workstream_node_label=record.workstream_node_label,
        packet_id=record.packet_id,
        workstream_ready_summary=record.workstream_ready_summary,
        latest_agent_artifact_ref=record.latest_agent_artifact_ref,
        agent_id=record.agent_id,
        agent_status=record.agent_status,
        agent_cycle_index=record.agent_cycle_index,
        workstream_child_count=record.workstream_child_count,
        parent_packet_bridge_version=record.parent_packet_bridge_version,
        any_node_upward_packet_version=record.any_node_upward_packet_version,
    )


def build_higher_consumption_context_from_workstream_readiness_report(
    *,
    tree: Any,
    higher_node_id: str,
    readiness_report: ObjectiveAgentWorkstreamReadinessReport,
    request_id: Optional[str] = None,
    built_at: Optional[str] = None,
    require_all_workstreams_ready: bool = False,
) -> ObjectiveAgentHigherConsumptionContext:
    """
    Convert a workstream readiness report into higher/root consumption context.

    This is a contract builder only. It does not run higher/root synthesis.
    """

    cleaned_higher_id = _clean_text(higher_node_id)
    actual_request_id = _clean_text(request_id) or (
        f"higher_consumption_{cleaned_higher_id}_{uuid4().hex[:8]}"
    )
    actual_built_at = _clean_text(built_at) or _utc_now_iso()

    if readiness_report is None:
        return _blocked_context(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            request_id=actual_request_id,
            built_at=actual_built_at,
            message="Cannot build higher/root consumption context: workstream readiness report is missing.",
            blocking_flags=["missing_workstream_readiness_report"],
        )

    if not readiness_report.built:
        return _blocked_context(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            higher_node_label=readiness_report.higher_node_label,
            request_id=actual_request_id,
            built_at=actual_built_at,
            message="Cannot build higher/root consumption context: workstream readiness report was not built.",
            warning_flags=list(readiness_report.warning_flags),
            blocking_flags=list(
                readiness_report.blocking_flags
                or ["workstream_readiness_report_not_built"]
            ),
        )

    if require_all_workstreams_ready and not readiness_report.all_workstreams_ready:
        return _blocked_context(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            higher_node_label=readiness_report.higher_node_label,
            request_id=actual_request_id,
            built_at=actual_built_at,
            message="Cannot build higher/root consumption context: not all workstreams are ready.",
            warning_flags=list(readiness_report.warning_flags),
            blocking_flags=list(
                readiness_report.blocking_flags
                or ["not_all_workstreams_ready"]
            ),
        )

    if not readiness_report.higher_consumption_ready:
        return _blocked_context(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            higher_node_label=readiness_report.higher_node_label,
            request_id=actual_request_id,
            built_at=actual_built_at,
            message="Cannot build higher/root consumption context: no workstream packets are ready.",
            warning_flags=list(readiness_report.warning_flags),
            blocking_flags=list(
                readiness_report.blocking_flags
                or ["workstream_packets_not_ready_for_higher_consumption"]
            ),
        )

    workstream_packet_inputs = [
        build_higher_workstream_packet_input_from_readiness_record(record)
        for record in readiness_report.workstream_records
        if record.packet_ready and record.trusted_workstream_packet
    ]

    if not workstream_packet_inputs:
        return _blocked_context(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            higher_node_label=readiness_report.higher_node_label,
            request_id=actual_request_id,
            built_at=actual_built_at,
            message="Cannot build higher/root consumption context: no trusted workstream packet inputs available.",
            warning_flags=list(readiness_report.warning_flags),
            blocking_flags=["no_trusted_workstream_packet_inputs"],
        )

    if require_all_workstreams_ready and (
        len(workstream_packet_inputs) != readiness_report.immediate_workstream_count
    ):
        return _blocked_context(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            higher_node_label=readiness_report.higher_node_label,
            request_id=actual_request_id,
            built_at=actual_built_at,
            message="Cannot build higher/root consumption context: workstream input count mismatch.",
            warning_flags=list(readiness_report.warning_flags),
            blocking_flags=["workstream_packet_input_count_mismatch"],
        )

    higher_objective_summary = _node_objective_summary(tree, cleaned_higher_id)

    return ObjectiveAgentHigherConsumptionContext(
        version=OBJECTIVE_AGENT_HIGHER_CONSUMPTION_VERSION,
        built=True,
        tree_id=readiness_report.tree_id,
        higher_node_id=cleaned_higher_id,
        higher_node_label=readiness_report.higher_node_label,
        request_id=actual_request_id,
        immediate_workstream_count=readiness_report.immediate_workstream_count,
        ready_workstream_count=readiness_report.ready_workstream_count,
        missing_workstream_count=readiness_report.missing_workstream_count,
        require_all_workstreams_ready=require_all_workstreams_ready,
        partial_workstream_readiness=readiness_report.partial_workstream_readiness,
        all_workstreams_ready=readiness_report.all_workstreams_ready,
        workstream_packet_inputs=workstream_packet_inputs,
        higher_objective_summary=higher_objective_summary,
        higher_consumption_summary=readiness_report.higher_consumption_summary,
        workstream_readiness_report=readiness_report,
        built_at=actual_built_at,
        message=(
            f"{readiness_report.higher_node_label} higher/root consumption context "
            f"built from {len(workstream_packet_inputs)} ready immediate workstream packet(s)."
        ),
        warning_flags=list(readiness_report.warning_flags),
        blocking_flags=[],
    )


def build_higher_consumption_context(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    higher_node_id: str,
    request_id: Optional[str] = None,
    built_at: Optional[str] = None,
    require_all_workstreams_ready: bool = False,
) -> ObjectiveAgentHigherConsumptionContext:
    """
    Build higher/root consumption context directly from tree + registry.

    This first scans immediate workstream readiness, then converts ready records
    into a higher/root-consumable context.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    readiness_report = build_workstream_packet_readiness_report(
        tree=tree,
        registry=registry,
        higher_node_id=higher_node_id,
        built_at=built_at,
        require_all_workstreams_ready=require_all_workstreams_ready,
    )

    return build_higher_consumption_context_from_workstream_readiness_report(
        tree=tree,
        higher_node_id=higher_node_id,
        readiness_report=readiness_report,
        request_id=request_id,
        built_at=built_at,
        require_all_workstreams_ready=require_all_workstreams_ready,
    )


def build_higher_provider_request_from_consumption_context(
    *,
    context: ObjectiveAgentHigherConsumptionContext,
    provider_profile: Optional[ObjectiveAgentProviderProfile] = None,
    instruction: str = "",
    allowed_higher_actions: Optional[list[str]] = None,
    max_calls: int = 1,
    max_steps: int = 1,
    max_tokens: int = 0,
    temperature: float = 0.2,
) -> ObjectiveAgentHigherProviderRequest:
    """
    Build a provider-ready higher/root request from workstream packet context.

    This still does not execute the provider. It only prepares the request.
    """

    profile = provider_profile or build_deterministic_objective_agent_provider_profile()

    if context is None:
        return _blocked_request(
            context=None,
            provider_profile=profile,
            message="Cannot build higher/root provider request: context is missing.",
            blocking_flags=["missing_higher_consumption_context"],
        )

    if not context.built:
        return _blocked_request(
            context=context,
            provider_profile=profile,
            request_id=context.request_id,
            message="Cannot build higher/root provider request: context was not built.",
            warning_flags=list(context.warning_flags),
            blocking_flags=list(
                context.blocking_flags
                or ["higher_consumption_context_not_built"]
            ),
        )

    actual_instruction = _clean_text(instruction) or (
        "Consume the ready immediate workstream packets and produce a higher/root "
        "synthesis state. Use only the provided immediate workstream packet "
        "summaries and higher/root objective summary. Do not scrape grandchildren "
        "or raw descendant leaf task internals."
    )

    actions = list(
        allowed_higher_actions
        or [
            "consume_workstream_packets",
            "produce_higher_local_artifact",
            "produce_root_output",
            "request_workstream_clarification",
            "ask_human",
        ]
    )

    return ObjectiveAgentHigherProviderRequest(
        version=OBJECTIVE_AGENT_HIGHER_CONSUMPTION_VERSION,
        built=True,
        request_id=context.request_id,
        request_kind=context.request_kind,
        tree_id=context.tree_id,
        higher_node_id=context.higher_node_id,
        higher_node_label=context.higher_node_label,
        provider_profile=profile,
        instruction=actual_instruction,
        higher_objective_summary=context.higher_objective_summary,
        higher_consumption_summary=context.higher_consumption_summary,
        workstream_packet_inputs=list(context.workstream_packet_inputs),
        allowed_higher_actions=actions,
        max_calls=max_calls,
        max_steps=max_steps,
        max_tokens=max_tokens,
        temperature=temperature,
        context=context,
        message=(
            f"Higher/root provider request built for {context.higher_node_label} "
            f"from {len(context.workstream_packet_inputs)} immediate workstream packet(s)."
        ),
    )


def format_higher_consumption_context(
    context: ObjectiveAgentHigherConsumptionContext,
) -> str:
    lines = [
        "HIGHER / ROOT WORKSTREAM CONSUMPTION CONTEXT",
        "============================================",
        f"Version: {context.version}",
        f"Built: {context.built}",
        f"Higher node: {context.higher_node_label} [{context.higher_node_id}]",
        f"Request id: {context.request_id}",
        f"Immediate workstreams: {context.immediate_workstream_count}",
        f"Ready workstreams: {context.ready_workstream_count}",
        f"Missing workstreams: {context.missing_workstream_count}",
        f"Require all workstreams ready: {context.require_all_workstreams_ready}",
        f"Partial workstream readiness: {context.partial_workstream_readiness}",
        f"All workstreams ready: {context.all_workstreams_ready}",
        f"Workstream packet inputs: {len(context.workstream_packet_inputs)}",
        f"Built at: {context.built_at}",
    ]

    if context.message:
        lines.extend(["", "Message:", context.message])

    if context.higher_objective_summary:
        lines.extend(["", "Higher/root objective summary:", context.higher_objective_summary])

    if context.workstream_packet_inputs:
        lines.extend(["", "Workstream packet inputs:"])
        for item in context.workstream_packet_inputs:
            lines.append(
                f"- {item.workstream_node_label}: "
                f"packet={item.packet_id}, "
                f"artifact={item.latest_agent_artifact_ref}"
            )
            if item.workstream_ready_summary:
                lines.append(f"  summary: {item.workstream_ready_summary}")

    if context.higher_consumption_summary:
        lines.extend(
            [
                "",
                "Higher/root consumption summary:",
                context.higher_consumption_summary,
            ]
        )

    if context.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in context.warning_flags)

    if context.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in context.blocking_flags)

    return "\n".join(lines).strip()


def format_higher_provider_request(
    request: ObjectiveAgentHigherProviderRequest,
) -> str:
    lines = [
        "HIGHER / ROOT PROVIDER REQUEST",
        "==============================",
        f"Version: {request.version}",
        f"Built: {request.built}",
        f"Request id: {request.request_id}",
        f"Request kind: {request.request_kind}",
        f"Higher node: {request.higher_node_label} [{request.higher_node_id}]",
        f"Provider: {request.provider_profile.provider_kind} / {request.provider_profile.provider_name}",
        f"Model: {request.provider_profile.model_name}",
        f"Workstream packet inputs: {len(request.workstream_packet_inputs)}",
        f"Max calls: {request.max_calls}",
        f"Max steps: {request.max_steps}",
        f"Max tokens: {request.max_tokens}",
        f"Temperature: {request.temperature}",
    ]

    if request.message:
        lines.extend(["", "Message:", request.message])

    if request.instruction:
        lines.extend(["", "Instruction:", request.instruction])

    if request.allowed_higher_actions:
        lines.extend(["", "Allowed higher/root actions:"])
        lines.extend(f"- {action}" for action in request.allowed_higher_actions)

    if request.higher_consumption_summary:
        lines.extend(
            [
                "",
                "Higher/root consumption summary:",
                request.higher_consumption_summary,
            ]
        )

    if request.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in request.warning_flags)

    if request.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in request.blocking_flags)

    return "\n".join(lines).strip()