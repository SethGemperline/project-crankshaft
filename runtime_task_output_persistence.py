from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional
import re

from runtime_task import (
    RuntimeTask,
    RUNTIME_TASK_STATE_COMPLETE,
)


# ============================================================
# PROJECT CRANKSHAFT V4.9.1
# RUNTIME TASK OUTPUT PERSISTENCE
# ============================================================
#
# Purpose:
# - Save accepted scoped RuntimeTask outputs to simple human-readable files.
# - Give the operator an actual artifact file after approving a scoped task.
# - Keep persistence intentionally narrow and file-based.
#
# Boundary:
# - This does NOT save/load full projects.
# - This does NOT persist RuntimeTopology.
# - This does NOT persist ObjectiveTree.
# - This does NOT persist full Microcycle history.
# - This does NOT persist all diagnostics, reports, packets, or Judgment data.
# - This does NOT create a database.
# - This does NOT auto-save unapproved task attempts.
#
# V4.9.1 rule:
# - Only accepted/complete scoped task outputs are saved.


RUNTIME_TASK_OUTPUT_PERSISTENCE_VERSION = "v4_9_1_runtime_task_output_persistence"

DEFAULT_RUNTIME_TASK_OUTPUT_DIR = "runtime_task_outputs"


@dataclass
class RuntimeTaskOutputArtifact:
    """
    Lean saved-output record for one accepted RuntimeTask.

    This is the file-facing artifact shape.
    It intentionally stores the useful task output and a small amount of
    provenance, not the entire runtime/debug object graph.
    """

    artifact_id: str
    task_ref: str
    task_label: str

    runtime_target_ref: str
    objective_ref: str

    task_state: str
    instructions: str
    scope_notes: str

    accepted_output: str

    latest_attempt_ref: Optional[str] = None
    latest_checkpoint_ref: Optional[str] = None
    latest_review_decision_ref: Optional[str] = None
    latest_review_decision_type: Optional[str] = None
    latest_operator_note: str = ""

    saved_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    persistence_version: str = RUNTIME_TASK_OUTPUT_PERSISTENCE_VERSION

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class RuntimeTaskOutputSaveResult:
    """
    Result returned after saving one accepted RuntimeTask output.
    """

    saved: bool
    file_path: str
    artifact_id: str
    task_ref: str
    message: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class RuntimeTaskOutputPersistenceValidationCheck:
    check_name: str
    passed: bool
    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class RuntimeTaskOutputPersistenceValidationResult:
    is_valid: bool
    checks: list[RuntimeTaskOutputPersistenceValidationCheck] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


# ============================================================
# SMALL HELPERS
# ============================================================

def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _single_line(value: Any) -> str:
    return " ".join(_clean_text(value).split())


def _preview(value: Any, limit: int = 240) -> str:
    text = _single_line(value)

    if len(text) <= limit:
        return text

    return text[: max(0, limit - 3)].rstrip() + "..."


def _slugify(value: Any, *, fallback: str = "runtime_task_output") -> str:
    text = _clean_text(value).lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    text = re.sub(r"_+", "_", text).strip("_")

    return text or fallback


def _markdown_escape_heading(value: Any) -> str:
    text = _clean_text(value)

    if not text:
        return "none"

    return text.replace("\n", " ").strip()


def _get_latest_review_decision(task: RuntimeTask):
    if not task.review_decisions:
        return None

    return task.review_decisions[-1]


def _add_check(
    checks: list[RuntimeTaskOutputPersistenceValidationCheck],
    *,
    check_name: str,
    passed: bool,
    notes: str = "",
) -> None:
    checks.append(
        RuntimeTaskOutputPersistenceValidationCheck(
            check_name=check_name,
            passed=passed,
            notes=notes,
        )
    )


# ============================================================
# ARTIFACT BUILDING
# ============================================================

def build_runtime_task_output_artifact(
    task: RuntimeTask,
    *,
    metadata: Optional[Dict[str, Any]] = None,
) -> RuntimeTaskOutputArtifact:
    """
    Build the lean saved-output artifact for one accepted RuntimeTask.

    The task must already be complete and must have accepted_output.
    """

    if task.state != RUNTIME_TASK_STATE_COMPLETE:
        raise ValueError(
            "Only complete RuntimeTask outputs can be persisted. "
            f"Current task state: {task.state}"
        )

    if not _clean_text(task.accepted_output):
        raise ValueError("Cannot persist RuntimeTask without accepted_output.")

    latest_decision = _get_latest_review_decision(task)

    latest_review_decision_ref = None
    latest_review_decision_type = None
    latest_operator_note = ""

    if latest_decision is not None:
        latest_review_decision_ref = latest_decision.decision_id
        latest_review_decision_type = latest_decision.decision_type
        latest_operator_note = latest_decision.operator_note

    return RuntimeTaskOutputArtifact(
        artifact_id=f"task_output_{task.task_id}",
        task_ref=task.task_id,
        task_label=task.label,
        runtime_target_ref=task.runtime_target_ref,
        objective_ref=task.objective_ref,
        task_state=task.state,
        instructions=task.instructions,
        scope_notes=task.scope_notes,
        accepted_output=task.accepted_output,
        latest_attempt_ref=task.latest_attempt_ref,
        latest_checkpoint_ref=task.latest_checkpoint_ref,
        latest_review_decision_ref=latest_review_decision_ref,
        latest_review_decision_type=latest_review_decision_type,
        latest_operator_note=latest_operator_note,
        metadata=metadata or {},
    )


def validate_runtime_task_output_artifact(
    artifact: RuntimeTaskOutputArtifact,
) -> RuntimeTaskOutputPersistenceValidationResult:
    checks: list[RuntimeTaskOutputPersistenceValidationCheck] = []
    warning_flags: list[str] = []

    _add_check(
        checks,
        check_name="artifact_has_id",
        passed=bool(_clean_text(artifact.artifact_id)),
        notes=f"artifact_id={artifact.artifact_id}",
    )

    _add_check(
        checks,
        check_name="artifact_has_task_ref",
        passed=bool(_clean_text(artifact.task_ref)),
        notes=f"task_ref={artifact.task_ref}",
    )

    _add_check(
        checks,
        check_name="artifact_has_label",
        passed=bool(_clean_text(artifact.task_label)),
        notes=f"task_label={artifact.task_label}",
    )

    _add_check(
        checks,
        check_name="artifact_is_complete_task_output",
        passed=artifact.task_state == RUNTIME_TASK_STATE_COMPLETE,
        notes=f"task_state={artifact.task_state}",
    )

    if artifact.task_state != RUNTIME_TASK_STATE_COMPLETE:
        warning_flags.append("artifact_task_not_complete")

    _add_check(
        checks,
        check_name="artifact_has_accepted_output",
        passed=bool(_clean_text(artifact.accepted_output)),
        notes=f"accepted_output_preview={_preview(artifact.accepted_output)}",
    )

    if not _clean_text(artifact.accepted_output):
        warning_flags.append("artifact_missing_accepted_output")

    _add_check(
        checks,
        check_name="artifact_has_runtime_target_ref",
        passed=bool(_clean_text(artifact.runtime_target_ref)),
        notes=f"runtime_target_ref={artifact.runtime_target_ref}",
    )

    _add_check(
        checks,
        check_name="artifact_has_objective_ref",
        passed=bool(_clean_text(artifact.objective_ref)),
        notes=f"objective_ref={artifact.objective_ref}",
    )

    failed_checks = [check for check in checks if not check.passed]

    return RuntimeTaskOutputPersistenceValidationResult(
        is_valid=not failed_checks,
        checks=checks,
        warning_flags=warning_flags,
    )


# ============================================================
# FILE FORMATTING
# ============================================================

def make_runtime_task_output_filename(
    artifact: RuntimeTaskOutputArtifact,
) -> str:
    label_slug = _slugify(artifact.task_label)
    task_slug = _slugify(artifact.task_ref)

    return f"{label_slug}__{task_slug}.md"


def format_runtime_task_output_artifact_markdown(
    artifact: RuntimeTaskOutputArtifact,
) -> str:
    """
    Human-readable accepted task output file.

    Keep this clean enough to open directly in VS Code.
    """

    lines = [
        f"# {_markdown_escape_heading(artifact.task_label)}",
        "",
        "<!-- Project Crankshaft Runtime Task Output Artifact -->",
        "",
        "## Summary",
        "",
        f"- **Artifact ID:** `{artifact.artifact_id}`",
        f"- **Task ID:** `{artifact.task_ref}`",
        f"- **Task State:** `{artifact.task_state}`",
        f"- **Runtime Target:** `{artifact.runtime_target_ref}`",
        f"- **Objective Ref:** `{artifact.objective_ref}`",
        f"- **Saved At:** `{artifact.saved_at}`",
        f"- **Persistence Version:** `{artifact.persistence_version}`",
        "",
        "## Task Instructions",
        "",
        artifact.instructions or "none",
        "",
        "## Scope Notes",
        "",
        artifact.scope_notes or "none",
        "",
        "## Accepted Output",
        "",
        artifact.accepted_output or "none",
        "",
        "## Review",
        "",
        f"- **Latest Attempt Ref:** `{artifact.latest_attempt_ref or 'none'}`",
        f"- **Latest Checkpoint Ref:** `{artifact.latest_checkpoint_ref or 'none'}`",
        f"- **Latest Review Decision Ref:** `{artifact.latest_review_decision_ref or 'none'}`",
        f"- **Latest Review Decision Type:** `{artifact.latest_review_decision_type or 'none'}`",
        "",
        "### Operator Note",
        "",
        artifact.latest_operator_note or "none",
        "",
        "## Boundary Notes",
        "",
        "- This file saves the accepted scoped task output only.",
        "- This file does not save the full project.",
        "- This file does not save RuntimeTopology.",
        "- This file does not save ObjectiveTree.",
        "- This file does not save full Microcycle history.",
        "- This file does not save all Judgment or Completion diagnostics.",
        "",
    ]

    return "\n".join(lines)


# ============================================================
# FILE WRITING
# ============================================================

def save_runtime_task_output_artifact(
    artifact: RuntimeTaskOutputArtifact,
    *,
    output_dir: str | Path = DEFAULT_RUNTIME_TASK_OUTPUT_DIR,
    overwrite: bool = True,
) -> RuntimeTaskOutputSaveResult:
    validation = validate_runtime_task_output_artifact(artifact)

    if not validation.is_valid:
        raise ValueError(
            "Cannot save invalid RuntimeTaskOutputArtifact: "
            f"{validation.warning_flags}"
        )

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    file_path = output_path / make_runtime_task_output_filename(artifact)

    if file_path.exists() and not overwrite:
        raise FileExistsError(f"Runtime task output file already exists: {file_path}")

    file_path.write_text(
        format_runtime_task_output_artifact_markdown(artifact),
        encoding="utf-8",
    )

    return RuntimeTaskOutputSaveResult(
        saved=True,
        file_path=str(file_path),
        artifact_id=artifact.artifact_id,
        task_ref=artifact.task_ref,
        message="Runtime task output artifact saved.",
    )


def save_accepted_runtime_task_output(
    task: RuntimeTask,
    *,
    output_dir: str | Path = DEFAULT_RUNTIME_TASK_OUTPUT_DIR,
    overwrite: bool = True,
    metadata: Optional[Dict[str, Any]] = None,
) -> RuntimeTaskOutputSaveResult:
    """
    Convenience wrapper:
    RuntimeTask -> lean artifact -> markdown file.
    """

    artifact = build_runtime_task_output_artifact(
        task,
        metadata=metadata,
    )

    return save_runtime_task_output_artifact(
        artifact,
        output_dir=output_dir,
        overwrite=overwrite,
    )


# ============================================================
# FORMATTERS
# ============================================================

def format_runtime_task_output_save_result(
    result: RuntimeTaskOutputSaveResult,
) -> str:
    return "\n".join(
        [
            "RUNTIME TASK OUTPUT SAVE RESULT",
            "===============================",
            f"Saved: {result.saved}",
            f"File Path: {result.file_path}",
            f"Artifact ID: {result.artifact_id}",
            f"Task Ref: {result.task_ref}",
            f"Message: {result.message}",
        ]
    )


def format_runtime_task_output_validation_result(
    result: RuntimeTaskOutputPersistenceValidationResult,
) -> str:
    failed_checks = [check for check in result.checks if not check.passed]

    lines = [
        "RUNTIME TASK OUTPUT PERSISTENCE VALIDATION",
        "==========================================",
        f"Valid: {result.is_valid}",
        f"Warnings: {', '.join(result.warning_flags) if result.warning_flags else 'none'}",
        f"Checks Passed: {len(result.checks) - len(failed_checks)}",
        f"Checks Failed: {len(failed_checks)}",
    ]

    if failed_checks:
        lines.extend(
            [
                "",
                "FAILED CHECKS",
                "-------------",
            ]
        )

        for check in failed_checks:
            lines.append(f"- {check.check_name}")
            if check.notes:
                lines.append(f"  notes={check.notes}")

    return "\n".join(lines)