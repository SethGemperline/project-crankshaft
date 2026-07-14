from __future__ import annotations

from dataclasses import dataclass

from crankshaft_core_facts import (
    build_core_facts_extraction_prompt,
)
from crankshaft_sprout_prompt_builder import (
    _parse_label_and_unit_type,
    build_sprout_structure_prompt,
    parse_sprout_structure_response,
)
from objective_tree_demo_templates import (
    build_default_novel_objective_tree,
)


@dataclass(frozen=True)
class SyntheticCommitment:
    commitment_id: str
    text: str
    node_key: str
    depth: int
    cycle: int
    type_tag: str = "reasoning"
    superseded_by: str | None = None
    embedding: list[float] | None = None


def test_v8_7_diagnosed_untyped_label_is_preserved() -> None:
    """
    V8.7 diagnosis:

    The provider returned complete labels but omitted the explicit
    bracketed unit type. The old parser silently removed the final
    word and treated it as unit_type.

    The repaired parser must preserve the complete provider label
    and leave unit_type empty so validation fails loudly.
    """
    examples = [
        "First Day at the School",
        "Orientation and Strange Rules",
        "Confrontation with the Past",
        "Protagonist's Choice and Consequences",
        "Climax: The Secret's Revelation",
    ]

    for raw_label in examples:
        label, unit_type = _parse_label_and_unit_type(
            raw_label
        )

        assert label == raw_label
        assert unit_type == ""


def test_v8_7_untyped_structure_fails_loudly() -> None:
    response_text = """
SPROUT_STRUCTURE:
UNIT: Climax: The Secret's Revelation
  SUBUNIT: First Day at the School
  SUBUNIT: Orientation and Strange Rules
""".strip()

    result = parse_sprout_structure_response(
        response_text
    )

    assert not result.succeeded
    assert result.canopy_tree is None
    assert (
        "v8_1_unit_1_missing_unit_type"
        in result.blocking_flags
    )
    assert (
        "v8_1_unit_1_subunit_1_missing_unit_type"
        in result.blocking_flags
    )
    assert (
        "v8_1_unit_1_subunit_2_missing_unit_type"
        in result.blocking_flags
    )


def test_v8_7_incomplete_labels_fail_loudly() -> None:
    response_text = """
SPROUT_STRUCTURE:
UNIT: Arrival at the [sequence]
  SUBUNIT: Technician Enters the [scene]
  SUBUNIT: Installation Begins with [scene]
""".strip()

    result = parse_sprout_structure_response(
        response_text
    )

    assert not result.succeeded
    assert result.canopy_tree is None
    assert (
        "v8_7_unit_1_incomplete_label"
        in result.blocking_flags
    )
    assert (
        "v8_7_unit_1_subunit_1_incomplete_label"
        in result.blocking_flags
    )
    assert (
        "v8_7_unit_1_subunit_2_incomplete_label"
        in result.blocking_flags
    )


def test_v8_7_complete_labels_still_parse_normally() -> None:
    response_text = """
SPROUT_STRUCTURE:
UNIT: The Technician Arrives [sequence]
  SUBUNIT: The Castle Hides Its Magic [scene]
  SUBUNIT: The First Cable Route Fails [scene]
UNIT: The Network Comes Alive [sequence]
  SUBUNIT: The Wards Accept the Signal [scene]
  SUBUNIT: A Strange Device Connects [scene]
""".strip()

    result = parse_sprout_structure_response(
        response_text
    )

    assert result.succeeded
    assert not result.blocking_flags
    assert result.canopy_tree is not None
    assert result.canopy_tree.node_count() == 6

    root_units = result.canopy_tree.children_of(None)

    assert [unit.label for unit in root_units] == [
        "The Technician Arrives",
        "The Network Comes Alive",
    ]
    assert [unit.unit_type for unit in root_units] == [
        "sequence",
        "sequence",
    ]


def test_v8_7_sprout_prompt_requires_complete_labels() -> None:
    result = build_sprout_structure_prompt(
        artifact_objective=(
            "Write a short story about a cable technician "
            "installing Wi-Fi at a magical school."
        ),
        artifact_type="short story",
    )

    assert not result.blocking_flags
    assert (
        "Every UNIT and SUBUNIT label must be a "
        "complete, well-formed phrase."
        in result.prompt_text
    )
    assert (
        "Every UNIT and SUBUNIT line MUST end with "
        "an explicit bracketed"
        in result.prompt_text
    )
    assert (
        "Do not omit the bracketed unit_type."
        in result.prompt_text
    )


def test_v8_7_core_facts_prompt_is_concrete_only() -> None:
    commitments = [
        SyntheticCommitment(
            commitment_id="reasoning_1",
            node_key="story_root",
            depth=0,
            cycle=1,
            text=(
                "Mara Voss is a nonmagical cable technician. "
                "The school is installing Wi-Fi for the first "
                "time. The story explores tradition versus "
                "modernization and belonging."
            ),
        ),
        SyntheticCommitment(
            commitment_id="reasoning_2",
            node_key="installation",
            depth=1,
            cycle=2,
            text=(
                "Moving staircases repeatedly redirect Mara's "
                "cable route. Protective wards interfere with "
                "the wireless signal."
            ),
        ),
    ]

    result = build_core_facts_extraction_prompt(
        artifact_objective=(
            "Write a contained comic short story about a "
            "nonmagical technician installing the first Wi-Fi "
            "network at a magical boarding school."
        ),
        commitments=commitments,
    )

    assert not result.blocking_flags
    assert (
        "Include only concrete, checkable facts."
        in result.prompt_text
    )
    assert (
        "Do NOT include thematic or interpretive statements"
        in result.prompt_text
    )
    assert (
        "Could two different sections disagree about this"
        in result.prompt_text
    )
    assert (
        "If not, it is thematic or interpretive rather"
        in result.prompt_text
    )
    assert "balance versus domination" in result.prompt_text
    assert "sacrifice versus freedom" in result.prompt_text

    rigid_schema_tokens = [
        "NAME:",
        "PLACE:",
        "RULE:",
        "RELATIONSHIP:",
        "EVENT:",
        "Return this schema",
    ]

    for token in rigid_schema_tokens:
        assert token not in result.prompt_text


def test_v8_7_objective_swap_is_active() -> None:
    tree = build_default_novel_objective_tree()

    assert (
        tree.label
        == "Demo Template: The First Wi-Fi at Hogwarts"
    )

    seed = tree.nodes_by_id[
        tree.root_objective_node_id
    ]
    child_ids = list(
        seed.child_objective_node_ids or []
    )

    assert len(child_ids) == 1

    reasoning_root = tree.nodes_by_id[
        child_ids[0]
    ]

    assert (
        reasoning_root.label
        == "The First Wi-Fi at Hogwarts"
    )
    assert (
        reasoning_root.objective_field_ref
        == "demo_first_wifi_at_hogwarts_short_story_root"
    )

    description = reasoning_root.description

    required_objective_details = [
        "nonmagical cable technician",
        "traditional magical boarding school",
        "high-speed Wi-Fi network",
        "portraits",
        "ghosts",
        "moving staircases",
        "protective wards",
        "1,500-3,000 words",
        "no war",
        "one small mystery hook",
    ]

    for detail in required_objective_details:
        assert detail in description

    assert (
        reasoning_root.metadata[
            "v8_7_first_wifi_objective"
        ]
        is True
    )
    assert (
        reasoning_root.metadata[
            "v8_7_concrete_event_driven_objective"
        ]
        is True
    )
    assert (
        reasoning_root.metadata[
            "v8_7_contained_cast_and_scope"
        ]
        is True
    )


def run_all() -> None:
    test_v8_7_diagnosed_untyped_label_is_preserved()
    test_v8_7_untyped_structure_fails_loudly()
    test_v8_7_incomplete_labels_fail_loudly()
    test_v8_7_complete_labels_still_parse_normally()
    test_v8_7_sprout_prompt_requires_complete_labels()
    test_v8_7_core_facts_prompt_is_concrete_only()
    test_v8_7_objective_swap_is_active()

    print(
        "PASS: "
        "v8_7_sprout_label_integrity_and_"
        "concrete_core_facts_smoke"
    )


if __name__ == "__main__":
    run_all()