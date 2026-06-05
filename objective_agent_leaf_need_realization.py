from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_leaf_need_plan import (
    OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION,
    ObjectiveAgentLeafNeedPlan,
)
from objective_agent_leaf_need_preview import (
    OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_STATUS_READY,
    ObjectiveAgentLeafNeedPreviewReport,
    build_leaf_need_preview_report,
)
from objective_agent_leaf_request_bridge import (
    OBJECTIVE_AGENT_LEAF_REQUEST_BRIDGE_VERSION,
    ObjectiveAgentRealizedLeafRequest,
    realize_leaf_request_drafts_for_agent_state,
)
from objective_agent_leaf_task import (
    ObjectiveAgentLeafTaskRegistry,
    make_objective_agent_leaf_task_registry,
    validate_objective_agent_leaf_task_registry,
)
from objective_agent_provider_contract import ObjectiveAgentLeafRequestDraft
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    refresh_objective_agent_node_metadata_from_registry,
    update_objective_agent_state_in_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.23.6
# REALIZE PLANNED LEAF NEEDS
# ============================================================
#
# What this module does:
# - Takes a V5.22.3 leaf need plan.
# - Requires a V5.23.5 leaf need preview before mutation.
# - Converts planned leaf needs into real pending ObjectiveAgentLeafTask records.
# - Registers leaf tasks in the leaf task registry.
# - Attaches leaf task refs to the direct owning ObjectiveAgent state.
#
# Boundary:
# - Leaf realization only.
# - Creates pending/direct ObjectiveAgentLeafTask records.
# - Mutates the leaf task registry.
# - Mutates the owning ObjectiveAgent state by attaching leaf refs.
# - Refreshes lightweight ObjectiveTree node metadata for the owning agent.
# - Does not execute leaf tasks.
# - Does not create leaf result artifacts.
# - Does not consume leaf results.
# - Does not route child questions.
# - Does not build uphill answer packets.
# - Does not consume answers at a parent.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.


OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_VERSION = (
    "v5_23_6_realize_planned_leaf_needs"
)

OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_STATUS_REALIZED = (
    "planned_leaf_needs_realized"
)
OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_STATUS_BLOCKED = (
    "planned_leaf_need_realization_blocked"
)

OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_KIND = "planned_leaf_need_realization"


@dataclass(frozen=True)
class ObjectiveAgentPlannedLeafNeedRealizationRecord:
    planned_leaf_id: str
    realization_attempted: bool
    realized: bool

    owner_agent_id: str
    owner_node_id: str
    owner_node_label: str

    draft_label: str = ""
    draft_instruction: str = ""
    draft_expected_artifact_type: str = ""
    draft_reason: str = ""

    leaf_task_id: str = ""
    leaf_registered: bool = False
    leaf_ref_attached: bool = False

    bridge_record: Optional[ObjectiveAgentRealizedLeafRequest] = None

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.bridge_record is not None:
            payload["bridge_record"] = self.bridge_record.to_dict()

        return payload


@dataclass(frozen=True)
class ObjectiveAgentPlannedLeafNeedRealizationResult:
    version: str
    realized: bool

    realization_id: str
    realization_kind: str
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

    planned_leaf_need_count: int = 0
    attempted_leaf_count: int = 0
    realized_leaf_count: int = 0
    blocked_leaf_count: int = 0

    created_leaf_task_ids: list[str] = field(default_factory=list)
    realization_records: list[ObjectiveAgentPlannedLeafNeedRealizationRecord] = field(
        default_factory=list
    )

    preview_report: Optional[ObjectiveAgentLeafNeedPreviewReport] = None
    updated_agent_registry: Optional[ObjectiveAgentRegistry] = None
    updated_leaf_registry: Optional[ObjectiveAgentLeafTaskRegistry] = None

    agent_registry_valid: bool = False
    leaf_registry_valid: bool = False

    agent_registry_state_count_before: int = 0
    agent_registry_state_count_after: int = 0
    leaf_registry_task_count_before: int = 0
    leaf_registry_task_count_after: int = 0

    owner_leaf_ref_count_before: int = 0
    owner_leaf_ref_count_after: int = 0

    node_metadata_refreshed: bool = False

    # V5.23.6 intended mutations.
    realizes_leaf_tasks: bool = False
    creates_leaf_task_records: bool = False
    mutates_leaf_task_registry: bool = False
    attaches_leaf_refs_to_agent_state: bool = False

    # Protected boundaries.
    executes_leaf_tasks: bool = False
    creates_leaf_result_artifacts: bool = False
    consumes_leaf_results: bool = False
    routes_child_questions: bool = False
    builds_uphill_answer: bool = False
    consumes_uphill_answer_at_parent: bool = False
    mutates_runtime_topology: bool = False
    creates_runtime_tasks: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    judgment_control_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        payload["realization_records"] = [
            record.to_dict()
            for record in self.realization_records
        ]

        if self.preview_report is not None:
            payload["preview_report"] = self.preview_report.to_dict()

        if self.updated_agent_registry is not None:
            payload["updated_agent_registry"] = self.updated_agent_registry.to_dict()

        if self.updated_leaf_registry is not None:
            payload["updated_leaf_registry"] = self.updated_leaf_registry.to_dict()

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


def _leaf_registry_count(leaf_registry: Optional[ObjectiveAgentLeafTaskRegistry]) -> int:
    if leaf_registry is None:
        return 0

    return len(leaf_registry.leaf_tasks_by_id)


def validate_planned_leaf_need_realization_inputs(
    *,
    tree: Any,
    agent_registry: Optional[ObjectiveAgentRegistry],
    leaf_registry: Optional[ObjectiveAgentLeafTaskRegistry],
    plan: Optional[ObjectiveAgentLeafNeedPlan],
) -> list[str]:
    blockers: list[str] = []

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        blockers.append("missing_objective_tree")

    if agent_registry is None:
        blockers.append("missing_objective_agent_registry")

    if leaf_registry is None:
        blockers.append("missing_leaf_task_registry")

    if plan is None:
        return blockers + ["missing_leaf_need_plan"]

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


def _draft_from_preview(preview: Any) -> ObjectiveAgentLeafRequestDraft:
    return ObjectiveAgentLeafRequestDraft(
        label=_clean_text(preview.leaf_label),
        instruction=_clean_text(preview.leaf_instruction),
        expected_artifact_type=_clean_text(preview.expected_artifact_type),
        reason=_clean_text(preview.reason),
        priority="normal",
        must_be_direct_agent_owned=True,
    )


def _blocked_result(
    *,
    tree: Any = None,
    agent_registry: Optional[ObjectiveAgentRegistry] = None,
    leaf_registry: Optional[ObjectiveAgentLeafTaskRegistry] = None,
    plan: Optional[ObjectiveAgentLeafNeedPlan] = None,
    preview_report: Optional[ObjectiveAgentLeafNeedPreviewReport] = None,
    realization_id: str = "",
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentPlannedLeafNeedRealizationResult:
    current_agent_registry = agent_registry or make_objective_agent_registry()
    current_leaf_registry = leaf_registry or make_objective_agent_leaf_task_registry()

    source_node_id = _clean_text(getattr(plan, "source_node_id", ""))

    agent_registry_validation = validate_objective_agent_registry(current_agent_registry)
    leaf_registry_validation = validate_objective_agent_leaf_task_registry(
        current_leaf_registry
    )

    owner_state = (
        get_objective_agent_state_for_node(
            current_agent_registry,
            source_node_id,
        )
        if source_node_id
        else None
    )

    owner_leaf_ref_count = (
        len(owner_state.leaf_task_refs)
        if owner_state is not None
        else 0
    )

    return ObjectiveAgentPlannedLeafNeedRealizationResult(
        version=OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_VERSION,
        realized=False,
        realization_id=(
            _clean_text(realization_id)
            or f"planned_leaf_need_realization_blocked_{_clean_text(getattr(plan, 'plan_id', 'missing_plan'))}"
        ),
        realization_kind=OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_KIND,
        status=OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_STATUS_BLOCKED,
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
            _clean_text(preview_report.preview_report_id)
            if preview_report is not None
            else ""
        ),
        preview_built=bool(preview_report.built) if preview_report is not None else False,
        planned_leaf_need_count=int(getattr(plan, "planned_leaf_count", 0) or 0),
        preview_report=preview_report,
        updated_agent_registry=current_agent_registry,
        updated_leaf_registry=current_leaf_registry,
        agent_registry_valid=agent_registry_validation.is_valid,
        leaf_registry_valid=leaf_registry_validation.is_valid,
        agent_registry_state_count_before=len(current_agent_registry.states_by_node_id),
        agent_registry_state_count_after=len(current_agent_registry.states_by_node_id),
        leaf_registry_task_count_before=_leaf_registry_count(current_leaf_registry),
        leaf_registry_task_count_after=_leaf_registry_count(current_leaf_registry),
        owner_leaf_ref_count_before=owner_leaf_ref_count,
        owner_leaf_ref_count_after=owner_leaf_ref_count,
        message=message,
        warning_flags=[
            *list(warning_flags or []),
            *list(agent_registry_validation.warning_flags),
            *list(leaf_registry_validation.warning_flags),
        ],
        blocking_flags=[
            *list(blocking_flags),
            *list(agent_registry_validation.blocking_flags),
            *list(leaf_registry_validation.blocking_flags),
        ],
    )


def realize_planned_leaf_needs_one_layer(
    *,
    tree: Any,
    agent_registry: Optional[ObjectiveAgentRegistry],
    leaf_registry: Optional[ObjectiveAgentLeafTaskRegistry],
    plan: Optional[ObjectiveAgentLeafNeedPlan],
    realization_id: str = "",
    preview_report_id: str = "",
    created_at: Optional[str] = None,
    refreshed_at: Optional[str] = None,
) -> tuple[
    ObjectiveAgentRegistry,
    ObjectiveAgentLeafTaskRegistry,
    ObjectiveAgentPlannedLeafNeedRealizationResult,
]:
    """
    Realize planned V5.22.3 leaf needs into real direct ObjectiveAgentLeafTask
    records owned by the source agent.

    This creates pending/proposed leaf task records and attaches refs to the
    owning agent state. It does not execute or consume the leaves.
    """

    current_agent_registry = agent_registry or make_objective_agent_registry()
    current_leaf_registry = leaf_registry or make_objective_agent_leaf_task_registry()

    agent_registry_state_count_before = len(current_agent_registry.states_by_node_id)
    leaf_registry_task_count_before = _leaf_registry_count(current_leaf_registry)

    input_blockers = validate_planned_leaf_need_realization_inputs(
        tree=tree,
        agent_registry=current_agent_registry,
        leaf_registry=current_leaf_registry,
        plan=plan,
    )

    if input_blockers:
        result = _blocked_result(
            tree=tree,
            agent_registry=current_agent_registry,
            leaf_registry=current_leaf_registry,
            plan=plan,
            realization_id=realization_id,
            message="Cannot realize planned leaf needs: inputs are invalid.",
            blocking_flags=input_blockers,
        )
        return current_agent_registry, current_leaf_registry, result

    preview_report = build_leaf_need_preview_report(
        tree=tree,
        plan=plan,
        preview_report_id=(
            _clean_text(preview_report_id)
            or f"leaf_need_preview_for_realization_{_clean_text(plan.plan_id)}"
        ),
    )

    if (
        not preview_report.built
        or preview_report.status != OBJECTIVE_AGENT_LEAF_NEED_PREVIEW_STATUS_READY
    ):
        result = _blocked_result(
            tree=tree,
            agent_registry=current_agent_registry,
            leaf_registry=current_leaf_registry,
            plan=plan,
            preview_report=preview_report,
            realization_id=realization_id,
            message="Cannot realize planned leaf needs: preview is blocked.",
            warning_flags=list(preview_report.warning_flags),
            blocking_flags=(
                list(preview_report.blocking_flags)
                or ["leaf_need_preview_not_ready"]
            ),
        )
        return current_agent_registry, current_leaf_registry, result

    owner_state = get_objective_agent_state_for_node(
        current_agent_registry,
        plan.source_node_id,
    )

    if owner_state is None:
        result = _blocked_result(
            tree=tree,
            agent_registry=current_agent_registry,
            leaf_registry=current_leaf_registry,
            plan=plan,
            preview_report=preview_report,
            realization_id=realization_id,
            message="Cannot realize planned leaf needs: owning agent state is missing.",
            blocking_flags=["missing_owner_agent_state"],
        )
        return current_agent_registry, current_leaf_registry, result

    owner_leaf_ref_count_before = len(owner_state.leaf_task_refs)

    leaf_request_drafts = [
        _draft_from_preview(preview)
        for preview in preview_report.leaf_previews
        if preview.would_create_pending_leaf_record
    ]

    updated_owner_state, current_leaf_registry, bridge_records = (
        realize_leaf_request_drafts_for_agent_state(
            agent_state=owner_state,
            leaf_registry=current_leaf_registry,
            leaf_request_drafts=leaf_request_drafts,
            created_at=created_at,
        )
    )

    current_agent_registry = update_objective_agent_state_in_registry(
        registry=current_agent_registry,
        state=updated_owner_state,
    )

    refresh_result = refresh_objective_agent_node_metadata_from_registry(
        tree=tree,
        registry=current_agent_registry,
        objective_node_id=plan.source_node_id,
        bound_at=refreshed_at or created_at,
    )

    records: list[ObjectiveAgentPlannedLeafNeedRealizationRecord] = []
    created_leaf_task_ids: list[str] = []

    for index, preview in enumerate(preview_report.leaf_previews):
        bridge_record = (
            bridge_records[index]
            if index < len(bridge_records)
            else None
        )

        leaf_task_id = (
            _clean_text(bridge_record.leaf_task_id)
            if bridge_record is not None
            else ""
        )

        if leaf_task_id:
            created_leaf_task_ids.append(leaf_task_id)

        realized = bool(
            bridge_record is not None
            and bridge_record.leaf_registered
            and bridge_record.leaf_ref_attached
        )

        records.append(
            ObjectiveAgentPlannedLeafNeedRealizationRecord(
                planned_leaf_id=preview.planned_leaf_id,
                realization_attempted=preview.would_create_pending_leaf_record,
                realized=realized,
                owner_agent_id=preview.owner_agent_id,
                owner_node_id=preview.owner_node_id,
                owner_node_label=preview.owner_node_label,
                draft_label=(
                    _clean_text(bridge_record.draft_label)
                    if bridge_record is not None
                    else preview.leaf_label
                ),
                draft_instruction=(
                    _clean_text(bridge_record.draft_instruction)
                    if bridge_record is not None
                    else preview.leaf_instruction
                ),
                draft_expected_artifact_type=(
                    _clean_text(bridge_record.draft_expected_artifact_type)
                    if bridge_record is not None
                    else preview.expected_artifact_type
                ),
                draft_reason=(
                    _clean_text(bridge_record.draft_reason)
                    if bridge_record is not None
                    else preview.reason
                ),
                leaf_task_id=leaf_task_id,
                leaf_registered=(
                    bool(bridge_record.leaf_registered)
                    if bridge_record is not None
                    else False
                ),
                leaf_ref_attached=(
                    bool(bridge_record.leaf_ref_attached)
                    if bridge_record is not None
                    else False
                ),
                bridge_record=bridge_record,
                warning_flags=(
                    list(bridge_record.warning_flags)
                    if bridge_record is not None
                    else []
                ),
                blocking_flags=(
                    list(bridge_record.blocking_flags)
                    if bridge_record is not None
                    else ["missing_leaf_realization_bridge_record"]
                ),
            )
        )

    realization_warning_flags: list[str] = []
    realization_blocking_flags: list[str] = []

    for record in records:
        realization_warning_flags.extend(record.warning_flags)
        realization_blocking_flags.extend(record.blocking_flags)

    attempted_count = len(
        [
            record
            for record in records
            if record.realization_attempted
        ]
    )
    realized_count = len(
        [
            record
            for record in records
            if record.realized
        ]
    )
    blocked_count = len(
        [
            record
            for record in records
            if not record.realized
        ]
    )

    agent_registry_validation = validate_objective_agent_registry(current_agent_registry)
    leaf_registry_validation = validate_objective_agent_leaf_task_registry(
        current_leaf_registry
    )

    realized = bool(
        realized_count == attempted_count
        and attempted_count > 0
        and not realization_blocking_flags
        and refresh_result.bound
        and agent_registry_validation.is_valid
        and leaf_registry_validation.is_valid
    )

    return (
        current_agent_registry,
        current_leaf_registry,
        ObjectiveAgentPlannedLeafNeedRealizationResult(
            version=OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_VERSION,
            realized=realized,
            realization_id=(
                _clean_text(realization_id)
                or f"planned_leaf_need_realization_{_clean_text(plan.plan_id)}"
            ),
            realization_kind=OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_KIND,
            status=(
                OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_STATUS_REALIZED
                if realized
                else OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_STATUS_BLOCKED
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
            planned_leaf_need_count=int(plan.planned_leaf_count or 0),
            attempted_leaf_count=attempted_count,
            realized_leaf_count=realized_count,
            blocked_leaf_count=blocked_count,
            created_leaf_task_ids=created_leaf_task_ids,
            realization_records=records,
            preview_report=preview_report,
            updated_agent_registry=current_agent_registry,
            updated_leaf_registry=current_leaf_registry,
            agent_registry_valid=agent_registry_validation.is_valid,
            leaf_registry_valid=leaf_registry_validation.is_valid,
            agent_registry_state_count_before=agent_registry_state_count_before,
            agent_registry_state_count_after=len(current_agent_registry.states_by_node_id),
            leaf_registry_task_count_before=leaf_registry_task_count_before,
            leaf_registry_task_count_after=_leaf_registry_count(current_leaf_registry),
            owner_leaf_ref_count_before=owner_leaf_ref_count_before,
            owner_leaf_ref_count_after=len(updated_owner_state.leaf_task_refs),
            node_metadata_refreshed=refresh_result.bound,
            realizes_leaf_tasks=realized,
            creates_leaf_task_records=realized,
            mutates_leaf_task_registry=realized,
            attaches_leaf_refs_to_agent_state=realized,
            executes_leaf_tasks=False,
            creates_leaf_result_artifacts=False,
            consumes_leaf_results=False,
            routes_child_questions=False,
            builds_uphill_answer=False,
            consumes_uphill_answer_at_parent=False,
            mutates_runtime_topology=False,
            creates_runtime_tasks=False,
            mutates_objective_tree_structure=False,
            recursive_execution_started=False,
            calls_live_provider=False,
            judgment_control_enabled=False,
            message=(
                f"Realized {realized_count} planned leaf need(s) for {plan.source_node_label}."
                if realized
                else "Planned leaf need realization did not complete cleanly."
            ),
            warning_flags=[
                *realization_warning_flags,
                *list(agent_registry_validation.warning_flags),
                *list(leaf_registry_validation.warning_flags),
                *list(refresh_result.warning_flags),
            ],
            blocking_flags=[
                *realization_blocking_flags,
                *list(agent_registry_validation.blocking_flags),
                *list(leaf_registry_validation.blocking_flags),
                *list(refresh_result.blocking_flags),
            ],
        ),
    )


def format_planned_leaf_need_realization_result(
    result: ObjectiveAgentPlannedLeafNeedRealizationResult,
) -> str:
    lines = [
        "PLANNED LEAF NEED REALIZATION",
        "=============================",
        f"Version: {result.version}",
        f"Realized: {result.realized}",
        f"Status: {result.status}",
        f"Source: {result.source_node_label} [{result.source_node_id}]",
        f"Owner agent: {result.source_agent_id}",
        f"Plan id: {result.plan_id}",
        f"Preview built: {result.preview_built}",
        f"Planned leaf needs: {result.planned_leaf_need_count}",
        f"Attempted leaves: {result.attempted_leaf_count}",
        f"Realized leaves: {result.realized_leaf_count}",
        f"Blocked leaves: {result.blocked_leaf_count}",
        f"Leaf registry tasks: {result.leaf_registry_task_count_before} -> {result.leaf_registry_task_count_after}",
        f"Owner leaf refs: {result.owner_leaf_ref_count_before} -> {result.owner_leaf_ref_count_after}",
        f"Node metadata refreshed: {result.node_metadata_refreshed}",
        "",
        "Execution boundary:",
        f"- Realizes leaf tasks: {result.realizes_leaf_tasks}",
        f"- Creates leaf task records: {result.creates_leaf_task_records}",
        f"- Mutates leaf task registry: {result.mutates_leaf_task_registry}",
        f"- Attaches leaf refs to agent state: {result.attaches_leaf_refs_to_agent_state}",
        f"- Executes leaf tasks: {result.executes_leaf_tasks}",
        f"- Creates leaf result artifacts: {result.creates_leaf_result_artifacts}",
        f"- Consumes leaf results: {result.consumes_leaf_results}",
        f"- Routes child questions: {result.routes_child_questions}",
        f"- Builds uphill answer: {result.builds_uphill_answer}",
        f"- Creates RuntimeTasks: {result.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {result.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {result.mutates_objective_tree_structure}",
        f"- Recursive execution started: {result.recursive_execution_started}",
    ]

    if result.created_leaf_task_ids:
        lines.extend(["", "Created leaf task ids:"])
        lines.extend(f"- {leaf_id}" for leaf_id in result.created_leaf_task_ids)

    if result.realization_records:
        lines.extend(["", "Realization records:"])

        for record in result.realization_records:
            lines.append(f"- {record.draft_label} [{record.leaf_task_id}]")
            lines.append(f"  Owner: {record.owner_node_label} / {record.owner_agent_id}")
            lines.append(f"  Registered: {record.leaf_registered}")
            lines.append(f"  Attached to owner: {record.leaf_ref_attached}")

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


def objective_agent_leaf_need_realization_boundary_summary() -> list[str]:
    return [
        "V5.23.6 realizes planned leaf needs into pending/direct ObjectiveAgentLeafTask records.",
        "It requires a V5.23.5 leaf preview before realization.",
        "It converts planned leaf needs into ObjectiveAgentLeafRequestDraft records.",
        "It uses the existing V5.17.6 leaf request bridge.",
        "It registers leaf tasks in the ObjectiveAgentLeafTaskRegistry.",
        "It attaches leaf task refs to the owning ObjectiveAgent state.",
        "It refreshes lightweight node metadata for the owning agent.",
        "A realized leaf belongs directly to the agent that planned it.",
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
        f"Leaf bridge version: {OBJECTIVE_AGENT_LEAF_REQUEST_BRIDGE_VERSION}.",
    ]