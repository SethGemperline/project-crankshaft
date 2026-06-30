from crankshaft_embedding_provider import (
    EXPECTED_EMBEDDING_DIMENSION,
    EmbeddingError,
    check_embedding_model_available,
    embed_text,
)


def _assert_vectors_are_different(
    first_vector: list[float],
    second_vector: list[float],
) -> None:
    absolute_difference = sum(
        abs(first_value - second_value)
        for first_value, second_value in zip(first_vector, second_vector)
    )

    assert absolute_difference > 0.001


def _assert_vectors_are_same(
    first_vector: list[float],
    second_vector: list[float],
) -> None:
    assert len(first_vector) == len(second_vector)

    max_difference = max(
        abs(first_value - second_value)
        for first_value, second_value in zip(first_vector, second_vector)
    )

    assert max_difference < 0.000001


def run_smoke() -> None:
    model_check = check_embedding_model_available()

    assert model_check.available, (
        model_check.message
        + " — prerequisite: run `ollama pull nomic-embed-text`."
    )

    first_text = (
        "Project Crankshaft stores full-fidelity reasoning commitments "
        "before embedding them."
    )
    second_text = (
        "A different semantic memory record should produce a different "
        "embedding vector."
    )

    first_vector = embed_text(first_text)
    second_vector = embed_text(second_text)
    repeated_first_vector = embed_text(first_text)

    assert isinstance(first_vector, list)
    assert isinstance(second_vector, list)
    assert len(first_vector) == EXPECTED_EMBEDDING_DIMENSION
    assert len(second_vector) == EXPECTED_EMBEDDING_DIMENSION
    assert all(isinstance(value, float) for value in first_vector)
    assert all(isinstance(value, float) for value in second_vector)

    _assert_vectors_are_different(first_vector, second_vector)
    _assert_vectors_are_same(first_vector, repeated_first_vector)

    try:
        embed_text("")
    except EmbeddingError:
        pass
    else:
        raise AssertionError("Embedding empty text should raise EmbeddingError.")


if __name__ == "__main__":
    run_smoke()
    print("PASS: v7_3_embedding_provider_smoke")