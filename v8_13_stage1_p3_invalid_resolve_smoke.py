from __future__ import annotations

from crankshaft_agent_output_parser import (
    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED,
    CRANKSHAFT_AGENT_OUTPUT_STEP_ANSWER_SYNTHESIS,
    parse_agent_output,
)
from crankshaft_canon_facts import (
    CANON_RESOLUTION_FORM_RESOLVE,
    ensure_canon_fact_lineage_schema,
    get_active_canon_facts,
    get_canon_fact_lineage,
    write_origin_canon_fact,
    write_reconciled_canon_fact,
)
from crankshaft_trunk_store import TrunkStore


LEAF_NODE_KEY = "v8_13_p3_leaf"
PARENT_NODE_KEY = "v8_13_p3_parent"

SOURCE_COMMITMENT_ID = "v8_13_p3_source"
FORBIDDEN_RESULT_ID = "v8_13_p3_forbidden_result"

FACT_TEXT = (
    "The castle has no existing modern wireless network."
)


def _lineage_row_count(
    store: TrunkStore,
) -> int:
    ensure_canon_fact_lineage_schema(store)

    cursor = store._connection.execute(
        """
        SELECT COUNT(*)
        FROM canon_fact_lineage
        """
    )
    row = cursor.fetchone()

    assert row is not None
    return int(row[0])


def _commitment_exists(
    store: TrunkStore,
    commitment_id: str,
) -> bool:
    cursor = store._connection.execute(
        """
        SELECT 1
        FROM commitments
        WHERE commitment_id = ?
        LIMIT 1
        """,
        (commitment_id,),
    )

    return cursor.fetchone() is not None


def test_resolve_with_no_loser_is_parse_error_and_writes_nothing(
) -> None:
    store = TrunkStore(":memory:")

    try:
        origin_result = write_origin_canon_fact(
            store,
            node_key=LEAF_NODE_KEY,
            fact_text=FACT_TEXT,
            depth=1,
            cycle=1,
            commitment_id_factory=(
                lambda: SOURCE_COMMITMENT_ID
            ),
        )

        assert origin_result.succeeded is True
        assert origin_result.written is True

        commitment_count_before = store.count()
        lineage_count_before = (
            _lineage_row_count(store)
        )

        assert commitment_count_before == 1
        assert lineage_count_before == 1

        prompt_text = (
            "Synthesize the child material.\n\n"
            "=== CANDIDATE FACTS FROM CHILDREN ===\n"
            "[F1] The castle has no existing modern "
            "wireless network.\n"
            "=== END CANDIDATE FACTS ==="
        )

        raw_provider_text = (
            "SYNTHESIS:\n"
            "The installation requires new infrastructure.\n\n"
            "RECONCILED_FACTS:\n"
            "RESOLVE: F1\n"
            "SUPERSEDES: F1"
        )

        parsed = parse_agent_output(
            provider_result={
                "status": "success",
                "text": raw_provider_text,
            },
            step_type=(
                CRANKSHAFT_AGENT_OUTPUT_STEP_ANSWER_SYNTHESIS
            ),
            prompt_text=prompt_text,
        )

        # ----------------------------------------------------
        # 1. Parser rejects RESOLVE where SUPERSEDES is
        #    exactly equal to SOURCE. There is no loser.
        # ----------------------------------------------------
        assert (
            parsed.parse_status
            == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED
        )
        assert parsed.safe_for_backbone_candidate is False
        assert parsed.blocking_flags

        assert (
            "v8_13_resolve_requires_loser"
            in parsed.blocking_flags
        )
        assert (
            "v8_13_unaccounted_candidate_aliases:F1"
            in parsed.blocking_flags
        )

        assert (
            parsed.metadata[
                "v8_13_reconciled_canon_record_count"
            ]
            == 0
        )
        assert (
            parsed.metadata[
                "v8_13_reconciled_canon_records"
            ]
            == []
        )

        # Parsing alone must not mutate durable state.
        assert store.count() == commitment_count_before
        assert (
            _lineage_row_count(store)
            == lineage_count_before
        )
        assert (
            _commitment_exists(
                store,
                FORBIDDEN_RESULT_ID,
            )
            is False
        )

        # ----------------------------------------------------
        # 2. Defense in depth: bypass the parser and send the
        #    same invalid record directly to storage.
        # ----------------------------------------------------
        bypass_result = (
            write_reconciled_canon_fact(
                store,
                parent_node_key=PARENT_NODE_KEY,
                parent_depth=0,
                cycle=2,
                reconciliation_record={
                    "resolution_form": (
                        CANON_RESOLUTION_FORM_RESOLVE
                    ),
                    "fact_text": "",
                    "winning_alias": "F1",
                    "source_aliases": ["F1"],
                    "superseded_aliases": ["F1"],
                },
                alias_to_commitment_id={
                    "F1": SOURCE_COMMITMENT_ID,
                },
                scope_node_keys=[
                    PARENT_NODE_KEY,
                    LEAF_NODE_KEY,
                ],
                commitment_id_factory=(
                    lambda: FORBIDDEN_RESULT_ID
                ),
            )
        )

        assert bypass_result.succeeded is False
        assert bypass_result.written is False
        assert (
            bypass_result.skipped_idempotent
            is False
        )
        assert (
            bypass_result.resolution_form
            == CANON_RESOLUTION_FORM_RESOLVE
        )
        assert bypass_result.blocking_flags
        assert any(
            (
                "v8_13_resolve_requires_loser"
                in flag
                or (
                    "RESOLVE must reject at least one "
                    "additional commitment"
                )
                in flag
            )
            for flag in bypass_result.blocking_flags
        )

        # ----------------------------------------------------
        # 3. Neither the attempted result nor any lineage or
        #    supersession survives.
        # ----------------------------------------------------
        assert store.count() == commitment_count_before
        assert (
            _lineage_row_count(store)
            == lineage_count_before
        )
        assert (
            _commitment_exists(
                store,
                FORBIDDEN_RESULT_ID,
            )
            is False
        )
        assert (
            get_canon_fact_lineage(
                store,
                FORBIDDEN_RESULT_ID,
            )
            is None
        )

        source_rows = store.read_by_node_key(
            LEAF_NODE_KEY
        )

        assert len(source_rows) == 1
        assert (
            source_rows[0].commitment_id
            == SOURCE_COMMITMENT_ID
        )
        assert source_rows[0].superseded_by is None

        active_source_facts = (
            get_active_canon_facts(
                store,
                LEAF_NODE_KEY,
            )
        )

        assert len(active_source_facts) == 1
        assert (
            active_source_facts[0].commitment_id
            == SOURCE_COMMITMENT_ID
        )

        assert (
            store.read_by_node_key(
                PARENT_NODE_KEY
            )
            == []
        )

    finally:
        store.close()


def run_all() -> None:
    test_resolve_with_no_loser_is_parse_error_and_writes_nothing()

    print(
        "PASS: V8.13 Stage 1 P3 invalid "
        "RESOLVE smoke"
    )


if __name__ == "__main__":
    run_all()