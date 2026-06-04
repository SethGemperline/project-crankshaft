from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent import OBJECTIVE_AGENT_STATE_CONTRACT_VERSION
from objective_agent_bounded_cycle import (
    OBJECTIVE_AGENT_BOUNDED_CYCLE_VERSION,
    run_bounded_objective_agent_cycle,
)
from objective_agent_chain_demo import (
    OBJECTIVE_AGENT_CHAIN_DEMO_VERSION,
    run_objective_agent_chain_demo,
)
from objective_agent_cycle_budget import OBJECTIVE_AGENT_CYCLE_BUDGET_VERSION
from objective_agent_higher_bridge import OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION
from objective_agent_higher_runtime import OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION
from objective_agent_leaf_runtime import OBJECTIVE_AGENT_LEAF_RUNTIME_VERSION
from objective_agent_leaf_task import (
    OBJECTIVE_AGENT_LEAF_EXECUTION_VERSION,
    OBJECTIVE_AGENT_LEAF_TASK_REGISTRY_VERSION,
    OBJECTIVE_AGENT_LEAF_TASK_VERSION,
)
from objective_agent_parent_bridge import OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION
from objective_agent_parent_runtime import OBJECTIVE_AGENT_PARENT_RUNTIME_VERSION
from objective_agent_registry import OBJECTIVE_AGENT_REGISTRY_VERSION
from objective_agent_runtime import OBJECTIVE_AGENT_RUNTIME_VERSION
from objective_agent_sleep_wake import OBJECTIVE_AGENT_SLEEP_WAKE_VERSION


# ============================================================
# PROJECT CRANKSHAFT V5.16.15
# OBJECTIVEAGENT FOUNDATION FREEZE VALIDATION
# ============================================================
#
# Purpose:
# - Provide a backend freeze/readiness validation for the V5.16 ObjectiveAgent
#   foundation.
# - Prove the full chain demo still runs:
#     leaf ->
#     child agent ->
#     child packet ->
#     parent agent ->
#     parent packet ->
#     root/higher agent.
# - Prove bounded multi-step agent cycles still run.
# - Summarize the V5.16 module/version inventory for handoff clarity.
#
# Boundary:
# - Validation/report only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No old parent_synthesis.py / upward_synthesis.py artifact attachment.
# - No autonomous traversal beyond explicit deterministic validation path.
# - No Judgment routing/control.


OBJECTIVE_AGENT_V5_16_FREEZE_VERSION = (
    "v5_16_15_objective_agent_foundation_freeze_validation"
)


@dataclass(frozen=True)
class ObjectiveAgentV516ModuleRecord:
    slice_label: str
    module_name: str
    version: str
    purpose: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV516FreezeReport:
    version: str
    passed: bool

    tree_id: str
    root_node_id: str
    root_label: str

    chain_demo_ran: bool
    chain_demo_root_artifact_ref: str

    bounded_cycle_ran: bool
    bounded_cycle_node_label: str
    bounded_cycle_artifact_count: int
    bounded_cycle_substeps_completed: int
    bounded_cycle_substeps_total: int

    module_count: int
    module_inventory: list[ObjectiveAgentV516ModuleRecord] = field(
        default_factory=list
    )

    boundary_summary: list[str] = field(default_factory=list)

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _find_node_by_label(tree: Any, label: str) -> Any:
    for node in tree.nodes_by_id.values():
        if _clean_text(getattr(node, "label", "")) == label:
            return node

    raise ValueError(f"missing_node_label:{label}")


def build_objective_agent_v5_16_module_inventory() -> list[ObjectiveAgentV516ModuleRecord]:
    return [
        ObjectiveAgentV516ModuleRecord(
            slice_label="V5.16.1",
            module_name="objective_agent.py",
            version=OBJECTIVE_AGENT_STATE_CONTRACT_VERSION,
            purpose="ObjectiveAgent state contract.",
        ),
        ObjectiveAgentV516ModuleRecord(
            slice_label="V5.16.2",
            module_name="objective_agent_registry.py",
            version=OBJECTIVE_AGENT_REGISTRY_VERSION,
            purpose="Agent registry and node metadata binding.",
        ),
        ObjectiveAgentV516ModuleRecord(
            slice_label="V5.16.3",
            module_name="objective_agent_runtime.py",
            version=OBJECTIVE_AGENT_RUNTIME_VERSION,
            purpose="Single agent activation cycle.",
        ),
        ObjectiveAgentV516ModuleRecord(
            slice_label="V5.16.4",
            module_name="objective_agent_sleep_wake.py",
            version=OBJECTIVE_AGENT_SLEEP_WAKE_VERSION,
            purpose="Sleep/wake reactivation proof.",
        ),
        ObjectiveAgentV516ModuleRecord(
            slice_label="V5.16.5",
            module_name="objective_agent_cycle_budget.py",
            version=OBJECTIVE_AGENT_CYCLE_BUDGET_VERSION,
            purpose="Cycle budget contract and enforcement helpers.",
        ),
        ObjectiveAgentV516ModuleRecord(
            slice_label="V5.16.6",
            module_name="objective_agent_leaf_task.py",
            version=OBJECTIVE_AGENT_LEAF_TASK_VERSION,
            purpose="ObjectiveAgent-owned leaf task contract.",
        ),
        ObjectiveAgentV516ModuleRecord(
            slice_label="V5.16.6",
            module_name="objective_agent_leaf_task.py",
            version=OBJECTIVE_AGENT_LEAF_TASK_REGISTRY_VERSION,
            purpose="Leaf task registry contract.",
        ),
        ObjectiveAgentV516ModuleRecord(
            slice_label="V5.16.7",
            module_name="objective_agent_leaf_task.py",
            version=OBJECTIVE_AGENT_LEAF_EXECUTION_VERSION,
            purpose="Deterministic leaf execution/result contract.",
        ),
        ObjectiveAgentV516ModuleRecord(
            slice_label="V5.16.8",
            module_name="objective_agent_leaf_runtime.py",
            version=OBJECTIVE_AGENT_LEAF_RUNTIME_VERSION,
            purpose="Agent-owned leaf delegation bridge.",
        ),
        ObjectiveAgentV516ModuleRecord(
            slice_label="V5.16.9",
            module_name="objective_agent_parent_bridge.py",
            version=OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
            purpose="Child-agent output packet to parent-agent input bridge.",
        ),
        ObjectiveAgentV516ModuleRecord(
            slice_label="V5.16.10",
            module_name="objective_agent_parent_runtime.py",
            version=OBJECTIVE_AGENT_PARENT_RUNTIME_VERSION,
            purpose="Parent agent child-packet consumption cycle.",
        ),
        ObjectiveAgentV516ModuleRecord(
            slice_label="V5.16.11",
            module_name="objective_agent_higher_bridge.py",
            version=OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION,
            purpose="Parent-agent output packet to higher/root input bridge.",
        ),
        ObjectiveAgentV516ModuleRecord(
            slice_label="V5.16.12",
            module_name="objective_agent_higher_runtime.py",
            version=OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION,
            purpose="Higher/root agent parent-packet consumption cycle.",
        ),
        ObjectiveAgentV516ModuleRecord(
            slice_label="V5.16.13",
            module_name="objective_agent_chain_demo.py",
            version=OBJECTIVE_AGENT_CHAIN_DEMO_VERSION,
            purpose="End-to-end ObjectiveAgent chain demo.",
        ),
        ObjectiveAgentV516ModuleRecord(
            slice_label="V5.16.14",
            module_name="objective_agent_bounded_cycle.py",
            version=OBJECTIVE_AGENT_BOUNDED_CYCLE_VERSION,
            purpose="Bounded multi-step agent cycle proof.",
        ),
    ]


def objective_agent_v5_16_boundary_summary() -> list[str]:
    return [
        "No live AI/provider calls are required by the V5.16 validation path.",
        "No UI changes are required by the V5.16 validation path.",
        "No RuntimeTask creation is performed.",
        "No RuntimeTopology mutation is performed.",
        "No ObjectiveTree structural mutation is performed.",
        "No old parent_synthesis.py or upward_synthesis.py artifact attachment is used.",
        "Leaf tasks are direct ObjectiveAgent-owned records, not ObjectiveTree nodes.",
        "Parent agents consume immediate child-agent packets, not raw leaf internals.",
        "Higher/root agents consume immediate parent/workstream packets, not raw descendants.",
    ]


def run_objective_agent_v5_16_freeze_validation(
    *,
    tree: Any,
) -> ObjectiveAgentV516FreezeReport:
    inventory = build_objective_agent_v5_16_module_inventory()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ObjectiveAgentV516FreezeReport(
            version=OBJECTIVE_AGENT_V5_16_FREEZE_VERSION,
            passed=False,
            tree_id="",
            root_node_id="",
            root_label="",
            chain_demo_ran=False,
            chain_demo_root_artifact_ref="",
            bounded_cycle_ran=False,
            bounded_cycle_node_label="",
            bounded_cycle_artifact_count=0,
            bounded_cycle_substeps_completed=0,
            bounded_cycle_substeps_total=0,
            module_count=len(inventory),
            module_inventory=inventory,
            boundary_summary=objective_agent_v5_16_boundary_summary(),
            message="V5.16 freeze validation blocked: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    root_node = tree.get_node(tree.root_objective_node_id)

    agent_registry, leaf_registry, chain_demo = run_objective_agent_chain_demo(
        tree=tree,
    )

    warning_flags = list(chain_demo.warning_flags)
    blocking_flags = list(chain_demo.blocking_flags)

    protagonist = _find_node_by_label(tree, "Protagonist")

    agent_registry, bounded_cycle = run_bounded_objective_agent_cycle(
        tree=tree,
        registry=agent_registry,
        objective_node_id=protagonist.objective_node_id,
        started_at="2026-06-05T00:10:00+00:00",
        completed_at="2026-06-05T00:11:00+00:00",
    )

    warning_flags.extend(bounded_cycle.warning_flags)
    blocking_flags.extend(bounded_cycle.blocking_flags)

    passed = (
        chain_demo.ran
        and bounded_cycle.ran
        and not blocking_flags
    )

    return ObjectiveAgentV516FreezeReport(
        version=OBJECTIVE_AGENT_V5_16_FREEZE_VERSION,
        passed=passed,
        tree_id=_tree_id(tree),
        root_node_id=tree.root_objective_node_id,
        root_label=_clean_text(getattr(root_node, "label", "")),
        chain_demo_ran=chain_demo.ran,
        chain_demo_root_artifact_ref=chain_demo.root_artifact_ref,
        bounded_cycle_ran=bounded_cycle.ran,
        bounded_cycle_node_label=bounded_cycle.objective_node_label,
        bounded_cycle_artifact_count=len(bounded_cycle.produced_artifact_refs),
        bounded_cycle_substeps_completed=bounded_cycle.completed_substep_count,
        bounded_cycle_substeps_total=bounded_cycle.substep_count,
        module_count=len(inventory),
        module_inventory=inventory,
        boundary_summary=objective_agent_v5_16_boundary_summary(),
        message=(
            "V5.16 ObjectiveAgent foundation freeze validation passed."
            if passed
            else "V5.16 ObjectiveAgent foundation freeze validation failed."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_objective_agent_v5_16_freeze_report(
    report: ObjectiveAgentV516FreezeReport,
) -> str:
    lines = [
        "V5.16 OBJECTIVEAGENT FOUNDATION FREEZE REPORT",
        "=============================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Tree: {report.tree_id}",
        f"Root: {report.root_label} [{report.root_node_id}]",
        f"Chain demo ran: {report.chain_demo_ran}",
        f"Chain demo root artifact: {report.chain_demo_root_artifact_ref}",
        f"Bounded cycle ran: {report.bounded_cycle_ran}",
        f"Bounded cycle node: {report.bounded_cycle_node_label}",
        f"Bounded cycle artifacts: {report.bounded_cycle_artifact_count}",
        (
            "Bounded cycle substeps: "
            f"{report.bounded_cycle_substeps_completed}/"
            f"{report.bounded_cycle_substeps_total}"
        ),
        f"Module count: {report.module_count}",
    ]

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.module_inventory:
        lines.extend(["", "V5.16 module inventory:"])
        for item in report.module_inventory:
            lines.append(
                f"- {item.slice_label}: {item.module_name} -> {item.version}"
            )

    if report.boundary_summary:
        lines.extend(["", "Boundary summary:"])
        lines.extend(f"- {item}" for item in report.boundary_summary)

    if report.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    return "\n".join(lines).strip()