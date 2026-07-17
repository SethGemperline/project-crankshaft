from __future__ import annotations

from typing import Any

import crankshaft_canopy_writing_leaf as canopy_module

from crankshaft_canopy_tree import CanopyNode
from crankshaft_canopy_writing_leaf import (
    build_canopy_writing_prompt,
)
from crankshaft_trunk_store import Commitment


ROOT_NODE_KEY = "v8_13_reasoning_root"
CANOPY_NODE_KEY = "v8_13_canopy_section"

ANCHOR_COMMITMENT_ID = "v8_13_anchor_private_id"
ROOT_FACT_ONE_ID = "v8_13_root_fact_private_1"
ROOT_FACT_TWO_ID = "v8_13_root_fact_private_2"

ANCHOR_TEXT = """OPERATIONAL SEQUENCE:
1. Jack arrives at the castle.
2. Jack surveys the existing infrastructure.
3. Jack installs and tests the network.

IDENTITY DECISIONS:
- The cable technician is named Jack Mercer."""

ROOT_FACT_ONE_TEXT = (
    "Jack Mercer arrives at the castle in a blue "
    "service van."
)
ROOT_FACT_TWO_TEXT = (
    "The castle has no existing modern wireless network."
)

LEGACY_CORE_FACTS_TEXT = (
    "THIS LEGACY CORE FACTS TEXT MUST NOT ENTER "
    "THE PRODUCTION PROMPT."
)


def _basis_vector(index: int) -> list[float]:
    vector = [0.0 for _ in range(768)]
    vector[index % 768] = 1.0
    return vector


def _fake_embed_text(text: str) -> list[float]:
    index = sum(
        ord(character)
        for character in str(text or "")
    )

    return _basis_vector(index)


def _commitment(
    *,
    commitment_id: str,
    text: str,
    node_key: str,
    type_tag: str,
    depth: int = 0,
    cycle: int = 1,
    embedding: list[float] | None = None,
) -> Commitment:
    return Commitment(
        commitment_id=commitment_id,
        text=text,
        node_key=node_key,
        depth=depth,
        cycle=cycle,
        type_tag=type_tag,
        global_sequence_index=None,
        superseded_by=None,
        embedding=embedding,
    )


def _reasoning_anchor() -> Commitment:
    return _commitment(
        commitment_id=ANCHOR_COMMITMENT_ID,
        text=ANCHOR_TEXT,
        node_key="__crankshaft_reasoning_anchor__",
        type_tag="reasoning_anchor",
        depth=0,
        cycle=1,
        embedding=None,
    )


def _root_canon_facts() -> list[Commitment]:
    return [
        _commitment(
            commitment_id=ROOT_FACT_ONE_ID,
            text=ROOT_FACT_ONE_TEXT,
            node_key=ROOT_NODE_KEY,
            type_tag="canon_fact",
            depth=0,
            cycle=4,
            embedding=None,
        ),
        _commitment(
            commitment_id=ROOT_FACT_TWO_ID,
            text=ROOT_FACT_TWO_TEXT,
            node_key=ROOT_NODE_KEY,
            type_tag="canon_fact",
            depth=0,
            cycle=5,
            embedding=None,
        ),
    ]


def _canopy_node() -> CanopyNode:
    return CanopyNode(
        node_id=CANOPY_NODE_KEY,
        label="Arrival and Survey",
        unit_type="scene",
        sequence_index=1,
        parent_id="v8_13_canopy_parent",
        child_ids=[],
    )


class PromptProbeStore:
    def __init__(self) -> None:
        self.immediate_prior_requests: list[int] = []
        self.search_requests: list[dict[str, Any]] = []

        self.legacy_core_facts = _commitment(
            commitment_id="legacy_core_facts_private_id",
            text=LEGACY_CORE_FACTS_TEXT,
            node_key="__crankshaft_core_facts__",
            type_tag="core_facts",
            depth=0,
            cycle=2,
            embedding=None,
        )

        self.relevant_reasoning = _commitment(
            commitment_id="reasoning_private_id",
            text=(
                "The installation must follow a causal "
                "arrival, survey, installation, and test "
                "sequence."
            ),
            node_key="reasoning_context_node",
            type_tag="reasoning",
            depth=1,
            cycle=3,
            embedding=_basis_vector(3),
        )

    def get_immediate_prior_commitment(
        self,
        global_sequence_index: int,
    ) -> Commitment | None:
        self.immediate_prior_requests.append(
            int(global_sequence_index)
        )
        return None

    def search_by_vector(
        self,
        query_vector: list[float],
        *,
        top_k: int = 5,
        type_tag: str | None = None,
        include_superseded: bool = False,
    ) -> list[tuple[Commitment, float]]:
        self.search_requests.append(
            {
                "vector_length": len(query_vector),
                "top_k": int(top_k),
                "type_tag": type_tag,
                "include_superseded": bool(
                    include_superseded
                ),
            }
        )

        return [
            (
                self.relevant_reasoning,
                0.91,
            )
        ]

    def read_by_node_key(
        self,
        node_key: str,
    ) -> list[Commitment]:
        raise AssertionError(
            "The prompt builder must not perform an "
            "unscoped direct keyed read. Reasoning Anchor "
            "and canon retrieval belong to their dedicated "
            "exact-key helpers."
        )


def _run_prompt_case(
    *,
    root_node_key: str,
    anchor: Commitment | None,
    canon_facts: list[Commitment],
) -> tuple[
    Any,
    PromptProbeStore,
    dict[str, Any],
]:
    store = PromptProbeStore()
    observed: dict[str, Any] = {
        "anchor_calls": 0,
        "canon_calls": 0,
        "anchor_store": None,
        "canon_store": None,
        "canon_root_node_keys": [],
    }

    original_get_reasoning_anchor = (
        canopy_module.get_reasoning_anchor
    )
    original_get_active_canon_facts = (
        canopy_module.get_active_canon_facts
    )

    def fake_get_reasoning_anchor(
        trunk_store: Any,
    ) -> Commitment | None:
        observed["anchor_calls"] += 1
        observed["anchor_store"] = trunk_store
        return anchor

    def fake_get_active_canon_facts(
        trunk_store: Any,
        requested_root_node_key: str,
    ) -> list[Commitment]:
        observed["canon_calls"] += 1
        observed["canon_store"] = trunk_store
        observed["canon_root_node_keys"].append(
            requested_root_node_key
        )
        return list(canon_facts)

    canopy_module.get_reasoning_anchor = (
        fake_get_reasoning_anchor
    )
    canopy_module.get_active_canon_facts = (
        fake_get_active_canon_facts
    )

    try:
        result = build_canopy_writing_prompt(
            canopy_node=_canopy_node(),
            global_sequence_index=0,
            total_units=1,
            trunk_store=store,
            embed_callable=_fake_embed_text,
            root_node_key=root_node_key,
            top_k=1,
            search_top_k=1,
        )
    finally:
        canopy_module.get_reasoning_anchor = (
            original_get_reasoning_anchor
        )
        canopy_module.get_active_canon_facts = (
            original_get_active_canon_facts
        )

    return result, store, observed


def test_anchor_and_root_canon_enter_prompt() -> None:
    anchor = _reasoning_anchor()
    canon_facts = _root_canon_facts()

    result, store, observed = _run_prompt_case(
        root_node_key=ROOT_NODE_KEY,
        anchor=anchor,
        canon_facts=canon_facts,
    )

    assert not result.blocking_flags

    assert observed["anchor_calls"] == 1
    assert observed["canon_calls"] == 1
    assert observed["anchor_store"] is store
    assert observed["canon_store"] is store
    assert observed["canon_root_node_keys"] == [
        ROOT_NODE_KEY
    ]

    assert store.immediate_prior_requests == [0]
    assert len(store.search_requests) == 1
    assert (
        store.search_requests[0]["type_tag"]
        == "reasoning"
    )

    prompt_text = result.prompt_text

    assert (
        "=== REASONING ANCHOR "
        "(fixed for this entire run) ==="
        in prompt_text
    )
    assert ANCHOR_TEXT in prompt_text

    assert (
        "=== ESTABLISHED CANON "
        "(reconciled throughout reasoning) ==="
        in prompt_text
    )
    assert ROOT_FACT_ONE_TEXT in prompt_text
    assert ROOT_FACT_TWO_TEXT in prompt_text

    assert "=== CORE FACTS" not in prompt_text
    assert LEGACY_CORE_FACTS_TEXT not in prompt_text

    # Real storage identifiers remain audit-only.
    assert ANCHOR_COMMITMENT_ID not in prompt_text
    assert ROOT_FACT_ONE_ID not in prompt_text
    assert ROOT_FACT_TWO_ID not in prompt_text

    record = dict(result.prompt_record or {})

    assert (
        record["v8_8_reasoning_anchor_present"]
        is True
    )
    assert (
        record[
            "v8_8_reasoning_anchor_retrieval_mode"
        ]
        == "fixed_node_key_exact_match"
    )

    assert (
        record["v8_13_root_node_key"]
        == ROOT_NODE_KEY
    )
    assert (
        record["v8_13_canon_retrieval_mode"]
        == "root_node_key_exact_match"
    )
    assert (
        record["v8_13_canon_fact_count"]
        == 2
    )
    assert (
        record[
            "v8_13_canon_fact_commitment_ids"
        ]
        == [
            ROOT_FACT_ONE_ID,
            ROOT_FACT_TWO_ID,
        ]
    )
    assert (
        record["v8_13_canon_reads_broad_trunk"]
        is False
    )
    assert (
        record[
            "v8_13_canon_uses_similarity_search"
        ]
        is False
    )
    assert (
        record["v8_13_canon_uses_embeddings"]
        is False
    )
    assert (
        record["v8_13_canon_active_only"]
        is True
    )
    assert (
        record[
            "v8_13_real_commitment_ids_model_visible"
        ]
        is False
    )

    assert (
        record["v8_13_core_facts_demoted"]
        is True
    )
    assert (
        record["v8_13_core_facts_authoritative"]
        is False
    )
    assert (
        record["v8_6_core_facts_injected"]
        is False
    )
    assert (
        record["uses_core_facts_exact_lookup"]
        is False
    )
    assert record["core_facts_present"] is False

    assert (
        result.reasoning_anchor_commitment
        is anchor
    )
    assert [
        item.commitment_id
        for item in result.canon_fact_commitments
    ] == [
        ROOT_FACT_ONE_ID,
        ROOT_FACT_TWO_ID,
    ]
    assert result.core_facts_commitment is None


def test_empty_root_canon_is_valid() -> None:
    result, _, observed = _run_prompt_case(
        root_node_key=ROOT_NODE_KEY,
        anchor=_reasoning_anchor(),
        canon_facts=[],
    )

    assert not result.blocking_flags
    assert observed["canon_calls"] == 1

    assert (
        "[no established canon facts]"
        in result.prompt_text
    )
    assert (
        result.prompt_record[
            "v8_13_canon_fact_count"
        ]
        == 0
    )
    assert (
        result.prompt_record[
            "v8_13_established_canon_injected"
        ]
        is True
    )
    assert (
        result.prompt_record[
            "v8_13_core_facts_authoritative"
        ]
        is False
    )


def test_missing_root_key_blocks_loudly() -> None:
    result, _, observed = _run_prompt_case(
        root_node_key="",
        anchor=_reasoning_anchor(),
        canon_facts=_root_canon_facts(),
    )

    assert (
        "v8_13_missing_root_node_key"
        in result.blocking_flags
    )

    assert observed["anchor_calls"] == 1
    assert observed["canon_calls"] == 0
    assert observed["canon_root_node_keys"] == []


def test_missing_reasoning_anchor_blocks_loudly() -> None:
    result, _, observed = _run_prompt_case(
        root_node_key=ROOT_NODE_KEY,
        anchor=None,
        canon_facts=_root_canon_facts(),
    )

    assert (
        "v8_8_active_reasoning_anchor_missing"
        in result.blocking_flags
    )

    assert observed["anchor_calls"] == 1
    assert observed["canon_calls"] == 1

    assert (
        "[missing reasoning anchor]"
        in result.prompt_text
    )
    assert (
        result.prompt_record[
            "v8_8_reasoning_anchor_present"
        ]
        is False
    )


def run_smoke() -> None:
    test_anchor_and_root_canon_enter_prompt()
    test_empty_root_canon_is_valid()
    test_missing_root_key_blocks_loudly()
    test_missing_reasoning_anchor_blocks_loudly()

    print(
        "PASS: V8.13.3 root canon production "
        "prompt smoke"
    )


if __name__ == "__main__":
    run_smoke()