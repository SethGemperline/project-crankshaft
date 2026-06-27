from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional

from objective_agent import (
    OBJECTIVE_AGENT_STATUS_ACTIVE,
    OBJECTIVE_AGENT_STATUS_DORMANT,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    acquire_or_initialize_objective_agent_state_for_node,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    refresh_objective_agent_node_metadata_from_registry,
    update_objective_agent_state_in_registry,
)
from objective_agent_runtime_scanner import scan_runtime_eligible_steps
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
)


# ============================================================
# PROJECT CRANKSHAFT V5.42.1
# WORKFLOW BOOTSTRAP
# ============================================================
#
# What this module does:
# - Seeds a fresh ObjectiveTree + ObjectiveAgentRegistry with the minimum
#   runtime ignition state needed for the scanner to find real work.
# - Initializes ObjectiveAgentState entries for the root and one child node.
# - Produces a minimal workflow object and child-question plan object that
#   allow the existing V5.25 scanner / V5.26 loop / V5.40 handlers to move.
#
# Boundary:
# - Backend bootstrap only.
# - Does not complete any objective.
# - Does not complete any backbone stage.
# - Does not call a live provider.
# - Does not mutate ObjectiveTree structure.
# - Does not mutate RuntimeTopology.
# - Does not create RuntimeTasks.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


CRANKSHAFT_WORKFLOW_BOOTSTRAP_VERSION = "v5_42_1_workflow_bootstrap"

CRANKSHAFT_WORKFLOW_BOOTSTRAP_STATUS_READY = "crankshaft_workflow_bootstrap_ready"
CRANKSHAFT_WORKFLOW_BOOTSTRAP_STATUS_BLOCKED = "crankshaft_workflow_bootstrap_blocked"

CRANKSHAFT_WORKFLOW_BOOTSTRAP_KIND = "crankshaft_workflow_bootstrap"


@dataclass(frozen=True)
class CrankshaftBootstrapWorkflow:
    workflow_id: str
    tree_id: str

    source_node_id: str
    source_node_label: str
    source_agent_id: str

    parent_question_id: str
    parent_source_node_id: str
    parent_source_node_label: str
    parent_question_text: str

    strategy_decision: str = "route_child_question"
    status: str = "bootstrapped"

    required_prerequisite_count: int = 1
    complete_prerequisite_count: int = 0
    pending_prerequisite_count: int = 1
    ready_to_answer_uphill: bool = False

    created_at: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CrankshaftBootstrapChildQuestionPlan:
    plan_id: str
    planned_question_count: int

    source_node_id: str
    source_node_label: str
    target_node_id: str
    target_node_label: str

    parent_question_id: str
    question_text: str

    created_at: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CrankshaftWorkflowBootstrapResult:
    version: str
    bootstrapped: bool

    bootstrap_id: str
    bootstrap_kind: str
    status: str

    updated_registry: ObjectiveAgentRegistry
    workflow: Optional[CrankshaftBootstrapWorkflow] = None
    child_question_plan: Optional[CrankshaftBootstrapChildQuestionPlan] = None

    root_node_id: str = ""
    child_node_id: str = ""
    bootstrapped_node_ids: list[str] = field(default_factory=list)
    bootstrapped_node_count: int = 0

    initialized_root_agent: bool = False
    initialized_child_agent: bool = False
    scanner_finds_eligible_step: bool = False
    first_eligible_step_type: str = ""

    # Intended V5.42.1 behavior.
    seeds_minimum_agent_workflow_state: bool = True
    callable_before_operator_step: bool = True
    bootstrap_only: bool = True

    # Protected boundaries.
    completes_objectives: bool = False
    completes_backbone_stage: bool = False
    calls_live_provider: bool = False
    mutates_objective_tree_structure: bool = False
    mutates_runtime_topology: bool = False
    creates_runtime_tasks: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["updated_registry"] = self.updated_registry.to_dict()

        if self.workflow is not None:
            payload["workflow"] = self.workflow.to_dict()

        if self.child_question_plan is not None:
            payload["child_question_plan"] = self.child_question_plan.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _tree_nodes_by_id(tree: Any) -> dict[str, Any]:
    nodes = getattr(tree, "nodes_by_id", {}) or {}

    if isinstance(nodes, dict):
        return nodes

    return {}

def _all_tree_nodes(tree: Any) -> list[Any]:
    """Return all nodes in the tree as a flat list."""
    nodes_by_id = _tree_nodes_by_id(tree)
    return list(nodes_by_id.values())

def _node_id(node: Any) -> str:
    return _clean_text(getattr(node, "objective_node_id", ""))


def _node_label(node: Any) -> str:
    return _clean_text(getattr(node, "label", ""))


def _node_description(node: Any) -> str:
    return _clean_text(getattr(node, "description", ""))


def _root_node(tree: Any) -> Any:
    if tree is None:
        return None

    root_id = _clean_text(getattr(tree, "root_objective_node_id", ""))

    if root_id and root_id in _tree_nodes_by_id(tree):
        return _tree_nodes_by_id(tree)[root_id]

    return None


def _first_child_node(tree: Any, root: Any) -> Any:
    if tree is None or root is None:
        return None

    nodes = _tree_nodes_by_id(tree)
    root_id = _node_id(root)

    child_ids = list(getattr(root, "child_objective_node_ids", []) or [])

    for child_id in child_ids:
        cleaned_child_id = _clean_text(child_id)

        if cleaned_child_id in nodes:
            return nodes[cleaned_child_id]

    for node in nodes.values():
        if _clean_text(getattr(node, "parent_objective_node_id", "")) == root_id:
            return node

    return None

def _node_metadata(node: Any) -> dict[str, Any]:
    if node is None:
        return {}

    metadata = getattr(node, "metadata", {}) or {}

    if isinstance(metadata, dict):
        return dict(metadata)

    return {}


def _is_v6_18_seed_node(node: Any) -> bool:
    return bool(_node_metadata(node).get("v6_18_seed_node", False))


def _runtime_root_node(tree: Any) -> Any:
    """
    V6.18: Seed may be the ObjectiveTree structural root, but it is not the
    normal runtime reasoning root. The first direct child of Seed remains the
    active reasoning root for bootstrap/runtime work.
    """
    structural_root = _root_node(tree)

    if structural_root is None:
        return None

    if _is_v6_18_seed_node(structural_root):
        seed_child = _first_child_node(tree, structural_root)

        if seed_child is not None:
            return seed_child

    return structural_root

def _state_with_bootstrap_metadata(
    *,
    state: Any,
    status: str,
    readiness: str,
    note: str,
    bootstrapped_at: str,
) -> Any:
    metadata = dict(getattr(state, "metadata", {}) or {})
    metadata["v5_42_1_workflow_bootstrap"] = {
        "version": CRANKSHAFT_WORKFLOW_BOOTSTRAP_VERSION,
        "bootstrapped_at": bootstrapped_at,
        "bootstrap_only": True,
        "does_not_complete_objective": True,
        "does_not_complete_backbone_stage": True,
        "does_not_mutate_objective_tree_structure": True,
        "does_not_create_runtime_task": True,
        "does_not_mutate_runtime_topology": True,
        "calls_live_provider": False,
    }

    return replace(
        state,
        status=status,
        readiness=readiness,
        latest_cycle_note=note,
        local_state_summary=note,
        updated_at=bootstrapped_at,
        metadata=metadata,
    )


def _make_workflow(
    *,
    tree: Any,
    root: Any,
    child: Any,
    root_state: Any,
    child_state: Any,
    created_at: str,
) -> CrankshaftBootstrapWorkflow:
    tree_id = _clean_text(getattr(tree, "tree_id", "")) or "crankshaft_tree"
    root_id = _node_id(root)
    root_label = _node_label(root) or root_id
    child_id = _node_id(child)
    child_label = _node_label(child) or child_id

    return CrankshaftBootstrapWorkflow(
        workflow_id=f"v5_56_bootstrap_workflow_{root_id}",
        tree_id=tree_id,
        # V5.56: Root owns the first workflow. It delegates downward.
        source_node_id=root_id,
        source_node_label=root_label,
        source_agent_id=_clean_text(getattr(root_state, "agent_id", "")),
        parent_question_id=f"v5_56_bootstrap_question_{root_id}_to_{child_id}",
        # Root has no parent above it in this bounded proof, so parent/source
        # stays rooted at Story Outline for the root-stop sentinel.
        parent_source_node_id=root_id,
        parent_source_node_label=root_label,
        parent_question_text=(
            f"Begin the first cycle. {root_label} should assess its objective "
            "and choose which child to engage first."
        ),
        strategy_decision="route_child_question",
        status="bootstrapped",
        required_prerequisite_count=1,
        complete_prerequisite_count=0,
        pending_prerequisite_count=1,
        ready_to_answer_uphill=False,
        created_at=created_at,
        metadata={
            "v5_42_slice": "V5.42.1",
            "v5_56_slice": "V5.56",
            "bootstrap_only": True,
            "scanner_target_step_type": OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
            "delegates_downward_to_node_id": child_id,
            "delegates_downward_to_node_label": child_label,
            "questions_move_downward": True,
            "answers_and_artifacts_move_upward": True,
            "does_not_complete_objective": True,
            "does_not_complete_backbone_stage": True,
        },
    )

def _make_child_question_plan(
    *,
    root: Any,
    child: Any,
    created_at: str,
) -> CrankshaftBootstrapChildQuestionPlan:
    root_id = _node_id(root)
    root_label = _node_label(root) or root_id
    child_id = _node_id(child)
    child_label = _node_label(child) or child_id

    return CrankshaftBootstrapChildQuestionPlan(
        plan_id=f"v5_42_1_bootstrap_child_question_plan_{root_id}_to_{child_id}",
        planned_question_count=1,
        source_node_id=root_id,
        source_node_label=root_label,
        target_node_id=child_id,
        target_node_label=child_label,
        parent_question_id=f"v5_42_1_bootstrap_question_{root_id}_to_{child_id}",
        question_text=(
            f"You are {root_label}. Review your objective and child roster. "
            "Choose the child objective best positioned to advance the overall goal. "
            "Route the first question to that child. Do not default to a specific "
            "child — select based on what the objective most needs right now."
        ),
        created_at=created_at,
        metadata={
            "v5_42_slice": "V5.42.1",
            "bootstrap_only": True,
            "scanner_target_step_type": OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
            "does_not_call_provider": True,
            "does_not_mutate_tree_structure": True,
        },
    )


def bootstrap_crankshaft_workflow(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry] = None,
    bootstrap_id: str = "v5_42_1_crankshaft_workflow_bootstrap",
) -> CrankshaftWorkflowBootstrapResult:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    cleaned_bootstrap_id = _clean_text(bootstrap_id) or "v5_42_1_crankshaft_workflow_bootstrap"

    if registry is None:
        registry = make_objective_agent_registry()

    root = _runtime_root_node(tree)

    if root is None:
        blocking_flags.append("workflow_bootstrap_missing_root_node")

    child = _first_child_node(tree, root) if root is not None else None

    if child is None:
        blocking_flags.append("workflow_bootstrap_requires_at_least_one_child_node")

    created_at = _utc_now_iso()
    all_nodes = _all_tree_nodes(tree)

    workflow = None
    child_question_plan = None
    root_state = None
    child_state = None

    if not blocking_flags:
        root_id = _node_id(root)
        child_id = _node_id(child)

        registry, root_binding = acquire_or_initialize_objective_agent_state_for_node(
            tree=tree,
            registry=registry,
            objective_node_id=root_id,
            assignment=_node_description(root) or _node_label(root),
            bind_to_node_metadata=True,
            created_at=created_at,
            bound_at=created_at,
        )

        registry, child_binding = acquire_or_initialize_objective_agent_state_for_node(
            tree=tree,
            registry=registry,
            objective_node_id=child_id,
            assignment=_node_description(child) or _node_label(child),
            bind_to_node_metadata=True,
            created_at=created_at,
            bound_at=created_at,
        )

        warning_flags.extend(root_binding.warning_flags)
        warning_flags.extend(child_binding.warning_flags)
        blocking_flags.extend(root_binding.blocking_flags)
        blocking_flags.extend(child_binding.blocking_flags)

        # V5.55: Register dormant agent state for all remaining nodes.
        # Root and first child are already registered above — skip them.
        for node in all_nodes:
            nid = _node_id(node)

            if not nid or nid in (root_id, child_id):
                continue

            registry, binding = acquire_or_initialize_objective_agent_state_for_node(
                tree=tree,
                registry=registry,
                objective_node_id=nid,
                assignment=_node_description(node) or _node_label(node),
                bind_to_node_metadata=True,
                created_at=created_at,
                bound_at=created_at,
            )
            warning_flags.extend(binding.warning_flags)

            # Do not allow non-root dormant nodes to block bootstrap.
            # They are visibility shells only in V5.55.
            if binding.blocking_flags:
                warning_flags.append(
                    f"v5_55_node_{nid}_binding_warn: {binding.blocking_flags}"
                )

        root_state = get_objective_agent_state_for_node(registry, root_id)
        child_state = get_objective_agent_state_for_node(registry, child_id)

        if root_state is None:
            blocking_flags.append("workflow_bootstrap_missing_root_agent_state")

        if child_state is None:
            blocking_flags.append("workflow_bootstrap_missing_child_agent_state")

    if not blocking_flags:
        root_state = _state_with_bootstrap_metadata(
            state=root_state,
            status=OBJECTIVE_AGENT_STATUS_ACTIVE,
            readiness="bootstrapped",
            note="Bootstrapped root ObjectiveAgent for first runtime step discovery.",
            bootstrapped_at=created_at,
        )
        child_state = _state_with_bootstrap_metadata(
            state=child_state,
            status=OBJECTIVE_AGENT_STATUS_DORMANT,
            readiness="bootstrapped_pending_child_question",
            note="Bootstrapped child ObjectiveAgent for first routed child-question step.",
            bootstrapped_at=created_at,
        )

        registry = update_objective_agent_state_in_registry(
            registry=registry,
            state=root_state,
        )
        registry = update_objective_agent_state_in_registry(
            registry=registry,
            state=child_state,
        )

        # V5.55: Mark all remaining nodes as dormant visibility shells.
        for node in all_nodes:
            nid = _node_id(node)

            if not nid or nid in (root_id, child_id):
                continue

            node_state = get_objective_agent_state_for_node(registry, nid)

            if node_state is None:
                continue

            node_state = _state_with_bootstrap_metadata(
                state=node_state,
                status=OBJECTIVE_AGENT_STATUS_DORMANT,
                readiness="not_yet_reached",
                note="Bootstrapped dormant — not yet reached by runtime.",
                bootstrapped_at=created_at,
            )
            registry = update_objective_agent_state_in_registry(
                registry=registry,
                state=node_state,
            )

        # V5.55: Refresh ObjectiveTree node metadata for every bootstrapped node.
        for node in all_nodes:
            nid = _node_id(node)

            if not nid:
                continue

            refresh_objective_agent_node_metadata_from_registry(
                tree=tree,
                registry=registry,
                objective_node_id=nid,
                bound_at=created_at,
            )
        workflow = _make_workflow(
            tree=tree,
            root=root,
            child=child,
            root_state=root_state,
            child_state=child_state,
            created_at=created_at,
        )
        child_question_plan = _make_child_question_plan(
            root=root,
            child=child,
            created_at=created_at,
        )

    scan_report = None
    first_eligible_step_type = ""

    if not blocking_flags:
        scan_report = scan_runtime_eligible_steps(
            scan_id=f"{cleaned_bootstrap_id}_scan",
            workflow=workflow,
            child_question_plan=child_question_plan,
        )

        if scan_report.warning_flags:
            warning_flags.extend(scan_report.warning_flags)

        if scan_report.blocking_flags:
            blocking_flags.extend(
                f"workflow_bootstrap_scan:{flag}"
                for flag in scan_report.blocking_flags
            )

        for step in scan_report.eligible_steps:
            if step.step_type != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT:
                first_eligible_step_type = step.step_type
                break

        if not first_eligible_step_type:
            blocking_flags.append("workflow_bootstrap_scanner_found_only_pause_report")

        if first_eligible_step_type not in {
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
        }:
            blocking_flags.append("workflow_bootstrap_unexpected_first_step_type")

    bootstrapped = bool(
        not blocking_flags
        and root_state is not None
        and child_state is not None
        and workflow is not None
        and child_question_plan is not None
        and first_eligible_step_type
    )

    return CrankshaftWorkflowBootstrapResult(
        version=CRANKSHAFT_WORKFLOW_BOOTSTRAP_VERSION,
        bootstrapped=bootstrapped,
        bootstrap_id=cleaned_bootstrap_id,
        bootstrap_kind=CRANKSHAFT_WORKFLOW_BOOTSTRAP_KIND,
        status=(
            CRANKSHAFT_WORKFLOW_BOOTSTRAP_STATUS_READY
            if bootstrapped
            else CRANKSHAFT_WORKFLOW_BOOTSTRAP_STATUS_BLOCKED
        ),
        updated_registry=registry,
        workflow=workflow,
        child_question_plan=child_question_plan,
        root_node_id=_node_id(root) if root is not None else "",
        child_node_id=_node_id(child) if child is not None else "",
        bootstrapped_node_ids=[
            node_id
            for node_id in [
                _node_id(root) if root is not None else "",
                _node_id(child) if child is not None else "",
            ]
            if node_id
        ],
        bootstrapped_node_count=len(
            [node for node in all_nodes if _node_id(node)]
        ),
        initialized_root_agent=root_state is not None,
        initialized_child_agent=child_state is not None,
        scanner_finds_eligible_step=bool(first_eligible_step_type),
        first_eligible_step_type=first_eligible_step_type,
        seeds_minimum_agent_workflow_state=True,
        callable_before_operator_step=True,
        bootstrap_only=True,
        completes_objectives=False,
        completes_backbone_stage=False,
        calls_live_provider=False,
        mutates_objective_tree_structure=False,
        mutates_runtime_topology=False,
        creates_runtime_tasks=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "v5_42_slice": "V5.42.1",
            "scan_report_present": scan_report is not None,
            "scan_report_step_types": (
                list(getattr(scan_report, "candidate_step_types", []) or [])
                if scan_report is not None
                else []
            ),
            "expected_first_step_types": [
                OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
                OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
            ],
        },
    )


def validate_crankshaft_workflow_bootstrap_result(
    result: Optional[CrankshaftWorkflowBootstrapResult],
) -> list[str]:
    blockers: list[str] = []

    if result is None:
        return ["missing_crankshaft_workflow_bootstrap_result"]

    if result.version != CRANKSHAFT_WORKFLOW_BOOTSTRAP_VERSION:
        blockers.append("invalid_workflow_bootstrap_version")

    if result.status != CRANKSHAFT_WORKFLOW_BOOTSTRAP_STATUS_READY:
        blockers.append("workflow_bootstrap_not_ready")

    if not result.bootstrapped:
        blockers.append("workflow_bootstrap_did_not_bootstrap")

    if result.updated_registry is None:
        blockers.append("workflow_bootstrap_missing_updated_registry")

    if result.workflow is None:
        blockers.append("workflow_bootstrap_missing_workflow")

    if result.child_question_plan is None:
        blockers.append("workflow_bootstrap_missing_child_question_plan")

    if not result.root_node_id:
        blockers.append("workflow_bootstrap_missing_root_node_id")

    if not result.child_node_id:
        blockers.append("workflow_bootstrap_missing_child_node_id")

    if len(result.bootstrapped_node_ids) < 2:
        blockers.append("workflow_bootstrap_requires_root_and_child_agents")

    required_true_flags = {
        "initialized_root_agent": result.initialized_root_agent,
        "initialized_child_agent": result.initialized_child_agent,
        "scanner_finds_eligible_step": result.scanner_finds_eligible_step,
        "seeds_minimum_agent_workflow_state": result.seeds_minimum_agent_workflow_state,
        "callable_before_operator_step": result.callable_before_operator_step,
        "bootstrap_only": result.bootstrap_only,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"workflow_bootstrap_requires_{flag_name}")

    if result.first_eligible_step_type not in {
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
    }:
        blockers.append("workflow_bootstrap_requires_route_or_execute_leaf_first_step")

    forbidden_true_flags = {
        "completes_objectives": result.completes_objectives,
        "completes_backbone_stage": result.completes_backbone_stage,
        "calls_live_provider": result.calls_live_provider,
        "mutates_objective_tree_structure": result.mutates_objective_tree_structure,
        "mutates_runtime_topology": result.mutates_runtime_topology,
        "creates_runtime_tasks": result.creates_runtime_tasks,
        "routes_or_controls_judgment": result.routes_or_controls_judgment,
        "organic_growth_enabled": result.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"workflow_bootstrap_may_not_{flag_name}")

    blockers.extend(result.blocking_flags)

    return blockers