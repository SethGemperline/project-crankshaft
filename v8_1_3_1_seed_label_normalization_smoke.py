from __future__ import annotations

import inspect
from dataclasses import dataclass, field
from types import MethodType
from typing import Any

from crankshaft_ui import (
    CrankshaftMainWindow,
    V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD,
    _parse_seed_conductor_output,
    _parse_seed_decomposition,
    _v6_19_clean_seed_label,
    _v6_19_normalize_seed_label,
)
from objective_tree import (
    BRANCH_COMPLETION_STATE_CONTRIBUTED,
    BRANCH_COMPLETION_STATE_KEY,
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


class SyntheticTree:
    def __init__(self) -> None:
        self.nodes_by_id: dict[str, SyntheticNode] = {}
        self.created_counter = 0

    def add_node(self, node: SyntheticNode) -> SyntheticNode:
        self.nodes_by_id[node.objective_node_id] = node
        return node

    def add_child_node(
        self,
        *,
        parent_objective_node_id: str,
        label: str,
        description: str,
        status: str,
        created_by: str,
        notes: str,
        metadata: dict[str, Any],
    ) -> SyntheticNode:
        self.created_counter += 1
        node_id = f"synthetic_created_{self.created_counter}"
        parent = self.nodes_by_id[parent_objective_node_id]

        child = SyntheticNode(
            objective_node_id=node_id,
            label=label,
            description=description,
            depth=int(parent.depth or 0) + 1,
            parent_objective_node_id=parent_objective_node_id,
            child_objective_node_ids=[],
            metadata=dict(metadata or {}),
        )
        self.nodes_by_id[node_id] = child
        parent.child_objective_node_ids.append(node_id)
        return child


class SyntheticMapPanel:
    def __init__(self, tree: SyntheticTree) -> None:
        self.tree = tree


class SyntheticSeedWindow:
    def __init__(self, tree: SyntheticTree, story_root: SyntheticNode) -> None:
        self.map_panel = SyntheticMapPanel(tree)
        self.story_root = story_root

        self._apply_seed_conductor_payload = MethodType(
            CrankshaftMainWindow._apply_seed_conductor_payload,
            self,
        )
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
        self._v7_15_branch_recursive_pending_depth_report = MethodType(
            CrankshaftMainWindow._v7_15_branch_recursive_pending_depth_report,
            self,
        )
        self._v8_1_3_6_descendant_normalized_labels = MethodType(
            CrankshaftMainWindow._v8_1_3_6_descendant_normalized_labels,
            self,
        )

    def _v6_18_reasoning_root_node(self) -> SyntheticNode:
        return self.story_root

    def _v6_19_story_outline_child_nodes(
        self,
        story_outline_node: SyntheticNode,
    ) -> list[SyntheticNode]:
        return [
            self.map_panel.tree.nodes_by_id[child_id]
            for child_id in list(story_outline_node.child_objective_node_ids or [])
            if child_id in self.map_panel.tree.nodes_by_id
        ]


class SyntheticMaturityWindow:
    def __init__(self) -> None:
        self.v8_1_recursive_maturity_stable_readings = 9
        self.v8_1_maturity_counter_label = None

        self._update_v8_1_maturity_counter_display = MethodType(
            CrankshaftMainWindow._update_v8_1_maturity_counter_display,
            self,
        )
        self._v8_1_reset_maturity_stability = MethodType(
            CrankshaftMainWindow._v8_1_reset_maturity_stability,
            self,
        )


def _assert(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _make_tree_with_bracketed_branch() -> tuple[SyntheticTree, SyntheticNode, SyntheticNode]:
    tree = SyntheticTree()

    seed = tree.add_node(
        SyntheticNode(
            objective_node_id="seed",
            label="Seed",
            description="Growth conductor.",
            depth=0,
            metadata={"v6_18_seed_node": True},
        )
    )
    story_root = tree.add_node(
        SyntheticNode(
            objective_node_id="story_root",
            label="Hidden Magical School Short Story",
            description="Build the hidden magical school short story.",
            depth=1,
            parent_objective_node_id=seed.objective_node_id,
            child_objective_node_ids=["branch_history"],
        )
    )
    branch = tree.add_node(
        SyntheticNode(
            objective_node_id="branch_history",
            label="[Historical Mystery]",
            description="Develop the school's hidden past.",
            depth=2,
            parent_objective_node_id=story_root.objective_node_id,
            child_objective_node_ids=[],
            metadata={
                BRANCH_COMPLETION_STATE_KEY: BRANCH_COMPLETION_STATE_CONTRIBUTED,
            },
        )
    )

    return tree, story_root, branch


def _payload_from_parse(parse_result: dict[str, Any]) -> dict[str, Any]:
    return {
        **parse_result,
        "parse_result": dict(parse_result),
        "target_branch": parse_result.get("target_branch", ""),
        "target_child": parse_result.get("target_child", ""),
        "proposed_children": list(parse_result.get("proposed_children", []) or []),
        "child_count": int(parse_result.get("child_count", 0) or 0),
        "v7_11_weigh_outcome": parse_result.get("v7_11_weigh_outcome", ""),
        "v7_11_seed_mature_no_growth": bool(
            parse_result.get("v7_11_seed_mature_no_growth", False)
        ),
        "v7_11_mature_reason": parse_result.get("v7_11_mature_reason", ""),
        "v7_12_subdivide_existing_child_target_label": parse_result.get(
            "v7_12_subdivide_existing_child_target_label",
            "",
        ),
    }


def test_seed_decomposition_strips_wrapper_labels() -> None:
    domains = _parse_seed_decomposition(
        """
SEED_DECOMPOSITION:
DOMAIN: [Historical Mystery]
PURPOSE: Develop the secret tied to the school's past.
DOMAIN: `[Magical System]`
PURPOSE: Define the limits and costs of magic.
DOMAIN: *[Protagonist's Journey]*
PURPOSE: Define the student's first-year arc.
        """
    )

    labels = [domain["label"] for domain in domains]

    _assert(
        labels == [
            "Historical Mystery",
            "Magical System",
            "Protagonist's Journey",
        ],
        f"Seed decomposition labels were not cleaned: {labels}",
    )
    _assert(
        all("[" not in label and "]" not in label for label in labels),
        "Wrapper brackets must not survive Seed decomposition parsing",
    )


def test_seed_label_normalization_collapses_wrapper_variants() -> None:
    variants = [
        "[Historical Mystery]",
        "Historical Mystery",
        "HISTORICAL_MYSTERY",
        "`[Historical Mystery]`",
        "*[Historical Mystery]*",
        "historical-mystery",
    ]

    normalized = {
        _v6_19_normalize_seed_label(variant)
        for variant in variants
    }

    _assert(
        normalized == {"HISTORICAL_MYSTERY"},
        f"Wrapper variants did not normalize together: {normalized}",
    )
    _assert(
        _v6_19_clean_seed_label("[Historical Mystery]") == "Historical Mystery",
        "Seed label cleaner should strip simple square brackets",
    )


def test_seed_conductor_parse_accepts_unwrapped_branch_against_wrapped_known_label() -> None:
    parse_result = _parse_seed_conductor_output(
        """
SEED_GROWTH:
OUTCOME: WIDEN
BRANCH: Historical Mystery
TARGET_CHILD: NONE
CHILD: Clues and Evidence
PURPOSE: Define the clues that reveal the school's old secret.
CHILD: Time Period Context
PURPOSE: Define the historical era behind the mystery.
        """,
        story_outline_child_labels=["[Historical Mystery]"],
    )

    _assert(parse_result["succeeded"] is True, "Wrapped known branch should parse")
    _assert(parse_result["target_branch"] == "HISTORICAL_MYSTERY", "Target branch mismatch")
    _assert(parse_result["v7_11_weigh_outcome"] == "WIDEN", "Outcome mismatch")
    _assert(
        parse_result["blocking_flags"] == [],
        f"Unexpected parse blockers: {parse_result['blocking_flags']}",
    )


def test_seed_conductor_apply_matches_unwrapped_target_to_wrapped_branch_label() -> None:
    tree, story_root, branch = _make_tree_with_bracketed_branch()
    window = SyntheticSeedWindow(tree, story_root)

    parse_result = _parse_seed_conductor_output(
        """
SEED_GROWTH:
OUTCOME: WIDEN
BRANCH: Historical Mystery
TARGET_CHILD: NONE
CHILD: Clues and Evidence
PURPOSE: Define the clues that reveal the school's old secret.
CHILD: Time Period Context
PURPOSE: Define the historical era behind the mystery.
        """,
        story_outline_child_labels=[branch.label],
    )
    payload = _payload_from_parse(parse_result)

    before_children = list(branch.child_objective_node_ids)
    added_count = window._apply_seed_conductor_payload(payload)

    _assert(added_count == 2, "Apply should add two children under bracketed branch")
    _assert(
        payload["v7_11_apply_blocking_flags"] == [],
        f"Unexpected apply blockers: {payload['v7_11_apply_blocking_flags']}",
    )
    _assert(
        len(branch.child_objective_node_ids) == len(before_children) + 2,
        "WIDEN should attach children under the matched branch",
    )

    created_labels = [
        tree.nodes_by_id[child_id].label
        for child_id in branch.child_objective_node_ids
        if child_id not in before_children
    ]

    _assert(
        created_labels == [
            "CLUES_AND_EVIDENCE",
            "TIME_PERIOD_CONTEXT",
        ],
        f"Created child labels mismatch: {created_labels}",
    )


def test_maturity_reset_helper_zeroes_counter() -> None:
    window = SyntheticMaturityWindow()

    result = window._v8_1_reset_maturity_stability(
        reason="seed_conductor_apply_blocked"
    )

    _assert(
        window.v8_1_recursive_maturity_stable_readings == 0,
        "Maturity reset helper should zero stable readings",
    )
    _assert(result["v8_1_maturity_stability_reset"] is True, "Reset flag missing")
    _assert(result["stable_readings"] == 0, "Reset result stable readings mismatch")
    _assert(
        result["recommended_threshold"] == V8_1_PRODUCTION_MATURITY_STABLE_THRESHOLD,
        "Reset result threshold mismatch",
    )


def test_seed_conductor_finished_wires_maturity_resets() -> None:
    source = inspect.getsource(CrankshaftMainWindow._handle_seed_conductor_finished)

    _assert(
        source.count("_v8_1_reset_maturity_stability") >= 3,
        "Seed conductor finish path should reset maturity on blocked/apply/success paths",
    )
    _assert(
        "seed_conductor_added_children" in source,
        "Successful Seed growth should reset maturity after adding children",
    )
    _assert(
        "v8_1_maturity_stability_reset" in source,
        "Seed conductor history should expose maturity reset records",
    )


def run_all() -> None:
    test_seed_decomposition_strips_wrapper_labels()
    test_seed_label_normalization_collapses_wrapper_variants()
    test_seed_conductor_parse_accepts_unwrapped_branch_against_wrapped_known_label()
    test_seed_conductor_apply_matches_unwrapped_target_to_wrapped_branch_label()
    test_maturity_reset_helper_zeroes_counter()
    test_seed_conductor_finished_wires_maturity_resets()

    print("PASS: v8_1_3_1_seed_label_normalization_smoke")


if __name__ == "__main__":
    run_all()