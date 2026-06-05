from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_BLOCKED,
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_EMPTY,
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
    OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_BLOCKED_CONTEXT,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_HUMAN_INPUT,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED,
    ObjectiveAgentBidirectionalGrowthWorkflowUnit,
    ObjectiveAgentPrerequisiteRuntimeRef,
    build_bidirectional_growth_workflow_unit_from_v522_plans,
    validate_bidirectional_growth_workflow_unit,
)
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
    ObjectiveAgentQuestionResponseStrategy,
)


# ============================================================
# PROJECT CRANKSHAFT V5.23.2
# PLAN INSPECTOR / REPORT LAYER
# ============================================================
#
# What this module does:
# - Builds a human/test-readable inspection report for V5.22/V5.23 plans.
# - Reports answer_from_state, planned child questions, planned leaf needs,
#   human input needs, blocked context, and mixed prerequisites.
# - Makes prerequisite state visible before preview/execution.
#
# Boundary:
# - Inspection/reporting only.
# - No question routing.
# - No child answer generation.
# - No leaf task realization.
# - No leaf task execution.
# - No leaf result consumption.
# - No uphill answer packet creation.
# - No parent answer consumption.
# - No human prompt UI.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No live Ollama/provider call.
# - No Judgment routing/control.


OBJECTIVE_AGENT_PLAN_INSPECTOR_VERSION = (
    "v5_23_2_plan_inspector_report_layer"
)

OBJECTIVE_AGENT_PLAN_INSPECTOR_STATUS_REPORTED = "plan_inspection_reported"
OBJECTIVE_AGENT_PLAN_INSPECTOR_STATUS_BLOCKED = "plan_inspection_blocked"

OBJECTIVE_AGENT_PLAN_INSPECTOR_KIND = "objective_agent_plan_inspection_report"

OBJECTIVE_AGENT_PLAN_INSPECTOR_LINE_KIND_STRATEGY = "strategy"
OBJECTIVE_AGENT_PLAN_INSPECTOR_LINE_KIND_PREREQUISITE = "prerequisite"
OBJECTIVE_AGENT_PLAN_INSPECTOR_LINE_KIND_BOUNDARY = "boundary"


@dataclass(frozen=True)
class ObjectiveAgentPlanInspectorLine:
    line_id: str
    line_kind: str
    label: str
    summary: str

    status: str = ""
    prerequisite_type: str = ""
    required_before_uphill_answer: bool = False

    target_node_id: str = ""
    target_node_label: str = ""

    source_plan_id: str = ""
    source_plan_kind: str = ""
    source_planned_ref_id: str = ""

    visible_to_operator: bool = True
    execution_deferred: bool = True

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentPlanInspectionReport:
    version: str
    built: bool

    report_id: str
    report_kind: str
    status: str

    tree_id: str
    source_node_id: str
    source_node_label: str
    source_agent_id: str = ""

    parent_question_id: str = ""
    parent_source_node_id: str = ""
    parent_source_node_label: str = ""
    parent_question_text: str = ""

    strategy_decision: str = ""

    can_answer_from_state: bool = False
    has_child_question_plan: bool = False
    has_leaf_need_plan: bool = False
    has_human_input_need: bool = False
    has_blocked_context: bool = False
    has_mixed_prerequisites: bool = False

    prerequisite_count: int = 0
    required_prerequisite_count: int = 0
    pending_prerequisite_count: int = 0
    complete_prerequisite_count: int = 0
    blocked_prerequisite_count: int = 0

    planned_child_question_count: int = 0
    planned_leaf_need_count: int = 0
    human_input_need_count: int = 0
    blocked_context_count: int = 0

    ready_to_answer_uphill: bool = False
    all_required_prerequisites_complete: bool = False

    workflow_status: str = ""
    workflow_id: str = ""

    inspection_lines: list[ObjectiveAgentPlanInspectorLine] = field(
        default_factory=list
    )

    # V5.23.2 must remain report-only.
    mutates_objective_tree: bool = False
    mutates_runtime_topology: bool = False
    creates_runtime_tasks: bool = False
    routes_questions: bool = False
    realizes_leaves: bool = False
    executes_leaves: bool = False
    asks_human_now: bool = False
    builds_uphill_answer: bool = False
    recursive_execution_started: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["inspection_lines"] = [
            line.to_dict()
            for line in self.inspection_lines
        ]
        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _strategy_line(
    *,
    strategy_decision: str,
    summary: str,
    status: str = "",
) -> ObjectiveAgentPlanInspectorLine:
    return ObjectiveAgentPlanInspectorLine(
        line_id=f"strategy_{_clean_text(strategy_decision) or 'unknown'}",
        line_kind=OBJECTIVE_AGENT_PLAN_INSPECTOR_LINE_KIND_STRATEGY,
        label=f"Strategy: {_clean_text(strategy_decision) or 'unknown'}",
        summary=_clean_text(summary),
        status=_clean_text(status),
        visible_to_operator=True,
        execution_deferred=True,
    )


def _boundary_line(summary: str) -> ObjectiveAgentPlanInspectorLine:
    return ObjectiveAgentPlanInspectorLine(
        line_id="boundary_report_only_safe_pause",
        line_kind=OBJECTIVE_AGENT_PLAN_INSPECTOR_LINE_KIND_BOUNDARY,
        label="V5.23.2 boundary",
        summary=_clean_text(summary),
        visible_to_operator=True,
        execution_deferred=True,
    )


def _line_from_prerequisite_ref(
    ref: ObjectiveAgentPrerequisiteRuntimeRef,
) -> ObjectiveAgentPlanInspectorLine:
    label = "Prerequisite"

    if ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION:
        label = "Planned child question"
    elif ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED:
        label = "Planned leaf need"
    elif ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_HUMAN_INPUT:
        label = "Human input need"
    elif ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_BLOCKED_CONTEXT:
        label = "Blocked context"

    return ObjectiveAgentPlanInspectorLine(
        line_id=f"line_{ref.prerequisite_id}",
        line_kind=OBJECTIVE_AGENT_PLAN_INSPECTOR_LINE_KIND_PREREQUISITE,
        label=label,
        summary=ref.summary,
        status=ref.status,
        prerequisite_type=ref.prerequisite_type,
        required_before_uphill_answer=ref.required_before_uphill_answer,
        target_node_id=ref.target_node_id,
        target_node_label=ref.target_node_label,
        source_plan_id=ref.source_plan_id,
        source_plan_kind=ref.source_plan_kind,
        source_planned_ref_id=ref.source_planned_ref_id,
        visible_to_operator=True,
        execution_deferred=True,
        warning_flags=list(ref.warning_flags),
        blocking_flags=list(ref.blocking_flags),
    )


def build_plan_inspection_report_from_strategy(
    *,
    strategy: ObjectiveAgentQuestionResponseStrategy,
) -> ObjectiveAgentPlanInspectionReport:
    decision = _clean_text(getattr(strategy, "decision", ""))
    blocking_flags = list(getattr(strategy, "blocking_flags", []) or [])
    warning_flags = list(getattr(strategy, "warning_flags", []) or [])

    can_answer_from_state = (
        decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE
    )
    has_child_question_plan = (
        decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION
    )
    has_leaf_need_plan = (
        decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST
    )
    has_human_input_need = (
        decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN
    )
    has_blocked_context = (
        decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT
    )

    if can_answer_from_state:
        summary = "Node can answer from existing local state; no prerequisite execution is required."
    elif has_child_question_plan:
        summary = "Node plans immediate child questions before answering uphill."
    elif has_leaf_need_plan:
        summary = "Node plans local leaf work before answering uphill."
    elif has_human_input_need:
        summary = "Node records a human input need for future Maintenance Mode; no prompt is executed now."
    elif has_blocked_context:
        summary = "Node is blocked because required context is missing."
    else:
        summary = "Node has an unknown or unsupported response strategy."

    inspection_lines = [
        _strategy_line(
            strategy_decision=decision,
            summary=summary,
            status=_clean_text(getattr(strategy, "status", "")),
        ),
        _boundary_line(
            "Inspection only: no questions routed, no leaves realized, no human prompt opened."
        ),
    ]

    status = (
        OBJECTIVE_AGENT_PLAN_INSPECTOR_STATUS_BLOCKED
        if blocking_flags
        else OBJECTIVE_AGENT_PLAN_INSPECTOR_STATUS_REPORTED
    )

    return ObjectiveAgentPlanInspectionReport(
        version=OBJECTIVE_AGENT_PLAN_INSPECTOR_VERSION,
        built=not blocking_flags,
        report_id=f"plan_inspection_{_clean_text(getattr(strategy, 'strategy_id', 'strategy'))}",
        report_kind=OBJECTIVE_AGENT_PLAN_INSPECTOR_KIND,
        status=status,
        tree_id=_clean_text(getattr(strategy, "tree_id", "")),
        source_node_id=_clean_text(getattr(strategy, "target_node_id", "")),
        source_node_label=_clean_text(getattr(strategy, "target_node_label", "")),
        source_agent_id=_clean_text(getattr(strategy, "target_agent_id", "")),
        parent_question_id=_clean_text(getattr(strategy, "question_id", "")),
        parent_source_node_id=_clean_text(getattr(strategy, "source_node_id", "")),
        parent_source_node_label=_clean_text(getattr(strategy, "source_node_label", "")),
        parent_question_text=_clean_text(getattr(strategy, "question_text", "")),
        strategy_decision=decision,
        can_answer_from_state=can_answer_from_state,
        has_child_question_plan=has_child_question_plan,
        has_leaf_need_plan=has_leaf_need_plan,
        has_human_input_need=has_human_input_need,
        has_blocked_context=has_blocked_context,
        ready_to_answer_uphill=can_answer_from_state,
        all_required_prerequisites_complete=can_answer_from_state,
        workflow_status=(
            OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY
            if can_answer_from_state
            else OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_BLOCKED
            if has_blocked_context
            else OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING
        ),
        inspection_lines=inspection_lines,
        asks_human_now=False,
        message="V5.23.2 strategy inspection report built.",
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def build_plan_inspection_report_from_workflow(
    *,
    workflow: ObjectiveAgentBidirectionalGrowthWorkflowUnit,
) -> ObjectiveAgentPlanInspectionReport:
    validation = validate_bidirectional_growth_workflow_unit(workflow)

    inspection_lines = [
        _strategy_line(
            strategy_decision=workflow.strategy_decision,
            summary=(
                "Workflow prerequisite plan is visible before execution. "
                "This report does not mutate or execute it."
            ),
            status=workflow.status,
        )
    ]

    inspection_lines.extend(
        _line_from_prerequisite_ref(ref)
        for ref in workflow.prerequisite_refs
    )

    inspection_lines.append(
        _boundary_line(
            "Inspection only: no child question routing, no leaf realization, "
            "no leaf execution, no uphill answer, and no recursive runtime."
        )
    )

    has_mixed_prerequisites = sum(
        [
            workflow.has_child_question_prerequisites,
            workflow.has_leaf_need_prerequisites,
            workflow.has_human_input_prerequisites,
            workflow.has_blocked_context_prerequisites,
        ]
    ) > 1

    return ObjectiveAgentPlanInspectionReport(
        version=OBJECTIVE_AGENT_PLAN_INSPECTOR_VERSION,
        built=validation.is_valid,
        report_id=f"plan_inspection_{workflow.workflow_id}",
        report_kind=OBJECTIVE_AGENT_PLAN_INSPECTOR_KIND,
        status=(
            OBJECTIVE_AGENT_PLAN_INSPECTOR_STATUS_REPORTED
            if validation.is_valid
            else OBJECTIVE_AGENT_PLAN_INSPECTOR_STATUS_BLOCKED
        ),
        tree_id=workflow.tree_id,
        source_node_id=workflow.source_node_id,
        source_node_label=workflow.source_node_label,
        source_agent_id=workflow.source_agent_id,
        parent_question_id=workflow.parent_question_id,
        parent_source_node_id=workflow.parent_source_node_id,
        parent_source_node_label=workflow.parent_source_node_label,
        parent_question_text=workflow.parent_question_text,
        strategy_decision=workflow.strategy_decision,
        can_answer_from_state=(
            workflow.status == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY
            and workflow.prerequisite_count == 0
        ),
        has_child_question_plan=workflow.has_child_question_prerequisites,
        has_leaf_need_plan=workflow.has_leaf_need_prerequisites,
        has_human_input_need=workflow.has_human_input_prerequisites,
        has_blocked_context=workflow.has_blocked_context_prerequisites,
        has_mixed_prerequisites=has_mixed_prerequisites,
        prerequisite_count=workflow.prerequisite_count,
        required_prerequisite_count=workflow.required_prerequisite_count,
        pending_prerequisite_count=workflow.pending_prerequisite_count,
        complete_prerequisite_count=workflow.complete_prerequisite_count,
        blocked_prerequisite_count=workflow.blocked_prerequisite_count,
        planned_child_question_count=workflow.child_question_count,
        planned_leaf_need_count=workflow.leaf_need_count,
        human_input_need_count=workflow.human_input_count,
        blocked_context_count=workflow.blocked_context_count,
        ready_to_answer_uphill=workflow.ready_to_answer_uphill,
        all_required_prerequisites_complete=workflow.all_required_prerequisites_complete,
        workflow_status=workflow.status,
        workflow_id=workflow.workflow_id,
        inspection_lines=inspection_lines,
        mutates_objective_tree=False,
        mutates_runtime_topology=False,
        creates_runtime_tasks=False,
        routes_questions=False,
        realizes_leaves=False,
        executes_leaves=False,
        asks_human_now=False,
        builds_uphill_answer=False,
        recursive_execution_started=False,
        message="V5.23.2 workflow inspection report built.",
        warning_flags=list(validation.warning_flags),
        blocking_flags=list(validation.blocking_flags),
    )


def build_plan_inspection_report_from_v522_plans(
    *,
    child_question_plan: Any = None,
    leaf_need_plan: Any = None,
    mixed_plan: Any = None,
    blocked_context_summary: str = "",
    workflow_id: str = "",
    created_at: Optional[str] = None,
) -> ObjectiveAgentPlanInspectionReport:
    workflow = build_bidirectional_growth_workflow_unit_from_v522_plans(
        child_question_plan=child_question_plan,
        leaf_need_plan=leaf_need_plan,
        mixed_plan=mixed_plan,
        blocked_context_summary=blocked_context_summary,
        workflow_id=workflow_id,
        created_at=created_at,
    )

    return build_plan_inspection_report_from_workflow(workflow=workflow)


def format_objective_agent_plan_inspection_report(
    report: ObjectiveAgentPlanInspectionReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT PLAN INSPECTION",
        f"Version: {report.version}",
        f"Status: {report.status}",
        f"Node: {report.source_node_label or report.source_node_id}",
        f"Strategy: {report.strategy_decision or 'unknown'}",
        f"Workflow status: {report.workflow_status or 'n/a'}",
        "",
        "Capabilities / needs:",
        f"- Can answer from state: {report.can_answer_from_state}",
        f"- Has child-question plan: {report.has_child_question_plan}",
        f"- Has leaf-need plan: {report.has_leaf_need_plan}",
        f"- Has human-input need: {report.has_human_input_need}",
        f"- Has blocked context: {report.has_blocked_context}",
        f"- Has mixed prerequisites: {report.has_mixed_prerequisites}",
        "",
        "Prerequisites:",
        f"- Total: {report.prerequisite_count}",
        f"- Required: {report.required_prerequisite_count}",
        f"- Pending: {report.pending_prerequisite_count}",
        f"- Complete: {report.complete_prerequisite_count}",
        f"- Blocked: {report.blocked_prerequisite_count}",
        "",
        "Execution boundary:",
        f"- Mutates ObjectiveTree: {report.mutates_objective_tree}",
        f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
        f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
        f"- Routes questions now: {report.routes_questions}",
        f"- Realizes leaves now: {report.realizes_leaves}",
        f"- Executes leaves now: {report.executes_leaves}",
        f"- Asks human now: {report.asks_human_now}",
        f"- Recursive execution started: {report.recursive_execution_started}",
    ]

    if report.inspection_lines:
        lines.extend(["", "Inspection lines:"])

        for item in report.inspection_lines:
            lines.append(
                f"- [{item.line_kind}] {item.label}: {item.summary}"
            )

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines)


def objective_agent_plan_inspector_boundary_summary() -> list[str]:
    return [
        "V5.23.2 is a plan inspector and report layer.",
        "It makes answer_from_state, child-question plans, leaf-need plans, human needs, blocked context, and mixed prerequisites visible.",
        "It does not route planned child questions.",
        "It does not create or realize leaf task records.",
        "It does not execute leaf tasks.",
        "It does not consume leaf results.",
        "It does not build uphill answer packets.",
        "It does not consume answers at a parent.",
        "It does not ask the human through UI.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
        f"It reads V5.23.1 workflow contracts: {OBJECTIVE_AGENT_PREREQUISITE_RUNTIME_VERSION}.",
    ]