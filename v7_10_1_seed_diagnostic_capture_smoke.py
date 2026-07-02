from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from crankshaft_compact_corpse import build_compact_diagnostic_corpse
from crankshaft_ui import (
    V7_10_1_RAW_SEED_RESPONSE_MAX_CHARS,
    _v7_10_1_seed_diagnostic_record,
    _v7_10_1_seed_prompt_existing_children_snapshot,
)


@dataclass
class SyntheticNode:
    objective_node_id: str
    label: str
    description: str = ""
    child_objective_node_ids: list[str] = field(default_factory=list)


@dataclass
class SyntheticTree:
    nodes_by_id: dict[str, SyntheticNode]


def _make_tree() -> SyntheticTree:
    conflict = SyntheticNode(
        objective_node_id="branch_conflict",
        label="CONFLICT_AND_STAKES",
        description="Conflict branch.",
        child_objective_node_ids=[
            "child_antagonist",
            "child_stakes",
        ],
    )
    antagonist = SyntheticNode(
        objective_node_id="child_antagonist",
        label="ANTAGONIST_MOTIVATION",
        description="Why the antagonist believes control is morally necessary.",
    )
    stakes = SyntheticNode(
        objective_node_id="child_stakes",
        label="STAKES_CLARIFICATION",
        description="What can be lost if the protagonist fails.",
    )
    plot = SyntheticNode(
        objective_node_id="branch_plot",
        label="PLOT_STRUCTURE",
        description="Plot branch.",
        child_objective_node_ids=[],
    )

    return SyntheticTree(
        nodes_by_id={
            conflict.objective_node_id: conflict,
            antagonist.objective_node_id: antagonist,
            stakes.objective_node_id: stakes,
            plot.objective_node_id: plot,
        }
    )


def _assert(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_seed_diagnostic_record_success_uses_prompt_time_snapshot() -> None:
    tree = _make_tree()
    child_nodes = [
        tree.nodes_by_id["branch_conflict"],
        tree.nodes_by_id["branch_plot"],
    ]

    snapshot = _v7_10_1_seed_prompt_existing_children_snapshot(
        child_nodes=child_nodes,
        tree=tree,
    )

    # Mutate the tree after prompt-build time. The diagnostic must keep the
    # prompt-time snapshot and must not reconstruct from current tree state.
    tree.nodes_by_id["branch_conflict"].child_objective_node_ids.append(
        "child_after_prompt"
    )
    tree.nodes_by_id["child_after_prompt"] = SyntheticNode(
        objective_node_id="child_after_prompt",
        label="SHOULD_NOT_APPEAR",
        description="This was added after the prompt snapshot.",
    )

    raw_response = (
        "SEED_GROWTH:\n"
        "BRANCH: CONFLICT_AND_STAKES\n"
        "CHILD: CONFLICT_ESCALATION_PHASES\n"
        "PURPOSE: Define escalation beats.\n"
        "CHILD: CONFLICT_RESOLUTION_PHASES\n"
        "PURPOSE: Define resolution beats.\n"
    )

    payload: dict[str, Any] = {
        "raw_text": raw_response + ("x" * 4000),
        "prompt_text": "EXISTING DEPTH\nexisting_children\n" + ("p" * 4000),
        "prompt_record": {
            "metadata": {
                "v7_10_existing_children_shown": True,
                "v7_10_no_duplicate_framing": True,
                "v7_10_same_parent_duplicate_scope": True,
            }
        },
        "target_branch": "CONFLICT_AND_STAKES",
        "proposed_children": [
            {
                "label": "CONFLICT_ESCALATION_PHASES",
                "purpose": "Define escalation beats.",
            },
            {
                "label": "CONFLICT_RESOLUTION_PHASES",
                "purpose": "Define resolution beats.",
            },
        ],
        "blocking_flags": [],
        "warning_flags": [],
        "v7_10_1_branch_existing_children_snapshots": snapshot,
    }

    record = _v7_10_1_seed_diagnostic_record(
        payload=payload,
        prompt_context={},
        apply_outcome="success",
        apply_reason="seed_conductor_success",
        children_added=2,
    )

    _assert(record["v7_10_1_seed_diagnostic_capture"] is True, "capture flag missing")
    _assert(
        len(record["v7_10_1_raw_seed_response"])
        <= V7_10_1_RAW_SEED_RESPONSE_MAX_CHARS,
        "raw response bound not respected",
    )
    _assert(
        record["v7_10_1_parsed_target_branch"] == "CONFLICT_AND_STAKES",
        "target branch not captured",
    )
    _assert(
        len(record["v7_10_1_parsed_proposed_children"]) == 2,
        "proposed children not captured",
    )
    _assert(
        record["v7_10_1_parsed_proposed_children"][0]["label"]
        == "CONFLICT_ESCALATION_PHASES",
        "first proposed child label not captured",
    )

    existing_snapshot = record["v7_10_1_existing_children_snapshot"]
    _assert(existing_snapshot["available"] is True, "existing snapshot unavailable")
    _assert(
        existing_snapshot["snapshot_source"] == "prompt_build_time",
        "snapshot source should be prompt_build_time",
    )
    _assert(
        existing_snapshot["existing_child_labels"]
        == ["ANTAGONIST_MOTIVATION", "STAKES_CLARIFICATION"],
        "existing snapshot should reflect prompt-time children only",
    )
    _assert(
        "SHOULD_NOT_APPEAR" not in existing_snapshot["existing_child_labels"],
        "snapshot was reconstructed from post-prompt tree state",
    )

    prompt_flags = record["v7_10_1_prompt_flags_present"]
    _assert(
        prompt_flags["v7_10_existing_children_shown"] is True,
        "existing-children prompt flag missing",
    )
    _assert(
        prompt_flags["v7_10_no_duplicate_framing"] is True,
        "no-duplicate prompt flag missing",
    )
    _assert(
        prompt_flags["v7_10_same_parent_duplicate_scope"] is True,
        "same-parent prompt flag missing",
    )


def test_seed_diagnostic_record_apply_zero_and_blocked() -> None:
    tree = _make_tree()
    snapshot = _v7_10_1_seed_prompt_existing_children_snapshot(
        child_nodes=[tree.nodes_by_id["branch_conflict"]],
        tree=tree,
    )

    base_payload = {
        "raw_text": "SEED_GROWTH:\nBRANCH: CONFLICT_AND_STAKES\n",
        "prompt_text": "EXISTING DEPTH\nexisting_children\n",
        "prompt_record": {
            "metadata": {
                "v7_10_existing_children_shown": True,
                "v7_10_no_duplicate_framing": True,
                "v7_10_same_parent_duplicate_scope": True,
            }
        },
        "target_branch": "CONFLICT_AND_STAKES",
        "proposed_children": [],
        "blocking_flags": ["v6_19_apply_seed_conductor_payload_added_zero_children"],
        "warning_flags": [],
        "v7_10_1_branch_existing_children_snapshots": snapshot,
    }

    apply_zero_record = _v7_10_1_seed_diagnostic_record(
        payload=base_payload,
        prompt_context={},
        apply_outcome="apply_zero",
        apply_reason="v6_19_apply_seed_conductor_payload_added_zero_children",
        children_added=0,
    )

    _assert(
        apply_zero_record["v7_10_1_apply_outcome"]["outcome"] == "apply_zero",
        "apply-zero outcome missing",
    )
    _assert(
        apply_zero_record["v7_10_1_apply_outcome"]["reason"]
        == "v6_19_apply_seed_conductor_payload_added_zero_children",
        "apply-zero reason missing",
    )

    blocked_record = _v7_10_1_seed_diagnostic_record(
        payload={
            **base_payload,
            "blocking_flags": ["parse:v6_19_missing_target_branch"],
            "target_branch": "",
        },
        prompt_context={},
        apply_outcome="blocked",
        apply_reason="parse:v6_19_missing_target_branch",
        children_added=0,
    )

    _assert(
        blocked_record["v7_10_1_apply_outcome"]["outcome"] == "blocked",
        "blocked outcome missing",
    )
    _assert(
        blocked_record["v7_10_1_apply_outcome"]["reason"]
        == "parse:v6_19_missing_target_branch",
        "blocked reason missing",
    )


def test_compact_surfaces_v7_10_1_fields_and_legacy_unavailable() -> None:
    diagnostic_record = {
        "v7_10_1_seed_diagnostic_capture": True,
        "v7_10_1_raw_seed_response": "SEED_GROWTH: ...",
        "v7_10_1_raw_seed_response_chars": 16,
        "v7_10_1_parsed_target_branch": "CONFLICT_AND_STAKES",
        "v7_10_1_parsed_proposed_children": [
            {
                "label": "CONFLICT_ESCALATION_PHASES",
                "purpose": "Define escalation beats.",
            }
        ],
        "v7_10_1_existing_children_snapshot": {
            "available": True,
            "snapshot_source": "prompt_build_time",
            "target_branch": "CONFLICT_AND_STAKES",
            "existing_child_labels": ["ANTAGONIST_MOTIVATION"],
            "existing_children": [
                {
                    "label": "ANTAGONIST_MOTIVATION",
                    "purpose": "Existing purpose.",
                }
            ],
        },
        "v7_10_1_prompt_flags_present": {
            "v7_10_existing_children_shown": True,
            "v7_10_no_duplicate_framing": True,
            "v7_10_same_parent_duplicate_scope": True,
        },
        "v7_10_1_prompt_text_excerpt": "EXISTING DEPTH\nexisting_children\n",
        "v7_10_1_prompt_text_chars": 33,
        "v7_10_1_apply_outcome": {
            "outcome": "success",
            "reason": "seed_conductor_success",
            "children_added": 1,
            "blocking_flags": [],
            "warning_flags": [],
        },
        "v7_10_1_diagnostic_bounds": {
            "raw_seed_response_max_chars": 3000,
            "prompt_excerpt_max_chars": 3000,
            "parsed_child_purpose_max_chars": 1000,
            "existing_child_purpose_max_chars": 120,
        },
    }

    full_capture = {
        "capture_id": "synthetic_v7_10_1_capture",
        "timestamp": "2026-07-02T00:00:00+00:00",
        "metadata": {
            "global_step_count": 3,
            "runtime_step_limit": 80,
            "runtime_step_limit_enabled": True,
            "v6_22_branch_completion_state_by_node_id": {},
        },
        "payload": {
            "global_session_history": [
                {
                    "global_step": 1,
                    "node_id": "seed",
                    "node_label": "Seed",
                    "step_type": "seed_check",
                    "result_ref": "seed_conductor_result",
                    "v6_19_seed_conductor": True,
                    "seed_conducted": True,
                    "v6_19_children_added": 1,
                    "v6_19_target_branch": "CONFLICT_AND_STAKES",
                    **diagnostic_record,
                },
                {
                    "global_step": 2,
                    "node_id": "seed",
                    "node_label": "Seed",
                    "step_type": "seed_check",
                    "result_ref": "seed_conductor_result",
                    "v6_19_seed_conductor": True,
                    "seed_conducted": True,
                    "v6_19_children_added": 1,
                    "v6_19_target_branch": "PLOT_STRUCTURE",
                },
            ]
        },
    }

    compact = build_compact_diagnostic_corpse(full_capture)
    events = compact["seed_growth_events"]["items"]

    _assert(len(events) == 2, "expected two seed events")

    new_event = events[0]
    _assert(
        new_event["proposed_children_source"] == "v7_10_1_parsed_proposed_children",
        "compact did not use V7.10.1 proposed children",
    )
    _assert(
        new_event["proposed_children"][0]["label"] == "CONFLICT_ESCALATION_PHASES",
        "compact did not surface proposed child label",
    )
    _assert(
        new_event["v7_10_1_seed_diagnostic_capture"] is True,
        "compact did not surface V7.10.1 capture flag",
    )
    _assert(
        new_event["existing_children_snapshot"]["existing_child_labels"]
        == ["ANTAGONIST_MOTIVATION"],
        "compact did not surface existing children snapshot",
    )
    _assert(
        new_event["prompt_flags_present"]["v7_10_existing_children_shown"] is True,
        "compact did not surface prompt flags",
    )

    legacy_event = events[1]
    _assert(
        legacy_event["v7_10_1_seed_diagnostic_capture"] is False,
        "legacy event should not claim V7.10.1 capture",
    )
    _assert(
        legacy_event["proposed_children"]["status"] == "unavailable",
        "legacy event should preserve unavailable marker",
    )


def run_all() -> None:
    test_seed_diagnostic_record_success_uses_prompt_time_snapshot()
    test_seed_diagnostic_record_apply_zero_and_blocked()
    test_compact_surfaces_v7_10_1_fields_and_legacy_unavailable()
    print("PASS: v7_10_1_seed_diagnostic_capture_smoke")


if __name__ == "__main__":
    run_all()