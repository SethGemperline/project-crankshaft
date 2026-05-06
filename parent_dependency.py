from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_COMPLETE,
    CHILD_ASSIGNMENT_STATUS_PROPOSED,
    CHILD_ASSIGNMENT_STATUS_READY,
    ChildWorkAssignment,
    ParentOrchestrationUnit,
    get_child_assignment,
    require_child_assignment,
    transition_child_assignment_status,
)


# ============================================================
# PROJECT CRANKSHAFT V4.10.8
# DEPENDENCY-AWARE CHILD EXECUTION
# ============================================================
#
# Purpose:
# - Allow child assignments to declare dependency refs.
# - Determine which child assignments are eligible to run.
# - Prevent child RuntimeTask construction when dependencies are incomplete.
# - Move toward natural objective-tree branching rather than flat child lists.
#
# Boundary:
# - This does NOT run Microcycle.
# - This does NOT auto-execute child tasks.
# - This does NOT mutate ObjectiveTree.
# - This does NOT mutate RuntimeTopology.
# - This does NOT redraw the center map.
# - This does NOT create global memory.
#
# Design principle:
# Context and execution order should follow objective-tree relationships,
# not flood every node with everything.


PARENT_DEPENDENCY_VERSION = "v4_10_8_dependency_aware_child_execution"

DEPENDENCY_METADATA_KEY = "depends_on_assignment_refs"
DEPENDENCY_NOTES_METADATA_KEY = "dependency_notes"


@dataclass
class ChildDependencyState:
    assignment_ref: str
    label: str
    status: str

    dependency_refs: List[str] = field(default_factory=list)
    satisfied_dependency_refs: List[str] = field(default_factory=list)
    unsatisfied_dependency_refs: List[str] = field(default_factory=list)
    missing_dependency_refs: List[str] = field(default_factory=list)

    is_candidate_status: bool = False
    dependencies_satisfied: bool = False
    is_ready_to_run: bool = False

    warnings: List[str] = field(default_factory=list)

    dependency_version: str = PARENT_DEPENDENCY_VERSION
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ParentDependencyPlan:
    plan_id: str
    parent_unit_ref: str
    parent_label: str

    child_states: List[ChildDependencyState] = field(default_factory=list)
    ready_assignment_refs: List[str] = field(default_factory=list)
    blocked_assignment_refs: List[str] = field(default_factory=list)
    missing_dependency_assignment_refs: List[str] = field(default_factory=list)
    dependency_cycles: List[List[str]] = field(default_factory=list)

    next_assignment_ref: Optional[str] = None

    dependency_version: str = PARENT_DEPENDENCY_VERSION
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


def make_parent_dependency_plan_id() -> str:
    return f"parent_dependency_plan_{uuid.uuid4().hex[:8]}"


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _unique_strings(values: List[str]) -> List[str]:
    result: List[str] = []
    seen = set()

    for value in values:
        value = _clean_text(value)

        if not value or value in seen:
            continue

        seen.add(value)
        result.append(value)

    return result


def set_child_assignment_dependencies(
    *,
    parent_unit: ParentOrchestrationUnit,
    assignment_id: str,
    depends_on_assignment_refs: List[str],
    dependency_notes: str = "",
) -> ChildWorkAssignment:
    """
    Attach dependency refs to a child assignment.

    V4.10.8 rule:
    dependencies must be other children under the same parent unit.
    """

    assignment = require_child_assignment(parent_unit, assignment_id)
    dependency_refs = _unique_strings(depends_on_assignment_refs)

    if assignment.assignment_id in dependency_refs:
        raise ValueError("Child assignment cannot depend on itself.")

    for dependency_ref in dependency_refs:
        dependency = get_child_assignment(parent_unit, dependency_ref)

        if dependency is None:
            raise ValueError(
                f"Dependency ref is not a child of this parent: {dependency_ref}"
            )

        if dependency.parent_unit_ref != parent_unit.parent_unit_id:
            raise ValueError(
                f"Dependency ref does not belong to this parent: {dependency_ref}"
            )

    assignment.metadata[DEPENDENCY_METADATA_KEY] = dependency_refs
    assignment.metadata[DEPENDENCY_NOTES_METADATA_KEY] = _clean_text(dependency_notes)
    assignment.metadata["dependency_version"] = PARENT_DEPENDENCY_VERSION

    return assignment


def get_child_assignment_dependency_refs(
    assignment: ChildWorkAssignment,
) -> List[str]:
    return _unique_strings(
        list(assignment.metadata.get(DEPENDENCY_METADATA_KEY, []))
    )


def evaluate_child_assignment_dependencies(
    *,
    parent_unit: ParentOrchestrationUnit,
    assignment_id: str,
) -> ChildDependencyState:
    assignment = require_child_assignment(parent_unit, assignment_id)
    dependency_refs = get_child_assignment_dependency_refs(assignment)

    satisfied: List[str] = []
    unsatisfied: List[str] = []
    missing: List[str] = []
    warnings: List[str] = []

    for dependency_ref in dependency_refs:
        dependency = get_child_assignment(parent_unit, dependency_ref)

        if dependency is None:
            missing.append(dependency_ref)
            warnings.append("missing_dependency_ref")
            continue

        if dependency.parent_unit_ref != parent_unit.parent_unit_id:
            missing.append(dependency_ref)
            warnings.append("dependency_parent_ref_mismatch")
            continue

        if dependency.status == CHILD_ASSIGNMENT_STATUS_COMPLETE:
            satisfied.append(dependency_ref)
        else:
            unsatisfied.append(dependency_ref)

    is_candidate_status = assignment.status in {
        CHILD_ASSIGNMENT_STATUS_PROPOSED,
        CHILD_ASSIGNMENT_STATUS_READY,
    }

    dependencies_satisfied = not missing and not unsatisfied
    is_ready_to_run = is_candidate_status and dependencies_satisfied

    return ChildDependencyState(
        assignment_ref=assignment.assignment_id,
        label=assignment.label,
        status=assignment.status,
        dependency_refs=dependency_refs,
        satisfied_dependency_refs=satisfied,
        unsatisfied_dependency_refs=unsatisfied,
        missing_dependency_refs=missing,
        is_candidate_status=is_candidate_status,
        dependencies_satisfied=dependencies_satisfied,
        is_ready_to_run=is_ready_to_run,
        warnings=_unique_strings(warnings),
        metadata={
            "source": PARENT_DEPENDENCY_VERSION,
            "dependency_notes": assignment.metadata.get(
                DEPENDENCY_NOTES_METADATA_KEY,
                "",
            ),
        },
    )


def detect_parent_dependency_cycles(
    parent_unit: ParentOrchestrationUnit,
) -> List[List[str]]:
    """
    Detect simple dependency cycles within one parent unit.
    """

    graph = {
        assignment.assignment_id: get_child_assignment_dependency_refs(assignment)
        for assignment in parent_unit.child_assignments
    }

    cycles: List[List[str]] = []
    visiting: set[str] = set()
    visited: set[str] = set()
    path: List[str] = []

    def visit(node: str) -> None:
        if node in visiting:
            try:
                start_index = path.index(node)
                cycle = path[start_index:] + [node]
            except ValueError:
                cycle = [node, node]

            if cycle not in cycles:
                cycles.append(cycle)

            return

        if node in visited:
            return

        visiting.add(node)
        path.append(node)

        for dependency in graph.get(node, []):
            if dependency in graph:
                visit(dependency)

        visiting.remove(node)
        visited.add(node)

        if path and path[-1] == node:
            path.pop()

    for node in graph:
        visit(node)

    return cycles


def build_parent_dependency_plan(
    parent_unit: ParentOrchestrationUnit,
) -> ParentDependencyPlan:
    child_states = [
        evaluate_child_assignment_dependencies(
            parent_unit=parent_unit,
            assignment_id=assignment.assignment_id,
        )
        for assignment in parent_unit.child_assignments
    ]

    cycles = detect_parent_dependency_cycles(parent_unit)

    ready_refs: List[str] = []
    blocked_refs: List[str] = []
    missing_refs: List[str] = []

    cycle_member_refs = {
        assignment_ref
        for cycle in cycles
        for assignment_ref in cycle
    }

    for state in child_states:
        if state.assignment_ref in cycle_member_refs:
            state.warnings = _unique_strings(state.warnings + ["dependency_cycle"])
            state.is_ready_to_run = False

        if state.is_ready_to_run:
            ready_refs.append(state.assignment_ref)

        if state.unsatisfied_dependency_refs:
            blocked_refs.append(state.assignment_ref)

        if state.missing_dependency_refs:
            missing_refs.append(state.assignment_ref)

    next_assignment_ref = ready_refs[0] if ready_refs else None

    return ParentDependencyPlan(
        plan_id=make_parent_dependency_plan_id(),
        parent_unit_ref=parent_unit.parent_unit_id,
        parent_label=parent_unit.label,
        child_states=child_states,
        ready_assignment_refs=ready_refs,
        blocked_assignment_refs=blocked_refs,
        missing_dependency_assignment_refs=missing_refs,
        dependency_cycles=cycles,
        next_assignment_ref=next_assignment_ref,
        metadata={
            "source": PARENT_DEPENDENCY_VERSION,
            "ready_count": len(ready_refs),
            "blocked_count": len(blocked_refs),
            "cycle_count": len(cycles),
        },
    )


def ensure_child_assignment_dependencies_satisfied(
    *,
    parent_unit: ParentOrchestrationUnit,
    assignment_id: str,
) -> ChildDependencyState:
    """
    Raise if a child assignment is not dependency-eligible for RuntimeTask construction.
    """

    state = evaluate_child_assignment_dependencies(
        parent_unit=parent_unit,
        assignment_id=assignment_id,
    )

    cycles = detect_parent_dependency_cycles(parent_unit)
    cycle_member_refs = {
        assignment_ref
        for cycle in cycles
        for assignment_ref in cycle
    }

    if assignment_id in cycle_member_refs:
        raise ValueError(
            "Child assignment dependencies contain a cycle involving this assignment."
        )

    if state.missing_dependency_refs:
        raise ValueError(
            "Child assignment has missing dependency refs: "
            f"{state.missing_dependency_refs}"
        )

    if state.unsatisfied_dependency_refs:
        raise ValueError(
            "Child assignment dependencies are not complete: "
            f"{state.unsatisfied_dependency_refs}"
        )

    return state


def promote_dependency_ready_child_assignments(
    *,
    parent_unit: ParentOrchestrationUnit,
) -> List[ChildWorkAssignment]:
    """
    Promote proposed dependency-ready children to ready.

    This does not run anything.
    """

    plan = build_parent_dependency_plan(parent_unit)
    promoted: List[ChildWorkAssignment] = []

    for assignment_ref in plan.ready_assignment_refs:
        assignment = require_child_assignment(parent_unit, assignment_ref)

        if assignment.status == CHILD_ASSIGNMENT_STATUS_PROPOSED:
            transition_child_assignment_status(
                parent_unit,
                assignment.assignment_id,
                CHILD_ASSIGNMENT_STATUS_READY,
                reason="Dependencies satisfied; child assignment promoted to ready.",
            )
            promoted.append(assignment)

    return promoted


def select_next_dependency_ready_child_assignment(
    *,
    parent_unit: ParentOrchestrationUnit,
) -> Optional[ChildWorkAssignment]:
    plan = build_parent_dependency_plan(parent_unit)

    if not plan.next_assignment_ref:
        return None

    return get_child_assignment(parent_unit, plan.next_assignment_ref)


def format_parent_dependency_plan(
    plan: ParentDependencyPlan,
) -> str:
    lines = [
        "PARENT CHILD DEPENDENCY PLAN",
        "============================",
        f"Plan ID: {plan.plan_id}",
        f"Parent Unit Ref: {plan.parent_unit_ref}",
        f"Parent Label: {plan.parent_label}",
        f"Dependency Version: {plan.dependency_version}",
        f"Next Assignment Ref: {plan.next_assignment_ref or 'none'}",
        "",
        "SUMMARY",
        "-------",
        f"Ready Assignments: {', '.join(plan.ready_assignment_refs) if plan.ready_assignment_refs else 'none'}",
        f"Blocked Assignments: {', '.join(plan.blocked_assignment_refs) if plan.blocked_assignment_refs else 'none'}",
        f"Missing Dependency Assignments: {', '.join(plan.missing_dependency_assignment_refs) if plan.missing_dependency_assignment_refs else 'none'}",
        f"Dependency Cycles: {plan.dependency_cycles if plan.dependency_cycles else 'none'}",
        "",
        "CHILD STATES",
        "------------",
    ]

    if not plan.child_states:
        lines.append("none")
    else:
        for state in plan.child_states:
            lines.extend(
                [
                    f"- {state.assignment_ref} | {state.status} | {state.label}",
                    f"  dependencies={state.dependency_refs if state.dependency_refs else 'none'}",
                    f"  satisfied={state.satisfied_dependency_refs if state.satisfied_dependency_refs else 'none'}",
                    f"  unsatisfied={state.unsatisfied_dependency_refs if state.unsatisfied_dependency_refs else 'none'}",
                    f"  missing={state.missing_dependency_refs if state.missing_dependency_refs else 'none'}",
                    f"  ready_to_run={state.is_ready_to_run}",
                    f"  warnings={state.warnings if state.warnings else 'none'}",
                ]
            )

    return "\n".join(lines)