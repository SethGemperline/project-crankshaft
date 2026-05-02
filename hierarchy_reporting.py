from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Any, Dict, List, Optional

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_BLOCKED,
    OBJECTIVE_NODE_STATUS_COMPLETE,
    OBJECTIVE_NODE_STATUS_PAUSED,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    ObjectiveTree,
    ObjectiveTreeNode,
)


# ============================================================
# PROJECT CRANKSHAFT V4.3
# HIERARCHY REPORTING / UPWARD SUMMARY LAYER
# ============================================================
#
# Purpose:
# - Summarize objective-node progress inside an ObjectiveTree.
# - Summarize child objective status under a parent objective.
# - Produce compact parent-facing rollups without dumping full history.
#
# Boundary:
# - This does NOT run parent triads.
# - This does NOT route work.
# - This does NOT spawn child triads.
# - This does NOT mutate the ObjectiveTree.
# - This does NOT mutate the TriadRegistry.
# - This does NOT change Completion.
# - This does NOT change Judgment.
# - This does NOT inject context.
#
# V4.3 question:
#   Can child objective status be compactly reported upward to a parent?


# ============================================================
# REPORT STATUS CONSTANTS
# ============================================================

HIERARCHY_STATUS_NOT_STARTED = "not_started"
HIERARCHY_STATUS_ACTIVE = "active"
HIERARCHY_STATUS_COMPLETE = "complete"
HIERARCHY_STATUS_BLOCKED = "blocked"
HIERARCHY_STATUS_NEEDS_DETAIL = "needs_detail"
HIERARCHY_STATUS_REVIEW_NEEDED = "review_needed"

_ALLOWED_HIERARCHY_STATUSES = {
    HIERARCHY_STATUS_NOT_STARTED,
    HIERARCHY_STATUS_ACTIVE,
    HIERARCHY_STATUS_COMPLETE,
    HIERARCHY_STATUS_BLOCKED,
    HIERARCHY_STATUS_NEEDS_DETAIL,
    HIERARCHY_STATUS_REVIEW_NEEDED,
}


# ============================================================
# DATA MODELS
# ============================================================

@dataclass
class ObjectiveNodeProgressSummary:
    """
    Compact progress summary for one objective tree node.

    This is a reporting object only.
    It should not be used as a control decision.
    """

    objective_node_id: str
    label: str
    depth: int
    status_category: str

    objective_field_ref: Optional[str] = None
    parent_objective_node_id: Optional[str] = None

    assigned_triad_refs: List[str] = field(default_factory=list)

    child_count: int = 0
    complete_child_count: int = 0
    active_child_count: int = 0
    blocked_child_count: int = 0
    needs_detail_child_count: int = 0
    review_needed_child_count: int = 0
    not_started_child_count: int = 0

    work_completed: str = ""
    work_remaining: str = ""
    blocked_notes: str = ""
    parent_should_know: str = ""

    warning_flags: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ChildObjectiveStatusReport:
    """
    Parent-facing status report for one direct child objective.
    """

    parent_objective_node_id: str
    child_objective_node_id: str
    child_label: str
    child_status_category: str

    assigned_triad_refs: List[str] = field(default_factory=list)
    child_count: int = 0

    summary_for_parent: str = ""
    warning_flags: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ParentObjectiveRollup:
    """
    Compact rollup of direct child objective status under one parent.
    """

    parent_objective_node_id: str
    parent_label: str
    parent_status_category: str

    child_reports: List[ChildObjectiveStatusReport] = field(default_factory=list)

    total_child_count: int = 0
    status_counts: Dict[str, int] = field(default_factory=dict)

    rollup_summary: str = ""
    parent_should_know: str = ""

    warning_flags: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


# ============================================================
# SMALL HELPERS
# ============================================================

def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _safe_attr(obj: Any, attr_name: str, fallback: Any = None) -> Any:
    return getattr(obj, attr_name, fallback)


def _unique_clean_values(values: List[Any]) -> List[str]:
    result: List[str] = []
    seen = set()

    for value in values:
        cleaned = _clean_text(value)

        if not cleaned or cleaned in seen:
            continue

        seen.add(cleaned)
        result.append(cleaned)

    return result


def _get_assigned_triad_refs(
    node: ObjectiveTreeNode,
    triad_registry: Any = None,
) -> List[str]:
    refs: List[Any] = []

    if node.assigned_triad_ref:
        refs.append(node.assigned_triad_ref)

    if triad_registry is not None and hasattr(triad_registry, "get_triads_for_objective_node"):
        try:
            registrations = triad_registry.get_triads_for_objective_node(
                node.objective_node_id,
            )
            refs.extend(
                _safe_attr(registration, "triad_ref", "")
                for registration in registrations
            )
        except Exception:
            # Reporting should not crash merely because an optional registry
            # is malformed. Validation remains the registry's responsibility.
            pass

    return _unique_clean_values(refs)


def _node_has_detail(node: ObjectiveTreeNode) -> bool:
    """
    Return True if the node has enough operator-facing detail to be treated
    as a defined piece of work.

    Important:
    objective_field_ref alone is not enough. A field ref may exist even when
    the objective node still lacks usable description, notes, children, or an
    assignment.
    """

    return bool(
        _clean_text(node.description)
        or _clean_text(node.notes)
        or node.child_objective_node_ids
        or node.assigned_triad_ref
    )


def _derive_node_status_category(
    node: ObjectiveTreeNode,
    *,
    assigned_triad_refs: Optional[List[str]] = None,
) -> str:
    assigned_triad_refs = assigned_triad_refs or []

    if node.status == OBJECTIVE_NODE_STATUS_COMPLETE:
        return HIERARCHY_STATUS_COMPLETE

    if node.status == OBJECTIVE_NODE_STATUS_BLOCKED:
        return HIERARCHY_STATUS_BLOCKED

    if node.status == OBJECTIVE_NODE_STATUS_ACTIVE:
        return HIERARCHY_STATUS_ACTIVE

    if node.status == OBJECTIVE_NODE_STATUS_PAUSED:
        return HIERARCHY_STATUS_REVIEW_NEEDED

    if node.status == OBJECTIVE_NODE_STATUS_PROPOSED:
        if not _node_has_detail(node) and not assigned_triad_refs:
            return HIERARCHY_STATUS_NEEDS_DETAIL

        return HIERARCHY_STATUS_NOT_STARTED

    return HIERARCHY_STATUS_REVIEW_NEEDED


def _count_child_statuses(
    tree: ObjectiveTree,
    parent_node: ObjectiveTreeNode,
    triad_registry: Any = None,
) -> Dict[str, int]:
    counts = {
        HIERARCHY_STATUS_NOT_STARTED: 0,
        HIERARCHY_STATUS_ACTIVE: 0,
        HIERARCHY_STATUS_COMPLETE: 0,
        HIERARCHY_STATUS_BLOCKED: 0,
        HIERARCHY_STATUS_NEEDS_DETAIL: 0,
        HIERARCHY_STATUS_REVIEW_NEEDED: 0,
    }

    for child in tree.get_children(parent_node.objective_node_id):
        assigned_refs = _get_assigned_triad_refs(child, triad_registry)
        child_status = _derive_node_status_category(
            child,
            assigned_triad_refs=assigned_refs,
        )
        counts[child_status] = counts.get(child_status, 0) + 1

    return counts


def _build_work_completed_text(
    node: ObjectiveTreeNode,
    child_counts: Dict[str, int],
) -> str:
    total_children = sum(child_counts.values())
    complete_children = child_counts.get(HIERARCHY_STATUS_COMPLETE, 0)

    if node.status == OBJECTIVE_NODE_STATUS_COMPLETE:
        return "Objective is marked complete."

    if total_children > 0:
        return (
            f"{complete_children} of {total_children} direct child objectives "
            f"are marked complete."
        )

    if node.status == OBJECTIVE_NODE_STATUS_ACTIVE:
        return "Objective is active, but no child completion details are available yet."

    return "No completed work is reported for this objective yet."


def _build_work_remaining_text(
    node: ObjectiveTreeNode,
    child_counts: Dict[str, int],
) -> str:
    total_children = sum(child_counts.values())
    complete_children = child_counts.get(HIERARCHY_STATUS_COMPLETE, 0)
    remaining_children = max(0, total_children - complete_children)

    if node.status == OBJECTIVE_NODE_STATUS_COMPLETE:
        return "No remaining work is indicated."

    if total_children > 0:
        return f"{remaining_children} direct child objectives remain open."

    if not _node_has_detail(node):
        return "Objective needs more detail before remaining work can be summarized."

    return "Objective remains open."


def _build_blocked_notes(
    node: ObjectiveTreeNode,
    child_counts: Dict[str, int],
) -> str:
    blocked_children = child_counts.get(HIERARCHY_STATUS_BLOCKED, 0)

    if node.status == OBJECTIVE_NODE_STATUS_BLOCKED:
        return "This objective is marked blocked."

    if blocked_children:
        return f"{blocked_children} direct child objective(s) are blocked."

    return ""


def _build_parent_should_know(
    *,
    node: ObjectiveTreeNode,
    status_category: str,
    child_counts: Dict[str, int],
    assigned_triad_refs: List[str],
) -> str:
    total_children = sum(child_counts.values())
    blocked_children = child_counts.get(HIERARCHY_STATUS_BLOCKED, 0)
    review_children = child_counts.get(HIERARCHY_STATUS_REVIEW_NEEDED, 0)
    needs_detail_children = child_counts.get(HIERARCHY_STATUS_NEEDS_DETAIL, 0)

    if status_category == HIERARCHY_STATUS_BLOCKED:
        return f"{node.label} is blocked and should be inspected before relying on it."

    if blocked_children:
        return f"{node.label} has blocked child work that may affect the parent objective."

    if needs_detail_children:
        return f"{node.label} has child work that needs more detail before progress can be trusted."

    if review_children:
        return f"{node.label} has child work waiting for review."

    if status_category == HIERARCHY_STATUS_COMPLETE:
        return f"{node.label} is complete."

    if assigned_triad_refs:
        return f"{node.label} is assigned to triad(s): {', '.join(assigned_triad_refs)}."

    if total_children:
        return f"{node.label} has {total_children} direct child objective(s) to track."

    return f"{node.label} has no child rollup information yet."


def _warning_flags_for_summary(
    *,
    status_category: str,
    child_counts: Dict[str, int],
    assigned_triad_refs: List[str],
) -> List[str]:
    flags: List[str] = []

    if status_category == HIERARCHY_STATUS_BLOCKED:
        flags.append("objective_blocked")

    if status_category == HIERARCHY_STATUS_NEEDS_DETAIL:
        flags.append("objective_needs_detail")

    if child_counts.get(HIERARCHY_STATUS_BLOCKED, 0):
        flags.append("blocked_child_objective")

    if child_counts.get(HIERARCHY_STATUS_NEEDS_DETAIL, 0):
        flags.append("child_objective_needs_detail")

    if not assigned_triad_refs and sum(child_counts.values()) == 0:
        flags.append("no_assigned_triad_or_children")

    return flags


# ============================================================
# BUILDERS
# ============================================================

def build_objective_node_progress_summary(
    tree: ObjectiveTree,
    objective_node_id: str,
    *,
    triad_registry: Any = None,
) -> ObjectiveNodeProgressSummary:
    node = tree.get_node(objective_node_id)
    assigned_refs = _get_assigned_triad_refs(node, triad_registry)
    child_counts = _count_child_statuses(tree, node, triad_registry)

    status_category = _derive_node_status_category(
        node,
        assigned_triad_refs=assigned_refs,
    )

    warning_flags = _warning_flags_for_summary(
        status_category=status_category,
        child_counts=child_counts,
        assigned_triad_refs=assigned_refs,
    )

    return ObjectiveNodeProgressSummary(
        objective_node_id=node.objective_node_id,
        label=node.label,
        depth=node.depth,
        status_category=status_category,
        objective_field_ref=node.objective_field_ref,
        parent_objective_node_id=node.parent_objective_node_id,
        assigned_triad_refs=assigned_refs,
        child_count=sum(child_counts.values()),
        complete_child_count=child_counts.get(HIERARCHY_STATUS_COMPLETE, 0),
        active_child_count=child_counts.get(HIERARCHY_STATUS_ACTIVE, 0),
        blocked_child_count=child_counts.get(HIERARCHY_STATUS_BLOCKED, 0),
        needs_detail_child_count=child_counts.get(HIERARCHY_STATUS_NEEDS_DETAIL, 0),
        review_needed_child_count=child_counts.get(HIERARCHY_STATUS_REVIEW_NEEDED, 0),
        not_started_child_count=child_counts.get(HIERARCHY_STATUS_NOT_STARTED, 0),
        work_completed=_build_work_completed_text(node, child_counts),
        work_remaining=_build_work_remaining_text(node, child_counts),
        blocked_notes=_build_blocked_notes(node, child_counts),
        parent_should_know=_build_parent_should_know(
            node=node,
            status_category=status_category,
            child_counts=child_counts,
            assigned_triad_refs=assigned_refs,
        ),
        warning_flags=warning_flags,
    )


def build_child_objective_status_report(
    tree: ObjectiveTree,
    child_objective_node_id: str,
    *,
    triad_registry: Any = None,
) -> ChildObjectiveStatusReport:
    child_summary = build_objective_node_progress_summary(
        tree,
        child_objective_node_id,
        triad_registry=triad_registry,
    )

    if child_summary.parent_objective_node_id is None:
        raise ValueError(
            "Cannot build child objective status report for root node."
        )

    return ChildObjectiveStatusReport(
        parent_objective_node_id=child_summary.parent_objective_node_id,
        child_objective_node_id=child_summary.objective_node_id,
        child_label=child_summary.label,
        child_status_category=child_summary.status_category,
        assigned_triad_refs=child_summary.assigned_triad_refs,
        child_count=child_summary.child_count,
        summary_for_parent=child_summary.parent_should_know,
        warning_flags=child_summary.warning_flags,
    )


def build_parent_objective_rollup(
    tree: ObjectiveTree,
    parent_objective_node_id: str,
    *,
    triad_registry: Any = None,
) -> ParentObjectiveRollup:
    parent_summary = build_objective_node_progress_summary(
        tree,
        parent_objective_node_id,
        triad_registry=triad_registry,
    )

    child_reports = [
        build_child_objective_status_report(
            tree,
            child.objective_node_id,
            triad_registry=triad_registry,
        )
        for child in tree.get_children(parent_objective_node_id)
    ]

    status_counts = {
        HIERARCHY_STATUS_NOT_STARTED: 0,
        HIERARCHY_STATUS_ACTIVE: 0,
        HIERARCHY_STATUS_COMPLETE: 0,
        HIERARCHY_STATUS_BLOCKED: 0,
        HIERARCHY_STATUS_NEEDS_DETAIL: 0,
        HIERARCHY_STATUS_REVIEW_NEEDED: 0,
    }

    for child_report in child_reports:
        status_counts[child_report.child_status_category] += 1

    total_child_count = len(child_reports)
    blocked_count = status_counts[HIERARCHY_STATUS_BLOCKED]
    complete_count = status_counts[HIERARCHY_STATUS_COMPLETE]
    active_count = status_counts[HIERARCHY_STATUS_ACTIVE]
    needs_detail_count = status_counts[HIERARCHY_STATUS_NEEDS_DETAIL]
    review_needed_count = status_counts[HIERARCHY_STATUS_REVIEW_NEEDED]

    warning_flags: List[str] = []

    if blocked_count:
        warning_flags.append("parent_has_blocked_children")

    if needs_detail_count:
        warning_flags.append("parent_has_children_needing_detail")

    if review_needed_count:
        warning_flags.append("parent_has_children_needing_review")

    if total_child_count == 0:
        warning_flags.append("parent_has_no_child_objectives")

    if total_child_count == 0:
        rollup_summary = "No child objectives are available for rollup."
    else:
        rollup_summary = (
            f"{complete_count}/{total_child_count} child objectives complete; "
            f"{active_count} active; "
            f"{blocked_count} blocked; "
            f"{needs_detail_count} need detail; "
            f"{review_needed_count} need review."
        )

    if blocked_count:
        parent_should_know = (
            "At least one child objective is blocked and may affect parent progress."
        )
    elif needs_detail_count:
        parent_should_know = (
            "At least one child objective needs more detail before progress can be trusted."
        )
    elif total_child_count > 0 and complete_count == total_child_count:
        parent_should_know = "All direct child objectives are complete."
    elif active_count:
        parent_should_know = "Child objective work is active."
    elif total_child_count:
        parent_should_know = "Child objectives exist but are not active yet."
    else:
        parent_should_know = "Parent has no child objective reports yet."

    return ParentObjectiveRollup(
        parent_objective_node_id=parent_summary.objective_node_id,
        parent_label=parent_summary.label,
        parent_status_category=parent_summary.status_category,
        child_reports=child_reports,
        total_child_count=total_child_count,
        status_counts=status_counts,
        rollup_summary=rollup_summary,
        parent_should_know=parent_should_know,
        warning_flags=warning_flags,
    )


# ============================================================
# FORMATTERS
# ============================================================

def format_objective_node_progress_summary(
    summary: ObjectiveNodeProgressSummary,
) -> str:
    lines = [
        "OBJECTIVE NODE PROGRESS SUMMARY",
        "-------------------------------",
        f"Objective Node ID: {summary.objective_node_id}",
        f"Label: {summary.label}",
        f"Depth: {summary.depth}",
        f"Status Category: {summary.status_category}",
        f"Objective Field Ref: {summary.objective_field_ref or 'none'}",
        f"Parent Objective Node ID: {summary.parent_objective_node_id or 'none'}",
        f"Assigned Triads: {', '.join(summary.assigned_triad_refs) if summary.assigned_triad_refs else 'none'}",
        "",
        "Child Status Counts:",
        f"  Total: {summary.child_count}",
        f"  Complete: {summary.complete_child_count}",
        f"  Active: {summary.active_child_count}",
        f"  Blocked: {summary.blocked_child_count}",
        f"  Needs Detail: {summary.needs_detail_child_count}",
        f"  Review Needed: {summary.review_needed_child_count}",
        f"  Not Started: {summary.not_started_child_count}",
        "",
        f"Work Completed: {summary.work_completed}",
        f"Work Remaining: {summary.work_remaining}",
        f"Blocked Notes: {summary.blocked_notes or 'none'}",
        f"Parent Should Know: {summary.parent_should_know}",
        f"Warnings: {', '.join(summary.warning_flags) if summary.warning_flags else 'none'}",
    ]

    return "\n".join(lines)


def format_child_objective_status_report(
    report: ChildObjectiveStatusReport,
) -> str:
    lines = [
        "CHILD OBJECTIVE STATUS REPORT",
        "-----------------------------",
        f"Parent Objective Node ID: {report.parent_objective_node_id}",
        f"Child Objective Node ID: {report.child_objective_node_id}",
        f"Child Label: {report.child_label}",
        f"Child Status: {report.child_status_category}",
        f"Assigned Triads: {', '.join(report.assigned_triad_refs) if report.assigned_triad_refs else 'none'}",
        f"Direct Child Count: {report.child_count}",
        f"Summary For Parent: {report.summary_for_parent}",
        f"Warnings: {', '.join(report.warning_flags) if report.warning_flags else 'none'}",
    ]

    return "\n".join(lines)


def format_parent_objective_rollup(
    rollup: ParentObjectiveRollup,
) -> str:
    lines = [
        "PARENT OBJECTIVE ROLLUP",
        "-----------------------",
        f"Parent Objective Node ID: {rollup.parent_objective_node_id}",
        f"Parent Label: {rollup.parent_label}",
        f"Parent Status: {rollup.parent_status_category}",
        f"Total Child Objectives: {rollup.total_child_count}",
        "",
        "Status Counts:",
    ]

    for status in [
        HIERARCHY_STATUS_COMPLETE,
        HIERARCHY_STATUS_ACTIVE,
        HIERARCHY_STATUS_BLOCKED,
        HIERARCHY_STATUS_NEEDS_DETAIL,
        HIERARCHY_STATUS_REVIEW_NEEDED,
        HIERARCHY_STATUS_NOT_STARTED,
    ]:
        lines.append(f"  {status}: {rollup.status_counts.get(status, 0)}")

    lines.extend(
        [
            "",
            f"Rollup Summary: {rollup.rollup_summary}",
            f"Parent Should Know: {rollup.parent_should_know}",
            f"Warnings: {', '.join(rollup.warning_flags) if rollup.warning_flags else 'none'}",
            "",
            "Child Reports:",
        ]
    )

    if not rollup.child_reports:
        lines.append("  none")
    else:
        for child_report in rollup.child_reports:
            triads = (
                ", ".join(child_report.assigned_triad_refs)
                if child_report.assigned_triad_refs
                else "none"
            )
            lines.append(
                f"  - {child_report.child_label}: "
                f"status={child_report.child_status_category}, "
                f"triads={triads}, "
                f"summary={child_report.summary_for_parent}"
            )

    return "\n".join(lines)