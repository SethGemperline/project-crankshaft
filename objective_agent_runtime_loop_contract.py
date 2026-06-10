from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional


# ============================================================
# PROJECT CRANKSHAFT V5.26.1
# RUNTIME LOOP CONTRACT / BUDGET / STOP REASONS
# ============================================================
#
# What this module does:
# - Defines the deterministic bounded runtime loop contract.
# - Defines explicit loop budgets.
# - Defines stop reasons.
# - Defines per-step loop records.
# - Defines final loop summary/result shape.
#
# Boundary:
# - Contract/model only.
# - Does not scan runtime state.
# - Does not plan a step.
# - Does not execute a step.
# - Does not trace a step.
# - Does not run a loop.
# - Does not call the V5.25 one-step driver.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_RUNTIME_LOOP_CONTRACT_VERSION = (
    "v5_26_1_runtime_loop_contract"
)

OBJECTIVE_AGENT_RUNTIME_LOOP_KIND = "objective_agent_runtime_loop"

OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_CONFIGURED = "runtime_loop_configured"
OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_READY = "runtime_loop_ready"
OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_BLOCKED = "runtime_loop_blocked"
OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_COMPLETED = "runtime_loop_completed"
OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_STOPPED = "runtime_loop_stopped"


# Stop reasons. V5.26+ should use these instead of ad hoc strings.
OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_NOT_STARTED = "not_started"
OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED = "max_steps_reached"
OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_NO_ELIGIBLE_STEP = "no_eligible_step"
OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PAUSE_REPORT = "pause_report"
OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED = "blocked"
OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR = "error"
OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MISSING_HANDLER = "missing_handler"
OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MISSING_OWNER = "missing_owner"
OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_HUMAN_INPUT_NEEDED = "human_input_needed"
OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_READY_FOR_REVIEW = "ready_for_review"
OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN = (
    "completed_target_chain"
)
OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED = "provider_disabled"
OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_JUDGMENT_REQUIRED = "judgment_required"


OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASONS = [
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_NOT_STARTED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_NO_ELIGIBLE_STEP,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MISSING_HANDLER,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MISSING_OWNER,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_HUMAN_INPUT_NEEDED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_READY_FOR_REVIEW,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_JUDGMENT_REQUIRED,
]


@dataclass(frozen=True)
class ObjectiveAgentRuntimeLoopBudget:
    max_steps: int = 1
    max_failures: int = 1
    max_pause_reports: int = 1

    allow_pause_report_as_successful_stop: bool = True
    allow_missing_owner_stop: bool = True
    allow_human_input_stop: bool = True
    allow_ready_for_review_stop: bool = True

    require_trace_for_each_step: bool = True
    require_pause_after_each_step: bool = False
    require_explicit_handlers: bool = True

    provider_calls_allowed: bool = False
    judgment_control_allowed: bool = False
    organic_growth_allowed: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentRuntimeLoopConfig:
    version: str
    loop_id: str
    loop_kind: str
    status: str

    budget: ObjectiveAgentRuntimeLoopBudget = field(
        default_factory=ObjectiveAgentRuntimeLoopBudget
    )

    target_summary: str = ""
    operator_goal: str = ""

    created_at: str = ""

    # V5.26.1 configured capability.
    may_run_multiple_steps: bool = True
    uses_v5_25_one_step_driver: bool = True
    deterministic_control_only: bool = True

    # Protected boundaries.
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_allowed: bool = False
    calls_live_provider: bool = False
    judgment_control_enabled: bool = False
    organic_growth_enabled: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["budget"] = self.budget.to_dict()
        return payload


@dataclass(frozen=True)
class ObjectiveAgentRuntimeLoopStepRecord:
    step_index: int
    run_id: str

    selected_step_id: str = ""
    selected_step_type: str = ""
    status: str = ""

    executed: bool = False
    traced: bool = False
    pause_after_step: bool = True
    pause_only: bool = False

    result_ref: str = ""
    result_summary: str = ""
    stop_reason: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentRuntimeLoopResult:
    version: str
    completed: bool

    loop_id: str
    loop_kind: str
    status: str

    stop_reason: str

    configured_max_steps: int = 0
    attempted_step_count: int = 0
    completed_step_count: int = 0
    failed_step_count: int = 0
    pause_step_count: int = 0

    last_selected_step_type: str = ""
    last_result_ref: str = ""
    last_result_summary: str = ""

    step_records: list[ObjectiveAgentRuntimeLoopStepRecord] = field(
        default_factory=list
    )

    # V5.26 loop behavior.
    used_v5_25_one_step_driver: bool = False
    deterministic_control_only: bool = True
    ran_bounded_loop: bool = False

    # Protected boundaries.
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    judgment_control_enabled: bool = False
    organic_growth_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        payload["step_records"] = [
            record.to_dict()
            for record in self.step_records
        ]

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def make_runtime_loop_budget(
    *,
    max_steps: int = 1,
    max_failures: int = 1,
    max_pause_reports: int = 1,
    allow_pause_report_as_successful_stop: bool = True,
    allow_missing_owner_stop: bool = True,
    allow_human_input_stop: bool = True,
    allow_ready_for_review_stop: bool = True,
    require_trace_for_each_step: bool = True,
    require_pause_after_each_step: bool = False,
    require_explicit_handlers: bool = True,
    provider_calls_allowed: bool = False,
    judgment_control_allowed: bool = False,
    organic_growth_allowed: bool = False,
) -> ObjectiveAgentRuntimeLoopBudget:
    return ObjectiveAgentRuntimeLoopBudget(
        max_steps=int(max_steps),
        max_failures=int(max_failures),
        max_pause_reports=int(max_pause_reports),
        allow_pause_report_as_successful_stop=bool(
            allow_pause_report_as_successful_stop
        ),
        allow_missing_owner_stop=bool(allow_missing_owner_stop),
        allow_human_input_stop=bool(allow_human_input_stop),
        allow_ready_for_review_stop=bool(allow_ready_for_review_stop),
        require_trace_for_each_step=bool(require_trace_for_each_step),
        require_pause_after_each_step=bool(require_pause_after_each_step),
        require_explicit_handlers=bool(require_explicit_handlers),
        provider_calls_allowed=bool(provider_calls_allowed),
        judgment_control_allowed=bool(judgment_control_allowed),
        organic_growth_allowed=bool(organic_growth_allowed),
    )


def make_runtime_loop_config(
    *,
    loop_id: str,
    budget: Optional[ObjectiveAgentRuntimeLoopBudget] = None,
    status: str = OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_CONFIGURED,
    target_summary: str = "",
    operator_goal: str = "",
    created_at: str = "",
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentRuntimeLoopConfig:
    selected_budget = budget or make_runtime_loop_budget()

    return ObjectiveAgentRuntimeLoopConfig(
        version=OBJECTIVE_AGENT_RUNTIME_LOOP_CONTRACT_VERSION,
        loop_id=_clean_text(loop_id),
        loop_kind=OBJECTIVE_AGENT_RUNTIME_LOOP_KIND,
        status=_clean_text(status),
        budget=selected_budget,
        target_summary=_clean_text(target_summary),
        operator_goal=_clean_text(operator_goal),
        created_at=_clean_text(created_at),
        may_run_multiple_steps=selected_budget.max_steps > 1,
        uses_v5_25_one_step_driver=True,
        deterministic_control_only=True,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_allowed=False,
        calls_live_provider=selected_budget.provider_calls_allowed,
        judgment_control_enabled=selected_budget.judgment_control_allowed,
        organic_growth_enabled=selected_budget.organic_growth_allowed,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags or []),
        metadata=dict(metadata or {}),
    )


def make_runtime_loop_step_record(
    *,
    step_index: int,
    run_id: str,
    selected_step_id: str = "",
    selected_step_type: str = "",
    status: str = "",
    executed: bool = False,
    traced: bool = False,
    pause_after_step: bool = True,
    pause_only: bool = False,
    result_ref: str = "",
    result_summary: str = "",
    stop_reason: str = "",
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentRuntimeLoopStepRecord:
    return ObjectiveAgentRuntimeLoopStepRecord(
        step_index=int(step_index),
        run_id=_clean_text(run_id),
        selected_step_id=_clean_text(selected_step_id),
        selected_step_type=_clean_text(selected_step_type),
        status=_clean_text(status),
        executed=bool(executed),
        traced=bool(traced),
        pause_after_step=bool(pause_after_step),
        pause_only=bool(pause_only),
        result_ref=_clean_text(result_ref),
        result_summary=_clean_text(result_summary),
        stop_reason=_clean_text(stop_reason),
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags or []),
    )


def make_runtime_loop_result(
    *,
    loop_id: str,
    completed: bool,
    status: str,
    stop_reason: str,
    configured_max_steps: int = 0,
    step_records: Optional[list[ObjectiveAgentRuntimeLoopStepRecord]] = None,
    used_v5_25_one_step_driver: bool = False,
    ran_bounded_loop: bool = False,
    message: str = "",
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentRuntimeLoopResult:
    records = list(step_records or [])

    completed_records = [
        record
        for record in records
        if record.executed and not record.blocking_flags
    ]
    failed_records = [
        record
        for record in records
        if record.blocking_flags or not record.executed
    ]
    pause_records = [
        record
        for record in records
        if record.pause_only
    ]

    last_record = records[-1] if records else None

    return ObjectiveAgentRuntimeLoopResult(
        version=OBJECTIVE_AGENT_RUNTIME_LOOP_CONTRACT_VERSION,
        completed=bool(completed),
        loop_id=_clean_text(loop_id),
        loop_kind=OBJECTIVE_AGENT_RUNTIME_LOOP_KIND,
        status=_clean_text(status),
        stop_reason=_clean_text(stop_reason),
        configured_max_steps=int(configured_max_steps),
        attempted_step_count=len(records),
        completed_step_count=len(completed_records),
        failed_step_count=len(failed_records),
        pause_step_count=len(pause_records),
        last_selected_step_type=(
            last_record.selected_step_type
            if last_record is not None
            else ""
        ),
        last_result_ref=(
            last_record.result_ref
            if last_record is not None
            else ""
        ),
        last_result_summary=(
            last_record.result_summary
            if last_record is not None
            else ""
        ),
        step_records=records,
        used_v5_25_one_step_driver=bool(used_v5_25_one_step_driver),
        deterministic_control_only=True,
        ran_bounded_loop=bool(ran_bounded_loop),
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
        organic_growth_enabled=False,
        message=_clean_text(message),
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags or []),
    )


def validate_runtime_loop_budget(
    budget: Optional[ObjectiveAgentRuntimeLoopBudget],
) -> list[str]:
    blockers: list[str] = []

    if budget is None:
        return ["missing_runtime_loop_budget"]

    if budget.max_steps < 1:
        blockers.append("runtime_loop_budget_max_steps_must_be_at_least_1")

    if budget.max_failures < 0:
        blockers.append("runtime_loop_budget_max_failures_must_not_be_negative")

    if budget.max_pause_reports < 0:
        blockers.append("runtime_loop_budget_max_pause_reports_must_not_be_negative")

    if budget.provider_calls_allowed:
        blockers.append("v5_26_1_loop_budget_may_not_allow_provider_calls")

    if budget.judgment_control_allowed:
        blockers.append("v5_26_1_loop_budget_may_not_allow_judgment_control")

    if budget.organic_growth_allowed:
        blockers.append("v5_26_1_loop_budget_may_not_allow_organic_growth")

    return blockers

def _config_has_v5_45_live_provider_permission_gate(
    config: Optional[ObjectiveAgentRuntimeLoopConfig],
) -> bool:
    if config is None:
        return False

    metadata = getattr(config, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        return False

    budget = getattr(config, "budget", None)

    if budget is None:
        return False

    return bool(
        metadata.get("v5_45_slice") in {"V5.45.9", "V5.45.10"}
        and metadata.get("live_handler_registry_active") is True
        and metadata.get("provider_calls_allowed") is True
        and getattr(budget, "provider_calls_allowed", False) is True
    )

def validate_runtime_loop_config(
    config: Optional[ObjectiveAgentRuntimeLoopConfig],
) -> list[str]:
    blockers: list[str] = []

    if config is None:
        return ["missing_runtime_loop_config"]

    if config.version != OBJECTIVE_AGENT_RUNTIME_LOOP_CONTRACT_VERSION:
        blockers.append("invalid_runtime_loop_config_version")

    if not _clean_text(config.loop_id):
        blockers.append("missing_runtime_loop_id")

    if config.loop_kind != OBJECTIVE_AGENT_RUNTIME_LOOP_KIND:
        blockers.append("invalid_runtime_loop_kind")

    budget_blockers = validate_runtime_loop_budget(config.budget)

    if _config_has_v5_45_live_provider_permission_gate(config):
        budget_blockers = [
            flag
            for flag in budget_blockers
            if flag != "v5_26_1_loop_budget_may_not_allow_provider_calls"
        ]

    blockers.extend(budget_blockers)

    if config.creates_runtime_tasks:
        blockers.append("v5_26_1_loop_config_may_not_create_runtime_tasks")

    if config.mutates_runtime_topology:
        blockers.append("v5_26_1_loop_config_may_not_mutate_runtime_topology")

    if config.mutates_objective_tree_structure:
        blockers.append("v5_26_1_loop_config_may_not_mutate_objective_tree_structure")

    if config.recursive_execution_allowed:
        blockers.append("v5_26_1_loop_config_may_not_allow_recursive_execution")

    if (
        config.calls_live_provider
        and not _config_has_v5_45_live_provider_permission_gate(config)
    ):
        blockers.append("v5_26_1_loop_config_may_not_call_live_provider")
        
    if config.judgment_control_enabled:
        blockers.append("v5_26_1_loop_config_may_not_enable_judgment_control")

    if config.organic_growth_enabled:
        blockers.append("v5_26_1_loop_config_may_not_enable_organic_growth")

    return blockers


def validate_runtime_loop_result(
    result: Optional[ObjectiveAgentRuntimeLoopResult],
) -> list[str]:
    blockers: list[str] = []

    if result is None:
        return ["missing_runtime_loop_result"]

    if result.version != OBJECTIVE_AGENT_RUNTIME_LOOP_CONTRACT_VERSION:
        blockers.append("invalid_runtime_loop_result_version")

    if not _clean_text(result.loop_id):
        blockers.append("missing_runtime_loop_id")

    if result.loop_kind != OBJECTIVE_AGENT_RUNTIME_LOOP_KIND:
        blockers.append("invalid_runtime_loop_kind")

    if result.stop_reason not in OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASONS:
        blockers.append(f"unknown_runtime_loop_stop_reason:{result.stop_reason}")

    if result.attempted_step_count != len(result.step_records):
        blockers.append("runtime_loop_attempted_step_count_mismatch")

    if result.configured_max_steps < 0:
        blockers.append("runtime_loop_configured_max_steps_must_not_be_negative")

    if result.attempted_step_count > result.configured_max_steps > 0:
        blockers.append("runtime_loop_attempted_steps_exceed_configured_max_steps")

    if result.creates_runtime_tasks:
        blockers.append("v5_26_1_loop_result_may_not_create_runtime_tasks")

    if result.mutates_runtime_topology:
        blockers.append("v5_26_1_loop_result_may_not_mutate_runtime_topology")

    if result.mutates_objective_tree_structure:
        blockers.append("v5_26_1_loop_result_may_not_mutate_objective_tree_structure")

    if result.recursive_execution_started:
        blockers.append("v5_26_1_loop_result_may_not_start_recursive_execution")

    if result.calls_live_provider:
        blockers.append("v5_26_1_loop_result_may_not_call_live_provider")

    if result.judgment_control_enabled:
        blockers.append("v5_26_1_loop_result_may_not_enable_judgment_control")

    if result.organic_growth_enabled:
        blockers.append("v5_26_1_loop_result_may_not_enable_organic_growth")

    return blockers


def format_runtime_loop_config(
    config: ObjectiveAgentRuntimeLoopConfig,
) -> str:
    validation_blockers = validate_runtime_loop_config(config)

    lines = [
        "OBJECTIVE AGENT RUNTIME LOOP CONFIG",
        "===================================",
        f"Version: {config.version}",
        f"Loop id: {config.loop_id}",
        f"Status: {config.status}",
        f"Target summary: {config.target_summary}",
        f"Operator goal: {config.operator_goal}",
        "",
        "Budget:",
        f"- Max steps: {config.budget.max_steps}",
        f"- Max failures: {config.budget.max_failures}",
        f"- Max pause reports: {config.budget.max_pause_reports}",
        f"- Require trace per step: {config.budget.require_trace_for_each_step}",
        f"- Require explicit handlers: {config.budget.require_explicit_handlers}",
        "",
        "Runtime boundary:",
        f"- May run multiple steps: {config.may_run_multiple_steps}",
        f"- Uses V5.25 one-step driver: {config.uses_v5_25_one_step_driver}",
        f"- Deterministic control only: {config.deterministic_control_only}",
        f"- Creates RuntimeTasks: {config.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {config.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {config.mutates_objective_tree_structure}",
        f"- Recursive execution allowed: {config.recursive_execution_allowed}",
        f"- Calls live provider: {config.calls_live_provider}",
        f"- Judgment control enabled: {config.judgment_control_enabled}",
        f"- Organic growth enabled: {config.organic_growth_enabled}",
    ]

    if validation_blockers:
        lines.extend(["", "Validation blockers:"])
        lines.extend(f"- {flag}" for flag in validation_blockers)

    if config.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in config.blocking_flags)

    if config.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in config.warning_flags)

    return "\n".join(lines).strip()


def format_runtime_loop_result(
    result: ObjectiveAgentRuntimeLoopResult,
) -> str:
    validation_blockers = validate_runtime_loop_result(result)

    lines = [
        "OBJECTIVE AGENT RUNTIME LOOP RESULT",
        "===================================",
        f"Version: {result.version}",
        f"Completed: {result.completed}",
        f"Status: {result.status}",
        f"Loop id: {result.loop_id}",
        f"Stop reason: {result.stop_reason}",
        f"Configured max steps: {result.configured_max_steps}",
        f"Attempted steps: {result.attempted_step_count}",
        f"Completed steps: {result.completed_step_count}",
        f"Failed steps: {result.failed_step_count}",
        f"Pause steps: {result.pause_step_count}",
        f"Last selected step type: {result.last_selected_step_type}",
        f"Last result ref: {result.last_result_ref}",
        "",
        "Loop records:",
    ]

    if result.step_records:
        for record in result.step_records:
            lines.append(
                f"- Step {record.step_index}: {record.selected_step_type} "
                f"status={record.status} executed={record.executed}"
            )
            lines.append(f"  Stop reason: {record.stop_reason}")
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            "Runtime boundary:",
            f"- Used V5.25 one-step driver: {result.used_v5_25_one_step_driver}",
            f"- Deterministic control only: {result.deterministic_control_only}",
            f"- Ran bounded loop: {result.ran_bounded_loop}",
            f"- Creates RuntimeTasks: {result.creates_runtime_tasks}",
            f"- Mutates RuntimeTopology: {result.mutates_runtime_topology}",
            f"- Mutates ObjectiveTree structure: {result.mutates_objective_tree_structure}",
            f"- Recursive execution started: {result.recursive_execution_started}",
            f"- Calls live provider: {result.calls_live_provider}",
            f"- Judgment control enabled: {result.judgment_control_enabled}",
            f"- Organic growth enabled: {result.organic_growth_enabled}",
        ]
    )

    if result.message:
        lines.extend(["", "Message:", result.message])

    if validation_blockers:
        lines.extend(["", "Validation blockers:"])
        lines.extend(f"- {flag}" for flag in validation_blockers)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    if result.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    return "\n".join(lines).strip()


def objective_agent_runtime_loop_contract_boundary_summary() -> list[str]:
    return [
        "V5.26.1 defines the deterministic bounded runtime loop contract.",
        "It defines explicit loop budgets.",
        "It defines standard stop reasons.",
        "It defines per-step loop records.",
        "It defines final loop result shape.",
        "The future loop should repeatedly call the V5.25 one-step driver under budget.",
        "This module does not scan runtime state.",
        "This module does not plan a step.",
        "This module does not execute a step.",
        "This module does not trace a step.",
        "This module does not run a loop.",
        "This module does not call the V5.25 one-step driver.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
        "No organic growth.",
    ]