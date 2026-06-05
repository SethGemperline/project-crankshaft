from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_downhill_propagation_plan import (
    OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION,
    ObjectiveAgentDownhillPropagationPlan,
    ObjectiveAgentPlannedDownhillChildQuestion,
)
from objective_agent_downhill_question_router import (
    validate_downhill_question_packet_for_routing,
)


# ============================================================
# PROJECT CRANKSHAFT V5.23.3
# PLANNED CHILD-QUESTION ROUTE PREVIEW
# ============================================================
#
# What this module does:
# - Reads a V5.22.2 downhill propagation plan.
# - Previews which planned child questions would be routed.
# - Validates that each planned question still targets an immediate child.
# - Reports planned packet / target / blocking state before mutation.
#
# Boundary:
# - Preview only.
# - No question routing.
# - No target child state mutation.
# - No pending downhill question records are created.
# - No child answer generation.
# - No leaf task creation.
# - No leaf task execution.
# - No answer packet creation.
# - No parent answer consumption.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No live Ollama/provider call.
# - No Judgment routing/control.


OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_VERSION = (
    "v5_23_3_planned_child_question_route_preview"
)

OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_STATUS_READY = (
    "planned_child_question_route_preview_ready"
)
OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_STATUS_BLOCKED = (
    "planned_child_question_route_preview_blocked"
)

OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_KIND = (
    "planned_child_question_route_preview"
)


@dataclass(frozen=True)
class ObjectiveAgentPlannedChildQuestionRoutePreview:
    preview_id: str

    planned_question_id: str
    source_node_id: str
    source_node_label: str
    target_node_id: str
    target_node_label: str

    question_kind: str
    question_text: str

    parent_question_id: str = ""
    parent_source_node_id: str = ""
    parent_source_node_label: str = ""

    planned_packet_present: bool = False
    planned_packet_valid_for_routing: bool = False
    target_is_current_immediate_child: bool = False

    would_route: bool = False
    would_create_pending_downhill_question: bool = False
    expected_answer_direction: str = "uphill"

    route_execution_deferred: bool = True

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentChildQuestionRoutePreviewReport:
    version: str
    built: bool

    preview_report_id: str
    preview_kind: str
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

    planned_question_count: int = 0
    previewed_route_count: int = 0
    blocked_route_count: int = 0

    route_previews: list[ObjectiveAgentPlannedChildQuestionRoutePreview] = field(
        default_factory=list
    )

    # V5.23.3 must remain preview-only.
    routes_questions: bool = False
    mutates_target_child_state: bool = False
    creates_pending_downhill_questions: bool = False
    mutates_objective_tree: bool = False
    mutates_runtime_topology: bool = False
    creates_runtime_tasks: bool = False
    recursive_execution_started: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["route_previews"] = [
            preview.to_dict()
            for preview in self.route_previews
        ]
        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _child_ids(tree: Any, source_node_id: str) -> list[str]:
    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return []

    cleaned_source_id = _clean_text(source_node_id)

    if cleaned_source_id not in tree.nodes_by_id:
        return []

    node = tree.get_node(cleaned_source_id)
    return list(getattr(node, "child_objective_node_ids", []) or [])


def _node_label(tree: Any, node_id: str) -> str:
    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ""

    cleaned_node_id = _clean_text(node_id)

    if cleaned_node_id not in tree.nodes_by_id:
        return ""

    node = tree.get_node(cleaned_node_id)
    return _clean_text(getattr(node, "label", "")) or cleaned_node_id


def validate_downhill_propagation_plan_for_route_preview(
    *,
    tree: Any,
    plan: Optional[ObjectiveAgentDownhillPropagationPlan],
) -> list[str]:
    blockers: list[str] = []

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        blockers.append("missing_objective_tree")

    if plan is None:
        return blockers + ["missing_downhill_propagation_plan"]

    if plan.version != OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION:
        blockers.append("invalid_downhill_propagation_plan_version")

    if plan.built is not True:
        blockers.append("downhill_propagation_plan_not_built")

    if not _clean_text(plan.source_node_id):
        blockers.append("missing_source_node_id")

    if tree is not None and isinstance(getattr(tree, "nodes_by_id", None), dict):
        if _clean_text(plan.source_node_id) not in tree.nodes_by_id:
            blockers.append("source_node_missing")

    if not list(getattr(plan, "planned_questions", []) or []):
        blockers.append("missing_planned_questions")

    return blockers


def build_planned_child_question_route_preview(
    *,
    tree: Any,
    plan: ObjectiveAgentDownhillPropagationPlan,
    planned_question: ObjectiveAgentPlannedDownhillChildQuestion,
) -> ObjectiveAgentPlannedChildQuestionRoutePreview:
    packet = getattr(planned_question, "planned_packet", None)
    packet_blockers = validate_downhill_question_packet_for_routing(packet)

    child_ids = _child_ids(tree, plan.source_node_id)
    target_node_id = _clean_text(planned_question.target_node_id)

    target_is_current_immediate_child = target_node_id in child_ids

    blocking_flags = list(getattr(planned_question, "blocking_flags", []) or [])
    warning_flags = list(getattr(planned_question, "warning_flags", []) or [])

    blocking_flags.extend(packet_blockers)

    if not target_is_current_immediate_child:
        blocking_flags.append("target_not_current_immediate_child")

    planned_packet_present = packet is not None
    planned_packet_valid_for_routing = bool(not packet_blockers)
    would_route = bool(
        planned_packet_present
        and planned_packet_valid_for_routing
        and target_is_current_immediate_child
        and not blocking_flags
    )

    return ObjectiveAgentPlannedChildQuestionRoutePreview(
        preview_id=f"route_preview_{_clean_text(planned_question.planned_question_id)}",
        planned_question_id=_clean_text(planned_question.planned_question_id),
        source_node_id=_clean_text(planned_question.source_node_id),
        source_node_label=(
            _clean_text(planned_question.source_node_label)
            or _node_label(tree, planned_question.source_node_id)
        ),
        target_node_id=target_node_id,
        target_node_label=(
            _clean_text(planned_question.target_node_label)
            or _node_label(tree, target_node_id)
        ),
        question_kind=_clean_text(planned_question.question_kind),
        question_text=_clean_text(planned_question.question_text),
        parent_question_id=_clean_text(planned_question.parent_question_id),
        parent_source_node_id=_clean_text(planned_question.parent_source_node_id),
        parent_source_node_label=_clean_text(planned_question.parent_source_node_label),
        planned_packet_present=planned_packet_present,
        planned_packet_valid_for_routing=planned_packet_valid_for_routing,
        target_is_current_immediate_child=target_is_current_immediate_child,
        would_route=would_route,
        would_create_pending_downhill_question=would_route,
        expected_answer_direction=_clean_text(
            getattr(packet, "expected_answer_direction", "")
        )
        or "uphill",
        route_execution_deferred=True,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def build_planned_child_question_route_preview_report(
    *,
    tree: Any,
    plan: Optional[ObjectiveAgentDownhillPropagationPlan],
    preview_report_id: str = "",
) -> ObjectiveAgentChildQuestionRoutePreviewReport:
    plan_blockers = validate_downhill_propagation_plan_for_route_preview(
        tree=tree,
        plan=plan,
    )

    if plan is None:
        return ObjectiveAgentChildQuestionRoutePreviewReport(
            version=OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_VERSION,
            built=False,
            preview_report_id=_clean_text(preview_report_id) or "child_question_route_preview_missing_plan",
            preview_kind=OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_KIND,
            status=OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_STATUS_BLOCKED,
            tree_id=_tree_id(tree),
            source_node_id="",
            source_node_label="",
            message="Cannot preview planned child-question routing: plan is missing.",
            blocking_flags=plan_blockers,
        )

    route_previews: list[ObjectiveAgentPlannedChildQuestionRoutePreview] = []

    if not plan_blockers:
        for planned_question in list(plan.planned_questions or []):
            route_previews.append(
                build_planned_child_question_route_preview(
                    tree=tree,
                    plan=plan,
                    planned_question=planned_question,
                )
            )

    preview_blockers: list[str] = list(plan_blockers)
    preview_warnings: list[str] = list(getattr(plan, "warning_flags", []) or [])

    for preview in route_previews:
        preview_warnings.extend(preview.warning_flags)
        preview_blockers.extend(preview.blocking_flags)

    blocked_route_count = len(
        [
            preview
            for preview in route_previews
            if not preview.would_route
        ]
    )
    previewed_route_count = len(
        [
            preview
            for preview in route_previews
            if preview.would_route
        ]
    )

    built = bool(not preview_blockers and route_previews)

    return ObjectiveAgentChildQuestionRoutePreviewReport(
        version=OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_VERSION,
        built=built,
        preview_report_id=(
            _clean_text(preview_report_id)
            or f"child_question_route_preview_{_clean_text(plan.plan_id)}"
        ),
        preview_kind=OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_KIND,
        status=(
            OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_STATUS_READY
            if built
            else OBJECTIVE_AGENT_CHILD_QUESTION_ROUTE_PREVIEW_STATUS_BLOCKED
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
        planned_question_count=int(getattr(plan, "planned_question_count", 0) or 0),
        previewed_route_count=previewed_route_count,
        blocked_route_count=blocked_route_count,
        route_previews=route_previews,
        routes_questions=False,
        mutates_target_child_state=False,
        creates_pending_downhill_questions=False,
        mutates_objective_tree=False,
        mutates_runtime_topology=False,
        creates_runtime_tasks=False,
        recursive_execution_started=False,
        message=(
            f"Previewed {previewed_route_count} planned child-question route(s)."
            if built
            else "Planned child-question route preview was blocked."
        ),
        warning_flags=preview_warnings,
        blocking_flags=preview_blockers,
    )


def format_planned_child_question_route_preview_report(
    report: ObjectiveAgentChildQuestionRoutePreviewReport,
) -> str:
    lines = [
        "PLANNED CHILD-QUESTION ROUTE PREVIEW",
        "====================================",
        f"Version: {report.version}",
        f"Built: {report.built}",
        f"Status: {report.status}",
        f"Source: {report.source_node_label} [{report.source_node_id}]",
        f"Plan id: {report.plan_id}",
        f"Parent question id: {report.parent_question_id}",
        f"Strategy decision: {report.strategy_decision}",
        f"Planned questions: {report.planned_question_count}",
        f"Previewed routes: {report.previewed_route_count}",
        f"Blocked routes: {report.blocked_route_count}",
        "",
        "Execution boundary:",
        f"- Routes questions now: {report.routes_questions}",
        f"- Mutates target child state: {report.mutates_target_child_state}",
        f"- Creates pending downhill questions: {report.creates_pending_downhill_questions}",
        f"- Mutates ObjectiveTree: {report.mutates_objective_tree}",
        f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
        f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
        f"- Recursive execution started: {report.recursive_execution_started}",
    ]

    if report.route_previews:
        lines.extend(["", "Route previews:"])

        for preview in report.route_previews:
            lines.append(
                f"- {preview.source_node_label} -> {preview.target_node_label}: "
                f"{preview.planned_question_id}"
            )
            lines.append(f"  Would route: {preview.would_route}")
            lines.append(f"  Question: {preview.question_text}")

            if preview.blocking_flags:
                lines.append(
                    "  Blocking flags: "
                    + ", ".join(preview.blocking_flags)
                )

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()


def objective_agent_child_question_route_preview_boundary_summary() -> list[str]:
    return [
        "V5.23.3 previews planned child-question routing.",
        "It reads V5.22.2 downhill propagation plans.",
        "It reports which immediate child questions would be routed.",
        "It validates planned packets before routing.",
        "It does not route planned child questions.",
        "It does not mutate target child ObjectiveAgent state.",
        "It does not create pending downhill question records.",
        "It does not generate child answers.",
        "It does not create leaf tasks.",
        "It does not execute leaf tasks.",
        "It does not build uphill answer packets.",
        "It does not consume answers at a parent.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
    ]