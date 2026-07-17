from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from crankshaft_agent_output_parser import (
    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED,
    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS,
    CRANKSHAFT_AGENT_OUTPUT_STEP_ANSWER_SYNTHESIS,
    parse_agent_output,
    validate_parsed_agent_output,
)
from crankshaft_agent_prompt_builder import (
    build_answer_synthesis_prompt,
    validate_crankshaft_prompt_build_result,
)


PARENT_NODE_KEY = "objective_node_parent"
CHILD_A_NODE_KEY = "objective_node_child_a"
CHILD_B_NODE_KEY = "objective_node_child_b"

COMMITMENT_F1 = "canon_private_commitment_f1"
COMMITMENT_F2 = "canon_private_commitment_f2"
COMMITMENT_F3 = "canon_private_commitment_f3"
COMMITMENT_F4 = "canon_private_commitment_f4"

FACT_F1 = "Jack arrives in a blue service van."
FACT_F2 = "The castle has no existing internet connection."
FACT_F3 = "The castle already has a working internet connection."
FACT_F4 = "The headmistress controls access to the network room."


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


def _node_pair() -> tuple[SyntheticNode, SyntheticNode]:
    parent_node = SyntheticNode(
        objective_node_id=PARENT_NODE_KEY,
        label="Castle Installation Plan",
        description=(
            "Reconcile the child domains into one installation plan."
        ),
        depth=2,
        parent_objective_node_id="objective_node_root",
        child_objective_node_ids=[
            CHILD_A_NODE_KEY,
            CHILD_B_NODE_KEY,
        ],
    )
    higher_node = SyntheticNode(
        objective_node_id="objective_node_root",
        label="Cable Technician Castle Story",
        description="Produce the complete story reasoning.",
        depth=1,
    )

    return parent_node, higher_node


def _canon_packet() -> dict[str, Any]:
    candidates = [
        {
            "alias": "F1",
            "commitment_id": COMMITMENT_F1,
            "child_node_key": CHILD_A_NODE_KEY,
            "child_label": "Technician Arrival",
            "fact_text": FACT_F1,
            "depth": 3,
            "cycle": 1,
        },
        {
            "alias": "F2",
            "commitment_id": COMMITMENT_F2,
            "child_node_key": CHILD_B_NODE_KEY,
            "child_label": "Castle Infrastructure",
            "fact_text": FACT_F2,
            "depth": 3,
            "cycle": 2,
        },
        {
            "alias": "F3",
            "commitment_id": COMMITMENT_F3,
            "child_node_key": CHILD_B_NODE_KEY,
            "child_label": "Castle Infrastructure",
            "fact_text": FACT_F3,
            "depth": 3,
            "cycle": 2,
        },
        {
            "alias": "F4",
            "commitment_id": COMMITMENT_F4,
            "child_node_key": CHILD_B_NODE_KEY,
            "child_label": "Castle Infrastructure",
            "fact_text": FACT_F4,
            "depth": 3,
            "cycle": 3,
        },
    ]

    return {
        "built": True,
        "parent_node_key": PARENT_NODE_KEY,
        "parent_depth": 2,
        "direct_child_node_keys": [
            CHILD_A_NODE_KEY,
            CHILD_B_NODE_KEY,
        ],
        "candidates": candidates,
        "candidate_count": len(candidates),
        "total_candidate_chars": sum(
            len(candidate["fact_text"])
            for candidate in candidates
        ),
        "alias_to_commitment_id": {
            "F1": COMMITMENT_F1,
            "F2": COMMITMENT_F2,
            "F3": COMMITMENT_F3,
            "F4": COMMITMENT_F4,
        },
        "scope_node_keys": [
            PARENT_NODE_KEY,
            CHILD_A_NODE_KEY,
            CHILD_B_NODE_KEY,
        ],
        "reads_direct_children_only": True,
        "sibling_fact_channel_used": False,
        "uses_similarity_search": False,
        "uses_embeddings": False,
        "warning_flags": [],
        "blocking_flags": [],
    }


def _build_prompt(
    canon_fact_packet: Any,
):
    node, parent_node = _node_pair()

    return build_answer_synthesis_prompt(
        node=node,
        parent_node=parent_node,
        objective_interpretation=(
            "Combine the child reasoning into a coherent installation plan."
        ),
        child_results=[
            {
                "node_label": "Technician Arrival",
                "summary": (
                    "Jack arrives and prepares his installation equipment."
                ),
            },
            {
                "node_label": "Castle Infrastructure",
                "summary": (
                    "The castle infrastructure must be inspected before wiring."
                ),
            },
        ],
        is_middle_node=True,
        domain_label="Castle Installation Plan",
        canon_fact_packet=canon_fact_packet,
    )


def _parse(
    *,
    raw_text: str,
    prompt_text: str,
):
    return parse_agent_output(
        provider_result={
            "status": "success",
            "response": raw_text,
        },
        step_type=(
            CRANKSHAFT_AGENT_OUTPUT_STEP_ANSWER_SYNTHESIS
        ),
        prompt_text=prompt_text,
    )


def _assert_malformed_with(
    *,
    raw_text: str,
    prompt_text: str,
    blocker_fragment: str,
) -> None:
    result = _parse(
        raw_text=raw_text,
        prompt_text=prompt_text,
    )

    assert (
        result.parse_status
        == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED
    )
    assert not result.safe_for_backbone_candidate
    assert any(
        blocker_fragment in blocker
        for blocker in result.blocking_flags
    ), result.blocking_flags


def test_prompt_alias_boundary() -> str:
    prompt_result = _build_prompt(
        _canon_packet()
    )

    assert prompt_result.built
    assert not validate_crankshaft_prompt_build_result(
        prompt_result
    )

    prompt_text = prompt_result.prompt_text
    metadata = dict(
        prompt_result.prompt_record.metadata or {}
    )

    assert (
        "=== CANDIDATE FACTS FROM CHILDREN ==="
        in prompt_text
    )
    assert "[F1] (child: Technician Arrival)" in prompt_text
    assert "[F2] (child: Castle Infrastructure)" in prompt_text
    assert "[F3] (child: Castle Infrastructure)" in prompt_text
    assert "[F4] (child: Castle Infrastructure)" in prompt_text

    assert FACT_F1 in prompt_text
    assert FACT_F2 in prompt_text
    assert FACT_F3 in prompt_text
    assert FACT_F4 in prompt_text

    assert "RECONCILED_FACTS:" in prompt_text
    assert "CARRY: F1" in prompt_text
    assert "RESOLVE: F1" in prompt_text
    assert "SOURCE_IDS: F2, F3" in prompt_text
    assert "SUPERSEDES: F2, F3, F4" in prompt_text

    # Real commitment identifiers remain private.
    assert COMMITMENT_F1 not in prompt_text
    assert COMMITMENT_F2 not in prompt_text
    assert COMMITMENT_F3 not in prompt_text
    assert COMMITMENT_F4 not in prompt_text

    assert (
        metadata[
            "v8_13_canon_candidate_packet_supported"
        ]
        is True
    )
    assert (
        metadata[
            "v8_13_canon_candidate_packet_declared"
        ]
        is True
    )
    assert (
        metadata[
            "v8_13_canon_candidate_block_included"
        ]
        is True
    )
    assert (
        metadata["v8_13_canon_candidate_count"]
        == 4
    )
    assert (
        metadata["v8_13_canon_candidate_chars"]
        == (
            len(FACT_F1)
            + len(FACT_F2)
            + len(FACT_F3)
            + len(FACT_F4)
        )
    )
    assert (
        metadata[
            "v8_13_canon_alias_to_commitment_id"
        ]
        == {
            "F1": COMMITMENT_F1,
            "F2": COMMITMENT_F2,
            "F3": COMMITMENT_F3,
            "F4": COMMITMENT_F4,
        }
    )
    assert (
        metadata[
            "v8_13_real_commitment_ids_model_visible"
        ]
        is False
    )
    assert (
        metadata[
            "v8_13_canon_direct_children_only"
        ]
        is True
    )
    assert (
        metadata[
            "v8_13_canon_sibling_fact_channel_used"
        ]
        is False
    )
    assert (
        metadata[
            "v8_13_canon_uses_similarity_search"
        ]
        is False
    )
    assert (
        metadata[
            "v8_13_canon_uses_embeddings"
        ]
        is False
    )

    return prompt_text


def test_valid_reconciliation(
    prompt_text: str,
) -> None:
    raw_text = "\n".join(
        [
            (
                "SYNTHESIS: Jack arrives at the castle and "
                "begins by inspecting its network infrastructure."
            ),
            "",
            "RECONCILED_FACTS:",
            "CARRY: F1",
            "RESOLVE: F2",
            "SUPERSEDES: F2, F3",
            (
                "FACT: The headmistress alone may authorize "
                "entry to the network room."
            ),
            "SOURCE_IDS: F4",
            "SUPERSEDES: F4",
        ]
    )

    result = _parse(
        raw_text=raw_text,
        prompt_text=prompt_text,
    )

    assert (
        result.parse_status
        == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
    )
    assert result.safe_for_backbone_candidate
    assert not validate_parsed_agent_output(result)
    assert not result.blocking_flags

    assert result.parsed_text == (
        "Jack arrives at the castle and begins by inspecting "
        "its network infrastructure."
    )
    assert "RECONCILED_FACTS:" not in result.parsed_text
    assert "CARRY: F1" not in result.parsed_text

    metadata = dict(result.metadata or {})
    records = list(
        metadata[
            "v8_13_reconciled_canon_records"
        ]
    )

    assert (
        metadata[
            "v8_13_reconciled_facts_required"
        ]
        is True
    )
    assert (
        metadata[
            "v8_13_reconciled_facts_section_present"
        ]
        is True
    )
    assert (
        metadata[
            "v8_13_expected_canon_aliases"
        ]
        == ["F1", "F2", "F3", "F4"]
    )
    assert (
        metadata[
            "v8_13_accounted_canon_aliases"
        ]
        == ["F1", "F2", "F3", "F4"]
    )
    assert (
        metadata[
            "v8_13_unaccounted_canon_aliases"
        ]
        == []
    )
    assert (
        metadata[
            "v8_13_unknown_canon_aliases"
        ]
        == []
    )
    assert len(records) == 3

    carry_record = records[0]
    assert carry_record["resolution_form"] == "CARRY"
    assert carry_record["winning_alias"] == "F1"
    assert carry_record["source_aliases"] == ["F1"]
    assert carry_record["superseded_aliases"] == ["F1"]

    resolve_record = records[1]
    assert resolve_record["resolution_form"] == "RESOLVE"
    assert resolve_record["winning_alias"] == "F2"
    assert resolve_record["source_aliases"] == ["F2"]
    assert resolve_record["superseded_aliases"] == [
        "F2",
        "F3",
    ]

    fact_record = records[2]
    assert fact_record["resolution_form"] == "FACT"
    assert fact_record["winning_alias"] == ""
    assert fact_record["source_aliases"] == ["F4"]
    assert fact_record["superseded_aliases"] == ["F4"]
    assert fact_record["fact_text"] == (
        "The headmistress alone may authorize entry "
        "to the network room."
    )


def test_strict_failures(
    prompt_text: str,
) -> None:
    _assert_malformed_with(
        raw_text=(
            "SYNTHESIS: The child reasoning was integrated."
        ),
        prompt_text=prompt_text,
        blocker_fragment=(
            "v8_13_missing_reconciled_facts_section"
        ),
    )

    _assert_malformed_with(
        raw_text="\n".join(
            [
                "SYNTHESIS: The child reasoning was integrated.",
                "RECONCILED_FACTS:",
                "CARRY: F1",
                "CARRY: F2",
                "CARRY: F3",
            ]
        ),
        prompt_text=prompt_text,
        blocker_fragment=(
            "v8_13_unaccounted_candidate_aliases:F4"
        ),
    )

    _assert_malformed_with(
        raw_text="\n".join(
            [
                "SYNTHESIS: The child reasoning was integrated.",
                "RECONCILED_FACTS:",
                "CARRY: F1",
                "RESOLVE: F2",
                "SUPERSEDES: F2, F3",
                "CARRY: F4",
                "CARRY: F1",
            ]
        ),
        prompt_text=prompt_text,
        blocker_fragment=(
            "v8_13_alias_accounted_for_more_than_once:F1"
        ),
    )

    _assert_malformed_with(
        raw_text="\n".join(
            [
                "SYNTHESIS: The child reasoning was integrated.",
                "RECONCILED_FACTS:",
                "CARRY: F1",
                "RESOLVE: F2",
                "SUPERSEDES: F2, F3",
                "CARRY: F4",
                "CARRY: F9",
            ]
        ),
        prompt_text=prompt_text,
        blocker_fragment=(
            "v8_13_reconciliation_unknown_alias:F9"
        ),
    )

    _assert_malformed_with(
        raw_text="\n".join(
            [
                "SYNTHESIS: The child reasoning was integrated.",
                "RECONCILED_FACTS:",
                "CARRY: F1",
                "FACT: Reconciled infrastructure fact.",
                "SOURCE_IDS: F2, F3",
                "SUPERSEDES: F2",
                "CARRY: F4",
            ]
        ),
        prompt_text=prompt_text,
        blocker_fragment=(
            "v8_13_fact_sources_not_subset_of_supersedes"
        ),
    )

    _assert_malformed_with(
        raw_text="\n".join(
            [
                "SYNTHESIS: The child reasoning was integrated.",
                "RECONCILED_FACTS:",
                "CARRY: F1",
                "RESOLVE: F2",
                "SUPERSEDES: F3, F4",
            ]
        ),
        prompt_text=prompt_text,
        blocker_fragment=(
            "v8_13_resolve_winner_not_superseded"
        ),
    )


def test_no_candidate_compatibility() -> None:
    prompt_result = _build_prompt(None)

    assert prompt_result.built
    assert not validate_crankshaft_prompt_build_result(
        prompt_result
    )
    assert (
        "=== CANDIDATE FACTS FROM CHILDREN ==="
        not in prompt_result.prompt_text
    )
    assert "RECONCILED_FACTS:" not in prompt_result.prompt_text

    plain_result = _parse(
        raw_text=(
            "SYNTHESIS: Ordinary synthesis remains valid "
            "without candidate canon facts."
        ),
        prompt_text=prompt_result.prompt_text,
    )

    assert (
        plain_result.parse_status
        == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
    )
    assert plain_result.safe_for_backbone_candidate
    assert not validate_parsed_agent_output(
        plain_result
    )
    assert (
        plain_result.metadata[
            "v8_13_reconciled_facts_required"
        ]
        is False
    )

    unexpected_result = _parse(
        raw_text="\n".join(
            [
                (
                    "SYNTHESIS: Ordinary synthesis should not "
                    "invent a canon channel."
                ),
                "RECONCILED_FACTS:",
                "CARRY: F1",
            ]
        ),
        prompt_text=prompt_result.prompt_text,
    )

    assert (
        unexpected_result.parse_status
        == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED
    )
    assert (
        "v8_13_unexpected_reconciled_facts_section"
        in unexpected_result.blocking_flags
    )


def test_invalid_packet_boundaries() -> None:
    invalid_packet = _canon_packet()
    invalid_packet["sibling_fact_channel_used"] = True

    prompt_result = _build_prompt(
        invalid_packet
    )

    assert not prompt_result.built
    assert (
        "v8_13_sibling_fact_channel_forbidden"
        in prompt_result.blocking_flags
    )

    invalid_packet = _canon_packet()
    invalid_packet["uses_embeddings"] = True

    prompt_result = _build_prompt(
        invalid_packet
    )

    assert not prompt_result.built
    assert (
        "v8_13_canon_embeddings_forbidden"
        in prompt_result.blocking_flags
    )

    invalid_packet = _canon_packet()
    invalid_packet["alias_to_commitment_id"]["F4"] = (
        "wrong_private_id"
    )

    prompt_result = _build_prompt(
        invalid_packet
    )

    assert not prompt_result.built
    assert (
        "v8_13_alias_commitment_map_mismatch"
        in prompt_result.blocking_flags
    )


def run_smoke() -> None:
    prompt_text = test_prompt_alias_boundary()
    test_valid_reconciliation(prompt_text)
    test_strict_failures(prompt_text)
    test_no_candidate_compatibility()
    test_invalid_packet_boundaries()

    print(
        "PASS: V8.13.3 synthesis prompt/parser smoke"
    )


if __name__ == "__main__":
    run_smoke()