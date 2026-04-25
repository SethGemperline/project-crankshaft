from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, List, Optional


# ============================================================
# PROJECT CRANKSHAFT V2.1
# COMPLETION LAYER v0
# ============================================================
#
# Purpose:
# - Provide a simple, observable definition of "done."
# - Keep completion separate from health scoring.
# - Use existing readiness votes: ready / revise / blocked.
# - Avoid V3 completion intelligence, confidence modeling, or convergence logic.
#
# V2.1 rule:
# - Any blocked -> STOP / blocked
# - Any revise  -> CONTINUE / revise_needed
# - All ready   -> COMPLETE / handoff_ready


# ============================================================
# DATA MODELS
# ============================================================

@dataclass
class NodeCompletionVote:
    node_ref: str
    role_name: str
    readiness_vote: str
    readiness_confidence: float
    readiness_reason: str
    report_id: str


@dataclass
class CompletionDecision:
    """
    Structured completion decision for one completed triad cycle.

    This is deliberately not a health engine.
    It only answers:
    - Is the triad done?
    - Should it continue?
    - Is it blocked?
    """

    decision_id: str
    triad_ref: str
    cycle_id: str

    completion_state: str
    recommended_action: str
    health_state: str
    explanation_summary: str
    warning_flags: List[str] = field(default_factory=list)

    votes: List[NodeCompletionVote] = field(default_factory=list)
    ready_count: int = 0
    revise_count: int = 0
    blocked_count: int = 0
    unknown_count: int = 0

    primary_authority_node_ref: Optional[str] = "node_c"
    primary_authority_vote: Optional[str] = None
    primary_authority_reason: Optional[str] = None

    is_complete: bool = False
    is_blocked: bool = False
    should_continue: bool = False

    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())


# ============================================================
# HELPERS
# ============================================================

def make_completion_id() -> str:
    # Local import avoids needing uuid unless this file is actually used.
    import uuid

    return f"completion_{uuid.uuid4().hex[:8]}"


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _safe_attr(obj: Any, attr_name: str, fallback: Any = None) -> Any:
    return getattr(obj, attr_name, fallback)


def normalize_readiness_vote(value: Any) -> str:
    """
    Normalize model/backend vote variants into the V2.1 vote set.

    Allowed V2.1 votes:
    - ready
    - revise
    - blocked
    """

    vote = _clean_text(value).lower()

    if vote in {"ready", "revise", "blocked"}:
        return vote

    if vote in {"complete", "done", "handoff_ready", "handoff ready", "final"}:
        return "ready"

    if vote in {
        "continue",
        "revision",
        "needs_revision",
        "needs revision",
        "revise_needed",
        "revise needed",
        "retry",
    }:
        return "revise"

    if vote in {"stop", "stuck", "halt", "blocked_state", "cannot_continue"}:
        return "blocked"

    return "unknown"


def clamp_confidence(value: Any) -> float:
    try:
        confidence = float(value)
    except (TypeError, ValueError):
        return 0.5

    return max(0.0, min(1.0, confidence))


def extract_node_completion_vote(report: Any) -> NodeCompletionVote:
    return NodeCompletionVote(
        node_ref=_clean_text(_safe_attr(report, "node_ref", "unknown_node")),
        role_name=_clean_text(_safe_attr(report, "role_name", "unknown_role")),
        readiness_vote=normalize_readiness_vote(
            _safe_attr(report, "readiness_vote", "unknown")
        ),
        readiness_confidence=clamp_confidence(
            _safe_attr(report, "readiness_confidence", 0.5)
        ),
        readiness_reason=_clean_text(
            _safe_attr(report, "readiness_reason", "No readiness reason provided.")
        ),
        report_id=_clean_text(_safe_attr(report, "report_id", "unknown_report")),
    )


def _get_primary_authority_vote(
    votes: List[NodeCompletionVote],
    primary_authority_node_ref: str = "node_c",
) -> tuple[Optional[str], Optional[str]]:
    for vote in votes:
        if vote.node_ref == primary_authority_node_ref:
            return vote.readiness_vote, vote.readiness_reason

    return None, None


# ============================================================
# DECISION BUILDER
# ============================================================

def build_completion_decision(
    reports: List[Any],
    *,
    triad_ref: str,
    cycle_id: str,
    expected_report_count: int = 3,
    primary_authority_node_ref: str = "node_c",
) -> CompletionDecision:
    """
    Build a V2.1 completion decision from node readiness votes.

    This is intentionally simple:
    - No scoring.
    - No confidence weighting.
    - No health-engine intelligence.
    - No reviewer override yet.
    """

    votes = [extract_node_completion_vote(report) for report in reports]

    ready_count = sum(1 for vote in votes if vote.readiness_vote == "ready")
    revise_count = sum(1 for vote in votes if vote.readiness_vote == "revise")
    blocked_count = sum(1 for vote in votes if vote.readiness_vote == "blocked")
    unknown_count = sum(1 for vote in votes if vote.readiness_vote == "unknown")

    primary_vote, primary_reason = _get_primary_authority_vote(
        votes,
        primary_authority_node_ref=primary_authority_node_ref,
    )

    if len(votes) != expected_report_count:
        return CompletionDecision(
            decision_id=make_completion_id(),
            triad_ref=triad_ref,
            cycle_id=cycle_id,
            completion_state="uncertain",
            recommended_action="revise_needed",
            health_state="YELLOW",
            explanation_summary=(
                f"Completion layer expected {expected_report_count} node vote(s), "
                f"but received {len(votes)}. Continue or inspect before handoff."
            ),
            warning_flags=["invalid_completion_vote_count"],
            votes=votes,
            ready_count=ready_count,
            revise_count=revise_count,
            blocked_count=blocked_count,
            unknown_count=unknown_count,
            primary_authority_node_ref=primary_authority_node_ref,
            primary_authority_vote=primary_vote,
            primary_authority_reason=primary_reason,
            is_complete=False,
            is_blocked=False,
            should_continue=True,
        )

    if blocked_count > 0:
        return CompletionDecision(
            decision_id=make_completion_id(),
            triad_ref=triad_ref,
            cycle_id=cycle_id,
            completion_state="blocked",
            recommended_action="blocked",
            health_state="RED",
            explanation_summary=(
                "One or more nodes reported BLOCKED. The triad requires operator input."
            ),
            warning_flags=["blocked"],
            votes=votes,
            ready_count=ready_count,
            revise_count=revise_count,
            blocked_count=blocked_count,
            unknown_count=unknown_count,
            primary_authority_node_ref=primary_authority_node_ref,
            primary_authority_vote=primary_vote,
            primary_authority_reason=primary_reason,
            is_complete=False,
            is_blocked=True,
            should_continue=False,
        )

    if revise_count > 0:
        return CompletionDecision(
            decision_id=make_completion_id(),
            triad_ref=triad_ref,
            cycle_id=cycle_id,
            completion_state="continue",
            recommended_action="revise_needed",
            health_state="YELLOW",
            explanation_summary=(
                "One or more nodes reported REVISION NEEDED. Another cycle is recommended."
            ),
            warning_flags=["revise_needed"],
            votes=votes,
            ready_count=ready_count,
            revise_count=revise_count,
            blocked_count=blocked_count,
            unknown_count=unknown_count,
            primary_authority_node_ref=primary_authority_node_ref,
            primary_authority_vote=primary_vote,
            primary_authority_reason=primary_reason,
            is_complete=False,
            is_blocked=False,
            should_continue=True,
        )

    if unknown_count > 0:
        return CompletionDecision(
            decision_id=make_completion_id(),
            triad_ref=triad_ref,
            cycle_id=cycle_id,
            completion_state="uncertain",
            recommended_action="revise_needed",
            health_state="YELLOW",
            explanation_summary=(
                "One or more readiness votes were unknown. Continue or inspect before handoff."
            ),
            warning_flags=["unknown_readiness_vote"],
            votes=votes,
            ready_count=ready_count,
            revise_count=revise_count,
            blocked_count=blocked_count,
            unknown_count=unknown_count,
            primary_authority_node_ref=primary_authority_node_ref,
            primary_authority_vote=primary_vote,
            primary_authority_reason=primary_reason,
            is_complete=False,
            is_blocked=False,
            should_continue=True,
        )

    if ready_count == expected_report_count:
        return CompletionDecision(
            decision_id=make_completion_id(),
            triad_ref=triad_ref,
            cycle_id=cycle_id,
            completion_state="complete",
            recommended_action="handoff_ready",
            health_state="GREEN",
            explanation_summary=(
                "All nodes reported READY. The artifact is ready for handoff."
            ),
            warning_flags=[],
            votes=votes,
            ready_count=ready_count,
            revise_count=revise_count,
            blocked_count=blocked_count,
            unknown_count=unknown_count,
            primary_authority_node_ref=primary_authority_node_ref,
            primary_authority_vote=primary_vote,
            primary_authority_reason=primary_reason,
            is_complete=True,
            is_blocked=False,
            should_continue=False,
        )

    return CompletionDecision(
        decision_id=make_completion_id(),
        triad_ref=triad_ref,
        cycle_id=cycle_id,
        completion_state="uncertain",
        recommended_action="revise_needed",
        health_state="YELLOW",
        explanation_summary="Triad completion state could not be determined cleanly.",
        warning_flags=["uncertain_completion_state"],
        votes=votes,
        ready_count=ready_count,
        revise_count=revise_count,
        blocked_count=blocked_count,
        unknown_count=unknown_count,
        primary_authority_node_ref=primary_authority_node_ref,
        primary_authority_vote=primary_vote,
        primary_authority_reason=primary_reason,
        is_complete=False,
        is_blocked=False,
        should_continue=True,
    )


# ============================================================
# FORMATTERS
# ============================================================

def format_completion_decision_for_operator(decision: CompletionDecision) -> str:
    lines: List[str] = [
        "COMPLETION DECISION",
        "===================",
        f"Decision ID: {decision.decision_id}",
        f"Triad: {decision.triad_ref}",
        f"Cycle: {decision.cycle_id}",
        f"Completion State: {decision.completion_state}",
        f"Recommended Action: {decision.recommended_action}",
        f"Health State: {decision.health_state}",
        f"Is Complete: {decision.is_complete}",
        f"Is Blocked: {decision.is_blocked}",
        f"Should Continue: {decision.should_continue}",
        "",
        "Vote Counts",
        "-----------",
        f"Ready: {decision.ready_count}",
        f"Revise: {decision.revise_count}",
        f"Blocked: {decision.blocked_count}",
        f"Unknown: {decision.unknown_count}",
        "",
        "Primary Authority",
        "-----------------",
        f"Node: {decision.primary_authority_node_ref}",
        f"Vote: {decision.primary_authority_vote or 'unknown'}",
        f"Reason: {decision.primary_authority_reason or 'none'}",
        "",
        "Explanation",
        "-----------",
        decision.explanation_summary,
        "",
        "Warning Flags",
        "-------------",
        ", ".join(decision.warning_flags) if decision.warning_flags else "none",
        "",
        "Node Votes",
        "----------",
    ]

    for vote in decision.votes:
        lines.append(
            f"- {vote.node_ref} / {vote.role_name}: "
            f"{vote.readiness_vote} "
            f"({vote.readiness_confidence:.2f}) — "
            f"{vote.readiness_reason}"
        )

    return "\n".join(lines).strip()


def format_completion_decision_compact(decision: CompletionDecision) -> str:
    return (
        f"completion_state={decision.completion_state} | "
        f"action={decision.recommended_action} | "
        f"ready={decision.ready_count} "
        f"revise={decision.revise_count} "
        f"blocked={decision.blocked_count} "
        f"unknown={decision.unknown_count}"
    )