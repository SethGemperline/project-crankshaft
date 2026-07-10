from __future__ import annotations

import inspect
from pathlib import Path
from tempfile import TemporaryDirectory

from crankshaft_canopy_tree import (
    CanopyTree,
    flatten_canopy_sequence,
)
from crankshaft_trunk_store import Commitment, TrunkStore


def _basis_vector(index: int) -> list[float]:
    vector = [0.0 for _ in range(768)]
    vector[index] = 1.0
    return vector


def _build_two_act_canopy() -> CanopyTree:
    tree = CanopyTree(tree_id="v8_2_two_act_canopy")

    act_one = tree.add_node(
        node_id="act_1",
        label="Act I",
        unit_type="act",
        sequence_index=1,
    )
    act_two = tree.add_node(
        node_id="act_2",
        label="Act II",
        unit_type="act",
        sequence_index=2,
    )

    for index in range(1, 4):
        tree.add_node(
            node_id=f"act_1_chapter_{index}",
            label=f"Act I Chapter {index}",
            unit_type="chapter",
            parent_id=act_one.node_id,
            sequence_index=index,
        )

    for index in range(1, 4):
        tree.add_node(
            node_id=f"act_2_chapter_{index}",
            label=f"Act II Chapter {index}",
            unit_type="chapter",
            parent_id=act_two.node_id,
            sequence_index=index,
        )

    return tree


def _write_canopy_commitments(
    store: TrunkStore,
    flattened_nodes: list,
) -> None:
    for global_index, node in enumerate(flattened_nodes):
        embedding = None

        if global_index == 1:
            embedding = _basis_vector(11)

        if global_index == 4:
            embedding = _basis_vector(11)

        store.write_commitment(
            Commitment(
                commitment_id=f"canopy_commitment_{global_index}",
                text=f"Canopy prose placeholder for {node.label}.",
                node_key=node.node_id,
                depth=0,
                cycle=global_index,
                type_tag="canopy_prose",
                global_sequence_index=global_index,
                superseded_by=None,
                embedding=embedding,
            )
        )


def test_canopy_commitment_addressing_round_trips() -> None:
    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(Path(temp_dir) / "v8_2_addressing.db")

        canopy_commitment = Commitment(
            commitment_id="canopy_positioned_commitment",
            text="Synthetic canopy prose placeholder.",
            node_key="chapter_1",
            depth=0,
            cycle=1,
            type_tag="canopy_prose",
            global_sequence_index=0,
        )
        reasoning_commitment = Commitment(
            commitment_id="reasoning_commitment",
            text="Existing reasoning commitment remains unpositioned.",
            node_key="root_reasoning_node",
            depth=2,
            cycle=2,
            type_tag="reasoning",
        )

        store.write_commitment(canopy_commitment)
        store.write_commitment(reasoning_commitment)

        canopy_records = store.read_by_node_key("chapter_1")
        reasoning_records = store.read_by_node_key("root_reasoning_node")

        assert canopy_records == [canopy_commitment]
        assert canopy_records[0].type_tag == "canopy_prose"
        assert canopy_records[0].global_sequence_index == 0

        assert reasoning_records == [reasoning_commitment]
        assert reasoning_records[0].type_tag == "reasoning"
        assert reasoning_records[0].global_sequence_index is None

        store.close()


def test_flatten_canopy_sequence_returns_leaf_nodes_in_document_order() -> None:
    tree = _build_two_act_canopy()

    flattened = flatten_canopy_sequence(tree)

    assert len(flattened) == 6
    assert [node.node_id for node in flattened] == [
        "act_1_chapter_1",
        "act_1_chapter_2",
        "act_1_chapter_3",
        "act_2_chapter_1",
        "act_2_chapter_2",
        "act_2_chapter_3",
    ]
    assert all(node.unit_type == "chapter" for node in flattened)
    assert "act_1" not in {node.node_id for node in flattened}
    assert "act_2" not in {node.node_id for node in flattened}

    assert flattened[2].node_id == "act_1_chapter_3"
    assert flattened[3].node_id == "act_2_chapter_1"


def test_immediate_prior_lookup_uses_exact_position_across_boundary() -> None:
    tree = _build_two_act_canopy()
    flattened = flatten_canopy_sequence(tree)

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(Path(temp_dir) / "v8_2_prior.db")
        _write_canopy_commitments(store, flattened)

        first_prior = store.get_immediate_prior_commitment(0)
        assert first_prior is None

        prior_to_index_three = store.get_immediate_prior_commitment(3)
        assert prior_to_index_three is not None
        assert prior_to_index_three.global_sequence_index == 2
        assert prior_to_index_three.node_key == "act_1_chapter_3"
        assert prior_to_index_three.commitment_id == "canopy_commitment_2"

        current_index_three_node = flattened[3]
        assert current_index_three_node.node_id == "act_2_chapter_1"
        assert prior_to_index_three.node_key == flattened[2].node_id

        store.close()


def test_immediate_prior_lookup_never_substitutes_similarity_neighbor() -> None:
    tree = _build_two_act_canopy()
    flattened = flatten_canopy_sequence(tree)

    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(Path(temp_dir) / "v8_2_similarity_trap.db")
        _write_canopy_commitments(store, flattened)

        prior_to_index_three = store.get_immediate_prior_commitment(3)

        assert prior_to_index_three is not None
        assert prior_to_index_three.global_sequence_index == 2
        assert prior_to_index_three.commitment_id == "canopy_commitment_2"
        assert prior_to_index_three.commitment_id != "canopy_commitment_1"
        assert prior_to_index_three.commitment_id != "canopy_commitment_4"

        similar_results = store.search_by_vector(
            _basis_vector(11),
            top_k=2,
            include_superseded=True,
        )
        similar_ids = [
            commitment.commitment_id
            for commitment, _score in similar_results
        ]

        assert "canopy_commitment_1" in similar_ids
        assert "canopy_commitment_4" in similar_ids

        source = inspect.getsource(TrunkStore.get_immediate_prior_commitment)
        assert "search_by_vector" not in source
        assert "cosine_similarity" not in source
        assert "embedding" not in source.lower()

        store.close()


def test_old_schema_migrates_global_sequence_index_column() -> None:
    with TemporaryDirectory() as temp_dir:
        db_path = Path(temp_dir) / "v8_2_old_schema.db"
        old_store = TrunkStore(db_path)
        old_store.close()

        connection = __import__("sqlite3").connect(str(db_path))
        try:
            columns = {
                row[1]
                for row in connection.execute(
                    "PRAGMA table_info(commitments)"
                ).fetchall()
            }
        finally:
            connection.close()

        assert "global_sequence_index" in columns


def run_all() -> None:
    test_canopy_commitment_addressing_round_trips()
    test_flatten_canopy_sequence_returns_leaf_nodes_in_document_order()
    test_immediate_prior_lookup_uses_exact_position_across_boundary()
    test_immediate_prior_lookup_never_substitutes_similarity_neighbor()
    test_old_schema_migrates_global_sequence_index_column()

    print("PASS: v8_2_deterministic_immediate_prior_lookup_smoke")


if __name__ == "__main__":
    run_all()