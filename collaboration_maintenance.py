from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Iterable, Optional
from uuid import uuid4


# ============================================================
# PROJECT CRANKSHAFT V5.12.2
# MAINTENANCE / COLLABORATION CONTRACT
# ============================================================
#
# Purpose:
# - Establish the backend contract for future node-centered AI collaboration.
# - Represent a maintenance pause around node-grounded questions/issues.
# - Represent operator-approved guidance produced during collaboration.
# - Treat addressed issues as backend-handled through approved guidance,
#   without requiring a separate front-end reconciliation chore.
#
# Boundary:
# - Contract/state only.
# - No UI controls.
# - No AI/provider calls.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No child regeneration.
# - No upward synthesis write.
# - No parent synthesis rebuild.
# - No autonomous cycle resume.


MAINTENANCE_COLLABORATION_CONTRACT_VERSION = (
    "v5_12_2_maintenance_collaboration_contract"
)

OPERATING_MODE_PRODUCTION_CYCLE = "production_cycle"
OPERATING_MODE_MAINTENANCE_COLLABORATION = "maintenance_collaboration"

MAINTENANCE_SESSION_STATUS_ACTIVE = "active"
MAINTENANCE_SESSION_STATUS_RESUME_READY = "resume_ready"
MAINTENANCE_SESSION_STATUS_CLOSED = "closed"

COLLABORATION_ISSUE_STATUS_ACTIVE = "active"
COLLABORATION_ISSUE_STATUS_ADDRESSED = "addressed"
COLLABORATION_ISSUE_STATUS_REDIRECTED = "redirected"
COLLABORATION_ISSUE_STATUS_DEFERRED = "deferred"

GUIDANCE_DECISION_CLARIFICATION = "clarification"
GUIDANCE_DECISION_CREATIVE_DECISION = "creative_decision"
GUIDANCE_DECISION_REJECT_PREMISE = "reject_premise"
GUIDANCE_DECISION_REDIRECT = "redirect"
GUIDANCE_DECISION_DEFER = "defer"

_ALLOWED_SESSION_STATUSES = {
    MAINTENANCE_SESSION_STATUS_ACTIVE,
    MAINTENANCE_SESSION_STATUS_RESUME_READY,
    MAINTENANCE_SESSION_STATUS_CLOSED,
}

_ALLOWED_ISSUE_STATUSES = {
    COLLABORATION_ISSUE_STATUS_ACTIVE,
    COLLABORATION_ISSUE_STATUS_ADDRESSED,
    COLLABORATION_ISSUE_STATUS_REDIRECTED,
    COLLABORATION_ISSUE_STATUS_DEFERRED,
}

_ALLOWED_GUIDANCE_DECISIONS = {
    GUIDANCE_DECISION_CLARIFICATION,
    GUIDANCE_DECISION_CREATIVE_DECISION,
    GUIDANCE_DECISION_REJECT_PREMISE,
    GUIDANCE_DECISION_REDIRECT,
    GUIDANCE_DECISION_DEFER,
}


@dataclass(frozen=True)
class CollaborationIssueRef:
    """
    Lightweight node-grounded reference to a question or issue that caused
    maintenance/collaboration attention.

    This contract does not duplicate the full parent synthesis review object.
    It preserves the minimum provenance needed by future collaboration layers.
    """

    issue_ref: str
    question_or_prompt: str
    source_node_id: str
    source_node_label: str
    source_artifact_ref: str
    target_node_id: str = ""
    target_node_label: str = ""
    status: str = COLLABORATION_ISSUE_STATUS_ACTIVE
    addressed_by_guidance_ref: str = ""
    redirected_to_node_id: str = ""
    redirected_to_node_label: str = ""

    def to_dict(self) -> dict:
        return {
            "issue_ref": self.issue_ref,
            "question_or_prompt": self.question_or_prompt,
            "source_node_id": self.source_node_id,
            "source_node_label": self.source_node_label,
            "source_artifact_ref": self.source_artifact_ref,
            "target_node_id": self.target_node_id,
            "target_node_label": self.target_node_label,
            "status": self.status,
            "addressed_by_guidance_ref": self.addressed_by_guidance_ref,
            "redirected_to_node_id": self.redirected_to_node_id,
            "redirected_to_node_label": self.redirected_to_node_label,
        }


@dataclass(frozen=True)
class ApprovedCollaborationGuidance:
    """
    Operator-approved conversational outcome.

    Future AI chat may help propose or summarize this record, but durable
    writeback requires explicit operator approval.
    """

    guidance_ref: str
    session_ref: str
    originating_issue_ref: str
    selected_node_id: str
    selected_node_label: str
    operator_response: str
    approved_guidance_text: str
    decision_type: str
    addresses_originating_issue: bool
    target_node_id: str = ""
    target_node_label: str = ""
    provenance_note: str = ""

    def to_dict(self) -> dict:
        return {
            "guidance_ref": self.guidance_ref,
            "session_ref": self.session_ref,
            "originating_issue_ref": self.originating_issue_ref,
            "selected_node_id": self.selected_node_id,
            "selected_node_label": self.selected_node_label,
            "operator_response": self.operator_response,
            "approved_guidance_text": self.approved_guidance_text,
            "decision_type": self.decision_type,
            "addresses_originating_issue": self.addresses_originating_issue,
            "target_node_id": self.target_node_id,
            "target_node_label": self.target_node_label,
            "provenance_note": self.provenance_note,
        }


@dataclass(frozen=True)
class MaintenanceCollaborationSession:
    """
    Maintenance-mode session around selected ObjectiveTree node issues.

    The session represents a pause in forward production work. It contains
    issues and approved guidance only; it does not itself run later cycles.
    """

    contract_version: str
    session_ref: str
    selected_node_id: str
    selected_node_label: str
    entered_from_mode: str
    current_mode: str
    status: str
    issues: tuple[CollaborationIssueRef, ...] = field(default_factory=tuple)
    approved_guidance: tuple[ApprovedCollaborationGuidance, ...] = field(
        default_factory=tuple
    )
    resume_summary: str = ""

    def to_dict(self) -> dict:
        return {
            "contract_version": self.contract_version,
            "session_ref": self.session_ref,
            "selected_node_id": self.selected_node_id,
            "selected_node_label": self.selected_node_label,
            "entered_from_mode": self.entered_from_mode,
            "current_mode": self.current_mode,
            "status": self.status,
            "issues": [item.to_dict() for item in self.issues],
            "approved_guidance": [
                item.to_dict() for item in self.approved_guidance
            ],
            "resume_summary": self.resume_summary,
        }


@dataclass(frozen=True)
class MaintenanceCollaborationValidationResult:
    valid: bool
    errors: tuple[str, ...]
    warnings: tuple[str, ...]


def build_collaboration_issue_ref(
    *,
    issue_ref: str,
    question_or_prompt: str,
    source_node_id: str,
    source_node_label: str,
    source_artifact_ref: str,
    target_node_id: str = "",
    target_node_label: str = "",
) -> CollaborationIssueRef:
    """
    Build an active issue reference from a node-grounded captured question.
    """

    return CollaborationIssueRef(
        issue_ref=str(issue_ref or "").strip(),
        question_or_prompt=str(question_or_prompt or "").strip(),
        source_node_id=str(source_node_id or "").strip(),
        source_node_label=str(source_node_label or "").strip(),
        source_artifact_ref=str(source_artifact_ref or "").strip(),
        target_node_id=str(target_node_id or "").strip(),
        target_node_label=str(target_node_label or "").strip(),
        status=COLLABORATION_ISSUE_STATUS_ACTIVE,
    )


def begin_maintenance_collaboration_session(
    *,
    selected_node_id: str,
    selected_node_label: str,
    issues: Iterable[CollaborationIssueRef],
    session_ref: Optional[str] = None,
) -> MaintenanceCollaborationSession:
    """
    Begin a maintenance/collaboration session for a selected node.

    No runtime execution is stopped or resumed here. This is the contract
    state that later UI/runtime integration can attach to a real pause.
    """

    normalized_session_ref = (
        str(session_ref).strip()
        if session_ref is not None and str(session_ref).strip()
        else f"maintenance_collaboration_session_{uuid4().hex[:12]}"
    )

    return MaintenanceCollaborationSession(
        contract_version=MAINTENANCE_COLLABORATION_CONTRACT_VERSION,
        session_ref=normalized_session_ref,
        selected_node_id=str(selected_node_id or "").strip(),
        selected_node_label=str(selected_node_label or "").strip(),
        entered_from_mode=OPERATING_MODE_PRODUCTION_CYCLE,
        current_mode=OPERATING_MODE_MAINTENANCE_COLLABORATION,
        status=MAINTENANCE_SESSION_STATUS_ACTIVE,
        issues=tuple(issues),
        approved_guidance=(),
        resume_summary="",
    )


def active_collaboration_issues(
    session: MaintenanceCollaborationSession,
) -> tuple[CollaborationIssueRef, ...]:
    return tuple(
        issue
        for issue in session.issues
        if issue.status == COLLABORATION_ISSUE_STATUS_ACTIVE
    )


def _find_issue(
    session: MaintenanceCollaborationSession,
    issue_ref: str,
) -> Optional[CollaborationIssueRef]:
    normalized_ref = str(issue_ref or "").strip()

    for issue in session.issues:
        if issue.issue_ref == normalized_ref:
            return issue

    return None


def approve_collaboration_guidance(
    session: MaintenanceCollaborationSession,
    *,
    issue_ref: str,
    operator_response: str,
    approved_guidance_text: str,
    decision_type: str,
    addresses_originating_issue: bool = True,
    target_node_id: str = "",
    target_node_label: str = "",
    provenance_note: str = "",
    guidance_ref: Optional[str] = None,
) -> MaintenanceCollaborationSession:
    """
    Record an approved operator guidance outcome.

    Design rule:
    - When approved guidance addresses the originating issue, that issue is
      marked addressed in backend state during this writeback.
    - The operator should not need a second visible "reconcile origin" action.
    """

    if session.status != MAINTENANCE_SESSION_STATUS_ACTIVE:
        raise ValueError(
            "Approved guidance may only be recorded in an active "
            "maintenance collaboration session."
        )

    issue = _find_issue(session, issue_ref)

    if issue is None:
        raise ValueError(f"Unknown collaboration issue ref: {issue_ref}")

    normalized_decision = str(decision_type or "").strip()

    if normalized_decision not in _ALLOWED_GUIDANCE_DECISIONS:
        raise ValueError(
            f"Unsupported collaboration guidance decision type: {decision_type}"
        )

    normalized_operator_response = str(operator_response or "").strip()
    normalized_guidance_text = str(approved_guidance_text or "").strip()

    if not normalized_operator_response:
        raise ValueError("Operator response is required for approved guidance.")

    if not normalized_guidance_text:
        raise ValueError("Approved guidance text is required.")

    normalized_guidance_ref = (
        str(guidance_ref).strip()
        if guidance_ref is not None and str(guidance_ref).strip()
        else f"approved_collaboration_guidance_{uuid4().hex[:12]}"
    )

    guidance = ApprovedCollaborationGuidance(
        guidance_ref=normalized_guidance_ref,
        session_ref=session.session_ref,
        originating_issue_ref=issue.issue_ref,
        selected_node_id=session.selected_node_id,
        selected_node_label=session.selected_node_label,
        operator_response=normalized_operator_response,
        approved_guidance_text=normalized_guidance_text,
        decision_type=normalized_decision,
        addresses_originating_issue=bool(addresses_originating_issue),
        target_node_id=str(target_node_id or "").strip(),
        target_node_label=str(target_node_label or "").strip(),
        provenance_note=str(provenance_note or "").strip(),
    )

    replacement_issue = issue

    if normalized_decision == GUIDANCE_DECISION_REDIRECT:
        replacement_issue = replace(
            issue,
            status=COLLABORATION_ISSUE_STATUS_REDIRECTED,
            addressed_by_guidance_ref=guidance.guidance_ref,
            redirected_to_node_id=guidance.target_node_id,
            redirected_to_node_label=guidance.target_node_label,
        )
    elif normalized_decision == GUIDANCE_DECISION_DEFER:
        replacement_issue = replace(
            issue,
            status=COLLABORATION_ISSUE_STATUS_DEFERRED,
            addressed_by_guidance_ref=guidance.guidance_ref,
        )
    elif addresses_originating_issue:
        replacement_issue = replace(
            issue,
            status=COLLABORATION_ISSUE_STATUS_ADDRESSED,
            addressed_by_guidance_ref=guidance.guidance_ref,
        )

    updated_issues = tuple(
        replacement_issue if candidate.issue_ref == issue.issue_ref else candidate
        for candidate in session.issues
    )

    return replace(
        session,
        issues=updated_issues,
        approved_guidance=session.approved_guidance + (guidance,),
    )


def prepare_maintenance_session_for_resume(
    session: MaintenanceCollaborationSession,
) -> MaintenanceCollaborationSession:
    """
    Mark a maintenance session resume-ready once it has approved guidance and
    no still-active issues.

    This records readiness only. It does not execute or resume any AI cycle.
    """

    if session.status != MAINTENANCE_SESSION_STATUS_ACTIVE:
        raise ValueError(
            "Only an active maintenance collaboration session can become "
            "resume-ready."
        )

    remaining = active_collaboration_issues(session)

    if remaining:
        raise ValueError(
            "Cannot prepare maintenance session for resume while active "
            "collaboration issues remain."
        )

    if not session.approved_guidance:
        raise ValueError(
            "Cannot prepare maintenance session for resume without approved "
            "guidance."
        )

    addressed_count = sum(
        1
        for issue in session.issues
        if issue.status == COLLABORATION_ISSUE_STATUS_ADDRESSED
    )
    redirected_count = sum(
        1
        for issue in session.issues
        if issue.status == COLLABORATION_ISSUE_STATUS_REDIRECTED
    )
    deferred_count = sum(
        1
        for issue in session.issues
        if issue.status == COLLABORATION_ISSUE_STATUS_DEFERRED
    )

    summary = (
        f"Maintenance guidance approved for {session.selected_node_label}: "
        f"{addressed_count} addressed, {redirected_count} redirected, "
        f"{deferred_count} deferred. Production cycles may later resume "
        "using approved guidance."
    )

    return replace(
        session,
        status=MAINTENANCE_SESSION_STATUS_RESUME_READY,
        resume_summary=summary,
    )


def validate_maintenance_collaboration_session(
    session: MaintenanceCollaborationSession,
) -> MaintenanceCollaborationValidationResult:
    errors: list[str] = []
    warnings: list[str] = []

    if session.contract_version != MAINTENANCE_COLLABORATION_CONTRACT_VERSION:
        errors.append("Unsupported maintenance collaboration contract version.")

    if not session.session_ref:
        errors.append("Maintenance collaboration session requires session_ref.")

    if not session.selected_node_id:
        errors.append("Maintenance collaboration session requires selected_node_id.")

    if not session.selected_node_label:
        errors.append("Maintenance collaboration session requires selected_node_label.")

    if session.current_mode != OPERATING_MODE_MAINTENANCE_COLLABORATION:
        errors.append(
            "Maintenance collaboration session must remain in "
            "maintenance_collaboration mode until runtime resume integration exists."
        )

    if session.status not in _ALLOWED_SESSION_STATUSES:
        errors.append(f"Unsupported maintenance session status: {session.status}")

    if not session.issues:
        warnings.append("Maintenance collaboration session has no active issue inputs.")

    issue_refs: set[str] = set()
    guidance_refs: set[str] = set()

    for issue in session.issues:
        if not issue.issue_ref:
            errors.append("Collaboration issue requires issue_ref.")
        elif issue.issue_ref in issue_refs:
            errors.append(f"Duplicate collaboration issue ref: {issue.issue_ref}")
        issue_refs.add(issue.issue_ref)

        if not issue.question_or_prompt:
            errors.append(
                f"Collaboration issue {issue.issue_ref} requires question_or_prompt."
            )

        if issue.status not in _ALLOWED_ISSUE_STATUSES:
            errors.append(
                f"Unsupported collaboration issue status for {issue.issue_ref}: "
                f"{issue.status}"
            )

    for guidance in session.approved_guidance:
        if not guidance.guidance_ref:
            errors.append("Approved collaboration guidance requires guidance_ref.")
        elif guidance.guidance_ref in guidance_refs:
            errors.append(
                f"Duplicate approved collaboration guidance ref: "
                f"{guidance.guidance_ref}"
            )
        guidance_refs.add(guidance.guidance_ref)

        if guidance.originating_issue_ref not in issue_refs:
            errors.append(
                "Approved collaboration guidance must refer to an issue in "
                "the same maintenance session."
            )

        if guidance.decision_type not in _ALLOWED_GUIDANCE_DECISIONS:
            errors.append(
                f"Unsupported approved guidance decision type: "
                f"{guidance.decision_type}"
            )

        if not guidance.approved_guidance_text:
            errors.append("Approved collaboration guidance text is required.")

    if (
        session.status == MAINTENANCE_SESSION_STATUS_RESUME_READY
        and active_collaboration_issues(session)
    ):
        errors.append(
            "Resume-ready maintenance session cannot retain active issues."
        )

    return MaintenanceCollaborationValidationResult(
        valid=not errors,
        errors=tuple(errors),
        warnings=tuple(warnings),
    )


def format_maintenance_collaboration_session(
    session: MaintenanceCollaborationSession,
) -> str:
    active_count = len(active_collaboration_issues(session))
    addressed_count = sum(
        1
        for issue in session.issues
        if issue.status == COLLABORATION_ISSUE_STATUS_ADDRESSED
    )
    redirected_count = sum(
        1
        for issue in session.issues
        if issue.status == COLLABORATION_ISSUE_STATUS_REDIRECTED
    )
    deferred_count = sum(
        1
        for issue in session.issues
        if issue.status == COLLABORATION_ISSUE_STATUS_DEFERRED
    )

    lines = [
        "PROJECT CRANKSHAFT — MAINTENANCE / COLLABORATION SESSION",
        "==========================================================",
        "",
        f"Contract Version: {session.contract_version}",
        f"Session Ref: {session.session_ref}",
        f"Selected Node: {session.selected_node_label}",
        f"Selected Node ID: {session.selected_node_id}",
        f"Entered From Mode: {session.entered_from_mode}",
        f"Current Mode: {session.current_mode}",
        f"Session Status: {session.status}",
        "",
        "ISSUE STATUS",
        "------------",
        f"Active: {active_count}",
        f"Addressed through approved guidance: {addressed_count}",
        f"Redirected through approved guidance: {redirected_count}",
        f"Deferred: {deferred_count}",
        f"Approved Guidance Records: {len(session.approved_guidance)}",
        "",
        "ACTIVE COLLABORATION ITEMS",
        "--------------------------",
    ]

    active_issues = active_collaboration_issues(session)

    if active_issues:
        for index, issue in enumerate(active_issues, start=1):
            lines.append(
                f"{index}. [{issue.status}] {issue.question_or_prompt}"
            )
    else:
        lines.append("No active collaboration issues remain.")

    if session.resume_summary:
        lines.extend(
            [
                "",
                "RESUME PREPARATION",
                "------------------",
                session.resume_summary,
            ]
        )

    return "\n".join(lines)