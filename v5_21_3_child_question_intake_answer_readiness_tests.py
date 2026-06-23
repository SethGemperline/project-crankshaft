from __future__ import annotations

import inspect

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY, OBJECTIVE_AGENT_STATUS_READY
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_intake import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONTEXT_KIND,
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_STATUS_READY,
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION,
    apply_downhill_question_intake_to_target_state,
    build_downhill_answer_cycle_context,
    build_downhill_question_intake_report,
    build_pending_downhill_question_record,
    format_downhill_answer_cycle_context,
    format_downhill_question_intake_apply_result,
    format_downhill_question_intake_report,
    prepare_downhill_question_answer_context_for_target_agent,
)
from objective_agent_downhill_question_router import (
    build_and_route_downhill_question,
    get_pending_downhill_questions_from_state,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.21.3
# CHILD QUESTION INTAKE / ANSWER READINESS TESTS
# ============================================================
#
# What this test proves:
# - A child/workstream agent can inspect routed pending downhill questions.
# - The child can prepare an answer-cycle context.
# - The child state can be marked ready to answer uphill later.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No answer generation yet.
# - No parent answer consumption yet.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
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


def prepare_routed_story_to_character_question():
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, build_result, route_result = build_and_route_downhill_question(
        tree=tree,
        registry=registry,
        source_node_id=story_outline.objective_node_id,
        target_node_id=character_system.objective_node_id,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_text=(
            "What character-system clarification should be sent back uphill?"
        ),
        reason="Story Outline needs a more precise character-system answer.",
        requested_output="Return one concise uphill answer packet later.",
        context_summary="Character System should answer from its own local state.",
        question_id="v5_21_3_story_to_character_question",
        created_at="2026-06-05T12:00:00+00:00",
        routed_at="2026-06-05T12:01:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    return tree, registry, story_outline, character_system, build_result, route_result


def test_child_question_intake_contract_exists() -> None:
    import objective_agent_downhill_question_intake

    source = inspect.getsource(objective_agent_downhill_question_intake)

    assert (
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION
        == "v5_21_3_child_question_intake_answer_readiness"
    )
    assert "class ObjectiveAgentPendingDownhillQuestionRecord" in source
    assert "class ObjectiveAgentDownhillQuestionIntakeReport" in source
    assert "class ObjectiveAgentDownhillAnswerCycleContext" in source
    assert "def build_downhill_question_intake_report" in source
    assert "def build_downhill_answer_cycle_context" in source
    assert "def prepare_downhill_question_answer_context_for_target_agent" in source

    print("PASS: child_question_intake_contract_exists")
    print()


def test_pending_question_record_identifies_routable_pending_question() -> None:
    tree, registry, story_outline, character_system, build_result, route_result = (
        prepare_routed_story_to_character_question()
    )

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    pending = get_pending_downhill_questions_from_state(state)

    assert len(pending) == 1

    record = build_pending_downhill_question_record(pending[0])

    assert record.question_id == "v5_21_3_story_to_character_question"
    assert record.source_node_label == "Story Outline"
    assert record.target_node_label == "Character System"
    assert record.question_text
    assert record.answer_status == "pending_answer"
    assert record.expected_answer_direction == "uphill"
    assert record.is_answer_pending is True
    assert record.is_routable_question is True
    assert record.blocking_flags == []

    print("PASS: pending_question_record_identifies_routable_pending_question")
    print()


def test_character_system_builds_downhill_question_intake_report() -> None:
    tree, registry, story_outline, character_system, build_result, route_result = (
        prepare_routed_story_to_character_question()
    )

    report = build_downhill_question_intake_report(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
    )

    assert report.built is True
    assert report.version == OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION
    assert report.target_node_label == "Character System"
    assert report.target_agent_id
    assert report.target_status == OBJECTIVE_AGENT_STATUS_READY
    assert report.pending_question_count == 1
    assert report.answer_pending_count == 1
    assert report.routable_question_count == 1
    assert report.selected_question_id == "v5_21_3_story_to_character_question"
    assert report.selected_source_node_label == "Story Outline"
    assert report.selected_question_text
    assert report.needs_downhill_answer_cycle is True
    assert report.answer_context_ready is True
    assert len(report.pending_question_records) == 1
    assert report.selected_question_record is not None
    assert report.registry_valid is True
    assert report.blocking_flags == []

    print("PASS: character_system_builds_downhill_question_intake_report")
    print(format_downhill_question_intake_report(report))
    print()


def test_character_system_builds_downhill_answer_cycle_context() -> None:
    tree, registry, story_outline, character_system, build_result, route_result = (
        prepare_routed_story_to_character_question()
    )

    context = build_downhill_answer_cycle_context(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        built_at="2026-06-05T12:02:00+00:00",
    )

    assert context.built is True
    assert context.version == OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION
    assert context.context_kind == OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONTEXT_KIND
    assert context.target_node_label == "Character System"
    assert context.source_node_label == "Story Outline"
    assert context.question_id == "v5_21_3_story_to_character_question"
    assert context.question_text
    assert context.reason
    assert context.requested_output
    assert context.context_summary
    assert context.expected_answer_direction == "uphill"
    assert context.answer_required is True
    assert context.intake_report is not None
    assert context.intake_report.built is True
    assert context.blocking_flags == []

    print("PASS: character_system_builds_downhill_answer_cycle_context")
    print(format_downhill_answer_cycle_context(context))
    print()


def test_prepare_downhill_question_answer_context_updates_child_state_and_metadata() -> None:
    tree, registry, story_outline, character_system, build_result, route_result = (
        prepare_routed_story_to_character_question()
    )
    structure_before = child_ids_snapshot(tree)

    registry, result = prepare_downhill_question_answer_context_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        built_at="2026-06-05T12:03:00+00:00",
        applied_at="2026-06-05T12:04:00+00:00",
    )

    assert result.applied is True
    assert result.version == OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION
    assert result.target_node_label == "Character System"
    assert result.target_agent_id
    assert result.selected_question_id == "v5_21_3_story_to_character_question"
    assert result.answer_context_ready is True
    assert result.target_state_updated is True
    assert result.node_metadata_refreshed is True
    assert result.registry_valid is True
    assert result.blocking_flags == []

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state is not None
    assert state.metadata["downhill_question_intake_version"] == (
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION
    )
    assert state.metadata["downhill_question_intake_status"] == (
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_STATUS_READY
    )
    assert state.metadata["active_downhill_question_id"] == (
        "v5_21_3_story_to_character_question"
    )
    assert state.metadata["downhill_answer_context_kind"] == (
        OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONTEXT_KIND
    )
    assert state.metadata["downhill_answer_context_ready"] is True
    assert state.metadata["needs_downhill_answer_cycle"] is True
    assert state.metadata["expected_answer_direction"] == "uphill"
    assert state.metadata["does_not_generate_answer_yet"] is True
    assert state.metadata["does_not_create_runtime_task"] is True
    assert state.metadata["does_not_mutate_runtime_topology"] is True

    node_payload = character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["downhill_question_intake_version"] == (
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION
    )
    assert node_payload["downhill_question_intake_status"] == (
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_STATUS_READY
    )
    assert node_payload["active_downhill_question_id"] == (
        "v5_21_3_story_to_character_question"
    )
    assert node_payload["downhill_answer_context_ready"] is True
    assert node_payload["needs_downhill_answer_cycle"] is True

    assert result.intake_report is not None
    assert result.answer_context is not None
    assert result.updated_state is not None

    # Important V5.21.3 boundary: intake does not change tree structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: prepare_downhill_question_answer_context_updates_child_state_and_metadata")
    print(format_downhill_question_intake_apply_result(result))
    print()


def test_apply_downhill_question_intake_to_target_state_marks_answer_context_ready() -> None:
    tree, registry, story_outline, character_system, build_result, route_result = (
        prepare_routed_story_to_character_question()
    )

    context = build_downhill_answer_cycle_context(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
    )

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert context.built is True
    assert state is not None

    updated_state = apply_downhill_question_intake_to_target_state(
        state=state,
        answer_context=context,
        applied_at="2026-06-05T12:05:00+00:00",
    )

    assert updated_state.status == OBJECTIVE_AGENT_STATUS_READY
    assert updated_state.metadata["downhill_answer_context_ready"] is True
    assert updated_state.metadata["active_downhill_question_id"] == context.question_id
    assert updated_state.metadata["does_not_generate_answer_yet"] is True

    print("PASS: apply_downhill_question_intake_to_target_state_marks_answer_context_ready")
    print()


def test_intake_blocks_missing_target_state() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    report = build_downhill_question_intake_report(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
    )

    assert report.built is False
    assert "missing_target_agent_state" in report.blocking_flags

    context = build_downhill_answer_cycle_context(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
    )

    assert context.built is False
    assert "missing_target_agent_state" in context.blocking_flags

    print("PASS: intake_blocks_missing_target_state")
    print()


def test_intake_blocks_no_pending_questions() -> None:
    tree, registry, story_outline, character_system, build_result, route_result = (
        prepare_routed_story_to_character_question()
    )

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state is not None

    # Clear pending questions to prove the intake gate blocks cleanly.
    state = state.__class__(
        **{
            **state.to_dict(),
            "metadata": {
                **state.metadata,
                "pending_downhill_questions": [],
            },
        }
    )

    from objective_agent_registry import update_objective_agent_state_in_registry

    registry = update_objective_agent_state_in_registry(
        registry=registry,
        state=state,
    )

    report = build_downhill_question_intake_report(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
    )

    assert report.built is False
    assert "no_pending_downhill_questions" in report.blocking_flags

    print("PASS: intake_blocks_no_pending_questions")
    print()


def test_intake_blocks_selected_question_not_pending() -> None:
    tree, registry, story_outline, character_system, build_result, route_result = (
        prepare_routed_story_to_character_question()
    )

    report = build_downhill_question_intake_report(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="missing_question_id",
    )

    assert report.built is False
    assert "selected_question_not_pending_or_routable" in report.blocking_flags

    print("PASS: intake_blocks_selected_question_not_pending")
    print()


def test_intake_blocks_missing_tree_or_target() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    missing_tree = build_downhill_question_intake_report(
        tree=None,
        registry=registry,
        target_node_id="anything",
    )

    assert missing_tree.built is False
    assert "missing_objective_tree" in missing_tree.blocking_flags

    missing_target = build_downhill_question_intake_report(
        tree=tree,
        registry=registry,
        target_node_id="missing_target",
    )

    assert missing_target.built is False
    assert "target_node_missing" in missing_target.blocking_flags

    print("PASS: intake_blocks_missing_tree_or_target")
    print()


def test_v5_21_3_preserves_architecture_boundaries() -> None:
    import objective_agent_downhill_question_intake

    source = inspect.getsource(objective_agent_downhill_question_intake)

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
        "execute_runtime_task",
        "build_runtime_topology_from_cycle",
        "execute_and_update_objective_agent_leaf_task",
        "run_parent_agent_child_packet_cycle(",
        "run_higher_root_workstream_consumption_cycle(",
        "build_root_output_artifact_for_higher_node(",
        "produce_downhill_answer",
        "consume_downhill_answer",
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

    print("PASS: v5_21_3_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_child_question_intake_contract_exists()
    test_pending_question_record_identifies_routable_pending_question()
    test_character_system_builds_downhill_question_intake_report()
    test_character_system_builds_downhill_answer_cycle_context()
    test_prepare_downhill_question_answer_context_updates_child_state_and_metadata()
    test_apply_downhill_question_intake_to_target_state_marks_answer_context_ready()
    test_intake_blocks_missing_target_state()
    test_intake_blocks_no_pending_questions()
    test_intake_blocks_selected_question_not_pending()
    test_intake_blocks_missing_tree_or_target()
    test_v5_21_3_preserves_architecture_boundaries()

    print("ALL V5.21.3 CHILD QUESTION INTAKE / ANSWER READINESS TESTS PASSED")