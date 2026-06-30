from math import sqrt

from crankshaft_trunk_store import cosine_similarity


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
    identical_a = [1.0, 2.0, 3.0]
    identical_b = [1.0, 2.0, 3.0]
    _assert_close(
        cosine_similarity(identical_a, identical_b),
        1.0,
    )

    orthogonal_a = [1.0, 0.0, 0.0]
    orthogonal_b = [0.0, 1.0, 0.0]
    _assert_close(
        cosine_similarity(orthogonal_a, orthogonal_b),
        0.0,
    )

    opposite_a = [1.0, 0.0, 0.0]
    opposite_b = [-1.0, 0.0, 0.0]
    _assert_close(
        cosine_similarity(opposite_a, opposite_b),
        -1.0,
    )

    intermediate_a = [1.0, 1.0, 0.0]
    intermediate_b = [1.0, 0.0, 0.0]
    _assert_close(
        cosine_similarity(intermediate_a, intermediate_b),
        1.0 / sqrt(2.0),
    )

    _assert_raises_value_error(
        lambda: cosine_similarity([1.0, 2.0], [1.0])
    )

    _assert_raises_value_error(
        lambda: cosine_similarity([], [])
    )

    _assert_raises_value_error(
        lambda: cosine_similarity([0.0, 0.0, 0.0], [1.0, 0.0, 0.0])
    )

    _assert_raises_value_error(
        lambda: cosine_similarity([1.0, 0.0, 0.0], [0.0, 0.0, 0.0])
    )


if __name__ == "__main__":
    run_smoke()
    print("PASS: v7_4_cosine_smoke")