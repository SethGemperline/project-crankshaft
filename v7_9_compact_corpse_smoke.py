from __future__ import annotations

import copy

from crankshaft_compact_corpse import (
    COMPACT_CORPSE_VERSION,
    build_compact_diagnostic_corpse,
    sanitize_corpse_save_name,
    unavailable,
)


def _synthetic_full_capture() -> dict:
    return {
        "version": "synthetic_full_capture",
        "packet_kind": "crankshaft_run_capture",
        "capture_id": "synthetic_capture_v7_9",
        "timestamp": "2026-07-01T12:00:00+00:00",
        "step_count": 12,
        "latest_bridge_selected_step_type": "route_child_question",
        "latest_bridge_stop_reason": "max_steps_reached",
        "blocking_flags": [],
        "warning_flags": ["top_warning"],
        "metadata": {
            "global_step_count": 12,
            "runtime_step_limit": 12,
            "runtime_step_limit_enabled": True,
            "v6_22_branch_completion_state_by_node_id": {
                "root": {
                    "label": "Seed",
                    "depth": 0,
                    "parent_objective_node_id": "",
                    "child_count": 1,
                    "branch_completion_state": "contributed",
                },
                "story": {
                    "label": "Story Outline",
                    "depth": 1,
                    "parent_objective_node_id": "root",
                    "child_count": 2,
                    "branch_completion_state": "contributed",
                },
                "conflict": {
                    "label": "CONFLICT_AND_STAKES",
                    "depth": 2,
                    "parent_objective_node_id": "story",
                    "child_count": 3,
                    "branch_completion_state": "contributed",
                },
                "conflict_types": {
                    "label": "CONFLICT_TYPES",
                    "depth": 3,
                    "parent_objective_node_id": "conflict",
                    "child_count": 0,
                    "branch_completion_state": "contributed",
                },
                "core_conflict_types": {
                    "label": "CORE_CONFLICT_TYPES",
                    "depth": 3,
                    "parent_objective_node_id": "conflict",
                    "child_count": 0,
                    "branch_completion_state": "active",
                },
                "antagonist_motivation": {
                    "label": "ANTAGONIST_MOTIVATION",
                    "depth": 3,
                    "parent_objective_node_id": "conflict",
                    "child_count": 0,
                    "branch_completion_state": "seeded",
                },
                "theme": {
                    "label": "THEMATIC_FOCUS",
                    "depth": 2,
                    "parent_objective_node_id": "story",
                    "child_count": 0,
                    "branch_completion_state": "contributed",
                },
            },
            "v7_1_trunk_commitment_count": 4,
            "v7_2_trunk_text_stats": {
                "commitment_count": 4,
                "avg_chars": 123.5,
                "max_chars": 200,
                "min_chars": 80,
            },
            "v7_3_commitments_with_embedding": 4,
            "v7_3_embedding_failures": 0,
            "v7_3_embedding_failure_records": [],
            "v7_3_embedding_dim": 768,
            "v7_5_trunk_total_commitments": 4,
            "v7_5_trunk_embedded_commitments": 4,
            "v7_5_retrieval_events": 2,
            "v7_5_retrieval_failures": 0,
            "v7_5_retrieval_event_records": [
                {
                    "v7_5_retrieval_event": True,
                    "query_node_key": "conflict_types",
                    "retrieved_commitments": [
                        {
                            "node_key": "core_conflict_types",
                            "score": 0.91,
                        }
                    ],
                    "self_match_excluded": True,
                    "warning_flags": ["retrieval_warning"],
                }
            ],
            "v7_5_retrieval_failure_records": [],
            "v7_8_synthesis_retrieval_events": 1,
            "v7_8_synthesis_retrieval_failures": 0,
            "v7_8_synthesis_retrieval_event_records": [
                {
                    "v7_8_synthesis_retrieval_event": True,
                    "query_node_key": "conflict",
                    "scope_node_keys": [
                        "conflict_types",
                        "core_conflict_types",
                        "antagonist_motivation",
                        "theme",
                    ],
                    "children_count": 3,
                    "siblings_count": 1,
                    "commitment_count": 4,
                }
            ],
            "v7_8_synthesis_retrieval_failure_records": [],
        },
        "payload": {
            "global_step_count": 12,
            "global_session_history": [
                {
                    "global_step": 1,
                    "step_type": "seed_decomposition",
                    "node_id": "story",
                    "node_label": "Story Outline",
                    "result_ref": "v6_17_seed_decomposition_result",
                    "seed_domain_count": 2,
                    "seed_domains": [
                        {
                            "label": "CONFLICT_AND_STAKES",
                            "purpose": "Define the conflict engine and stakes.",
                        },
                        {
                            "label": "THEMATIC_FOCUS",
                            "purpose": "Define thematic pressure and symbolic focus.",
                        },
                    ],
                    "v6_17_seed_decomposition": True,
                    "warning_flags": ["seed_warning"],
                },
                {
                    "global_step": 6,
                    "step_type": "seed_check",
                    "node_id": "root",
                    "node_label": "Seed",
                    "result_ref": "seed_conductor_result",
                    "v6_19_seed_conductor": True,
                    "seed_conducted": True,
                    "v6_19_target_branch": "CONFLICT_AND_STAKES",
                    "v6_19_children_added": 2,
                    "proposed_children": [
                        {
                            "label": "CONFLICT_TYPES",
                            "purpose": "Separate inner, outer, and relational conflicts.",
                        },
                        {
                            "label": "ANTAGONIST_MOTIVATION",
                            "purpose": "Explain the antagonist's pressure and motives.",
                        },
                    ],
                    "warning_flags": ["seed_warning"],
                },
                {
                    "global_step": 9,
                    "step_type": "seed_check",
                    "node_id": "root",
                    "node_label": "Seed",
                    "result_ref": "seed_conductor_apply_blocked",
                    "v6_19_seed_conductor": True,
                    "seed_conducted": False,
                    "v6_19_target_branch": "CONFLICT_AND_STAKES",
                    "v6_19_children_added": 0,
                    "proposed_children": [
                        {
                            "label": "CORE_CONFLICT_TYPES",
                            "purpose": "Clarify the central conflict categories.",
                        }
                    ],
                    "blocking_flags": [
                        "v6_19_apply_seed_conductor_payload_added_zero_children"
                    ],
                },
            ],
            "runtime_history_state": {
                "entries": [
                    {
                        "global_step": 2,
                        "step_type": "execute_leaf",
                        "node_id": "leaf_1",
                        "node_label": "Leaf One",
                        "result_ref": "live_leaf_execution_result",
                        "metadata": {
                            "parsed_leaf_output": "Leaf output one.",
                        },
                    },
                    {
                        "global_step": 3,
                        "step_type": "execute_leaf",
                        "node_id": "leaf_2",
                        "node_label": "Leaf Two",
                        "result_ref": "live_leaf_execution_result",
                        "metadata": {
                            "parsed_leaf_output": "Leaf output two.",
                        },
                    },
                    {
                        "global_step": 4,
                        "step_type": "execute_leaf",
                        "node_id": "leaf_3",
                        "node_label": "Leaf Three",
                        "result_ref": "live_leaf_execution_result",
                        "metadata": {
                            "parsed_leaf_output": "Leaf output three.",
                        },
                    },
                    {
                        "global_step": 7,
                        "step_type": "answer_synthesis",
                        "node_id": "synth_1",
                        "node_label": "Synthesis One",
                        "result_ref": "live_answer_synthesis_result",
                        "metadata": {
                            "answer_synthesis": "Synthesis output one.",
                        },
                    },
                    {
                        "global_step": 8,
                        "step_type": "answer_synthesis",
                        "node_id": "synth_2",
                        "node_label": "Synthesis Two",
                        "result_ref": "live_answer_synthesis_result",
                        "metadata": {
                            "answer_synthesis": "Synthesis output two.",
                        },
                    },
                    {
                        "global_step": 10,
                        "step_type": "answer_synthesis",
                        "node_id": "synth_3",
                        "node_label": "Synthesis Three",
                        "result_ref": "live_answer_synthesis_result",
                        "metadata": {
                            "answer_synthesis": "Synthesis output three.",
                        },
                    },
                ]
            },
        },
    }


def test_required_sections_present() -> None:
    compact = build_compact_diagnostic_corpse(_synthetic_full_capture())

    required_sections = [
        "run_health",
        "tree_shape",
        "seed_growth_events",
        "duplicate_candidates",
        "trunk_stats",
        "retrieval_stats",
        "late_leaf_outputs",
        "late_synthesis_outputs",
        "late_history_tail",
    ]

    assert compact["version"] == COMPACT_CORPSE_VERSION
    assert compact["packet_kind"] == "compact_diagnostic_corpse"

    for section in required_sections:
        assert section in compact, section


def test_warning_families_are_counts() -> None:
    compact = build_compact_diagnostic_corpse(_synthetic_full_capture())
    warning_counts = compact["run_health"]["warning_family_counts"]

    assert isinstance(warning_counts, dict)
    assert warning_counts["seed_warning"] == 2
    assert warning_counts["top_warning"] == 1
    assert "warning_flags" not in warning_counts


def test_seed_growth_events_keep_exact_proposals_and_apply_zero_reason() -> None:
    compact = build_compact_diagnostic_corpse(_synthetic_full_capture())
    seed_events = compact["seed_growth_events"]["items"]

    successful_growth = next(
        item
        for item in seed_events
        if item.get("result_ref") == "seed_conductor_result"
    )
    apply_zero = next(
        item
        for item in seed_events
        if item.get("result_ref") == "seed_conductor_apply_blocked"
    )

    assert successful_growth["proposed_children"] == [
        {
            "label": "CONFLICT_TYPES",
            "purpose": "Separate inner, outer, and relational conflicts.",
        },
        {
            "label": "ANTAGONIST_MOTIVATION",
            "purpose": "Explain the antagonist's pressure and motives.",
        },
    ]

    assert apply_zero["proposed_children"] == [
        {
            "label": "CORE_CONFLICT_TYPES",
            "purpose": "Clarify the central conflict categories.",
        }
    ]
    assert apply_zero["apply_zero_reason"]["source"] == "blocking_or_warning_flags"
    assert apply_zero["apply_zero_reason"]["flags"] == [
        "v6_19_apply_seed_conductor_payload_added_zero_children"
    ]


def test_late_outputs_are_actual_text_and_bounded() -> None:
    compact = build_compact_diagnostic_corpse(
        _synthetic_full_capture(),
        late_leaf_output_limit=2,
        late_synthesis_output_limit=2,
    )

    leaf_outputs = compact["late_leaf_outputs"]["items"]
    synthesis_outputs = compact["late_synthesis_outputs"]["items"]

    assert compact["late_leaf_outputs"]["count"] == 2
    assert [item["text"] for item in leaf_outputs] == [
        "Leaf output two.",
        "Leaf output three.",
    ]

    assert compact["late_synthesis_outputs"]["count"] == 2
    assert [item["text"] for item in synthesis_outputs] == [
        "Synthesis output two.",
        "Synthesis output three.",
    ]


def test_builder_is_read_only() -> None:
    full_capture = _synthetic_full_capture()
    before = copy.deepcopy(full_capture)

    build_compact_diagnostic_corpse(full_capture)

    assert full_capture == before


def test_missing_fields_are_marked_unavailable() -> None:
    compact = build_compact_diagnostic_corpse(
        {
            "capture_id": "missing_fields_capture",
            "payload": {
                "global_session_history": [],
            },
        }
    )

    assert compact["tree_shape"]["available"] is False
    assert compact["tree_shape"]["unavailable"]["status"] == "unavailable"

    assert compact["seed_growth_events"]["available"] is False
    assert compact["seed_growth_events"]["unavailable"]["status"] == "unavailable"

    assert compact["trunk_stats"]["commitment_count"]["status"] == "unavailable"


def test_duplicate_candidates_detect_same_parent_overlap() -> None:
    compact = build_compact_diagnostic_corpse(_synthetic_full_capture())
    duplicate_items = compact["duplicate_candidates"]["items"]

    labels = {
        (
            item["parent_label"],
            item["left"]["label"],
            item["right"]["label"],
        )
        for item in duplicate_items
    }

    assert (
        "CONFLICT_AND_STAKES",
        "CONFLICT_TYPES",
        "CORE_CONFLICT_TYPES",
    ) in labels


def test_retrieval_stats_include_self_exclusion_and_scope_leak_count() -> None:
    compact = build_compact_diagnostic_corpse(_synthetic_full_capture())
    retrieval_stats = compact["retrieval_stats"]

    assert retrieval_stats["v7_5_leaf_events"] == 2
    assert retrieval_stats["v7_5_leaf_failures"] == 0
    assert retrieval_stats["v7_5_self_match_excluded_count"] == 1
    assert retrieval_stats["v7_5_self_retrieval_violation_count"] == 0

    assert retrieval_stats["v7_8_synthesis_events"] == 1
    assert retrieval_stats["v7_8_synthesis_failures"] == 0
    assert retrieval_stats["v7_8_scope_leak_count"] == 0


def test_sanitize_corpse_save_name() -> None:
    assert sanitize_corpse_save_name("conflict_redundancy_run") == (
        "conflict_redundancy_run"
    )
    assert sanitize_corpse_save_name("bad:/name*with?stuff") == (
        "bad_name_with_stuff"
    )
    assert sanitize_corpse_save_name("   ") == ""


def run_all() -> None:
    test_required_sections_present()
    test_warning_families_are_counts()
    test_seed_growth_events_keep_exact_proposals_and_apply_zero_reason()
    test_late_outputs_are_actual_text_and_bounded()
    test_builder_is_read_only()
    test_missing_fields_are_marked_unavailable()
    test_duplicate_candidates_detect_same_parent_overlap()
    test_retrieval_stats_include_self_exclusion_and_scope_leak_count()
    test_sanitize_corpse_save_name()

    print("PASS: v7_9_compact_corpse_smoke")


if __name__ == "__main__":
    run_all()