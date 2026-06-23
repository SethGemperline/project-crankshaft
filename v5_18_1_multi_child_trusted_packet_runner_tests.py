from __future__ import annotations

import inspect

from objective_agent_parent_bridge import latest_child_agent_output_packet_from_node
from objective_agent_policy_checked_cycle import (
    OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_TRUSTED,
)
from objective_agent_policy_packet_bridge import (
    OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION,
)
from objective_agent_provider_contract import (
    OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
    OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
    OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF,
    ObjectiveAgentLeafRequestDraft,
    ObjectiveAgentSelfCheck,
    build_objective_agent_structured_result,
    build_provider_response_from_structured_result,
)
from objective_agent_multi_child_runner import (
    OBJECTIVE_AGENT_MULTI_CHILD_RUNNER_VERSION,
    build_child_packet_run_record_from_bridge_result,
    format_multi_child_packet_run_report,
    run_trusted_packet_bridge_for_immediate_children,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.18.1
# MULTI-CHILD TRUSTED PACKET RUNNER TESTS
# ============================================================
#
# What this test proves:
# - A selected parent node can run trusted packet generation across all
#   immediate children.
# - Character System can prepare Protagonist, Antagonist / Opposition,
#   and Supporting Cast packets.
# - The parent does not consume those packets yet.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No parent consumption yet.
# - No Judgment routing/control.


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def child_ids_snapshot(tree) -> dict[str, list[str]]:
    return {
        node_id: list(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }


def test_multi_child_runner_contract_exists() -> None:
    import objective_agent_multi_child_runner

    source = inspect.getsource(objective_agent_multi_child_runner)

    assert (
        OBJECTIVE_AGENT_MULTI_CHILD_RUNNER_VERSION
        == "v5_18_1_multi_child_trusted_packet_runner"
    )
    assert "class ObjectiveAgentChildPacketRunRecord" in source
    assert "class ObjectiveAgentMultiChildPacketRunReport" in source
    assert "def run_trusted_packet_bridge_for_immediate_children" in source
    assert "def format_multi_child_packet_run_report" in source

    print("PASS: multi_child_runner_contract_exists")
    print()


def test_character_system_children_all_produce_trusted_packets() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    structure_before = child_ids_snapshot(tree)

    child_labels = [
        tree.get_node(child_id).label
        for child_id in character_system.child_objective_node_ids
    ]

    assert child_labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    registry = make_objective_agent_registry()

    registry, report = run_trusted_packet_bridge_for_immediate_children(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        request_id_prefix="v5_18_1_character_children",
        started_at="2026-06-05T06:00:00+00:00",
        completed_at="2026-06-05T06:01:00+00:00",
    )

    assert report.ran is True
    assert report.version == OBJECTIVE_AGENT_MULTI_CHILD_RUNNER_VERSION
    assert report.parent_node_label == "Character System"
    assert report.immediate_child_count == 3
    assert report.attempted_child_count == 3
    assert report.trusted_child_count == 3
    assert report.packet_ready_child_count == 3
    assert report.blocked_child_count == 0
    assert report.missing_child_node_ids == []
    assert report.blocked_child_node_ids == []
    assert report.registry_valid is True
    assert report.registry_state_count == 3
    assert len(report.child_records) == 3

    record_labels = [record.child_node_label for record in report.child_records]

    assert record_labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    for record in report.child_records:
        assert record.attempted is True
        assert record.packet_ready is True
        assert record.trusted is True
        assert record.packet_id
        assert record.parent_ready_summary
        assert record.latest_agent_artifact_ref
        assert record.bridge_result is not None
        assert record.bridge_result.bridged is True
        assert record.bridge_result.trusted_status == (
            OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_TRUSTED
        )

        child_node = tree.get_node(record.child_node_id)
        packet = latest_child_agent_output_packet_from_node(child_node)

        assert packet is not None
        assert packet.packet_id == record.packet_id
        assert packet.parent_ready_summary == record.parent_ready_summary

        state = get_objective_agent_state_for_node(
            registry,
            record.child_node_id,
        )

        assert state is not None
        assert state.metadata["policy_packet_bridge_version"] == (
            OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION
        )
        assert state.metadata["policy_packet_id"] == record.packet_id
        assert state.metadata["policy_packet_attached"] is True

    assert set(report.trusted_child_node_ids) == set(
        character_system.child_objective_node_ids
    )

    # Important V5.18.1 boundary: child packets are prepared, but tree structure is not changed.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: character_system_children_all_produce_trusted_packets")
    print(format_multi_child_packet_run_report(report))
    print()


def test_multi_child_runner_blocks_missing_parent_node() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, report = run_trusted_packet_bridge_for_immediate_children(
        tree=tree,
        registry=registry,
        parent_node_id="missing_parent",
    )

    assert report.ran is False
    assert "parent_node_missing" in report.blocking_flags
    assert registry.states_by_node_id == {}

    print("PASS: multi_child_runner_blocks_missing_parent_node")
    print()


def test_multi_child_runner_blocks_parent_with_no_immediate_children() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    registry = make_objective_agent_registry()

    # The current demo may eventually give Protagonist children.
    # For this test, create a temporary isolated no-child node by clearing
    # only the selected node's child list and restoring it afterward.
    original_children = list(protagonist.child_objective_node_ids)
    protagonist.child_objective_node_ids = []

    try:
        registry, report = run_trusted_packet_bridge_for_immediate_children(
            tree=tree,
            registry=registry,
            parent_node_id=protagonist.objective_node_id,
        )

        assert report.ran is False
        assert "parent_has_no_immediate_children" in report.blocking_flags
        assert registry.states_by_node_id == {}

    finally:
        protagonist.child_objective_node_ids = original_children

    print("PASS: multi_child_runner_blocks_parent_with_no_immediate_children")
    print()


def test_multi_child_runner_reports_blocked_child_without_blocking_other_children() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    def selectively_bad_adapter(request):
        if request.objective_node_id == protagonist.objective_node_id:
            structured = build_objective_agent_structured_result(
                decision_type=OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
                artifact_title="Weak protagonist artifact",
                artifact_summary="Weak but structurally valid summary.",
                artifact_text="Weak but structurally valid body.",
                confidence=0.2,
                next_recommended_action="save_state",
                self_check=ObjectiveAgentSelfCheck(
                    matches_assignment=True,
                    respects_parent_objective=True,
                    sufficient_for_next_step=False,
                    confidence=0.2,
                    drift_risk="medium",
                    sibling_conflict_risk="unknown",
                ),
            )

            return build_provider_response_from_structured_result(
                request_id=request.request_id,
                provider_profile=request.provider_profile,
                structured_result=structured,
                raw_text="selectively bad protagonist result",
            )

        structured = build_objective_agent_structured_result(
            decision_type=OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
            artifact_title=f"{request.objective_node_label} artifact",
            artifact_summary=f"{request.objective_node_label} valid summary.",
            artifact_text=f"{request.objective_node_label} valid artifact body.",
            confidence=0.8,
            next_recommended_action="save_state",
            self_check=ObjectiveAgentSelfCheck(
                matches_assignment=True,
                respects_parent_objective=True,
                sufficient_for_next_step=True,
                confidence=0.8,
                drift_risk="low",
                sibling_conflict_risk="low",
            ),
        )

        return build_provider_response_from_structured_result(
            request_id=request.request_id,
            provider_profile=request.provider_profile,
            structured_result=structured,
            raw_text="valid sibling result",
        )

    registry, report = run_trusted_packet_bridge_for_immediate_children(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        adapter=selectively_bad_adapter,
        request_id_prefix="v5_18_1_selective_failure",
        started_at="2026-06-05T06:02:00+00:00",
        completed_at="2026-06-05T06:03:00+00:00",
    )

    assert report.ran is False
    assert report.immediate_child_count == 3
    assert report.attempted_child_count == 3
    assert report.packet_ready_child_count == 2
    assert report.trusted_child_count == 2
    assert report.blocked_child_count == 1
    assert protagonist.objective_node_id in report.blocked_child_node_ids
    assert report.blocking_flags

    successful_records = [
        record
        for record in report.child_records
        if record.packet_ready
    ]

    assert len(successful_records) == 2

    for record in successful_records:
        assert record.child_node_label in {
            "Antagonist / Opposition",
            "Supporting Cast",
        }

    print("PASS: multi_child_runner_reports_blocked_child_without_blocking_other_children")
    print()


def test_child_packet_run_record_from_bridge_result_preserves_summary() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    protagonist_id = character_system.child_objective_node_ids[0]

    registry = make_objective_agent_registry()

    registry, report = run_trusted_packet_bridge_for_immediate_children(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        request_id_prefix="v5_18_1_record_check",
    )

    assert report.ran is True

    protagonist_record = [
        record
        for record in report.child_records
        if record.child_node_id == protagonist_id
    ][0]

    rebuilt_record = build_child_packet_run_record_from_bridge_result(
        tree=tree,
        child_node_id=protagonist_id,
        bridge_result=protagonist_record.bridge_result,
    )

    assert rebuilt_record.child_node_id == protagonist_record.child_node_id
    assert rebuilt_record.child_node_label == protagonist_record.child_node_label
    assert rebuilt_record.packet_id == protagonist_record.packet_id
    assert rebuilt_record.parent_ready_summary == (
        protagonist_record.parent_ready_summary
    )
    assert rebuilt_record.trusted is True
    assert rebuilt_record.packet_ready is True

    print("PASS: child_packet_run_record_from_bridge_result_preserves_summary")
    print()


def test_v5_18_1_preserves_architecture_boundaries() -> None:
    import objective_agent_multi_child_runner

    source = inspect.getsource(objective_agent_multi_child_runner)

    forbidden = [
        "from runtime_task import",
        "import runtime_task",
        "from runtime_topology import",
        "import runtime_topology",
        "RuntimeTask(",
        "RuntimeTopology(",
        "request_ai_decomposition_proposal",
        "request_grounded_node_ai_collaboration_turn",
        "OllamaAIDecompositionClient",
        "tk.",
        "messagebox",
        "attach_parent_synthesis_artifact_to_objective_node(",
        "generate_higher_synthesis_root_draft_from_packet(",
        "build_parent_workstream_synthesis_artifact_from_immediate_sources(",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle",
        "execute_and_update_objective_agent_leaf_task",
        "run_parent_agent_child_packet_cycle(",
        "cosine_similarity",
        "from embedding",
        "import embedding",
        "get_embedding",
        "build_embedding",
        "import requests",
        "from requests",
        "requests.get(",
        "requests.post(",
        "requests.request(",
        "urllib",
        "httpx",
        "aiohttp",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_18_1_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_multi_child_runner_contract_exists()
    test_character_system_children_all_produce_trusted_packets()
    test_multi_child_runner_blocks_missing_parent_node()
    test_multi_child_runner_blocks_parent_with_no_immediate_children()
    test_multi_child_runner_reports_blocked_child_without_blocking_other_children()
    test_child_packet_run_record_from_bridge_result_preserves_summary()
    test_v5_18_1_preserves_architecture_boundaries()

    print("ALL V5.18.1 MULTI-CHILD TRUSTED PACKET RUNNER TESTS PASSED")