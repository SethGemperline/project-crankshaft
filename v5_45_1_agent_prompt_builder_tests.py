from __future__ import annotations

from crankshaft_agent_prompt_builder import (
    CRANKSHAFT_PROMPT_SECTION_FULL_TEXT,
    CRANKSHAFT_PROMPT_SECTION_INTERPRETATION,
    CRANKSHAFT_PROMPT_SECTION_PROPOSAL,
    CRANKSHAFT_PROMPT_SECTION_SYNTHESIS,
    CRANKSHAFT_PROMPT_TYPE_ANSWER_SYNTHESIS,
    CRANKSHAFT_PROMPT_TYPE_CHILD_PROPOSAL,
    CRANKSHAFT_PROMPT_TYPE_LEAF_EXECUTION,
    CRANKSHAFT_PROMPT_TYPE_OBJECTIVE_INTERPRETATION,
    build_answer_synthesis_prompt,
    build_child_proposal_prompt,
    build_leaf_execution_prompt,
    build_objective_interpretation_prompt,
    validate_crankshaft_prompt_build_result,
    validate_crankshaft_prompt_record,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.45.1
# AGENT PROMPT BUILDER TESTS
# ============================================================
#
# Boundary:
# - Prompt construction only.
# - No Ollama calls.
# - No provider bridge calls.
# - No output parsing.
# - No live handler wiring.
# - No tree mutation.
# - No runtime mutation.
# - No task creation.
# - No organic growth.


def _demo_nodes():
    tree = build_default_novel_objective_tree_static()
    root = tree.get_root_node()

    assert root is not None

    workstream = None
    child = None
    leaf = None

    for candidate_workstream in tree.get_children(root.objective_node_id):
        candidate_children = tree.get_children(
            candidate_workstream.objective_node_id
        )

        for candidate_child in candidate_children:
            candidate_leaves = tree.get_children(candidate_child.objective_node_id)

            if candidate_leaves:
                workstream = candidate_workstream
                child = candidate_child
                leaf = candidate_leaves[0]
                break

        if workstream is not None:
            break

    assert workstream is not None, "Demo tree should contain at least one populated workstream."
    assert child is not None, "Demo tree should contain at least one populated child objective."
    assert leaf is not None, "Demo tree should contain at least one leaf candidate."

    return tree, root, workstream, child, leaf


def _assert_boundaries_closed(record) -> None:
    assert record.calls_provider_bridge is False
    assert record.calls_live_provider is False
    assert record.parses_provider_output is False
    assert record.mutates_trusted_state is False
    assert record.mutates_runtime_topology is False
    assert record.mutates_objective_tree_structure is False
    assert record.creates_runtime_tasks is False
    assert record.routes_or_controls_judgment is False
    assert record.organic_growth_enabled is False


def test_v5_45_1_leaf_execution_prompt_uses_real_tree_data() -> None:
    tree, root, workstream, child, leaf = _demo_nodes()

    result = build_leaf_execution_prompt(
        node=leaf,
        parent_node=child,
        task_description="Draft one paragraph explaining the premise.",
        parent_context="The story foundation must establish genre and reader promise.",
    )

    assert result.built is True
    assert result.blocking_flags == []
    assert leaf.label in result.prompt_text
    assert child.label in result.prompt_text
    assert "Draft one paragraph explaining the premise." in result.prompt_text
    assert "You are a leaf agent working on a specific task" in result.prompt_text
    assert "Complete your task" in result.prompt_text
    assert "/no_think" in result.prompt_text

    record = result.prompt_record

    assert record.prompt_type == CRANKSHAFT_PROMPT_TYPE_LEAF_EXECUTION
    assert record.node_id == leaf.objective_node_id
    assert record.node_label == leaf.label
    assert record.parent_node_id == child.objective_node_id
    assert record.parent_node_label == child.label
    assert record.expected_output_section == CRANKSHAFT_PROMPT_SECTION_FULL_TEXT
    assert record.structured_output_required is False
    assert record.thinking_mode_disabled is True
    assert validate_crankshaft_prompt_record(record) == []
    assert validate_crankshaft_prompt_build_result(result) == []
    _assert_boundaries_closed(record)


def test_v5_45_1_objective_interpretation_prompt_is_structured() -> None:
    tree, root, workstream, child, leaf = _demo_nodes()

    result = build_objective_interpretation_prompt(
        node=workstream,
        parent_node=root,
        parent_context="The root objective is to produce a usable story outline.",
    )

    assert result.built is True
    assert result.blocking_flags == []
    assert workstream.label in result.prompt_text
    assert root.label in result.prompt_text
    assert result.prompt_text.startswith(
        "You are a reasoning agent within an objective hierarchy. /no_think"
    )
    assert "=== WHO I AM ===" in result.prompt_text
    assert "=== WHAT EXISTS ===" in result.prompt_text
    assert "=== MY PURPOSE ===" in result.prompt_text
    assert "=== MY TASK ===" in result.prompt_text
    assert "=== MY TASK === /no_think" not in result.prompt_text
    assert "What my parent needs from me:" in result.prompt_text
    assert (
        "INTERPRETATION: [your analysis of this objective — what it means, "
        "what work it needs, what action to take next]"
    ) in result.prompt_text
    assert "/no_think" in result.prompt_text
    assert result.prompt_text.count("/no_think") == 1
    assert result.prompt_record.metadata["v6_15_prompt_redesign"] is True
    assert result.prompt_record.metadata["v6_15_purpose_statement_included"] is True
    assert result.prompt_record.metadata["v6_15_parent_need_reframe"] is True

    record = result.prompt_record

    assert record.prompt_type == CRANKSHAFT_PROMPT_TYPE_OBJECTIVE_INTERPRETATION
    assert record.node_id == workstream.objective_node_id
    assert record.node_label == workstream.label
    assert record.parent_node_label == root.label
    assert record.expected_output_section == CRANKSHAFT_PROMPT_SECTION_INTERPRETATION
    assert record.structured_output_required is True
    assert record.thinking_mode_disabled is True
    assert validate_crankshaft_prompt_record(record) == []
    assert validate_crankshaft_prompt_build_result(result) == []
    _assert_boundaries_closed(record)


def test_v5_45_1_child_proposal_prompt_lists_child_nodes() -> None:
    tree, root, workstream, child, leaf = _demo_nodes()
    child_nodes = tree.get_children(workstream.objective_node_id)

    result = build_child_proposal_prompt(
        node=workstream,
        parent_node=root,
        interpretation=(
            "Story Foundation should define premise, reader promise, tone, "
            "theme, and central story question."
        ),
        child_nodes=child_nodes,
    )

    assert result.built is True
    assert result.blocking_flags == []
    assert workstream.label in result.prompt_text
    assert root.label in result.prompt_text
    assert "=== ROUTING CONTEXT === /no_think" in result.prompt_text
    assert "=== WHAT EXISTS ===" in result.prompt_text
    assert "My children:" in result.prompt_text
    assert "TARGET:" in result.prompt_text
    assert "PROPOSAL:" in result.prompt_text
    assert "ROUTING_REASON:" in result.prompt_text
    assert "/no_think" in result.prompt_text
    assert result.prompt_record.metadata["v6_15_child_proposal_prompt_redesign"] is True

    for child_node in child_nodes:
        assert child_node.label in result.prompt_text

    record = result.prompt_record

    assert record.prompt_type == CRANKSHAFT_PROMPT_TYPE_CHILD_PROPOSAL
    assert record.node_id == workstream.objective_node_id
    assert record.node_label == workstream.label
    assert record.parent_node_label == root.label
    assert record.expected_output_section == CRANKSHAFT_PROMPT_SECTION_PROPOSAL
    assert record.structured_output_required is True
    assert record.thinking_mode_disabled is True
    assert child.label in record.child_node_labels
    assert validate_crankshaft_prompt_record(record) == []
    assert validate_crankshaft_prompt_build_result(result) == []
    _assert_boundaries_closed(record)


def test_v5_45_1_answer_synthesis_prompt_lists_child_results() -> None:
    tree, root, workstream, child, leaf = _demo_nodes()

    result = build_answer_synthesis_prompt(
        node=workstream,
        parent_node=root,
        objective_interpretation=(
            "Story Foundation should produce a clear premise and genre promise."
        ),
        child_results=[
            {
                "node_label": "Premise and Genre",
                "summary": "A haunted courier discovers the city is rewriting memory.",
            },
            {
                "node_label": "Reader Promise and Tone",
                "summary": "The novel promises eerie mystery with emotional payoff.",
            },
        ],
    )

    assert result.built is True
    assert result.blocking_flags == []
    assert workstream.label in result.prompt_text
    assert root.label in result.prompt_text
    assert "SYNTHESIS:" in result.prompt_text
    assert "/no_think" in result.prompt_text
    assert "WHAT JUST ARRIVED FROM BELOW:" in result.prompt_text
    assert "A haunted courier discovers the city is rewriting memory." in result.prompt_text
    assert "The novel promises eerie mystery with emotional payoff." in result.prompt_text

    record = result.prompt_record

    assert record.prompt_type == CRANKSHAFT_PROMPT_TYPE_ANSWER_SYNTHESIS
    assert record.node_id == workstream.objective_node_id
    assert record.node_label == workstream.label
    assert record.parent_node_label == root.label
    assert record.expected_output_section == CRANKSHAFT_PROMPT_SECTION_SYNTHESIS
    assert record.structured_output_required is True
    assert record.thinking_mode_disabled is True
    assert len(record.child_result_summaries) == 2
    assert validate_crankshaft_prompt_record(record) == []
    assert validate_crankshaft_prompt_build_result(result) == []
    _assert_boundaries_closed(record)


def test_v5_45_1_missing_leaf_task_blocks_cleanly() -> None:
    tree, root, workstream, child, leaf = _demo_nodes()

    result = build_leaf_execution_prompt(
        node=leaf,
        parent_node=child,
        task_description="",
        parent_context="Context exists.",
    )

    assert result.built is False
    assert "missing_leaf_task_description" in result.blocking_flags
    assert "missing_leaf_task_description" in result.prompt_record.blocking_flags
    assert "missing_leaf_task_description" in validate_crankshaft_prompt_build_result(result)


def test_v5_45_1_missing_synthesis_results_blocks_cleanly() -> None:
    tree, root, workstream, child, leaf = _demo_nodes()

    result = build_answer_synthesis_prompt(
        node=workstream,
        parent_node=root,
        objective_interpretation="Interpretation exists.",
        child_results=[],
    )

    assert result.built is False
    assert "missing_child_results_for_synthesis" in result.blocking_flags
    assert "missing_child_results_for_synthesis" in result.prompt_record.blocking_flags
    assert "missing_child_results_for_synthesis" in validate_crankshaft_prompt_build_result(result)


def run_all_tests() -> None:
    test_v5_45_1_leaf_execution_prompt_uses_real_tree_data()
    test_v5_45_1_objective_interpretation_prompt_is_structured()
    test_v5_45_1_child_proposal_prompt_lists_child_nodes()
    test_v5_45_1_answer_synthesis_prompt_lists_child_results()
    test_v5_45_1_missing_leaf_task_blocks_cleanly()
    test_v5_45_1_missing_synthesis_results_blocks_cleanly()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_45_1_agent_prompt_builder_tests")