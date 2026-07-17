from __future__ import annotations

from tempfile import TemporaryDirectory

from crankshaft_canon_facts import (
    CANON_FACT_TYPE_TAG,
    CANON_RESOLUTION_FORM_CARRY,
    build_child_canon_fact_packet,
    require_canon_fact_lineage,
    write_canon_fact_superseding,
    write_origin_canon_fact,
)
from crankshaft_trunk_store import Commitment, TrunkStore


PARENT_NODE_KEY = "objective_node_parent"
CHILD_A_NODE_KEY = "objective_node_child_a"
CHILD_B_NODE_KEY = "objective_node_child_b"
SIBLING_NODE_KEY = "objective_node_sibling"
GRANDCHILD_NODE_KEY = "objective_node_grandchild"


def _write_origin(
    trunk_store: TrunkStore,
    *,
    node_key: str,
    fact_text: str,
    cycle: int,
    commitment_id: str,
):
    result = write_origin_canon_fact(
        trunk_store,
        node_key=node_key,
        fact_text=fact_text,
        depth=3,
        cycle=cycle,
        commitment_id_factory=lambda: commitment_id,
    )

    assert result.succeeded
    assert result.written
    assert not result.skipped_duplicate
    assert result.commitment is not None
    assert result.lineage is not None

    return result.commitment


def run_smoke() -> None:
    with TemporaryDirectory() as temp_dir:
        trunk_store = TrunkStore(
            f"{temp_dir}/v8_13_3_packet.sqlite3"
        )

        try:
            child_a_fact_one = _write_origin(
                trunk_store,
                node_key=CHILD_A_NODE_KEY,
                fact_text="Jack arrives in a blue service van.",
                cycle=1,
                commitment_id="canon_child_a_1",
            )
            child_a_fact_two = _write_origin(
                trunk_store,
                node_key=CHILD_A_NODE_KEY,
                fact_text=(
                    "Jack carries installation equipment "
                    "into the castle."
                ),
                cycle=2,
                commitment_id="canon_child_a_2",
            )
            child_b_fact = _write_origin(
                trunk_store,
                node_key=CHILD_B_NODE_KEY,
                fact_text=(
                    "The castle has no existing internet "
                    "connection."
                ),
                cycle=1,
                commitment_id="canon_child_b_1",
            )

            # These facts are outside the permitted direct-child
            # channel and must never appear in the packet.
            _write_origin(
                trunk_store,
                node_key=SIBLING_NODE_KEY,
                fact_text=(
                    "The neighboring village has public Wi-Fi."
                ),
                cycle=1,
                commitment_id="canon_sibling_1",
            )
            _write_origin(
                trunk_store,
                node_key=GRANDCHILD_NODE_KEY,
                fact_text=(
                    "A hidden conduit runs beneath the library."
                ),
                cycle=1,
                commitment_id="canon_grandchild_1",
            )

            # Promote one child fact to the parent. The original
            # child commitment becomes superseded and must not
            # remain in the next child-candidate packet.
            carried_commitment = Commitment(
                commitment_id="canon_parent_carry_1",
                text=child_a_fact_one.text,
                node_key=PARENT_NODE_KEY,
                depth=2,
                cycle=3,
                type_tag=CANON_FACT_TYPE_TAG,
                global_sequence_index=None,
                superseded_by=None,
                embedding=None,
            )

            superseded_ids = write_canon_fact_superseding(
                trunk_store,
                commitment=carried_commitment,
                source_commitment_ids=[
                    child_a_fact_one.commitment_id
                ],
                superseded_commitment_ids=[
                    child_a_fact_one.commitment_id
                ],
                resolution_form=(
                    CANON_RESOLUTION_FORM_CARRY
                ),
                scope_node_keys=[
                    PARENT_NODE_KEY,
                    CHILD_A_NODE_KEY,
                ],
            )

            assert superseded_ids == [
                child_a_fact_one.commitment_id
            ]

            carried_lineage = require_canon_fact_lineage(
                trunk_store,
                carried_commitment.commitment_id,
            )

            assert (
                carried_lineage.source_commitment_ids
                == [child_a_fact_one.commitment_id]
            )
            assert (
                carried_lineage.superseded_commitment_ids
                == [child_a_fact_one.commitment_id]
            )

            # Child order is intentionally B then A. Alias order
            # must follow the supplied direct-child order.
            packet = build_child_canon_fact_packet(
                trunk_store,
                parent_node_key=PARENT_NODE_KEY,
                parent_depth=2,
                direct_child_node_keys=[
                    CHILD_B_NODE_KEY,
                    CHILD_A_NODE_KEY,
                ],
                child_labels_by_node_key={
                    CHILD_A_NODE_KEY: "Technician Arrival",
                    CHILD_B_NODE_KEY: "Castle Infrastructure",
                    SIBLING_NODE_KEY: "Village Context",
                },
            )

            assert packet.built
            assert not packet.blocking_flags
            assert packet.parent_node_key == PARENT_NODE_KEY
            assert packet.parent_depth == 2

            assert packet.direct_child_node_keys == [
                CHILD_B_NODE_KEY,
                CHILD_A_NODE_KEY,
            ]
            assert packet.scope_node_keys == [
                PARENT_NODE_KEY,
                CHILD_B_NODE_KEY,
                CHILD_A_NODE_KEY,
            ]

            assert packet.reads_direct_children_only
            assert not packet.sibling_fact_channel_used
            assert not packet.uses_similarity_search
            assert not packet.uses_embeddings

            # The superseded A1 fact, parent CARRY fact,
            # sibling fact, and grandchild fact are excluded.
            assert packet.candidate_count == 2
            assert len(packet.candidates) == 2

            first_candidate = packet.candidates[0]
            second_candidate = packet.candidates[1]

            assert first_candidate.alias == "F1"
            assert (
                first_candidate.commitment_id
                == child_b_fact.commitment_id
            )
            assert (
                first_candidate.child_node_key
                == CHILD_B_NODE_KEY
            )
            assert (
                first_candidate.child_label
                == "Castle Infrastructure"
            )
            assert (
                first_candidate.fact_text
                == child_b_fact.text
            )

            assert second_candidate.alias == "F2"
            assert (
                second_candidate.commitment_id
                == child_a_fact_two.commitment_id
            )
            assert (
                second_candidate.child_node_key
                == CHILD_A_NODE_KEY
            )
            assert (
                second_candidate.child_label
                == "Technician Arrival"
            )
            assert (
                second_candidate.fact_text
                == child_a_fact_two.text
            )

            assert packet.alias_to_commitment_id == {
                "F1": child_b_fact.commitment_id,
                "F2": child_a_fact_two.commitment_id,
            }
            assert packet.total_candidate_chars == (
                len(child_b_fact.text)
                + len(child_a_fact_two.text)
            )

            packet_payload = packet.to_dict()

            assert packet_payload["candidate_count"] == 2
            assert (
                packet_payload["alias_to_commitment_id"]
                == packet.alias_to_commitment_id
            )
            assert (
                packet_payload["candidates"][0]["alias"]
                == "F1"
            )
            assert (
                packet_payload["candidates"][1]["alias"]
                == "F2"
            )

            # No active direct-child facts is still a valid,
            # instrumented packet.
            empty_packet = build_child_canon_fact_packet(
                trunk_store,
                parent_node_key="objective_node_empty_parent",
                parent_depth=1,
                direct_child_node_keys=[
                    "objective_node_empty_child"
                ],
                child_labels_by_node_key={
                    "objective_node_empty_child": "Empty Child"
                },
            )

            assert empty_packet.built
            assert empty_packet.candidate_count == 0
            assert empty_packet.total_candidate_chars == 0
            assert empty_packet.candidates == []
            assert empty_packet.alias_to_commitment_id == {}

            # Invalid ownership declarations fail loudly.
            try:
                build_child_canon_fact_packet(
                    trunk_store,
                    parent_node_key=PARENT_NODE_KEY,
                    parent_depth=2,
                    direct_child_node_keys=[
                        CHILD_A_NODE_KEY,
                        CHILD_A_NODE_KEY,
                    ],
                )
            except ValueError as exc:
                assert (
                    "v8_13_candidate_packet_duplicate_child_node_key"
                    in str(exc)
                )
            else:
                raise AssertionError(
                    "Duplicate direct-child keys were accepted."
                )

            try:
                build_child_canon_fact_packet(
                    trunk_store,
                    parent_node_key=PARENT_NODE_KEY,
                    parent_depth=2,
                    direct_child_node_keys=[
                        PARENT_NODE_KEY
                    ],
                )
            except ValueError as exc:
                assert (
                    "v8_13_candidate_packet_parent_listed_as_child"
                    in str(exc)
                )
            else:
                raise AssertionError(
                    "Parent node was accepted as its own child."
                )

        finally:
            trunk_store.close()

    print(
        "PASS: V8.13.3 canon candidate packet smoke"
    )


if __name__ == "__main__":
    run_smoke()