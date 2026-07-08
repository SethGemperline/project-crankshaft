from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from types import MethodType
from typing import Any

from crankshaft_canopy_tree import CanopyTree
from crankshaft_sprout_prompt_builder import (
    build_sprout_structure_prompt,
    parse_sprout_structure_response,
)
from crankshaft_ui import (
    CrankshaftMainWindow,
    V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD,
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


class DummyTopBar:
    def __init__(self) -> None:
        self.stop_reason = ""

    def stop_play_for_runtime_stop(self, reason: str) -> None:
        self.stop_reason = reason


class DummyTrunkStore:
    def count(self) -> int:
        return 0


class SyntheticWindow:
    def __init__(
        self,
        *,
        recursive_tree_mature: bool,
        stable_readings: int,
        tree_hash: str = "tree_before",
        trunk_hash: str = "trunk_before",
    ) -> None:
        self.production_mode_enabled = False
        self.v8_1_recursive_maturity_stable_readings = stable_readings
        self.latest_v8_1_switch_to_production_result: dict[str, Any] = {}
        self.canopy_tree = CanopyTree()
        self.trunk_store = DummyTrunkStore()
        self.global_session_history: list[dict[str, Any]] = []
        self.global_step_count = 12
        self.top_bar = DummyTopBar()
        self._recursive_tree_mature = recursive_tree_mature
        self._tree_hash = tree_hash
        self._trunk_hash = trunk_hash

        self._v8_1_switch_to_production_gate_report = MethodType(
            CrankshaftMainWindow._v8_1_switch_to_production_gate_report,
            self,
        )
        self._v8_1_state_snapshot = MethodType(
            CrankshaftMainWindow._v8_1_state_snapshot,
            self,
        )
        self._v8_1_switch_to_production = MethodType(
            CrankshaftMainWindow._v8_1_switch_to_production,
            self,
        )

    def _v7_15_seed_maturity_context(self) -> dict[str, Any]:
        return {
            "v7_15_maturity_context_available": True,
            "v7_15_recursive_tree_mature": self._recursive_tree_mature,
            "v7_15_recursive_pending_depth": not self._recursive_tree_mature,
        }

    def _v8_1_objective_tree_state_hash(self) -> str:
        return self._tree_hash

    def _v8_1_trunk_state_hash(self) -> str:
        return self._trunk_hash

    def _v6_18_reasoning_root_node_id(self) -> str:
        return "story_root"

    def _v6_18_reasoning_root_node(self) -> Any:
        return type("SyntheticRoot", (), {"label": "Story Outline"})()


def test_canopy_tree_sequence_indices_and_isolation() -> None:
    canopy_tree = CanopyTree(tree_id="synthetic_canopy")
    act_one = canopy_tree.add_node(
        label="Act I — Fracture",
        unit_type="act",
        sequence_index=1,
    )
    act_two = canopy_tree.add_node(
        label="Act II — Reckoning",
        unit_type="act",
        sequence_index=2,
    )

    chapter_one = canopy_tree.add_node(
        label="Chapter 1 — The Broken Studio",
        unit_type="chapter",
        parent_id=act_one.node_id,
        sequence_index=1,
    )
    chapter_two = canopy_tree.add_node(
        label="Chapter 2 — The First Lie",
        unit_type="chapter",
        parent_id=act_one.node_id,
        sequence_index=2,
    )

    roots = canopy_tree.children_of(None)
    act_one_children = canopy_tree.children_of(act_one.node_id)

    assert [node.sequence_index for node in roots] == [1, 2]
    assert [node.label for node in roots] == [
        "Act I — Fracture",
        "Act II — Reckoning",
    ]
    assert [node.sequence_index for node in act_one_children] == [1, 2]
    assert [node.node_id for node in act_one_children] == [
        chapter_one.node_id,
        chapter_two.node_id,
    ]
    assert act_two.parent_id is None

    source_text = Path("crankshaft_canopy_tree.py").read_text(
        encoding="utf-8",
    )

    forbidden_import_tokens = [
        "from objective_tree import",
        "import objective_tree",
    ]

    for token in forbidden_import_tokens:
        assert token not in source_text


def test_sprout_prompt_is_blind_objective_only() -> None:
    result = build_sprout_structure_prompt(
        artifact_objective=(
            "Write a complete short story about a young student's first year "
            "at a hidden magical school, where they begin to uncover a secret "
            "tied to the school's past."
        ),
        artifact_type="short story",
    )

    assert not result.blocking_flags
    assert result.prompt_record["v8_1_sprout_structure_prompt"] is True
    assert result.prompt_record["v8_1_3_blind_sprout_germination"] is True
    assert result.prompt_record["read_mode"] == "blind_objective_only"
    assert result.prompt_record["uses_similarity_search"] is False
    assert result.prompt_record["structure_only_no_prose"] is True
    assert result.prompt_record["two_levels_only"] is True
    assert result.prompt_record["commitment_count"] == 0
    assert result.prompt_record["root_top_level_label_count"] == 0
    assert result.prompt_record["root_top_level_labels"] == []
    assert result.prompt_record["reads_trunk_commitments"] is False
    assert result.prompt_record["reads_root_top_level_labels"] is False

    assert "=== SPROUT GERMINATION ===" in result.prompt_text
    assert "from its objective alone" in result.prompt_text
    assert "Artifact objective:" in result.prompt_text
    assert "Artifact type: short story" in result.prompt_text
    assert "Propose 3 to 5 top-level sequence units" in result.prompt_text
    assert "POSITION IN READING ORDER" in result.prompt_text
    assert "do not organize by topic" in result.prompt_text
    assert "SPROUT_STRUCTURE:" in result.prompt_text
    assert "UNIT: [label] [unit_type]" in result.prompt_text
    assert "SUBUNIT: [label] [unit_type]" in result.prompt_text

    forbidden_prompt_content = [
        "FULL KEYED TRUNK CONTENT",
        "KEYED_TRUNK_COMMITMENT",
        "FULL_SENTINEL_CHARACTER_ARC",
        "FULL_SENTINEL_PLOT_TURN",
        "node_key: character_branch",
        "node_key: plot_branch",
        "CHARACTER_DEVELOPMENT",
        "PLOT_STRUCTURE",
        "SETTING_AND_THEME",
        "The reasoning material came from these root-side domains",
        "A CATEGORY describes what kind of content something is",
        "BEFORE YOU PROPOSE A TOP-LEVEL UNIT, CHECK:",
        "category wearing a new label",
    ]

    for forbidden in forbidden_prompt_content:
        assert forbidden not in result.prompt_text


def test_sprout_structure_parse_builds_two_level_canopy() -> None:
    response_text = """
SPROUT_STRUCTURE:
UNIT: Act I — Shattered Control [act]
  SUBUNIT: Chapter 1 — The Sealed Studio [chapter]
  SUBUNIT: Chapter 2 — The First Fracture [chapter]
UNIT: Act II — The Flood [act]
  SUBUNIT: Chapter 3 — Water in the Walls [chapter]
  SUBUNIT: Chapter 4 — Salvage [chapter]
""".strip()

    parse_result = parse_sprout_structure_response(response_text)

    assert parse_result.succeeded
    assert parse_result.canopy_tree is not None
    assert parse_result.canopy_tree.node_count() == 6

    acts = parse_result.canopy_tree.children_of(None)
    assert [act.sequence_index for act in acts] == [1, 2]
    assert [act.unit_type for act in acts] == ["act", "act"]

    act_one_children = parse_result.canopy_tree.children_of(acts[0].node_id)
    assert [child.sequence_index for child in act_one_children] == [1, 2]
    assert [child.unit_type for child in act_one_children] == [
        "chapter",
        "chapter",
    ]


def test_malformed_sprout_structure_fails_loudly() -> None:
    missing_subunits = """
SPROUT_STRUCTURE:
UNIT: Act I — No Children [act]
""".strip()

    parse_result = parse_sprout_structure_response(missing_subunits)

    assert not parse_result.succeeded
    assert parse_result.canopy_tree is None
    assert "v8_1_unit_1_missing_subunits" in parse_result.blocking_flags

    missing_section = parse_sprout_structure_response("UNIT: Act I [act]")
    assert not missing_section.succeeded
    assert "v8_1_missing_sprout_structure_units" in missing_section.blocking_flags


def test_switch_to_production_gate_blocks_before_stable_maturity() -> None:
    synthetic_window = SyntheticWindow(
        recursive_tree_mature=True,
        stable_readings=V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD - 1,
    )

    result = synthetic_window._v8_1_switch_to_production()

    assert result["v8_1_switch_to_production"] is True
    assert result["switched"] is False
    assert synthetic_window.production_mode_enabled is False
    assert result["objective_tree_unchanged"] is True
    assert result["trunk_unchanged"] is True
    assert "stable_recursive_maturity_readings_below_threshold" in (
        result["blocking_flags"][0]
    )


def test_switch_to_production_succeeds_without_tree_or_trunk_mutation() -> None:
    synthetic_window = SyntheticWindow(
        recursive_tree_mature=True,
        stable_readings=V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD,
        tree_hash="tree_hash_stable",
        trunk_hash="trunk_hash_stable",
    )

    result = synthetic_window._v8_1_switch_to_production()

    assert result["switched"] is True
    assert synthetic_window.production_mode_enabled is True
    assert result["objective_tree_unchanged"] is True
    assert result["trunk_unchanged"] is True
    assert result["seed_check_suppressed_after_switch"] is True
    assert synthetic_window.top_bar.stop_reason == "paused"
    assert synthetic_window.canopy_tree.node_count() == 0


def test_new_sprout_files_do_not_write_root_or_trunk_state() -> None:
    prompt_source = Path("crankshaft_sprout_prompt_builder.py").read_text(
        encoding="utf-8",
    )
    canopy_source = Path("crankshaft_canopy_tree.py").read_text(
        encoding="utf-8",
    )

    forbidden_tokens = [
        "write_commitment(",
        ".write_commitment",
        "add_child_node(",
        ".add_child_node",
        "from objective_tree import",
        "import objective_tree",
    ]

    combined_source = prompt_source + "\n" + canopy_source

    for token in forbidden_tokens:
        assert token not in combined_source


def run_all() -> None:
    test_canopy_tree_sequence_indices_and_isolation()
    test_sprout_prompt_is_blind_objective_only()
    test_sprout_structure_parse_builds_two_level_canopy()
    test_malformed_sprout_structure_fails_loudly()
    test_switch_to_production_gate_blocks_before_stable_maturity()
    test_switch_to_production_succeeds_without_tree_or_trunk_mutation()
    test_new_sprout_files_do_not_write_root_or_trunk_state()

    print("PASS: v8_1_sprout_skeleton_smoke")


if __name__ == "__main__":
    run_all()