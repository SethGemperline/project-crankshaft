from __future__ import annotations

from crankshaft_agent_output_parser import (
    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS,
    CRANKSHAFT_AGENT_OUTPUT_STEP_ANSWER_SYNTHESIS,
    parse_agent_output,
)
from crankshaft_canon_facts import (
    CANON_RESOLUTION_FORM_FACT,
    build_child_canon_fact_packet,
    get_active_canon_facts,
    get_canon_fact_generation_count,
    require_canon_fact_lineage,
    write_origin_canon_fact,
    write_reconciled_canon_fact,
)
from crankshaft_trunk_store import TrunkStore


PARENT_NODE_KEY = "v8_13_p4_parent"

LEAF_NODE_A = "v8_13_p4_leaf_a"
LEAF_NODE_B = "v8_13_p4_leaf_b"
LEAF_NODE_C = "v8_13_p4_leaf_c"

SOURCE_A_ID = "v8_13_p4_source_a"
SOURCE_B_ID = "v8_13_p4_source_b"
CONFLICT_LOSER_ID = "v8_13_p4_conflict_loser"
MERGED_RESULT_ID = "v8_13_p4_merged_result"

SOURCE_A_TEXT = (
    "The castle has no installed modern wireless network."
)
SOURCE_B_TEXT = (
    "The stone walls weaken ordinary radio signals."
)
CONFLICT_LOSER_TEXT = (
    "The castle already has a complete modern wireless network."
)
MERGED_FACT_TEXT = (
    "The castle requires a new wireless installation designed "
    "to overcome signal loss through its stone walls."
)


def _write_origin(
    store: TrunkStore,
    *,
    node_key: str,
    commitment_id: str,
    fact_text: str,
    cycle: int,
) -> None:
    result = write_origin_canon_fact(
        store,
        node_key=node_key,
        fact_text=fact_text,
        depth=1,
        cycle=cycle,
        commitment_id_factory=lambda: commitment_id,
    )

    assert result.succeeded is True
    assert result.written is True
    assert result.commitment_id == commitment_id


def _candidate_prompt_text(
    packet,
) -> str:
    candidate_lines = [
        (
            f"[{candidate.alias}] "
            f"{candidate.fact_text}"
        )
        for candidate in packet.candidates
    ]

    return (
        "Synthesize the child material and reconcile every "
        "candidate fact.\n\n"
        "=== CANDIDATE FACTS FROM CHILDREN ===\n"
        + "\n".join(candidate_lines)
        + "\n=== END CANDIDATE FACTS ==="
    )


def test_merge_and_conflict_sets_are_durably_recoverable(
) -> None:
    store = TrunkStore(":memory:")

    try:
        # ----------------------------------------------------
        # 1. Three active direct-child facts:
        #
        # F1 + F2 are merged into new wording.
        # F3 conflicts and is rejected.
        # ----------------------------------------------------
        _write_origin(
            store,
            node_key=LEAF_NODE_A,
            commitment_id=SOURCE_A_ID,
            fact_text=SOURCE_A_TEXT,
            cycle=1,
        )
        _write_origin(
            store,
            node_key=LEAF_NODE_B,
            commitment_id=SOURCE_B_ID,
            fact_text=SOURCE_B_TEXT,
            cycle=2,
        )
        _write_origin(
            store,
            node_key=LEAF_NODE_C,
            commitment_id=CONFLICT_LOSER_ID,
            fact_text=CONFLICT_LOSER_TEXT,
            cycle=3,
        )

        packet = build_child_canon_fact_packet(
            store,
            parent_node_key=PARENT_NODE_KEY,
            parent_depth=0,
            direct_child_node_keys=[
                LEAF_NODE_A,
                LEAF_NODE_B,
                LEAF_NODE_C,
            ],
            child_labels_by_node_key={
                LEAF_NODE_A: "Infrastructure",
                LEAF_NODE_B: "Signal Conditions",
                LEAF_NODE_C: "Conflicting Survey",
            },
        )

        assert packet.built is True
        assert packet.candidate_count == 3
        assert (
            packet.reads_direct_children_only
            is True
        )
        assert (
            packet.sibling_fact_channel_used
            is False
        )
        assert packet.uses_similarity_search is False
        assert packet.uses_embeddings is False

        assert (
            packet.alias_to_commitment_id
            == {
                "F1": SOURCE_A_ID,
                "F2": SOURCE_B_ID,
                "F3": CONFLICT_LOSER_ID,
            }
        )

        # ----------------------------------------------------
        # 2. Parse the required merge-plus-conflict response.
        # ----------------------------------------------------
        raw_provider_text = (
            "SYNTHESIS:\n"
            "The installation plan must account for both missing "
            "infrastructure and difficult signal propagation.\n\n"
            "RECONCILED_FACTS:\n"
            f"FACT: {MERGED_FACT_TEXT}\n"
            "SOURCE_IDS: F1,F2\n"
            "SUPERSEDES: F1,F2,F3"
        )

        parsed = parse_agent_output(
            provider_result={
                "status": "success",
                "text": raw_provider_text,
            },
            step_type=(
                CRANKSHAFT_AGENT_OUTPUT_STEP_ANSWER_SYNTHESIS
            ),
            prompt_text=_candidate_prompt_text(packet),
        )

        assert (
            parsed.parse_status
            == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
        )
        assert parsed.safe_for_backbone_candidate is True
        assert parsed.blocking_flags == []

        records = parsed.metadata[
            "v8_13_reconciled_canon_records"
        ]

        assert len(records) == 1

        record = records[0]

        assert (
            record["resolution_form"]
            == CANON_RESOLUTION_FORM_FACT
        )
        assert record["fact_text"] == MERGED_FACT_TEXT
        assert record["winning_alias"] == ""
        assert record["source_aliases"] == [
            "F1",
            "F2",
        ]
        assert record["superseded_aliases"] == [
            "F1",
            "F2",
            "F3",
        ]
        assert record["accounted_aliases"] == [
            "F1",
            "F2",
            "F3",
        ]

        # ----------------------------------------------------
        # 3. Persist the parsed record.
        # ----------------------------------------------------
        write_result = write_reconciled_canon_fact(
            store,
            parent_node_key=PARENT_NODE_KEY,
            parent_depth=0,
            cycle=4,
            reconciliation_record=record,
            alias_to_commitment_id=(
                packet.alias_to_commitment_id
            ),
            scope_node_keys=packet.scope_node_keys,
            commitment_id_factory=(
                lambda: MERGED_RESULT_ID
            ),
        )

        assert write_result.succeeded is True
        assert write_result.written is True
        assert (
            write_result.skipped_idempotent
            is False
        )
        assert (
            write_result.resolution_form
            == CANON_RESOLUTION_FORM_FACT
        )
        assert (
            write_result.commitment_id
            == MERGED_RESULT_ID
        )
        assert write_result.commitment is not None
        assert (
            write_result.commitment.text
            == MERGED_FACT_TEXT
        )
        assert (
            write_result.commitment.node_key
            == PARENT_NODE_KEY
        )
        assert write_result.commitment.embedding is None

        # ----------------------------------------------------
        # 4. Durable lineage must preserve both distinct sets.
        # ----------------------------------------------------
        lineage = require_canon_fact_lineage(
            store,
            MERGED_RESULT_ID,
        )

        assert (
            lineage.resolution_form
            == CANON_RESOLUTION_FORM_FACT
        )
        assert lineage.source_commitment_ids == [
            SOURCE_A_ID,
            SOURCE_B_ID,
        ]
        assert (
            lineage.superseded_commitment_ids
            == [
                SOURCE_A_ID,
                SOURCE_B_ID,
                CONFLICT_LOSER_ID,
            ]
        )

        merged_source_ids = set(
            lineage.source_commitment_ids
        )
        superseded_ids = set(
            lineage.superseded_commitment_ids
        )
        rejected_ids = (
            superseded_ids - merged_source_ids
        )

        assert merged_source_ids == {
            SOURCE_A_ID,
            SOURCE_B_ID,
        }
        assert rejected_ids == {
            CONFLICT_LOSER_ID,
        }

        # ----------------------------------------------------
        # 5. Every explicitly named candidate is superseded,
        #    but only the source set is ancestry.
        # ----------------------------------------------------
        for node_key, commitment_id in (
            (LEAF_NODE_A, SOURCE_A_ID),
            (LEAF_NODE_B, SOURCE_B_ID),
            (
                LEAF_NODE_C,
                CONFLICT_LOSER_ID,
            ),
        ):
            owned = store.read_by_node_key(
                node_key
            )

            assert len(owned) == 1
            assert (
                owned[0].commitment_id
                == commitment_id
            )
            assert (
                owned[0].superseded_by
                == MERGED_RESULT_ID
            )
            assert (
                get_active_canon_facts(
                    store,
                    node_key,
                )
                == []
            )

        active_parent_facts = (
            get_active_canon_facts(
                store,
                PARENT_NODE_KEY,
            )
        )

        assert len(active_parent_facts) == 1
        assert (
            active_parent_facts[0].commitment_id
            == MERGED_RESULT_ID
        )
        assert (
            active_parent_facts[0].text
            == MERGED_FACT_TEXT
        )

        # ----------------------------------------------------
        # 6. Generation-count ancestry follows SOURCE only.
        #
        #    The FACT merge creates one FACT hop on two origin
        #    paths. The rejected F3 loser must not appear as an
        #    ancestry path.
        # ----------------------------------------------------
        generation = (
            get_canon_fact_generation_count(
                store,
                MERGED_RESULT_ID,
                expected_node_key=(
                    PARENT_NODE_KEY
                ),
            )
        )

        assert generation.generation_count == 1
        assert (
            generation.minimum_generation_count
            == 1
        )
        assert generation.path_count == 2
        assert set(
            generation.origin_commitment_ids
        ) == {
            SOURCE_A_ID,
            SOURCE_B_ID,
        }
        assert (
            CONFLICT_LOSER_ID
            not in generation.origin_commitment_ids
        )
        assert (
            generation.fact_hop_commitment_ids
            == [MERGED_RESULT_ID]
        )
        assert (
            generation.uses_source_lineage_only
            is True
        )
        assert (
            generation
            .uses_supersession_as_ancestry
            is False
        )

        for path in generation.paths:
            assert path.generation_count == 1
            assert (
                path.commitment_ids[0]
                == MERGED_RESULT_ID
            )
            assert (
                path.commitment_ids[-1]
                in {
                    SOURCE_A_ID,
                    SOURCE_B_ID,
                }
            )
            assert (
                CONFLICT_LOSER_ID
                not in path.commitment_ids
            )

        # Three ORIGIN facts plus one parent FACT.
        assert store.count() == 4

    finally:
        store.close()


def run_all() -> None:
    test_merge_and_conflict_sets_are_durably_recoverable()

    print(
        "PASS: V8.13 Stage 1 P4 "
        "merge-plus-conflict smoke"
    )


if __name__ == "__main__":
    run_all()
