from __future__ import annotations

import inspect

from upward_synthesis import (
    PARENT_SYNTHESIS_PACKET_VERSION,
    PARENT_SYNTHESIS_STATUS_DRAFT,
    UPWARD_COMPLETENESS_PARENT_READY,
    UPWARD_COMPLETENESS_PARTIAL,
    build_parent_synthesis_packet_for_selected_node,
    build_upward_output_packet_from_child_summary,
    format_parent_synthesis_packet_preview,
    parent_synthesis_packet_is_review_ready,
    validate_parent_synthesis_packet,
)


# ============================================================
# PROJECT CRANKSHAFT V5.7.2
# SELECTED PARENT SYNTHESIS PACKET BUILDER TESTS
# ============================================================
#
# Purpose:
# - Prove immediate child upward packets can be gathered under a selected parent.
# - Prove the selected parent synthesis packet is previewable before synthesis.
# - Prove conflicts, gaps, and open questions are surfaced for operator review.
#
# Boundary:
# - Packet-builder only.
# - No UI.
# - No AI call.
# - No ObjectiveTree mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No artifact attachment.
# - No autonomous approval.
# - No Judgment routing.
# - No global memory flooding.


def build_character_system_child_packets():
    protagonist = build_upward_output_packet_from_child_summary(
        packet_id="upward_packet_protagonist_v5_7_2",
        source_objective_node_id="node_protagonist",
        parent_objective_node_id="node_character_system",
        source_label="Protagonist",
        source_structural_role="child_objective",
        objective_answered="Define the protagonist's goal, pressure, and arc seed.",
        artifact_text=(
            "Mara wants to recover her missing brother from the city archive. "
            "Her deeper pressure is that loyalty keeps turning into obedience."
        ),
        parent_ready_summary=(
            "Mara is a loyalty-driven protagonist whose external goal is to "
            "recover her brother and whose internal arc is learning when loyalty "
            "requires independent judgment."
        ),
        key_decisions=[
            "External goal: recover missing brother.",
            "Arc seed: loyalty versus independent judgment.",
        ],
        assumptions=[
            "The city archive remains a central plot location.",
        ],
        open_questions=[
            "Does Mara know who took her brother at the start?",
        ],
        conflicts_or_risks=[
            "Risk: loyalty arc may overlap with antagonist manipulation theme.",
        ],
        reusable_context=[
            "Use Mara's loyalty pressure in every major antagonist encounter.",
        ],
        completeness_status=UPWARD_COMPLETENESS_PARTIAL,
        suggested_parent_use="Use as protagonist component of Character System Package.",
    )

    antagonist = build_upward_output_packet_from_child_summary(
        packet_id="upward_packet_antagonist_v5_7_2",
        source_objective_node_id="node_antagonist",
        parent_objective_node_id="node_character_system",
        source_label="Antagonist / Opposition",
        source_structural_role="child_objective",
        objective_answered="Define the opposing force and pressure method.",
        artifact_text=(
            "The antagonist controls access to the archive and pressures Mara by "
            "offering selective truths about her brother."
        ),
        parent_ready_summary=(
            "The antagonist is an archive gatekeeper who manipulates Mara through "
            "partial truths, forcing her to test loyalty against verification."
        ),
        key_decisions=[
            "Opposition role: archive gatekeeper.",
            "Pressure method: selective truth.",
        ],
        assumptions=[
            "The antagonist knows more about the missing brother than Mara does.",
        ],
        open_questions=[],
        conflicts_or_risks=[
            "Risk: antagonist may become too abstract unless tied to visible action.",
        ],
        reusable_context=[
            "Use the antagonist as the main pressure test for Mara's judgment.",
        ],
        completeness_status=UPWARD_COMPLETENESS_PARENT_READY,
        suggested_parent_use="Use as opposition component of Character System Package.",
    )

    supporting_cast = build_upward_output_packet_from_child_summary(
        packet_id="upward_packet_supporting_cast_v5_7_2",
        source_objective_node_id="node_supporting_cast",
        parent_objective_node_id="node_character_system",
        source_label="Supporting Cast",
        source_structural_role="child_objective",
        objective_answered="Identify supporting cast story functions.",
        artifact_text=(
            "A skeptical archivist friend challenges Mara's assumptions. A rival "
            "searcher competes for the same archive records. A mentor figure knows "
            "old city rules but withholds context."
        ),
        parent_ready_summary=(
            "Supporting cast should triangulate Mara's loyalty/judgment arc: "
            "friend challenges assumptions, rival creates urgency, mentor provides "
            "partial context."
        ),
        key_decisions=[
            "Friend function: challenge assumptions.",
            "Rival function: create urgency and competition.",
            "Mentor function: provide partial context.",
        ],
        assumptions=[
            "Supporting cast should serve the central character arc, not sprawl.",
        ],
        open_questions=[
            "Should the mentor be trustworthy or compromised?",
        ],
        conflicts_or_risks=[],
        reusable_context=[
            "Use supporting cast to externalize Mara's internal judgment conflict.",
        ],
        completeness_status=UPWARD_COMPLETENESS_PARTIAL,
        suggested_parent_use="Use as supporting cast component of Character System Package.",
    )

    return [protagonist, antagonist, supporting_cast]


def test_parent_synthesis_packet_version_exists() -> None:
    assert (
        PARENT_SYNTHESIS_PACKET_VERSION
        == "v5_7_2_selected_parent_synthesis_packet_builder"
    )

    print("PASS: parent_synthesis_packet_version_exists")
    print()


def test_build_parent_synthesis_packet_from_character_system_child_packets() -> None:
    child_packets = build_character_system_child_packets()

    packet = build_parent_synthesis_packet_for_selected_node(
        synthesis_packet_id="parent_synthesis_packet_character_system_v5_7_2",
        selected_parent_node_id="node_character_system",
        selected_parent_label="Character System",
        selected_parent_objective=(
            "Integrate protagonist, opposition, and supporting cast into a coherent "
            "Character System Package."
        ),
        parent_lineage=["Write a Novel", "Character System"],
        child_packets=child_packets,
        operator_notes=[
            "Keep the package focused on character function, not full plot summary.",
        ],
        synthesis_instructions=(
            "Create a Character System Package that explains how the protagonist, "
            "antagonist, and supporting cast interact to pressure the main arc."
        ),
        recommended_synthesis_artifact_type="Character System Package",
        metadata={
            "demo_branch": "Character System",
            "fixture_kind": "meaningful_child_packets",
        },
    )

    assert packet.synthesis_packet_id == "parent_synthesis_packet_character_system_v5_7_2"
    assert packet.selected_parent_node_id == "node_character_system"
    assert packet.selected_parent_label == "Character System"
    assert packet.status == PARENT_SYNTHESIS_STATUS_DRAFT
    assert packet.recommended_synthesis_artifact_type == "Character System Package"
    assert packet.parent_lineage in (
        ["Write a Novel", "Character System"],
        ["Story Outline", "Character System"],
    )
    assert len(packet.child_packet_refs) == 3
    assert len(packet.child_packet_summaries) == 3

    assert "upward_packet_protagonist_v5_7_2" in packet.child_packet_refs
    assert "upward_packet_antagonist_v5_7_2" in packet.child_packet_refs
    assert "upward_packet_supporting_cast_v5_7_2" in packet.child_packet_refs

    assert any("Mara is a loyalty-driven protagonist" in summary for summary in packet.child_packet_summaries)
    assert any("archive gatekeeper" in summary for summary in packet.child_packet_summaries)
    assert any("Supporting cast should triangulate" in summary for summary in packet.child_packet_summaries)

    print("PASS: build_parent_synthesis_packet_from_character_system_child_packets")
    print()


def test_parent_synthesis_packet_detects_conflicts_gaps_and_open_questions() -> None:
    child_packets = build_character_system_child_packets()

    packet = build_parent_synthesis_packet_for_selected_node(
        selected_parent_node_id="node_character_system",
        selected_parent_label="Character System",
        selected_parent_objective="Build the Character System Package.",
        parent_lineage=["Write a Novel", "Character System"],
        child_packets=child_packets,
        synthesis_instructions="Synthesize the child packets into one package.",
        recommended_synthesis_artifact_type="Character System Package",
    )

    assert any("Protagonist: Risk: loyalty arc" in conflict for conflict in packet.detected_conflicts)
    assert any("Antagonist / Opposition: Risk: antagonist" in conflict for conflict in packet.detected_conflicts)

    assert any("Protagonist: Does Mara know" in question for question in packet.detected_open_questions)
    assert any("Supporting Cast: Should the mentor" in question for question in packet.detected_open_questions)

    # Partial packets are allowed into the preview packet, but questions/risks
    # make the packet review-worthy before synthesis.
    validation = validate_parent_synthesis_packet(packet)

    assert validation.is_valid
    assert "packet_has_detected_conflicts" in validation.warning_flags
    assert "packet_has_detected_open_questions" in validation.warning_flags
    assert parent_synthesis_packet_is_review_ready(packet) is True

    print("PASS: parent_synthesis_packet_detects_conflicts_gaps_and_open_questions")
    print()


def test_parent_synthesis_packet_blocks_empty_child_packet_set() -> None:
    packet = build_parent_synthesis_packet_for_selected_node(
        synthesis_packet_id="parent_synthesis_packet_empty_v5_7_2",
        selected_parent_node_id="node_character_system",
        selected_parent_label="Character System",
        selected_parent_objective="Build the Character System Package.",
        parent_lineage=["Write a Novel", "Character System"],
        child_packets=[],
        synthesis_instructions="Synthesize child material.",
        recommended_synthesis_artifact_type="Character System Package",
    )

    validation = validate_parent_synthesis_packet(packet)

    assert not validation.is_valid
    assert "missing_child_packet_refs" in validation.blocking_flags
    assert "missing_child_packet_summaries" in validation.blocking_flags
    assert "packet_has_detected_gaps" in validation.warning_flags
    assert "No child upward packets were provided." in packet.detected_gaps
    assert parent_synthesis_packet_is_review_ready(packet) is False

    print("PASS: parent_synthesis_packet_blocks_empty_child_packet_set")
    print()


def test_format_parent_synthesis_packet_preview_is_operator_readable() -> None:
    child_packets = build_character_system_child_packets()

    packet = build_parent_synthesis_packet_for_selected_node(
        synthesis_packet_id="parent_synthesis_packet_character_system_v5_7_2",
        selected_parent_node_id="node_character_system",
        selected_parent_label="Character System",
        selected_parent_objective="Build the Character System Package.",
        parent_lineage=["Write a Novel", "Character System"],
        child_packets=child_packets,
        operator_notes=[
            "Keep focus on character system integration.",
        ],
        synthesis_instructions=(
            "Integrate the child packets into one parent-ready Character System Package."
        ),
        recommended_synthesis_artifact_type="Character System Package",
    )

    text = format_parent_synthesis_packet_preview(packet)

    assert "PARENT SYNTHESIS PACKET PREVIEW" in text
    assert "Version: v5_7_2_selected_parent_synthesis_packet_builder" in text
    assert "Selected Parent: Character System" in text
    assert "Recommended Artifact Type: Character System Package" in text
    assert "Parent Lineage:" in text
    assert (
        "- Write a Novel" in text
        or "- Story Outline" in text
    )
    assert "- Character System" in text
    assert "Child Packet Summaries:" in text
    assert "Protagonist [partial]" in text
    assert "Antagonist / Opposition [parent_ready]" in text
    assert "Supporting Cast [partial]" in text
    assert "Detected Conflicts / Risks:" in text
    assert "Detected Open Questions:" in text
    assert "Operator Notes:" in text
    assert "Synthesis Instructions:" in text

    print("PASS: format_parent_synthesis_packet_preview_is_operator_readable")
    print()


def test_v5_7_2_preserves_packet_builder_only_boundary() -> None:
    methods = [
        build_parent_synthesis_packet_for_selected_node,
        validate_parent_synthesis_packet,
        format_parent_synthesis_packet_preview,
        parent_synthesis_packet_is_review_ready,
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

    print("PASS: v5_7_2_preserves_packet_builder_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.7.2 SELECTED PARENT SYNTHESIS PACKET BUILDER TESTS")
    print("=" * 80)
    print()

    test_parent_synthesis_packet_version_exists()
    test_build_parent_synthesis_packet_from_character_system_child_packets()
    test_parent_synthesis_packet_detects_conflicts_gaps_and_open_questions()
    test_parent_synthesis_packet_blocks_empty_child_packet_set()
    test_format_parent_synthesis_packet_preview_is_operator_readable()
    test_v5_7_2_preserves_packet_builder_only_boundary()

    print("=" * 80)
    print("ALL V5.7.2 SELECTED PARENT SYNTHESIS PACKET BUILDER TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()