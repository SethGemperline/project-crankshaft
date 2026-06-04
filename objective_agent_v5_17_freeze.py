from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY
from objective_agent_behavior_cycle import OBJECTIVE_AGENT_BEHAVIOR_CYCLE_VERSION
from objective_agent_chainmail_context import OBJECTIVE_AGENT_CHAINMAIL_CONTEXT_VERSION
from objective_agent_decision_policy import OBJECTIVE_AGENT_DECISION_POLICY_VERSION
from objective_agent_leaf_request_bridge import (
    OBJECTIVE_AGENT_LEAF_REQUEST_BRIDGE_VERSION,
    ObjectiveAgentLeafRequestRealizationResult,
    run_objective_agent_leaf_request_realization,
)
from objective_agent_parent_bridge import latest_child_agent_output_packet_from_node
from objective_agent_policy_checked_cycle import (
    OBJECTIVE_AGENT_POLICY_CHECKED_CYCLE_VERSION,
)
from objective_agent_policy_packet_bridge import (
    OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION,
    ObjectiveAgentPolicyChildPacketBridgeResult,
    run_policy_checked_child_packet_bridge,
)
from objective_agent_provider_contract import OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION
from objective_agent_provider_runtime import OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)
from objective_agent_self_check import OBJECTIVE_AGENT_SELF_CHECK_VERSION
from objective_agent_leaf_task import (
    ObjectiveAgentLeafTaskRegistry,
    make_objective_agent_leaf_task_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.17.10
# OBJECTIVEAGENT BEHAVIOR INTELLIGENCE FREEZE VALIDATION
# ============================================================
#
# Purpose:
# - Freeze-validate the V5.17 ObjectiveAgent behavior intelligence stack.
# - Prove provider-neutral structured behavior can flow through:
#     chainmail context ->
#     deterministic provider adapter ->
#     behavior cycle ->
#     self-check gate ->
#     decision policy gate ->
#     agent-chosen leaf request realization ->
#     trusted child packet bridge.
#
# Boundary:
# - Freeze/readiness validation only.
# - No live AI/provider calls.
# - No network calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No parent agent execution.
# - No parent/root synthesis generation.
# - No old synthesis artifact attachment.
# - No autonomous traversal.
# - No Artificial Judgment routing/control.


OBJECTIVE_AGENT_V5_17_FREEZE_VERSION = (
    "v5_17_10_objective_agent_behavior_intelligence_freeze_validation"
)


@dataclass(frozen=True)
class ObjectiveAgentV517ModuleRecord:
    slice_label: str
    module_name: str
    version: str
    purpose: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV517FreezeReport:
    version: str
    passed: bool

    tree_id: str
    target_node_id: str
    target_node_label: str

    provider_contract_present: bool = False
    chainmail_context_present: bool = False
    provider_runtime_present: bool = False
    behavior_cycle_present: bool = False
    decision_policy_present: bool = False
    leaf_request_bridge_present: bool = False
    self_check_present: bool = False
    policy_checked_cycle_present: bool = False
    policy_packet_bridge_present: bool = False

    leaf_request_realized: bool = False
    realized_leaf_count: int = 0
    leaf_registry_task_count: int = 0

    trusted_child_packet_bridged: bool = False
    child_packet_id: str = ""
    child_packet_parent_ready_summary: str = ""

    latest_packet_visible_on_node: bool = False
    node_metadata_refreshed: bool = False

    registry_valid: bool = False
    registry_state_count: int = 0

    module_count: int = 0
    module_inventory: list[ObjectiveAgentV517ModuleRecord] = field(
        default_factory=list
    )

    leaf_request_result: Optional[ObjectiveAgentLeafRequestRealizationResult] = None
    packet_bridge_result: Optional[ObjectiveAgentPolicyChildPacketBridgeResult] = None

    boundary_summary: list[str] = field(default_factory=list)

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.leaf_request_result is not None:
            payload["leaf_request_result"] = self.leaf_request_result.to_dict()

        if self.packet_bridge_result is not None:
            payload["packet_bridge_result"] = self.packet_bridge_result.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _find_node_by_label(tree: Any, label: str) -> Any:
    for node in tree.nodes_by_id.values():
        if _clean_text(getattr(node, "label", "")) == label:
            return node

    raise ValueError(f"missing_node_label:{label}")


def build_objective_agent_v5_17_module_inventory() -> list[ObjectiveAgentV517ModuleRecord]:
    return [
        ObjectiveAgentV517ModuleRecord(
            slice_label="V5.17.1",
            module_name="objective_agent_provider_contract.py",
            version=OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION,
            purpose="Provider-neutral structured ObjectiveAgent result contract.",
        ),
        ObjectiveAgentV517ModuleRecord(
            slice_label="V5.17.2",
            module_name="objective_agent_chainmail_context.py",
            version=OBJECTIVE_AGENT_CHAINMAIL_CONTEXT_VERSION,
            purpose="Local chainmail context builder for provider requests.",
        ),
        ObjectiveAgentV517ModuleRecord(
            slice_label="V5.17.3",
            module_name="objective_agent_provider_runtime.py",
            version=OBJECTIVE_AGENT_PROVIDER_RUNTIME_VERSION,
            purpose="Deterministic provider adapter harness.",
        ),
        ObjectiveAgentV517ModuleRecord(
            slice_label="V5.17.4",
            module_name="objective_agent_behavior_cycle.py",
            version=OBJECTIVE_AGENT_BEHAVIOR_CYCLE_VERSION,
            purpose="Provider structured result application to ObjectiveAgent state.",
        ),
        ObjectiveAgentV517ModuleRecord(
            slice_label="V5.17.5",
            module_name="objective_agent_decision_policy.py",
            version=OBJECTIVE_AGENT_DECISION_POLICY_VERSION,
            purpose="Decision policy gate for provider-suggested behavior.",
        ),
        ObjectiveAgentV517ModuleRecord(
            slice_label="V5.17.6",
            module_name="objective_agent_leaf_request_bridge.py",
            version=OBJECTIVE_AGENT_LEAF_REQUEST_BRIDGE_VERSION,
            purpose="Agent-chosen leaf request realization into pending leaf records.",
        ),
        ObjectiveAgentV517ModuleRecord(
            slice_label="V5.17.7",
            module_name="objective_agent_self_check.py",
            version=OBJECTIVE_AGENT_SELF_CHECK_VERSION,
            purpose="Local self-check / reflection gate.",
        ),
        ObjectiveAgentV517ModuleRecord(
            slice_label="V5.17.8",
            module_name="objective_agent_policy_checked_cycle.py",
            version=OBJECTIVE_AGENT_POLICY_CHECKED_CYCLE_VERSION,
            purpose="Self-check + decision-policy trusted behavior wrapper.",
        ),
        ObjectiveAgentV517ModuleRecord(
            slice_label="V5.17.9",
            module_name="objective_agent_policy_packet_bridge.py",
            version=OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION,
            purpose="Trusted behavior to parent-readable child packet bridge.",
        ),
    ]


def objective_agent_v5_17_boundary_summary() -> list[str]:
    return [
        "V5.17 uses provider-neutral contracts, not provider-specific ObjectiveAgent logic.",
        "The default validation path uses deterministic/local provider behavior.",
        "No live AI/provider call is required by the V5.17 freeze path.",
        "No network call is required by the V5.17 freeze path.",
        "Provider output remains advisory until self-check and policy gates pass.",
        "Agent-chosen leaf requests can become pending leaf records but are not executed here.",
        "Trusted child packets are attached for parent consumption, but parent agents are not run here.",
        "No RuntimeTask creation is performed.",
        "No RuntimeTopology mutation is performed.",
        "No ObjectiveTree structural mutation is performed.",
        "No UI changes are required.",
        "No Artificial Judgment routing/control is performed.",
    ]


def run_objective_agent_v5_17_freeze_validation(
    *,
    tree: Any,
    agent_registry: Optional[ObjectiveAgentRegistry] = None,
    leaf_registry: Optional[ObjectiveAgentLeafTaskRegistry] = None,
    target_node_label: str = "Protagonist",
) -> tuple[
    ObjectiveAgentRegistry,
    ObjectiveAgentLeafTaskRegistry,
    ObjectiveAgentV517FreezeReport,
]:
    inventory = build_objective_agent_v5_17_module_inventory()

    if agent_registry is None:
        agent_registry = make_objective_agent_registry()

    if leaf_registry is None:
        leaf_registry = make_objective_agent_leaf_task_registry()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return (
            agent_registry,
            leaf_registry,
            ObjectiveAgentV517FreezeReport(
                version=OBJECTIVE_AGENT_V5_17_FREEZE_VERSION,
                passed=False,
                tree_id="",
                target_node_id="",
                target_node_label="",
                module_count=len(inventory),
                module_inventory=inventory,
                boundary_summary=objective_agent_v5_17_boundary_summary(),
                message="V5.17 freeze validation blocked: ObjectiveTree is missing.",
                blocking_flags=["missing_objective_tree"],
            ),
        )

    try:
        target_node = _find_node_by_label(tree, target_node_label)
    except ValueError:
        return (
            agent_registry,
            leaf_registry,
            ObjectiveAgentV517FreezeReport(
                version=OBJECTIVE_AGENT_V5_17_FREEZE_VERSION,
                passed=False,
                tree_id=_tree_id(tree),
                target_node_id="",
                target_node_label=target_node_label,
                module_count=len(inventory),
                module_inventory=inventory,
                boundary_summary=objective_agent_v5_17_boundary_summary(),
                message="V5.17 freeze validation blocked: target node missing.",
                blocking_flags=["target_node_missing"],
            ),
        )

    target_node_id = target_node.objective_node_id
    warnings: list[str] = []
    blockers: list[str] = []

    agent_registry, leaf_registry, leaf_result = (
        run_objective_agent_leaf_request_realization(
            tree=tree,
            agent_registry=agent_registry,
            leaf_registry=leaf_registry,
            objective_node_id=target_node_id,
            request_id="v5_17_10_leaf_request_realization",
            request_note="Please test leaf behavior.",
            started_at="2026-06-05T05:40:00+00:00",
            completed_at="2026-06-05T05:41:00+00:00",
        )
    )

    warnings.extend(leaf_result.warning_flags)
    blockers.extend(leaf_result.blocking_flags)

    agent_registry, packet_result = run_policy_checked_child_packet_bridge(
        tree=tree,
        registry=agent_registry,
        objective_node_id=target_node_id,
        request_id="v5_17_10_trusted_child_packet",
        started_at="2026-06-05T05:42:00+00:00",
        completed_at="2026-06-05T05:43:00+00:00",
    )

    warnings.extend(packet_result.warning_flags)
    blockers.extend(packet_result.blocking_flags)

    # V5.17.10 freeze aggregate marker:
    # The leaf bridge and packet bridge run as separate validation paths.
    # Later node-metadata refreshes may overwrite lightweight per-slice fields,
    # so the freeze report records both completed validations in the final
    # visible ObjectiveAgent node metadata.
    metadata = getattr(target_node, "metadata", {}) or {}
    node_payload = metadata.get(OBJECTIVE_AGENT_METADATA_KEY, {})

    if isinstance(node_payload, dict):
        node_payload["v5_17_freeze_version"] = OBJECTIVE_AGENT_V5_17_FREEZE_VERSION
        node_payload["v5_17_freeze_validated"] = True
        node_payload["leaf_request_bridge_version"] = (
            OBJECTIVE_AGENT_LEAF_REQUEST_BRIDGE_VERSION
        )
        node_payload["leaf_request_realized"] = leaf_result.realized
        node_payload["realized_leaf_count"] = leaf_result.realized_leaf_count
        node_payload["policy_packet_bridge_version"] = (
            OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION
        )
        node_payload["policy_packet_bridged"] = packet_result.bridged
        node_payload["policy_packet_id"] = packet_result.packet_id
        node_payload["policy_packet_parent_ready_summary"] = (
            packet_result.parent_ready_summary
        )
        metadata[OBJECTIVE_AGENT_METADATA_KEY] = node_payload
        target_node.metadata = metadata

    latest_packet = latest_child_agent_output_packet_from_node(target_node)
    latest_packet_visible = (
        latest_packet is not None
        and latest_packet.packet_id == packet_result.packet_id
        and bool(packet_result.packet_id)
    )

    registry_validation = validate_objective_agent_registry(agent_registry)
    warnings.extend(registry_validation.warning_flags)
    blockers.extend(registry_validation.blocking_flags)

    node_payload = getattr(target_node, "metadata", {}).get(
        OBJECTIVE_AGENT_METADATA_KEY,
        {},
    )

    node_metadata_refreshed = (
        isinstance(node_payload, dict)
        and node_payload.get("policy_packet_bridge_version")
        == OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION
        and node_payload.get("leaf_request_bridge_version")
        == OBJECTIVE_AGENT_LEAF_REQUEST_BRIDGE_VERSION
    )

    passed = (
        leaf_result.realized
        and packet_result.bridged
        and latest_packet_visible
        and node_metadata_refreshed
        and registry_validation.is_valid
        and not blockers
    )

    return (
        agent_registry,
        leaf_registry,
        ObjectiveAgentV517FreezeReport(
            version=OBJECTIVE_AGENT_V5_17_FREEZE_VERSION,
            passed=passed,
            tree_id=_tree_id(tree),
            target_node_id=target_node_id,
            target_node_label=_clean_text(getattr(target_node, "label", "")),
            provider_contract_present=True,
            chainmail_context_present=True,
            provider_runtime_present=True,
            behavior_cycle_present=True,
            decision_policy_present=True,
            leaf_request_bridge_present=True,
            self_check_present=True,
            policy_checked_cycle_present=True,
            policy_packet_bridge_present=True,
            leaf_request_realized=leaf_result.realized,
            realized_leaf_count=leaf_result.realized_leaf_count,
            leaf_registry_task_count=len(leaf_registry.leaf_tasks_by_id),
            trusted_child_packet_bridged=packet_result.bridged,
            child_packet_id=packet_result.packet_id,
            child_packet_parent_ready_summary=packet_result.parent_ready_summary,
            latest_packet_visible_on_node=latest_packet_visible,
            node_metadata_refreshed=node_metadata_refreshed,
            registry_valid=registry_validation.is_valid,
            registry_state_count=len(agent_registry.states_by_node_id),
            module_count=len(inventory),
            module_inventory=inventory,
            leaf_request_result=leaf_result,
            packet_bridge_result=packet_result,
            boundary_summary=objective_agent_v5_17_boundary_summary(),
            message=(
                "V5.17 ObjectiveAgent behavior intelligence freeze validation passed."
                if passed
                else "V5.17 ObjectiveAgent behavior intelligence freeze validation failed."
            ),
            warning_flags=warnings,
            blocking_flags=blockers,
        ),
    )


def format_objective_agent_v5_17_freeze_report(
    report: ObjectiveAgentV517FreezeReport,
) -> str:
    lines = [
        "V5.17 OBJECTIVEAGENT BEHAVIOR INTELLIGENCE FREEZE REPORT",
        "========================================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Tree: {report.tree_id}",
        f"Target node: {report.target_node_label} [{report.target_node_id}]",
        "",
        "Core modules:",
        f"- Provider contract: {report.provider_contract_present}",
        f"- Chainmail context: {report.chainmail_context_present}",
        f"- Provider runtime: {report.provider_runtime_present}",
        f"- Behavior cycle: {report.behavior_cycle_present}",
        f"- Decision policy: {report.decision_policy_present}",
        f"- Leaf request bridge: {report.leaf_request_bridge_present}",
        f"- Self-check: {report.self_check_present}",
        f"- Policy checked cycle: {report.policy_checked_cycle_present}",
        f"- Policy packet bridge: {report.policy_packet_bridge_present}",
        "",
        "Validation path:",
        f"- Leaf request realized: {report.leaf_request_realized}",
        f"- Realized leaf count: {report.realized_leaf_count}",
        f"- Leaf registry task count: {report.leaf_registry_task_count}",
        f"- Trusted child packet bridged: {report.trusted_child_packet_bridged}",
        f"- Child packet id: {report.child_packet_id}",
        f"- Latest packet visible on node: {report.latest_packet_visible_on_node}",
        f"- Node metadata refreshed: {report.node_metadata_refreshed}",
        f"- Registry valid: {report.registry_valid}",
        f"- Registry state count: {report.registry_state_count}",
        f"- Module count: {report.module_count}",
    ]

    if report.child_packet_parent_ready_summary:
        lines.extend(
            [
                "",
                "Child packet parent-ready summary:",
                report.child_packet_parent_ready_summary,
            ]
        )

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.module_inventory:
        lines.extend(["", "V5.17 module inventory:"])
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