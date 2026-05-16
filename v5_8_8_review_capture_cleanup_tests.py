from __future__ import annotations

import inspect

from upward_synthesis import (
    PARENT_SYNTHESIS_REVIEW_CAPTURE_CLEANUP_VERSION,
    PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_CONFLICT_OR_RISK,
    PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_OPEN_QUESTION,
    PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_REVISION_REQUEST,
    ParentSynthesisArtifact,
    ParentSynthesisReviewCaptureResult,
    build_parent_synthesis_review_items_from_artifact,
    capture_parent_synthesis_review_items_on_attached_artifact,
    format_parent_synthesis_review_capture_result,
    summarize_parent_synthesis_review_items,
)


# ============================================================
# PROJECT CRANKSHAFT V5.8.8
# REVIEW CAPTURE CLEANUP TESTS
# ============================================================
#
# Purpose:
# - Reduce review-capture sludge discovered during V5.8.7 manual validation.
# - Deduplicate open questions and derived "Answer open question..." revision
#   requests.
# - Add compact review summary / grouped operator-readable formatting.
#
# Boundary:
# - Review capture cleanup only.
# - No AI call.
# - No synthesis execution.
# - No automatic revision loops.
# - No ObjectiveTree node creation.
# - No ObjectiveTree shape mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No artifact attachment.
# - No Judgment routing.
# - No global memory flooding.


def build_noisy_review_artifact() -> ParentSynthesisArtifact:
    return ParentSynthesisArtifact(
        artifact_id="parent_synthesis_artifact_review_cleanup_fixture",
        owner_objective_node_id="objective_node_character_system",
        artifact_type="Character System Synthesis Package",
        title="Character System — Review Cleanup Fixture",
        integrated_summary="Fixture artifact for review cleanup.",
        accepted_facts=[
            "Protagonist accepted summary.",
            "Antagonist accepted summary.",
            "Supporting Cast accepted summary.",
        ],
        resolved_conflicts=[],
        unresolved_questions=[
            "Protagonist: How will Lily's friends influence her arc?",
            "Antagonist / Opposition: How will the protagonist handle the unfair tactics?",
        ],
        revision_requests=[
            "Resolve conflict/risk before final approval: Protagonist: Lily might give up if she fails",
            "Answer open question before final approval: Protagonist: How will Lily's friends influence her arc?",
            "Answer open question before final approval: Antagonist / Opposition: How will the protagonist handle the unfair tactics?",
            "Supporting Cast: Give the mentor one concrete lesson to teach.",
        ],
        recommended_next_actions=[
            "Review the draft parent synthesis artifact.",
        ],
        source_child_packet_refs=[
            "upward_packet_protagonist",
            "upward_packet_antagonist",
            "upward_packet_supporting_cast",
        ],
    )


def test_review_capture_cleanup_version_exists() -> None:
    assert (
        PARENT_SYNTHESIS_REVIEW_CAPTURE_CLEANUP_VERSION
        == "v5_8_8_review_capture_cleanup"
    )

    print("PASS: review_capture_cleanup_version_exists")
    print()


def test_review_builder_deduplicates_open_question_revision_wrappers() -> None:
    artifact = build_noisy_review_artifact()

    review_items = build_parent_synthesis_review_items_from_artifact(artifact)

    assert len(review_items) == 4

    prompts = [item.prompt for item in review_items]
    item_types = [item.item_type for item in review_items]

    assert "Protagonist: How will Lily's friends influence her arc?" in prompts
    assert (
        "Antagonist / Opposition: How will the protagonist handle the unfair tactics?"
        in prompts
    )
    assert (
        "Resolve conflict/risk before final approval: Protagonist: Lily might give up if she fails"
        in prompts
    )
    assert "Supporting Cast: Give the mentor one concrete lesson to teach." in prompts

    assert not any(
        prompt.startswith("Answer open question before final approval:")
        for prompt in prompts
    )

    assert item_types.count(PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_OPEN_QUESTION) == 2
    assert item_types.count(PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_CONFLICT_OR_RISK) == 1
    assert item_types.count(PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_REVISION_REQUEST) == 1

    print("PASS: review_builder_deduplicates_open_question_revision_wrappers")
    print()


def test_review_summary_counts_items_and_child_sources() -> None:
    artifact = build_noisy_review_artifact()
    review_items = build_parent_synthesis_review_items_from_artifact(artifact)

    summary = summarize_parent_synthesis_review_items(review_items)

    assert summary["summary_version"] == "v5_8_8_review_capture_cleanup"
    assert summary["total_review_items"] == 4
    assert summary["open_item_count"] == 4
    assert summary["open_question_count"] == 2
    assert summary["conflict_or_risk_count"] == 1
    assert summary["revision_request_count"] == 1
    assert summary["child_source_count"] == 3
    assert summary["child_sources"] == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    assert summary["items_by_child"]["Protagonist"]["total_review_items"] == 2
    assert summary["items_by_child"]["Supporting Cast"]["revision_request_count"] == 1

    print("PASS: review_summary_counts_items_and_child_sources")
    print()


def test_review_capture_formatter_groups_items_for_operator() -> None:
    artifact = build_noisy_review_artifact()
    review_items = build_parent_synthesis_review_items_from_artifact(artifact)

    result = ParentSynthesisReviewCaptureResult(
        captured=True,
        message="Captured cleaned review items.",
        objective_node_id="objective_node_character_system",
        objective_node_label="Character System",
        artifact_id=artifact.artifact_id,
        operator_capture_ref="operator_capture_review_cleanup",
        review_item_count=len(review_items),
        open_item_count=len(review_items),
        review_items=review_items,
        warning_flags=[],
        blocking_flags=[],
        captured_at="2026-05-16T20:30:00+00:00",
    )

    text = format_parent_synthesis_review_capture_result(result)

    assert "PARENT SYNTHESIS REVIEW CAPTURE" in text
    assert "Cleanup: v5_8_8_review_capture_cleanup" in text
    assert "Review Summary:" in text
    assert "- Child Sources Reviewed: 3" in text
    assert "- Open Questions: 2" in text
    assert "- Conflicts / Risks: 1" in text
    assert "- Revision Requests: 1" in text

    assert "Protagonist" in text
    assert "Open Questions:" in text
    assert "Conflicts / Risks:" in text
    assert "Supporting Cast" in text
    assert "Revision Requests:" in text

    assert "Answer open question before final approval" not in text

    print("PASS: review_capture_formatter_groups_items_for_operator")
    print()


def test_v5_8_8_preserves_review_cleanup_only_boundary() -> None:
    methods = [
        build_parent_synthesis_review_items_from_artifact,
        summarize_parent_synthesis_review_items,
        format_parent_synthesis_review_capture_result,
        capture_parent_synthesis_review_items_on_attached_artifact,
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
        ".add_child_node(",
        ".add_root_node(",
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
        "assign_triad_to_objective_node(",
        "attach_parent_synthesis_artifact_to_objective_node(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    assert "revision_loop_started = True" not in combined
    assert "automation_allowed = True" not in combined

    print("PASS: v5_8_8_preserves_review_cleanup_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.8.8 REVIEW CAPTURE CLEANUP TESTS")
    print("=" * 80)
    print()

    test_review_capture_cleanup_version_exists()
    test_review_builder_deduplicates_open_question_revision_wrappers()
    test_review_summary_counts_items_and_child_sources()
    test_review_capture_formatter_groups_items_for_operator()
    test_v5_8_8_preserves_review_cleanup_only_boundary()

    print("=" * 80)
    print("ALL V5.8.8 REVIEW CAPTURE CLEANUP TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()