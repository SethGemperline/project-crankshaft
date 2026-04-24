from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, List, Optional


# ============================================================
# PROJECT CRANKSHAFT V2.1
# CONTEXT LAYER v0
# ============================================================
#
# Purpose:
# - Provide structured continuity across triad cycles.
# - Keep context selective, inspectable, and compact.
# - Avoid full-history dumping.
# - Avoid V3 health-engine logic.
#
# This file is intentionally dependency-light.
# It does not import agent_runtime.py, so agent_runtime.py can safely import this file.


# ============================================================
# DATA MODELS
# ============================================================

@dataclass
class ContextRecord:
    """
    One structured piece of carried-forward context.

    Examples:
    - latest artifact
    - latest review
    - latest handoff
    - operator guidance
    - compact context summary
    """

    record_type: str
    source_ref: str
    cycle_id: Optional[str]
    node_ref: Optional[str]
    role_name: Optional[str]
    content: str
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())


@dataclass
class ContextSnapshot:
    """
    The actual context package prepared for one agent turn.

    This is the main V2.1 context object.
    It is both:
    - machine-usable for prompt/context injection
    - operator-visible for inspection
    """

    job_id: str
    triad_ref: str
    cycle_index: int
    active_node_id: Optional[str]
    active_role_name: Optional[str]

    root_objective_label: str
    root_objective_focus: str
    local_objective_label: str
    local_objective_focus: str

    base_shared_context: str = ""
    current_cycle_summary: str = ""
    latest_artifact: Optional[ContextRecord] = None
    latest_review: Optional[ContextRecord] = None
    latest_handoff: Optional[ContextRecord] = None
    operator_guidance: Optional[ContextRecord] = None
    recent_records: List[ContextRecord] = field(default_factory=list)

    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())


# ============================================================
# SMALL TEXT HELPERS
# ============================================================

def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _single_line(value: Any) -> str:
    return " ".join(_clean_text(value).split())


def _preview(value: Any, limit: int = 220) -> str:
    text = _single_line(value)

    if len(text) <= limit:
        return text

    return text[: max(0, limit - 3)].rstrip() + "..."


def _safe_attr(obj: Any, attr_name: str, fallback: Any = None) -> Any:
    return getattr(obj, attr_name, fallback)


def _first_list_item(values: Any, fallback: str = "") -> str:
    if not values:
        return fallback

    try:
        first = values[0]
    except (TypeError, IndexError):
        return fallback

    return _clean_text(first) or fallback


def _get_root_focus(job: Any) -> str:
    root_field = _safe_attr(job, "root_objective_field")

    if root_field is None:
        return ""

    return _first_list_item(
        _safe_attr(root_field, "formulations", []),
        fallback=_clean_text(_safe_attr(root_field, "description", "")),
    )


def _get_local_focus(job: Any) -> str:
    local_field = _safe_attr(job, "local_objective_field")

    if local_field is None:
        return ""

    return _first_list_item(
        _safe_attr(local_field, "formulations", []),
        fallback=_clean_text(_safe_attr(local_field, "description", "")),
    )


def _is_producer_report(report: Any) -> bool:
    role_name = _single_line(_safe_attr(report, "role_name", "")).lower()
    node_ref = _single_line(_safe_attr(report, "node_ref", "")).lower()

    return (
        "producer" in role_name
        or "builder" in role_name
        or node_ref == "node_b"
    )


def _is_reviewer_report(report: Any) -> bool:
    role_name = _single_line(_safe_attr(report, "role_name", "")).lower()
    node_ref = _single_line(_safe_attr(report, "node_ref", "")).lower()

    return (
        "review" in role_name
        or "verifier" in role_name
        or "validator" in role_name
        or node_ref == "node_c"
    )


# ============================================================
# REPORT EXTRACTION HELPERS
# ============================================================

def summarize_prior_reports(prior_reports: List[Any], limit: int = 3) -> str:
    """
    Compact summary of recent retained node reports.

    This replaces the older inline summary helper in agent_runtime.py.
    It intentionally only uses the last few reports.
    """

    if not prior_reports:
        return "No prior node reports are available yet."

    parts: List[str] = []

    for report in prior_reports[-limit:]:
        node_ref = _safe_attr(report, "node_ref", "unknown_node")
        role_name = _safe_attr(report, "role_name", "unknown_role")
        vote = _safe_attr(report, "readiness_vote", "unknown")
        confidence = _safe_attr(report, "readiness_confidence", 0.0)

        try:
            confidence_text = f"{float(confidence):.2f}"
        except (TypeError, ValueError):
            confidence_text = "unknown"

        contribution_preview = _preview(
            _safe_attr(report, "turn_contribution", ""),
            limit=180,
        )

        parts.append(
            f"{node_ref} ({role_name}) "
            f"vote={vote} confidence={confidence_text}: "
            f"{contribution_preview}"
        )

    return " | ".join(parts)


def build_cycle_summary(prior_reports: List[Any]) -> str:
    """
    Compact available-context summary.

    This may include reports from the active cycle and prior completed cycles,
    depending on what the runtime has retained. So visible text should not
    call this only the current cycle summary.
    """

    if not prior_reports:
        return "No prior node reports are available yet."

    latest = prior_reports[-1]

    latest_node = _safe_attr(latest, "node_ref", "unknown_node")
    latest_role = _safe_attr(latest, "role_name", "unknown_role")
    latest_vote = _safe_attr(latest, "readiness_vote", "unknown")
    latest_reason = _preview(_safe_attr(latest, "readiness_reason", ""), limit=180)

    return (
        f"Available context includes {len(prior_reports)} retained node report(s). "
        f"Latest retained turn: {latest_node} ({latest_role}). "
        f"Latest readiness vote: {latest_vote}. "
        f"Latest readiness reason: {latest_reason or 'No reason provided.'}"
    )


def extract_latest_artifact(prior_reports: List[Any]) -> Optional[ContextRecord]:
    """
    V2.1 basic artifact rule:

    Prefer the latest Producer / Builder output as the artifact.
    If no producer report exists yet, fall back to the latest available
    turn contribution.

    This prevents reviewer commentary from being mislabeled as the
    latest artifact.
    """

    if not prior_reports:
        return None

    producer_report = None

    for report in reversed(prior_reports):
        if _is_producer_report(report):
            producer_report = report
            break

    selected_report = producer_report or prior_reports[-1]
    content = _clean_text(_safe_attr(selected_report, "turn_contribution", ""))

    if not content:
        return None

    return ContextRecord(
        record_type="latest_artifact",
        source_ref=_safe_attr(selected_report, "report_id", "unknown_report"),
        cycle_id=_safe_attr(selected_report, "cycle_id", None),
        node_ref=_safe_attr(selected_report, "node_ref", None),
        role_name=_safe_attr(selected_report, "role_name", None),
        content=content,
        timestamp=_safe_attr(selected_report, "timestamp", datetime.utcnow().isoformat()),
    )


def extract_latest_review(prior_reports: List[Any]) -> Optional[ContextRecord]:
    """
    Pull the latest reviewer/verifier report if one exists.

    Primary expected reviewer is Agent C, but this stays role-name tolerant.
    """

    for report in reversed(prior_reports):
        if not _is_reviewer_report(report):
            continue

        review_parts = [
            f"Review contribution: {_clean_text(_safe_attr(report, 'turn_contribution', ''))}",
            f"State update: {_clean_text(_safe_attr(report, 'state_update', ''))}",
            f"Readiness vote: {_clean_text(_safe_attr(report, 'readiness_vote', 'unknown'))}",
            f"Readiness reason: {_clean_text(_safe_attr(report, 'readiness_reason', ''))}",
        ]

        content = "\n".join(part for part in review_parts if part.strip())

        return ContextRecord(
            record_type="latest_review",
            source_ref=_safe_attr(report, "report_id", "unknown_report"),
            cycle_id=_safe_attr(report, "cycle_id", None),
            node_ref=_safe_attr(report, "node_ref", None),
            role_name=_safe_attr(report, "role_name", None),
            content=content,
            timestamp=_safe_attr(report, "timestamp", datetime.utcnow().isoformat()),
        )

    return None


def extract_latest_handoff(prior_reports: List[Any]) -> Optional[ContextRecord]:
    """
    Pull the most recent handoff text from the most recent retained report.

    This can come from any node because the latest handoff should reflect
    the actual next intended move.
    """

    if not prior_reports:
        return None

    latest = prior_reports[-1]
    content = _clean_text(_safe_attr(latest, "handoff_to_next_node", ""))

    if not content:
        return None

    return ContextRecord(
        record_type="latest_handoff",
        source_ref=_safe_attr(latest, "report_id", "unknown_report"),
        cycle_id=_safe_attr(latest, "cycle_id", None),
        node_ref=_safe_attr(latest, "node_ref", None),
        role_name=_safe_attr(latest, "role_name", None),
        content=content,
        timestamp=_safe_attr(latest, "timestamp", datetime.utcnow().isoformat()),
    )


def build_recent_records(prior_reports: List[Any], limit: int = 3) -> List[ContextRecord]:
    """
    Build compact records from the latest few retained reports.

    This is for inspectability and light continuity.
    It is not meant to replace full logs.
    """

    records: List[ContextRecord] = []

    for report in prior_reports[-limit:]:
        content = (
            f"Task interpretation: {_preview(_safe_attr(report, 'current_task_interpretation', ''), 220)}\n"
            f"Contribution: {_preview(_safe_attr(report, 'turn_contribution', ''), 260)}\n"
            f"State update: {_preview(_safe_attr(report, 'state_update', ''), 220)}\n"
            f"Handoff: {_preview(_safe_attr(report, 'handoff_to_next_node', ''), 220)}\n"
            f"Readiness: {_safe_attr(report, 'readiness_vote', 'unknown')} "
            f"({_safe_attr(report, 'readiness_confidence', 0.0)})"
        )

        records.append(
            ContextRecord(
                record_type="recent_node_report",
                source_ref=_safe_attr(report, "report_id", "unknown_report"),
                cycle_id=_safe_attr(report, "cycle_id", None),
                node_ref=_safe_attr(report, "node_ref", None),
                role_name=_safe_attr(report, "role_name", None),
                content=content,
                timestamp=_safe_attr(report, "timestamp", datetime.utcnow().isoformat()),
            )
        )

    return records


def build_operator_guidance_record(job: Any) -> Optional[ContextRecord]:
    guidance = _clean_text(_safe_attr(job, "last_operator_guidance", ""))

    if not guidance:
        return None

    return ContextRecord(
        record_type="operator_guidance",
        source_ref="operator",
        cycle_id=None,
        node_ref=None,
        role_name="Operator",
        content=guidance,
    )


# ============================================================
# SNAPSHOT BUILDER
# ============================================================

def build_context_snapshot(
    job: Any,
    prior_reports: Optional[List[Any]] = None,
    *,
    active_node_id: Optional[str] = None,
    active_role_name: Optional[str] = None,
) -> ContextSnapshot:
    """
    Build the V2.1 context package for one agent turn.

    This is the main function agent_runtime.py should call.
    """

    prior_reports = prior_reports or []

    root_field = _safe_attr(job, "root_objective_field")
    local_field = _safe_attr(job, "local_objective_field")

    return ContextSnapshot(
        job_id=_safe_attr(job, "job_id", "unknown_job"),
        triad_ref=_safe_attr(job, "triad_ref", "unknown_triad"),
        cycle_index=_safe_attr(job, "cycle_index", 1),
        active_node_id=active_node_id,
        active_role_name=active_role_name,

        root_objective_label=_clean_text(_safe_attr(root_field, "label", "")),
        root_objective_focus=_get_root_focus(job),
        local_objective_label=_clean_text(_safe_attr(local_field, "label", "")),
        local_objective_focus=_get_local_focus(job),

        base_shared_context=_clean_text(_safe_attr(job, "shared_context", "")),
        current_cycle_summary=build_cycle_summary(prior_reports),
        latest_artifact=extract_latest_artifact(prior_reports),
        latest_review=extract_latest_review(prior_reports),
        latest_handoff=extract_latest_handoff(prior_reports),
        operator_guidance=build_operator_guidance_record(job),
        recent_records=build_recent_records(prior_reports),
    )


# ============================================================
# FORMATTERS
# ============================================================

def format_record_for_agent(record: Optional[ContextRecord]) -> str:
    if record is None:
        return "None available."

    lines = [
        f"type: {record.record_type}",
        f"source: {record.source_ref}",
    ]

    if record.cycle_id:
        lines.append(f"cycle: {record.cycle_id}")

    if record.node_ref:
        lines.append(f"node: {record.node_ref}")

    if record.role_name:
        lines.append(f"role: {record.role_name}")

    lines.append("")
    lines.append(record.content)

    return "\n".join(lines).strip()


def format_context_for_agent(snapshot: ContextSnapshot) -> str:
    """
    Format the context snapshot for model/runtime injection.

    This is intentionally plain text because the current backend accepts text.
    Later we can pass the structured object directly if useful.
    """

    pieces: List[str] = [
        "PROJECT CRANKSHAFT V2.1 CONTEXT SNAPSHOT",
        "========================================",
        f"job_id: {snapshot.job_id}",
        f"triad_ref: {snapshot.triad_ref}",
        f"cycle_index: {snapshot.cycle_index}",
        f"active_node_id: {snapshot.active_node_id or 'unknown'}",
        f"active_role_name: {snapshot.active_role_name or 'unknown'}",
        "",
        "OBJECTIVE FIELD",
        "---------------",
        f"Root objective: {snapshot.root_objective_label}",
        f"Root focus: {snapshot.root_objective_focus}",
        f"Local objective: {snapshot.local_objective_label}",
        f"Local focus: {snapshot.local_objective_focus}",
        "",
        "BASE SHARED CONTEXT",
        "-------------------",
        snapshot.base_shared_context or "No base shared context available.",
        "",
        "AVAILABLE CONTEXT SUMMARY",
        "-------------------------",
        snapshot.current_cycle_summary,
        "",
        "LATEST HANDOFF",
        "--------------",
        format_record_for_agent(snapshot.latest_handoff),
        "",
        "LATEST ARTIFACT / WORK PRODUCT",
        "------------------------------",
        format_record_for_agent(snapshot.latest_artifact),
        "",
        "LATEST REVIEW",
        "-------------",
        format_record_for_agent(snapshot.latest_review),
        "",
        "OPERATOR GUIDANCE",
        "-----------------",
        format_record_for_agent(snapshot.operator_guidance),
        "",
        "CONTEXT USE RULES",
        "-----------------",
        "- Use the objective field as the controlling target.",
        "- Use latest handoff, latest artifact, latest review, and operator guidance before older context.",
        "- Do not restart from scratch if usable prior work exists.",
        "- Do not dump or repeat all prior context back to the operator.",
        "- Preserve useful continuity and make the next concrete contribution.",
    ]

    return "\n".join(pieces).strip()


def format_context_for_operator(snapshot: ContextSnapshot) -> str:
    """
    Human-readable view of the same context.

    This is what we can later place in the UI as a Current Context panel.
    """

    lines: List[str] = [
        "CURRENT CONTEXT VIEW",
        "====================",
        f"Job: {snapshot.job_id}",
        f"Triad: {snapshot.triad_ref}",
        f"Cycle Index: {snapshot.cycle_index}",
        f"Active Node: {snapshot.active_node_id or 'unknown'}",
        f"Active Role: {snapshot.active_role_name or 'unknown'}",
        "",
        "Objective",
        "---------",
        f"Root: {snapshot.root_objective_label}",
        f"Local: {snapshot.local_objective_label}",
        "",
        "Available Context Summary",
        "-------------------------",
        snapshot.current_cycle_summary,
        "",
        "Injected Records",
        "----------------",
    ]

    injected = [
        ("Latest Handoff", snapshot.latest_handoff),
        ("Latest Artifact", snapshot.latest_artifact),
        ("Latest Review", snapshot.latest_review),
        ("Operator Guidance", snapshot.operator_guidance),
    ]

    for label, record in injected:
        lines.append(f"{label}:")

        if record is None:
            lines.append("  none")
        else:
            lines.append(f"  source={record.source_ref}")

            if record.node_ref:
                lines.append(f"  node={record.node_ref}")

            if record.role_name:
                lines.append(f"  role={record.role_name}")

            lines.append(f"  preview={_preview(record.content, 260)}")

        lines.append("")

    lines.append("Recent Compact Records")
    lines.append("----------------------")

    if snapshot.recent_records:
        for record in snapshot.recent_records:
            lines.append(
                f"- {record.node_ref or 'unknown_node'} / "
                f"{record.role_name or 'unknown_role'} / "
                f"{record.record_type}: "
                f"{_preview(record.content, 220)}"
            )
    else:
        lines.append("none")

    return "\n".join(lines).strip()


# ============================================================
# COMPATIBILITY WRAPPERS
# ============================================================

def build_effective_context(
    job: Any,
    prior_reports: Optional[List[Any]] = None,
    *,
    active_node_id: Optional[str] = None,
    active_role_name: Optional[str] = None,
) -> str:
    """
    Compatibility wrapper for the current agent_runtime.py flow.

    Existing call shape can stay simple:
        build_effective_context(job, prior_reports)

    Improved call shape can include:
        build_effective_context(
            job,
            prior_reports,
            active_node_id=assignment.node_id,
            active_role_name=assignment.role_name,
        )
    """

    snapshot = build_context_snapshot(
        job,
        prior_reports,
        active_node_id=active_node_id,
        active_role_name=active_role_name,
    )

    return format_context_for_agent(snapshot)


def build_operator_context_view(
    job: Any,
    prior_reports: Optional[List[Any]] = None,
    *,
    active_node_id: Optional[str] = None,
    active_role_name: Optional[str] = None,
) -> str:
    """
    Convenience wrapper for UI/operator visibility.
    """

    snapshot = build_context_snapshot(
        job,
        prior_reports,
        active_node_id=active_node_id,
        active_role_name=active_role_name,
    )

    return format_context_for_operator(snapshot)


# ============================================================
# CONTEXT UPDATE HELPERS
# ============================================================

def build_shared_context_append_from_report(report: Any) -> str:
    """
    Build a compact append block for job.shared_context.

    We may later replace shared_context mutation with real stored ContextRecords.
    For now, this keeps compatibility with the V2 runtime.
    """

    return (
        f"\n\nLatest node update ({_safe_attr(report, 'node_ref', 'unknown_node')} / "
        f"{_safe_attr(report, 'role_name', 'unknown_role')}):\n"
        f"- Interpretation: {_clean_text(_safe_attr(report, 'current_task_interpretation', ''))}\n"
        f"- Contribution: {_clean_text(_safe_attr(report, 'turn_contribution', ''))}\n"
        f"- State Update: {_clean_text(_safe_attr(report, 'state_update', ''))}\n"
        f"- Handoff: {_clean_text(_safe_attr(report, 'handoff_to_next_node', ''))}\n"
        f"- Risks: {_clean_text(_safe_attr(report, 'risks_uncertainties', ''))}\n"
        f"- Readiness: {_clean_text(_safe_attr(report, 'readiness_vote', 'unknown'))} | "
        f"{_clean_text(_safe_attr(report, 'readiness_reason', ''))}\n"
    )


def update_job_shared_context_from_report(job: Any, report: Any) -> None:
    """
    Compatibility helper for the current mutable TriadJob.shared_context model.
    """

    existing_context = _clean_text(_safe_attr(job, "shared_context", ""))
    appended = build_shared_context_append_from_report(report)
    job.shared_context = (existing_context + appended).strip()


def clear_operator_guidance(job: Any) -> None:
    """
    Optional helper.

    We should NOT automatically call this yet unless we decide operator guidance
    should be one-cycle-only. For now, it is available but not forced.
    """

    if hasattr(job, "last_operator_guidance"):
        job.last_operator_guidance = None