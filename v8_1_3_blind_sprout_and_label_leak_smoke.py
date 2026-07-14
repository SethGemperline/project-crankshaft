from __future__ import annotations

import inspect
from dataclasses import dataclass, field
from typing import Any

from crankshaft_agent_prompt_builder import (
    build_answer_synthesis_prompt,
    build_leaf_execution_prompt,
    build_seed_decomposition_prompt,
)
from crankshaft_sprout_prompt_builder import (
    build_sprout_structure_prompt,
)
from crankshaft_ui import (
    CrankshaftMainWindow,
    V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD,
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
    child_objective_node_ids: list[str] = field(
        default_factory=list
    )
    metadata: dict[str, Any] = field(
        default_factory=dict
    )


def _metadata(prompt_result: Any) -> dict[str, Any]:
    return dict(
        prompt_result.prompt_record.metadata
        or {}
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


def test_sprout_prompt_signature_is_blind() -> None:
    signature = inspect.signature(
        build_sprout_structure_prompt
    )

    assert "artifact_objective" in signature.parameters
    assert "artifact_type" in signature.parameters
    assert "trunk_commitments" not in signature.parameters
    assert "root_top_level_labels" not in signature.parameters


def test_sprout_prompt_reads_objective_only() -> None:
    result = build_sprout_structure_prompt(
        artifact_objective=(
            FIRST_WIFI_AT_HOGWARTS_OBJECTIVE
        ),
        artifact_type="short story",
    )

    assert not result.blocking_flags
    assert (
        result.prompt_record[
            "v8_1_3_blind_sprout_germination"
        ]
        is True
    )
    assert (
        result.prompt_record["read_mode"]
        == "blind_objective_only"
    )
    assert (
        result.prompt_record["uses_similarity_search"]
        is False
    )
    assert (
        result.prompt_record["two_levels_only"]
        is True
    )
    assert (
        result.prompt_record["structure_only_no_prose"]
        is True
    )
    assert (
        result.prompt_record["commitment_count"]
        == 0
    )
    assert (
        result.prompt_record[
            "root_top_level_label_count"
        ]
        == 0
    )
    assert (
        result.prompt_record["root_top_level_labels"]
        == []
    )
    assert (
        result.prompt_record[
            "reads_trunk_commitments"
        ]
        is False
    )
    assert (
        result.prompt_record[
            "reads_root_top_level_labels"
        ]
        is False
    )

    assert (
        "=== SPROUT GERMINATION ==="
        in result.prompt_text
    )
    assert (
        FIRST_WIFI_AT_HOGWARTS_OBJECTIVE
        in result.prompt_text
    )
    assert (
        "Artifact type: short story"
        in result.prompt_text
    )
    assert (
        "from its objective alone"
        in result.prompt_text
    )
    assert (
        "POSITION IN READING ORDER"
        in result.prompt_text
    )
    assert (
        "do not organize by topic"
        in result.prompt_text
    )

    forbidden_fragments = [
        "FULL KEYED TRUNK CONTENT",
        "KEYED_TRUNK_COMMITMENT",
        "node_key:",
        "commitment_id:",
        "root-side domains",
        "CHARACTER_DEVELOPMENT",
        "PLOT_STRUCTURE",
        "WORLD_BUILDING",
        "CONFLICT_RESOLUTION",
    ]

    for fragment in forbidden_fragments:
        assert fragment not in result.prompt_text


def test_default_objective_is_contained_wifi_story() -> None:
    root = _fresh_story_root_node()
    description = str(
        getattr(root, "description", "")
        or ""
    )

    assert (
        getattr(root, "label", "")
        == "The First Wi-Fi at Hogwarts"
    )
    assert (
        getattr(
            root,
            "objective_field_ref",
            "",
        )
        == "demo_first_wifi_at_hogwarts_short_story_root"
    )
    assert (
        description
        == FIRST_WIFI_AT_HOGWARTS_OBJECTIVE
    )

    lowered_description = description.lower()

    assert "short story" in lowered_description
    assert (
        "nonmagical cable technician"
        in lowered_description
    )
    assert (
        "traditional magical boarding school"
        in lowered_description
    )
    assert (
        "high-speed wi-fi network"
        in lowered_description
    )
    assert "portraits" in lowered_description
    assert "ghosts" in lowered_description
    assert "moving staircases" in lowered_description
    assert "protective wards" in lowered_description
    assert (
        "single installation event"
        in lowered_description
    )
    assert "1,500-3,000 words" in lowered_description
    assert "no war" in lowered_description
    assert (
        "one small mystery hook"
        in lowered_description
    )
    assert (
        "complete novel outline"
        not in lowered_description
    )
    assert "harry potter" not in lowered_description
    assert "mirror of erised" not in lowered_description
    assert "local dev-only" not in lowered_description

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


def test_seed_prompt_uses_wifi_objective() -> None:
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
    assert (
        "nonmagical cable technician"
        in result.prompt_text
    )
    assert (
        "single installation event"
        in result.prompt_text
    )
    assert "Harry Potter" not in result.prompt_text
    assert "Mirror of Erised" not in result.prompt_text
    assert (
        result.prompt_record.metadata[
            "v6_17_seed_decomposition_prompt"
        ]
        is True
    )


def test_leaf_prompt_humanizes_machine_labels() -> None:
    node = SyntheticNode(
        objective_node_id="node_world",
        label="WORLD_BUILDING",
        description="Develop setting constraints.",
        depth=2,
        parent_objective_node_id="node_story",
    )
    parent_node = SyntheticNode(
        objective_node_id="node_story",
        label="HIDDEN_MAGICAL_SCHOOL_SHORT_STORY",
        description="Build the short story.",
        depth=1,
    )

    result = build_leaf_execution_prompt(
        node=node,
        parent_node=parent_node,
        task_description=(
            "Describe the school setting pressure."
        ),
        parent_context=(
            "The parent needs concrete story material."
        ),
        artifact_type="event reasoning",
    )

    prompt_text = result.prompt_text

    assert result.built
    assert (
        "Your objective: World Building"
        in prompt_text
    )
    assert (
        "Your parent objective: "
        "Hidden Magical School Short Story"
        in prompt_text
    )
    assert (
        "Your objective: WORLD_BUILDING"
        not in prompt_text
    )
    assert (
        "Your parent objective: "
        "HIDDEN_MAGICAL_SCHOOL_SHORT_STORY"
        not in prompt_text
    )
    assert (
        _metadata(result)[
            "v8_1_2_no_self_heading_instruction"
        ]
        is True
    )


def test_synthesis_prompt_sanitizes_chainmail_headers() -> None:
    node = SyntheticNode(
        objective_node_id="node_story",
        label="HIDDEN_MAGICAL_SCHOOL_SHORT_STORY",
        description="Build the short story.",
        depth=1,
        parent_objective_node_id="seed",
        child_objective_node_ids=[
            "node_world",
            "node_conflict",
        ],
    )
    parent_node = SyntheticNode(
        objective_node_id="seed",
        label="Seed",
        depth=0,
    )

    synthesis_packet = {
        "v7_8_synthesis_packet": True,
        "query_node_key": "node_story",
        "children_commitments": [
            {
                "relationship": "child",
                "node_key": "node_world",
                "node_label": "WORLD_BUILDING",
                "text": (
                    "The school exists behind a "
                    "shifting gate."
                ),
                "cycle": 2,
            },
            {
                "relationship": "child",
                "node_key": "node_conflict",
                "node_label": "CONFLICT_RESOLUTION",
                "text": (
                    "The secret forces the student "
                    "to choose what to reveal."
                ),
                "cycle": 2,
            },
        ],
        "sibling_commitments": [
            {
                "relationship": "sibling",
                "node_key": "node_theme",
                "node_label": "THEMES_AND_MOTIFS",
                "text": (
                    "The story contrasts belonging "
                    "with institutional secrecy."
                ),
                "cycle": 1,
            },
        ],
        "children_count": 2,
        "siblings_count": 1,
        "commitment_count": 3,
        "failure": False,
    }

    result = build_answer_synthesis_prompt(
        node=node,
        parent_node=parent_node,
        objective_interpretation=(
            "Unify child work into a story-shaped "
            "synthesis."
        ),
        child_results=[
            {
                "node_label": "WORLD_BUILDING",
                "summary": "School-setting summary.",
            },
        ],
        synthesis_packet=synthesis_packet,
        is_middle_node=True,
        domain_label=(
            "HIDDEN_MAGICAL_SCHOOL_SHORT_STORY"
        ),
    )

    prompt_text = result.prompt_text

    assert result.built
    assert (
        "Child reasoning — World Building:"
        in prompt_text
    )
    assert (
        "Child reasoning — Conflict Resolution:"
        in prompt_text
    )
    assert (
        "Related reasoning — Themes And Motifs:"
        in prompt_text
    )
    assert (
        "[child: WORLD_BUILDING]"
        not in prompt_text
    )
    assert (
        "[child: CONFLICT_RESOLUTION]"
        not in prompt_text
    )
    assert (
        "[related: THEMES_AND_MOTIFS]"
        not in prompt_text
    )
    assert "domain manager" not in prompt_text.lower()
    assert (
        "You are the HIDDEN_MAGICAL_SCHOOL_SHORT_STORY"
        not in prompt_text
    )
    assert (
        _metadata(result)[
            "v7_8_synthesis_packet_supported"
        ]
        is True
    )
    assert (
        _metadata(result)[
            "v8_1_2_no_self_heading_instruction"
        ]
        is True
    )


def test_ui_maturity_counter_members_exist() -> None:
    assert (
        V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD
        == 3
    )
    assert hasattr(
        CrankshaftMainWindow,
        "_update_v8_1_maturity_counter_display",
    )


def run_all() -> None:
    test_sprout_prompt_signature_is_blind()
    test_sprout_prompt_reads_objective_only()
    test_default_objective_is_contained_wifi_story()
    test_seed_prompt_uses_wifi_objective()
    test_leaf_prompt_humanizes_machine_labels()
    test_synthesis_prompt_sanitizes_chainmail_headers()
    test_ui_maturity_counter_members_exist()

    print(
        "PASS: "
        "v8_1_3_blind_sprout_and_label_leak_smoke"
    )


if __name__ == "__main__":
    run_all()