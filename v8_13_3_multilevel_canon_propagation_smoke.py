from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from crankshaft_canon_facts import (
    CANON_RESOLUTION_FORM_CARRY,
    CANON_RESOLUTION_FORM_ORIGIN,
    build_child_canon_fact_packet,
    get_active_canon_facts,
    require_canon_fact_lineage,
    write_origin_canon_fact,
    write_reconciled_canon_fact,
)
from crankshaft_trunk_store import TrunkStore


LEAF_NODE_KEY = "v8_13_leaf_network_facts"
PARENT_NODE_KEY = "v8_13_parent_installation"
ROOT_NODE_KEY = "v8_13_reasoning_root"

LEAF_FACT_ID = "v8_13_leaf_origin_fact"
PARENT_FACT_ID = "v8_13_parent_carried_fact"
ROOT_FACT_ID = "v8_13_root_carried_fact"

FACT_TEXT = (
    "The castle has no existing modern wireless network."
)


class ExactLookupProbe:
    """
    Allow exact node-key retrieval and fail loudly if the
    production retrieval helper attempts a broad trunk read,
    similarity search, or embedding operation.
    """

    def __init__(
        self,
        store: TrunkStore,
    ) -> None:
        self._store = store
        self._connection = store._connection

        self.node_key_requests: list[str] = []
        self.read_all_calls = 0
        self.similarity_search_calls = 0

    def read_by_node_key(
        self,
        node_key: str,
    ) -> list[Any]:
        self.node_key_requests.append(
            str(node_key)
        )

        return self._store.read_by_node_key(
            node_key
        )

    def read_all(self) -> list[Any]:
        self.read_all_calls += 1

        raise AssertionError(
            "Root canon retrieval may not read the "
            "entire trunk."
        )

    def search_by_vector(
        self,
        *args: Any,
        **kwargs: Any,
    ) -> list[Any]:
        self.similarity_search_calls += 1

        raise AssertionError(
            "Root canon retrieval may not use "
            "similarity search."
        )


def _carry_record() -> dict[str, Any]:
    return {
        "resolution_form": "CARRY",
        "source_aliases": ["F1"],
        "superseded_aliases": ["F1"],
        "winning_alias": "F1",

        # CARRY must ignore model-provided replacement
        # wording and copy the winning source verbatim.
        "fact_text": (
            "THIS MODEL-WRITTEN TEXT MUST NOT BE USED."
        ),
    }


def test_leaf_origin_reaches_root_unchanged() -> None:
    with TemporaryDirectory() as temp_dir:
        store = TrunkStore(
            Path(temp_dir)
            / "multilevel_canon.db"
        )

        try:
            # ------------------------------------------------
            # 1. Leaf creates one durable ORIGIN fact.
            # ------------------------------------------------
            origin_result = write_origin_canon_fact(
                store,
                node_key=LEAF_NODE_KEY,
                fact_text=FACT_TEXT,
                depth=2,
                cycle=10,
                commitment_id_factory=(
                    lambda: LEAF_FACT_ID
                ),
            )

            assert origin_result.succeeded is True
            assert origin_result.written is True
            assert (
                origin_result.skipped_duplicate
                is False
            )
            assert (
                origin_result.commitment_id
                == LEAF_FACT_ID
            )
            assert origin_result.commitment is not None
            assert (
                origin_result.commitment.text
                == FACT_TEXT
            )
            assert (
                origin_result.commitment.node_key
                == LEAF_NODE_KEY
            )
            assert (
                origin_result.commitment.embedding
                is None
            )
            assert (
                origin_result.commitment
                .global_sequence_index
                is None
            )

            origin_lineage = (
                require_canon_fact_lineage(
                    store,
                    LEAF_FACT_ID,
                )
            )

            assert (
                origin_lineage.resolution_form
                == CANON_RESOLUTION_FORM_ORIGIN
            )
            assert (
                origin_lineage.source_commitment_ids
                == []
            )
            assert (
                origin_lineage
                .superseded_commitment_ids
                == []
            )
            assert (
                origin_lineage.node_key
                == LEAF_NODE_KEY
            )

            # ------------------------------------------------
            # 2. Immediate parent receives only its direct
            #    child's active canon through temporary F1.
            # ------------------------------------------------
            parent_packet = (
                build_child_canon_fact_packet(
                    store,
                    parent_node_key=(
                        PARENT_NODE_KEY
                    ),
                    parent_depth=1,
                    direct_child_node_keys=[
                        LEAF_NODE_KEY
                    ],
                    child_labels_by_node_key={
                        LEAF_NODE_KEY: (
                            "Network Facts"
                        ),
                    },
                )
            )

            assert parent_packet.built is True
            assert (
                parent_packet.parent_node_key
                == PARENT_NODE_KEY
            )
            assert (
                parent_packet.direct_child_node_keys
                == [LEAF_NODE_KEY]
            )
            assert (
                parent_packet.scope_node_keys
                == [
                    PARENT_NODE_KEY,
                    LEAF_NODE_KEY,
                ]
            )
            assert (
                parent_packet.candidate_count
                == 1
            )
            assert (
                parent_packet.total_candidate_chars
                == len(FACT_TEXT)
            )
            assert (
                parent_packet
                .reads_direct_children_only
                is True
            )
            assert (
                parent_packet
                .sibling_fact_channel_used
                is False
            )
            assert (
                parent_packet
                .uses_similarity_search
                is False
            )
            assert (
                parent_packet.uses_embeddings
                is False
            )

            parent_candidate = (
                parent_packet.candidates[0]
            )

            assert parent_candidate.alias == "F1"
            assert (
                parent_candidate.commitment_id
                == LEAF_FACT_ID
            )
            assert (
                parent_candidate.child_node_key
                == LEAF_NODE_KEY
            )
            assert (
                parent_candidate.fact_text
                == FACT_TEXT
            )
            assert (
                parent_packet
                .alias_to_commitment_id
                == {
                    "F1": LEAF_FACT_ID,
                }
            )

            # ------------------------------------------------
            # 3. Parent CARRY copies the leaf text verbatim and
            #    supersedes only the named leaf source.
            # ------------------------------------------------
            parent_write = (
                write_reconciled_canon_fact(
                    store,
                    parent_node_key=(
                        PARENT_NODE_KEY
                    ),
                    parent_depth=1,
                    cycle=20,
                    reconciliation_record=(
                        _carry_record()
                    ),
                    alias_to_commitment_id=(
                        parent_packet
                        .alias_to_commitment_id
                    ),
                    scope_node_keys=(
                        parent_packet
                        .scope_node_keys
                    ),
                    commitment_id_factory=(
                        lambda: PARENT_FACT_ID
                    ),
                )
            )

            assert parent_write.succeeded is True
            assert parent_write.written is True
            assert (
                parent_write.skipped_idempotent
                is False
            )
            assert (
                parent_write.resolution_form
                == CANON_RESOLUTION_FORM_CARRY
            )
            assert (
                parent_write.commitment_id
                == PARENT_FACT_ID
            )
            assert parent_write.commitment is not None
            assert (
                parent_write.commitment.text
                == FACT_TEXT
            )
            assert (
                parent_write.commitment.text
                != _carry_record()["fact_text"]
            )
            assert (
                parent_write.commitment.node_key
                == PARENT_NODE_KEY
            )
            assert (
                parent_write.commitment.embedding
                is None
            )
            assert (
                parent_write
                .source_commitment_ids
                == [LEAF_FACT_ID]
            )
            assert (
                parent_write
                .superseded_commitment_ids
                == [LEAF_FACT_ID]
            )

            parent_lineage = (
                require_canon_fact_lineage(
                    store,
                    PARENT_FACT_ID,
                )
            )

            assert (
                parent_lineage.resolution_form
                == CANON_RESOLUTION_FORM_CARRY
            )
            assert (
                parent_lineage.source_commitment_ids
                == [LEAF_FACT_ID]
            )
            assert (
                parent_lineage
                .superseded_commitment_ids
                == [LEAF_FACT_ID]
            )
            assert (
                parent_lineage.node_key
                == PARENT_NODE_KEY
            )

            leaf_owned = (
                store.read_by_node_key(
                    LEAF_NODE_KEY
                )
            )
            assert len(leaf_owned) == 1
            assert (
                leaf_owned[0].superseded_by
                == PARENT_FACT_ID
            )

            assert (
                get_active_canon_facts(
                    store,
                    LEAF_NODE_KEY,
                )
                == []
            )

            parent_active = (
                get_active_canon_facts(
                    store,
                    PARENT_NODE_KEY,
                )
            )
            assert len(parent_active) == 1
            assert (
                parent_active[0].commitment_id
                == PARENT_FACT_ID
            )
            assert (
                parent_active[0].text
                == FACT_TEXT
            )

            # Repeating the identical parent reconciliation
            # while its result is active must not add a row.
            parent_replay = (
                write_reconciled_canon_fact(
                    store,
                    parent_node_key=(
                        PARENT_NODE_KEY
                    ),
                    parent_depth=1,
                    cycle=21,
                    reconciliation_record=(
                        _carry_record()
                    ),
                    alias_to_commitment_id=(
                        parent_packet
                        .alias_to_commitment_id
                    ),
                    scope_node_keys=(
                        parent_packet
                        .scope_node_keys
                    ),
                    commitment_id_factory=(
                        lambda: (
                            "must_not_be_written_parent"
                        )
                    ),
                )
            )

            assert parent_replay.succeeded is True
            assert parent_replay.written is False
            assert (
                parent_replay.skipped_idempotent
                is True
            )
            assert (
                parent_replay.commitment_id
                == PARENT_FACT_ID
            )

            # ------------------------------------------------
            # 4. Root sees the active parent fact as its one
            #    direct-child candidate.
            # ------------------------------------------------
            root_packet = (
                build_child_canon_fact_packet(
                    store,
                    parent_node_key=ROOT_NODE_KEY,
                    parent_depth=0,
                    direct_child_node_keys=[
                        PARENT_NODE_KEY
                    ],
                    child_labels_by_node_key={
                        PARENT_NODE_KEY: (
                            "Installation"
                        ),
                    },
                )
            )

            assert root_packet.built is True
            assert (
                root_packet.parent_node_key
                == ROOT_NODE_KEY
            )
            assert (
                root_packet.direct_child_node_keys
                == [PARENT_NODE_KEY]
            )
            assert (
                root_packet.scope_node_keys
                == [
                    ROOT_NODE_KEY,
                    PARENT_NODE_KEY,
                ]
            )
            assert (
                root_packet.candidate_count
                == 1
            )

            root_candidate = (
                root_packet.candidates[0]
            )

            assert root_candidate.alias == "F1"
            assert (
                root_candidate.commitment_id
                == PARENT_FACT_ID
            )
            assert (
                root_candidate.child_node_key
                == PARENT_NODE_KEY
            )
            assert (
                root_candidate.fact_text
                == FACT_TEXT
            )
            assert (
                root_packet
                .alias_to_commitment_id
                == {
                    "F1": PARENT_FACT_ID,
                }
            )

            # ------------------------------------------------
            # 5. Root CARRY preserves the same bytes and
            #    supersedes only the active parent source.
            # ------------------------------------------------
            root_write = (
                write_reconciled_canon_fact(
                    store,
                    parent_node_key=ROOT_NODE_KEY,
                    parent_depth=0,
                    cycle=30,
                    reconciliation_record=(
                        _carry_record()
                    ),
                    alias_to_commitment_id=(
                        root_packet
                        .alias_to_commitment_id
                    ),
                    scope_node_keys=(
                        root_packet.scope_node_keys
                    ),
                    commitment_id_factory=(
                        lambda: ROOT_FACT_ID
                    ),
                )
            )

            assert root_write.succeeded is True
            assert root_write.written is True
            assert (
                root_write.skipped_idempotent
                is False
            )
            assert (
                root_write.commitment_id
                == ROOT_FACT_ID
            )
            assert root_write.commitment is not None
            assert (
                root_write.commitment.text
                == FACT_TEXT
            )
            assert (
                root_write.commitment.node_key
                == ROOT_NODE_KEY
            )
            assert (
                root_write.commitment.embedding
                is None
            )
            assert (
                root_write
                .source_commitment_ids
                == [PARENT_FACT_ID]
            )
            assert (
                root_write
                .superseded_commitment_ids
                == [PARENT_FACT_ID]
            )

            root_lineage = (
                require_canon_fact_lineage(
                    store,
                    ROOT_FACT_ID,
                )
            )

            assert (
                root_lineage.resolution_form
                == CANON_RESOLUTION_FORM_CARRY
            )
            assert (
                root_lineage.source_commitment_ids
                == [PARENT_FACT_ID]
            )
            assert (
                root_lineage
                .superseded_commitment_ids
                == [PARENT_FACT_ID]
            )
            assert (
                root_lineage.node_key
                == ROOT_NODE_KEY
            )

            parent_owned = (
                store.read_by_node_key(
                    PARENT_NODE_KEY
                )
            )
            assert len(parent_owned) == 1
            assert (
                parent_owned[0].superseded_by
                == ROOT_FACT_ID
            )

            assert (
                get_active_canon_facts(
                    store,
                    PARENT_NODE_KEY,
                )
                == []
            )

            # Repeating root reconciliation while the root
            # result remains active is also idempotent.
            root_replay = (
                write_reconciled_canon_fact(
                    store,
                    parent_node_key=ROOT_NODE_KEY,
                    parent_depth=0,
                    cycle=31,
                    reconciliation_record=(
                        _carry_record()
                    ),
                    alias_to_commitment_id=(
                        root_packet
                        .alias_to_commitment_id
                    ),
                    scope_node_keys=(
                        root_packet.scope_node_keys
                    ),
                    commitment_id_factory=(
                        lambda: (
                            "must_not_be_written_root"
                        )
                    ),
                )
            )

            assert root_replay.succeeded is True
            assert root_replay.written is False
            assert (
                root_replay.skipped_idempotent
                is True
            )
            assert (
                root_replay.commitment_id
                == ROOT_FACT_ID
            )

            # ------------------------------------------------
            # 6. Production retrieval is one exact root-key
            #    lookup with no broad read or similarity path.
            # ------------------------------------------------
            probe = ExactLookupProbe(store)

            root_active = get_active_canon_facts(
                probe,
                ROOT_NODE_KEY,
            )

            assert probe.node_key_requests == [
                ROOT_NODE_KEY
            ]
            assert probe.read_all_calls == 0
            assert (
                probe.similarity_search_calls
                == 0
            )

            assert len(root_active) == 1
            assert (
                root_active[0].commitment_id
                == ROOT_FACT_ID
            )
            assert (
                root_active[0].node_key
                == ROOT_NODE_KEY
            )
            assert (
                root_active[0].text
                == FACT_TEXT
            )
            assert (
                root_active[0].embedding
                is None
            )
            assert (
                root_active[0].superseded_by
                is None
            )

            wrong_key_active = (
                get_active_canon_facts(
                    probe,
                    "v8_13_wrong_root_key",
                )
            )
            assert wrong_key_active == []
            assert probe.node_key_requests == [
                ROOT_NODE_KEY,
                "v8_13_wrong_root_key",
            ]

            # ------------------------------------------------
            # 7. Once-ever leaf proposal remains enforced
            #    even after the leaf's original fact moved
            #    uphill and became superseded.
            # ------------------------------------------------
            count_before_duplicate = (
                store.count()
            )

            duplicate_origin = (
                write_origin_canon_fact(
                    store,
                    node_key=LEAF_NODE_KEY,
                    fact_text=(
                        "  THE CASTLE HAS NO EXISTING "
                        "MODERN WIRELESS NETWORK.  "
                    ),
                    depth=2,
                    cycle=40,
                    commitment_id_factory=(
                        lambda: (
                            "must_not_be_written_leaf"
                        )
                    ),
                )
            )

            assert (
                duplicate_origin.succeeded
                is True
            )
            assert (
                duplicate_origin.written
                is False
            )
            assert (
                duplicate_origin
                .skipped_duplicate
                is True
            )
            assert (
                duplicate_origin.commitment_id
                == LEAF_FACT_ID
            )
            assert (
                duplicate_origin
                .existing_commitment_id
                == LEAF_FACT_ID
            )
            assert (
                store.count()
                == count_before_duplicate
            )

            # Only the three actual chain facts exist.
            assert store.count() == 3

        finally:
            store.close()


def run_smoke() -> None:
    test_leaf_origin_reaches_root_unchanged()

    print(
        "PASS: V8.13.3 multilevel canon "
        "propagation smoke"
    )


if __name__ == "__main__":
    run_smoke()