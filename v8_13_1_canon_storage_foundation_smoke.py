from __future__ import annotations

import tempfile
from pathlib import Path

from crankshaft_canon_facts import (
    CANON_FACT_TYPE_TAG,
    CANON_RESOLUTION_FORM_CARRY,
    CANON_RESOLUTION_FORM_FACT,
    CANON_RESOLUTION_FORM_ORIGIN,
    ensure_canon_fact_lineage_schema,
    get_active_canon_facts,
    get_canon_fact_lineage,
    require_canon_fact_lineage,
    write_canon_fact_superseding,
    write_origin_canon_fact,
)
from crankshaft_trunk_store import Commitment, TrunkStore


def _commitment_by_id(
    trunk_store: TrunkStore,
    commitment_id: str,
) -> Commitment | None:
    for commitment in trunk_store.read_all():
        if commitment.commitment_id == commitment_id:
            return commitment

    return None


def _require_commitment(
    trunk_store: TrunkStore,
    commitment_id: str,
) -> Commitment:
    commitment = _commitment_by_id(
        trunk_store,
        commitment_id,
    )

    assert commitment is not None, (
        f"Missing expected commitment: {commitment_id}"
    )

    return commitment


def _assert_active(
    trunk_store: TrunkStore,
    commitment_id: str,
) -> None:
    commitment = _require_commitment(
        trunk_store,
        commitment_id,
    )

    assert commitment.superseded_by is None, (
        f"Expected active commitment: {commitment_id}"
    )


def _assert_superseded_by(
    trunk_store: TrunkStore,
    commitment_id: str,
    replacement_id: str,
) -> None:
    commitment = _require_commitment(
        trunk_store,
        commitment_id,
    )

    assert commitment.superseded_by == replacement_id, (
        f"Expected {commitment_id} to be superseded by "
        f"{replacement_id}; got {commitment.superseded_by!r}"
    )


def _make_canon_commitment(
    *,
    commitment_id: str,
    text: str,
    node_key: str,
    depth: int,
    cycle: int,
) -> Commitment:
    return Commitment(
        commitment_id=commitment_id,
        text=text,
        node_key=node_key,
        depth=depth,
        cycle=cycle,
        type_tag=CANON_FACT_TYPE_TAG,
        global_sequence_index=None,
        superseded_by=None,
        embedding=None,
    )


def run_smoke() -> None:
    with tempfile.TemporaryDirectory() as temp_dir:
        database_path = (
            Path(temp_dir)
            / "v8_13_1_canon_storage.db"
        )

        trunk_store = TrunkStore(database_path)
        ensure_canon_fact_lineage_schema(
            trunk_store
        )

        # --------------------------------------------------
        # S29 — ORIGIN lineage
        # --------------------------------------------------

        origin_a = write_origin_canon_fact(
            trunk_store,
            node_key="leaf_a",
            fact_text=(
                "Jack arrives in a blue service van."
            ),
            depth=2,
            cycle=1,
            commitment_id_factory=(
                lambda: "canon_origin_a"
            ),
        )

        assert origin_a.succeeded
        assert origin_a.written
        assert not origin_a.skipped_duplicate
        assert (
            origin_a.commitment_id
            == "canon_origin_a"
        )

        origin_a_lineage = (
            require_canon_fact_lineage(
                trunk_store,
                "canon_origin_a",
            )
        )

        assert (
            origin_a_lineage.resolution_form
            == CANON_RESOLUTION_FORM_ORIGIN
        )
        assert (
            origin_a_lineage.source_commitment_ids
            == []
        )
        assert (
            origin_a_lineage
            .superseded_commitment_ids
            == []
        )
        assert origin_a_lineage.node_key == "leaf_a"

        origin_commitment_count = (
            trunk_store.count()
        )

        # --------------------------------------------------
        # S25 — active duplicate suppression
        # --------------------------------------------------

        duplicate_active = write_origin_canon_fact(
            trunk_store,
            node_key="leaf_a",
            fact_text=(
                "  JACK   arrives in a blue "
                "service van  "
            ),
            depth=2,
            cycle=2,
            commitment_id_factory=(
                lambda: "must_not_be_written_active"
            ),
        )

        assert duplicate_active.succeeded
        assert not duplicate_active.written
        assert duplicate_active.skipped_duplicate
        assert (
            duplicate_active.existing_commitment_id
            == "canon_origin_a"
        )
        assert (
            trunk_store.count()
            == origin_commitment_count
        )
        assert (
            _commitment_by_id(
                trunk_store,
                "must_not_be_written_active",
            )
            is None
        )

        # Additional independent leaf facts.

        origin_b = write_origin_canon_fact(
            trunk_store,
            node_key="leaf_b",
            fact_text=(
                "The castle wards interpret Wi-Fi "
                "as invasive magic."
            ),
            depth=2,
            cycle=1,
            commitment_id_factory=(
                lambda: "canon_origin_b"
            ),
        )
        origin_c = write_origin_canon_fact(
            trunk_store,
            node_key="leaf_c",
            fact_text=(
                "The portraits can speak to visitors."
            ),
            depth=2,
            cycle=1,
            commitment_id_factory=(
                lambda: "canon_origin_c"
            ),
        )

        assert origin_b.succeeded
        assert origin_b.written
        assert origin_c.succeeded
        assert origin_c.written

        # --------------------------------------------------
        # S1 — uncontested, byte-identical CARRY
        # --------------------------------------------------

        carry_a = _make_canon_commitment(
            commitment_id="canon_parent_a",
            text=origin_a.commitment.text,
            node_key="parent",
            depth=1,
            cycle=3,
        )

        superseded_a = (
            write_canon_fact_superseding(
                trunk_store,
                commitment=carry_a,
                source_commitment_ids=[
                    "canon_origin_a",
                ],
                superseded_commitment_ids=[
                    "canon_origin_a",
                ],
                resolution_form=(
                    CANON_RESOLUTION_FORM_CARRY
                ),
                scope_node_keys=[
                    "parent",
                    "leaf_a",
                ],
            )
        )

        assert superseded_a == [
            "canon_origin_a",
        ]
        _assert_superseded_by(
            trunk_store,
            "canon_origin_a",
            "canon_parent_a",
        )
        _assert_active(
            trunk_store,
            "canon_parent_a",
        )

        carry_a_lineage = (
            require_canon_fact_lineage(
                trunk_store,
                "canon_parent_a",
            )
        )

        assert (
            carry_a_lineage.source_commitment_ids
            == ["canon_origin_a"]
        )
        assert (
            carry_a_lineage
            .superseded_commitment_ids
            == ["canon_origin_a"]
        )
        assert (
            carry_a_lineage.resolution_form
            == CANON_RESOLUTION_FORM_CARRY
        )

        assert (
            _require_commitment(
                trunk_store,
                "canon_parent_a",
            ).text
            == _require_commitment(
                trunk_store,
                "canon_origin_a",
            ).text
        )

        # --------------------------------------------------
        # S26 — duplicate remains blocked after promotion
        # --------------------------------------------------

        count_before_superseded_duplicate = (
            trunk_store.count()
        )

        duplicate_superseded = (
            write_origin_canon_fact(
                trunk_store,
                node_key="leaf_a",
                fact_text=(
                    "Jack arrives in a blue "
                    "service van."
                ),
                depth=2,
                cycle=4,
                commitment_id_factory=(
                    lambda: (
                        "must_not_be_written_"
                        "superseded"
                    )
                ),
            )
        )

        assert duplicate_superseded.succeeded
        assert not duplicate_superseded.written
        assert (
            duplicate_superseded
            .skipped_duplicate
        )
        assert (
            duplicate_superseded
            .existing_commitment_id
            == "canon_origin_a"
        )
        assert (
            trunk_store.count()
            == count_before_superseded_duplicate
        )

        # Promote the other two facts so the parent owns
        # three independent active canon facts.

        for source_id, result_id, source_node in [
            (
                "canon_origin_b",
                "canon_parent_b",
                "leaf_b",
            ),
            (
                "canon_origin_c",
                "canon_parent_c",
                "leaf_c",
            ),
        ]:
            source_commitment = (
                _require_commitment(
                    trunk_store,
                    source_id,
                )
            )
            result_commitment = (
                _make_canon_commitment(
                    commitment_id=result_id,
                    text=source_commitment.text,
                    node_key="parent",
                    depth=1,
                    cycle=3,
                )
            )

            write_canon_fact_superseding(
                trunk_store,
                commitment=result_commitment,
                source_commitment_ids=[
                    source_id,
                ],
                superseded_commitment_ids=[
                    source_id,
                ],
                resolution_form=(
                    CANON_RESOLUTION_FORM_CARRY
                ),
                scope_node_keys=[
                    "parent",
                    source_node,
                ],
            )

        active_parent_before_targeted = {
            commitment.commitment_id
            for commitment in get_active_canon_facts(
                trunk_store,
                "parent",
            )
        }

        assert active_parent_before_targeted == {
            "canon_parent_a",
            "canon_parent_b",
            "canon_parent_c",
        }

        # --------------------------------------------------
        # S12 — targeted supersession touches one fact only
        # --------------------------------------------------

        revised_b = _make_canon_commitment(
            commitment_id="canon_parent_b_revised",
            text=(
                "The castle wards treat Wi-Fi "
                "signals as invasive magic."
            ),
            node_key="parent",
            depth=1,
            cycle=4,
        )

        superseded_b = (
            write_canon_fact_superseding(
                trunk_store,
                commitment=revised_b,
                source_commitment_ids=[
                    "canon_parent_b",
                ],
                superseded_commitment_ids=[
                    "canon_parent_b",
                ],
                resolution_form=(
                    CANON_RESOLUTION_FORM_FACT
                ),
                scope_node_keys=[
                    "parent",
                ],
            )
        )

        assert superseded_b == [
            "canon_parent_b",
        ]

        _assert_active(
            trunk_store,
            "canon_parent_a",
        )
        _assert_superseded_by(
            trunk_store,
            "canon_parent_b",
            "canon_parent_b_revised",
        )
        _assert_active(
            trunk_store,
            "canon_parent_b_revised",
        )
        _assert_active(
            trunk_store,
            "canon_parent_c",
        )

        active_parent_after_targeted = {
            commitment.commitment_id
            for commitment in get_active_canon_facts(
                trunk_store,
                "parent",
            )
        }

        assert active_parent_after_targeted == {
            "canon_parent_a",
            "canon_parent_b_revised",
            "canon_parent_c",
        }

        # --------------------------------------------------
        # S13 — out-of-scope supersession fails atomically
        # --------------------------------------------------

        count_before_out_of_scope = (
            trunk_store.count()
        )

        try:
            write_canon_fact_superseding(
                trunk_store,
                commitment=_make_canon_commitment(
                    commitment_id=(
                        "canon_out_of_scope"
                    ),
                    text=(
                        "This write must not persist."
                    ),
                    node_key="root",
                    depth=0,
                    cycle=5,
                ),
                source_commitment_ids=[
                    "canon_parent_a",
                ],
                superseded_commitment_ids=[
                    "canon_parent_a",
                ],
                resolution_form=(
                    CANON_RESOLUTION_FORM_FACT
                ),
                scope_node_keys=[
                    "root",
                ],
            )
        except ValueError:
            pass
        else:
            raise AssertionError(
                "Out-of-scope canon supersession "
                "did not raise."
            )

        assert (
            trunk_store.count()
            == count_before_out_of_scope
        )
        assert (
            _commitment_by_id(
                trunk_store,
                "canon_out_of_scope",
            )
            is None
        )
        _assert_active(
            trunk_store,
            "canon_parent_a",
        )

        # --------------------------------------------------
        # S14 — already-superseded target fails
        # --------------------------------------------------

        count_before_dead_target = (
            trunk_store.count()
        )

        try:
            write_canon_fact_superseding(
                trunk_store,
                commitment=_make_canon_commitment(
                    commitment_id=(
                        "canon_dead_target_write"
                    ),
                    text=(
                        "This write must not persist."
                    ),
                    node_key="parent",
                    depth=1,
                    cycle=5,
                ),
                source_commitment_ids=[
                    "canon_parent_b",
                ],
                superseded_commitment_ids=[
                    "canon_parent_b",
                ],
                resolution_form=(
                    CANON_RESOLUTION_FORM_FACT
                ),
                scope_node_keys=[
                    "parent",
                ],
            )
        except ValueError:
            pass
        else:
            raise AssertionError(
                "Superseding an already-superseded "
                "fact did not raise."
            )

        assert (
            trunk_store.count()
            == count_before_dead_target
        )
        assert (
            _commitment_by_id(
                trunk_store,
                "canon_dead_target_write",
            )
            is None
        )

        # --------------------------------------------------
        # S24 — rollback commitment + lineage + supersession
        # --------------------------------------------------

        connection = trunk_store._connection
        connection.execute(
            """
            CREATE TRIGGER force_canon_lineage_failure
            BEFORE INSERT ON canon_fact_lineage
            WHEN NEW.commitment_id = 'canon_atomic_fail'
            BEGIN
                SELECT RAISE(
                    ABORT,
                    'forced lineage failure'
                );
            END
            """
        )
        connection.commit()

        count_before_atomic_failure = (
            trunk_store.count()
        )

        try:
            write_canon_fact_superseding(
                trunk_store,
                commitment=_make_canon_commitment(
                    commitment_id=(
                        "canon_atomic_fail"
                    ),
                    text=(
                        "Forced atomic failure text."
                    ),
                    node_key="parent",
                    depth=1,
                    cycle=6,
                ),
                source_commitment_ids=[
                    "canon_parent_c",
                ],
                superseded_commitment_ids=[
                    "canon_parent_c",
                ],
                resolution_form=(
                    CANON_RESOLUTION_FORM_FACT
                ),
                scope_node_keys=[
                    "parent",
                ],
            )
        except Exception:
            pass
        else:
            raise AssertionError(
                "Forced lineage failure did not raise."
            )

        assert (
            trunk_store.count()
            == count_before_atomic_failure
        )
        assert (
            _commitment_by_id(
                trunk_store,
                "canon_atomic_fail",
            )
            is None
        )
        assert (
            get_canon_fact_lineage(
                trunk_store,
                "canon_atomic_fail",
            )
            is None
        )
        _assert_active(
            trunk_store,
            "canon_parent_c",
        )

        connection.execute(
            """
            DROP TRIGGER force_canon_lineage_failure
            """
        )
        connection.commit()

        # --------------------------------------------------
        # S20 — lineage survives close and reopen
        # --------------------------------------------------

        trunk_store.close()

        reopened_store = TrunkStore(database_path)

        reopened_lineage = (
            require_canon_fact_lineage(
                reopened_store,
                "canon_parent_b_revised",
            )
        )

        assert (
            reopened_lineage.source_commitment_ids
            == ["canon_parent_b"]
        )
        assert (
            reopened_lineage
            .superseded_commitment_ids
            == ["canon_parent_b"]
        )
        assert (
            reopened_lineage.resolution_form
            == CANON_RESOLUTION_FORM_FACT
        )
        assert reopened_lineage.node_key == "parent"
        assert reopened_lineage.cycle == 4

        reopened_active_parent = {
            commitment.commitment_id
            for commitment in get_active_canon_facts(
                reopened_store,
                "parent",
            )
        }

        assert reopened_active_parent == {
            "canon_parent_a",
            "canon_parent_b_revised",
            "canon_parent_c",
        }

        # Every canon fact created through the V8.13 writer
        # must have durable lineage.

        for commitment in reopened_store.read_all():
            if commitment.type_tag != (
                CANON_FACT_TYPE_TAG
            ):
                continue

            lineage = get_canon_fact_lineage(
                reopened_store,
                commitment.commitment_id,
            )
            assert lineage is not None, (
                "Canon fact missing durable lineage: "
                f"{commitment.commitment_id}"
            )

        reopened_store.close()

    print(
        "PASS: V8.13.1 canon storage foundation smoke"
    )


if __name__ == "__main__":
    run_smoke()