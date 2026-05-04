from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid


# ============================================================
# PROJECT CRANKSHAFT V4.9
# SCOPED RUNTIME TASK / CHECKPOINT LAYER
# ============================================================
#
# Purpose:
# - Represent one small operator-scoped runtime task.
# - Track the task through a simple lifecycle.
# - Capture execution attempts.
# - Require explicit operator checkpoint review before completion.
#
# Boundary:
# - This does NOT run multiple triads.
# - This does NOT spawn agents.
# - This does NOT route work.
# - This does NOT mutate Microcycle.
# - This does NOT replace Completion authority.
# - This does NOT give Judgment control authority.
# - This does NOT perform automatic task sizing or load balancing.
#
# V4.9 question:
#   Can Project Crankshaft represent and review a small scoped runtime task
#   before connecting it to live execution?


RUNTIME_TASK_VERSION = "v4_9_scoped_runtime_task"


# ============================================================
# TASK STATES
# ============================================================

RUNTIME_TASK_STATE_IDLE = "idle"
RUNTIME_TASK_STATE_ACTIVE = "active"
RUNTIME_TASK_STATE_REVIEW_PENDING = "review_pending"
RUNTIME_TASK_STATE_COMPLETE = "complete"
RUNTIME_TASK_STATE_BLOCKED = "blocked"

_ALLOWED_RUNTIME_TASK_STATES = {
    RUNTIME_TASK_STATE_IDLE,
    RUNTIME_TASK_STATE_ACTIVE,
    RUNTIME_TASK_STATE_REVIEW_PENDING,
    RUNTIME_TASK_STATE_COMPLETE,
    RUNTIME_TASK_STATE_BLOCKED,
}


_ALLOWED_TASK_TRANSITIONS = {
    RUNTIME_TASK_STATE_IDLE: {
        RUNTIME_TASK_STATE_ACTIVE,
        RUNTIME_TASK_STATE_BLOCKED,
    },
    RUNTIME_TASK_STATE_ACTIVE: {
        RUNTIME_TASK_STATE_REVIEW_PENDING,
        RUNTIME_TASK_STATE_BLOCKED,
    },
    RUNTIME_TASK_STATE_REVIEW_PENDING: {
        RUNTIME_TASK_STATE_ACTIVE,
        RUNTIME_TASK_STATE_COMPLETE,
        RUNTIME_TASK_STATE_BLOCKED,
    },
    RUNTIME_TASK_STATE_COMPLETE: set(),
    RUNTIME_TASK_STATE_BLOCKED: {
        RUNTIME_TASK_STATE_IDLE,
        RUNTIME_TASK_STATE_ACTIVE,
    },
}


# ============================================================
# ATTEMPT / REVIEW CONSTANTS
# ============================================================

RUNTIME_ATTEMPT_STATUS_CAPTURED = "captured"

OPERATOR_REVIEW_APPROVE = "approve"
OPERATOR_REVIEW_REVISE = "revise"
OPERATOR_REVIEW_BLOCK = "block"
OPERATOR_REVIEW_FOLLOW_UP = "follow_up"

_ALLOWED_OPERATOR_REVIEW_DECISIONS = {
    OPERATOR_REVIEW_APPROVE,
    OPERATOR_REVIEW_REVISE,
    OPERATOR_REVIEW_BLOCK,
    OPERATOR_REVIEW_FOLLOW_UP,
}


# ============================================================
# DATA MODELS
# ============================================================

@dataclass
class RuntimeExecutionAttempt:
    """
    One captured execution attempt for a scoped runtime task.

    V4.9.0 does not execute the task itself yet.
    It records output produced by a controlled path.
    The Microcycle bridge comes later.
    """

    attempt_id: str
    task_ref: str
    attempt_index: int

    runtime_target_ref: str
    objective_ref: str

    output_text: str
    output_summary: str = ""

    status: str = RUNTIME_ATTEMPT_STATUS_CAPTURED

    source_runtime_ref: Optional[str] = None
    cycle_id: Optional[str] = None
    report_refs: List[str] = field(default_factory=list)
    packet_refs: List[str] = field(default_factory=list)
    completion_decision_ref: Optional[str] = None
    judgment_observation_refs: List[str] = field(default_factory=list)

    operator_notes: str = ""

    started_at: Optional[str] = None
    completed_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class RuntimeCheckpoint:
    """
    Operator-visible checkpoint created after an execution attempt.

    The checkpoint is the review surface:
    output exists, but the task is not complete until the operator decides.
    """

    checkpoint_id: str
    task_ref: str
    attempt_ref: str

    checkpoint_state: str = RUNTIME_TASK_STATE_REVIEW_PENDING
    output_preview: str = ""

    prompt_to_operator: str = (
        "Review the captured runtime output and choose approve, revise, block, "
        "or follow-up."
    )

    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class OperatorReviewDecision:
    """
    Explicit human/operator decision at a runtime checkpoint.

    This is the V4.9 authority point.
    The task does not silently approve itself.
    """

    decision_id: str
    task_ref: str
    checkpoint_ref: str

    decision_type: str
    operator_note: str = ""

    state_before: str = RUNTIME_TASK_STATE_REVIEW_PENDING
    state_after: str = RUNTIME_TASK_STATE_REVIEW_PENDING

    follow_up_label: str = ""
    follow_up_instructions: str = ""

    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class RuntimeTaskStateChange:
    """
    Small audit record for task state movement.

    This is not a control layer.
    It exists so task lifecycle changes are inspectable.
    """

    from_state: str
    to_state: str
    reason: str = ""
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class RuntimeTask:
    """
    One manually scoped runtime task.

    A RuntimeTask says:
    - what small task is being worked
    - which runtime target it is assigned to
    - which objective it is serving
    - what state it is in
    - what output attempts and checkpoint decisions exist
    """

    task_id: str
    label: str

    runtime_target_ref: str
    objective_ref: str

    instructions: str
    scope_notes: str = ""

    state: str = RUNTIME_TASK_STATE_IDLE

    created_by: str = "operator"
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    attempts: List[RuntimeExecutionAttempt] = field(default_factory=list)
    checkpoints: List[RuntimeCheckpoint] = field(default_factory=list)
    review_decisions: List[OperatorReviewDecision] = field(default_factory=list)
    state_history: List[RuntimeTaskStateChange] = field(default_factory=list)

    latest_attempt_ref: Optional[str] = None
    latest_checkpoint_ref: Optional[str] = None

    accepted_output: str = ""
    blocked_reason: str = ""

    task_version: str = RUNTIME_TASK_VERSION
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class RuntimeTaskValidationCheck:
    check_name: str
    passed: bool
    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class RuntimeTaskValidationResult:
    is_valid: bool
    checks: List[RuntimeTaskValidationCheck] = field(default_factory=list)
    warning_flags: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


# ============================================================
# SMALL HELPERS
# ============================================================

def make_runtime_task_id() -> str:
    return f"runtime_task_{uuid.uuid4().hex[:8]}"


def make_runtime_attempt_id() -> str:
    return f"runtime_attempt_{uuid.uuid4().hex[:8]}"


def make_runtime_checkpoint_id() -> str:
    return f"runtime_checkpoint_{uuid.uuid4().hex[:8]}"


def make_operator_review_decision_id() -> str:
    return f"operator_review_{uuid.uuid4().hex[:8]}"


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _single_line(value: Any) -> str:
    return " ".join(_clean_text(value).split())


def _preview(value: Any, limit: int = 260) -> str:
    text = _single_line(value)

    if len(text) <= limit:
        return text

    return text[: max(0, limit - 3)].rstrip() + "..."


def _unique_strings(values: List[str]) -> List[str]:
    result: List[str] = []
    seen = set()

    for value in values:
        if value in seen:
            continue

        seen.add(value)
        result.append(value)

    return result


def _add_check(
    checks: List[RuntimeTaskValidationCheck],
    *,
    check_name: str,
    passed: bool,
    notes: str = "",
) -> None:
    checks.append(
        RuntimeTaskValidationCheck(
            check_name=check_name,
            passed=passed,
            notes=notes,
        )
    )


def _topology_has_ref(topology: Any, ref: str) -> bool:
    """
    Duck-typed RuntimeTopology lookup.

    Keeps runtime_task.py dependency-light:
    - works with RuntimeTopology.has_known_ref()
    - also works with topology-like fake objects in tests
    """

    ref = _clean_text(ref)

    if not ref:
        return False

    if topology is None:
        return False

    if hasattr(topology, "has_known_ref"):
        try:
            return bool(topology.has_known_ref(ref))
        except Exception:
            return False

    agent_nodes = getattr(topology, "agent_nodes_by_ref", {})
    triads = getattr(topology, "triads_by_ref", {})

    return ref in agent_nodes or ref in triads


def _get_attempt_by_ref(
    task: RuntimeTask,
    attempt_ref: str,
) -> Optional[RuntimeExecutionAttempt]:
    for attempt in task.attempts:
        if attempt.attempt_id == attempt_ref:
            return attempt

    return None


def _get_checkpoint_by_ref(
    task: RuntimeTask,
    checkpoint_ref: str,
) -> Optional[RuntimeCheckpoint]:
    for checkpoint in task.checkpoints:
        if checkpoint.checkpoint_id == checkpoint_ref:
            return checkpoint

    return None


def _ensure_allowed_state(state: str) -> str:
    cleaned = _clean_text(state)

    if cleaned not in _ALLOWED_RUNTIME_TASK_STATES:
        raise ValueError(
            f"Unsupported runtime task state: {cleaned}. "
            f"Allowed: {sorted(_ALLOWED_RUNTIME_TASK_STATES)}"
        )

    return cleaned


def _ensure_allowed_review_decision(decision_type: str) -> str:
    cleaned = _clean_text(decision_type)

    if cleaned not in _ALLOWED_OPERATOR_REVIEW_DECISIONS:
        raise ValueError(
            f"Unsupported operator review decision: {cleaned}. "
            f"Allowed: {sorted(_ALLOWED_OPERATOR_REVIEW_DECISIONS)}"
        )

    return cleaned


def _transition_task_state(
    task: RuntimeTask,
    new_state: str,
    *,
    reason: str = "",
) -> None:
    new_state = _ensure_allowed_state(new_state)

    old_state = task.state

    if new_state == old_state:
        return

    allowed_next_states = _ALLOWED_TASK_TRANSITIONS.get(old_state, set())

    if new_state not in allowed_next_states:
        raise ValueError(
            f"Invalid runtime task transition: {old_state} -> {new_state}"
        )

    task.state = new_state
    task.updated_at = datetime.utcnow().isoformat()
    task.state_history.append(
        RuntimeTaskStateChange(
            from_state=old_state,
            to_state=new_state,
            reason=reason,
        )
    )


# ============================================================
# TASK CREATION / LIFECYCLE
# ============================================================

def create_runtime_task(
    *,
    label: str,
    runtime_target_ref: str,
    objective_ref: str,
    instructions: str,
    scope_notes: str = "",
    created_by: str = "operator",
    metadata: Optional[Dict[str, Any]] = None,
) -> RuntimeTask:
    label = _clean_text(label)
    runtime_target_ref = _clean_text(runtime_target_ref)
    objective_ref = _clean_text(objective_ref)
    instructions = _clean_text(instructions)

    if not label:
        raise ValueError("RuntimeTask label cannot be empty.")

    if not runtime_target_ref:
        raise ValueError("RuntimeTask runtime_target_ref cannot be empty.")

    if not objective_ref:
        raise ValueError("RuntimeTask objective_ref cannot be empty.")

    if not instructions:
        raise ValueError("RuntimeTask instructions cannot be empty.")

    return RuntimeTask(
        task_id=make_runtime_task_id(),
        label=label,
        runtime_target_ref=runtime_target_ref,
        objective_ref=objective_ref,
        instructions=instructions,
        scope_notes=_clean_text(scope_notes),
        created_by=_clean_text(created_by) or "operator",
        metadata=metadata or {},
    )


def start_runtime_task(
    task: RuntimeTask,
    *,
    operator_note: str = "",
) -> RuntimeTask:
    _transition_task_state(
        task,
        RUNTIME_TASK_STATE_ACTIVE,
        reason=_clean_text(operator_note) or "Runtime task started by operator.",
    )

    return task


def reopen_blocked_runtime_task(
    task: RuntimeTask,
    *,
    operator_note: str = "",
    activate: bool = False,
) -> RuntimeTask:
    if task.state != RUNTIME_TASK_STATE_BLOCKED:
        raise ValueError("Only blocked runtime tasks can be reopened with this helper.")

    task.blocked_reason = ""

    next_state = RUNTIME_TASK_STATE_ACTIVE if activate else RUNTIME_TASK_STATE_IDLE

    _transition_task_state(
        task,
        next_state,
        reason=_clean_text(operator_note) or "Blocked runtime task reopened by operator.",
    )

    return task


def record_runtime_execution_attempt(
    task: RuntimeTask,
    *,
    output_text: str,
    output_summary: str = "",
    source_runtime_ref: Optional[str] = None,
    cycle_id: Optional[str] = None,
    report_refs: Optional[List[str]] = None,
    packet_refs: Optional[List[str]] = None,
    completion_decision_ref: Optional[str] = None,
    judgment_observation_refs: Optional[List[str]] = None,
    operator_notes: str = "",
    metadata: Optional[Dict[str, Any]] = None,
) -> RuntimeExecutionAttempt:
    """
    Record one controlled output attempt for a task.

    V4.9.0 rule:
    task must be active before output is captured.
    Capturing output moves the task to review_pending.
    """

    if task.state != RUNTIME_TASK_STATE_ACTIVE:
        raise ValueError(
            "Runtime execution attempt can only be recorded while task is active."
        )

    output_text = _clean_text(output_text)

    if not output_text:
        raise ValueError("Runtime execution attempt output_text cannot be empty.")

    attempt = RuntimeExecutionAttempt(
        attempt_id=make_runtime_attempt_id(),
        task_ref=task.task_id,
        attempt_index=len(task.attempts) + 1,
        runtime_target_ref=task.runtime_target_ref,
        objective_ref=task.objective_ref,
        output_text=output_text,
        output_summary=_clean_text(output_summary) or _preview(output_text),
        source_runtime_ref=_clean_text(source_runtime_ref) or None,
        cycle_id=_clean_text(cycle_id) or None,
        report_refs=report_refs or [],
        packet_refs=packet_refs or [],
        completion_decision_ref=_clean_text(completion_decision_ref) or None,
        judgment_observation_refs=judgment_observation_refs or [],
        operator_notes=_clean_text(operator_notes),
        metadata=metadata or {},
    )

    task.attempts.append(attempt)
    task.latest_attempt_ref = attempt.attempt_id

    _transition_task_state(
        task,
        RUNTIME_TASK_STATE_REVIEW_PENDING,
        reason="Runtime execution attempt captured; operator review required.",
    )

    return attempt


def create_runtime_checkpoint(
    task: RuntimeTask,
    *,
    attempt_ref: Optional[str] = None,
    prompt_to_operator: str = "",
    metadata: Optional[Dict[str, Any]] = None,
) -> RuntimeCheckpoint:
    if task.state != RUNTIME_TASK_STATE_REVIEW_PENDING:
        raise ValueError("Runtime checkpoint can only be created for review_pending tasks.")

    resolved_attempt_ref = _clean_text(attempt_ref) or _clean_text(task.latest_attempt_ref)

    if not resolved_attempt_ref:
        raise ValueError("Cannot create checkpoint without an execution attempt.")

    attempt = _get_attempt_by_ref(task, resolved_attempt_ref)

    if attempt is None:
        raise KeyError(f"No runtime execution attempt found: {resolved_attempt_ref}")

    checkpoint = RuntimeCheckpoint(
        checkpoint_id=make_runtime_checkpoint_id(),
        task_ref=task.task_id,
        attempt_ref=attempt.attempt_id,
        output_preview=_preview(attempt.output_text),
        prompt_to_operator=(
            _clean_text(prompt_to_operator)
            or RuntimeCheckpoint.prompt_to_operator
        ),
        metadata=metadata or {},
    )

    task.checkpoints.append(checkpoint)
    task.latest_checkpoint_ref = checkpoint.checkpoint_id
    task.updated_at = datetime.utcnow().isoformat()

    return checkpoint


def apply_operator_review_decision(
    task: RuntimeTask,
    *,
    decision_type: str,
    operator_note: str = "",
    checkpoint_ref: Optional[str] = None,
    follow_up_label: str = "",
    follow_up_instructions: str = "",
    metadata: Optional[Dict[str, Any]] = None,
) -> OperatorReviewDecision:
    """
    Apply the operator checkpoint decision.

    V4.9 state effects:
    - approve   -> complete
    - revise    -> active
    - block     -> blocked
    - follow_up -> complete, with follow-up request recorded manually
    """

    decision_type = _ensure_allowed_review_decision(decision_type)

    if task.state != RUNTIME_TASK_STATE_REVIEW_PENDING:
        raise ValueError(
            "Operator review decision can only be applied to review_pending tasks."
        )

    resolved_checkpoint_ref = (
        _clean_text(checkpoint_ref)
        or _clean_text(task.latest_checkpoint_ref)
    )

    if not resolved_checkpoint_ref:
        raise ValueError("Cannot apply review decision without a checkpoint.")

    checkpoint = _get_checkpoint_by_ref(task, resolved_checkpoint_ref)

    if checkpoint is None:
        raise KeyError(f"No runtime checkpoint found: {resolved_checkpoint_ref}")

    state_before = task.state

    if decision_type == OPERATOR_REVIEW_APPROVE:
        state_after = RUNTIME_TASK_STATE_COMPLETE
        accepted_output = _get_attempt_by_ref(task, checkpoint.attempt_ref)
        if accepted_output is not None:
            task.accepted_output = accepted_output.output_text

    elif decision_type == OPERATOR_REVIEW_REVISE:
        state_after = RUNTIME_TASK_STATE_ACTIVE

    elif decision_type == OPERATOR_REVIEW_BLOCK:
        state_after = RUNTIME_TASK_STATE_BLOCKED
        task.blocked_reason = _clean_text(operator_note) or "Blocked by operator review."

    elif decision_type == OPERATOR_REVIEW_FOLLOW_UP:
        state_after = RUNTIME_TASK_STATE_COMPLETE
        accepted_output = _get_attempt_by_ref(task, checkpoint.attempt_ref)
        if accepted_output is not None:
            task.accepted_output = accepted_output.output_text

    else:
        # Defensive fallback. _ensure_allowed_review_decision should make this unreachable.
        raise ValueError(f"Unhandled operator review decision: {decision_type}")

    decision = OperatorReviewDecision(
        decision_id=make_operator_review_decision_id(),
        task_ref=task.task_id,
        checkpoint_ref=checkpoint.checkpoint_id,
        decision_type=decision_type,
        operator_note=_clean_text(operator_note),
        state_before=state_before,
        state_after=state_after,
        follow_up_label=_clean_text(follow_up_label),
        follow_up_instructions=_clean_text(follow_up_instructions),
        metadata=metadata or {},
    )

    task.review_decisions.append(decision)

    _transition_task_state(
        task,
        state_after,
        reason=f"Operator review decision: {decision_type}",
    )

    return decision


# ============================================================
# VALIDATION
# ============================================================

def validate_runtime_task(
    task: RuntimeTask,
    *,
    runtime_topology: Any = None,
) -> RuntimeTaskValidationResult:
    checks: List[RuntimeTaskValidationCheck] = []
    warning_flags: List[str] = []

    _add_check(
        checks,
        check_name="task_has_id",
        passed=bool(_clean_text(task.task_id)),
        notes=f"task_id={task.task_id}",
    )

    _add_check(
        checks,
        check_name="task_has_label",
        passed=bool(_clean_text(task.label)),
        notes=f"label={task.label}",
    )

    _add_check(
        checks,
        check_name="task_has_runtime_target_ref",
        passed=bool(_clean_text(task.runtime_target_ref)),
        notes=f"runtime_target_ref={task.runtime_target_ref}",
    )

    _add_check(
        checks,
        check_name="task_has_objective_ref",
        passed=bool(_clean_text(task.objective_ref)),
        notes=f"objective_ref={task.objective_ref}",
    )

    _add_check(
        checks,
        check_name="task_has_instructions",
        passed=bool(_clean_text(task.instructions)),
        notes=f"instructions_preview={_preview(task.instructions, limit=80)}",
    )

    state_supported = task.state in _ALLOWED_RUNTIME_TASK_STATES
    _add_check(
        checks,
        check_name="task_state_supported",
        passed=state_supported,
        notes=f"state={task.state}",
    )
    if not state_supported:
        warning_flags.append("unsupported_task_state")

    if runtime_topology is not None:
        target_exists = _topology_has_ref(runtime_topology, task.runtime_target_ref)
        _add_check(
            checks,
            check_name="runtime_target_exists_in_topology",
            passed=target_exists,
            notes=f"runtime_target_ref={task.runtime_target_ref}",
        )
        if not target_exists:
            warning_flags.append("runtime_target_missing")
    else:
        _add_check(
            checks,
            check_name="runtime_target_topology_validation_skipped",
            passed=True,
            notes="No RuntimeTopology provided.",
        )

    attempt_ids = [attempt.attempt_id for attempt in task.attempts]
    duplicate_attempt_ids = sorted(
        {
            attempt_id
            for attempt_id in attempt_ids
            if attempt_ids.count(attempt_id) > 1
        }
    )

    _add_check(
        checks,
        check_name="attempt_ids_unique",
        passed=not duplicate_attempt_ids,
        notes=f"duplicates={duplicate_attempt_ids if duplicate_attempt_ids else 'none'}",
    )
    if duplicate_attempt_ids:
        warning_flags.append("duplicate_attempt_ids")

    expected_attempt_indexes = list(range(1, len(task.attempts) + 1))
    actual_attempt_indexes = [attempt.attempt_index for attempt in task.attempts]

    _add_check(
        checks,
        check_name="attempt_indexes_sequential",
        passed=actual_attempt_indexes == expected_attempt_indexes,
        notes=f"attempt_indexes={actual_attempt_indexes}",
    )
    if actual_attempt_indexes != expected_attempt_indexes:
        warning_flags.append("attempt_indexes_not_sequential")

    for attempt in task.attempts:
        _add_check(
            checks,
            check_name=f"attempt_belongs_to_task:{attempt.attempt_id}",
            passed=attempt.task_ref == task.task_id,
            notes=f"attempt.task_ref={attempt.task_ref}",
        )
        if attempt.task_ref != task.task_id:
            warning_flags.append("attempt_task_ref_mismatch")

        _add_check(
            checks,
            check_name=f"attempt_has_output:{attempt.attempt_id}",
            passed=bool(_clean_text(attempt.output_text)),
            notes=f"output_preview={_preview(attempt.output_text, limit=80)}",
        )
        if not _clean_text(attempt.output_text):
            warning_flags.append("attempt_missing_output")

    checkpoint_ids = [checkpoint.checkpoint_id for checkpoint in task.checkpoints]
    duplicate_checkpoint_ids = sorted(
        {
            checkpoint_id
            for checkpoint_id in checkpoint_ids
            if checkpoint_ids.count(checkpoint_id) > 1
        }
    )

    _add_check(
        checks,
        check_name="checkpoint_ids_unique",
        passed=not duplicate_checkpoint_ids,
        notes=f"duplicates={duplicate_checkpoint_ids if duplicate_checkpoint_ids else 'none'}",
    )
    if duplicate_checkpoint_ids:
        warning_flags.append("duplicate_checkpoint_ids")

    for checkpoint in task.checkpoints:
        checkpoint_attempt_exists = checkpoint.attempt_ref in attempt_ids

        _add_check(
            checks,
            check_name=f"checkpoint_attempt_exists:{checkpoint.checkpoint_id}",
            passed=checkpoint_attempt_exists,
            notes=f"attempt_ref={checkpoint.attempt_ref}",
        )
        if not checkpoint_attempt_exists:
            warning_flags.append("checkpoint_attempt_missing")

        _add_check(
            checks,
            check_name=f"checkpoint_belongs_to_task:{checkpoint.checkpoint_id}",
            passed=checkpoint.task_ref == task.task_id,
            notes=f"checkpoint.task_ref={checkpoint.task_ref}",
        )
        if checkpoint.task_ref != task.task_id:
            warning_flags.append("checkpoint_task_ref_mismatch")

    checkpoint_id_set = set(checkpoint_ids)

    for decision in task.review_decisions:
        decision_type_supported = (
            decision.decision_type in _ALLOWED_OPERATOR_REVIEW_DECISIONS
        )
        _add_check(
            checks,
            check_name=f"review_decision_type_supported:{decision.decision_id}",
            passed=decision_type_supported,
            notes=f"decision_type={decision.decision_type}",
        )
        if not decision_type_supported:
            warning_flags.append("unsupported_review_decision")

        decision_checkpoint_exists = decision.checkpoint_ref in checkpoint_id_set
        _add_check(
            checks,
            check_name=f"review_decision_checkpoint_exists:{decision.decision_id}",
            passed=decision_checkpoint_exists,
            notes=f"checkpoint_ref={decision.checkpoint_ref}",
        )
        if not decision_checkpoint_exists:
            warning_flags.append("review_checkpoint_missing")

        state_after_supported = decision.state_after in _ALLOWED_RUNTIME_TASK_STATES
        _add_check(
            checks,
            check_name=f"review_decision_state_after_supported:{decision.decision_id}",
            passed=state_after_supported,
            notes=f"state_after={decision.state_after}",
        )
        if not state_after_supported:
            warning_flags.append("review_state_after_unsupported")

    if task.latest_attempt_ref is not None:
        latest_attempt_exists = task.latest_attempt_ref in attempt_ids
        _add_check(
            checks,
            check_name="latest_attempt_ref_exists",
            passed=latest_attempt_exists,
            notes=f"latest_attempt_ref={task.latest_attempt_ref}",
        )
        if not latest_attempt_exists:
            warning_flags.append("latest_attempt_ref_missing")

    if task.latest_checkpoint_ref is not None:
        latest_checkpoint_exists = task.latest_checkpoint_ref in checkpoint_id_set
        _add_check(
            checks,
            check_name="latest_checkpoint_ref_exists",
            passed=latest_checkpoint_exists,
            notes=f"latest_checkpoint_ref={task.latest_checkpoint_ref}",
        )
        if not latest_checkpoint_exists:
            warning_flags.append("latest_checkpoint_ref_missing")

    if task.state == RUNTIME_TASK_STATE_REVIEW_PENDING:
        has_checkpoint = bool(task.checkpoints)
        _add_check(
            checks,
            check_name="review_pending_task_has_checkpoint",
            passed=has_checkpoint,
            notes=f"checkpoint_count={len(task.checkpoints)}",
        )
        if not has_checkpoint:
            warning_flags.append("review_pending_without_checkpoint")

    if task.state == RUNTIME_TASK_STATE_COMPLETE:
        has_accepted_output = bool(_clean_text(task.accepted_output))
        _add_check(
            checks,
            check_name="complete_task_has_accepted_output",
            passed=has_accepted_output,
            notes=f"accepted_output_preview={_preview(task.accepted_output, limit=80)}",
        )
        if not has_accepted_output:
            warning_flags.append("complete_task_missing_accepted_output")

    failed = [check for check in checks if not check.passed]

    return RuntimeTaskValidationResult(
        is_valid=not failed,
        checks=checks,
        warning_flags=_unique_strings(warning_flags),
    )


# ============================================================
# FORMATTERS
# ============================================================

def format_runtime_task_validation_result(
    result: RuntimeTaskValidationResult,
) -> str:
    failed_checks = [check for check in result.checks if not check.passed]

    lines = [
        "RUNTIME TASK VALIDATION",
        "=======================",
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


def format_runtime_task(task: RuntimeTask) -> str:
    lines = [
        "RUNTIME TASK",
        "============",
        f"Task ID: {task.task_id}",
        f"Label: {task.label}",
        f"State: {task.state}",
        f"Runtime Target Ref: {task.runtime_target_ref}",
        f"Objective Ref: {task.objective_ref}",
        f"Created By: {task.created_by}",
        f"Created At: {task.created_at}",
        f"Updated At: {task.updated_at}",
        "",
        "INSTRUCTIONS",
        "------------",
        task.instructions or "none",
        "",
        "SCOPE NOTES",
        "-----------",
        task.scope_notes or "none",
        "",
        "ATTEMPTS",
        "--------",
        f"Attempt Count: {len(task.attempts)}",
        f"Latest Attempt Ref: {task.latest_attempt_ref or 'none'}",
    ]

    if task.attempts:
        latest_attempt = task.attempts[-1]
        lines.extend(
            [
                "",
                "LATEST ATTEMPT",
                "--------------",
                f"Attempt ID: {latest_attempt.attempt_id}",
                f"Attempt Index: {latest_attempt.attempt_index}",
                f"Status: {latest_attempt.status}",
                f"Cycle ID: {latest_attempt.cycle_id or 'none'}",
                f"Report Refs: {', '.join(latest_attempt.report_refs) if latest_attempt.report_refs else 'none'}",
                f"Packet Refs: {', '.join(latest_attempt.packet_refs) if latest_attempt.packet_refs else 'none'}",
                "",
                "Output Summary:",
                latest_attempt.output_summary or "none",
                "",
                "Output Preview:",
                _preview(latest_attempt.output_text, limit=700) or "none",
            ]
        )

    lines.extend(
        [
            "",
            "CHECKPOINTS",
            "-----------",
            f"Checkpoint Count: {len(task.checkpoints)}",
            f"Latest Checkpoint Ref: {task.latest_checkpoint_ref or 'none'}",
        ]
    )

    if task.checkpoints:
        latest_checkpoint = task.checkpoints[-1]
        lines.extend(
            [
                "",
                "LATEST CHECKPOINT",
                "-----------------",
                f"Checkpoint ID: {latest_checkpoint.checkpoint_id}",
                f"Attempt Ref: {latest_checkpoint.attempt_ref}",
                f"Checkpoint State: {latest_checkpoint.checkpoint_state}",
                f"Prompt: {latest_checkpoint.prompt_to_operator}",
                "",
                "Output Preview:",
                latest_checkpoint.output_preview or "none",
            ]
        )

    lines.extend(
        [
            "",
            "OPERATOR REVIEW",
            "---------------",
            f"Review Decisions: {len(task.review_decisions)}",
        ]
    )

    if task.review_decisions:
        latest_decision = task.review_decisions[-1]
        lines.extend(
            [
                "",
                "LATEST DECISION",
                "---------------",
                f"Decision ID: {latest_decision.decision_id}",
                f"Decision Type: {latest_decision.decision_type}",
                f"State Before: {latest_decision.state_before}",
                f"State After: {latest_decision.state_after}",
                f"Operator Note: {latest_decision.operator_note or 'none'}",
                f"Follow-Up Label: {latest_decision.follow_up_label or 'none'}",
                f"Follow-Up Instructions: {latest_decision.follow_up_instructions or 'none'}",
            ]
        )

    lines.extend(
        [
            "",
            "ACCEPTED / BLOCKED",
            "------------------",
            f"Accepted Output Preview: {_preview(task.accepted_output, limit=500) if task.accepted_output else 'none'}",
            f"Blocked Reason: {task.blocked_reason or 'none'}",
            "",
            "STATE HISTORY",
            "-------------",
        ]
    )

    if not task.state_history:
        lines.append("none")
    else:
        for change in task.state_history:
            lines.append(
                f"- {change.from_state} -> {change.to_state}: "
                f"{change.reason or 'no reason'}"
            )

    return "\n".join(lines)