from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from objective_tree import (
    BRANCH_COMPLETION_STATE_CONTRIBUTED,
    BRANCH_COMPLETION_STATE_KEY,
)
from crankshaft_agent_prompt_builder import (
    _seed_conductor_tree_state_lines,
    build_seed_conductor_prompt,
    validate_crankshaft_prompt_build_result,
)


@dataclass
class SyntheticNode:
    objective_node_id: str
    label: str
    description: str = ""
    depth: int = 0
    parent_objective_node_id: str = ""
    child_objective_node_ids: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class SyntheticTree:
    nodes_by_id: dict[str, SyntheticNode]


def _contributed_metadata() -> dict[str, str]:
    return {
        BRANCH_COMPLETION_STATE_KEY: BRANCH_COMPLETION_STATE_CONTRIBUTED,
    }


def _build_synthetic_tree() -> tuple[
    SyntheticNode,
    SyntheticNode,
    list[SyntheticNode],
    SyntheticTree,
]:
    seed = SyntheticNode(
        objective_node_id="seed",
        label="Seed",
        description="Growth conductor",
        depth=0,
    )
    story_outline = SyntheticNode(
        objective_node_id="story_outline",
        label="Story Outline",
        description="Build a full novel outline.",
        depth=1,
        parent_objective_node_id="seed",
        child_objective_node_ids=[
            "conflict",
            "character",
            "wide_branch",
        ],
        metadata=_contributed_metadata(),
    )

    conflict = SyntheticNode(
        objective_node_id="conflict",
        label="CONFLICT_AND_STAKES",
        description="Define the conflict engine and stakes.",
        depth=2,
        parent_objective_node_id="story_outline",
        child_objective_node_ids=[
            "conflict_types",
            "antagonist_motivation",
            "stakes_escalation",
        ],
        metadata=_contributed_metadata(),
    )
    character = SyntheticNode(
        objective_node_id="character",
        label="CHARACTER_DEVELOPMENT",
        description="Define the cast and arcs.",
        depth=2,
        parent_objective_node_id="story_outline",
        child_objective_node_ids=[],
        metadata=_contributed_metadata(),
    )
    wide_branch = SyntheticNode(
        objective_node_id="wide_branch",
        label="THEMATIC_ELEMENTS",
        description="Define themes and motifs.",
        depth=2,
        parent_objective_node_id="story_outline",
        child_objective_node_ids=[
            f"theme_child_{index}"
            for index in range(1, 21)
        ],
        metadata=_contributed_metadata(),
    )

    conflict_types = SyntheticNode(
        objective_node_id="conflict_types",
        label="CONFLICT_TYPES",
        description=(
            "Separate internal, external, relational, and systemic conflict modes."
        ),
        depth=3,
        parent_objective_node_id="conflict",
        metadata=_contributed_metadata(),
    )
    antagonist_motivation = SyntheticNode(
        objective_node_id="antagonist_motivation",
        label="ANTAGONIST_MOTIVATION",
        description=(
            "Explain the antagonist's pressure, motives, fear, tactical logic, "
            "and personal stake in the central conflict. This sentence is long "
            "enough to prove the purpose text is bounded before it can bloat "
            "the Seed conductor prompt."
        ),
        depth=3,
        parent_objective_node_id="conflict",
        metadata=_contributed_metadata(),
    )
    stakes_escalation = SyntheticNode(
        objective_node_id="stakes_escalation",
        label="STAKES_ESCALATION",
        description="Show how consequences intensify across the story.",
        depth=3,
        parent_objective_node_id="conflict",
        metadata=_contributed_metadata(),
    )

    theme_children = [
        SyntheticNode(
            objective_node_id=f"theme_child_{index}",
            label=f"THEME_CHILD_{index}",
            description=f"Theme child purpose {index}.",
            depth=3,
            parent_objective_node_id="wide_branch",
            metadata=_contributed_metadata(),
        )
        for index in range(1, 21)
    ]

    nodes = [
        seed,
        story_outline,
        conflict,
        character,
        wide_branch,
        conflict_types,
        antagonist_motivation,
        stakes_escalation,
        *theme_children,
    ]

    return (
        seed,
        story_outline,
        [conflict, character, wide_branch],
        SyntheticTree(
            nodes_by_id={
                node.objective_node_id: node
                for node in nodes
            }
        ),
    )


def _line_block_for_branch(lines: list[str], branch_label: str) -> list[str]:
    start_index = lines.index(
        next(line for line in lines if f"BRANCH: {branch_label}" in line)
    )

    end_index = len(lines)

    for index in range(start_index + 1, len(lines)):
        if ". BRANCH: " in lines[index]:
            end_index = index
            break

    return lines[start_index:end_index]


def _build_prompt_text_and_metadata() -> tuple[str, dict[str, Any]]:
    seed, story_outline, child_nodes, objective_tree = _build_synthetic_tree()

    result = build_seed_conductor_prompt(
        seed_node=seed,
        story_outline_node=story_outline,
        child_nodes=child_nodes,
        child_contribution_index=[],
        seed_check_count=3,
        artifact_type="novel outline",
        objective_tree=objective_tree,
    )

    assert result.built is True
    assert validate_crankshaft_prompt_build_result(result) == []

    return result.prompt_text, result.prompt_record.metadata


def test_tree_state_lists_existing_children_by_label() -> None:
    _, _, child_nodes, objective_tree = _build_synthetic_tree()

    lines = _seed_conductor_tree_state_lines(
        child_nodes=child_nodes,
        child_contribution_index=[],
        objective_tree=objective_tree,
    )
    conflict_block = _line_block_for_branch(lines, "CONFLICT_AND_STAKES")
    text = "\n".join(conflict_block)

    assert "existing_children:" in text
    assert "- CONFLICT_TYPES:" in text
    assert "- ANTAGONIST_MOTIVATION:" in text
    assert "- STAKES_ESCALATION:" in text


def test_tree_state_bounds_existing_child_purpose() -> None:
    _, _, child_nodes, objective_tree = _build_synthetic_tree()

    lines = _seed_conductor_tree_state_lines(
        child_nodes=child_nodes,
        child_contribution_index=[],
        objective_tree=objective_tree,
    )
    conflict_block = _line_block_for_branch(lines, "CONFLICT_AND_STAKES")
    motivation_line = next(
        line
        for line in conflict_block
        if "ANTAGONIST_MOTIVATION" in line
    )
    purpose = motivation_line.split(": ", 1)[1]

    assert len(purpose) <= 123
    assert purpose.endswith("...")


def test_branch_with_no_children_has_no_existing_children_list() -> None:
    _, _, child_nodes, objective_tree = _build_synthetic_tree()

    lines = _seed_conductor_tree_state_lines(
        child_nodes=child_nodes,
        child_contribution_index=[],
        objective_tree=objective_tree,
    )
    character_block = _line_block_for_branch(lines, "CHARACTER_DEVELOPMENT")
    text = "\n".join(character_block)

    assert "has_children: no" in text
    assert "existing_children:" not in text


def test_wide_branch_lists_all_existing_children_by_label() -> None:
    _, _, child_nodes, objective_tree = _build_synthetic_tree()

    lines = _seed_conductor_tree_state_lines(
        child_nodes=child_nodes,
        child_contribution_index=[],
        objective_tree=objective_tree,
    )
    wide_block = _line_block_for_branch(lines, "THEMATIC_ELEMENTS")
    text = "\n".join(wide_block)

    for index in range(1, 21):
        assert f"- THEME_CHILD_{index}:" in text


def test_seed_conductor_prompt_contains_existing_child_visibility() -> None:
    prompt_text, _metadata = _build_prompt_text_and_metadata()

    assert "existing_children:" in prompt_text
    assert "- CONFLICT_TYPES:" in prompt_text
    assert "- ANTAGONIST_MOTIVATION:" in prompt_text
    assert "- STAKES_ESCALATION:" in prompt_text


def test_seed_conductor_prompt_contains_same_branch_subtree_no_duplicate_framing() -> None:
    prompt_text, _metadata = _build_prompt_text_and_metadata()

    assert "existing_children:" in prompt_text
    assert "EXISTING-CHILD DUPLICATE RULE" in prompt_text
    assert "existing_children listed above" in prompt_text
    assert "Do NOT propose" in prompt_text
    assert "renamed variant" in prompt_text
    assert "near-synonym" in prompt_text
    assert "same branch" in prompt_text
    assert "existing children and descendant" in prompt_text
    assert "other top-level branches" in prompt_text



def test_v6_21_and_v6_22_seed_rules_remain_present_under_v7_12() -> None:
    prompt_text, _metadata = _build_prompt_text_and_metadata()

    assert "1. COVERAGE:" in prompt_text
    assert "2. GAPS:" in prompt_text
    assert "3. WEIGH:" in prompt_text
    assert "4. SHAPE:" in prompt_text

    assert "completion_state: contributed, has_pending_depth: no," in prompt_text
    assert "and recursive_pending_depth: no." in prompt_text
    assert (
        "Do not choose a branch marked has_pending_depth: yes or "
        "recursive_pending_depth: yes."
        in prompt_text
    )
    assert "Do not choose a branch that has not yet contributed." in prompt_text


def test_v7_12_seed_nucleus_vocabulary_present() -> None:
    prompt_text, metadata = _build_prompt_text_and_metadata()

    mature_index = prompt_text.index("(a) MATURE")
    subdivide_index = prompt_text.index("(b) SUBDIVIDE_EXISTING_CHILD")
    widen_index = prompt_text.index("(c) WIDEN")

    assert mature_index < subdivide_index < widen_index

    assert "DEEPEN" not in prompt_text
    assert "SUBDIVIDE_EXISTING_CHILD" in prompt_text
    assert "Do not skip to WIDEN by default." in prompt_text

    assert (
        "SUBDIVIDE_EXISTING_CHILD requires an existing child to"
        in prompt_text
    )
    assert (
        "SUBDIVIDE_EXISTING_CHILD is not available"
        in prompt_text
    )
    assert "use WIDEN instead" in prompt_text
    assert "WIDEN still adds a real layer to the tree in this case." in prompt_text
    assert (
        "WIDEN may still increase the tree's overall depth by one level"
        in prompt_text
    )
    assert (
        "do not read WIDEN as meaning shallow"
        in prompt_text
    )

    assert (
        "State which of MATURE, SUBDIVIDE_EXISTING_CHILD, or WIDEN applies"
        in prompt_text
    )
    assert (
        "Only WIDEN if MATURE and SUBDIVIDE_EXISTING_CHILD were genuinely considered and rejected."
        in prompt_text
    )
    assert (
        "Every SUBDIVIDE_EXISTING_CHILD child must be placed under TARGET_CHILD, not beside it."
        in prompt_text
    )

    assert "SEED_GROWTH: NONE" in prompt_text
    assert "OUTCOME: [SUBDIVIDE_EXISTING_CHILD or WIDEN]" in prompt_text
    assert (
        "TARGET_CHILD: [existing child label if OUTCOME is SUBDIVIDE_EXISTING_CHILD, else NONE]"
        in prompt_text
    )

    assert metadata["v7_11_seed_nucleus_rewrite"] is True
    assert metadata["v7_11_weigh_outcome_required"] is True
    assert metadata["v7_11_supports_mature_no_growth"] is True
    assert metadata["v7_12_supports_subdivide_existing_child_target"] is True


def test_v7_10_metadata_flags_present() -> None:
    _prompt_text, metadata = _build_prompt_text_and_metadata()

    assert metadata["v7_10_existing_children_shown"] is True
    assert metadata["v7_10_no_duplicate_framing"] is True
    assert metadata["v7_10_same_parent_duplicate_scope"] is True


def run_all() -> None:
    test_tree_state_lists_existing_children_by_label()
    test_tree_state_bounds_existing_child_purpose()
    test_branch_with_no_children_has_no_existing_children_list()
    test_wide_branch_lists_all_existing_children_by_label()
    test_seed_conductor_prompt_contains_existing_child_visibility()
    test_seed_conductor_prompt_contains_same_branch_subtree_no_duplicate_framing()
    test_v6_21_and_v6_22_seed_rules_remain_present_under_v7_12()
    test_v7_12_seed_nucleus_vocabulary_present()
    test_v7_10_metadata_flags_present()

    print("PASS: v7_10_seed_child_visibility_smoke")


if __name__ == "__main__":
    run_all()