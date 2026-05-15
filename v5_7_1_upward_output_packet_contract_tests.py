from __future__ import annotations

import inspect

from upward_synthesis import (
    UPWARD_COMPLETENESS_PARENT_READY,
    UPWARD_COMPLETENESS_PARTIAL,
    UPWARD_SYNTHESIS_VERSION,
    UpwardOutputPacket,
    build_upward_output_packet_from_child_summary,
    format_upward_output_packet_summary,
    packet_is_parent_ready,
    validate_upward_output_packet,
)


# ============================================================
# PROJECT CRANKSHAFT V5.7.1
# UPWARD OUTPUT PACKET CONTRACT TESTS
# ============================================================
#
# Purpose:
# - Prove child-level meaningful outputs can be packaged upward.
# - Prove the packet contract is parent-readable.
# - Prove validation distinguishes usable packets from missing/blocked packets.
#
# Boundary:
# - Contract/helper only.
# - No UI.
# - No AI call.
# - No ObjectiveTree mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No artifact attachment.
# - No Judgment routing.
# - No global memory flooding.


def build_meaningful_protagonist_packet() -> UpwardOutputPacket:
    return build_upward_output_packet_from_child_summary(
        packet_id="upward_packet_test_protagonist",
        source_objective_node_id="node_protagonist",
        parent_objective_node_id="node_character_system",
        source_label="Protagonist",
        source_structural_role="child_objective",
        objective_answered=(
            "Define the protagonist's external goal, internal pressure, and arc seed."
        ),
        artifact_text=(
            "Mara wants to recover her missing brother from the city archive, "
            "but her deeper arc is learning that loyalty without judgment turns "
            "her into a tool for stronger personalities."
        ),
        parent_ready_summary=(
            "Mara is a loyalty-driven protagonist whose external goal is to "
            "recover her brother and whose internal conflict is learning when "
            "to stop obeying people who exploit her loyalty."
        ),
        key_decisions=[
            "External goal: recover missing brother from the city archive.",
            "Internal pressure: loyalty conflicts with independent judgment.",
            "Arc seed: learns to distinguish loyalty from obedience.",
        ],
        assumptions=[
            "The missing brother remains emotionally central to the plot.",
            "The city archive is a major story location.",
        ],
        open_questions=[
            "Does Mara know who took her brother at the start?",
        ],
        conflicts_or_risks=[
            "Risk: loyalty theme may overlap too strongly with antagonist control theme.",
        ],
        reusable_context=[
            "Use Mara's loyalty pressure in protagonist/antagonist conflict design.",
            "Archive setting can link character motivation to world context.",
        ],
        completeness_status=UPWARD_COMPLETENESS_PARTIAL,
        suggested_parent_use=(
            "Use as the protagonist component of the Character System Package."
        ),
        source_run_ref="manual_fixture_v5_7_1_protagonist",
        metadata={
            "fixture_kind": "meaningful_child_output",
            "demo_branch": "Character System",
        },
    )


def test_upward_synthesis_version_exists() -> None:
    assert UPWARD_SYNTHESIS_VERSION == "v5_7_1_upward_output_packet_contract"

    print("PASS: upward_synthesis_version_exists")
    print()


def test_build_upward_packet_from_meaningful_child_summary() -> None:
    packet = build_meaningful_protagonist_packet()

    assert packet.packet_id == "upward_packet_test_protagonist"
    assert packet.source_objective_node_id == "node_protagonist"
    assert packet.parent_objective_node_id == "node_character_system"
    assert packet.source_label == "Protagonist"
    assert packet.source_structural_role == "child_objective"
    assert "external goal" in packet.objective_answered
    assert "loyalty-driven protagonist" in packet.parent_ready_summary
    assert len(packet.key_decisions) == 3
    assert len(packet.assumptions) == 2
    assert len(packet.open_questions) == 1
    assert len(packet.conflicts_or_risks) == 1
    assert len(packet.reusable_context) == 2
    assert packet.completeness_status == UPWARD_COMPLETENESS_PARTIAL
    assert packet.source_run_ref == "manual_fixture_v5_7_1_protagonist"

    packet_dict = packet.to_dict()

    assert packet_dict["source_label"] == "Protagonist"
    assert packet_dict["metadata"]["fixture_kind"] == "meaningful_child_output"

    print("PASS: build_upward_packet_from_meaningful_child_summary")
    print()


def test_validate_upward_packet_reports_usable_partial_packet() -> None:
    packet = build_meaningful_protagonist_packet()
    validation = validate_upward_output_packet(packet)

    assert validation.is_valid
    assert not validation.blocking_flags

    # Partial packet has an open question, which is allowed and useful upward.
    assert validation.warning_flags == []

    print("PASS: validate_upward_packet_reports_usable_partial_packet")
    print()


def test_parent_ready_packet_helper_requires_parent_ready_status() -> None:
    partial_packet = build_meaningful_protagonist_packet()

    parent_ready_packet = build_upward_output_packet_from_child_summary(
        packet_id="upward_packet_test_antagonist",
        source_objective_node_id="node_antagonist",
        parent_objective_node_id="node_character_system",
        source_label="Antagonist / Opposition",
        source_structural_role="child_objective",
        objective_answered="Define the main opposing force and pressure method.",
        artifact_text=(
            "The antagonist controls access to the archive and pressures Mara "
            "by offering selective truths about her brother."
        ),
        parent_ready_summary=(
            "The antagonist functions as gatekeeper and manipulator, forcing "
            "Mara to decide whether loyalty requires trust or verification."
        ),
        key_decisions=[
            "Opposition role: gatekeeper of archive access.",
            "Pressure method: selective truth and emotional leverage.",
        ],
        assumptions=[
            "The antagonist knows more about the brother than Mara does.",
        ],
        open_questions=[],
        conflicts_or_risks=[],
        reusable_context=[
            "Use antagonist pressure to test Mara's loyalty/judgment arc.",
        ],
        completeness_status=UPWARD_COMPLETENESS_PARENT_READY,
        suggested_parent_use="Use as opposition component of Character System Package.",
    )

    assert packet_is_parent_ready(partial_packet) is False
    assert packet_is_parent_ready(parent_ready_packet) is True

    print("PASS: parent_ready_packet_helper_requires_parent_ready_status")
    print()


def test_invalid_packet_missing_parent_summary_blocks_validation() -> None:
    packet = build_upward_output_packet_from_child_summary(
        packet_id="upward_packet_invalid_missing_summary",
        source_objective_node_id="node_supporting_cast",
        parent_objective_node_id="node_character_system",
        source_label="Supporting Cast",
        source_structural_role="child_objective",
        objective_answered="Identify supporting cast story functions.",
        artifact_text="Friend, rival, and mentor roles exist.",
        parent_ready_summary="",
        completeness_status=UPWARD_COMPLETENESS_PARENT_READY,
    )

    validation = validate_upward_output_packet(packet)

    assert not validation.is_valid
    assert "missing_parent_ready_summary" in validation.blocking_flags

    print("PASS: invalid_packet_missing_parent_summary_blocks_validation")
    print()


def test_format_upward_packet_summary_is_parent_readable() -> None:
    packet = build_meaningful_protagonist_packet()
    text = format_upward_output_packet_summary(packet)

    assert "UPWARD OUTPUT PACKET" in text
    assert "Version: v5_7_1_upward_output_packet_contract" in text
    assert "Source: Protagonist" in text
    assert "Parent Node ID: node_character_system" in text
    assert "Parent-Ready Summary:" in text
    assert "Mara is a loyalty-driven protagonist" in text
    assert "Key Decisions:" in text
    assert "Assumptions:" in text
    assert "Open Questions:" in text
    assert "Conflicts / Risks:" in text
    assert "Reusable Context:" in text
    assert "Use as the protagonist component" in text

    print("PASS: format_upward_packet_summary_is_parent_readable")
    print()


def test_v5_7_1_preserves_contract_only_boundary() -> None:
    methods = [
        build_upward_output_packet_from_child_summary,
        validate_upward_output_packet,
        format_upward_output_packet_summary,
        packet_is_parent_ready,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
        "request_ai_decomposition_proposal(",
        "create_parent_orchestration_unit(",
        "add_child_work_assignment(",
        "approve_decomposition_proposal_into_parent_assignments(",
        "create_runtime_task(",
        "execute_runtime_task_with_microcycle(",
        "build_runtime_topology_from_cycle(",
        "apply_objective_tree_preview_to_tree(",
        "link_parent_orchestration_to_objective_tree(",
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
        "assign_triad_to_objective_node(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_7_1_preserves_contract_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.7.1 UPWARD OUTPUT PACKET CONTRACT TESTS")
    print("=" * 80)
    print()

    test_upward_synthesis_version_exists()
    test_build_upward_packet_from_meaningful_child_summary()
    test_validate_upward_packet_reports_usable_partial_packet()
    test_parent_ready_packet_helper_requires_parent_ready_status()
    test_invalid_packet_missing_parent_summary_blocks_validation()
    test_format_upward_packet_summary_is_parent_readable()
    test_v5_7_1_preserves_contract_only_boundary()

    print("=" * 80)
    print("ALL V5.7.1 UPWARD OUTPUT PACKET CONTRACT TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()