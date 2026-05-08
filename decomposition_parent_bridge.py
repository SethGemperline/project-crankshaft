from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import re

from objective_decomposer import (
    ObjectiveDecompositionProposal,
    ProposedChildObjective,
    validate_decomposition_proposal_model,
)

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_PROPOSED,
    CHILD_ASSIGNMENT_STATUS_READY,
    ChildWorkAssignment,
    ParentOrchestrationUnit,
    add_child_work_assignment,
    create_parent_orchestration_unit,
    transition_child_assignment_status,
    validate_parent_orchestration_unit,
)

from parent_dependency import (
    DEPENDENCY_METADATA_KEY,
    build_parent_dependency_plan,
    set_child_assignment_dependencies,
)


# ============================================================
# PROJECT CRANKSHAFT V4.11.5
# DECOMPOSITION PROPOSAL -> PARENT ASSIGNMENT BRIDGE
# ============================================================
#
# Purpose:
# - Convert an explicitly approved decomposition proposal into a live
#   ParentOrchestrationUnit with ChildWorkAssignments.
#
# Boundary:
# - Does NOT execute child assignments.
# - Does NOT create RuntimeTasks.
# - Does NOT mutate ObjectiveTree.
# - Does NOT mutate RuntimeTopology.
# - Does NOT redraw the center map.
# - Does NOT recursively decompose anything.
# - Does NOT auto-approve child work.
# - Does NOT bypass operator authority.


DECOMPOSITION_PARENT_BRIDGE_VERSION = (
    "v4_11_5_decomposition_proposal_parent_assignment_bridge"
)


@dataclass
class DecompositionParentApprovalResult:
    proposal_ref: str
    parent_unit_ref: str
    parent_label: str

    created_child_count: int
    ready_child_count: int
    dependency_record_count: int

    child_ref_map: Dict[str, str] = field(default_factory=dict)

    parent_validation_valid: bool = True
    parent_validation_warnings: List[str] = field(default_factory=list)

    dependency_ready_refs: List[str] = field(default_factory=list)
    dependency_blocked_refs: List[str] = field(default_factory=list)
    dependency_cycles: List[List[str]] = field(default_factory=list)

    bridge_version: str = DECOMPOSITION_PARENT_BRIDGE_VERSION
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    parent_unit: Optional[ParentOrchestrationUnit] = None

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        data = asdict(self)

        if self.parent_unit is not None:
            data["parent_unit"] = self.parent_unit.to_dict()

        return data


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _single_line(value: Any) -> str:
    return " ".join(_clean_text(value).split())


def _slug(value: Any, *, fallback: str) -> str:
    text = _single_line(value).lower()
    text = re.sub(r"[^a-z0-9]+", "_", text).strip("_")

    return text or fallback


def _append_note(existing: str, note: str) -> str:
    existing = _clean_text(existing)
    note = _clean_text(note)

    if not existing:
        return note

    if not note:
        return existing

    return existing + "\n" + note


def _proposal_parent_label(proposal: ObjectiveDecompositionProposal) -> str:
    label = _single_line(getattr(proposal, "source_objective_label", ""))

    if not label:
        label = "Approved Decomposition Proposal"

    if label.lower().endswith("parent unit"):
        return label

    return f"{label} Parent Unit"


def _proposal_parent_objective_ref(
    proposal: ObjectiveDecompositionProposal,
) -> str:
    proposal_id = _clean_text(getattr(proposal, "proposal_id", ""))

    if proposal_id:
        return f"objective_from_{proposal_id}"

    return "objective_from_decomposition_proposal"


def _child_objective_ref(child: ProposedChildObjective) -> str:
    child_id = _clean_text(getattr(child, "proposed_child_id", ""))

    if child_id:
        return f"objective_from_{child_id}"

    return f"objective_from_{_slug(getattr(child, 'label', ''), fallback='child')}"


def _child_instructions(child: ProposedChildObjective) -> str:
    return (
        _clean_text(getattr(child, "instructions", ""))
        or _clean_text(getattr(child, "description", ""))
        or f"Produce child artifact for: {_clean_text(getattr(child, 'label', 'child'))}."
    )


def _child_scope_notes(child: ProposedChildObjective) -> str:
    return (
        _clean_text(getattr(child, "scope_notes", ""))
        or (
            "Created from an operator-approved V4.11 decomposition proposal. "
            "Execute only through the current approved parent/child workflow."
        )
    )


def _child_runtime_target_ref(
    child: ProposedChildObjective,
    *,
    fallback_runtime_target_ref: str,
) -> str:
    return (
        _clean_text(getattr(child, "suggested_runtime_target_ref", ""))
        or _clean_text(fallback_runtime_target_ref)
        or "triad_001"
    )


def _child_metadata_from_proposal_child(
    *,
    child: ProposedChildObjective,
    proposal: ObjectiveDecompositionProposal,
) -> Dict[str, Any]:
    return {
        "source": DECOMPOSITION_PARENT_BRIDGE_VERSION,
        "proposal_id": proposal.proposal_id,
        "proposed_child_id": child.proposed_child_id,
        "proposal_version": getattr(proposal, "proposal_version", ""),
        "child_proposal_version": getattr(child, "proposal_version", ""),
        "suggested_artifact_target": getattr(child, "suggested_artifact_target", ""),
        "suggested_constraints": list(getattr(child, "suggested_constraints", []) or []),
        "rationale": getattr(child, "rationale", ""),
        "priority": getattr(child, "priority", 0),
        "priority_order": getattr(child, "priority_order", 0),
        "context_policy_notes": getattr(child, "context_policy_notes", ""),
        "label_at_assignment_creation": getattr(child, "label", ""),
        "description_at_assignment_creation": getattr(child, "description", ""),
        "instructions_at_assignment_creation": getattr(child, "instructions", ""),
        "scope_notes_at_assignment_creation": getattr(child, "scope_notes", ""),
    }


def _parent_metadata_from_proposal(
    proposal: ObjectiveDecompositionProposal,
    *,
    operator_note: str,
) -> Dict[str, Any]:
    dependency_plan = getattr(proposal, "dependency_plan", None)
    context_policy = getattr(proposal, "context_policy", None)
    revision_policy = getattr(proposal, "revision_policy", None)

    return {
        "source": DECOMPOSITION_PARENT_BRIDGE_VERSION,
        "proposal_id": proposal.proposal_id,
        "proposal_status_at_approval": proposal.proposal_status,
        "proposal_version": getattr(proposal, "proposal_version", ""),
        "source_objective_label": proposal.source_objective_label,
        "source_objective_description": proposal.source_objective_description,
        "source_artifact_target": proposal.source_artifact_target,
        "source_constraints": proposal.source_constraints,
        "operator_note": _clean_text(operator_note),
        "dependency_plan": (
            dependency_plan.to_dict()
            if dependency_plan is not None and hasattr(dependency_plan, "to_dict")
            else None
        ),
        "context_policy": (
            context_policy.to_dict()
            if context_policy is not None and hasattr(context_policy, "to_dict")
            else None
        ),
        "revision_policy": (
            revision_policy.to_dict()
            if revision_policy is not None and hasattr(revision_policy, "to_dict")
            else None
        ),
        "approved_at": datetime.utcnow().isoformat(),
    }


def _proposal_dependency_records(proposal: ObjectiveDecompositionProposal) -> list:
    dependency_plan = getattr(proposal, "dependency_plan", None)

    if dependency_plan is None:
        return []

    return list(getattr(dependency_plan, "records", []) or [])


def _record_dependencies_by_child_ref(
    proposal: ObjectiveDecompositionProposal,
) -> Dict[str, List[str]]:
    result: Dict[str, List[str]] = {}

    for record in _proposal_dependency_records(proposal):
        result[_clean_text(getattr(record, "dependent_child_ref", ""))] = [
            _clean_text(ref)
            for ref in list(getattr(record, "depends_on_child_refs", []) or [])
            if _clean_text(ref)
        ]

    return result


def approve_decomposition_proposal_into_parent_assignments(
    *,
    proposal: ObjectiveDecompositionProposal,
    runtime_target_ref: str = "triad_001",
    operator_note: str = "",
) -> DecompositionParentApprovalResult:
    """
    Convert an operator-approved decomposition proposal into a parent unit.

    The function name is intentionally explicit: this is the mutation point.

    A rejected proposal cannot be applied.
    A structurally invalid proposal cannot be applied.
    The created parent remains an in-memory ParentOrchestrationUnit.
    """

    if proposal is None:
        raise ValueError("proposal is required.")

    if getattr(proposal, "proposal_status", "") == "rejected":
        raise ValueError("Cannot approve a rejected decomposition proposal.")

    validation = validate_decomposition_proposal_model(proposal)

    if not validation.is_valid:
        raise ValueError(
            "Cannot approve structurally invalid decomposition proposal: "
            + ", ".join(validation.warning_flags)
        )

    parent = create_parent_orchestration_unit(
        label=_proposal_parent_label(proposal),
        parent_objective_ref=_proposal_parent_objective_ref(proposal),
        notes=(
            "Created from V4.11.5 operator-approved decomposition proposal.\n"
            f"Source objective: {proposal.source_objective_label}\n"
            f"Artifact target: {proposal.source_artifact_target or 'none'}"
        ),
        metadata=_parent_metadata_from_proposal(
            proposal,
            operator_note=operator_note,
        ),
    )

    child_ref_map: Dict[str, str] = {}

    for child in proposal.proposed_children:
        assignment = add_child_work_assignment(
            parent,
            label=child.label,
            objective_ref=_child_objective_ref(child),
            runtime_target_ref=_child_runtime_target_ref(
                child,
                fallback_runtime_target_ref=runtime_target_ref,
            ),
            instructions=_child_instructions(child),
            scope_notes=_child_scope_notes(child),
            status=CHILD_ASSIGNMENT_STATUS_PROPOSED,
            metadata=_child_metadata_from_proposal_child(
                child=child,
                proposal=proposal,
            ),
        )

        child_ref_map[child.proposed_child_id] = assignment.assignment_id

    dependency_refs_by_child_ref = _record_dependencies_by_child_ref(proposal)
    dependency_record_count = 0

    for proposed_child_ref, proposed_dependency_refs in dependency_refs_by_child_ref.items():
        assignment_id = child_ref_map.get(proposed_child_ref)

        if not assignment_id:
            continue

        assignment_dependency_refs = [
            child_ref_map[dependency_ref]
            for dependency_ref in proposed_dependency_refs
            if dependency_ref in child_ref_map
        ]

        if assignment_dependency_refs:
            set_child_assignment_dependencies(
                parent_unit=parent,
                assignment_id=assignment_id,
                depends_on_assignment_refs=assignment_dependency_refs,
                dependency_notes=(
                    "Transferred from V4.11.5 approved decomposition proposal."
                ),
            )
            dependency_record_count += 1

    # Initial runnable roots become READY so the existing V4.10 operator flow
    # can immediately use "Run Next Ready Child" after approval.
    ready_child_count = 0

    for child in proposal.proposed_children:
        assignment_id = child_ref_map.get(child.proposed_child_id)

        if not assignment_id:
            continue

        assignment = next(
            candidate
            for candidate in parent.child_assignments
            if candidate.assignment_id == assignment_id
        )

        dependencies = assignment.metadata.get(DEPENDENCY_METADATA_KEY, [])

        if not dependencies and assignment.status == CHILD_ASSIGNMENT_STATUS_PROPOSED:
            transition_child_assignment_status(
                parent,
                assignment.assignment_id,
                CHILD_ASSIGNMENT_STATUS_READY,
                reason=(
                    "Initial dependency-free child promoted to ready by "
                    "V4.11.5 proposal approval bridge."
                ),
            )
            ready_child_count += 1

    proposal.proposal_status = "approved_parent_assignments_created"
    proposal.notes = _append_note(
        proposal.notes,
        (
            "Approved into ParentOrchestrationUnit and ChildWorkAssignments "
            f"by {DECOMPOSITION_PARENT_BRIDGE_VERSION}."
        ),
    )

    parent_validation = validate_parent_orchestration_unit(parent)
    dependency_plan = build_parent_dependency_plan(parent)

    warnings = list(parent_validation.warning_flags)

    if dependency_plan.dependency_cycles:
        warnings.append("dependency_cycles_present")

    return DecompositionParentApprovalResult(
        proposal_ref=proposal.proposal_id,
        parent_unit_ref=parent.parent_unit_id,
        parent_label=parent.label,
        created_child_count=len(parent.child_assignments),
        ready_child_count=ready_child_count,
        dependency_record_count=dependency_record_count,
        child_ref_map=child_ref_map,
        parent_validation_valid=parent_validation.is_valid,
        parent_validation_warnings=warnings,
        dependency_ready_refs=list(dependency_plan.ready_assignment_refs),
        dependency_blocked_refs=list(dependency_plan.blocked_assignment_refs),
        dependency_cycles=list(dependency_plan.dependency_cycles),
        parent_unit=parent,
        metadata={
            "source": DECOMPOSITION_PARENT_BRIDGE_VERSION,
            "operator_note": _clean_text(operator_note),
            "proposal_status_after": proposal.proposal_status,
        },
    )


def format_decomposition_parent_approval_result(
    result: DecompositionParentApprovalResult,
) -> str:
    lines = [
        "DECOMPOSITION -> PARENT ASSIGNMENT APPROVAL RESULT",
        "==================================================",
        f"Proposal Ref: {result.proposal_ref}",
        f"Parent Unit Ref: {result.parent_unit_ref}",
        f"Parent Label: {result.parent_label}",
        f"Created Child Count: {result.created_child_count}",
        f"Ready Child Count: {result.ready_child_count}",
        f"Dependency Record Count: {result.dependency_record_count}",
        f"Parent Validation Valid: {result.parent_validation_valid}",
        f"Parent Validation Warnings: {result.parent_validation_warnings if result.parent_validation_warnings else 'none'}",
        f"Dependency Ready Refs: {result.dependency_ready_refs if result.dependency_ready_refs else 'none'}",
        f"Dependency Blocked Refs: {result.dependency_blocked_refs if result.dependency_blocked_refs else 'none'}",
        f"Dependency Cycles: {result.dependency_cycles if result.dependency_cycles else 'none'}",
        f"Bridge Version: {result.bridge_version}",
        f"Created At: {result.created_at}",
        "",
        "CHILD REF MAP",
        "-------------",
    ]

    if result.child_ref_map:
        for proposed_ref, assignment_ref in result.child_ref_map.items():
            lines.append(f"- {proposed_ref} -> {assignment_ref}")
    else:
        lines.append("none")

    return "\n".join(lines)