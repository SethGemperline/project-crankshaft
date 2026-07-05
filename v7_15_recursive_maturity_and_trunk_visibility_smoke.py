from __future__ import annotations

from dataclasses import dataclass, field
from types import MethodType
from typing import Any

from crankshaft_agent_prompt_builder import build_seed_conductor_prompt
from crankshaft_compact_corpse import build_compact_diagnostic_corpse
from crankshaft_ui import CrankshaftMainWindow
from objective_agent_runtime_scanner import (
    _v6_22_node_has_pending_depth,
    _v7_15_branch_has_recursive_pending_depth,
    _v7_15_branch_recursive_pending_depth_report,
)
from objective_tree import (
    BRANCH_COMPLETION_STATE_ACTIVE,
    BRANCH_COMPLETION_STATE_CONTRIBUTED,
    BRANCH_COMPLETION_STATE_KEY,
    BRANCH_COMPLETION_STATE_SEEDED,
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


@dataclass
class SyntheticCommitment:
    commitment_id: str
    node_key: str
    text: str
    cycle: int
    type_tag: str = "synthesis"
    global_step_count: int = -1
    depth: int = 0
    superseded_by: str = ""


class SyntheticMapPanel:
    def __init__(self, tree: SyntheticTree) -> None:
        self.tree = tree


class SyntheticTrunkStore:
    def __init__(self, commitments: list[SyntheticCommitment]) -> None:
        self._commitments = list(commitments)
        self.read_all_count = 0

    def read_all(self) -> list[SyntheticCommitment]:
        self.read_all_count += 1
        return list(self._commitments)

    def count(self) -> int:
        return len(self._commitments)


class SyntheticWindow:
    def __init__(
        self,
        *,
        tree: SyntheticTree,
        story_root: SyntheticNode,
        trunk_store: SyntheticTrunkStore | None = None,
    ) -> None:
        self.map_panel = SyntheticMapPanel(tree)
        self.story_root = story_root
        self.trunk_store = trunk_store or SyntheticTrunkStore([])

        self._v6_22_node_metadata_ref = MethodType(
            CrankshaftMainWindow._v6_22_node_metadata_ref,
            self,
        )
        self._v6_22_node_child_ids = MethodType(
            CrankshaftMainWindow._v6_22_node_child_ids,
            self,
        )
        self._v6_22_node_completion_state = MethodType(
            CrankshaftMainWindow._v6_22_node_completion_state,
            self,
        )
        self._v6_22_node_has_pending_depth = MethodType(
            CrankshaftMainWindow._v6_22_node_has_pending_depth,
            self,
        )
        self._v7_15_branch_recursive_pending_depth_report = MethodType(
            CrankshaftMainWindow._v7_15_branch_recursive_pending_depth_report,
            self,
        )
        self._v7_15_seed_maturity_context = MethodType(
            CrankshaftMainWindow._v7_15_seed_maturity_context,
            self,
        )
        self._v7_15_node_label_by_id = MethodType(
            CrankshaftMainWindow._v7_15_node_label_by_id,
            self,
        )
        self._v7_15_trunk_commitment_summary = MethodType(
            CrankshaftMainWindow._v7_15_trunk_commitment_summary,
            self,
        )
        self._v7_15_safe_int = MethodType(
            CrankshaftMainWindow._v7_15_safe_int,
            self,
        )
        self._v7_15_commitment_step = MethodType(
            CrankshaftMainWindow._v7_15_commitment_step,
            self,
        )

    def _v6_18_reasoning_root_node(self) -> SyntheticNode:
        return self.story_root


def _metadata(state: str) -> dict[str, str]:
    return {
        BRANCH_COMPLETION_STATE_KEY: state,
    }


def _build_v7_13_failure_shape() -> tuple[
    SyntheticTree,
    SyntheticNode,
    SyntheticNode,
    SyntheticNode,
    SyntheticNode,
]:
    seed = SyntheticNode(
        objective_node_id="seed",
        label="Seed",
        depth=0,
        metadata={"v6_18_seed_node": True},
    )
    story_root = SyntheticNode(
        objective_node_id="story_root",
        label="Story Outline",
        depth=1,
        parent_objective_node_id="seed",
        child_objective_node_ids=["character"],
        metadata=_metadata(BRANCH_COMPLETION_STATE_CONTRIBUTED),
    )
    character = SyntheticNode(
        objective_node_id="character",
        label="CHARACTER_DEVELOPMENT",
        depth=2,
        parent_objective_node_id="story_root",
        child_objective_node_ids=["motivations"],
        metadata=_metadata(BRANCH_COMPLETION_STATE_CONTRIBUTED),
    )
    motivations = SyntheticNode(
        objective_node_id="motivations",
        label="MOTIVATIONS",
        depth=3,
        parent_objective_node_id="character",
        child_objective_node_ids=["internal", "external"],
        metadata=_metadata(BRANCH_COMPLETION_STATE_CONTRIBUTED),
    )
    internal = SyntheticNode(
        objective_node_id="internal",
        label="INTERNAL_MOTIVATIONS",
        depth=4,
        parent_objective_node_id="motivations",
        child_objective_node_ids=[],
        metadata=_metadata(BRANCH_COMPLETION_STATE_SEEDED),
    )
    external = SyntheticNode(
        objective_node_id="external",
        label="EXTERNAL_MOTIVATIONS",
        depth=4,
        parent_objective_node_id="motivations",
        child_objective_node_ids=[],
        metadata=_metadata(BRANCH_COMPLETION_STATE_SEEDED),
    )

    nodes = [
        seed,
        story_root,
        character,
        motivations,
        internal,
        external,
    ]

    return (
        SyntheticTree(
            nodes_by_id={
                node.objective_node_id: node
                for node in nodes
            }
        ),
        seed,
        story_root,
        character,
        motivations,
    )


def _build_clean_shape() -> tuple[SyntheticTree, SyntheticNode, SyntheticNode]:
    seed = SyntheticNode(
        objective_node_id="seed",
        label="Seed",
        depth=0,
        metadata={"v6_18_seed_node": True},
    )
    story_root = SyntheticNode(
        objective_node_id="story_root",
        label="Story Outline",
        depth=1,
        parent_objective_node_id="seed",
        child_objective_node_ids=["character"],
        metadata=_metadata(BRANCH_COMPLETION_STATE_CONTRIBUTED),
    )
    character = SyntheticNode(
        objective_node_id="character",
        label="CHARACTER_DEVELOPMENT",
        depth=2,
        parent_objective_node_id="story_root",
        child_objective_node_ids=["motivations"],
        metadata=_metadata(BRANCH_COMPLETION_STATE_CONTRIBUTED),
    )
    motivations = SyntheticNode(
        objective_node_id="motivations",
        label="MOTIVATIONS",
        depth=3,
        parent_objective_node_id="character",
        child_objective_node_ids=["internal"],
        metadata=_metadata(BRANCH_COMPLETION_STATE_CONTRIBUTED),
    )
    internal = SyntheticNode(
        objective_node_id="internal",
        label="INTERNAL_MOTIVATIONS",
        depth=4,
        parent_objective_node_id="motivations",
        child_objective_node_ids=[],
        metadata=_metadata(BRANCH_COMPLETION_STATE_CONTRIBUTED),
    )

    nodes = [seed, story_root, character, motivations, internal]

    return (
        SyntheticTree(
            nodes_by_id={
                node.objective_node_id: node
                for node in nodes
            }
        ),
        seed,
        story_root,
    )


def test_recursive_pending_depth_detects_seeded_grandchildren() -> None:
    tree, _seed, _story_root, character, _motivations = (
        _build_v7_13_failure_shape()
    )

    assert _v6_22_node_has_pending_depth(character, tree) is False
    assert _v7_15_branch_has_recursive_pending_depth(character, tree) is True

    report = _v7_15_branch_recursive_pending_depth_report(
        node=character,
        objective_tree=tree,
    )

    assert report["has_recursive_pending_depth"] is True
    assert report["pending_descendant_count"] == 2

    paths = [
        pending["path"]
        for pending in report["pending_descendants"]
    ]

    assert any(
        "CHARACTER_DEVELOPMENT / MOTIVATIONS / INTERNAL_MOTIVATIONS" in path
        for path in paths
    )
    assert any(
        "CHARACTER_DEVELOPMENT / MOTIVATIONS / EXTERNAL_MOTIVATIONS" in path
        for path in paths
    )


def test_recursive_pending_depth_is_false_when_subtree_clean() -> None:
    tree, _seed, story_root = _build_clean_shape()

    assert _v7_15_branch_has_recursive_pending_depth(story_root, tree) is False

    report = _v7_15_branch_recursive_pending_depth_report(
        node=story_root,
        objective_tree=tree,
    )

    assert report["has_recursive_pending_depth"] is False
    assert report["pending_descendant_count"] == 0
    assert report["pending_descendants"] == []


def test_recursive_pending_depth_detects_active_descendant() -> None:
    tree, _seed, _story_root, character, _motivations = (
        _build_v7_13_failure_shape()
    )

    tree.nodes_by_id["internal"].metadata[BRANCH_COMPLETION_STATE_KEY] = (
        BRANCH_COMPLETION_STATE_ACTIVE
    )
    tree.nodes_by_id["external"].metadata[BRANCH_COMPLETION_STATE_KEY] = (
        BRANCH_COMPLETION_STATE_CONTRIBUTED
    )

    report = _v7_15_branch_recursive_pending_depth_report(
        node=character,
        objective_tree=tree,
    )

    assert report["has_recursive_pending_depth"] is True
    assert report["pending_descendant_count"] == 1
    assert (
        report["pending_descendants"][0]["branch_completion_state"]
        == BRANCH_COMPLETION_STATE_ACTIVE
    )


def test_seed_prompt_exposes_local_and_recursive_maturity() -> None:
    tree, seed, story_root, character, _motivations = (
        _build_v7_13_failure_shape()
    )

    result = build_seed_conductor_prompt(
        seed_node=seed,
        story_outline_node=story_root,
        child_nodes=[character],
        child_contribution_index=[
            {
                "v5_73_child_contribution": True,
                "contributing_child_label": character.label,
                "summary": "Character development has contributed locally.",
            }
        ],
        seed_check_count=4,
        artifact_type="story outline",
        objective_tree=tree,
    )

    assert result.built is True

    prompt = result.prompt_text

    assert "=== V7.15 MATURITY VISIBILITY ===" in prompt
    assert "local_branch_mature: yes" in prompt
    assert "recursive_tree_mature: no" in prompt
    assert "recursive_pending_depth: yes" in prompt
    assert "pending_descendant_count: 2" in prompt
    assert "INTERNAL_MOTIVATIONS" in prompt
    assert "EXTERNAL_MOTIVATIONS" in prompt

    metadata = result.prompt_record.metadata
    assert metadata["v7_15_seed_prompt_exposes_local_branch_mature"] is True
    assert metadata["v7_15_seed_prompt_exposes_recursive_tree_mature"] is True
    assert (
        metadata["v7_15_seed_prompt_recursive_maturity_informational_only"]
        is True
    )


def test_ui_maturity_context_distinguishes_local_from_recursive() -> None:
    tree, _seed, story_root, _character, _motivations = (
        _build_v7_13_failure_shape()
    )
    window = SyntheticWindow(tree=tree, story_root=story_root)

    context = window._v7_15_seed_maturity_context()

    assert context["v7_15_maturity_context_available"] is True
    assert context["v7_15_local_branch_mature"] is True
    assert context["v7_15_recursive_tree_mature"] is False
    assert context["v7_15_recursive_pending_depth"] is True
    assert context["v7_15_recursive_pending_descendant_count"] == 2

    branch_records = context["v7_15_seed_branch_maturity_records"]
    assert len(branch_records) == 1
    assert branch_records[0]["node_label"] == "CHARACTER_DEVELOPMENT"
    assert branch_records[0]["v7_15_local_branch_mature"] is True
    assert branch_records[0]["v7_15_recursive_tree_mature"] is False


def test_ui_maturity_context_converges_when_subtree_clean() -> None:
    tree, _seed, story_root = _build_clean_shape()
    window = SyntheticWindow(tree=tree, story_root=story_root)

    context = window._v7_15_seed_maturity_context()

    assert context["v7_15_maturity_context_available"] is True
    assert context["v7_15_local_branch_mature"] is True
    assert context["v7_15_recursive_tree_mature"] is True
    assert context["v7_15_recursive_pending_depth"] is False
    assert context["v7_15_recursive_pending_descendant_count"] == 0


def test_trunk_commitment_summary_groups_by_node_without_mutation() -> None:
    tree, _seed, story_root = _build_clean_shape()
    trunk_store = SyntheticTrunkStore(
        [
            SyntheticCommitment(
                commitment_id="c1",
                node_key="character",
                text="First character synthesis.",
                cycle=1,
                global_step_count=10,
            ),
            SyntheticCommitment(
                commitment_id="c2",
                node_key="character",
                text="Second character synthesis evolves the first.",
                cycle=3,
                global_step_count=30,
            ),
            SyntheticCommitment(
                commitment_id="c3",
                node_key="internal",
                text="Internal motivations leaf output.",
                cycle=4,
                global_step_count=40,
                type_tag="leaf_execution",
            ),
        ]
    )
    window = SyntheticWindow(
        tree=tree,
        story_root=story_root,
        trunk_store=trunk_store,
    )

    before_count = trunk_store.count()
    summary = window._v7_15_trunk_commitment_summary()
    after_count = trunk_store.count()

    assert before_count == after_count
    assert trunk_store.read_all_count == 1
    assert summary["available"] is True
    assert summary["read_only"] is True
    assert summary["total_commitments"] == 3
    assert summary["grouped_node_count"] == 2

    by_node = {
        record["node_key"]: record
        for record in summary["by_node"]
    }

    assert by_node["character"]["node_label"] == "CHARACTER_DEVELOPMENT"
    assert by_node["character"]["commitment_count"] == 2
    assert by_node["character"]["latest_cycle"] == 3
    assert by_node["character"]["latest_step"] == 30
    assert by_node["internal"]["commitment_count"] == 1


def test_compact_corpse_includes_v7_15_seed_and_trunk_visibility() -> None:
    full_capture = {
        "capture_id": "synthetic_v7_15_capture",
        "timestamp": "2026-07-05T00:00:00+00:00",
        "metadata": {
            "global_step_count": 12,
            "runtime_step_limit": 50,
            "runtime_step_limit_enabled": True,
            "v7_1_trunk_commitment_count": 3,
            "v7_3_commitments_with_embedding": 3,
            "v7_3_embedding_failures": 0,
            "v7_3_embedding_failure_records": [],
            "v7_3_embedding_dim": 768,
            "v7_15_trunk_commitment_summary": {
                "v7_15_trunk_commitment_summary": True,
                "read_only": True,
                "available": True,
                "total_commitments": 3,
                "grouped_node_count": 2,
                "by_node": [
                    {
                        "node_key": "character",
                        "node_label": "CHARACTER_DEVELOPMENT",
                        "commitment_count": 2,
                        "cycles": [1, 3],
                        "steps": [10, 30],
                        "latest_cycle": 3,
                        "latest_step": 30,
                    },
                    {
                        "node_key": "internal",
                        "node_label": "INTERNAL_MOTIVATIONS",
                        "commitment_count": 1,
                        "cycles": [4],
                        "steps": [40],
                        "latest_cycle": 4,
                        "latest_step": 40,
                    },
                ],
                "blocking_flags": [],
                "warning_flags": [],
            },
            "v6_22_branch_completion_state_by_node_id": {
                "story_root": {
                    "label": "Story Outline",
                    "depth": 1,
                    "parent_objective_node_id": "seed",
                    "child_count": 1,
                    "branch_completion_state": (
                        BRANCH_COMPLETION_STATE_CONTRIBUTED
                    ),
                },
                "character": {
                    "label": "CHARACTER_DEVELOPMENT",
                    "depth": 2,
                    "parent_objective_node_id": "story_root",
                    "child_count": 1,
                    "branch_completion_state": (
                        BRANCH_COMPLETION_STATE_CONTRIBUTED
                    ),
                },
            },
        },
        "payload": {
            "global_session_history": [
                {
                    "global_step": 9,
                    "step_type": "seed_check",
                    "node_id": "seed",
                    "node_label": "Seed",
                    "result_ref": "seed_conductor_result",
                    "v6_19_seed_conductor": True,
                    "v6_19_children_added": 0,
                    "v7_15_local_branch_mature": True,
                    "v7_15_recursive_tree_mature": False,
                    "v7_15_recursive_pending_depth": True,
                    "v7_15_recursive_pending_descendant_count": 2,
                    "v7_15_recursive_pending_descendants": [
                        {
                            "node_id": "internal",
                            "node_label": "INTERNAL_MOTIVATIONS",
                            "branch_completion_state": (
                                BRANCH_COMPLETION_STATE_SEEDED
                            ),
                            "path": (
                                "Story Outline / CHARACTER_DEVELOPMENT / "
                                "MOTIVATIONS / INTERNAL_MOTIVATIONS"
                            ),
                        }
                    ],
                    "v7_15_recursive_pending_depth_cycle_detected": False,
                    "v7_15_recursive_pending_depth_blocking_flags": [],
                    "v7_15_seed_branch_maturity_records": [
                        {
                            "node_id": "character",
                            "node_label": "CHARACTER_DEVELOPMENT",
                            "v7_15_local_branch_mature": True,
                            "v7_15_recursive_tree_mature": False,
                        }
                    ],
                }
            ],
            "runtime_history_state": {
                "entries": [],
            },
        },
    }

    compact = build_compact_diagnostic_corpse(full_capture)

    trunk_stats = compact["trunk_stats"]
    assert trunk_stats["commitment_count"] == 3
    assert trunk_stats["per_node_commitments"][0]["node_key"] == "character"
    assert trunk_stats["per_node_commitments"][0]["commitment_count"] == 2

    seed_events = compact["seed_growth_events"]["items"]
    assert len(seed_events) == 1
    assert seed_events[0]["v7_15_local_branch_mature"] is True
    assert seed_events[0]["v7_15_recursive_tree_mature"] is False
    assert seed_events[0]["v7_15_recursive_pending_depth"] is True
    assert seed_events[0]["v7_15_recursive_pending_descendant_count"] == 2


def run_all() -> None:
    test_recursive_pending_depth_detects_seeded_grandchildren()
    test_recursive_pending_depth_is_false_when_subtree_clean()
    test_recursive_pending_depth_detects_active_descendant()
    test_seed_prompt_exposes_local_and_recursive_maturity()
    test_ui_maturity_context_distinguishes_local_from_recursive()
    test_ui_maturity_context_converges_when_subtree_clean()
    test_trunk_commitment_summary_groups_by_node_without_mutation()
    test_compact_corpse_includes_v7_15_seed_and_trunk_visibility()

    print("PASS: v7_15_recursive_maturity_and_trunk_visibility_smoke")


if __name__ == "__main__":
    run_all()