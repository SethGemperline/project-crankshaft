from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_provider_budget_trace import (
    ObjectiveAgentProviderBudgetTrace,
    build_provider_budget_trace,
    validate_provider_budget_trace,
)
from objective_agent_provider_modes import (
    ObjectiveAgentProviderModeConfig,
    validate_provider_mode_config,
)
from objective_agent_provider_probe import (
    OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_KIND,
    OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION,
    ObjectiveAgentProviderProbeReport,
    ObjectiveAgentProviderProbeRequest,
    validate_provider_probe_report,
    validate_provider_probe_request,
)
from objective_agent_provider_prompt_snapshot import (
    ObjectiveAgentProviderPromptSnapshot,
    validate_provider_prompt_snapshot,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
    ObjectiveAgentProviderResult,
    make_provider_success_result,
    validate_provider_result,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
    ObjectiveAgentProviderSafetyMapping,
    map_provider_result_to_safety,
    validate_provider_safety_mapping,
)


# ============================================================
# PROJECT CRANKSHAFT V5.30.2
# DETERMINISTIC PROVIDER PROBE FIXTURE
# ============================================================
#
# What this module does:
# - Executes a deterministic provider probe fixture through the V5.30.1
#   provider probe report shape.
# - Converts fixture text/payload into a ProviderResult success envelope.
# - Maps the ProviderResult through provider safety mapping.
# - Builds a provider budget trace.
# - Returns an inspectable ProviderProbeReport.
#
# Boundary:
# - Deterministic fixture only.
# - Does not call live Ollama/provider.
# - Does not execute runtime steps.
# - Does not scan, plan, or run the runtime loop.
# - Does not mutate ObjectiveAgent state.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.
# - Does not make provider output trusted state by default.


OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_VERSION = (
    "v5_30_2_deterministic_provider_probe_fixture"
)

OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_KIND = (
    "objective_agent_deterministic_provider_probe_fixture"
)

OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_STATUS_COMPLETED = (
    "deterministic_provider_probe_completed"
)
OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_STATUS_BLOCKED = (
    "deterministic_provider_probe_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentDeterministicProviderProbeFixture:
    fixture_id: str
    fixture_text: str

    structured_payload: dict[str, Any] = field(default_factory=dict)
    raw_output: str = ""
    elapsed_ms: int = 0

    validation_passed: bool = True
    trusted_state_update_allowed: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentDeterministicProviderProbeValidation:
    version: str
    is_valid: bool

    object_id: str = ""
    provider_mode: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def make_deterministic_provider_probe_fixture(
    *,
    fixture_id: str,
    fixture_text: str,
    structured_payload: Optional[dict[str, Any]] = None,
    raw_output: str = "",
    elapsed_ms: int = 0,
    validation_passed: bool = True,
    trusted_state_update_allowed: bool = False,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentDeterministicProviderProbeFixture:
    return ObjectiveAgentDeterministicProviderProbeFixture(
        fixture_id=_clean_text(fixture_id) or "deterministic_provider_probe_fixture",
        fixture_text=_clean_text(fixture_text),
        structured_payload=dict(structured_payload or {}),
        raw_output=str(raw_output or ""),
        elapsed_ms=max(0, int(elapsed_ms or 0)),
        validation_passed=bool(validation_passed),
        trusted_state_update_allowed=bool(trusted_state_update_allowed),
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags or []),
        metadata=dict(metadata or {}),
    )


def validate_deterministic_provider_probe_fixture(
    fixture: Optional[ObjectiveAgentDeterministicProviderProbeFixture],
) -> ObjectiveAgentDeterministicProviderProbeValidation:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if fixture is None:
        return ObjectiveAgentDeterministicProviderProbeValidation(
            version=OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_VERSION,
            is_valid=False,
            blocking_flags=["missing_deterministic_provider_probe_fixture"],
        )

    if not _clean_text(fixture.fixture_id):
        blocking_flags.append("missing_deterministic_provider_probe_fixture_id")

    if not _clean_text(fixture.fixture_text) and not fixture.structured_payload:
        blocking_flags.append("deterministic_provider_probe_fixture_missing_output")

    if fixture.elapsed_ms < 0:
        blocking_flags.append("deterministic_provider_probe_elapsed_ms_must_not_be_negative")

    merged_warning_flags = [
        *warning_flags,
        *list(fixture.warning_flags),
    ]

    merged_blocking_flags = [
        *blocking_flags,
        *list(fixture.blocking_flags),
    ]

    return ObjectiveAgentDeterministicProviderProbeValidation(
        version=OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_VERSION,
        is_valid=not merged_blocking_flags,
        object_id=fixture.fixture_id,
        provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
    )


def build_deterministic_provider_probe_report(
    *,
    report_id: str,
    request: ObjectiveAgentProviderProbeRequest,
    provider_mode_config: ObjectiveAgentProviderModeConfig,
    prompt_snapshot: ObjectiveAgentProviderPromptSnapshot,
    fixture: ObjectiveAgentDeterministicProviderProbeFixture,
) -> ObjectiveAgentProviderProbeReport:
    request_validation = validate_provider_probe_request(request)
    config_validation = validate_provider_mode_config(provider_mode_config)
    prompt_validation = validate_provider_prompt_snapshot(prompt_snapshot)
    fixture_validation = validate_deterministic_provider_probe_fixture(fixture)

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    warning_flags.extend(
        f"request:{flag}"
        for flag in request_validation.warning_flags
    )
    blocking_flags.extend(
        f"request:{flag}"
        for flag in request_validation.blocking_flags
    )

    warning_flags.extend(
        f"provider_mode:{flag}"
        for flag in config_validation.warning_flags
    )
    blocking_flags.extend(
        f"provider_mode:{flag}"
        for flag in config_validation.blocking_flags
    )

    warning_flags.extend(
        f"prompt_snapshot:{flag}"
        for flag in prompt_validation.warning_flags
    )
    blocking_flags.extend(
        f"prompt_snapshot:{flag}"
        for flag in prompt_validation.blocking_flags
    )

    warning_flags.extend(
        f"fixture:{flag}"
        for flag in fixture_validation.warning_flags
    )
    blocking_flags.extend(
        f"fixture:{flag}"
        for flag in fixture_validation.blocking_flags
    )

    if request.provider_mode != OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC:
        blocking_flags.append("deterministic_provider_probe_requires_deterministic_mode")

    if not request.ready_for_deterministic_probe:
        blocking_flags.append("deterministic_provider_probe_request_not_ready")

    if request.calls_live_provider or request.live_provider_allowed:
        blocking_flags.append("deterministic_provider_probe_may_not_use_live_provider")

    if blocking_flags:
        provider_result = make_provider_success_result(
            result_id=f"{request.request_id}_deterministic_provider_blocked_result",
            provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
            provider_name=request.provider_name,
            model_name=request.model_name,
            prompt_ref=request.prompt_ref,
            output_ref=request.output_ref,
            text="",
            structured_payload={},
            raw_output="",
            elapsed_ms=0,
            validation_passed=False,
            trusted_state_update_allowed=False,
            provider_was_called=False,
            warning_flags=warning_flags,
            metadata={
                "deterministic_probe_blocked": True,
                "fixture_id": fixture.fixture_id,
            },
        )
    else:
        provider_result = make_provider_success_result(
            result_id=f"{request.request_id}_deterministic_provider_result",
            provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
            provider_name=request.provider_name,
            model_name=request.model_name,
            prompt_ref=request.prompt_ref,
            output_ref=request.output_ref,
            text=fixture.fixture_text,
            structured_payload=fixture.structured_payload,
            raw_output=fixture.raw_output or fixture.fixture_text,
            elapsed_ms=fixture.elapsed_ms,
            validation_passed=fixture.validation_passed,
            trusted_state_update_allowed=fixture.trusted_state_update_allowed,
            provider_was_called=False,
            warning_flags=fixture.warning_flags,
            metadata={
                "fixture_id": fixture.fixture_id,
                **dict(fixture.metadata),
            },
        )

    safety_mapping = map_provider_result_to_safety(
        provider_result=provider_result,
        mapping_id=f"{request.request_id}_deterministic_provider_safety",
        metadata={
            "provider_probe_request_id": request.request_id,
            "deterministic_fixture_id": fixture.fixture_id,
        },
    )

    budget_trace = build_provider_budget_trace(
        trace_id=f"{request.request_id}_deterministic_provider_budget_trace",
        provider_mode_config=provider_mode_config,
        prompt_snapshot=prompt_snapshot,
        provider_result=provider_result,
        provider_safety_mapping=safety_mapping,
        prompt_ref=request.prompt_ref,
        output_ref=request.output_ref,
        metadata={
            "provider_probe_request_id": request.request_id,
            "provider_probe_report_id": report_id,
            "deterministic_fixture_id": fixture.fixture_id,
        },
    )

    result_validation = validate_provider_result(provider_result)
    safety_validation = validate_provider_safety_mapping(safety_mapping)
    budget_validation = validate_provider_budget_trace(budget_trace)

    warning_flags.extend(
        f"provider_result:{flag}"
        for flag in result_validation.warning_flags
    )
    blocking_flags.extend(
        f"provider_result:{flag}"
        for flag in result_validation.blocking_flags
    )

    warning_flags.extend(
        f"provider_safety:{flag}"
        for flag in safety_validation.warning_flags
    )
    blocking_flags.extend(
        f"provider_safety:{flag}"
        for flag in safety_validation.blocking_flags
    )

    warning_flags.extend(
        f"provider_budget_trace:{flag}"
        for flag in budget_validation.warning_flags
    )
    blocking_flags.extend(
        f"provider_budget_trace:{flag}"
        for flag in budget_validation.blocking_flags
    )

    completed = bool(
        not blocking_flags
        and provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
        and safety_mapping.safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
        and safety_mapping.safe_to_continue
        and not provider_result.provider_was_called
    )

    return ObjectiveAgentProviderProbeReport(
        version=OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION,
        completed=completed,
        report_id=_clean_text(report_id) or "deterministic_provider_probe_report",
        report_kind=OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_KIND,
        status=(
            OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_STATUS_COMPLETED
            if completed
            else OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_STATUS_BLOCKED
        ),
        request_id=request.request_id,
        provider_mode=request.provider_mode,
        provider_name=request.provider_name,
        model_name=request.model_name,
        provider_result=provider_result,
        provider_safety_mapping=safety_mapping,
        provider_budget_trace=budget_trace,
        provider_result_id=provider_result.result_id,
        provider_result_status=provider_result.status,
        provider_safety_reason=safety_mapping.safety_reason,
        runtime_stop_reason=safety_mapping.runtime_stop_reason,
        safe_to_continue=safety_mapping.safe_to_continue,
        should_stop_runtime=safety_mapping.should_stop_runtime,
        should_block_trusted_state=safety_mapping.should_block_trusted_state,
        retryable=safety_mapping.retryable,
        provider_was_called=False,
        provider_disabled=False,
        uses_provider_result_envelope=True,
        maps_provider_safety=True,
        builds_budget_trace=True,
        provider_neutral_probe=True,
        calls_live_provider=False,
        executes_runtime_step=False,
        scans_runtime_state=False,
        plans_runtime_step=False,
        runs_runtime_loop=False,
        mutates_trusted_state=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "Deterministic provider probe fixture completed without live provider call."
            if completed
            else "Deterministic provider probe fixture was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "deterministic_fixture_id": fixture.fixture_id,
            "trusted_state_update_allowed": provider_result.trusted_state_update_allowed,
        },
    )


def validate_deterministic_provider_probe_report(
    report: Optional[ObjectiveAgentProviderProbeReport],
) -> ObjectiveAgentDeterministicProviderProbeValidation:
    base_validation = validate_provider_probe_report(report)

    blocking_flags = list(base_validation.blocking_flags)
    warning_flags = list(base_validation.warning_flags)

    if report is None:
        return ObjectiveAgentDeterministicProviderProbeValidation(
            version=OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_VERSION,
            is_valid=False,
            blocking_flags=["missing_deterministic_provider_probe_report"],
        )

    if report.provider_mode != OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC:
        blocking_flags.append("deterministic_provider_probe_report_requires_deterministic_mode")

    if report.provider_was_called:
        blocking_flags.append("deterministic_provider_probe_report_may_not_call_provider")

    if report.calls_live_provider:
        blocking_flags.append("deterministic_provider_probe_report_may_not_call_live_provider")

    if report.mutates_trusted_state:
        blocking_flags.append("deterministic_provider_probe_report_may_not_mutate_trusted_state")

    merged_blocking_flags = [
        *blocking_flags,
        *list(report.blocking_flags),
    ]

    merged_warning_flags = [
        *warning_flags,
        *list(report.warning_flags),
    ]

    return ObjectiveAgentDeterministicProviderProbeValidation(
        version=OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_VERSION,
        is_valid=not merged_blocking_flags,
        object_id=report.report_id,
        provider_mode=report.provider_mode,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
    )


def objective_agent_deterministic_provider_probe_boundary_summary() -> list[str]:
    return [
        "V5.30.2 defines deterministic provider probe fixture execution.",
        "It requires a V5.30.1 provider probe request in deterministic mode.",
        "It converts fixture text and payload into a ProviderResult success envelope.",
        "It maps the fixture ProviderResult through provider safety mapping.",
        "It builds a provider budget trace for the deterministic fixture probe.",
        "It keeps provider_was_called false.",
        "It keeps calls_live_provider false.",
        "It does not execute runtime steps.",
        "It does not scan, plan, or run the runtime loop.",
        "It does not mutate ObjectiveAgent state.",
        "It does not mutate ObjectiveTree structure.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not route or control Artificial Judgment.",
        "It does not enable organic growth.",
        "It does not make provider output trusted state by default.",
    ]