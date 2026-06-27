from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional


# ============================================================
# PROJECT CRANKSHAFT V5.25.1
# RUNTIME STEP CONTRACT
# ============================================================
#
# What this module does:
# - Defines the deterministic runtime step contract.
# - Gives the future V5.25 scanner/planner/executor a shared object.
# - Represents exactly one bounded runtime action.
# - Records source refs, target refs, expected mutation, stop behavior,
#   eligibility, and protected boundaries.
#
# Boundary:
# - Contract/model only.
# - Does not scan runtime state.
# - Does not choose the next step.
# - Does not execute any step.
# - Does not loop.
# - Does not route child questions.
# - Does not answer child questions.
# - Does not consume child answers.
# - Does not create, execute, or consume leaf work.
# - Does not roll prerequisite readiness.
# - Does not build or consume uphill answers.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.


OBJECTIVE_AGENT_RUNTIME_STEP_VERSION = "v5_25_1_runtime_step_contract"


# Runtime step statuses.
OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_CANDIDATE = "candidate"
OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE = "eligible"
OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_INELIGIBLE = "ineligible"
OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PLANNED = "planned"
OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_EXECUTED = "executed"
OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_SKIPPED = "skipped"
OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_BLOCKED = "blocked"
OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PAUSE_ONLY = "pause_only"


# Runtime step kind.
OBJECTIVE_AGENT_RUNTIME_STEP_KIND = "objective_agent_runtime_step"


# Candidate runtime step types from the V5.25/V5.26 handoff.
OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION = "route_child_question"
OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION = "answer_child_question"
OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER = "consume_child_answer"
OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE = (
    "complete_child_question_prerequisite"
)

OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_REALIZE_LEAF_NEED = "realize_leaf_need"
OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF = "execute_leaf"
OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT = "consume_leaf_result"

# V6.18: Seed conductor bootstrap check.
# Runs when the current root child finishes a synthesis cycle.
OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SEED_CHECK = "seed_check"

# V5.68: Spread system — parent compounding step.

# V5.68: Spread system — parent compounding step.
# After receiving a child result in a sequential spread cycle,
# the parent may generate an integrating artifact before
# forming the next child's question.
OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPOUND_ARTIFACT = "compound_artifact"
OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COMPOUND_ARTIFACT = "consume_compound_artifact"

# V5.71: Parallel spread — coherence review after all parallel children return.
OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COHERENCE_REVIEW = "coherence_review"
OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COHERENCE_REVIEW = "consume_coherence_review"

OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROLL_PREREQUISITE_READINESS = (
    "roll_prerequisite_readiness"
)
OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL = "answer_uphill"
OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER = "consume_uphill_answer"

OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SURFACE_MISSING_OWNER = "surface_missing_owner"
OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT = "pause_report"


OBJECTIVE_AGENT_RUNTIME_STEP_TYPES = [
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_REALIZE_LEAF_NEED,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_LEAF_RESULT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SEED_CHECK,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPOUND_ARTIFACT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COMPOUND_ARTIFACT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COHERENCE_REVIEW,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COHERENCE_REVIEW,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROLL_PREREQUISITE_READINESS,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SURFACE_MISSING_OWNER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
]


# Stop behavior tells the runtime what should happen after this step.
OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_PAUSE_AFTER_STEP = "pause_after_step"
OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_CONTINUE_IF_LOOP_ALLOWED = (
    "continue_if_loop_allowed"
)
OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_STOP_BLOCKED = "stop_blocked"
OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_STOP_NO_ELIGIBLE = "stop_no_eligible"
OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_STOP_ERROR = "stop_error"
OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_STOP_READY_FOR_REVIEW = (
    "stop_ready_for_review"
)


OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIORS = [
    OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_PAUSE_AFTER_STEP,
    OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_CONTINUE_IF_LOOP_ALLOWED,
    OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_STOP_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_STOP_NO_ELIGIBLE,
    OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_STOP_ERROR,
    OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_STOP_READY_FOR_REVIEW,
]


@dataclass(frozen=True)
class ObjectiveAgentRuntimeStepRef:
    ref_type: str
    ref_id: str
    label: str = ""
    role: str = ""

    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentRuntimeStepBoundary:
    # Intended mutation flags.
    may_mutate_agent_registry: bool = False
    may_mutate_leaf_registry: bool = False
    may_mutate_workflow: bool = False
    may_mutate_node_metadata: bool = False

    # Protected boundary flags.
    may_create_runtime_tasks: bool = False
    may_mutate_runtime_topology: bool = False
    may_mutate_objective_tree_structure: bool = False
    may_start_recursive_execution: bool = False
    may_call_live_provider: bool = False
    may_route_or_control_judgment: bool = False

    # Runtime-control boundary.
    executes_exactly_one_bounded_action: bool = True
    requires_explicit_loop_budget: bool = True
    requires_trace_record: bool = True

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentRuntimeStepExpectedMutation:
    mutation_kind: str
    mutation_summary: str

    expected_registry_change: str = ""
    expected_workflow_change: str = ""
    expected_leaf_registry_change: str = ""
    expected_node_metadata_change: str = ""

    expected_result_ref: str = ""
    expected_completion_signal: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentRuntimeStep:
    version: str
    step_id: str
    step_kind: str
    step_type: str
    status: str

    title: str
    rationale: str

    source_refs: list[ObjectiveAgentRuntimeStepRef] = field(default_factory=list)
    target_refs: list[ObjectiveAgentRuntimeStepRef] = field(default_factory=list)
    prerequisite_refs: list[ObjectiveAgentRuntimeStepRef] = field(default_factory=list)
    workflow_refs: list[ObjectiveAgentRuntimeStepRef] = field(default_factory=list)

    expected_mutation: Optional[ObjectiveAgentRuntimeStepExpectedMutation] = None
    boundary: ObjectiveAgentRuntimeStepBoundary = field(
        default_factory=ObjectiveAgentRuntimeStepBoundary
    )

    eligible: bool = False
    eligibility_reason: str = ""
    priority: int = 0

    stop_behavior: str = OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_PAUSE_AFTER_STEP
    pause_after_step: bool = True

    scanner_id: str = ""
    planner_id: str = ""
    executor_id: str = ""

    created_at: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        payload["source_refs"] = [
            ref.to_dict()
            for ref in self.source_refs
        ]
        payload["target_refs"] = [
            ref.to_dict()
            for ref in self.target_refs
        ]
        payload["prerequisite_refs"] = [
            ref.to_dict()
            for ref in self.prerequisite_refs
        ]
        payload["workflow_refs"] = [
            ref.to_dict()
            for ref in self.workflow_refs
        ]

        if self.expected_mutation is not None:
            payload["expected_mutation"] = self.expected_mutation.to_dict()

        payload["boundary"] = self.boundary.to_dict()

        return payload


@dataclass(frozen=True)
class ObjectiveAgentRuntimeStepValidationResult:
    version: str
    is_valid: bool

    step_id: str = ""
    step_type: str = ""
    status: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def make_runtime_step_ref(
    *,
    ref_type: str,
    ref_id: str,
    label: str = "",
    role: str = "",
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentRuntimeStepRef:
    return ObjectiveAgentRuntimeStepRef(
        ref_type=_clean_text(ref_type),
        ref_id=_clean_text(ref_id),
        label=_clean_text(label),
        role=_clean_text(role),
        metadata=dict(metadata or {}),
    )


def make_runtime_step_expected_mutation(
    *,
    mutation_kind: str,
    mutation_summary: str,
    expected_registry_change: str = "",
    expected_workflow_change: str = "",
    expected_leaf_registry_change: str = "",
    expected_node_metadata_change: str = "",
    expected_result_ref: str = "",
    expected_completion_signal: str = "",
) -> ObjectiveAgentRuntimeStepExpectedMutation:
    return ObjectiveAgentRuntimeStepExpectedMutation(
        mutation_kind=_clean_text(mutation_kind),
        mutation_summary=_clean_text(mutation_summary),
        expected_registry_change=_clean_text(expected_registry_change),
        expected_workflow_change=_clean_text(expected_workflow_change),
        expected_leaf_registry_change=_clean_text(expected_leaf_registry_change),
        expected_node_metadata_change=_clean_text(expected_node_metadata_change),
        expected_result_ref=_clean_text(expected_result_ref),
        expected_completion_signal=_clean_text(expected_completion_signal),
    )


def make_runtime_step_boundary(
    *,
    may_mutate_agent_registry: bool = False,
    may_mutate_leaf_registry: bool = False,
    may_mutate_workflow: bool = False,
    may_mutate_node_metadata: bool = False,
    may_create_runtime_tasks: bool = False,
    may_mutate_runtime_topology: bool = False,
    may_mutate_objective_tree_structure: bool = False,
    may_start_recursive_execution: bool = False,
    may_call_live_provider: bool = False,
    may_route_or_control_judgment: bool = False,
    executes_exactly_one_bounded_action: bool = True,
    requires_explicit_loop_budget: bool = True,
    requires_trace_record: bool = True,
) -> ObjectiveAgentRuntimeStepBoundary:
    return ObjectiveAgentRuntimeStepBoundary(
        may_mutate_agent_registry=may_mutate_agent_registry,
        may_mutate_leaf_registry=may_mutate_leaf_registry,
        may_mutate_workflow=may_mutate_workflow,
        may_mutate_node_metadata=may_mutate_node_metadata,
        may_create_runtime_tasks=may_create_runtime_tasks,
        may_mutate_runtime_topology=may_mutate_runtime_topology,
        may_mutate_objective_tree_structure=may_mutate_objective_tree_structure,
        may_start_recursive_execution=may_start_recursive_execution,
        may_call_live_provider=may_call_live_provider,
        may_route_or_control_judgment=may_route_or_control_judgment,
        executes_exactly_one_bounded_action=executes_exactly_one_bounded_action,
        requires_explicit_loop_budget=requires_explicit_loop_budget,
        requires_trace_record=requires_trace_record,
    )


def make_objective_agent_runtime_step(
    *,
    step_id: str,
    step_type: str,
    title: str,
    rationale: str,
    status: str = OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_CANDIDATE,
    source_refs: Optional[list[ObjectiveAgentRuntimeStepRef]] = None,
    target_refs: Optional[list[ObjectiveAgentRuntimeStepRef]] = None,
    prerequisite_refs: Optional[list[ObjectiveAgentRuntimeStepRef]] = None,
    workflow_refs: Optional[list[ObjectiveAgentRuntimeStepRef]] = None,
    expected_mutation: Optional[ObjectiveAgentRuntimeStepExpectedMutation] = None,
    boundary: Optional[ObjectiveAgentRuntimeStepBoundary] = None,
    eligible: bool = False,
    eligibility_reason: str = "",
    priority: int = 0,
    stop_behavior: str = OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIOR_PAUSE_AFTER_STEP,
    pause_after_step: bool = True,
    scanner_id: str = "",
    planner_id: str = "",
    executor_id: str = "",
    created_at: str = "",
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentRuntimeStep:
    return ObjectiveAgentRuntimeStep(
        version=OBJECTIVE_AGENT_RUNTIME_STEP_VERSION,
        step_id=_clean_text(step_id),
        step_kind=OBJECTIVE_AGENT_RUNTIME_STEP_KIND,
        step_type=_clean_text(step_type),
        status=_clean_text(status),
        title=_clean_text(title),
        rationale=_clean_text(rationale),
        source_refs=list(source_refs or []),
        target_refs=list(target_refs or []),
        prerequisite_refs=list(prerequisite_refs or []),
        workflow_refs=list(workflow_refs or []),
        expected_mutation=expected_mutation,
        boundary=boundary or make_runtime_step_boundary(),
        eligible=bool(eligible),
        eligibility_reason=_clean_text(eligibility_reason),
        priority=int(priority),
        stop_behavior=_clean_text(stop_behavior),
        pause_after_step=bool(pause_after_step),
        scanner_id=_clean_text(scanner_id),
        planner_id=_clean_text(planner_id),
        executor_id=_clean_text(executor_id),
        created_at=_clean_text(created_at),
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags or []),
        metadata=dict(metadata or {}),
    )


def validate_objective_agent_runtime_step(
    step: Optional[ObjectiveAgentRuntimeStep],
) -> ObjectiveAgentRuntimeStepValidationResult:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if step is None:
        return ObjectiveAgentRuntimeStepValidationResult(
            version=OBJECTIVE_AGENT_RUNTIME_STEP_VERSION,
            is_valid=False,
            blocking_flags=["missing_runtime_step"],
        )

    if step.version != OBJECTIVE_AGENT_RUNTIME_STEP_VERSION:
        blocking_flags.append("invalid_runtime_step_version")

    if step.step_kind != OBJECTIVE_AGENT_RUNTIME_STEP_KIND:
        blocking_flags.append("invalid_runtime_step_kind")

    if not _clean_text(step.step_id):
        blocking_flags.append("missing_step_id")

    if step.step_type not in OBJECTIVE_AGENT_RUNTIME_STEP_TYPES:
        blocking_flags.append(f"unknown_step_type:{step.step_type}")

    if not _clean_text(step.status):
        blocking_flags.append("missing_step_status")

    if not _clean_text(step.title):
        blocking_flags.append("missing_step_title")

    if not _clean_text(step.rationale):
        blocking_flags.append("missing_step_rationale")

    if step.stop_behavior not in OBJECTIVE_AGENT_RUNTIME_STOP_BEHAVIORS:
        blocking_flags.append(f"unknown_stop_behavior:{step.stop_behavior}")

    if step.eligible and step.status not in [
        OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PLANNED,
        OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_EXECUTED,
    ]:
        warning_flags.append("eligible_step_status_not_eligible_or_planned")

    if step.blocking_flags and step.eligible:
        blocking_flags.append("eligible_step_has_blocking_flags")

    if not step.boundary.executes_exactly_one_bounded_action:
        blocking_flags.append("runtime_step_must_execute_exactly_one_bounded_action")

    if step.boundary.may_create_runtime_tasks:
        blocking_flags.append("v5_25_1_runtime_step_may_not_create_runtime_tasks")

    if step.boundary.may_mutate_runtime_topology:
        blocking_flags.append("v5_25_1_runtime_step_may_not_mutate_runtime_topology")

    if step.boundary.may_mutate_objective_tree_structure:
        blocking_flags.append(
            "v5_25_1_runtime_step_may_not_mutate_objective_tree_structure"
        )

    if step.boundary.may_start_recursive_execution:
        blocking_flags.append("v5_25_1_runtime_step_may_not_start_recursive_execution")

    if step.boundary.may_call_live_provider:
        blocking_flags.append("v5_25_1_runtime_step_may_not_call_live_provider")

    if step.boundary.may_route_or_control_judgment:
        blocking_flags.append("v5_25_1_runtime_step_may_not_route_or_control_judgment")

    return ObjectiveAgentRuntimeStepValidationResult(
        version=OBJECTIVE_AGENT_RUNTIME_STEP_VERSION,
        is_valid=not blocking_flags,
        step_id=step.step_id,
        step_type=step.step_type,
        status=step.status,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_objective_agent_runtime_step(
    step: ObjectiveAgentRuntimeStep,
) -> str:
    validation = validate_objective_agent_runtime_step(step)

    lines = [
        "OBJECTIVE AGENT RUNTIME STEP",
        "============================",
        f"Version: {step.version}",
        f"Step id: {step.step_id}",
        f"Type: {step.step_type}",
        f"Status: {step.status}",
        f"Eligible: {step.eligible}",
        f"Priority: {step.priority}",
        f"Title: {step.title}",
        f"Rationale: {step.rationale}",
        f"Stop behavior: {step.stop_behavior}",
        f"Pause after step: {step.pause_after_step}",
        "",
        "Refs:",
        f"- Source refs: {len(step.source_refs)}",
        f"- Target refs: {len(step.target_refs)}",
        f"- Prerequisite refs: {len(step.prerequisite_refs)}",
        f"- Workflow refs: {len(step.workflow_refs)}",
        "",
        "Expected mutation:",
    ]

    if step.expected_mutation is None:
        lines.append("- None")
    else:
        lines.extend(
            [
                f"- Kind: {step.expected_mutation.mutation_kind}",
                f"- Summary: {step.expected_mutation.mutation_summary}",
                f"- Registry: {step.expected_mutation.expected_registry_change}",
                f"- Workflow: {step.expected_mutation.expected_workflow_change}",
                f"- Leaf registry: {step.expected_mutation.expected_leaf_registry_change}",
                f"- Node metadata: {step.expected_mutation.expected_node_metadata_change}",
                f"- Result ref: {step.expected_mutation.expected_result_ref}",
                f"- Completion signal: {step.expected_mutation.expected_completion_signal}",
            ]
        )

    lines.extend(
        [
            "",
            "Boundary:",
            f"- May mutate agent registry: {step.boundary.may_mutate_agent_registry}",
            f"- May mutate leaf registry: {step.boundary.may_mutate_leaf_registry}",
            f"- May mutate workflow: {step.boundary.may_mutate_workflow}",
            f"- May mutate node metadata: {step.boundary.may_mutate_node_metadata}",
            f"- May create RuntimeTasks: {step.boundary.may_create_runtime_tasks}",
            f"- May mutate RuntimeTopology: {step.boundary.may_mutate_runtime_topology}",
            f"- May mutate ObjectiveTree structure: {step.boundary.may_mutate_objective_tree_structure}",
            f"- May start recursive execution: {step.boundary.may_start_recursive_execution}",
            f"- May call live provider: {step.boundary.may_call_live_provider}",
            f"- May route/control Judgment: {step.boundary.may_route_or_control_judgment}",
            f"- Executes exactly one bounded action: {step.boundary.executes_exactly_one_bounded_action}",
            f"- Requires explicit loop budget: {step.boundary.requires_explicit_loop_budget}",
            f"- Requires trace record: {step.boundary.requires_trace_record}",
            "",
            "Validation:",
            f"- Valid: {validation.is_valid}",
        ]
    )

    if step.eligibility_reason:
        lines.extend(["", "Eligibility reason:", step.eligibility_reason])

    if validation.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in validation.blocking_flags)

    if validation.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in validation.warning_flags)

    return "\n".join(lines).strip()


def objective_agent_runtime_step_boundary_summary() -> list[str]:
    return [
        "V5.25.1 defines the deterministic runtime step contract.",
        "A runtime step represents exactly one bounded executable action.",
        "Runtime steps can describe child-question routing, child answering, child answer consumption, leaf work, readiness rollup, uphill answers, missing-owner reporting, or pause reports.",
        "Runtime steps carry source refs, target refs, prerequisite refs, workflow refs, expected mutation, eligibility, priority, and stop behavior.",
        "Runtime steps enforce protected boundaries before scanner, planner, executor, or loop behavior is introduced.",
        "This module does not scan runtime state.",
        "This module does not choose the next step.",
        "This module does not execute any step.",
        "This module does not run a loop.",
        "This module does not route child questions.",
        "This module does not answer child questions.",
        "This module does not consume child answers.",
        "This module does not create, execute, or consume leaf work.",
        "This module does not roll prerequisite readiness.",
        "This module does not build or consume uphill answers.",
        "This module does not create RuntimeTasks.",
        "This module does not mutate RuntimeTopology.",
        "This module does not mutate ObjectiveTree structure.",
        "This module does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
    ]