from __future__ import annotations

import re
import uuid
from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Optional

from crankshaft_trunk_store import Commitment


CORE_FACTS_SENTINEL_KEY = "__crankshaft_core_facts__"
CORE_FACTS_TYPE_TAG = "core_facts"

CORE_FACTS_MIN_COUNT = 2
CORE_FACTS_AIMED_MIN_COUNT = 5
CORE_FACTS_MAX_COUNT = 8
CORE_FACT_MAX_CHARS = 500


_INTERNAL_IDENTIFIER_PATTERN = re.compile(
    r"\bcanopy_node_[0-9a-fA-F]{6,}\b"
    r"|\bobjective_node_[0-9a-fA-F]{6,}\b"
    r"|\bcommitment_id\s*[:=]\s*"
    r"[A-Za-z0-9][A-Za-z0-9_.:-]{5,}\b"
)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()

def detect_prompt_truncation(
    *,
    prompt_text: str,
    structured_payload: dict[str, Any],
    shortfall_ratio: float = 0.7,
) -> dict[str, Any]:
    """
    V8.12 consumption-boundary prompt truncation signal.

    Ollama reports prompt_eval_count in the structured /api/generate
    response. This helper compares that count against a deliberately rough
    character-based token estimate. It detects and reports only; callers
    decide whether suspected truncation is blocking or warning-level.
    """
    prompt_chars = len(str(prompt_text or ""))
    estimated_tokens = max(
        1,
        prompt_chars // 4,
    )
    raw_count = (
        dict(structured_payload or {})
        .get("prompt_eval_count")
    )

    try:
        prompt_eval_count = int(raw_count)
    except (TypeError, ValueError):
        return {
            "v8_12_prompt_truncation_check": True,
            "checked": False,
            "reason": "prompt_eval_count_unavailable",
            "prompt_chars": prompt_chars,
            "estimated_tokens": estimated_tokens,
            "prompt_eval_count": None,
            "shortfall_ratio": float(shortfall_ratio),
            "truncation_suspected": False,
        }

    threshold_tokens = int(
        estimated_tokens
        * float(shortfall_ratio)
    )
    truncation_suspected = bool(
        prompt_eval_count < threshold_tokens
    )

    return {
        "v8_12_prompt_truncation_check": True,
        "checked": True,
        "reason": "",
        "prompt_chars": prompt_chars,
        "estimated_tokens": estimated_tokens,
        "prompt_eval_count": prompt_eval_count,
        "shortfall_ratio": float(shortfall_ratio),
        "threshold_tokens": threshold_tokens,
        "truncation_suspected": truncation_suspected,
    }

@dataclass(frozen=True)
class CoreFactsPromptBuildResult:
    prompt_text: str
    prompt_record: dict[str, Any]
    blocking_flags: list[str] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CoreFactsParseResult:
    succeeded: bool
    facts: list[str]
    facts_text: str
    raw_text: str
    blocking_flags: list[str] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CoreFactsCommitResult:
    succeeded: bool
    commitment_id: str = ""
    fact_count: int = 0
    facts_text: str = ""
    superseded_commitment_ids: list[str] = field(default_factory=list)
    active_retrievable_after_write: bool = False
    commitment: Optional[Commitment] = None
    blocking_flags: list[str] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["commitment"] = (
            asdict(self.commitment)
            if self.commitment is not None
            else None
        )
        return payload


def _active_reasoning_commitments(
    commitments: list[Commitment],
) -> list[Commitment]:
    active: list[Commitment] = []

    for commitment in list(commitments or []):
        if _clean_text(getattr(commitment, "type_tag", "")) != "reasoning":
            continue

        if _clean_text(getattr(commitment, "superseded_by", "")):
            continue

        if not _clean_text(getattr(commitment, "text", "")):
            continue

        active.append(commitment)

    active.sort(
        key=lambda commitment: (
            int(getattr(commitment, "cycle", 0) or 0),
            _clean_text(getattr(commitment, "node_key", "")),
            _clean_text(getattr(commitment, "commitment_id", "")),
        )
    )

    return active


def _format_reasoning_commitment(
    commitment: Commitment,
    index: int,
) -> str:
    return f"""[REASONING COMMITMENT {index}]
{_clean_text(getattr(commitment, "text", ""))}""".rstrip()


def build_core_facts_extraction_prompt(
    *,
    artifact_objective: str,
    commitments: list[Commitment],
) -> CoreFactsPromptBuildResult:
    objective_text = _clean_text(artifact_objective)
    reasoning_commitments = _active_reasoning_commitments(commitments)
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if not objective_text:
        blocking_flags.append("v8_6_missing_artifact_objective")

    if not reasoning_commitments:
        blocking_flags.append(
            "v8_6_missing_active_reasoning_commitments"
        )

    reasoning_block = "\n\n".join(
        _format_reasoning_commitment(
            commitment,
            index,
        )
        for index, commitment in enumerate(
            reasoning_commitments,
            start=1,
        )
    ).strip()

    if not reasoning_block:
        reasoning_block = "[no active reasoning commitments available]"

    prompt_text = f"""=== CORE FACTS EXTRACTION ===
The following is everything the reasoning system established:

{reasoning_block}

The original objective was: {objective_text or '[missing objective]'}

TASK: Identify the small set of facts (aim for 5-8) that EVERY
section of the finished artifact must remain consistent about.

Include only concrete, checkable facts. Each fact must describe a
specific name, place, rule, relationship, constraint, or stated event
that a later section could either honor or visibly contradict.

The facts must preserve the original objective, including what the
artifact is supposed to be, its central subject or entities, and their
defining stable attributes.

Do NOT include thematic or interpretive statements such as
"balance versus domination," "sacrifice versus freedom," emotional
meaning, symbolism, lessons, themes, or abstract descriptions of what
the story represents. These are not factual anchors and will be
repeated into every section, causing the artifact to restate the same
idea instead of advancing.

Use this generic test for every proposed fact:
Could two different sections disagree about this in a way a reader
could directly point to? If not, it is thematic or interpretive rather
than concrete, so leave it out.

Return a bounded list with one fact per line.
Return only the facts list.
=== END CORE FACTS EXTRACTION ===""".strip()

    return CoreFactsPromptBuildResult(
        prompt_text=prompt_text,
        prompt_record={
            "v8_6_core_facts_extraction_prompt": True,
            "artifact_objective": objective_text,
            "reasoning_commitment_count": len(
                reasoning_commitments
            ),
            "reasoning_commitment_ids": [
                _clean_text(
                    getattr(commitment, "commitment_id", "")
                )
                for commitment in reasoning_commitments
            ],
            "reasoning_node_keys": [
                _clean_text(
                    getattr(commitment, "node_key", "")
                )
                for commitment in reasoning_commitments
            ],
            "retrieval_mode": "broad_active_reasoning_read",
            "uses_similarity_search": False,
            "aimed_fact_count_min": CORE_FACTS_AIMED_MIN_COUNT,
            "maximum_fact_count": CORE_FACTS_MAX_COUNT,
            "prompt_text_chars": len(prompt_text),
        },
        blocking_flags=blocking_flags,
        warning_flags=warning_flags,
    )


def _strip_fact_prefix(line: str) -> str:
    cleaned = _clean_text(line)

    if not cleaned:
        return ""

    bullet_match = re.match(
        r"^(?:[-*•]\s+|\d{1,2}[.)]\s+)(.+)$",
        cleaned,
    )

    if bullet_match is not None:
        cleaned = _clean_text(bullet_match.group(1))

    if cleaned.upper().startswith("FACT:"):
        cleaned = _clean_text(cleaned.split(":", 1)[1])

    return cleaned.strip().strip("`").strip()


def parse_core_facts_response(
    response_text: str,
) -> CoreFactsParseResult:
    raw_text = str(response_text or "")
    blocking_flags: list[str] = []
    warning_flags: list[str] = []
    facts: list[str] = []
    seen_facts: set[str] = set()

    if not raw_text.strip():
        return CoreFactsParseResult(
            succeeded=False,
            facts=[],
            facts_text="",
            raw_text=raw_text,
            blocking_flags=["v8_6_empty_core_facts_response"],
            warning_flags=[],
        )

    if (
        "<think>" in raw_text
        or "</think>" in raw_text
    ):
        return CoreFactsParseResult(
            succeeded=False,
            facts=[],
            facts_text="",
            raw_text=raw_text,
            blocking_flags=[
                "v8_12_think_block_in_core_facts_response"
            ],
            warning_flags=[],
        )

    for raw_line in raw_text.splitlines():
        line = _clean_text(raw_line)

        if not line:
            continue

        if line.startswith("```"):
            continue

        normalized_header = line.upper().strip().rstrip(":")

        if normalized_header in {
            "CORE FACTS",
            "CORE_FACTS",
            "CORE FACTS LIST",
            "CORE_FACTS LIST",
        }:
            continue

        if line.endswith(":"):
            warning_flags.append(
                "v8_12_core_facts_preamble_line_skipped"
            )
            continue

        fact = _strip_fact_prefix(line)

        if not fact:
            continue

        normalized_fact = " ".join(fact.casefold().split())

        if normalized_fact in seen_facts:
            warning_flags.append(
                "v8_6_duplicate_core_fact_removed"
            )
            continue

        if len(fact) > CORE_FACT_MAX_CHARS:
            blocking_flags.append(
                "v8_6_core_fact_exceeds_max_chars"
            )
            continue

        seen_facts.add(normalized_fact)
        facts.append(fact)

    if len(facts) < CORE_FACTS_MIN_COUNT:
        blocking_flags.append(
            "v8_6_core_facts_count_below_minimum"
        )

    if len(facts) > CORE_FACTS_MAX_COUNT:
        blocking_flags.append(
            "v8_6_core_facts_count_above_maximum"
        )

    if (
        facts
        and len(facts) < CORE_FACTS_AIMED_MIN_COUNT
        and not blocking_flags
    ):
        warning_flags.append(
            "v8_6_core_facts_count_below_aimed_range"
        )

    succeeded = not blocking_flags
    normalized_facts = facts if succeeded else []
    facts_text = (
        "\n".join(
            f"- {fact}"
            for fact in normalized_facts
        )
        if succeeded
        else ""
    )

    return CoreFactsParseResult(
        succeeded=succeeded,
        facts=normalized_facts,
        facts_text=facts_text,
        raw_text=raw_text,
        blocking_flags=blocking_flags,
        warning_flags=warning_flags,
    )


def get_core_facts(
    trunk_store: Any,
) -> Optional[Commitment]:
    if trunk_store is None:
        return None

    commitments = trunk_store.read_by_node_key(
        CORE_FACTS_SENTINEL_KEY
    )
    active_matches = [
        commitment
        for commitment in commitments
        if (
            _clean_text(
                getattr(commitment, "type_tag", "")
            )
            == CORE_FACTS_TYPE_TAG
            and not _clean_text(
                getattr(commitment, "superseded_by", "")
            )
        )
    ]

    if not active_matches:
        return None

    if len(active_matches) > 1:
        raise RuntimeError(
            "v8_6_multiple_active_core_facts_commitments"
        )

    return active_matches[0]


def write_core_facts_commitment(
    *,
    trunk_store: Any,
    facts_text: str,
    cycle: int,
    commitment_id_factory: Callable[[], str] | None = None,
) -> CoreFactsCommitResult:
    parsed = parse_core_facts_response(facts_text)

    if not parsed.succeeded:
        return CoreFactsCommitResult(
            succeeded=False,
            fact_count=0,
            facts_text="",
            blocking_flags=list(parsed.blocking_flags),
            warning_flags=list(parsed.warning_flags),
        )

    if trunk_store is None:
        return CoreFactsCommitResult(
            succeeded=False,
            fact_count=len(parsed.facts),
            facts_text=parsed.facts_text,
            blocking_flags=["v8_6_missing_trunk_store"],
            warning_flags=list(parsed.warning_flags),
        )

    superseding_writer = getattr(
        trunk_store,
        "write_commitment_superseding_active",
        None,
    )

    if not callable(superseding_writer):
        return CoreFactsCommitResult(
            succeeded=False,
            fact_count=len(parsed.facts),
            facts_text=parsed.facts_text,
            blocking_flags=[
                "v8_6_missing_atomic_supersession_writer"
            ],
            warning_flags=list(parsed.warning_flags),
        )

    factory = commitment_id_factory or (
        lambda: f"v8_6_core_facts_{uuid.uuid4().hex}"
    )
    commitment_id = (
        _clean_text(factory())
        or f"v8_6_core_facts_{uuid.uuid4().hex}"
    )

    commitment = Commitment(
        commitment_id=commitment_id,
        text=parsed.facts_text,
        node_key=CORE_FACTS_SENTINEL_KEY,
        depth=0,
        cycle=int(cycle or 0),
        type_tag=CORE_FACTS_TYPE_TAG,
        global_sequence_index=None,
        superseded_by=None,
        embedding=None,
    )

    try:
        superseded_ids = superseding_writer(
            commitment=commitment,
            active_node_key=CORE_FACTS_SENTINEL_KEY,
            active_type_tag=CORE_FACTS_TYPE_TAG,
        )
    except Exception as exc:
        return CoreFactsCommitResult(
            succeeded=False,
            commitment_id=commitment_id,
            fact_count=len(parsed.facts),
            facts_text=parsed.facts_text,
            commitment=commitment,
            blocking_flags=[
                f"v8_6_core_facts_write_failed:{exc}"
            ],
            warning_flags=list(parsed.warning_flags),
        )

    try:
        active = get_core_facts(trunk_store)
    except Exception as exc:
        return CoreFactsCommitResult(
            succeeded=False,
            commitment_id=commitment_id,
            fact_count=len(parsed.facts),
            facts_text=parsed.facts_text,
            superseded_commitment_ids=list(
                superseded_ids or []
            ),
            commitment=commitment,
            blocking_flags=[
                "v8_6_core_facts_retrieval_after_write_failed:"
                f"{exc}"
            ],
            warning_flags=list(parsed.warning_flags),
        )

    active_retrievable = bool(
        active is not None
        and _clean_text(
            getattr(active, "commitment_id", "")
        )
        == commitment_id
    )

    return CoreFactsCommitResult(
        succeeded=active_retrievable,
        commitment_id=commitment_id,
        fact_count=len(parsed.facts),
        facts_text=parsed.facts_text,
        superseded_commitment_ids=list(
            superseded_ids or []
        ),
        active_retrievable_after_write=active_retrievable,
        commitment=commitment,
        blocking_flags=(
            []
            if active_retrievable
            else [
                "v8_6_core_facts_not_retrievable_after_write"
            ]
        ),
        warning_flags=list(parsed.warning_flags),
    )


def detect_internal_identifier_leak(
    prose: str,
) -> list[str]:
    source_text = str(prose or "")
    matches: list[str] = []
    seen_matches: set[str] = set()

    for match in _INTERNAL_IDENTIFIER_PATTERN.finditer(
        source_text
    ):
        matched_text = match.group(0)

        if matched_text in seen_matches:
            continue

        seen_matches.add(matched_text)
        matches.append(matched_text)

    return matches