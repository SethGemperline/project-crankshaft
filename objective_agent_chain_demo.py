from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from typing import Any, Optional

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_READY,
    build_objective_agent_state_for_node,
    objective_agent_state_with_cycle_record,
)
from objective_agent_higher_bridge import (
    build_and_attach_parent_agent_output_packet_from_registry,
    build_higher_agent_input_report,
)
from objective_agent_higher_runtime import (
    OBJECTIVE_AGENT_HIGHER_RUNTIME_VERSION,
    run_higher_agent_parent_packet_cycle,
)
from objective_agent_leaf_runtime import (
    build_name_options_leaf_delegation_request,
    delegate_execute_and_consume_leaf_for_agent,
)
from objective_agent_leaf_task import (
    ObjectiveAgentLeafTaskRegistry,
    make_objective_agent_leaf_task_registry,
)
from objective_agent_parent_bridge import (
    build_and_attach_child_agent_output_packet_from_registry,
    build_parent_agent_input_report,
)
from objective_agent_parent_runtime import (
    OBJECTIVE_AGENT_PARENT_RUNTIME_VERSION,
    run_parent_agent_child_packet_cycle,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    update_objective_agent_state_in_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.16.13
# END-TO-END OBJECTIVEAGENT CHAIN DEMO / VALIDATION CONTRACT
# ============================================================
#
# Purpose:
# - Package the V5.16 backend ObjectiveAgent chain into one deterministic
#   validation/demo path.
# - Prove a real Character System branch can run:
#     child agent leaf delegation ->
#     child output packets ->
#     parent agent child-packet cycle ->
#     parent output packet ->
#     root/higher parent-packet cycle.
# - Use synthetic ready parent/workstream packets for non-Character-System
#   root siblings so the root/higher cycle can complete without building every
#   branch's full child-agent leaf path yet.
#
# Boundary:
# - Backend chain demo/validation only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No old parent_synthesis.py / upward_synthesis.py artifact attachment.
# - No autonomous traversal beyond this explicit deterministic demo path.
# - No Judgment routing/control.


OBJECTIVE_AGENT_CHAIN_DEMO_VERSION = (
    "v5_16_13_end_to_end_objective_agent_chain_demo"
)

OBJECTIVE_AGENT_CHAIN_DEMO_SYNTHETIC_WORKSTREAM_SOURCE = (
    "v5_16_13_synthetic_ready_workstream_packet_fixture"
)


@dataclass(frozen=True)
class ObjectiveAgentChainDemoChildResult:
    child_label: str
    child_node_id: str
    agent_id: str

    leaf_delegated: bool
    leaf_task_id: str
    leaf_artifact_ref: str

    child_packet_built: bool
    child_packet_attached: bool
    child_packet_id: str

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentChainDemoWorkstreamResult:
    workstream_label: str
    workstream_node_id: str
    agent_id: str

    source: str
    parent_cycle_ran: bool
    parent_packet_built: bool
    parent_packet_attached: bool

    parent_artifact_ref: str = ""
    parent_packet_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentChainDemoResult:
    version: str
    ran: bool

    tree_id: str
    root_node_id: str
    root_label: str

    character_system_node_id: str
    character_system_agent_id: str = ""

    real_child_results: list[ObjectiveAgentChainDemoChildResult] = field(
        default_factory=list
    )
    workstream_results: list[ObjectiveAgentChainDemoWorkstreamResult] = field(
        default_factory=list
    )

    character_parent_cycle_ran: bool = False
    character_parent_packet_attached: bool = False

    higher_input_ready: bool = False
    higher_cycle_ran: bool = False
    root_agent_id: str = ""
    root_artifact_ref: str = ""

    final_summary: str = ""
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


def _time(prefix_hour: str, marker: str, suffix: str = "00") -> str:
    return f"2026-06-04T{prefix_hour}:{marker}:{suffix}+00:00"


def _make_synthetic_ready_workstream_state(*, node: Any, agent_id: str) -> Any:
    state = build_objective_agent_state_for_node(
        node=node,
        agent_id=agent_id,
        created_at="2026-06-04T23:30:00+00:00",
    )

    artifact_ref = (
        f"parent_agent_artifact_{node.objective_node_id}_"
        "synthetic_v5_16_13"
    )

    state = objective_agent_state_with_cycle_record(
        state,
        status_after=OBJECTIVE_AGENT_STATUS_READY,
        stop_reason="ready",
        cycle_note=f"{node.label} synthetic ready parent/workstream packet.",
        produced_artifact_refs=[artifact_ref],
        started_at="2026-06-04T23:31:00+00:00",
        completed_at="2026-06-04T23:32:00+00:00",
    )

    return replace(
        state,
        local_state_summary=(
            f"{node.label} synthetic parent/workstream agent summary for "
            "V5.16.13 end-to-end root readiness."
        ),
        latest_agent_artifact_ref=artifact_ref,
        metadata={
            **dict(state.metadata),
            "consumed_child_packet_count": 1,
            "consumed_child_labels": [f"{node.label} synthetic child packet"],
            "consumed_child_artifact_refs": [
                f"child_agent_artifact_{node.objective_node_id}_synthetic"
            ],
            "synthetic_source": (
                OBJECTIVE_AGENT_CHAIN_DEMO_SYNTHETIC_WORKSTREAM_SOURCE
            ),
        },
    )


def run_objective_agent_chain_demo(
    *,
    tree: Any,
    agent_registry: Optional[ObjectiveAgentRegistry] = None,
    leaf_registry: Optional[ObjectiveAgentLeafTaskRegistry] = None,
) -> tuple[
    ObjectiveAgentRegistry,
    ObjectiveAgentLeafTaskRegistry,
    ObjectiveAgentChainDemoResult,
]:
    """
    Run the deterministic V5.16 ObjectiveAgent chain demo.

    This helper explicitly validates the current architecture chain. It does
    not create runtime tasks, mutate tree structure, or call old synthesis.
    """

    if agent_registry is None:
        agent_registry = make_objective_agent_registry()

    if leaf_registry is None:
        leaf_registry = make_objective_agent_leaf_task_registry()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return (
            agent_registry,
            leaf_registry,
            ObjectiveAgentChainDemoResult(
                version=OBJECTIVE_AGENT_CHAIN_DEMO_VERSION,
                ran=False,
                tree_id="",
                root_node_id="",
                root_label="",
                character_system_node_id="",
                message="Cannot run ObjectiveAgent chain demo: ObjectiveTree is missing.",
                blocking_flags=["missing_objective_tree"],
            ),
        )

    root_id = tree.root_objective_node_id
    root_node = tree.get_node(root_id)
    character_system = _find_node_by_label(tree, "Character System")

    child_specs = [
        ("Protagonist", "00"),
        ("Antagonist / Opposition", "01"),
        ("Supporting Cast", "02"),
    ]

    child_results: list[ObjectiveAgentChainDemoChildResult] = []
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    for label, marker in child_specs:
        child_node = _find_node_by_label(tree, label)

        request = build_name_options_leaf_delegation_request(
            objective_node_id=child_node.objective_node_id,
            requested_by=OBJECTIVE_AGENT_CHAIN_DEMO_VERSION,
        )

        agent_registry, leaf_registry, delegation_result = (
            delegate_execute_and_consume_leaf_for_agent(
                tree=tree,
                agent_registry=agent_registry,
                leaf_registry=leaf_registry,
                request=request,
                created_at=_time("23", marker, "00"),
                executed_at=_time("23", marker, "10"),
                consumed_at=_time("23", marker, "20"),
            )
        )

        child_packet, child_attach = build_and_attach_child_agent_output_packet_from_registry(
            tree=tree,
            registry=agent_registry,
            child_node_id=child_node.objective_node_id,
            created_at=_time("23", marker, "30"),
            attached_at=_time("23", marker, "40"),
        )

        child_state = get_objective_agent_state_for_node(
            agent_registry,
            child_node.objective_node_id,
        )

        child_result = ObjectiveAgentChainDemoChildResult(
            child_label=label,
            child_node_id=child_node.objective_node_id,
            agent_id=child_state.agent_id if child_state else "",
            leaf_delegated=delegation_result.delegated,
            leaf_task_id=delegation_result.leaf_task_id,
            leaf_artifact_ref=delegation_result.artifact_ref,
            child_packet_built=child_packet.built,
            child_packet_attached=child_attach.attached,
            child_packet_id=child_packet.packet_id,
            warning_flags=[
                *delegation_result.warning_flags,
                *child_attach.warning_flags,
            ],
            blocking_flags=[
                *delegation_result.blocking_flags,
                *child_attach.blocking_flags,
            ],
        )

        child_results.append(child_result)
        warning_flags.extend(child_result.warning_flags)
        blocking_flags.extend(child_result.blocking_flags)

    parent_input_report = build_parent_agent_input_report(
        tree=tree,
        registry=agent_registry,
        parent_node_id=character_system.objective_node_id,
    )

    if not parent_input_report.ready_for_parent_agent_cycle:
        blocking_flags.extend(parent_input_report.blocking_flags)

    agent_registry, character_parent_cycle = run_parent_agent_child_packet_cycle(
        tree=tree,
        registry=agent_registry,
        parent_node_id=character_system.objective_node_id,
        started_at="2026-06-04T23:10:00+00:00",
        completed_at="2026-06-04T23:11:00+00:00",
    )

    warning_flags.extend(character_parent_cycle.warning_flags)
    blocking_flags.extend(character_parent_cycle.blocking_flags)

    character_parent_packet, character_parent_attach = (
        build_and_attach_parent_agent_output_packet_from_registry(
            tree=tree,
            registry=agent_registry,
            parent_node_id=character_system.objective_node_id,
            created_at="2026-06-04T23:12:00+00:00",
            attached_at="2026-06-04T23:13:00+00:00",
        )
    )

    warning_flags.extend(character_parent_attach.warning_flags)
    blocking_flags.extend(character_parent_attach.blocking_flags)

    workstream_results: list[ObjectiveAgentChainDemoWorkstreamResult] = []

    workstream_results.append(
        ObjectiveAgentChainDemoWorkstreamResult(
            workstream_label="Character System",
            workstream_node_id=character_system.objective_node_id,
            agent_id=character_parent_cycle.parent_agent_id,
            source="real_character_system_child_agent_chain",
            parent_cycle_ran=character_parent_cycle.ran,
            parent_packet_built=character_parent_packet.built,
            parent_packet_attached=character_parent_attach.attached,
            parent_artifact_ref=character_parent_cycle.artifact_ref,
            parent_packet_id=character_parent_packet.packet_id,
            warning_flags=[
                *character_parent_cycle.warning_flags,
                *character_parent_attach.warning_flags,
            ],
            blocking_flags=[
                *character_parent_cycle.blocking_flags,
                *character_parent_attach.blocking_flags,
            ],
        )
    )

    for workstream in tree.get_children(root_id):
        if workstream.objective_node_id == character_system.objective_node_id:
            continue

        synthetic_state = _make_synthetic_ready_workstream_state(
            node=workstream,
            agent_id=(
                f"agent_{workstream.objective_node_id}_synthetic_v5_16_13"
            ),
        )

        agent_registry = update_objective_agent_state_in_registry(
            registry=agent_registry,
            state=synthetic_state,
        )

        packet, attach_result = build_and_attach_parent_agent_output_packet_from_registry(
            tree=tree,
            registry=agent_registry,
            parent_node_id=workstream.objective_node_id,
            created_at="2026-06-04T23:35:00+00:00",
            attached_at="2026-06-04T23:36:00+00:00",
        )

        workstream_result = ObjectiveAgentChainDemoWorkstreamResult(
            workstream_label=workstream.label,
            workstream_node_id=workstream.objective_node_id,
            agent_id=synthetic_state.agent_id,
            source=OBJECTIVE_AGENT_CHAIN_DEMO_SYNTHETIC_WORKSTREAM_SOURCE,
            parent_cycle_ran=True,
            parent_packet_built=packet.built,
            parent_packet_attached=attach_result.attached,
            parent_artifact_ref=synthetic_state.latest_agent_artifact_ref,
            parent_packet_id=packet.packet_id,
            warning_flags=list(attach_result.warning_flags),
            blocking_flags=list(attach_result.blocking_flags),
        )

        workstream_results.append(workstream_result)
        warning_flags.extend(workstream_result.warning_flags)
        blocking_flags.extend(workstream_result.blocking_flags)

    higher_input_report = build_higher_agent_input_report(
        tree=tree,
        registry=agent_registry,
        higher_node_id=root_id,
    )

    if not higher_input_report.ready_for_higher_agent_cycle:
        blocking_flags.extend(higher_input_report.blocking_flags)

    agent_registry, higher_result = run_higher_agent_parent_packet_cycle(
        tree=tree,
        registry=agent_registry,
        higher_node_id=root_id,
        started_at="2026-06-04T23:50:00+00:00",
        completed_at="2026-06-04T23:51:00+00:00",
    )

    warning_flags.extend(higher_result.warning_flags)
    blocking_flags.extend(higher_result.blocking_flags)

    root_state = get_objective_agent_state_for_node(agent_registry, root_id)

    root_payload = getattr(root_node, "metadata", {}).get(
        OBJECTIVE_AGENT_METADATA_KEY,
        {},
    )

    if isinstance(root_payload, dict):
        root_payload["chain_demo_version"] = OBJECTIVE_AGENT_CHAIN_DEMO_VERSION
        root_payload["chain_demo_real_branch"] = "Character System"
        root_payload["chain_demo_root_artifact_ref"] = higher_result.artifact_ref
        root_node.metadata[OBJECTIVE_AGENT_METADATA_KEY] = root_payload

    ran = (
        all(child.leaf_delegated for child in child_results)
        and all(child.child_packet_built for child in child_results)
        and all(child.child_packet_attached for child in child_results)
        and character_parent_cycle.ran
        and character_parent_packet.built
        and character_parent_attach.attached
        and higher_input_report.ready_for_higher_agent_cycle
        and higher_result.ran
        and not blocking_flags
    )

    final_summary = (
        f"V5.16.13 chain demo completed: {len(child_results)} real Character "
        f"System child agents produced leaf-backed child packets; Character "
        f"System parent agent produced a parent packet; root/higher agent "
        f"produced {higher_result.artifact_ref}."
        if ran
        else "V5.16.13 chain demo did not complete cleanly."
    )

    return (
        agent_registry,
        leaf_registry,
        ObjectiveAgentChainDemoResult(
            version=OBJECTIVE_AGENT_CHAIN_DEMO_VERSION,
            ran=ran,
            tree_id=_tree_id(tree),
            root_node_id=root_id,
            root_label=root_node.label,
            character_system_node_id=character_system.objective_node_id,
            character_system_agent_id=character_parent_cycle.parent_agent_id,
            real_child_results=child_results,
            workstream_results=workstream_results,
            character_parent_cycle_ran=character_parent_cycle.ran,
            character_parent_packet_attached=character_parent_attach.attached,
            higher_input_ready=higher_input_report.ready_for_higher_agent_cycle,
            higher_cycle_ran=higher_result.ran,
            root_agent_id=root_state.agent_id if root_state else "",
            root_artifact_ref=higher_result.artifact_ref,
            final_summary=final_summary,
            message=final_summary,
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        ),
    )


def format_objective_agent_chain_demo_result(
    result: ObjectiveAgentChainDemoResult,
) -> str:
    lines = [
        "OBJECTIVE AGENT CHAIN DEMO RESULT",
        "=================================",
        f"Version: {result.version}",
        f"Ran: {result.ran}",
        f"Root: {result.root_label} [{result.root_node_id}]",
        f"Root agent: {result.root_agent_id}",
        f"Root artifact: {result.root_artifact_ref}",
        f"Character System agent: {result.character_system_agent_id}",
        f"Real child results: {len(result.real_child_results)}",
        f"Workstream results: {len(result.workstream_results)}",
        f"Character parent cycle ran: {result.character_parent_cycle_ran}",
        f"Character parent packet attached: {result.character_parent_packet_attached}",
        f"Higher input ready: {result.higher_input_ready}",
        f"Higher cycle ran: {result.higher_cycle_ran}",
    ]

    if result.final_summary:
        lines.extend(["", "Final summary:", result.final_summary])

    if result.real_child_results:
        lines.extend(["", "Real Character System child chain:"])
        for child in result.real_child_results:
            lines.append(
                f"- {child.child_label}: leaf={child.leaf_delegated}, "
                f"packet={child.child_packet_built}/{child.child_packet_attached}, "
                f"artifact={child.leaf_artifact_ref}"
            )

    if result.workstream_results:
        lines.extend(["", "Root workstream packet chain:"])
        for workstream in result.workstream_results:
            lines.append(
                f"- {workstream.workstream_label}: source={workstream.source}, "
                f"packet={workstream.parent_packet_built}/"
                f"{workstream.parent_packet_attached}, "
                f"artifact={workstream.parent_artifact_ref}"
            )

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()