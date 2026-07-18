from __future__ import annotations

from crankshaft_canon_facts import (
    CANON_RESOLUTION_FORM_CARRY,
    ensure_canon_fact_lineage_schema,
    get_active_canon_facts,
    get_canon_fact_lineage,
    require_canon_fact_lineage,
    write_origin_canon_fact,
    write_reconciled_canon_fact,
)
from crankshaft_trunk_store import TrunkStore


LEAF_NODE_KEY = "v8_13_p1_leaf"
PARENT_NODE_KEY = "v8_13_p1_parent"

SOURCE_COMMITMENT_ID = "v8_13_p1_source_origin"
FAILED_PARENT_COMMITMENT_ID = (
    "v8_13_p1_parent_must_rollback"
)

SOURCE_FACT_TEXT = (
    "The castle has no existing modern wireless network."
)

FORCED_FAILURE_MESSAGE = (
    "forced_v8_13_lineage_failure"
)


def _count_lineage_rows(
    store: TrunkStore,
) -> int:
    cursor = store._connection.execute(
        """
        SELECT COUNT(*)
        FROM canon_fact_lineage
        """
    )
    row = cursor.fetchone()

    assert row is not None
    return int(row[0])


def _read_commitment_row(
    store: TrunkStore,
    commitment_id: str,
):
    cursor = store._connection.execute(
        """
        SELECT
            commitment_id,
            text,
            node_key,
            depth,
            cycle,
            type_tag,
            global_sequence_index,
            superseded_by,
            embedding
        FROM commitments
        WHERE commitment_id = ?
        """,
        (commitment_id,),
    )

    return cursor.fetchone()


def test_failure_between_commitment_and_lineage_rolls_back_all(
) -> None:
    store = TrunkStore(":memory:")

    try:
        ensure_canon_fact_lineage_schema(
            store
        )

        # ----------------------------------------------------
        # 1. Establish one valid active source fact.
        # ----------------------------------------------------
        origin_result = write_origin_canon_fact(
            store,
            node_key=LEAF_NODE_KEY,
            fact_text=SOURCE_FACT_TEXT,
            depth=1,
            cycle=1,
            commitment_id_factory=(
                lambda: SOURCE_COMMITMENT_ID
            ),
        )

        assert origin_result.succeeded is True
        assert origin_result.written is True
        assert (
            origin_result.commitment_id
            == SOURCE_COMMITMENT_ID
        )

        source_lineage = (
            require_canon_fact_lineage(
                store,
                SOURCE_COMMITMENT_ID,
            )
        )

        assert (
            source_lineage.resolution_form
            == "ORIGIN"
        )
        assert (
            source_lineage.source_commitment_ids
            == []
        )
        assert (
            source_lineage
            .superseded_commitment_ids
            == []
        )

        commitment_count_before = (
            store.count()
        )
        lineage_count_before = (
            _count_lineage_rows(store)
        )

        assert commitment_count_before == 1
        assert lineage_count_before == 1

        source_before = _read_commitment_row(
            store,
            SOURCE_COMMITMENT_ID,
        )

        assert source_before is not None
        assert source_before["superseded_by"] is None

        # ----------------------------------------------------
        # 2. Force SQLite to abort precisely when the new
        #    lineage row is inserted.
        #
        #    The commitment INSERT happens first. Therefore,
        #    this trigger provokes failure between:
        #
        #      commitment INSERT
        #      lineage INSERT
        #      supersession UPDATE
        #
        # ----------------------------------------------------
        store._connection.execute(
            f"""
            CREATE TRIGGER
            v8_13_p1_force_lineage_failure
            BEFORE INSERT ON canon_fact_lineage
            BEGIN
                SELECT RAISE(
                    ABORT,
                    '{FORCED_FAILURE_MESSAGE}'
                );
            END
            """
        )
        store._connection.commit()

        reconciliation_record = {
            "resolution_form": (
                CANON_RESOLUTION_FORM_CARRY
            ),
            "fact_text": (
                "MODEL TEXT MUST NOT BE USED"
            ),
            "winning_alias": "F1",
            "source_aliases": ["F1"],
            "superseded_aliases": ["F1"],
        }

        failed_result = (
            write_reconciled_canon_fact(
                store,
                parent_node_key=(
                    PARENT_NODE_KEY
                ),
                parent_depth=0,
                cycle=2,
                reconciliation_record=(
                    reconciliation_record
                ),
                alias_to_commitment_id={
                    "F1": SOURCE_COMMITMENT_ID,
                },
                scope_node_keys=[
                    PARENT_NODE_KEY,
                    LEAF_NODE_KEY,
                ],
                commitment_id_factory=(
                    lambda: (
                        FAILED_PARENT_COMMITMENT_ID
                    )
                ),
            )
        )

        # ----------------------------------------------------
        # 3. The write must report failure.
        # ----------------------------------------------------
        assert failed_result.succeeded is False
        assert failed_result.written is False
        assert (
            failed_result.skipped_idempotent
            is False
        )
        assert (
            failed_result.resolution_form
            == CANON_RESOLUTION_FORM_CARRY
        )
        assert failed_result.blocking_flags
        assert any(
            FORCED_FAILURE_MESSAGE in flag
            for flag in failed_result.blocking_flags
        )

        # ----------------------------------------------------
        # 4. No new commitment survived.
        # ----------------------------------------------------
        assert (
            _read_commitment_row(
                store,
                FAILED_PARENT_COMMITMENT_ID,
            )
            is None
        )
        assert (
            store.read_by_node_key(
                PARENT_NODE_KEY
            )
            == []
        )
        assert (
            store.count()
            == commitment_count_before
        )

        # ----------------------------------------------------
        # 5. No lineage row survived.
        # ----------------------------------------------------
        assert (
            get_canon_fact_lineage(
                store,
                FAILED_PARENT_COMMITMENT_ID,
            )
            is None
        )
        assert (
            _count_lineage_rows(store)
            == lineage_count_before
        )

        # ----------------------------------------------------
        # 6. The source was not superseded.
        # ----------------------------------------------------
        source_after = _read_commitment_row(
            store,
            SOURCE_COMMITMENT_ID,
        )

        assert source_after is not None
        assert source_after["superseded_by"] is None

        active_leaf_facts = (
            get_active_canon_facts(
                store,
                LEAF_NODE_KEY,
            )
        )

        assert len(active_leaf_facts) == 1
        assert (
            active_leaf_facts[0].commitment_id
            == SOURCE_COMMITMENT_ID
        )
        assert (
            active_leaf_facts[0].superseded_by
            is None
        )

        # The original lineage remains intact.
        preserved_lineage = (
            require_canon_fact_lineage(
                store,
                SOURCE_COMMITMENT_ID,
            )
        )

        assert (
            preserved_lineage
            == source_lineage
        )

    finally:
        store.close()


def run_all() -> None:
    test_failure_between_commitment_and_lineage_rolls_back_all()

    print(
        "PASS: V8.13 Stage 1 P1 forced "
        "atomicity failure smoke"
    )


if __name__ == "__main__":
    run_all()