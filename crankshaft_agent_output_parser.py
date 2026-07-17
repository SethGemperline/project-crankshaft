from __future__ import annotations

import re

from dataclasses import asdict, dataclass, field
from typing import Any, Optional


# ============================================================
# PROJECT CRANKSHAFT V5.45.
# LIVE AGENT OUTPUT PARSER
# ============================================================
#
# Purpose:
# - Parse raw provider output before it can enter the backbone.
# - Extract labeled structured sections for interpretation, proposal,
#   and synthesis outputs.
# - Treat leaf execution as full-text output.
# - Detect empty, malformed, and prompt-echo output safely.
#
# Boundary:
# - Output parsing only.
# - No Ollama calls.
# - No provider bridge calls.
# - No live agent handler.
# - No ObjectiveTree structural mutation.
# - No RuntimeTopology mutation.
# - No RuntimeTask creation.
# - No trusted-state mutation.
# - No AJ integration.
# - No organic growth.


CRANKSHAFT_AGENT_OUTPUT_PARSER_VERSION = "v5_45_2_agent_output_parser"
CRANKSHAFT_PARSED_AGENT_OUTPUT_KIND = "crankshaft_parsed_agent_output"

CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS = "success"
CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_EMPTY = "empty"
CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED = "malformed"
CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_ECHO_DETECTED = "echo_detected"

CRANKSHAFT_AGENT_OUTPUT_STEP_LEAF_EXECUTION = "leaf_execution"
CRANKSHAFT_AGENT_OUTPUT_STEP_OBJECTIVE_INTERPRETATION = "objective_interpretation"
CRANKSHAFT_AGENT_OUTPUT_STEP_CHILD_PROPOSAL = "child_proposal"
CRANKSHAFT_AGENT_OUTPUT_STEP_ANSWER_SYNTHESIS = "answer_synthesis"

CRANKSHAFT_AGENT_OUTPUT_SECTION_INTERPRETATION = "INTERPRETATION"
CRANKSHAFT_AGENT_OUTPUT_SECTION_PROPOSAL = "PROPOSAL"
CRANKSHAFT_AGENT_OUTPUT_SECTION_SYNTHESIS = "SYNTHESIS"
CRANKSHAFT_AGENT_OUTPUT_SECTION_FULL_TEXT = "FULL_TEXT"

CRANKSHAFT_AGENT_OUTPUT_SECTION_CANON_FACTS = "CANON_FACTS"
CRANKSHAFT_AGENT_OUTPUT_CANON_FACT_PREFIX = "FACT:"

CRANKSHAFT_AGENT_OUTPUT_SECTION_RECONCILED_FACTS = (
    "RECONCILED_FACTS"
)

_STRUCTURED_STEP_TO_SECTION = {
    CRANKSHAFT_AGENT_OUTPUT_STEP_OBJECTIVE_INTERPRETATION: CRANKSHAFT_AGENT_OUTPUT_SECTION_INTERPRETATION,
    CRANKSHAFT_AGENT_OUTPUT_STEP_CHILD_PROPOSAL: CRANKSHAFT_AGENT_OUTPUT_SECTION_PROPOSAL,
    CRANKSHAFT_AGENT_OUTPUT_STEP_ANSWER_SYNTHESIS: CRANKSHAFT_AGENT_OUTPUT_SECTION_SYNTHESIS,
}

_ALLOWED_STEP_TYPES = {
    CRANKSHAFT_AGENT_OUTPUT_STEP_LEAF_EXECUTION,
    CRANKSHAFT_AGENT_OUTPUT_STEP_OBJECTIVE_INTERPRETATION,
    CRANKSHAFT_AGENT_OUTPUT_STEP_CHILD_PROPOSAL,
    CRANKSHAFT_AGENT_OUTPUT_STEP_ANSWER_SYNTHESIS,
}

_ALLOWED_PARSE_STATUSES = {
    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS,
    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_EMPTY,
    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED,
    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_ECHO_DETECTED,
}


@dataclass(frozen=True)
class CrankshaftParsedAgentOutput:
    version: str
    result_kind: str

    step_type: str
    parse_status: str
    parsed_text: str
    raw_text: str

    expected_section: str
    section_found: bool
    provider_result_status: str

    prompt_echo_detected: bool = False
    safe_for_backbone_candidate: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    # Protected boundaries.
    calls_provider_bridge: bool = False
    calls_live_provider: bool = False
    mutates_trusted_state: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    creates_runtime_tasks: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _provider_text(provider_result: Any) -> str:
    if provider_result is None:
        return ""

    for attr_name in ("text", "response_text", "output_text", "raw_output"):
        value = _clean_text(getattr(provider_result, attr_name, ""))
        if value:
            return value

    if isinstance(provider_result, dict):
        for key in ("text", "response_text", "output_text", "response", "raw_output"):
            value = _clean_text(provider_result.get(key))
            if value:
                return value

    return ""


def _provider_status(provider_result: Any) -> str:
    if provider_result is None:
        return ""

    status = _clean_text(getattr(provider_result, "status", ""))
    if status:
        return status

    if isinstance(provider_result, dict):
        return _clean_text(provider_result.get("status"))

    return ""


def _normalize_step_type(step_type: Any) -> str:
    cleaned = _clean_text(step_type).lower()

    if cleaned in _ALLOWED_STEP_TYPES:
        return cleaned

    return ""


def _expected_section_for_step(step_type: str) -> str:
    if step_type == CRANKSHAFT_AGENT_OUTPUT_STEP_LEAF_EXECUTION:
        return CRANKSHAFT_AGENT_OUTPUT_SECTION_FULL_TEXT

    return _STRUCTURED_STEP_TO_SECTION.get(step_type, "")


def _section_labels() -> list[str]:
    return [
        CRANKSHAFT_AGENT_OUTPUT_SECTION_INTERPRETATION,
        CRANKSHAFT_AGENT_OUTPUT_SECTION_PROPOSAL,
        CRANKSHAFT_AGENT_OUTPUT_SECTION_SYNTHESIS,
        CRANKSHAFT_AGENT_OUTPUT_SECTION_RECONCILED_FACTS,
    ]


def _find_labeled_section(raw_text: str, section_name: str) -> tuple[str, bool]:
    """
    Extract content after SECTION:.

    Stops at the next known all-caps V5.45 section label when present.
    Returns ("", False) when the requested label is missing.
    """

    cleaned_raw = str(raw_text or "")
    cleaned_section = _clean_text(section_name).upper()

    if not cleaned_raw or not cleaned_section:
        return "", False

    target_label = f"{cleaned_section}:"
    upper_raw = cleaned_raw.upper()
    start_index = upper_raw.find(target_label)

    if start_index < 0:
        return "", False

    content_start = start_index + len(target_label)
    content_end = len(cleaned_raw)

    for label in _section_labels():
        candidate = f"{label}:"
        if candidate == target_label:
            continue

        candidate_index = upper_raw.find(candidate, content_start)

        if candidate_index >= 0:
            content_end = min(content_end, candidate_index)

    return cleaned_raw[content_start:content_end].strip(), True


def _find_organic_child_proposal(raw_text: str) -> tuple[str, bool]:
    """
    V6.5: Accept PROPOSE_CHILD blocks as valid child-proposal output.

    This is still candidate material only. The parser does not mutate the
    ObjectiveTree; carryforward performs the guarded mutation later.
    """
    cleaned_raw = str(raw_text or "").strip()

    if not cleaned_raw:
        return "", False

    for line in cleaned_raw.splitlines():
        if line.strip().upper().startswith("PROPOSE_CHILD:"):
            return cleaned_raw, True

    return "", False

def _parse_leaf_execution_sections(
    raw_text: str,
) -> tuple[
    str,
    list[str],
    bool,
    list[str],
    list[str],
]:
    """
    V8.13: Separate optional leaf-created canon facts from
    the leaf's ordinary reasoning output.

    When no CANON_FACTS section exists, parsed reasoning
    remains byte-for-byte equivalent to the prior trimmed
    full-text behavior.

    Canon facts remain candidate material only. This parser
    does not write them to the trunk.
    """
    cleaned_raw = str(raw_text or "").strip()
    raw_lines = cleaned_raw.splitlines()
    canon_section_index: Optional[int] = None

    for index, raw_line in enumerate(raw_lines):
        if (
            raw_line.strip().upper()
            == (
                CRANKSHAFT_AGENT_OUTPUT_SECTION_CANON_FACTS
                + ":"
            )
        ):
            canon_section_index = index
            break

    if canon_section_index is None:
        return (
            cleaned_raw,
            [],
            False,
            [],
            [],
        )

    leaf_text = "\n".join(
        raw_lines[:canon_section_index]
    ).strip()
    candidate_facts: list[str] = []
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if not leaf_text:
        blocking_flags.append(
            "v8_13_leaf_reasoning_missing_before_canon_facts"
        )

    for raw_line in raw_lines[
        canon_section_index + 1:
    ]:
        line = raw_line.strip()

        if not line:
            continue

        if line.startswith("```"):
            continue

        if not line.upper().startswith(
            CRANKSHAFT_AGENT_OUTPUT_CANON_FACT_PREFIX
        ):
            blocking_flags.append(
                "v8_13_malformed_canon_facts_line"
            )
            continue

        fact_text = line.split(":", 1)[1].strip()

        if not fact_text:
            blocking_flags.append(
                "v8_13_empty_candidate_canon_fact"
            )
            continue

        candidate_facts.append(fact_text)

    if not candidate_facts and not blocking_flags:
        warning_flags.append(
            "v8_13_empty_canon_facts_section_ignored"
        )

    return (
        leaf_text,
        candidate_facts,
        True,
        warning_flags,
        blocking_flags,
    )

def _v8_13_expected_canon_aliases_from_prompt(
    prompt_text: str,
) -> tuple[list[str], list[str]]:
    """
    Read only the temporary F-number aliases exposed in the
    model-visible candidate-facts block.

    Real commitment ids are intentionally unavailable here.
    """
    aliases: list[str] = []
    blocking_flags: list[str] = []
    inside_candidate_block = False

    for raw_line in str(prompt_text or "").splitlines():
        line = raw_line.strip()

        if (
            line
            == "=== CANDIDATE FACTS FROM CHILDREN ==="
        ):
            inside_candidate_block = True
            continue

        if (
            line
            == "=== END CANDIDATE FACTS ==="
        ):
            inside_candidate_block = False
            break

        if not inside_candidate_block or not line:
            continue

        if not line.startswith("["):
            continue

        match = re.match(
            r"^\[(F[1-9][0-9]*)\](?:\s|$)",
            line,
            flags=re.IGNORECASE,
        )

        if match is None:
            blocking_flags.append(
                "v8_13_malformed_candidate_alias_in_prompt"
            )
            continue

        alias = match.group(1).upper()

        if alias in aliases:
            blocking_flags.append(
                "v8_13_duplicate_candidate_alias_in_prompt:"
                f"{alias}"
            )
            continue

        aliases.append(alias)

    for index, alias in enumerate(
        aliases,
        start=1,
    ):
        expected_alias = f"F{index}"

        if alias != expected_alias:
            blocking_flags.append(
                "v8_13_nonsequential_candidate_alias_in_prompt:"
                f"{alias}:expected_{expected_alias}"
            )

    return aliases, blocking_flags


def _v8_13_parse_alias_list(
    raw_value: str,
    *,
    field_name: str,
) -> tuple[list[str], list[str]]:
    aliases: list[str] = []
    blocking_flags: list[str] = []
    seen_aliases: set[str] = set()

    raw_parts = [
        part.strip()
        for part in str(raw_value or "").split(",")
    ]

    for raw_part in raw_parts:
        alias = raw_part.upper()

        if not alias:
            continue

        if re.fullmatch(
            r"F[1-9][0-9]*",
            alias,
        ) is None:
            blocking_flags.append(
                "v8_13_invalid_reconciliation_alias:"
                f"{field_name}:{raw_part}"
            )
            continue

        if alias in seen_aliases:
            blocking_flags.append(
                "v8_13_duplicate_alias_in_reconciliation_field:"
                f"{field_name}:{alias}"
            )
            continue

        seen_aliases.add(alias)
        aliases.append(alias)

    if not aliases:
        blocking_flags.append(
            "v8_13_empty_reconciliation_alias_list:"
            f"{field_name}"
        )

    return aliases, blocking_flags


def _parse_answer_synthesis_sections(
    *,
    raw_text: str,
    prompt_text: str,
) -> tuple[
    str,
    bool,
    list[dict[str, Any]],
    bool,
    list[str],
    list[str],
    dict[str, Any],
]:
    """
    V8.13: Separate ordinary synthesis prose from strict
    canon reconciliation records.

    Every candidate alias advertised in the prompt must be
    consumed by exactly one reconciliation record.
    """
    synthesis_text, synthesis_found = (
        _find_labeled_section(
            raw_text,
            CRANKSHAFT_AGENT_OUTPUT_SECTION_SYNTHESIS,
        )
    )
    reconciled_text, reconciled_section_found = (
        _find_labeled_section(
            raw_text,
            (
                CRANKSHAFT_AGENT_OUTPUT_SECTION_RECONCILED_FACTS
            ),
        )
    )
    (
        expected_aliases,
        prompt_alias_blockers,
    ) = _v8_13_expected_canon_aliases_from_prompt(
        prompt_text
    )

    expected_alias_set = set(expected_aliases)
    reconciliation_required = bool(
        expected_aliases
    )
    warning_flags: list[str] = []
    blocking_flags: list[str] = list(
        prompt_alias_blockers
    )
    records: list[dict[str, Any]] = []
    accounted_aliases: set[str] = set()
    unknown_aliases: set[str] = set()

    if (
        reconciliation_required
        and not reconciled_section_found
    ):
        blocking_flags.append(
            "v8_13_missing_reconciled_facts_section"
        )

    if (
        not reconciliation_required
        and reconciled_section_found
    ):
        blocking_flags.append(
            "v8_13_unexpected_reconciled_facts_section"
        )

    reconciliation_lines = [
        raw_line.strip()
        for raw_line in str(
            reconciled_text or ""
        ).splitlines()
        if (
            raw_line.strip()
            and not raw_line.strip().startswith("```")
        )
    ]

    if (
        reconciliation_required
        and reconciled_section_found
        and not reconciliation_lines
    ):
        blocking_flags.append(
            "v8_13_empty_reconciled_facts_section"
        )

    index = 0

    while index < len(reconciliation_lines):
        line = reconciliation_lines[index]
        upper_line = line.upper()

        resolution_form = ""
        fact_text = ""
        winning_alias = ""
        source_aliases: list[str] = []
        superseded_aliases: list[str] = []
        record_blockers: list[str] = []

        if upper_line.startswith("CARRY:"):
            resolution_form = "CARRY"
            raw_aliases = line.split(":", 1)[1]

            (
                carry_aliases,
                alias_blockers,
            ) = _v8_13_parse_alias_list(
                raw_aliases,
                field_name="CARRY",
            )
            record_blockers.extend(alias_blockers)

            if len(carry_aliases) != 1:
                record_blockers.append(
                    "v8_13_carry_requires_one_alias"
                )
            else:
                winning_alias = carry_aliases[0]
                source_aliases = [winning_alias]
                superseded_aliases = [
                    winning_alias
                ]

            index += 1

        elif upper_line.startswith("RESOLVE:"):
            resolution_form = "RESOLVE"
            raw_winner = line.split(":", 1)[1]

            (
                winner_aliases,
                alias_blockers,
            ) = _v8_13_parse_alias_list(
                raw_winner,
                field_name="RESOLVE",
            )
            record_blockers.extend(alias_blockers)

            if len(winner_aliases) != 1:
                record_blockers.append(
                    "v8_13_resolve_requires_one_winner"
                )
            else:
                winning_alias = winner_aliases[0]
                source_aliases = [winning_alias]

            if (
                index + 1
                >= len(reconciliation_lines)
                or not reconciliation_lines[
                    index + 1
                ].upper().startswith(
                    "SUPERSEDES:"
                )
            ):
                record_blockers.append(
                    "v8_13_resolve_missing_supersedes"
                )
                index += 1
            else:
                supersedes_line = (
                    reconciliation_lines[
                        index + 1
                    ]
                )
                (
                    superseded_aliases,
                    alias_blockers,
                ) = _v8_13_parse_alias_list(
                    supersedes_line.split(
                        ":",
                        1,
                    )[1],
                    field_name="RESOLVE_SUPERSEDES",
                )
                record_blockers.extend(
                    alias_blockers
                )
                index += 2

            if (
                winning_alias
                and winning_alias
                not in superseded_aliases
            ):
                record_blockers.append(
                    "v8_13_resolve_winner_not_superseded"
                )

            if len(superseded_aliases) < 2:
                record_blockers.append(
                    "v8_13_resolve_requires_loser"
                )

        elif upper_line.startswith("FACT:"):
            resolution_form = "FACT"
            fact_text = line.split(":", 1)[1].strip()

            if not fact_text:
                record_blockers.append(
                    "v8_13_reconciled_fact_empty_text"
                )

            if (
                index + 1
                >= len(reconciliation_lines)
                or not reconciliation_lines[
                    index + 1
                ].upper().startswith(
                    "SOURCE_IDS:"
                )
            ):
                record_blockers.append(
                    "v8_13_fact_missing_source_ids"
                )
                index += 1
            elif (
                index + 2
                >= len(reconciliation_lines)
                or not reconciliation_lines[
                    index + 2
                ].upper().startswith(
                    "SUPERSEDES:"
                )
            ):
                record_blockers.append(
                    "v8_13_fact_missing_supersedes"
                )
                index += 2
            else:
                source_line = reconciliation_lines[
                    index + 1
                ]
                supersedes_line = (
                    reconciliation_lines[
                        index + 2
                    ]
                )

                (
                    source_aliases,
                    source_blockers,
                ) = _v8_13_parse_alias_list(
                    source_line.split(
                        ":",
                        1,
                    )[1],
                    field_name="FACT_SOURCE_IDS",
                )
                (
                    superseded_aliases,
                    supersedes_blockers,
                ) = _v8_13_parse_alias_list(
                    supersedes_line.split(
                        ":",
                        1,
                    )[1],
                    field_name="FACT_SUPERSEDES",
                )
                record_blockers.extend(
                    source_blockers
                )
                record_blockers.extend(
                    supersedes_blockers
                )
                index += 3

            if not set(source_aliases).issubset(
                set(superseded_aliases)
            ):
                record_blockers.append(
                    "v8_13_fact_sources_not_subset_of_supersedes"
                )

        else:
            blocking_flags.append(
                "v8_13_malformed_reconciled_facts_line:"
                f"{line}"
            )
            index += 1
            continue

        all_referenced_aliases = set(
            source_aliases
        ) | set(
            superseded_aliases
        )

        if winning_alias:
            all_referenced_aliases.add(
                winning_alias
            )

        record_unknown_aliases = (
            all_referenced_aliases
            - expected_alias_set
        )
        unknown_aliases.update(
            record_unknown_aliases
        )

        if record_unknown_aliases:
            record_blockers.append(
                "v8_13_reconciliation_unknown_alias:"
                + ",".join(
                    sorted(record_unknown_aliases)
                )
            )

        record_accounted_aliases = set(
            superseded_aliases
        )
        repeated_across_records = (
            record_accounted_aliases
            & accounted_aliases
        )

        if repeated_across_records:
            record_blockers.append(
                "v8_13_alias_accounted_for_more_than_once:"
                + ",".join(
                    sorted(repeated_across_records)
                )
            )

        blocking_flags.extend(record_blockers)

        if not record_blockers:
            record = {
                "record_index": len(records) + 1,
                "resolution_form": resolution_form,
                "fact_text": fact_text,
                "winning_alias": winning_alias,
                "source_aliases": list(
                    source_aliases
                ),
                "superseded_aliases": list(
                    superseded_aliases
                ),
                "accounted_aliases": sorted(
                    record_accounted_aliases
                ),
            }
            records.append(record)
            accounted_aliases.update(
                record_accounted_aliases
            )

    unaccounted_aliases = (
        expected_alias_set
        - accounted_aliases
    )

    if unaccounted_aliases:
        blocking_flags.append(
            "v8_13_unaccounted_candidate_aliases:"
            + ",".join(
                sorted(unaccounted_aliases)
            )
        )

    metadata = {
        "v8_13_synthesis_canon_parse": True,
        "v8_13_reconciled_facts_required": (
            reconciliation_required
        ),
        "v8_13_reconciled_facts_section_present": (
            reconciled_section_found
        ),
        "v8_13_expected_canon_aliases": list(
            expected_aliases
        ),
        "v8_13_expected_canon_alias_count": len(
            expected_aliases
        ),
        "v8_13_reconciled_canon_records": list(
            records
        ),
        "v8_13_reconciled_canon_record_count": len(
            records
        ),
        "v8_13_accounted_canon_aliases": sorted(
            accounted_aliases
        ),
        "v8_13_unaccounted_canon_aliases": sorted(
            unaccounted_aliases
        ),
        "v8_13_unknown_canon_aliases": sorted(
            unknown_aliases
        ),
        "v8_13_reconciled_facts_removed_from_synthesis_text": (
            reconciled_section_found
        ),
        "v8_13_synthesis_text_chars": len(
            synthesis_text
        ),
    }

    return (
        synthesis_text,
        synthesis_found,
        records,
        reconciled_section_found,
        warning_flags,
        blocking_flags,
        metadata,
    )


def _looks_like_prompt_echo(

    *,
    raw_text: str,
    parsed_text: str,
    prompt_text: str = "",
) -> bool:
    raw = _clean_text(raw_text).lower()
    parsed = _clean_text(parsed_text).lower()
    prompt = _clean_text(prompt_text).lower()

    if not raw and not parsed:
        return False

    prompt_fragments = [
        "you are an agent working on a specific objective",
        "you are a leaf agent working on a specific task",
        "respond in exactly this format",
        "your objective:",
        "your parent objective:",
        "complete your task",
    ]

    if any(fragment in raw for fragment in prompt_fragments):
        return True

    if prompt and len(prompt) >= 40:
        parsed_compact = " ".join(parsed.split())
        prompt_compact = " ".join(prompt.split())

        if parsed_compact and parsed_compact in prompt_compact:
            return True

        if prompt_compact and prompt_compact in " ".join(raw.split()):
            return True

    return False


def _make_result(
    *,
    step_type: str,
    parse_status: str,
    parsed_text: str,
    raw_text: str,
    expected_section: str,
    section_found: bool,
    provider_result_status: str,
    prompt_echo_detected: bool = False,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> CrankshaftParsedAgentOutput:
    actual_blocking_flags = list(blocking_flags or [])
    safe_for_backbone_candidate = (
        parse_status == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
        and bool(_clean_text(parsed_text))
        and not actual_blocking_flags
        and not prompt_echo_detected
    )

    return CrankshaftParsedAgentOutput(
        version=CRANKSHAFT_AGENT_OUTPUT_PARSER_VERSION,
        result_kind=CRANKSHAFT_PARSED_AGENT_OUTPUT_KIND,
        step_type=step_type,
        parse_status=parse_status,
        parsed_text=_clean_text(parsed_text),
        raw_text=str(raw_text or ""),
        expected_section=expected_section,
        section_found=bool(section_found),
        provider_result_status=_clean_text(provider_result_status),
        prompt_echo_detected=bool(prompt_echo_detected),
        safe_for_backbone_candidate=safe_for_backbone_candidate,
        warning_flags=list(warning_flags or []),
        blocking_flags=actual_blocking_flags,
        metadata={
            "created_by": CRANKSHAFT_AGENT_OUTPUT_PARSER_VERSION,
            "raw_provider_text_is_not_trusted_state": True,
            "parser_is_backbone_safety_layer": True,
            "live_handler_deferred_to_v5_45_3": True,
            **dict(metadata or {}),
        },
        calls_provider_bridge=False,
        calls_live_provider=False,
        mutates_trusted_state=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        creates_runtime_tasks=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
    )


def parse_agent_output(
    *,
    provider_result: Any,
    step_type: str,
    prompt_text: str = "",
) -> CrankshaftParsedAgentOutput:
    """
    Parse provider output for one V5.45 live decision point.

    This function never raises intentionally. Unexpected internal failures are
    converted into a malformed parse result.
    """

    try:
        normalized_step_type = _normalize_step_type(step_type)
        raw_text = _provider_text(provider_result)
        provider_status = _provider_status(provider_result)

        if not normalized_step_type:
            return _make_result(
                step_type=_clean_text(step_type),
                parse_status=CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED,
                parsed_text="",
                raw_text=raw_text,
                expected_section="",
                section_found=False,
                provider_result_status=provider_status,
                blocking_flags=["unknown_agent_output_step_type"],
            )

        expected_section = _expected_section_for_step(normalized_step_type)

        if not _clean_text(raw_text):
            return _make_result(
                step_type=normalized_step_type,
                parse_status=CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_EMPTY,
                parsed_text="",
                raw_text=raw_text,
                expected_section=expected_section,
                section_found=False,
                provider_result_status=provider_status,
                blocking_flags=["empty_provider_output"],
            )

        if normalized_step_type == CRANKSHAFT_AGENT_OUTPUT_STEP_LEAF_EXECUTION:
            (
                parsed_text,
                candidate_canon_facts,
                canon_section_present,
                canon_warning_flags,
                canon_blocking_flags,
            ) = _parse_leaf_execution_sections(
                raw_text
            )

            canon_metadata = {
                "v8_13_leaf_canon_parse": True,
                "v8_13_canon_facts_section_present": (
                    canon_section_present
                ),
                "v8_13_candidate_canon_facts": list(
                    candidate_canon_facts
                ),
                "v8_13_candidate_canon_fact_count": len(
                    candidate_canon_facts
                ),
                "v8_13_canon_facts_removed_from_reasoning_text": (
                    canon_section_present
                ),
                "v8_13_leaf_reasoning_text_chars": len(
                    parsed_text
                ),
            }

            if canon_blocking_flags:
                return _make_result(
                    step_type=normalized_step_type,
                    parse_status=(
                        CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED
                    ),
                    parsed_text=parsed_text,
                    raw_text=raw_text,
                    expected_section=expected_section,
                    section_found=True,
                    provider_result_status=provider_status,
                    warning_flags=canon_warning_flags,
                    blocking_flags=canon_blocking_flags,
                    metadata=canon_metadata,
                )

            echo_detected = _looks_like_prompt_echo(
                raw_text=raw_text,
                parsed_text=parsed_text,
                prompt_text=prompt_text,
            )

            if echo_detected:
                return _make_result(
                    step_type=normalized_step_type,
                    parse_status=(
                        CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_ECHO_DETECTED
                    ),
                    parsed_text=parsed_text,
                    raw_text=raw_text,
                    expected_section=expected_section,
                    section_found=True,
                    provider_result_status=provider_status,
                    prompt_echo_detected=True,
                    warning_flags=canon_warning_flags,
                    blocking_flags=[
                        "provider_output_appears_to_echo_prompt"
                    ],
                    metadata=canon_metadata,
                )

            return _make_result(
                step_type=normalized_step_type,
                parse_status=(
                    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
                ),
                parsed_text=parsed_text,
                raw_text=raw_text,
                expected_section=expected_section,
                section_found=True,
                provider_result_status=provider_status,
                warning_flags=canon_warning_flags,
                metadata=canon_metadata,
            )

        if normalized_step_type == CRANKSHAFT_AGENT_OUTPUT_STEP_CHILD_PROPOSAL:
            organic_text, organic_found = _find_organic_child_proposal(raw_text)

            if organic_found:
                echo_detected = _looks_like_prompt_echo(
                    raw_text=raw_text,
                    parsed_text=organic_text,
                    prompt_text=prompt_text,
                )

                if echo_detected:
                    return _make_result(
                        step_type=normalized_step_type,
                        parse_status=CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_ECHO_DETECTED,
                        parsed_text=organic_text,
                        raw_text=raw_text,
                        expected_section=expected_section,
                        section_found=True,
                        provider_result_status=provider_status,
                        prompt_echo_detected=True,
                        blocking_flags=["provider_output_appears_to_echo_prompt"],
                        metadata={
                            "v6_5_organic_child_proposal_detected": True,
                        },
                    )

                return _make_result(
                    step_type=normalized_step_type,
                    parse_status=CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS,
                    parsed_text=organic_text,
                    raw_text=raw_text,
                    expected_section=expected_section,
                    section_found=True,
                    provider_result_status=provider_status,
                    metadata={
                        "v6_5_organic_child_proposal_detected": True,
                        "v6_5_propose_child_section_accepted": True,
                    },
                )
        if (
            normalized_step_type
            == CRANKSHAFT_AGENT_OUTPUT_STEP_ANSWER_SYNTHESIS
        ):
            (
                parsed_text,
                section_found,
                reconciled_records,
                reconciled_section_found,
                reconciliation_warning_flags,
                reconciliation_blocking_flags,
                reconciliation_metadata,
            ) = _parse_answer_synthesis_sections(
                raw_text=raw_text,
                prompt_text=prompt_text,
            )

            if not section_found:
                return _make_result(
                    step_type=normalized_step_type,
                    parse_status=(
                        CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED
                    ),
                    parsed_text="",
                    raw_text=raw_text,
                    expected_section=expected_section,
                    section_found=False,
                    provider_result_status=provider_status,
                    warning_flags=(
                        reconciliation_warning_flags
                    ),
                    blocking_flags=[
                        "missing_synthesis_section",
                        *reconciliation_blocking_flags,
                    ],
                    metadata=(
                        reconciliation_metadata
                    ),
                )

            if not _clean_text(parsed_text):
                return _make_result(
                    step_type=normalized_step_type,
                    parse_status=(
                        CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_EMPTY
                    ),
                    parsed_text="",
                    raw_text=raw_text,
                    expected_section=expected_section,
                    section_found=True,
                    provider_result_status=provider_status,
                    warning_flags=(
                        reconciliation_warning_flags
                    ),
                    blocking_flags=[
                        "empty_synthesis_section",
                        *reconciliation_blocking_flags,
                    ],
                    metadata=(
                        reconciliation_metadata
                    ),
                )

            if reconciliation_blocking_flags:
                return _make_result(
                    step_type=normalized_step_type,
                    parse_status=(
                        CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED
                    ),
                    parsed_text=parsed_text,
                    raw_text=raw_text,
                    expected_section=expected_section,
                    section_found=True,
                    provider_result_status=provider_status,
                    warning_flags=(
                        reconciliation_warning_flags
                    ),
                    blocking_flags=(
                        reconciliation_blocking_flags
                    ),
                    metadata=(
                        reconciliation_metadata
                    ),
                )

            echo_detected = _looks_like_prompt_echo(
                raw_text=raw_text,
                parsed_text=parsed_text,
                prompt_text=prompt_text,
            )

            # Answer synthesis is expected to overlap with
            # child material supplied in its prompt.
            if (
                echo_detected
                and section_found
                and _clean_text(parsed_text)
            ):
                echo_detected = False

            return _make_result(
                step_type=normalized_step_type,
                parse_status=(
                    CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS
                ),
                parsed_text=parsed_text,
                raw_text=raw_text,
                expected_section=expected_section,
                section_found=True,
                provider_result_status=provider_status,
                warning_flags=(
                    reconciliation_warning_flags
                ),
                metadata={
                    **reconciliation_metadata,
                    "v8_13_reconciled_canon_records": list(
                        reconciled_records
                    ),
                    "v8_13_reconciled_facts_section_present": (
                        reconciled_section_found
                    ),
                },
            )

        parsed_text, section_found = _find_labeled_section(raw_text, expected_section)

        if not section_found:
            return _make_result(
                step_type=normalized_step_type,
                parse_status=CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED,
                parsed_text="",
                raw_text=raw_text,
                expected_section=expected_section,
                section_found=False,
                provider_result_status=provider_status,
                blocking_flags=[f"missing_{expected_section.lower()}_section"],
            )

        if not _clean_text(parsed_text):
            return _make_result(
                step_type=normalized_step_type,
                parse_status=CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_EMPTY,
                parsed_text="",
                raw_text=raw_text,
                expected_section=expected_section,
                section_found=True,
                provider_result_status=provider_status,
                blocking_flags=[f"empty_{expected_section.lower()}_section"],
            )

        echo_detected = _looks_like_prompt_echo(
            raw_text=raw_text,
            parsed_text=parsed_text,
            prompt_text=prompt_text,
        )

        # V5.62.5: Answer synthesis is expected to reference child/leaf
        # inputs. If a SYNTHESIS section was found and has parsed content,
        # do not block solely because the synthesis overlaps with prompt
        # child_results text.
        if (
            echo_detected
            and normalized_step_type == CRANKSHAFT_AGENT_OUTPUT_STEP_ANSWER_SYNTHESIS
            and section_found
            and _clean_text(parsed_text)
        ):
            echo_detected = False

        if echo_detected:
            return _make_result(
                step_type=normalized_step_type,
                parse_status=CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_ECHO_DETECTED,
                parsed_text=parsed_text,
                raw_text=raw_text,
                expected_section=expected_section,
                section_found=True,
                provider_result_status=provider_status,
                prompt_echo_detected=True,
                blocking_flags=["provider_output_appears_to_echo_prompt"],
            )
        
        return _make_result(
            step_type=normalized_step_type,
            parse_status=CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS,
            parsed_text=parsed_text,
            raw_text=raw_text,
            expected_section=expected_section,
            section_found=True,
            provider_result_status=provider_status,
        )

    except Exception as exc:
        return _make_result(
            step_type=_clean_text(step_type),
            parse_status=CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_MALFORMED,
            parsed_text="",
            raw_text="",
            expected_section="",
            section_found=False,
            provider_result_status="",
            blocking_flags=["agent_output_parser_exception"],
            metadata={"exception_type": type(exc).__name__, "exception": str(exc)},
        )


def validate_parsed_agent_output(
    parsed_output: Optional[CrankshaftParsedAgentOutput],
) -> list[str]:
    blockers: list[str] = []

    if parsed_output is None:
        return ["missing_parsed_agent_output"]

    if parsed_output.version != CRANKSHAFT_AGENT_OUTPUT_PARSER_VERSION:
        blockers.append("invalid_parsed_agent_output_version")

    if parsed_output.result_kind != CRANKSHAFT_PARSED_AGENT_OUTPUT_KIND:
        blockers.append("invalid_parsed_agent_output_kind")

    if parsed_output.step_type not in _ALLOWED_STEP_TYPES:
        blockers.append("invalid_parsed_agent_output_step_type")

    if parsed_output.parse_status not in _ALLOWED_PARSE_STATUSES:
        blockers.append("invalid_parsed_agent_output_parse_status")

    if not _clean_text(parsed_output.expected_section):
        blockers.append("missing_parsed_agent_output_expected_section")

    if parsed_output.parse_status == CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS:
        if not _clean_text(parsed_output.parsed_text):
            blockers.append("successful_parse_missing_parsed_text")

        if not parsed_output.safe_for_backbone_candidate:
            blockers.append("successful_parse_not_marked_safe_for_candidate")

    if parsed_output.parse_status != CRANKSHAFT_AGENT_OUTPUT_PARSE_STATUS_SUCCESS:
        if parsed_output.safe_for_backbone_candidate:
            blockers.append("failed_parse_marked_safe_for_candidate")

    if parsed_output.calls_provider_bridge:
        blockers.append("output_parser_may_not_call_provider_bridge")

    if parsed_output.calls_live_provider:
        blockers.append("output_parser_may_not_call_live_provider")

    forbidden_true_flags = {
        "mutates_trusted_state": parsed_output.mutates_trusted_state,
        "mutates_runtime_topology": parsed_output.mutates_runtime_topology,
        "mutates_objective_tree_structure": parsed_output.mutates_objective_tree_structure,
        "creates_runtime_tasks": parsed_output.creates_runtime_tasks,
        "routes_or_controls_judgment": parsed_output.routes_or_controls_judgment,
        "organic_growth_enabled": parsed_output.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"output_parser_may_not_{flag_name}")

    blockers.extend(parsed_output.blocking_flags)

    return blockers