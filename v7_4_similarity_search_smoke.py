from pathlib import Path
from tempfile import TemporaryDirectory

from crankshaft_trunk_store import Commitment, TrunkStore


def _basis_vector(index: int) -> list[float]:
    vector = [0.0 for _ in range(768)]
    vector[index] = 1.0
    return vector


def _mixed_vector(first_index: int, second_index: int, second_weight: float) -> list[float]:
    vector = [0.0 for _ in range(768)]
    vector[first_index] = 1.0
    vector[second_index] = float(second_weight)
    return vector


def _commitment(
    commitment_id: str,
    node_key: str,
    embedding: list[float] | None,
    *,
    superseded_by: str | None = None,
) -> Commitment:
    return Commitment(
        commitment_id=commitment_id,
        text=f"Synthetic commitment text for {commitment_id}.",
        node_key=node_key,
        depth=2,
        cycle=0,
        type_tag="reasoning",
        superseded_by=superseded_by,
        embedding=embedding,
    )


def _assert_sorted_descending(results: list[tuple[Commitment, float]]) -> None:
    scores = [
        score
        for _, score in results
    ]

    assert scores == sorted(scores, reverse=True), scores


def _assert_close(
    actual: float,
    expected: float,
    *,
    tolerance: float = 0.000001,
) -> None:
    assert abs(actual - expected) <= tolerance, (
        f"expected {expected}, got {actual}"
    )


def _assert_raises_value_error(callable_under_test) -> None:
    try:
        callable_under_test()
    except ValueError:
        return

    raise AssertionError("Expected ValueError.")


def run_smoke() -> None:
    with TemporaryDirectory() as temp_dir:
        db_path = Path(temp_dir) / "v7_4_similarity_search.db"
        store = TrunkStore(db_path)

        store.write_commitment(
            _commitment(
                "commitment_1",
                "node_1",
                _basis_vector(0),
            )
        )
        store.write_commitment(
            _commitment(
                "commitment_2",
                "node_2",
                _basis_vector(1),
            )
        )
        store.write_commitment(
            _commitment(
                "commitment_3",
                "node_3",
                _basis_vector(2),
            )
        )
        store.write_commitment(
            _commitment(
                "commitment_4",
                "node_4",
                _basis_vector(3),
            )
        )
        store.write_commitment(
            _commitment(
                "commitment_5",
                "node_5",
                _basis_vector(4),
            )
        )
        store.write_commitment(
            _commitment(
                "superseded_commitment_3_clone",
                "node_superseded",
                _basis_vector(2),
                superseded_by="commitment_3",
            )
        )
        store.write_commitment(
            _commitment(
                "null_embedding_commitment",
                "node_null",
                None,
            )
        )

        starting_count = store.count()

        exact_results = store.search_by_vector(
            _basis_vector(2),
            top_k=5,
        )

        assert len(exact_results) == 5
        assert exact_results[0][0].commitment_id == "commitment_3"
        _assert_close(exact_results[0][1], 1.0)
        _assert_sorted_descending(exact_results)
        assert "superseded_commitment_3_clone" not in {
            commitment.commitment_id
            for commitment, _ in exact_results
        }
        assert "null_embedding_commitment" not in {
            commitment.commitment_id
            for commitment, _ in exact_results
        }

        close_to_one_results = store.search_by_vector(
            _mixed_vector(0, 1, 0.25),
            top_k=5,
        )

        assert close_to_one_results[0][0].commitment_id == "commitment_1"
        _assert_sorted_descending(close_to_one_results)

        limited_results = store.search_by_vector(
            _basis_vector(0),
            top_k=2,
        )
        assert len(limited_results) == 2
        _assert_sorted_descending(limited_results)

        include_superseded_results = store.search_by_vector(
            _basis_vector(2),
            top_k=10,
            include_superseded=True,
        )

        include_superseded_ids = {
            commitment.commitment_id
            for commitment, _ in include_superseded_results
        }
        assert "commitment_3" in include_superseded_ids
        assert "superseded_commitment_3_clone" in include_superseded_ids
        assert "null_embedding_commitment" not in include_superseded_ids
        _assert_sorted_descending(include_superseded_results)

        assert store.count() == starting_count

        _assert_raises_value_error(
            lambda: store.search_by_vector([1.0, 0.0], top_k=5)
        )

        _assert_raises_value_error(
            lambda: store.search_by_vector([0.0 for _ in range(768)], top_k=5)
        )

        empty_results = store.search_by_vector(
            _basis_vector(0),
            top_k=0,
        )
        assert empty_results == []

        store.close()


if __name__ == "__main__":
    run_smoke()
    print("PASS: v7_4_similarity_search_smoke")