from pathlib import Path
from tempfile import TemporaryDirectory

from crankshaft_trunk_store import Commitment, TrunkStore


def _make_embedding(offset: float = 0.0) -> list[float]:
    return [
        (float(index) / 1000.0) + offset
        for index in range(768)
    ]


def _assert_vectors_close(
    expected: list[float],
    actual: list[float],
) -> None:
    assert len(expected) == len(actual) == 768

    max_difference = max(
        abs(expected_value - actual_value)
        for expected_value, actual_value in zip(expected, actual)
    )

    assert max_difference < 0.000001


def run_smoke() -> None:
    with TemporaryDirectory() as temp_dir:
        db_path = Path(temp_dir) / "v7_3_trunk_embedding_storage.db"
        store = TrunkStore(db_path)

        embedded_vector = _make_embedding()

        embedded_commitment = Commitment(
            commitment_id="embedded_commitment",
            text="This commitment has a stored embedding.",
            node_key="node_embedded",
            depth=2,
            cycle=1,
            type_tag="reasoning",
            superseded_by=None,
            embedding=embedded_vector,
        )

        unembedded_commitment = Commitment(
            commitment_id="unembedded_commitment",
            text="This old-compatible commitment has no embedding.",
            node_key="node_unembedded",
            depth=3,
            cycle=2,
            type_tag="reasoning",
            superseded_by=None,
            embedding=None,
        )

        store.write_commitment(embedded_commitment)
        store.write_commitment(unembedded_commitment)

        assert store.count() == 2

        embedded_records = store.read_by_node_key("node_embedded")
        assert len(embedded_records) == 1
        assert embedded_records[0].embedding is not None
        _assert_vectors_close(
            embedded_vector,
            embedded_records[0].embedding,
        )

        unembedded_records = store.read_by_node_key("node_unembedded")
        assert len(unembedded_records) == 1
        assert unembedded_records[0].embedding is None

        all_records = store.read_all()
        assert len(all_records) == 2
        assert all_records[0].embedding is not None
        assert all_records[1].embedding is None

        store.close()

        reopened_store = TrunkStore(db_path)

        reopened_embedded_records = reopened_store.read_by_node_key("node_embedded")
        assert len(reopened_embedded_records) == 1
        assert reopened_embedded_records[0].embedding is not None
        _assert_vectors_close(
            embedded_vector,
            reopened_embedded_records[0].embedding,
        )

        reopened_unembedded_records = reopened_store.read_by_node_key("node_unembedded")
        assert len(reopened_unembedded_records) == 1
        assert reopened_unembedded_records[0].embedding is None

        reopened_store.close()


if __name__ == "__main__":
    run_smoke()
    print("PASS: v7_3_trunk_embedding_storage_smoke")