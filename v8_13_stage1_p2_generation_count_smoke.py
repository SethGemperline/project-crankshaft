from __future__ import annotations

from crankshaft_canon_facts import (
    CANON_RESOLUTION_FORM_CARRY,
    CANON_RESOLUTION_FORM_FACT,
    get_active_canon_facts,
    get_canon_fact_generation_count,
    write_origin_canon_fact,
    write_reconciled_canon_fact,
)
from crankshaft_trunk_store import TrunkStore


ROOT_NODE_KEY = "v8_13_p2_root"

FACT_LEAF_A = "v8_13_p2_fact_leaf_a"
FACT_LEAF_B = "v8_13_p2_fact_leaf_b"
FACT_PARENT = "v8_13_p2_fact_parent"
FACT_MIDDLE = "v8_13_p2_fact_middle"
FACT_ROOT = "v8_13_p2_fact_root"

ZERO_LEAF = "v8_13_p2_zero_leaf"
ZERO_PARENT = "v8_13_p2_zero_parent"
ZERO_ROOT = "v8_13_p2_zero_root"


def _write_origin(
    store: TrunkStore,
    *,
    node_key: str,
    commitment_id: str,
    fact_text: str,
    depth: int,
    cycle: int,
) -> None:
    result = write_origin_canon_fact(
        store,
        node_key=node_key,
        fact_text=fact_text,
        depth=depth,
        cycle=cycle,
        commitment_id_factory=(
            lambda: commitment_id
        ),
    )

    assert result.succeeded is True
    assert result.written is True
    assert (
        result.commitment_id
        == commitment_id
    )


def _write_carry(
    store: TrunkStore,
    *,
    source_node_key: str,
    parent_node_key: str,
    source_commitment_id: str,
    result_commitment_id: str,
    parent_depth: int,
    cycle: int,
) -> None:
    result = write_reconciled_canon_fact(
        store,
        parent_node_key=parent_node_key,
        parent_depth=parent_depth,
        cycle=cycle,
        reconciliation_record={
            "resolution_form": (
                CANON_RESOLUTION_FORM_CARRY
            ),
            "fact_text": (
                "MODEL-WRITTEN CARRY TEXT "
                "MUST NOT BE USED"
            ),
            "winning_alias": "F1",
            "source_aliases": ["F1"],
            "superseded_aliases": ["F1"],
        },
        alias_to_commitment_id={
            "F1": source_commitment_id,
        },
        scope_node_keys=[
            parent_node_key,
            source_node_key,
        ],
        commitment_id_factory=(
            lambda: result_commitment_id
        ),
    )

    assert result.succeeded is True
    assert result.written is True
    assert (
        result.resolution_form
        == CANON_RESOLUTION_FORM_CARRY
    )
    assert (
        result.commitment_id
        == result_commitment_id
    )


def _write_fact_merge(
    store: TrunkStore,
    *,
    parent_node_key: str,
    parent_depth: int,
    cycle: int,
    fact_text: str,
    result_commitment_id: str,
    alias_to_commitment_id: dict[str, str],
    scope_node_keys: list[str],
) -> None:
    aliases = list(
        alias_to_commitment_id.keys()
    )

    result = write_reconciled_canon_fact(
        store,
        parent_node_key=parent_node_key,
        parent_depth=parent_depth,
        cycle=cycle,
        reconciliation_record={
            "resolution_form": (
                CANON_RESOLUTION_FORM_FACT
            ),
            "fact_text": fact_text,
            "winning_alias": "",
            "source_aliases": aliases,
            "superseded_aliases": aliases,
        },
        alias_to_commitment_id=(
            alias_to_commitment_id
        ),
        scope_node_keys=scope_node_keys,
        commitment_id_factory=(
            lambda: result_commitment_id
        ),
    )

    assert result.succeeded is True
    assert result.written is True
    assert (
        result.resolution_form
        == CANON_RESOLUTION_FORM_FACT
    )
    assert (
        result.commitment_id
        == result_commitment_id
    )


def test_root_generation_count_walks_to_origins(
) -> None:
    store = TrunkStore(":memory:")

    try:
        # ====================================================
        # Branch 1:
        #
        # ORIGIN A ----\
        #               FACT parent
        # ORIGIN B ----/       |
        #                      CARRY middle
        #                         |
        #                      FACT root
        #
        # Every root-to-origin path contains two FACT hops.
        # ====================================================
        _write_origin(
            store,
            node_key="v8_13_p2_leaf_a",
            commitment_id=FACT_LEAF_A,
            fact_text=(
                "The castle has no existing "
                "wireless network."
            ),
            depth=3,
            cycle=1,
        )
        _write_origin(
            store,
            node_key="v8_13_p2_leaf_b",
            commitment_id=FACT_LEAF_B,
            fact_text=(
                "The castle walls interfere with "
                "ordinary radio signals."
            ),
            depth=3,
            cycle=2,
        )

        _write_fact_merge(
            store,
            parent_node_key=(
                "v8_13_p2_fact_parent_node"
            ),
            parent_depth=2,
            cycle=3,
            fact_text=(
                "The castle requires a new wireless "
                "installation designed around magical "
                "signal interference."
            ),
            result_commitment_id=FACT_PARENT,
            alias_to_commitment_id={
                "F1": FACT_LEAF_A,
                "F2": FACT_LEAF_B,
            },
            scope_node_keys=[
                "v8_13_p2_fact_parent_node",
                "v8_13_p2_leaf_a",
                "v8_13_p2_leaf_b",
            ],
        )

        _write_carry(
            store,
            source_node_key=(
                "v8_13_p2_fact_parent_node"
            ),
            parent_node_key=(
                "v8_13_p2_fact_middle_node"
            ),
            source_commitment_id=FACT_PARENT,
            result_commitment_id=FACT_MIDDLE,
            parent_depth=1,
            cycle=4,
        )

        _write_fact_merge(
            store,
            parent_node_key=ROOT_NODE_KEY,
            parent_depth=0,
            cycle=5,
            fact_text=(
                "The installation must overcome both "
                "the absence of infrastructure and "
                "magical signal interference."
            ),
            result_commitment_id=FACT_ROOT,
            alias_to_commitment_id={
                "F1": FACT_MIDDLE,
            },
            scope_node_keys=[
                ROOT_NODE_KEY,
                "v8_13_p2_fact_middle_node",
            ],
        )

        # ====================================================
        # Branch 2:
        #
        # ORIGIN -> CARRY -> CARRY root
        #
        # No FACT hops. This proves ordinary verbatim
        # promotion remains generation zero.
        # ====================================================
        _write_origin(
            store,
            node_key="v8_13_p2_zero_leaf_node",
            commitment_id=ZERO_LEAF,
            fact_text=(
                "Jack is the assigned cable technician."
            ),
            depth=2,
            cycle=10,
        )

        _write_carry(
            store,
            source_node_key=(
                "v8_13_p2_zero_leaf_node"
            ),
            parent_node_key=(
                "v8_13_p2_zero_parent_node"
            ),
            source_commitment_id=ZERO_LEAF,
            result_commitment_id=ZERO_PARENT,
            parent_depth=1,
            cycle=11,
        )

        _write_carry(
            store,
            source_node_key=(
                "v8_13_p2_zero_parent_node"
            ),
            parent_node_key=ROOT_NODE_KEY,
            source_commitment_id=ZERO_PARENT,
            result_commitment_id=ZERO_ROOT,
            parent_depth=0,
            cycle=12,
        )

        # Both queried facts are active and root-owned.
        root_facts = get_active_canon_facts(
            store,
            ROOT_NODE_KEY,
        )

        assert {
            commitment.commitment_id
            for commitment in root_facts
        } == {
            FACT_ROOT,
            ZERO_ROOT,
        }

        # ====================================================
        # Query the two-generation merged root fact.
        # ====================================================
        fact_result = (
            get_canon_fact_generation_count(
                store,
                FACT_ROOT,
                expected_node_key=(
                    ROOT_NODE_KEY
                ),
            )
        )

        assert (
            fact_result.commitment_id
            == FACT_ROOT
        )
        assert (
            fact_result.node_key
            == ROOT_NODE_KEY
        )

        assert fact_result.generation_count == 2
        assert (
            fact_result.minimum_generation_count
            == 2
        )
        assert (
            fact_result.all_paths_zero_fact_hops
            is False
        )

        assert fact_result.path_count == 2
        assert set(
            fact_result.origin_commitment_ids
        ) == {
            FACT_LEAF_A,
            FACT_LEAF_B,
        }

        assert set(
            fact_result.fact_hop_commitment_ids
        ) == {
            FACT_PARENT,
            FACT_ROOT,
        }

        assert set(
            fact_result.traversed_commitment_ids
        ) == {
            FACT_ROOT,
            FACT_MIDDLE,
            FACT_PARENT,
            FACT_LEAF_A,
            FACT_LEAF_B,
        }

        assert (
            fact_result.uses_source_lineage_only
            is True
        )
        assert (
            fact_result
            .uses_supersession_as_ancestry
            is False
        )
        assert (
            fact_result.uses_similarity_search
            is False
        )
        assert (
            fact_result.uses_embeddings
            is False
        )

        paths_by_origin = {
            path.origin_commitment_id: path
            for path in fact_result.paths
        }

        assert set(paths_by_origin) == {
            FACT_LEAF_A,
            FACT_LEAF_B,
        }

        for origin_id, path in (
            paths_by_origin.items()
        ):
            assert path.generation_count == 2
            assert (
                path.commitment_ids[0]
                == FACT_ROOT
            )
            assert (
                path.commitment_ids[-1]
                == origin_id
            )
            assert (
                path.fact_hop_commitment_ids
                == [
                    FACT_ROOT,
                    FACT_PARENT,
                ]
            )

        # ====================================================
        # Query the zero-generation root fact.
        # ====================================================
        zero_result = (
            get_canon_fact_generation_count(
                store,
                ZERO_ROOT,
                expected_node_key=(
                    ROOT_NODE_KEY
                ),
            )
        )

        assert (
            zero_result.commitment_id
            == ZERO_ROOT
        )
        assert zero_result.generation_count == 0
        assert (
            zero_result.minimum_generation_count
            == 0
        )
        assert (
            zero_result.all_paths_zero_fact_hops
            is True
        )
        assert zero_result.path_count == 1
        assert (
            zero_result.origin_commitment_ids
            == [ZERO_LEAF]
        )
        assert (
            zero_result.fact_hop_commitment_ids
            == []
        )

        zero_path = zero_result.paths[0]

        assert zero_path.generation_count == 0
        assert (
            zero_path.origin_commitment_id
            == ZERO_LEAF
        )
        assert (
            zero_path.commitment_ids
            == [
                ZERO_ROOT,
                ZERO_PARENT,
                ZERO_LEAF,
            ]
        )
        assert (
            zero_path.fact_hop_commitment_ids
            == []
        )

        # The optional root-key assertion must fail loudly
        # rather than silently querying the wrong owner.
        try:
            get_canon_fact_generation_count(
                store,
                FACT_ROOT,
                expected_node_key=(
                    "v8_13_wrong_root"
                ),
            )
        except ValueError as exc:
            assert (
                "v8_13_generation_count_"
                "unexpected_node_key"
                in str(exc)
            )
        else:
            raise AssertionError(
                "Generation query accepted the "
                "wrong expected root key."
            )

    finally:
        store.close()


def run_all() -> None:
    test_root_generation_count_walks_to_origins()

    print(
        "PASS: V8.13 Stage 1 P2 "
        "generation-count smoke"
    )


if __name__ == "__main__":
    run_all()