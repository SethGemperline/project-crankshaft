from __future__ import annotations

from crankshaft_embedding_provider import (
    check_embedding_model_available,
    embed_text,
)
from crankshaft_trunk_store import (
    TrunkStore,
    cosine_similarity,
)


PREFIX_CHARS = 2000


def main() -> None:
    store = TrunkStore()

    try:
        canopy_commitments = [
            commitment
            for commitment in store.read_all()
            if (
                str(
                    getattr(
                        commitment,
                        "type_tag",
                        "",
                    )
                    or ""
                ).strip()
                == "canopy_prose"
                and str(
                    getattr(
                        commitment,
                        "text",
                        "",
                    )
                    or ""
                ).strip()
            )
        ]

        if not canopy_commitments:
            raise RuntimeError(
                "No stored canopy_prose commitments were found. "
                "Use the trunk database from the 38K-word proof run."
            )

        longest = max(
            canopy_commitments,
            key=lambda commitment: len(
                str(
                    getattr(
                        commitment,
                        "text",
                        "",
                    )
                    or ""
                )
            ),
        )
        full_text = str(
            getattr(
                longest,
                "text",
                "",
            )
            or ""
        ).strip()

        if len(full_text) <= PREFIX_CHARS:
            raise RuntimeError(
                "The longest stored canopy_prose section is only "
                f"{len(full_text)} characters. The C4 probe requires "
                "a section substantially longer than 2,000 characters; "
                "locate the trunk database from the 38K-word proof run."
            )

        model_check = check_embedding_model_available(
            timeout=10.0,
        )

        if not model_check.available:
            raise RuntimeError(
                model_check.message
                + " — Ollama must be running with "
                "nomic-embed-text available."
            )

        prefix_text = full_text[:PREFIX_CHARS]

        print("V8.12 C4 EMBEDDING TRUNCATION PROBE")
        print("=" * 60)
        print(
            "Commitment ID:",
            getattr(
                longest,
                "commitment_id",
                "",
            ),
        )
        print(
            "Node key:",
            getattr(
                longest,
                "node_key",
                "",
            ),
        )
        print(
            "Global sequence index:",
            getattr(
                longest,
                "global_sequence_index",
                None,
            ),
        )
        print("Full text characters:", len(full_text))
        print("Prefix characters:", len(prefix_text))
        print("Embedding full text...")

        full_vector = embed_text(
            full_text,
            timeout=300.0,
        )

        print("Embedding 2,000-character prefix...")

        prefix_vector = embed_text(
            prefix_text,
            timeout=300.0,
        )

        similarity = cosine_similarity(
            full_vector,
            prefix_vector,
        )

        print()
        print(f"Cosine similarity: {similarity:.9f}")

        if similarity >= 0.999:
            print(
                "DIRECTIVE RESULT: EMBEDDING TRUNCATION CONFIRMED"
            )
            print(
                "The full-text vector is effectively identical "
                "to the prefix vector."
            )
            print(
                "Stop here and return the result to Archie. "
                "A separate num_ctx directive is required."
            )
        elif similarity < 0.98:
            print(
                "DIRECTIVE RESULT: FULL TEXT APPEARS TO BE SEEN"
            )
            print(
                "The section tail meaningfully changed the embedding."
            )
        else:
            print(
                "DIRECTIVE RESULT: INCONCLUSIVE GRAY ZONE"
            )
            print(
                "The result falls between 0.98 and 0.999. "
                "Report the exact value without changing configuration."
            )
    finally:
        store.close()


if __name__ == "__main__":
    main()