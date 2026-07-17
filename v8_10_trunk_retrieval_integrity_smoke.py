from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Iterator

import crankshaft_canopy_writing_leaf as canopy_module

from crankshaft_canopy_tree import (
    CanopyNode,
    CanopyTree,
)
from crankshaft_canopy_writing_leaf import (
    build_canopy_writing_prompt,
    find_next_writable_canopy_position,
    write_canopy_prose_commitment,
)
from crankshaft_core_facts import (
    CORE_FACTS_SENTINEL_KEY,
    CORE_FACTS_TYPE_TAG,
)
from crankshaft_trunk_store import (
    Commitment,
    TrunkStore,
)


ROOT_NODE_KEY = "v8_10_reasoning_root"
REASONING_ANCHOR_ID = "v8_10_reasoning_anchor"
REASONING_ANCHOR_TEXT = (
    "The artifact follows a cable installer completing the "
    "first Wi-Fi installation at an unfamiliar magical school."
)


@contextmanager
def _prompt_contract_probe(
) -> Iterator[dict[str, Any]]:
    """
    Supply V8.13 production prerequisites while this smoke
    remains focused on V8.10 reasoning retrieval behavior.
    """
    original_get_reasoning_anchor = (
        canopy_module.get_reasoning_anchor
    )
    original_get_active_canon_facts = (
        canopy_module.get_active_canon_facts
    )

    observed: dict[str, Any] = {
        "anchor_calls": 0,
        "canon_calls": 0,
        "root_node_keys": [],
    }

    def fake_get_reasoning_anchor(
        trunk_store: Any,
    ) -> Commitment:
        observed["anchor_calls"] += 1
        observed["anchor_store"] = trunk_store

        return Commitment(
            commitment_id=REASONING_ANCHOR_ID,
            text=REASONING_ANCHOR_TEXT,
            node_key=(
                "__crankshaft_reasoning_anchor__"
            ),
            depth=0,
            cycle=0,
            type_tag="reasoning_anchor",
            global_sequence_index=None,
            superseded_by=None,
            embedding=None,
        )

    def fake_get_active_canon_facts(
        trunk_store: Any,
        root_node_key: str,
    ) -> list[Commitment]:
        observed["canon_calls"] += 1
        observed["canon_store"] = trunk_store
        observed["root_node_keys"].append(
            str(root_node_key)
        )

        # Empty established canon is valid. This smoke is
        # specifically proving vector-retrieved reasoning.
        return []

    canopy_module.get_reasoning_anchor = (
        fake_get_reasoning_anchor
    )
    canopy_module.get_active_canon_facts = (
        fake_get_active_canon_facts
    )

    try:
        yield observed
    finally:
        canopy_module.get_reasoning_anchor = (
            original_get_reasoning_anchor
        )
        canopy_module.get_active_canon_facts = (
            original_get_active_canon_facts
        )


def _unit_vector(index: int) -> list[float]:
    vector = [0.0] * 768
    vector[int(index)] = 1.0
    return vector

def _canopy_node() -> CanopyNode:
    return CanopyNode(
        node_id="canopy_node_a2_target",
        label="The installation begins",
        unit_type="scene",
        sequence_index=1,
    )

def _position_test_canopy() -> CanopyTree:
    tree = CanopyTree(
        tree_id="v8_10_position_test_canopy"
    )

    for position in range(4):
        tree.add_node(
            node_id=f"v8_10_section_{position}",
            label=f"Section {position}",
            unit_type="section",
            sequence_index=position + 1,
        )

    return tree

def _write_core_facts(store: TrunkStore) -> None:
    store.write_commitment(
        Commitment(
            commitment_id="v8_10_core_facts",
            text=(
                "- The story concerns the first Wi-Fi installation.\n"
                "- The installer enters an unfamiliar magical school."
            ),
            node_key=CORE_FACTS_SENTINEL_KEY,
            depth=0,
            cycle=0,
            type_tag=CORE_FACTS_TYPE_TAG,
            embedding=None,
        )
    )


def _write_reasoning(
    store: TrunkStore,
    *,
    commitment_id: str,
    cycle: int,
) -> None:
    store.write_commitment(
        Commitment(
            commitment_id=commitment_id,
            text=f"Established reasoning from {commitment_id}.",
            node_key=f"{commitment_id}_node",
            depth=2,
            cycle=cycle,
            type_tag="reasoning",
            embedding=_unit_vector(0),
        )
    )


def _write_prose(
    store: TrunkStore,
    *,
    commitment_id: str,
    cycle: int,
    global_sequence_index: int,
) -> None:
    store.write_commitment(
        Commitment(
            commitment_id=commitment_id,
            text=f"Existing prose from {commitment_id}.",
            node_key=f"{commitment_id}_node",
            depth=2,
            cycle=cycle,
            type_tag="canopy_prose",
            global_sequence_index=global_sequence_index,
            embedding=_unit_vector(0),
        )
    )

def test_vector_search_type_filter() -> None:
    store = TrunkStore(":memory:")

    reasoning_commitment = Commitment(
        commitment_id="v8_10_reasoning_commitment",
        text="Reasoning about story structure.",
        node_key="reasoning_node",
        depth=2,
        cycle=1,
        type_tag="reasoning",
        embedding=_unit_vector(0),
    )
    prose_commitment = Commitment(
        commitment_id="v8_10_canopy_prose_commitment",
        text="Finished canopy prose.",
        node_key="canopy_node",
        depth=2,
        cycle=2,
        type_tag="canopy_prose",
        global_sequence_index=0,
        embedding=_unit_vector(0),
    )

    store.write_commitment(reasoning_commitment)
    store.write_commitment(prose_commitment)

    filtered_results = store.search_by_vector(
        _unit_vector(0),
        top_k=10,
        type_tag="reasoning",
    )

    assert len(filtered_results) == 1
    assert (
        filtered_results[0][0].commitment_id
        == reasoning_commitment.commitment_id
    )
    assert (
        filtered_results[0][0].type_tag
        == "reasoning"
    )

    unfiltered_results = store.search_by_vector(
        _unit_vector(0),
        top_k=10,
    )

    assert len(unfiltered_results) == 2
    assert {
        commitment.commitment_id
        for commitment, _score in unfiltered_results
    } == {
        reasoning_commitment.commitment_id,
        prose_commitment.commitment_id,
    }

    blank_filter_results = store.search_by_vector(
        _unit_vector(0),
        top_k=10,
        type_tag="   ",
    )

    assert {
        commitment.commitment_id
        for commitment, _score in blank_filter_results
    } == {
        reasoning_commitment.commitment_id,
        prose_commitment.commitment_id,
    }

    store.close()

def test_writing_prompt_reports_partial_reasoning_yield() -> None:
    store = TrunkStore(":memory:")

    try:
        _write_core_facts(store)
        _write_reasoning(
            store,
            commitment_id=(
                "v8_10_reasoning_only"
            ),
            cycle=10,
        )

        with _prompt_contract_probe() as observed:
            result = build_canopy_writing_prompt(
                canopy_node=_canopy_node(),
                global_sequence_index=0,
                total_units=1,
                trunk_store=store,
                embed_callable=(
                    lambda _text: _unit_vector(0)
                ),
                top_k=3,
                search_top_k=6,
                root_node_key=ROOT_NODE_KEY,
            )

        assert not result.blocking_flags
        assert observed["anchor_calls"] == 1
        assert observed["canon_calls"] == 1
        assert observed["anchor_store"] is store
        assert observed["canon_store"] is store
        assert observed["root_node_keys"] == [
            ROOT_NODE_KEY
        ]

        assert (
            len(result.relevant_commitments)
            == 1
        )
        assert (
            "v8_10_reasoning_yield_below_top_k:1/3"
            in result.warning_flags
        )
        assert (
            result.prompt_record[
                "relevant_reasoning_requested"
            ]
            == 3
        )
        assert (
            result.prompt_record[
                "relevant_reasoning_yield"
            ]
            == 1
        )
        assert (
            REASONING_ANCHOR_TEXT
            in result.prompt_text
        )
        assert (
            result.prompt_record[
                "v8_13_root_node_key"
            ]
            == ROOT_NODE_KEY
        )
    finally:
        store.close()


def test_writing_prompt_reasoning_filter_prevents_prose_crowdout() -> None:
    store = TrunkStore(":memory:")

    try:
        _write_core_facts(store)

        for index in range(8):
            _write_prose(
                store,
                commitment_id=(
                    f"v8_10_prose_{index}"
                ),
                cycle=index + 1,
                global_sequence_index=index,
            )

        for index in range(3):
            _write_reasoning(
                store,
                commitment_id=(
                    f"v8_10_reasoning_{index}"
                ),
                cycle=20 + index,
            )

        with _prompt_contract_probe() as observed:
            result = build_canopy_writing_prompt(
                canopy_node=_canopy_node(),
                global_sequence_index=0,
                total_units=1,
                trunk_store=store,
                embed_callable=(
                    lambda _text: _unit_vector(0)
                ),
                top_k=3,
                search_top_k=6,
                root_node_key=ROOT_NODE_KEY,
            )

        assert not result.blocking_flags
        assert observed["anchor_calls"] == 1
        assert observed["canon_calls"] == 1
        assert observed["root_node_keys"] == [
            ROOT_NODE_KEY
        ]

        assert (
            len(result.relevant_commitments)
            == 3
        )
        assert all(
            record["type_tag"] == "reasoning"
            for record
            in result.relevant_commitments
        )
        assert (
            "v8_10_reasoning_yield_below_top_k:3/3"
            not in result.warning_flags
        )
        assert not any(
            flag.startswith(
                "v8_10_reasoning_yield_below_top_k:"
            )
            for flag in result.warning_flags
        )
        assert (
            result.prompt_record[
                "relevant_reasoning_requested"
            ]
            == 3
        )
        assert (
            result.prompt_record[
                "relevant_reasoning_yield"
            ]
            == 3
        )

        # Eight highly similar prose records must not occupy
        # any slot in the reasoning-only retrieval channel.
        assert all(
            record["commitment_id"].startswith(
                "v8_10_reasoning_"
            )
            for record
            in result.relevant_commitments
        )
    finally:
        store.close()

def test_lean_active_position_scan_skips_embedding_decode() -> None:
    store = TrunkStore(":memory:")
    tree = _position_test_canopy()

    _write_prose(
        store,
        commitment_id="v8_10_position_0",
        cycle=1,
        global_sequence_index=0,
    )
    _write_prose(
        store,
        commitment_id="v8_10_position_2",
        cycle=2,
        global_sequence_index=2,
    )

    assert store.read_active_sequence_indexes(
        "canopy_prose"
    ) == [0, 2]

    store._connection.execute(
        """
        UPDATE commitments
        SET embedding = ?
        WHERE commitment_id = ?
        """,
        (
            b"\x00",
            "v8_10_position_0",
        ),
    )
    store._connection.commit()

    next_position = (
        find_next_writable_canopy_position(
            canopy_tree=tree,
            trunk_store=store,
        )
    )

    assert next_position.found is True
    assert next_position.complete is False
    assert next_position.global_sequence_index == 1
    assert next_position.written_positions == [0, 2]
    assert not next_position.warning_flags

    _write_prose(
        store,
        commitment_id="v8_10_position_1",
        cycle=3,
        global_sequence_index=1,
    )

    following_position = (
        find_next_writable_canopy_position(
            canopy_tree=tree,
            trunk_store=store,
        )
    )

    assert following_position.found is True
    assert (
        following_position.global_sequence_index
        == 3
    )
    assert following_position.written_positions == [
        0,
        1,
        2,
    ]

    try:
        store.read_all()
    except ValueError as exc:
        assert (
            "wrong byte length"
            in str(exc)
        )
    else:
        raise AssertionError(
            "Corrupted embedding unexpectedly decoded."
        )

    store.close()


def test_missing_lean_index_method_falls_back_loudly() -> None:
    store = TrunkStore(":memory:")
    tree = _position_test_canopy()

    _write_prose(
        store,
        commitment_id="v8_10_fallback_position_0",
        cycle=1,
        global_sequence_index=0,
    )

    class LegacyStoreView:
        def __init__(
            self,
            wrapped_store: TrunkStore,
        ) -> None:
            self._wrapped_store = wrapped_store

        def read_all(self) -> list[Commitment]:
            return self._wrapped_store.read_all()

    result = find_next_writable_canopy_position(
        canopy_tree=tree,
        trunk_store=LegacyStoreView(store),
    )

    assert result.found is True
    assert result.global_sequence_index == 1
    assert result.written_positions == [0]
    assert (
        "v8_10_lean_index_query_unavailable"
        in result.warning_flags
    )

    store.close()

def test_immediate_prior_type_tag_is_parameterized() -> None:
    store = TrunkStore(":memory:")

    store.write_commitment(
        Commitment(
            commitment_id="v8_10_blueprint_position_0",
            text="Blueprint carryforward at position zero.",
            node_key="v8_10_blueprint_node_0",
            depth=1,
            cycle=1,
            type_tag="blueprint_prose",
            global_sequence_index=0,
            embedding=None,
        )
    )

    default_result = (
        store.get_immediate_prior_commitment(1)
    )

    assert default_result is None

    blueprint_result = (
        store.get_immediate_prior_commitment(
            1,
            type_tag="blueprint_prose",
        )
    )

    assert blueprint_result is not None
    assert (
        blueprint_result.commitment_id
        == "v8_10_blueprint_position_0"
    )
    assert (
        blueprint_result.type_tag
        == "blueprint_prose"
    )
    assert (
        blueprint_result.global_sequence_index
        == 0
    )

    store.write_commitment(
        Commitment(
            commitment_id="v8_10_canopy_position_0",
            text="Canopy prose at position zero.",
            node_key="v8_10_canopy_node_0",
            depth=1,
            cycle=2,
            type_tag="canopy_prose",
            global_sequence_index=0,
            embedding=None,
        )
    )

    preserved_default_result = (
        store.get_immediate_prior_commitment(1)
    )

    assert preserved_default_result is not None
    assert (
        preserved_default_result.commitment_id
        == "v8_10_canopy_position_0"
    )
    assert (
        preserved_default_result.type_tag
        == "canopy_prose"
    )

    store.close()

def test_duplicate_active_canopy_prose_blocks_before_mutation() -> None:
    store = TrunkStore(":memory:")
    tree = _position_test_canopy()
    canopy_node = tree.get_node(
        "v8_10_section_0"
    )

    assert canopy_node is not None

    first_result = write_canopy_prose_commitment(
        trunk_store=store,
        canopy_tree=tree,
        canopy_node=canopy_node,
        global_sequence_index=0,
        prose_text="The first valid section.",
        cycle=1,
        embed_callable=lambda _text: _unit_vector(0),
        commitment_id_factory=lambda: (
            "v8_10_first_active_prose"
        ),
    )

    assert first_result.succeeded is True
    assert store.count() == 1
    assert store.read_active_sequence_indexes(
        "canopy_prose"
    ) == [0]

    duplicate_embedding_calls = 0

    def duplicate_embed(
        _text: str,
    ) -> list[float]:
        nonlocal duplicate_embedding_calls
        duplicate_embedding_calls += 1
        return _unit_vector(0)

    duplicate_result = (
        write_canopy_prose_commitment(
            trunk_store=store,
            canopy_tree=tree,
            canopy_node=canopy_node,
            global_sequence_index=0,
            prose_text=(
                "This duplicate must never be embedded "
                "or written."
            ),
            cycle=2,
            embed_callable=duplicate_embed,
            commitment_id_factory=lambda: (
                "v8_10_duplicate_active_prose"
            ),
        )
    )

    assert duplicate_result.succeeded is False
    assert (
        "v8_10_duplicate_active_canopy_prose_at_index:0"
        in duplicate_result.blocking_flags
    )
    assert duplicate_embedding_calls == 0
    assert store.count() == 1
    assert store.read_active_sequence_indexes(
        "canopy_prose"
    ) == [0]

    stored_records = store.read_all()

    assert len(stored_records) == 1
    assert (
        stored_records[0].commitment_id
        == "v8_10_first_active_prose"
    )
    assert (
        stored_records[0].text
        == "The first valid section."
    )

    store.close()

def run_all() -> None:
    test_vector_search_type_filter()
    test_writing_prompt_reports_partial_reasoning_yield()
    test_writing_prompt_reasoning_filter_prevents_prose_crowdout()
    test_lean_active_position_scan_skips_embedding_decode()
    test_missing_lean_index_method_falls_back_loudly()
    test_immediate_prior_type_tag_is_parameterized()
    test_duplicate_active_canopy_prose_blocks_before_mutation()

    print(
        "PASS: "
        "v8_10_trunk_retrieval_integrity_smoke "
        "A1/A2/A3/A4/A5 complete"
    )
    
if __name__ == "__main__":
    run_all()