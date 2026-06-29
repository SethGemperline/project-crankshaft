from pathlib import Path
from tempfile import TemporaryDirectory

from crankshaft_trunk_store import Commitment, TrunkStore


def run_smoke() -> None:
    with TemporaryDirectory() as temp_dir:
        db_path = Path(temp_dir) / "v7_2_full_text.db"
        store = TrunkStore(db_path)

        short_text = "short text"
        medium_text = "medium text " * 50
        long_text = "full fidelity synthesis text " * 100

        assert len(short_text) < 400
        assert len(medium_text) > 400
        assert len(long_text) > 2000

        short_commitment = Commitment(
            commitment_id="short_commitment",
            text=short_text,
            node_key="node_short",
            depth=1,
            cycle=1,
            type_tag="reasoning",
        )

        medium_commitment = Commitment(
            commitment_id="medium_commitment",
            text=medium_text,
            node_key="node_medium",
            depth=2,
            cycle=2,
            type_tag="reasoning",
        )

        long_commitment = Commitment(
            commitment_id="long_commitment",
            text=long_text,
            node_key="node_long",
            depth=3,
            cycle=3,
            type_tag="reasoning",
        )

        store.write_commitment(short_commitment)
        store.write_commitment(medium_commitment)
        store.write_commitment(long_commitment)

        assert store.count() == 3

        long_records = store.read_by_node_key("node_long")
        assert len(long_records) == 1
        assert long_records[0].text == long_text
        assert len(long_records[0].text) == len(long_text)
        assert len(long_records[0].text) > 2000

        medium_records = store.read_by_node_key("node_medium")
        assert len(medium_records) == 1
        assert medium_records[0].text == medium_text
        assert len(medium_records[0].text) > 400

        stats = store.text_length_stats()

        assert stats["commitment_count"] == 3
        assert stats["min_chars"] == len(short_text)
        assert stats["max_chars"] == len(long_text)

        expected_avg = (
            len(short_text)
            + len(medium_text)
            + len(long_text)
        ) / 3

        assert abs(float(stats["avg_chars"]) - expected_avg) < 0.001
        assert stats["max_chars"] > 2000

        store.close()

        reopened_store = TrunkStore(db_path)
        reopened_long_records = reopened_store.read_by_node_key("node_long")
        reopened_stats = reopened_store.text_length_stats()

        assert len(reopened_long_records) == 1
        assert reopened_long_records[0].text == long_text
        assert len(reopened_long_records[0].text) > 2000
        assert reopened_stats["commitment_count"] == 3
        assert reopened_stats["max_chars"] == len(long_text)

        reopened_store.close()


if __name__ == "__main__":
    run_smoke()
    print("PASS: v7_2_full_text_smoke")