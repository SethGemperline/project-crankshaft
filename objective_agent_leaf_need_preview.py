from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_leaf_need_plan import (
    OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION,
    ObjectiveAgentLeafNeedPlan,
    ObjectiveAgentPlannedLeafNeed,
)


# ============================================================
# PROJECT CRANKSHAFT V5.23.5
# PLANNED LEAF NEED PREVIEW
# ============================================================
#
# What this module does:
# - Reads a V5.22.3 leaf need plan.
# - Previews the pending leaf task records that would be created.
# - Preserves direct ownership: the planned leaf belongs to the source agent.
# - Reports leaf label, instruction, expected artifact kind, and owner.
#
# Boundary:
# - Preview only.
# - No real ObjectiveAgentLeafTask records are created.
# - No leaf task registry mutation.
# - No agent state leaf refs are attached.
# - No leaf execution.
# - No leaf result artifact creation.
# - No leaf consumption.
# - No child question routing.
# - No answer packet creation.
# - No parent answer consumption.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No live Ollama/provider call.
# - No Judgment routing/control.


OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_VERSION = (
    "v5_23_5_planned_leaf_need_preview"
)

OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_STATUS_READY = "planned_leaf_need_preview_ready"
OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_STATUS_BLOCKED = "planned_leaf_need_preview_blocked"

OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_KIND = "planned_leaf_need_preview"

OBJECTIVE_AGENT_LEAF_PREVIEW_RECORD_KIND = "pending_leaf_task_preview"


@dataclass(frozen=True)
class ObjectiveAgentPlannedLeafNeedPreview:
    preview_leaf_id: str
    preview_record_kind: str

    planned_leaf_id: str

    owner_agent_id: str
    owner_node_id: str
    owner_node_label: str

    leaf_label: str
    leaf_instruction: str
    expected_artifact_type: str

    parent_question_id: str = ""
    parent_source_node_id: str = ""
    parent_source_node_label: str = ""

    source_plan_id: str = ""
    source_plan_kind: str = ""

    would_create_pending_leaf_record: bool = False
    would_attach_leaf_ref_to_owner_agent: bool = False

    preview_status: str = OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_STATUS_READY
    realization_deferred: bool = True

    direct_owner_only: bool = True
    parent_must_not_consume_raw_leaf: bool = True
    objective_tree_node_would_be_created: bool = False
    runtime_task_would_be_created: bool = False

    reason: str = ""
    requested_output: str = ""
    context_summary: str = ""
    expected_result_direction: str = "local_then_uphill"
    artifact_required_for_answer: bool = True

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentLeafNeedPreviewReport:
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

    planned_leaf_need_count: int = 0
    previewed_leaf_count: int = 0
    blocked_leaf_preview_count: int = 0

    leaf_previews: list[ObjectiveAgentPlannedLeafNeedPreview] = field(
        default_factory=list
    )

    # V5.23.5 must remain preview-only.
    realizes_leaf_tasks: bool = False
    creates_leaf_task_records: bool = False
    mutates_leaf_task_registry: bool = False
    attaches_leaf_refs_to_agent_state: bool = False
    executes_leaf_tasks: bool = False
    creates_leaf_result_artifacts: bool = False
    consumes_leaf_results: bool = False

    routes_child_questions: bool = False
    builds_uphill_answer: bool = False
    consumes_uphill_answer_at_parent: bool = False

    mutates_objective_tree: bool = False
    mutates_runtime_topology: bool = False
    creates_runtime_tasks: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    judgment_control_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["leaf_previews"] = [
            preview.to_dict()
            for preview in self.leaf_previews
        ]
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


def validate_leaf_need_plan_for_preview(
    *,
    tree: Any = None,
    plan: Optional[ObjectiveAgentLeafNeedPlan],
) -> list[str]:
    blockers: list[str] = []

    if plan is None:
        return ["missing_leaf_need_plan"]

    if plan.version != OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION:
        blockers.append("invalid_leaf_need_plan_version")

    if plan.built is not True:
        blockers.append("leaf_need_plan_not_built")

    if not _clean_text(plan.source_node_id):
        blockers.append("missing_source_node_id")

    if tree is not None and isinstance(getattr(tree, "nodes_by_id", None), dict):
        if _clean_text(plan.source_node_id) not in tree.nodes_by_id:
            blockers.append("source_node_missing")

    if not _clean_text(plan.source_agent_id):
        blockers.append("missing_source_agent_id")

    if not list(getattr(plan, "planned_leaf_needs", []) or []):
        blockers.append("missing_planned_leaf_needs")

    return blockers


def build_planned_leaf_need_preview(
    *,
    plan: ObjectiveAgentLeafNeedPlan,
    planned_leaf_need: ObjectiveAgentPlannedLeafNeed,
) -> ObjectiveAgentPlannedLeafNeedPreview:
    planned_leaf_id = _clean_text(planned_leaf_need.planned_leaf_id)

    warning_flags = list(getattr(planned_leaf_need, "warning_flags", []) or [])
    blocking_flags = list(getattr(planned_leaf_need, "blocking_flags", []) or [])

    leaf_summary = _clean_text(planned_leaf_need.leaf_summary)
    leaf_instruction = _clean_text(planned_leaf_need.leaf_instruction)
    expected_artifact_kind = _clean_text(planned_leaf_need.expected_artifact_kind)

    if not planned_leaf_id:
        blocking_flags.append("missing_planned_leaf_id")

    if not leaf_instruction:
        blocking_flags.append("missing_leaf_instruction")

    if not expected_artifact_kind:
        blocking_flags.append("missing_expected_artifact_kind")

    would_create = not blocking_flags

    return ObjectiveAgentPlannedLeafNeedPreview(
        preview_leaf_id=f"leaf_need_preview_{planned_leaf_id or 'missing_leaf'}",
        preview_record_kind=OBJECTIVE_AGENT_LEAF_PREVIEW_RECORD_KIND,
        planned_leaf_id=planned_leaf_id,
        owner_agent_id=_clean_text(plan.source_agent_id),
        owner_node_id=_clean_text(plan.source_node_id),
        owner_node_label=_clean_text(plan.source_node_label),
        leaf_label=leaf_summary or f"Leaf need for {planned_leaf_id}",
        leaf_instruction=leaf_instruction,
        expected_artifact_type=expected_artifact_kind or "local_question_support_artifact",
        parent_question_id=_clean_text(planned_leaf_need.parent_question_id),
        parent_source_node_id=_clean_text(planned_leaf_need.parent_source_node_id),
        parent_source_node_label=_clean_text(planned_leaf_need.parent_source_node_label),
        source_plan_id=_clean_text(plan.plan_id),
        source_plan_kind=_clean_text(plan.plan_kind),
        would_create_pending_leaf_record=would_create,
        would_attach_leaf_ref_to_owner_agent=would_create,
        preview_status=(
            OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_STATUS_READY
            if would_create
            else OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_STATUS_BLOCKED
        ),
        realization_deferred=True,
        direct_owner_only=True,
        parent_must_not_consume_raw_leaf=True,
        objective_tree_node_would_be_created=False,
        runtime_task_would_be_created=False,
        reason=_clean_text(planned_leaf_need.reason),
        requested_output=_clean_text(planned_leaf_need.requested_output),
        context_summary=_clean_text(planned_leaf_need.context_summary),
        expected_result_direction=(
            _clean_text(planned_leaf_need.expected_result_direction)
            or "local_then_uphill"
        ),
        artifact_required_for_answer=bool(
            planned_leaf_need.artifact_required_for_answer
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def build_leaf_need_preview_report(
    *,
    tree: Any = None,
    plan: Optional[ObjectiveAgentLeafNeedPlan],
    preview_report_id: str = "",
) -> ObjectiveAgentLeafNeedPreviewReport:
    plan_blockers = validate_leaf_need_plan_for_preview(
        tree=tree,
        plan=plan,
    )

    if plan is None:
        return ObjectiveAgentLeafNeedPreviewReport(
            version=OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_VERSION,
            built=False,
            preview_report_id=(
                _clean_text(preview_report_id)
                or "leaf_need_preview_missing_plan"
            ),
            preview_kind=OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_KIND,
            status=OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_STATUS_BLOCKED,
            tree_id=_tree_id(tree),
            source_node_id="",
            source_node_label="",
            message="Cannot preview planned leaf needs: plan is missing.",
            blocking_flags=plan_blockers,
        )

    leaf_previews: list[ObjectiveAgentPlannedLeafNeedPreview] = []

    if not plan_blockers:
        for planned_leaf_need in list(plan.planned_leaf_needs or []):
            leaf_previews.append(
                build_planned_leaf_need_preview(
                    plan=plan,
                    planned_leaf_need=planned_leaf_need,
                )
            )

    preview_blockers: list[str] = list(plan_blockers)
    preview_warnings: list[str] = list(getattr(plan, "warning_flags", []) or [])

    for preview in leaf_previews:
        preview_warnings.extend(preview.warning_flags)
        preview_blockers.extend(preview.blocking_flags)

    previewed_leaf_count = len(
        [
            preview
            for preview in leaf_previews
            if preview.would_create_pending_leaf_record
        ]
    )
    blocked_leaf_preview_count = len(
        [
            preview
            for preview in leaf_previews
            if not preview.would_create_pending_leaf_record
        ]
    )

    built = bool(not preview_blockers and leaf_previews)

    return ObjectiveAgentLeafNeedPreviewReport(
        version=OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_VERSION,
        built=built,
        preview_report_id=(
            _clean_text(preview_report_id)
            or f"leaf_need_preview_{_clean_text(plan.plan_id)}"
        ),
        preview_kind=OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_KIND,
        status=(
            OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_STATUS_READY
            if built
            else OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_STATUS_BLOCKED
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
        planned_leaf_need_count=int(getattr(plan, "planned_leaf_count", 0) or 0),
        previewed_leaf_count=previewed_leaf_count,
        blocked_leaf_preview_count=blocked_leaf_preview_count,
        leaf_previews=leaf_previews,
        realizes_leaf_tasks=False,
        creates_leaf_task_records=False,
        mutates_leaf_task_registry=False,
        attaches_leaf_refs_to_agent_state=False,
        executes_leaf_tasks=False,
        creates_leaf_result_artifacts=False,
        consumes_leaf_results=False,
        routes_child_questions=False,
        builds_uphill_answer=False,
        consumes_uphill_answer_at_parent=False,
        mutates_objective_tree=False,
        mutates_runtime_topology=False,
        creates_runtime_tasks=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
        message=(
            f"Previewed {previewed_leaf_count} planned leaf need(s)."
            if built
            else "Planned leaf need preview was blocked."
        ),
        warning_flags=preview_warnings,
        blocking_flags=preview_blockers,
    )


def format_leaf_need_preview_report(
    report: ObjectiveAgentLeafNeedPreviewReport,
) -> str:
    lines = [
        "PLANNED LEAF NEED PREVIEW",
        "=========================",
        f"Version: {report.version}",
        f"Built: {report.built}",
        f"Status: {report.status}",
        f"Source: {report.source_node_label} [{report.source_node_id}]",
        f"Owner agent: {report.source_agent_id}",
        f"Plan id: {report.plan_id}",
        f"Parent question id: {report.parent_question_id}",
        f"Strategy decision: {report.strategy_decision}",
        f"Planned leaf needs: {report.planned_leaf_need_count}",
        f"Previewed leaf records: {report.previewed_leaf_count}",
        f"Blocked leaf previews: {report.blocked_leaf_preview_count}",
        "",
        "Execution boundary:",
        f"- Realizes leaf tasks: {report.realizes_leaf_tasks}",
        f"- Creates leaf task records: {report.creates_leaf_task_records}",
        f"- Mutates leaf task registry: {report.mutates_leaf_task_registry}",
        f"- Attaches leaf refs to agent state: {report.attaches_leaf_refs_to_agent_state}",
        f"- Executes leaf tasks: {report.executes_leaf_tasks}",
        f"- Creates leaf result artifacts: {report.creates_leaf_result_artifacts}",
        f"- Consumes leaf results: {report.consumes_leaf_results}",
        f"- Routes child questions: {report.routes_child_questions}",
        f"- Builds uphill answer: {report.builds_uphill_answer}",
        f"- Mutates ObjectiveTree: {report.mutates_objective_tree}",
        f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
        f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
        f"- Recursive execution started: {report.recursive_execution_started}",
    ]

    if report.leaf_previews:
        lines.extend(["", "Leaf previews:"])

        for preview in report.leaf_previews:
            lines.append(
                f"- {preview.leaf_label} [{preview.planned_leaf_id}]"
            )
            lines.append(f"  Owner: {preview.owner_node_label} / {preview.owner_agent_id}")
            lines.append(f"  Would create pending leaf: {preview.would_create_pending_leaf_record}")
            lines.append(f"  Instruction: {preview.leaf_instruction}")

            if preview.blocking_flags:
                lines.append(
                    "  Blocking flags: "
                    + ", ".join(preview.blocking_flags)
                )

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()


def objective_agent_leaf_need_preview_boundary_summary() -> list[str]:
    return [
        "V5.23.5 previews planned leaf needs.",
        "It reads V5.22.3 leaf need plans.",
        "It reports which pending leaf task records would be created.",
        "It preserves direct ownership: a leaf belongs to the agent that planned it.",
        "It does not create real ObjectiveAgentLeafTask records.",
        "It does not mutate the leaf task registry.",
        "It does not attach leaf refs to ObjectiveAgent state.",
        "It does not execute leaf tasks.",
        "It does not create leaf result artifacts.",
        "It does not consume leaf results.",
        "It does not route child questions.",
        "It does not build uphill answer packets.",
        "It does not consume answers at a parent.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
    ]