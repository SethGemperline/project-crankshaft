from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_child_question_route_preview import (
    OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_STATUS_READY,
    ObjectiveAgentChildQuestionRoutePreviewReport,
    build_planned_child_question_route_preview_report,
)
from objective_agent_downhill_propagation_plan import (
    OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION,
    ObjectiveAgentDownhillPropagationPlan,
)
from objective_agent_downhill_question_router import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION,
    ObjectiveAgentDownhillQuestionRouteResult,
    route_downhill_question_packet_to_target_agent,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.23.4
# EXECUTE PLANNED CHILD-QUESTION ROUTING
# ============================================================
#
# What this module does:
# - Takes a V5.22.2 downhill propagation plan.
# - Requires a valid V5.23.3 route preview before mutation.
# - Routes planned child-question packets into immediate child agent states.
# - Records which planned prerequisite refs were routed.
#
# Boundary:
# - Single-layer child-question routing only.
# - Routes planned questions into immediate child ObjectiveAgent state.
# - Creates pending downhill question records on target child agents.
# - Does not answer routed child questions.
# - Does not recursively execute child agents.
# - Does not create leaf tasks.
# - Does not execute leaf tasks.
# - Does not build uphill answer packets.
# - Does not consume answers at parent.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.


OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_VERSION = (
    "v5_23_4_execute_planned_child_question_routing"
)

OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_STATUS_ROUTED = (
    "planned_child_questions_routed"
)
OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_STATUS_BLOCKED = (
    "planned_child_question_routing_blocked"
)

OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_KIND = (
    "planned_child_question_route_execution"
)


@dataclass(frozen=True)
class ObjectiveAgentPlannedChildQuestionRouteExecutionRecord:
    planned_question_id: str
    route_attempted: bool
    routed: bool

    source_node_id: str
    source_node_label: str
    target_node_id: str
    target_node_label: str

    question_id: str = ""
    question_kind: str = ""
    question_text: str = ""

    prerequisite_ref: str = ""

    target_agent_id: str = ""
    target_state_updated: bool = False
    target_pending_question_count: int = 0
    question_already_pending: bool = False

    route_result: Optional[ObjectiveAgentDownhillQuestionRouteResult] = None

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.route_result is not None:
            payload["route_result"] = self.route_result.to_dict()

        return payload


@dataclass(frozen=True)
class ObjectiveAgentPlannedChildQuestionRoutingExecutionResult:
    version: str
    executed: bool

    execution_id: str
    execution_kind: str
    status: str

    tree_id: str
    source_node_id: str
    source_node_label: str
    source_agent_id: str = ""

    plan_id: str = ""
    plan_kind: str = ""
    plan_version: str = ""
    parent_question_id: str = ""
    strategy_decision: str = ""

    preview_report_id: str = ""
    preview_built: bool = False

    planned_question_count: int = 0
    attempted_route_count: int = 0
    routed_route_count: int = 0
    blocked_route_count: int = 0
    already_pending_count: int = 0

    routed_prerequisite_refs: list[str] = field(default_factory=list)
    route_records: list[ObjectiveAgentPlannedChildQuestionRouteExecutionRecord] = field(
        default_factory=list
    )

    route_preview_report: Optional[ObjectiveAgentChildQuestionRoutePreviewReport] = None
    updated_registry: Optional[ObjectiveAgentRegistry] = None

    registry_valid: bool = False
    registry_state_count_before: int = 0
    registry_state_count_after: int = 0

    # V5.23.4 intentionally mutates child-agent state, but nothing wider.
    routes_questions: bool = False
    mutates_target_child_state: bool = False
    creates_pending_downhill_questions: bool = False

    answers_child_questions: bool = False
    recursively_executes_children: bool = False
    creates_leaf_tasks: bool = False
    executes_leaf_tasks: bool = False
    builds_uphill_answer: bool = False
    consumes_uphill_answer_at_parent: bool = False

    mutates_objective_tree: bool = False
    mutates_runtime_topology: bool = False
    creates_runtime_tasks: bool = False
    calls_live_provider: bool = False
    judgment_control_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        payload["route_records"] = [
            record.to_dict()
            for record in self.route_records
        ]

        if self.route_preview_report is not None:
            payload["route_preview_report"] = self.route_preview_report.to_dict()

        if self.updated_registry is not None:
            payload["updated_registry"] = self.updated_registry.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _node_label(tree: Any, node_id: str) -> str:
    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ""

    cleaned_node_id = _clean_text(node_id)

    if cleaned_node_id not in tree.nodes_by_id:
        return ""

    node = tree.get_node(cleaned_node_id)
    return _clean_text(getattr(node, "label", "")) or cleaned_node_id


def _blocked_result(
    *,
    tree: Any = None,
    registry: Optional[ObjectiveAgentRegistry] = None,
    plan: Optional[ObjectiveAgentDownhillPropagationPlan] = None,
    execution_id: str = "",
    preview_report: Optional[ObjectiveAgentChildQuestionRoutePreviewReport] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentPlannedChildQuestionRoutingExecutionResult:
    current_registry = registry or make_objective_agent_registry()
    source_node_id = _clean_text(getattr(plan, "source_node_id", ""))
    registry_validation = validate_objective_agent_registry(current_registry)

    return ObjectiveAgentPlannedChildQuestionRoutingExecutionResult(
        version=OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_VERSION,
        executed=False,
        execution_id=(
            _clean_text(execution_id)
            or f"planned_child_question_routing_blocked_{_clean_text(getattr(plan, 'plan_id', 'missing_plan'))}"
        ),
        execution_kind=OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_KIND,
        status=OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_STATUS_BLOCKED,
        tree_id=_clean_text(getattr(plan, "tree_id", "")) or _tree_id(tree),
        source_node_id=source_node_id,
        source_node_label=(
            _clean_text(getattr(plan, "source_node_label", ""))
            or _node_label(tree, source_node_id)
        ),
        source_agent_id=_clean_text(getattr(plan, "source_agent_id", "")),
        plan_id=_clean_text(getattr(plan, "plan_id", "")),
        plan_kind=_clean_text(getattr(plan, "plan_kind", "")),
        plan_version=_clean_text(getattr(plan, "version", "")),
        parent_question_id=_clean_text(getattr(plan, "parent_question_id", "")),
        strategy_decision=_clean_text(getattr(plan, "strategy_decision", "")),
        preview_report_id=(
            _clean_text(getattr(preview_report, "preview_report_id", ""))
            if preview_report is not None
            else ""
        ),
        preview_built=(
            bool(preview_report.built)
            if preview_report is not None
            else False
        ),
        planned_question_count=int(
            getattr(plan, "planned_question_count", 0) or 0
        ),
        route_preview_report=preview_report,
        updated_registry=current_registry,
        registry_valid=registry_validation.is_valid,
        registry_state_count_before=len(current_registry.states_by_node_id),
        registry_state_count_after=len(current_registry.states_by_node_id),
        routes_questions=False,
        mutates_target_child_state=False,
        creates_pending_downhill_questions=False,
        message=message,
        warning_flags=[
            *list(warning_flags or []),
            *list(registry_validation.warning_flags),
        ],
        blocking_flags=[
            *list(blocking_flags),
            *list(registry_validation.blocking_flags),
        ],
    )


def validate_planned_child_question_routing_execution_inputs(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    plan: Optional[ObjectiveAgentDownhillPropagationPlan],
) -> list[str]:
    blockers: list[str] = []

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        blockers.append("missing_objective_tree")

    if registry is None:
        blockers.append("missing_objective_agent_registry")

    if plan is None:
        return blockers + ["missing_downhill_propagation_plan"]

    if plan.version != OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION:
        blockers.append("invalid_downhill_propagation_plan_version")

    if plan.built is not True:
        blockers.append("downhill_propagation_plan_not_built")

    if not list(getattr(plan, "planned_questions", []) or []):
        blockers.append("missing_planned_questions")

    return blockers


def execute_planned_child_question_routing_one_layer(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    plan: Optional[ObjectiveAgentDownhillPropagationPlan],
    execution_id: str = "",
    preview_report_id: str = "",
    routed_at: Optional[str] = None,
) -> tuple[
    ObjectiveAgentRegistry,
    ObjectiveAgentPlannedChildQuestionRoutingExecutionResult,
]:
    """
    Execute planned child-question routing for one source node only.

    This is the V5.23.4 bridge from preview to mutation:
    planned packets become pending downhill questions on immediate children.

    It does not run those children, answer those questions, recurse, create
    leaves, create RuntimeTasks, mutate RuntimeTopology, or change ObjectiveTree
    structure.
    """

    current_registry = registry or make_objective_agent_registry()
    registry_state_count_before = len(current_registry.states_by_node_id)

    input_blockers = validate_planned_child_question_routing_execution_inputs(
        tree=tree,
        registry=current_registry,
        plan=plan,
    )

    if input_blockers:
        result = _blocked_result(
            tree=tree,
            registry=current_registry,
            plan=plan,
            execution_id=execution_id,
            message="Cannot execute planned child-question routing: inputs are invalid.",
            blocking_flags=input_blockers,
        )
        return current_registry, result

    preview_report = build_planned_child_question_route_preview_report(
        tree=tree,
        plan=plan,
        preview_report_id=(
            _clean_text(preview_report_id)
            or f"route_preview_for_execution_{_clean_text(plan.plan_id)}"
        ),
    )

    if (
        not preview_report.built
        or preview_report.status
        != OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_STATUS_READY
    ):
        result = _blocked_result(
            tree=tree,
            registry=current_registry,
            plan=plan,
            execution_id=execution_id,
            preview_report=preview_report,
            message="Cannot execute planned child-question routing: preview is blocked.",
            warning_flags=list(preview_report.warning_flags),
            blocking_flags=(
                list(preview_report.blocking_flags)
                or ["route_preview_not_ready"]
            ),
        )
        return current_registry, result

    preview_by_planned_id = {
        preview.planned_question_id: preview
        for preview in preview_report.route_previews
    }

    route_records: list[ObjectiveAgentPlannedChildQuestionRouteExecutionRecord] = []
    routed_prerequisite_refs: list[str] = []

    for planned_question in list(plan.planned_questions or []):
        planned_question_id = _clean_text(planned_question.planned_question_id)
        preview = preview_by_planned_id.get(planned_question_id)
        packet = getattr(planned_question, "planned_packet", None)

        if preview is None or preview.would_route is not True or packet is None:
            blockers = []

            if preview is None:
                blockers.append("missing_route_preview")

            if preview is not None:
                blockers.extend(list(preview.blocking_flags))

            if packet is None:
                blockers.append("missing_planned_packet")

            route_records.append(
                ObjectiveAgentPlannedChildQuestionRouteExecutionRecord(
                    planned_question_id=planned_question_id,
                    route_attempted=False,
                    routed=False,
                    source_node_id=_clean_text(planned_question.source_node_id),
                    source_node_label=_clean_text(planned_question.source_node_label),
                    target_node_id=_clean_text(planned_question.target_node_id),
                    target_node_label=_clean_text(planned_question.target_node_label),
                    question_kind=_clean_text(planned_question.question_kind),
                    question_text=_clean_text(planned_question.question_text),
                    prerequisite_ref=f"planned_child_question:{planned_question_id}",
                    blocking_flags=blockers,
                )
            )
            continue

        current_registry, route_result = route_downhill_question_packet_to_target_agent(
            tree=tree,
            registry=current_registry,
            packet=packet,
            routed_at=routed_at,
        )

        prerequisite_ref = f"planned_child_question:{planned_question_id}:question:{route_result.question_id}"

        if route_result.routed:
            routed_prerequisite_refs.append(prerequisite_ref)

        route_records.append(
            ObjectiveAgentPlannedChildQuestionRouteExecutionRecord(
                planned_question_id=planned_question_id,
                route_attempted=True,
                routed=route_result.routed,
                source_node_id=route_result.source_node_id,
                source_node_label=route_result.source_node_label,
                target_node_id=route_result.target_node_id,
                target_node_label=route_result.target_node_label,
                question_id=route_result.question_id,
                question_kind=route_result.question_kind,
                question_text=route_result.question_text,
                prerequisite_ref=prerequisite_ref,
                target_agent_id=route_result.target_agent_id,
                target_state_updated=route_result.target_state_updated,
                target_pending_question_count=route_result.pending_question_count,
                question_already_pending=route_result.question_already_pending,
                route_result=route_result,
                warning_flags=list(route_result.warning_flags),
                blocking_flags=list(route_result.blocking_flags),
            )
        )

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    for record in route_records:
        warning_flags.extend(record.warning_flags)
        blocking_flags.extend(record.blocking_flags)

    attempted_count = len(
        [
            record
            for record in route_records
            if record.route_attempted
        ]
    )
    routed_count = len(
        [
            record
            for record in route_records
            if record.routed
        ]
    )
    already_pending_count = len(
        [
            record
            for record in route_records
            if record.question_already_pending
        ]
    )
    blocked_count = len(
        [
            record
            for record in route_records
            if not record.routed
        ]
    )

    registry_validation = validate_objective_agent_registry(current_registry)

    executed = bool(
        routed_count == len(route_records)
        and routed_count > 0
        and not blocking_flags
        and registry_validation.is_valid
    )

    result = ObjectiveAgentPlannedChildQuestionRoutingExecutionResult(
        version=OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_VERSION,
        executed=executed,
        execution_id=(
            _clean_text(execution_id)
            or f"planned_child_question_routing_{_clean_text(plan.plan_id)}"
        ),
        execution_kind=OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_KIND,
        status=(
            OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_STATUS_ROUTED
            if executed
            else OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_EXECUTION_STATUS_BLOCKED
        ),
        tree_id=_clean_text(plan.tree_id) or _tree_id(tree),
        source_node_id=_clean_text(plan.source_node_id),
        source_node_label=(
            _clean_text(plan.source_node_label)
            or _node_label(tree, plan.source_node_id)
        ),
        source_agent_id=_clean_text(plan.source_agent_id),
        plan_id=_clean_text(plan.plan_id),
        plan_kind=_clean_text(plan.plan_kind),
        plan_version=_clean_text(plan.version),
        parent_question_id=_clean_text(plan.parent_question_id),
        strategy_decision=_clean_text(plan.strategy_decision),
        preview_report_id=preview_report.preview_report_id,
        preview_built=preview_report.built,
        planned_question_count=int(plan.planned_question_count or 0),
        attempted_route_count=attempted_count,
        routed_route_count=routed_count,
        blocked_route_count=blocked_count,
        already_pending_count=already_pending_count,
        routed_prerequisite_refs=routed_prerequisite_refs,
        route_records=route_records,
        route_preview_report=preview_report,
        updated_registry=current_registry,
        registry_valid=registry_validation.is_valid,
        registry_state_count_before=registry_state_count_before,
        registry_state_count_after=len(current_registry.states_by_node_id),
        routes_questions=executed,
        mutates_target_child_state=executed,
        creates_pending_downhill_questions=executed,
        answers_child_questions=False,
        recursively_executes_children=False,
        creates_leaf_tasks=False,
        executes_leaf_tasks=False,
        builds_uphill_answer=False,
        consumes_uphill_answer_at_parent=False,
        mutates_objective_tree=False,
        mutates_runtime_topology=False,
        creates_runtime_tasks=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
        message=(
            f"Routed {routed_count} planned child question(s) one layer down."
            if executed
            else "Planned child-question routing did not fully execute."
        ),
        warning_flags=[
            *warning_flags,
            *list(registry_validation.warning_flags),
        ],
        blocking_flags=[
            *blocking_flags,
            *list(registry_validation.blocking_flags),
        ],
    )

    return current_registry, result


def format_planned_child_question_routing_execution_result(
    result: ObjectiveAgentPlannedChildQuestionRoutingExecutionResult,
) -> str:
    lines = [
        "PLANNED CHILD-QUESTION ROUTING EXECUTION",
        "=======================================",
        f"Version: {result.version}",
        f"Executed: {result.executed}",
        f"Status: {result.status}",
        f"Source: {result.source_node_label} [{result.source_node_id}]",
        f"Plan id: {result.plan_id}",
        f"Preview built: {result.preview_built}",
        f"Planned questions: {result.planned_question_count}",
        f"Attempted routes: {result.attempted_route_count}",
        f"Routed routes: {result.routed_route_count}",
        f"Blocked routes: {result.blocked_route_count}",
        f"Already pending: {result.already_pending_count}",
        f"Registry states: {result.registry_state_count_before} -> {result.registry_state_count_after}",
        "",
        "Execution boundary:",
        f"- Routes questions: {result.routes_questions}",
        f"- Mutates target child state: {result.mutates_target_child_state}",
        f"- Creates pending downhill questions: {result.creates_pending_downhill_questions}",
        f"- Answers child questions: {result.answers_child_questions}",
        f"- Recursively executes children: {result.recursively_executes_children}",
        f"- Creates leaf tasks: {result.creates_leaf_tasks}",
        f"- Executes leaf tasks: {result.executes_leaf_tasks}",
        f"- Builds uphill answer: {result.builds_uphill_answer}",
        f"- Mutates ObjectiveTree: {result.mutates_objective_tree}",
        f"- Mutates RuntimeTopology: {result.mutates_runtime_topology}",
        f"- Creates RuntimeTasks: {result.creates_runtime_tasks}",
    ]

    if result.routed_prerequisite_refs:
        lines.extend(["", "Routed prerequisite refs:"])
        lines.extend(f"- {ref}" for ref in result.routed_prerequisite_refs)

    if result.route_records:
        lines.extend(["", "Route records:"])

        for record in result.route_records:
            lines.append(
                f"- {record.source_node_label} -> {record.target_node_label}: "
                f"{record.question_id or record.planned_question_id}"
            )
            lines.append(f"  Routed: {record.routed}")
            lines.append(f"  Already pending: {record.question_already_pending}")
            lines.append(f"  Pending count at target: {record.target_pending_question_count}")

            if record.blocking_flags:
                lines.append(
                    "  Blocking flags: "
                    + ", ".join(record.blocking_flags)
                )

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    if result.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    return "\n".join(lines).strip()


def objective_agent_child_question_route_execution_boundary_summary() -> list[str]:
    return [
        "V5.23.4 executes planned child-question routing one layer down.",
        "It requires a V5.23.3 route preview before routing.",
        "It routes planned downhill question packets to immediate child agents.",
        "It creates pending downhill question records on target child states.",
        "It records routed prerequisite refs.",
        "It does not answer child questions.",
        "It does not recursively execute child agents.",
        "It does not create leaf tasks.",
        "It does not execute leaf tasks.",
        "It does not build uphill answer packets.",
        "It does not consume answers at a parent.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
        f"It uses router version: {OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION}.",
    ]