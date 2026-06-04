from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from typing import Any, Optional

from objective_agent import (
    OBJECTIVE_AGENT_STOP_REASON_BLOCKED,
    OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED,
    OBJECTIVE_AGENT_STOP_REASON_NOT_STARTED,
    OBJECTIVE_AGENT_STOP_REASON_READY,
    ObjectiveAgentCycleBudget,
)


# ============================================================
# PROJECT CRANKSHAFT V5.16.5
# OBJECTIVE AGENT CYCLE BUDGET CONTRACT
# ============================================================
#
# Purpose:
# - Make ObjectiveAgentCycleBudget enforceable and inspectable.
# - Track max_calls, max_steps, future max_tokens/max_seconds, calls_used,
#   steps_used, and stop_reason.
# - Preserve the current one-call activation path while preparing for later
#   bounded multi-call cycles.
#
# Boundary:
# - Budget contract/helpers only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf-task execution.
# - No parent-agent synthesis.
# - No autonomous tree traversal.
# - No Judgment routing/control.


OBJECTIVE_AGENT_CYCLE_BUDGET_VERSION = (
    "v5_16_5_agent_cycle_budget_contract"
)

OBJECTIVE_AGENT_BUDGET_STATUS_READY = "budget_ready"
OBJECTIVE_AGENT_BUDGET_STATUS_EXHAUSTED = "budget_exhausted"
OBJECTIVE_AGENT_BUDGET_STATUS_INVALID = "budget_invalid"

OBJECTIVE_AGENT_BUDGET_BLOCKED_MAX_CALLS = "max_calls_exhausted"
OBJECTIVE_AGENT_BUDGET_BLOCKED_MAX_STEPS = "max_steps_exhausted"


@dataclass(frozen=True)
class ObjectiveAgentCycleBudgetValidationResult:
    is_valid: bool
    budget_status: str
    can_continue: bool

    calls_remaining: int
    steps_remaining: int

    warning_flags: list[str]
    blocking_flags: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentCycleBudgetUseResult:
    version: str
    allowed: bool

    budget_before: ObjectiveAgentCycleBudget
    budget_after: ObjectiveAgentCycleBudget

    calls_requested: int
    steps_requested: int

    calls_remaining: int
    steps_remaining: int

    stop_reason: str
    message: str

    warning_flags: list[str]
    blocking_flags: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _safe_int(value: Any, *, fallback: int = 0) -> int:
    try:
        result = int(value)
    except (TypeError, ValueError):
        return fallback

    return result


def _nonnegative_int(value: Any, *, fallback: int = 0) -> int:
    result = _safe_int(value, fallback=fallback)

    if result < 0:
        return 0

    return result


def normalize_objective_agent_cycle_budget(
    budget: Optional[ObjectiveAgentCycleBudget],
    *,
    default_max_calls: int = 1,
    default_max_steps: int = 1,
) -> ObjectiveAgentCycleBudget:
    """
    Normalize a caller-provided budget into safe nonnegative integer fields.

    This does not spend the budget. It only prepares it for validation/use.
    """

    if budget is None:
        return ObjectiveAgentCycleBudget(
            max_calls=max(1, int(default_max_calls)),
            max_steps=max(1, int(default_max_steps)),
            max_tokens=0,
            max_seconds=0,
            calls_used=0,
            steps_used=0,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_NOT_STARTED,
        )

    max_calls = _nonnegative_int(budget.max_calls, fallback=default_max_calls)
    max_steps = _nonnegative_int(budget.max_steps, fallback=default_max_steps)
    max_tokens = _nonnegative_int(budget.max_tokens, fallback=0)
    max_seconds = _nonnegative_int(budget.max_seconds, fallback=0)
    calls_used = _nonnegative_int(budget.calls_used, fallback=0)
    steps_used = _nonnegative_int(budget.steps_used, fallback=0)

    stop_reason = str(
        budget.stop_reason or OBJECTIVE_AGENT_STOP_REASON_NOT_STARTED
    ).strip()

    if not stop_reason:
        stop_reason = OBJECTIVE_AGENT_STOP_REASON_NOT_STARTED

    return ObjectiveAgentCycleBudget(
        max_calls=max_calls,
        max_steps=max_steps,
        max_tokens=max_tokens,
        max_seconds=max_seconds,
        calls_used=calls_used,
        steps_used=steps_used,
        stop_reason=stop_reason,
    )


def objective_agent_cycle_budget_calls_remaining(
    budget: ObjectiveAgentCycleBudget,
) -> int:
    normalized = normalize_objective_agent_cycle_budget(budget)

    return max(0, normalized.max_calls - normalized.calls_used)


def objective_agent_cycle_budget_steps_remaining(
    budget: ObjectiveAgentCycleBudget,
) -> int:
    normalized = normalize_objective_agent_cycle_budget(budget)

    return max(0, normalized.max_steps - normalized.steps_used)


def validate_objective_agent_cycle_budget(
    budget: ObjectiveAgentCycleBudget,
) -> ObjectiveAgentCycleBudgetValidationResult:
    normalized = normalize_objective_agent_cycle_budget(budget)

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if normalized.max_calls <= 0:
        blocking_flags.append("max_calls_must_be_positive")

    if normalized.max_steps <= 0:
        blocking_flags.append("max_steps_must_be_positive")

    if normalized.calls_used > normalized.max_calls:
        blocking_flags.append("calls_used_exceeds_max_calls")

    if normalized.steps_used > normalized.max_steps:
        blocking_flags.append("steps_used_exceeds_max_steps")

    if normalized.max_tokens == 0:
        warning_flags.append("max_tokens_not_enforced_yet")

    if normalized.max_seconds == 0:
        warning_flags.append("max_seconds_not_enforced_yet")

    calls_remaining = objective_agent_cycle_budget_calls_remaining(normalized)
    steps_remaining = objective_agent_cycle_budget_steps_remaining(normalized)

    can_continue = (
        not blocking_flags
        and calls_remaining > 0
        and steps_remaining > 0
    )

    budget_status = (
        OBJECTIVE_AGENT_BUDGET_STATUS_INVALID
        if blocking_flags
        else (
            OBJECTIVE_AGENT_BUDGET_STATUS_READY
            if can_continue
            else OBJECTIVE_AGENT_BUDGET_STATUS_EXHAUSTED
        )
    )

    return ObjectiveAgentCycleBudgetValidationResult(
        is_valid=not blocking_flags,
        budget_status=budget_status,
        can_continue=can_continue,
        calls_remaining=calls_remaining,
        steps_remaining=steps_remaining,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def objective_agent_cycle_budget_can_continue(
    budget: ObjectiveAgentCycleBudget,
) -> bool:
    return validate_objective_agent_cycle_budget(budget).can_continue


def spend_objective_agent_cycle_budget(
    budget: ObjectiveAgentCycleBudget,
    *,
    calls: int = 1,
    steps: int = 1,
    success_stop_reason: str = OBJECTIVE_AGENT_STOP_REASON_READY,
) -> ObjectiveAgentCycleBudgetUseResult:
    """
    Spend one bounded action/provider step from the cycle budget.

    V5.16.5 uses this for the single provider-shaped call path. Later V5.16
    slices can call it repeatedly inside a bounded action loop.
    """

    normalized = normalize_objective_agent_cycle_budget(budget)
    validation_before = validate_objective_agent_cycle_budget(normalized)

    requested_calls = _nonnegative_int(calls, fallback=1)
    requested_steps = _nonnegative_int(steps, fallback=1)

    if requested_calls <= 0:
        requested_calls = 1

    if requested_steps <= 0:
        requested_steps = 1

    blocking_flags = list(validation_before.blocking_flags)
    warning_flags = list(validation_before.warning_flags)

    if not validation_before.can_continue:
        if validation_before.calls_remaining <= 0:
            blocking_flags.append(OBJECTIVE_AGENT_BUDGET_BLOCKED_MAX_CALLS)

        if validation_before.steps_remaining <= 0:
            blocking_flags.append(OBJECTIVE_AGENT_BUDGET_BLOCKED_MAX_STEPS)

        exhausted_budget = replace(
            normalized,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED,
        )

        return ObjectiveAgentCycleBudgetUseResult(
            version=OBJECTIVE_AGENT_CYCLE_BUDGET_VERSION,
            allowed=False,
            budget_before=normalized,
            budget_after=exhausted_budget,
            calls_requested=requested_calls,
            steps_requested=requested_steps,
            calls_remaining=validation_before.calls_remaining,
            steps_remaining=validation_before.steps_remaining,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED,
            message="ObjectiveAgent cycle budget is exhausted before action.",
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        )

    if requested_calls > validation_before.calls_remaining:
        blocking_flags.append(OBJECTIVE_AGENT_BUDGET_BLOCKED_MAX_CALLS)

    if requested_steps > validation_before.steps_remaining:
        blocking_flags.append(OBJECTIVE_AGENT_BUDGET_BLOCKED_MAX_STEPS)

    if blocking_flags:
        exhausted_budget = replace(
            normalized,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED,
        )

        return ObjectiveAgentCycleBudgetUseResult(
            version=OBJECTIVE_AGENT_CYCLE_BUDGET_VERSION,
            allowed=False,
            budget_before=normalized,
            budget_after=exhausted_budget,
            calls_requested=requested_calls,
            steps_requested=requested_steps,
            calls_remaining=validation_before.calls_remaining,
            steps_remaining=validation_before.steps_remaining,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED,
            message="ObjectiveAgent cycle budget cannot cover requested action.",
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        )

    spent_budget = replace(
        normalized,
        calls_used=normalized.calls_used + requested_calls,
        steps_used=normalized.steps_used + requested_steps,
        stop_reason=success_stop_reason or OBJECTIVE_AGENT_STOP_REASON_READY,
    )

    validation_after = validate_objective_agent_cycle_budget(spent_budget)

    return ObjectiveAgentCycleBudgetUseResult(
        version=OBJECTIVE_AGENT_CYCLE_BUDGET_VERSION,
        allowed=True,
        budget_before=normalized,
        budget_after=spent_budget,
        calls_requested=requested_calls,
        steps_requested=requested_steps,
        calls_remaining=validation_after.calls_remaining,
        steps_remaining=validation_after.steps_remaining,
        stop_reason=spent_budget.stop_reason,
        message="ObjectiveAgent cycle budget spent for one bounded action.",
        warning_flags=warning_flags,
        blocking_flags=[],
    )


def exhausted_objective_agent_cycle_budget_result(
    budget: ObjectiveAgentCycleBudget,
) -> ObjectiveAgentCycleBudgetUseResult:
    normalized = normalize_objective_agent_cycle_budget(budget)

    return ObjectiveAgentCycleBudgetUseResult(
        version=OBJECTIVE_AGENT_CYCLE_BUDGET_VERSION,
        allowed=False,
        budget_before=normalized,
        budget_after=replace(
            normalized,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED,
        ),
        calls_requested=0,
        steps_requested=0,
        calls_remaining=objective_agent_cycle_budget_calls_remaining(normalized),
        steps_remaining=objective_agent_cycle_budget_steps_remaining(normalized),
        stop_reason=OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED,
        message="ObjectiveAgent cycle budget is exhausted.",
        warning_flags=[],
        blocking_flags=[OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED],
    )


def format_objective_agent_cycle_budget(
    budget: ObjectiveAgentCycleBudget,
) -> str:
    normalized = normalize_objective_agent_cycle_budget(budget)
    validation = validate_objective_agent_cycle_budget(normalized)

    lines = [
        "OBJECTIVE AGENT CYCLE BUDGET",
        "============================",
        f"Version: {OBJECTIVE_AGENT_CYCLE_BUDGET_VERSION}",
        f"Max calls: {normalized.max_calls}",
        f"Calls used: {normalized.calls_used}",
        f"Calls remaining: {validation.calls_remaining}",
        f"Max steps: {normalized.max_steps}",
        f"Steps used: {normalized.steps_used}",
        f"Steps remaining: {validation.steps_remaining}",
        f"Max tokens: {normalized.max_tokens}",
        f"Max seconds: {normalized.max_seconds}",
        f"Stop reason: {normalized.stop_reason}",
        f"Can continue: {validation.can_continue}",
        f"Valid: {validation.is_valid}",
    ]

    if validation.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in validation.warning_flags)

    if validation.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in validation.blocking_flags)

    return "\n".join(lines).strip()