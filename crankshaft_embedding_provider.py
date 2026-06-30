from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import json
import urllib.error
import urllib.request


DEFAULT_EMBEDDING_HOST = "http://localhost:11434"
DEFAULT_EMBEDDING_MODEL = "nomic-embed-text"
EXPECTED_EMBEDDING_DIMENSION = 768


class EmbeddingError(RuntimeError):
    pass


@dataclass(frozen=True)
class EmbeddingModelCheck:
    available: bool
    model: str
    host: str
    message: str


def embed_text(
    text: str,
    *,
    host: str = DEFAULT_EMBEDDING_HOST,
    model: str = DEFAULT_EMBEDDING_MODEL,
    timeout: float = 60.0,
) -> list[float]:
    clean_text = str(text or "").strip()

    if not clean_text:
        raise EmbeddingError("Cannot embed empty text.")

    endpoint = _join_ollama_endpoint(host, "/api/embeddings")
    payload = {
        "model": model,
        "prompt": clean_text,
    }

    response_payload = _post_json(
        endpoint,
        payload,
        timeout=timeout,
        error_context=f"embedding request failed for model '{model}'",
    )

    embedding = response_payload.get("embedding")

    if not isinstance(embedding, list):
        raise EmbeddingError(
            "Malformed embedding response: expected an 'embedding' list."
        )

    if len(embedding) != EXPECTED_EMBEDDING_DIMENSION:
        raise EmbeddingError(
            "Embedding dimension mismatch: "
            f"expected {EXPECTED_EMBEDDING_DIMENSION}, got {len(embedding)}."
        )

    try:
        return [float(value) for value in embedding]
    except (TypeError, ValueError) as exc:
        raise EmbeddingError(
            "Malformed embedding response: embedding contained non-numeric values."
        ) from exc


def check_embedding_model_available(
    *,
    host: str = DEFAULT_EMBEDDING_HOST,
    model: str = DEFAULT_EMBEDDING_MODEL,
    timeout: float = 10.0,
) -> EmbeddingModelCheck:
    endpoint = _join_ollama_endpoint(host, "/api/tags")

    try:
        response_payload = _get_json(
            endpoint,
            timeout=timeout,
            error_context=f"embedding model availability check failed for '{model}'",
        )
    except EmbeddingError as exc:
        return EmbeddingModelCheck(
            available=False,
            model=model,
            host=host,
            message=str(exc),
        )

    models = response_payload.get("models")

    if not isinstance(models, list):
        return EmbeddingModelCheck(
            available=False,
            model=model,
            host=host,
            message="Malformed Ollama tags response: expected a models list.",
        )

    available_model_names = set()

    for model_record in models:
        if not isinstance(model_record, dict):
            continue

        name = str(model_record.get("name") or "").strip()
        model_name = str(model_record.get("model") or "").strip()

        if name:
            available_model_names.add(name)
            available_model_names.add(name.split(":", 1)[0])

        if model_name:
            available_model_names.add(model_name)
            available_model_names.add(model_name.split(":", 1)[0])

    if model in available_model_names:
        return EmbeddingModelCheck(
            available=True,
            model=model,
            host=host,
            message=f"Ollama embedding model available: {model}",
        )

    return EmbeddingModelCheck(
        available=False,
        model=model,
        host=host,
        message=(
            f"Ollama embedding model '{model}' was not found. "
            f"Run: ollama pull {model}"
        ),
    )


def require_embedding_model_available(
    *,
    host: str = DEFAULT_EMBEDDING_HOST,
    model: str = DEFAULT_EMBEDDING_MODEL,
    timeout: float = 10.0,
) -> EmbeddingModelCheck:
    check = check_embedding_model_available(
        host=host,
        model=model,
        timeout=timeout,
    )

    if not check.available:
        raise EmbeddingError(check.message)

    return check


def _join_ollama_endpoint(host: str, path: str) -> str:
    normalized_host = str(host or "").rstrip("/")
    normalized_path = str(path or "")

    if not normalized_host:
        raise EmbeddingError("Ollama host is empty.")

    if not normalized_path.startswith("/"):
        normalized_path = "/" + normalized_path

    return normalized_host + normalized_path


def _get_json(
    endpoint: str,
    *,
    timeout: float,
    error_context: str,
) -> dict[str, Any]:
    request = urllib.request.Request(
        endpoint,
        method="GET",
        headers={
            "Accept": "application/json",
        },
    )

    return _send_json_request(
        request,
        timeout=timeout,
        error_context=error_context,
    )


def _post_json(
    endpoint: str,
    payload: dict[str, Any],
    *,
    timeout: float,
    error_context: str,
) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        endpoint,
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )

    return _send_json_request(
        request,
        timeout=timeout,
        error_context=error_context,
    )


def _send_json_request(
    request: urllib.request.Request,
    *,
    timeout: float,
    error_context: str,
) -> dict[str, Any]:
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw_body = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        error_body = ""

        try:
            error_body = exc.read().decode("utf-8", errors="replace")
        except Exception:
            error_body = ""

        raise EmbeddingError(
            f"{error_context}: HTTP {exc.code}. {error_body}".strip()
        ) from exc
    except urllib.error.URLError as exc:
        raise EmbeddingError(
            f"{error_context}: could not reach Ollama at {request.full_url}. "
            f"Details: {exc}"
        ) from exc
    except TimeoutError as exc:
        raise EmbeddingError(
            f"{error_context}: timed out after {timeout} seconds."
        ) from exc

    try:
        parsed = json.loads(raw_body)
    except json.JSONDecodeError as exc:
        raise EmbeddingError(
            f"{error_context}: response was not valid JSON."
        ) from exc

    if not isinstance(parsed, dict):
        raise EmbeddingError(
            f"{error_context}: expected JSON object response."
        )

    return parsed