from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from crankshaft_agent_prompt_builder import (
    V8_1_2_NO_SELF_HEADING_INSTRUCTION_LINES,
    build_answer_synthesis_prompt,
    build_leaf_execution_prompt,
    build_seed_decomposition_prompt,
)
from objective_tree_demo_templates import (
    build_default_novel_objective_tree,
)


FIRST_WIFI_AT_HOGWARTS_OBJECTIVE = (
    "Write a complete whimsical, comic, lightly mysterious short "
    "story about a nonmagical cable technician arriving at a "
    "traditional magical boarding school to install its first "
    "high-speed Wi-Fi network. The staff must conceal the school's "
    "magic while portraits, ghosts, moving staircases, and protective "
    "wards interfere with the installation. Keep the central cast to "
    "the technician, one curious student, one traditionalist "
    "professor, one practical modernizing teacher or administrator, "
    "and optionally one ghost, portrait, or creature. Keep the story "
    "focused on this single installation event, approximately "
    "1,500-3,000 words, with no war, prophecy, dark-lord plot, global "
    "magical politics, sprawling curriculum, or more than five named "
    "major characters. End with the installation event resolved and "
    "one small mystery hook."
)


@dataclass
class SyntheticNode:
    objective_node_id: str
    label: str
    description: str = ""
    depth: int = 0
    parent_objective_node_id: str = ""


def _instruction_text() -> str:
    return "\n".join(
        V8_1_2_NO_SELF_HEADING_INSTRUCTION_LINES
    )


def _fresh_story_root_node() -> Any:
    tree = build_default_novel_objective_tree()

    for node in tree.nodes_by_id.values():
        objective_field_ref = str(
            getattr(
                node,
                "objective_field_ref",
                "",
            )
            or ""
        )

        if (
            objective_field_ref
            == "demo_first_wifi_at_hogwarts_short_story_root"
        ):
            return node

    raise AssertionError(
        "Fresh template did not expose V8.7 Wi-Fi objective"
    )


def test_fresh_objective_is_contained_wifi_short_story() -> None:
    root = _fresh_story_root_node()
    description = str(
        getattr(root, "description", "")
        or ""
    )

    assert (
        getattr(root, "label", "")
        == "The First Wi-Fi at Hogwarts"
    )
    assert getattr(
        root,
        "objective_field_ref",
        "",
    ) == (
        "demo_first_wifi_at_hogwarts_short_story_root"
    )

    assert description == FIRST_WIFI_AT_HOGWARTS_OBJECTIVE

    lowered_description = description.lower()

    assert "complete whimsical" in lowered_description
    assert "short story" in lowered_description
    assert "nonmagical cable technician" in lowered_description
    assert "traditional magical boarding school" in lowered_description
    assert "high-speed wi-fi network" in lowered_description
    assert "moving staircases" in lowered_description
    assert "protective wards" in lowered_description
    assert "single installation event" in lowered_description
    assert "1,500-3,000 words" in lowered_description
    assert "one small mystery hook" in lowered_description
    assert "complete novel outline" not in lowered_description
    assert "harry potter" not in lowered_description
    assert "mirror of erised" not in lowered_description

    metadata = getattr(root, "metadata", {}) or {}

    assert metadata.get(
        "v8_7_first_wifi_objective"
    ) is True
    assert metadata.get(
        "v8_7_concrete_event_driven_objective"
    ) is True
    assert metadata.get(
        "v8_7_contained_cast_and_scope"
    ) is True


def test_seed_decomposition_prompt_uses_wifi_objective() -> None:
    root = _fresh_story_root_node()

    result = build_seed_decomposition_prompt(
        node=root,
        artifact_type="short story",
    )

    assert result.built
    assert (
        "Agent: The First Wi-Fi at Hogwarts"
        in result.prompt_text
    )
    assert (
        FIRST_WIFI_AT_HOGWARTS_OBJECTIVE
        in result.prompt_text
    )
    assert "nonmagical cable technician" in result.prompt_text
    assert "single installation event" in result.prompt_text
    assert "Harry Potter" not in result.prompt_text
    assert "Mirror of Erised" not in result.prompt_text
    assert "complete novel outline" not in result.prompt_text
    assert (
        result.prompt_record.metadata[
            "v6_17_seed_decomposition_prompt"
        ]
        is True
    )


def test_leaf_execution_prompt_contains_no_self_heading_instruction(
) -> None:
    node = SyntheticNode(
        objective_node_id="leaf_scene_action",
        label="Scene Action",
        description="Identify concrete scene action.",
        depth=3,
        parent_objective_node_id="parent_branch",
    )
    parent_node = SyntheticNode(
        objective_node_id="parent_branch",
        label="Opening Movement",
        description="Opening story movement.",
        depth=2,
    )

    result = build_leaf_execution_prompt(
        node=node,
        parent_node=parent_node,
        task_description=(
            "Describe what physically happens in this beat."
        ),
        parent_context=(
            "The short story needs concrete event material."
        ),
        artifact_type="event reasoning",
    )

    assert result.built
    assert _instruction_text() in result.prompt_text
    assert (
        result.prompt_record.metadata[
            "v8_1_2_no_self_heading_instruction"
        ]
        is True
    )
    assert (
        result.prompt_record.metadata[
            "v7_7_coherence_guard_included"
        ]
        is False
    )


def test_answer_synthesis_prompt_contains_no_self_heading_instruction(
) -> None:
    node = SyntheticNode(
        objective_node_id="middle_branch",
        label="Opening Movement",
        description="Opening movement of the short story.",
        depth=2,
        parent_objective_node_id="story_root",
    )
    parent_node = SyntheticNode(
        objective_node_id="story_root",
        label="The First Wi-Fi at Hogwarts",
        description=FIRST_WIFI_AT_HOGWARTS_OBJECTIVE,
        depth=1,
    )

    result = build_answer_synthesis_prompt(
        node=node,
        parent_node=parent_node,
        objective_interpretation=(
            "Integrate child results into concrete event reasoning."
        ),
        child_results=[
            {
                "node_label": "Installation Pressure",
                "summary": (
                    "The moving staircase redirects the "
                    "technician's cable route."
                ),
            }
        ],
        is_middle_node=True,
        domain_label="Opening Movement",
    )

    assert result.built
    assert _instruction_text() in result.prompt_text
    assert (
        result.prompt_record.metadata[
            "v8_1_2_no_self_heading_instruction"
        ]
        is True
    )
    assert (
        result.prompt_record.metadata[
            "v7_8_synthesis_packet_supported"
        ]
        is True
    )


def run_all() -> None:
    test_fresh_objective_is_contained_wifi_short_story()
    test_seed_decomposition_prompt_uses_wifi_objective()
    test_leaf_execution_prompt_contains_no_self_heading_instruction()
    test_answer_synthesis_prompt_contains_no_self_heading_instruction()

    print(
        "PASS: v8_1_2_objective_and_heading_smoke"
    )


if __name__ == "__main__":
    run_all()