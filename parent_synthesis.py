from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_COMPLETE,
    ChildWorkAssignment,
    ParentOrchestrationUnit,
    get_latest_child_result_summary_for_assignment,
)

from runtime_task import (
    RuntimeTask,
    create_runtime_task,
    validate_runtime_task,
)

from parent_canon import (
    build_parent_canon_context_block,
)

# ============================================================
# PROJECT CRANKSHAFT V4.10.6
# PARENT SYNTHESIS RUNTIME TASK
# ============================================================
#
# Purpose:
# - Build one parent-level synthesis RuntimeTask from accepted child outputs.
# - Convert completed sibling work into a parent-facing synthesis instruction.
# - Keep raw artifact bodies out of the prompt for this first pass.
#
# Boundary:
# - This does NOT run Microcycle yet.
# - This does NOT approve or save output.
# - This does NOT mutate ObjectiveTree.
# - This does NOT mutate RuntimeTopology.
# - This does NOT redraw the center map.
# - This does NOT globally share child context.
#
# Design principle:
# The parent synthesis task is the first step toward making the parent a real
# runtime participant instead of only a tracker/rollup object.


PARENT_SYNTHESIS_VERSION = "v4_10_6_parent_synthesis_runtime_task"


@dataclass
class ParentSynthesisSourceItem:
    """
    One completed child output summary included in a parent synthesis bundle.

    This is deliberately compact. It references the artifact path but does not
    load the full artifact body.
    """

    source_item_id: str
    parent_unit_ref: str
    child_assignment_ref: str
    child_assignment_label: str
    child_objective_ref: str

    result_summary_ref: Optional[str] = None
    runtime_task_ref: Optional[str] = None
    artifact_path: str = ""

    summary_text: str = ""

    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ParentSynthesisBundle:
    """
    The bounded accepted-child-output bundle used to create a parent synthesis task.
    """

    bundle_id: str
    parent_unit_ref: str
    parent_label: str
    parent_objective_ref: str

    source_items: List[ParentSynthesisSourceItem] = field(default_factory=list)

    synthesis_goal: str = ""
    parent_notes: str = ""
    parent_canon_context: str = ""
    synthesis_version: str = PARENT_SYNTHESIS_VERSION
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ParentSynthesisRuntimeTaskBuildResult:
    """
    Diagnostic result for creating a parent synthesis RuntimeTask.
    """

    parent_unit_ref: str
    runtime_task_ref: str
    runtime_target_ref: str
    objective_ref: str

    bundle_ref: str
    source_child_count: int
    source_result_summary_refs: List[str] = field(default_factory=list)
    source_artifact_paths: List[str] = field(default_factory=list)

    task_validation_valid: bool = True
    task_validation_warnings: List[str] = field(default_factory=list)

    synthesis_version: str = PARENT_SYNTHESIS_VERSION
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


def make_parent_synthesis_source_item_id() -> str:
    return f"parent_synthesis_source_{uuid.uuid4().hex[:8]}"


def make_parent_synthesis_bundle_id() -> str:
    return f"parent_synthesis_bundle_{uuid.uuid4().hex[:8]}"


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _single_line(value: Any) -> str:
    return " ".join(_clean_text(value).split())


def _preview(value: Any, limit: int = 1100) -> str:
    text = _single_line(value)

    if len(text) <= limit:
        return text

    return text[: max(0, limit - 3)].rstrip() + "..."


def _source_item_from_completed_child(
    *,
    parent_unit: ParentOrchestrationUnit,
    assignment: ChildWorkAssignment,
    max_summary_chars: int,
) -> Optional[ParentSynthesisSourceItem]:
    summary = get_latest_child_result_summary_for_assignment(
        parent_unit,
        assignment.assignment_id,
    )

    if summary is None:
        return None

    return ParentSynthesisSourceItem(
        source_item_id=make_parent_synthesis_source_item_id(),
        parent_unit_ref=parent_unit.parent_unit_id,
        child_assignment_ref=assignment.assignment_id,
        child_assignment_label=assignment.label,
        child_objective_ref=assignment.objective_ref,
        result_summary_ref=summary.result_summary_id,
        runtime_task_ref=summary.runtime_task_ref or assignment.runtime_task_ref,
        artifact_path=summary.artifact_path or assignment.accepted_output_artifact_path,
        summary_text=_preview(summary.summary_text, limit=max_summary_chars),
        metadata={
            "source": PARENT_SYNTHESIS_VERSION,
            "raw_artifact_body_loaded": False,
        },
    )


def build_parent_synthesis_bundle(
    *,
    parent_unit: ParentOrchestrationUnit,
    synthesis_goal: str = "",
    max_items: int = 24,
    max_summary_chars: int = 1100,
) -> ParentSynthesisBundle:
    """
    Build the accepted-child-output bundle for parent synthesis.

    V4.10.6 rule:
    - only completed child assignments under this parent are included
    - raw artifact files are not loaded
    - output is parent-level synthesis material, not global memory
    """

    source_items: List[ParentSynthesisSourceItem] = []

    for assignment in parent_unit.child_assignments:
        if assignment.parent_unit_ref != parent_unit.parent_unit_id:
            continue

        if assignment.status != CHILD_ASSIGNMENT_STATUS_COMPLETE:
            continue

        item = _source_item_from_completed_child(
            parent_unit=parent_unit,
            assignment=assignment,
            max_summary_chars=max_summary_chars,
        )

        if item is not None:
            source_items.append(item)

    if max_items > 0:
        source_items = source_items[:max_items]

    synthesis_goal = _clean_text(synthesis_goal) or (
        "Synthesize the accepted child outputs into one coherent parent-level artifact."
    )

    return ParentSynthesisBundle(
        bundle_id=make_parent_synthesis_bundle_id(),
        parent_unit_ref=parent_unit.parent_unit_id,
        parent_label=parent_unit.label,
        parent_objective_ref=parent_unit.parent_objective_ref,
        source_items=source_items,
        synthesis_goal=synthesis_goal,
        parent_notes=_preview(parent_unit.notes, limit=max_summary_chars),
        parent_canon_context=build_parent_canon_context_block(parent_unit=parent_unit),
        metadata={
            "source": PARENT_SYNTHESIS_VERSION,
            "source_item_count": len(source_items),
            "raw_artifact_body_loaded": False,
            "scope_rule": "completed_children_under_this_parent_only",
        },
    )


def get_parent_synthesis_result_summary_refs(
    bundle: ParentSynthesisBundle,
) -> List[str]:
    refs: List[str] = []

    for item in bundle.source_items:
        if item.result_summary_ref:
            refs.append(item.result_summary_ref)

    return refs


def get_parent_synthesis_artifact_paths(
    bundle: ParentSynthesisBundle,
) -> List[str]:
    paths: List[str] = []

    for item in bundle.source_items:
        if item.artifact_path:
            paths.append(item.artifact_path)

    return paths


def format_parent_synthesis_bundle(
    bundle: ParentSynthesisBundle,
) -> str:
    lines = [
        "PARENT SYNTHESIS ACCEPTED CHILD OUTPUT BUNDLE",
        "=============================================",
        f"Bundle ID: {bundle.bundle_id}",
        f"Parent Unit Ref: {bundle.parent_unit_ref}",
        f"Parent Label: {bundle.parent_label}",
        f"Parent Objective Ref: {bundle.parent_objective_ref}",
        f"Synthesis Version: {bundle.synthesis_version}",
        "",
        "SYNTHESIS GOAL",
        "--------------",
        bundle.synthesis_goal or "none",
        "",
        "PARENT NOTES",
        "------------",
        bundle.parent_notes or "none",
        "",
        "PARENT CANON CONTEXT",
        "--------------------",
        bundle.parent_canon_context or "none",
        "",
        "BOUNDARY RULES",
        "--------------",
        "- Use accepted child summaries as source material.",
        "- Do not simply paste the child summaries together.",
        "- Normalize contradictions and duplicate terminology.",
        "- Do not load or dump full raw artifact bodies.",
        "- Produce one parent-level artifact that can be reviewed by the operator.",
        "",
        "ACCEPTED CHILD SOURCE ITEMS",
        "---------------------------",
    ]

    if not bundle.source_items:
        lines.append("No completed accepted child summaries are available for synthesis.")
    else:
        for index, item in enumerate(bundle.source_items, start=1):
            lines.extend(
                [
                    f"{index}. {item.child_assignment_label}",
                    f"   Child Assignment Ref: {item.child_assignment_ref}",
                    f"   Child Objective Ref: {item.child_objective_ref}",
                    f"   Result Summary Ref: {item.result_summary_ref or 'none'}",
                    f"   Runtime Task Ref: {item.runtime_task_ref or 'none'}",
                    f"   Artifact Path: {item.artifact_path or 'none'}",
                    f"   Summary: {item.summary_text or 'none'}",
                ]
            )

    return "\n".join(lines)


def build_parent_synthesis_runtime_task_instructions(
    bundle: ParentSynthesisBundle,
) -> str:
    return "\n".join(
        [
            "PARENT SYNTHESIS RUNTIME TASK",
            "=============================",
            "",
            "You are performing a parent-level synthesis pass.",
            "The accepted child outputs below are source material from child assignments.",
            "",
            "Your responsibilities:",
            "1. Read the accepted child summaries.",
            "2. Identify the strongest recurring elements.",
            "3. Detect contradictions, duplicate names, conflicting terminology, and gaps.",
            "4. Choose a coherent parent-level canon or normalized structure.",
            "5. Produce one integrated parent artifact.",
            "6. Include a short continuity / synthesis note explaining what was kept, merged, or changed.",
            "",
            "Do not simply concatenate child outputs.",
            "Do not invent a totally unrelated artifact if the child outputs already provide usable material.",
            "Do not expand into broad autonomous orchestration.",
            "",
            format_parent_synthesis_bundle(bundle),
        ]
    )

def is_parent_synthesis_runtime_task(task: RuntimeTask) -> bool:
    """
    Return True when a RuntimeTask is a parent synthesis task.

    V4.10.11 uses this as a small guard so parent synthesis UI actions
    do not accidentally operate on an unrelated child/scoped RuntimeTask.
    """

    if task is None:
        return False

    metadata = getattr(task, "metadata", {}) or {}

    return (
        _clean_text(getattr(task, "created_by", "")) == "parent_synthesis"
        or metadata.get("source") == PARENT_SYNTHESIS_VERSION
        or bool(metadata.get("parent_synthesis_bundle_ref"))
    )


def attach_parent_synthesis_artifact_to_parent(
    *,
    parent_unit: ParentOrchestrationUnit,
    runtime_task: RuntimeTask,
    artifact_path: str,
    artifact_id: str = "",
    metadata: Optional[Dict[str, Any]] = None,
) -> ParentOrchestrationUnit:
    """
    Attach a saved parent synthesis artifact reference back to the parent unit.

    This does not save the artifact itself.
    It records the result of an already-approved/saved parent synthesis RuntimeTask.

    Boundary:
    - Does not approve the RuntimeTask.
    - Does not run Microcycle.
    - Does not mutate ObjectiveTree.
    - Does not mutate RuntimeTopology.
    - Does not create child result summaries.
    """

    if parent_unit is None:
        raise ValueError("parent_unit is required.")

    if runtime_task is None:
        raise ValueError("runtime_task is required.")

    if not is_parent_synthesis_runtime_task(runtime_task):
        raise ValueError(
            "Cannot attach parent synthesis artifact from a non-parent-synthesis RuntimeTask."
        )

    task_parent_ref = _clean_text(
        (runtime_task.metadata or {}).get("parent_unit_ref", "")
    )

    if task_parent_ref and task_parent_ref != parent_unit.parent_unit_id:
        raise ValueError(
            "Parent synthesis RuntimeTask belongs to a different parent unit. "
            f"task_parent_ref={task_parent_ref}, parent_unit={parent_unit.parent_unit_id}"
        )

    if _clean_text(getattr(runtime_task, "state", "")) != "complete":
        raise ValueError(
            "Cannot attach parent synthesis artifact before the RuntimeTask is complete."
        )

    artifact_path = _clean_text(artifact_path)

    if not artifact_path:
        raise ValueError("artifact_path cannot be empty.")

    now = datetime.utcnow().isoformat()
    extra_metadata = metadata or {}

    parent_unit.metadata["latest_parent_synthesis_approved_task_ref"] = runtime_task.task_id
    parent_unit.metadata["latest_parent_synthesis_artifact_path"] = artifact_path
    parent_unit.metadata["latest_parent_synthesis_artifact_id"] = _clean_text(artifact_id)
    parent_unit.metadata["latest_parent_synthesis_artifact_attached_at"] = now
    parent_unit.metadata["latest_parent_synthesis_output_attached"] = True
    parent_unit.metadata["latest_parent_synthesis_runtime_target_ref"] = runtime_task.runtime_target_ref
    parent_unit.metadata["latest_parent_synthesis_objective_ref"] = runtime_task.objective_ref
    parent_unit.metadata["latest_parent_synthesis_attachment_source"] = (
        "v4_10_11_parent_synthesis_operator_flow"
    )

    if extra_metadata:
        parent_unit.metadata["latest_parent_synthesis_attachment_metadata"] = extra_metadata

    runtime_task.metadata["parent_synthesis_artifact_attached_to_parent"] = True
    runtime_task.metadata["parent_synthesis_artifact_parent_unit_ref"] = parent_unit.parent_unit_id
    runtime_task.metadata["parent_synthesis_artifact_path"] = artifact_path
    runtime_task.metadata["parent_synthesis_artifact_id"] = _clean_text(artifact_id)

    return parent_unit

def build_runtime_task_from_parent_synthesis(
    *,
    parent_unit: ParentOrchestrationUnit,
    runtime_target_ref: str,
    runtime_topology: Any = None,
    synthesis_goal: str = "",
    created_by: str = "parent_synthesis",
    metadata: Optional[Dict[str, Any]] = None,
) -> tuple[RuntimeTask, ParentSynthesisRuntimeTaskBuildResult]:
    """
    Create one RuntimeTask for parent-level synthesis.

    This creates the task only.
    It does not run the task, approve the task, or save output.
    """

    runtime_target_ref = _clean_text(runtime_target_ref)

    if not runtime_target_ref:
        raise ValueError("runtime_target_ref cannot be empty for parent synthesis.")

    bundle = build_parent_synthesis_bundle(
        parent_unit=parent_unit,
        synthesis_goal=synthesis_goal,
    )

    if not bundle.source_items:
        raise ValueError(
            "Cannot build parent synthesis RuntimeTask without completed child summaries."
        )

    instructions = build_parent_synthesis_runtime_task_instructions(bundle)

    result_summary_refs = get_parent_synthesis_result_summary_refs(bundle)
    artifact_paths = get_parent_synthesis_artifact_paths(bundle)

    task = create_runtime_task(
        label=f"Synthesize parent artifact: {parent_unit.label}",
        runtime_target_ref=runtime_target_ref,
        objective_ref=parent_unit.parent_objective_ref,
        instructions=instructions,
        scope_notes=(
            "Parent synthesis task generated from completed child summaries. "
            "Use child summaries as source material and produce one coherent parent-level artifact."
        ),
        created_by=created_by,
        metadata={
            "source": PARENT_SYNTHESIS_VERSION,
            "parent_unit_ref": parent_unit.parent_unit_id,
            "parent_synthesis_bundle_ref": bundle.bundle_id,
            "parent_synthesis_source_child_count": len(bundle.source_items),
            "parent_synthesis_result_summary_refs": result_summary_refs,
            "parent_synthesis_artifact_paths": artifact_paths,
            **(metadata or {}),
        },
    )

    task_validation_valid = True
    task_validation_warnings: List[str] = []

    if runtime_topology is not None:
        validation = validate_runtime_task(
            task,
            runtime_topology=runtime_topology,
        )
        task_validation_valid = validation.is_valid
        task_validation_warnings = validation.warning_flags

        if not validation.is_valid:
            raise ValueError(
                "Parent synthesis RuntimeTask failed validation: "
                f"{validation.warning_flags}"
            )

    parent_unit.metadata["latest_parent_synthesis_task_ref"] = task.task_id
    parent_unit.metadata["latest_parent_synthesis_bundle_ref"] = bundle.bundle_id
    parent_unit.metadata["latest_parent_synthesis_source_child_count"] = len(
        bundle.source_items
    )

    result = ParentSynthesisRuntimeTaskBuildResult(
        parent_unit_ref=parent_unit.parent_unit_id,
        runtime_task_ref=task.task_id,
        runtime_target_ref=task.runtime_target_ref,
        objective_ref=task.objective_ref,
        bundle_ref=bundle.bundle_id,
        source_child_count=len(bundle.source_items),
        source_result_summary_refs=result_summary_refs,
        source_artifact_paths=artifact_paths,
        task_validation_valid=task_validation_valid,
        task_validation_warnings=task_validation_warnings,
        metadata={
            "task_label": task.label,
            "instruction_preview": _preview(task.instructions, limit=700),
        },
    )

    return task, result


def format_parent_synthesis_runtime_task_build_result(
    result: ParentSynthesisRuntimeTaskBuildResult,
) -> str:
    lines = [
        "PARENT SYNTHESIS RUNTIME TASK BUILD RESULT",
        "==========================================",
        f"Parent Unit Ref: {result.parent_unit_ref}",
        f"Runtime Task Ref: {result.runtime_task_ref}",
        f"Runtime Target Ref: {result.runtime_target_ref}",
        f"Objective Ref: {result.objective_ref}",
        f"Bundle Ref: {result.bundle_ref}",
        f"Source Child Count: {result.source_child_count}",
        (
            "Source Result Summary Refs: "
            f"{', '.join(result.source_result_summary_refs) if result.source_result_summary_refs else 'none'}"
        ),
        (
            "Source Artifact Paths: "
            f"{', '.join(result.source_artifact_paths) if result.source_artifact_paths else 'none'}"
        ),
        f"Task Validation Valid: {result.task_validation_valid}",
        (
            "Task Validation Warnings: "
            f"{', '.join(result.task_validation_warnings) if result.task_validation_warnings else 'none'}"
        ),
        f"Synthesis Version: {result.synthesis_version}",
        f"Created At: {result.created_at}",
    ]

    return "\n".join(lines)


def validate_parent_synthesis_bundle(
    *,
    bundle: ParentSynthesisBundle,
    parent_unit: ParentOrchestrationUnit,
) -> List[str]:
    warnings: List[str] = []

    if bundle.parent_unit_ref != parent_unit.parent_unit_id:
        warnings.append("bundle_parent_ref_mismatch")

    allowed_assignment_refs = {
        assignment.assignment_id
        for assignment in parent_unit.child_assignments
    }

    for item in bundle.source_items:
        if item.parent_unit_ref != parent_unit.parent_unit_id:
            warnings.append("source_item_parent_ref_mismatch")

        if item.child_assignment_ref not in allowed_assignment_refs:
            warnings.append("source_item_child_assignment_not_in_parent")

        if item.metadata.get("raw_artifact_body_loaded"):
            warnings.append("source_item_loaded_raw_artifact_body")

    return sorted(set(warnings))