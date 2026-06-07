from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_deterministic_provider_probe import (
    OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_STATUS_COMPLETED,
    OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_VERSION,
    build_deterministic_provider_probe_report,
    make_deterministic_provider_probe_fixture,
    validate_deterministic_provider_probe_report,
)
from objective_agent_disabled_provider_probe_safety import (
    OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_STATUS_PASSED,
    OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_VERSION,
    run_disabled_provider_probe_safety_proof,
)
from objective_agent_ollama_provider_probe import (
    OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_STATUS_BLOCKED,
    OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_STATUS_COMPLETED,
    OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_VERSION,
    make_ollama_provider_probe_adapter_config,
    run_ollama_provider_probe_with_transport,
    validate_ollama_provider_probe_report,
)
from objective_agent_provider_modes import (
    make_deterministic_provider_mode_config,
    make_live_ollama_provider_mode_config,
)
from objective_agent_provider_probe import (
    OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION,
    build_provider_probe_request,
)
from objective_agent_provider_probe_trace_matrix import (
    OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_MATRIX_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_MATRIX_VERSION,
    run_provider_probe_trace_matrix,
)
from objective_agent_provider_prompt_snapshot import (
    build_provider_prompt_snapshot,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT,
)
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED,
)


# ============================================================
# PROJECT CRANKSHAFT V5.30.6
# PROVIDER PROBE BOUNDARY FREEZE
# ============================================================
#
# What this module does:
# - Freezes the V5.30 smoke-safe provider probe boundary.
# - Confirms the provider probe request/report contract exists.
# - Confirms deterministic fixture probe succeeds without live provider calls.
# - Confirms disabled provider probe safely maps to provider_disabled stop.
# - Confirms Ollama-shaped injected-transport probe can report fake success.
# - Confirms Ollama-shaped injected-transport probe can report fake timeout.
# - Confirms provider probe trace matrix passes across all smoke-safe outcomes.
#
# Boundary:
# - Freeze/report validation only.
# - Does not call real Ollama/provider/network.
# - Does not execute runtime steps.
# - Does not scan, plan, or run the runtime loop.
# - Does not mutate ObjectiveAgent state.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.
# - Does not make provider output trusted state by default.


OBJECTIVE_AGENT_V5_30_PROVIDER_PROBE_FREEZE_VERSION = (
    "v5_30_6_provider_probe_boundary_freeze"
)

OBJECTIVE_AGENT_V5_30_PROVIDER_PROBE_FREEZE_KIND = (
    "objective_agent_v5_30_provider_probe_boundary_freeze"
)

OBJECTIVE_AGENT_V5_30_PROVIDER_PROBE_FREEZE_STATUS_PASSED = (
    "v5_30_provider_probe_freeze_passed"
)
OBJECTIVE_AGENT_V5_30_PROVIDER_PROBE_FREEZE_STATUS_BLOCKED = (
    "v5_30_provider_probe_freeze_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentV530ProviderProbeFreezeModuleRecord:
    slice_label: str
    module_name: str
    version: str
    purpose: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV530ProviderProbeFreezeReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    module_inventory_count: int = 0
    module_records: list[ObjectiveAgentV530ProviderProbeFreezeModuleRecord] = field(
        default_factory=list
    )

    disabled_probe_passed: bool = False
    disabled_provider_mode: str = ""
    disabled_provider_result_status: str = ""
    disabled_provider_safety_reason: str = ""
    disabled_runtime_stop_reason: str = ""

    deterministic_probe_valid: bool = False
    deterministic_probe_completed: bool = False
    deterministic_provider_result_status: str = ""
    deterministic_safety_reason: str = ""
    deterministic_provider_was_called: bool = False

    ollama_fake_success_valid: bool = False
    ollama_fake_success_completed: bool = False
    ollama_fake_success_provider_result_status: str = ""
    ollama_fake_success_safety_reason: str = ""
    ollama_fake_success_provider_was_called: bool = False

    ollama_fake_timeout_valid: bool = False
    ollama_fake_timeout_completed: bool = False
    ollama_fake_timeout_provider_result_status: str = ""
    ollama_fake_timeout_safety_reason: str = ""
    ollama_fake_timeout_runtime_stop_reason: str = ""
    ollama_fake_timeout_retryable: bool = False

    trace_matrix_passed: bool = False
    trace_matrix_record_count: int = 0
    trace_matrix_successful_continue_count: int = 0
    trace_matrix_safe_stop_count: int = 0
    trace_matrix_trusted_state_block_count: int = 0
    trace_matrix_provider_called_count: int = 0
    trace_matrix_real_provider_call_count: int = 0
    trace_matrix_live_network_call_count: int = 0
    trace_matrix_retryable_count: int = 0

    # V5.30 intended behavior.
    freezes_provider_probe_contract: bool = True
    freezes_deterministic_provider_probe: bool = True
    freezes_disabled_provider_probe_safety: bool = True
    freezes_ollama_probe_adapter: bool = True
    freezes_provider_probe_trace_matrix: bool = True

    supports_disabled_safe_stop: bool = True
    supports_deterministic_fixture_success: bool = True
    supports_ollama_fake_success: bool = True
    supports_ollama_fake_timeout: bool = True

    uses_provider_result_envelopes: bool = True
    maps_provider_safety: bool = True
    builds_budget_traces: bool = True
    smoke_safe_without_real_provider: bool = True
    provider_neutral_probe_layer: bool = True

    # Protected boundaries.
    calls_real_provider: bool = False
    calls_live_network: bool = False
    executes_runtime_step: bool = False
    scans_runtime_state: bool = False
    plans_runtime_step: bool = False
    runs_runtime_loop: bool = False

    mutates_trusted_state: bool = False
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["module_records"] = [
            record.to_dict()
            for record in self.module_records
        ]
        return payload


def build_objective_agent_v5_30_provider_probe_module_inventory() -> list[
    ObjectiveAgentV530ProviderProbeFreezeModuleRecord
]:
    return [
        ObjectiveAgentV530ProviderProbeFreezeModuleRecord(
            slice_label="V5.30.1",
            module_name="objective_agent_provider_probe.py",
            version=OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION,
            purpose="Defines provider-neutral probe request/report contract.",
        ),
        ObjectiveAgentV530ProviderProbeFreezeModuleRecord(
            slice_label="V5.30.2",
            module_name="objective_agent_deterministic_provider_probe.py",
            version=OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_VERSION,
            purpose="Runs deterministic fixture output through ProviderResult, safety mapping, and budget trace.",
        ),
        ObjectiveAgentV530ProviderProbeFreezeModuleRecord(
            slice_label="V5.30.3",
            module_name="objective_agent_disabled_provider_probe_safety.py",
            version=OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_VERSION,
            purpose="Proves provider_disabled maps to safe stop without provider calls.",
        ),
        ObjectiveAgentV530ProviderProbeFreezeModuleRecord(
            slice_label="V5.30.4",
            module_name="objective_agent_ollama_provider_probe.py",
            version=OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_VERSION,
            purpose="Defines Ollama-shaped provider probe adapter using injected transport.",
        ),
        ObjectiveAgentV530ProviderProbeFreezeModuleRecord(
            slice_label="V5.30.5",
            module_name="objective_agent_provider_probe_trace_matrix.py",
            version=OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_MATRIX_VERSION,
            purpose="Traces disabled, deterministic, fake Ollama success, and fake Ollama timeout outcomes.",
        ),
    ]


def objective_agent_v5_30_provider_probe_freeze_boundary_summary() -> list[str]:
    return [
        "V5.30.6 freezes the smoke-safe provider probe boundary.",
        "It confirms the provider probe request/report contract exists.",
        "It confirms deterministic fixture provider probe succeeds without a live provider call.",
        "It confirms disabled provider probe maps to provider_disabled safe stop.",
        "It confirms Ollama-shaped fake transport success maps through ProviderResult, safety, and budget trace.",
        "It confirms Ollama-shaped fake transport timeout maps to retryable blocked stop.",
        "It confirms the provider probe trace matrix passes across all smoke-safe outcomes.",
        "It confirms ProviderResult envelopes are used for provider probe outcomes.",
        "It confirms provider safety mapping is used for provider probe outcomes.",
        "It confirms provider budget traces are built for provider probe outcomes.",
        "It remains provider-neutral and smoke-safe without a real provider.",
        "It does not call real Ollama/provider/network.",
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


def _build_deterministic_freeze_probe():
    config = make_deterministic_provider_mode_config(
        config_id="v5_30_6_deterministic_provider_mode_config",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        max_output_chars=2500,
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_30_6_deterministic_prompt_snapshot",
        prompt_text=(
            "You are answering as Character System. Produce a deterministic "
            "fixture provider probe answer."
        ),
        prompt_purpose="V5.30.6 deterministic freeze probe prompt.",
        provider_mode_config=config,
        objective_tree_id="objective_tree_novel_demo",
        node_id="character_system_node",
        node_label="Character System",
        node_depth=2,
        node_path=[
            "root_novel",
            "story_outline_node",
            "character_system_node",
        ],
        node_path_labels=[
            "Novel Project",
            "Story Outline",
            "Character System",
        ],
        context_summary="Deterministic freeze probe context.",
        constraints_summary="Stay within Character System scope.",
        expected_output_shape="Plain text fixture answer.",
        validation_contract_ref="v5_30_6_deterministic_validation_ref",
        trace_id="trace_v5_30_6_deterministic",
        runtime_step_id="runtime_step_answer_uphill",
        loop_id="loop_v5_30_6_provider_probe_freeze",
    )

    request = build_provider_probe_request(
        request_id="v5_30_6_deterministic_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    fixture = make_deterministic_provider_probe_fixture(
        fixture_id="v5_30_6_deterministic_fixture",
        fixture_text="Deterministic freeze probe answer.",
        structured_payload={
            "answer": "Deterministic freeze probe answer.",
            "scope": "Character System",
        },
        raw_output="Deterministic freeze probe answer.",
        elapsed_ms=2,
        validation_passed=True,
        trusted_state_update_allowed=False,
    )

    report = build_deterministic_provider_probe_report(
        report_id="v5_30_6_deterministic_probe_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        fixture=fixture,
    )

    validation = validate_deterministic_provider_probe_report(report)

    return report, validation


def _build_ollama_freeze_probe_reports():
    config = make_live_ollama_provider_mode_config(
        config_id="v5_30_6_live_ollama_provider_mode_config",
        model_name="llama_fixture",
        max_provider_calls_per_step=1,
        max_provider_calls_per_loop=1,
        timeout_ms=15000,
        max_output_chars=1200,
        explicit_live_opt_in=True,
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_30_6_ollama_prompt_snapshot",
        prompt_text=(
            "You are answering as Character System. Produce an Ollama-shaped "
            "provider probe answer through injected transport."
        ),
        prompt_purpose="V5.30.6 Ollama-shaped freeze probe prompt.",
        provider_mode_config=config,
        objective_tree_id="objective_tree_novel_demo",
        node_id="character_system_node",
        node_label="Character System",
        node_depth=2,
        node_path=[
            "root_novel",
            "story_outline_node",
            "character_system_node",
        ],
        node_path_labels=[
            "Novel Project",
            "Story Outline",
            "Character System",
        ],
        context_summary="Ollama-shaped freeze probe context.",
        constraints_summary="Stay within Character System scope.",
        expected_output_shape="Plain text fake transport answer.",
        validation_contract_ref="v5_30_6_ollama_validation_ref",
        trace_id="trace_v5_30_6_ollama",
        runtime_step_id="runtime_step_answer_uphill",
        loop_id="loop_v5_30_6_provider_probe_freeze",
    )

    request = build_provider_probe_request(
        request_id="v5_30_6_ollama_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        live_probe_opt_in=True,
    )

    adapter_config = make_ollama_provider_probe_adapter_config(
        config_id="v5_30_6_ollama_adapter_config",
        model_name="llama_fixture",
        timeout_ms=15000,
        max_output_chars=1200,
        explicit_live_opt_in=True,
    )

    def fake_success_transport(payload: dict[str, Any]) -> dict[str, Any]:
        return {
            "status": OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
            "text": "Fake Ollama freeze success answer.",
            "raw_output": "Fake Ollama freeze success answer.",
            "elapsed_ms": 9,
            "validation_passed": True,
            "trusted_state_update_allowed": False,
            "fake_transport": True,
        }

    def fake_timeout_transport(payload: dict[str, Any]) -> dict[str, Any]:
        raise TimeoutError("fake V5.30.6 timeout")

    success_report = run_ollama_provider_probe_with_transport(
        report_id="v5_30_6_ollama_fake_success_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        adapter_config=adapter_config,
        transport=fake_success_transport,
    )
    success_validation = validate_ollama_provider_probe_report(success_report)

    timeout_report = run_ollama_provider_probe_with_transport(
        report_id="v5_30_6_ollama_fake_timeout_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        adapter_config=adapter_config,
        transport=fake_timeout_transport,
    )
    timeout_validation = validate_ollama_provider_probe_report(timeout_report)

    return success_report, success_validation, timeout_report, timeout_validation


def run_objective_agent_v5_30_provider_probe_freeze_validation(
    *,
    report_id: str = "v5_30_6_provider_probe_boundary_freeze",
) -> ObjectiveAgentV530ProviderProbeFreezeReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    inventory = build_objective_agent_v5_30_provider_probe_module_inventory()

    expected_labels = [
        "V5.30.1",
        "V5.30.2",
        "V5.30.3",
        "V5.30.4",
        "V5.30.5",
    ]

    observed_labels = [record.slice_label for record in inventory]

    if observed_labels != expected_labels:
        blocking_flags.append("v5_30_provider_probe_inventory_order_mismatch")

    disabled_report = run_disabled_provider_probe_safety_proof(
        report_id="v5_30_6_disabled_provider_safety",
    )

    if disabled_report.status != OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_STATUS_PASSED:
        blocking_flags.append("v5_30_disabled_provider_probe_safety_not_passed")

    deterministic_report, deterministic_validation = _build_deterministic_freeze_probe()

    warning_flags.extend(
        f"deterministic:{flag}"
        for flag in deterministic_validation.warning_flags
    )
    blocking_flags.extend(
        f"deterministic:{flag}"
        for flag in deterministic_validation.blocking_flags
    )

    ollama_success_report, ollama_success_validation, ollama_timeout_report, ollama_timeout_validation = (
        _build_ollama_freeze_probe_reports()
    )

    warning_flags.extend(
        f"ollama_success:{flag}"
        for flag in ollama_success_validation.warning_flags
    )
    blocking_flags.extend(
        f"ollama_success:{flag}"
        for flag in ollama_success_validation.blocking_flags
    )

    warning_flags.extend(
        f"ollama_timeout:{flag}"
        for flag in ollama_timeout_validation.warning_flags
    )
    blocking_flags.extend(
        f"ollama_timeout:{flag}"
        for flag in ollama_timeout_validation.blocking_flags
    )

    trace_matrix = run_provider_probe_trace_matrix(
        report_id="v5_30_6_provider_probe_trace_matrix",
    )

    warning_flags.extend(
        f"trace_matrix:{flag}"
        for flag in trace_matrix.warning_flags
    )
    blocking_flags.extend(
        f"trace_matrix:{flag}"
        for flag in trace_matrix.blocking_flags
    )

    protected_boundary_ok = all(
        [
            not disabled_report.calls_live_provider,
            not disabled_report.executes_runtime_step,
            not disabled_report.runs_runtime_loop,
            not disabled_report.mutates_trusted_state,
            not deterministic_report.calls_live_provider,
            not deterministic_report.executes_runtime_step,
            not deterministic_report.runs_runtime_loop,
            not deterministic_report.mutates_trusted_state,
            not ollama_success_report.calls_live_provider,
            not ollama_success_report.executes_runtime_step,
            not ollama_success_report.runs_runtime_loop,
            not ollama_success_report.mutates_trusted_state,
            not ollama_timeout_report.calls_live_provider,
            not ollama_timeout_report.executes_runtime_step,
            not ollama_timeout_report.runs_runtime_loop,
            not ollama_timeout_report.mutates_trusted_state,
            not trace_matrix.calls_real_provider,
            not trace_matrix.calls_live_network,
            not trace_matrix.executes_runtime_step,
            not trace_matrix.runs_runtime_loop,
            not trace_matrix.mutates_trusted_state,
            not trace_matrix.creates_runtime_tasks,
            not trace_matrix.mutates_runtime_topology,
            not trace_matrix.mutates_objective_tree_structure,
            not trace_matrix.recursive_execution_started,
            not trace_matrix.routes_or_controls_judgment,
            not trace_matrix.organic_growth_enabled,
        ]
    )

    if not protected_boundary_ok:
        blocking_flags.append("v5_30_provider_probe_protected_boundary_failed")

    passed = bool(
        not blocking_flags
        and len(inventory) == 5
        and disabled_report.passed
        and disabled_report.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
        and disabled_report.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED
        and disabled_report.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED
        and disabled_report.runtime_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED
        and deterministic_validation.is_valid
        and deterministic_report.completed
        and deterministic_report.status == OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_STATUS_COMPLETED
        and deterministic_report.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
        and deterministic_report.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
        and not deterministic_report.provider_was_called
        and ollama_success_validation.is_valid
        and ollama_success_report.completed
        and ollama_success_report.status == OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_STATUS_COMPLETED
        and ollama_success_report.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
        and ollama_success_report.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
        and ollama_success_report.provider_was_called
        and ollama_timeout_validation.is_valid
        and not ollama_timeout_report.completed
        and ollama_timeout_report.status == OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_STATUS_BLOCKED
        and ollama_timeout_report.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT
        and ollama_timeout_report.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT
        and ollama_timeout_report.runtime_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED
        and ollama_timeout_report.retryable
        and trace_matrix.passed
        and trace_matrix.status == OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_MATRIX_STATUS_PASSED
        and trace_matrix.trace_record_count == 4
        and trace_matrix.successful_continue_count == 2
        and trace_matrix.safe_stop_count == 2
        and trace_matrix.trusted_state_block_count == 4
        and trace_matrix.provider_called_count == 2
        and trace_matrix.real_provider_call_count == 0
        and trace_matrix.live_network_call_count == 0
        and trace_matrix.retryable_count == 1
        and protected_boundary_ok
    )

    return ObjectiveAgentV530ProviderProbeFreezeReport(
        version=OBJECTIVE_AGENT_V5_30_PROVIDER_PROBE_FREEZE_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_V5_30_PROVIDER_PROBE_FREEZE_KIND,
        status=(
            OBJECTIVE_AGENT_V5_30_PROVIDER_PROBE_FREEZE_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_V5_30_PROVIDER_PROBE_FREEZE_STATUS_BLOCKED
        ),
        module_inventory_count=len(inventory),
        module_records=inventory,
        disabled_probe_passed=disabled_report.passed,
        disabled_provider_mode=disabled_report.provider_mode,
        disabled_provider_result_status=disabled_report.provider_result_status,
        disabled_provider_safety_reason=disabled_report.provider_safety_reason,
        disabled_runtime_stop_reason=disabled_report.runtime_stop_reason,
        deterministic_probe_valid=deterministic_validation.is_valid,
        deterministic_probe_completed=deterministic_report.completed,
        deterministic_provider_result_status=deterministic_report.provider_result_status,
        deterministic_safety_reason=deterministic_report.provider_safety_reason,
        deterministic_provider_was_called=deterministic_report.provider_was_called,
        ollama_fake_success_valid=ollama_success_validation.is_valid,
        ollama_fake_success_completed=ollama_success_report.completed,
        ollama_fake_success_provider_result_status=ollama_success_report.provider_result_status,
        ollama_fake_success_safety_reason=ollama_success_report.provider_safety_reason,
        ollama_fake_success_provider_was_called=ollama_success_report.provider_was_called,
        ollama_fake_timeout_valid=ollama_timeout_validation.is_valid,
        ollama_fake_timeout_completed=ollama_timeout_report.completed,
        ollama_fake_timeout_provider_result_status=ollama_timeout_report.provider_result_status,
        ollama_fake_timeout_safety_reason=ollama_timeout_report.provider_safety_reason,
        ollama_fake_timeout_runtime_stop_reason=ollama_timeout_report.runtime_stop_reason,
        ollama_fake_timeout_retryable=ollama_timeout_report.retryable,
        trace_matrix_passed=trace_matrix.passed,
        trace_matrix_record_count=trace_matrix.trace_record_count,
        trace_matrix_successful_continue_count=trace_matrix.successful_continue_count,
        trace_matrix_safe_stop_count=trace_matrix.safe_stop_count,
        trace_matrix_trusted_state_block_count=trace_matrix.trusted_state_block_count,
        trace_matrix_provider_called_count=trace_matrix.provider_called_count,
        trace_matrix_real_provider_call_count=trace_matrix.real_provider_call_count,
        trace_matrix_live_network_call_count=trace_matrix.live_network_call_count,
        trace_matrix_retryable_count=trace_matrix.retryable_count,
        freezes_provider_probe_contract=True,
        freezes_deterministic_provider_probe=True,
        freezes_disabled_provider_probe_safety=True,
        freezes_ollama_probe_adapter=True,
        freezes_provider_probe_trace_matrix=True,
        supports_disabled_safe_stop=True,
        supports_deterministic_fixture_success=True,
        supports_ollama_fake_success=True,
        supports_ollama_fake_timeout=True,
        uses_provider_result_envelopes=True,
        maps_provider_safety=True,
        builds_budget_traces=True,
        smoke_safe_without_real_provider=True,
        provider_neutral_probe_layer=True,
        calls_real_provider=False,
        calls_live_network=False,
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
            "V5.30 provider probe boundary freeze passed: disabled, deterministic, fake Ollama success, and fake Ollama timeout outcomes are smoke-safe and inspectable."
            if passed
            else "V5.30 provider probe boundary freeze was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_objective_agent_v5_30_provider_probe_freeze_report(
    report: ObjectiveAgentV530ProviderProbeFreezeReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT V5.30 PROVIDER PROBE BOUNDARY FREEZE",
        "====================================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Status: {report.status}",
        f"Report id: {report.report_id}",
        "",
        "Module inventory:",
        f"- Count: {report.module_inventory_count}",
    ]

    for record in report.module_records:
        lines.append(
            f"- {record.slice_label}: {record.module_name} "
            f"({record.version})"
        )

    lines.extend(
        [
            "",
            "Disabled provider probe:",
            f"- Passed: {report.disabled_probe_passed}",
            f"- Provider mode: {report.disabled_provider_mode}",
            f"- Provider result status: {report.disabled_provider_result_status}",
            f"- Safety reason: {report.disabled_provider_safety_reason}",
            f"- Runtime stop reason: {report.disabled_runtime_stop_reason}",
            "",
            "Deterministic provider probe:",
            f"- Valid: {report.deterministic_probe_valid}",
            f"- Completed: {report.deterministic_probe_completed}",
            f"- Provider result status: {report.deterministic_provider_result_status}",
            f"- Safety reason: {report.deterministic_safety_reason}",
            f"- Provider was called: {report.deterministic_provider_was_called}",
            "",
            "Ollama-shaped fake success:",
            f"- Valid: {report.ollama_fake_success_valid}",
            f"- Completed: {report.ollama_fake_success_completed}",
            f"- Provider result status: {report.ollama_fake_success_provider_result_status}",
            f"- Safety reason: {report.ollama_fake_success_safety_reason}",
            f"- Provider was called: {report.ollama_fake_success_provider_was_called}",
            "",
            "Ollama-shaped fake timeout:",
            f"- Valid: {report.ollama_fake_timeout_valid}",
            f"- Completed: {report.ollama_fake_timeout_completed}",
            f"- Provider result status: {report.ollama_fake_timeout_provider_result_status}",
            f"- Safety reason: {report.ollama_fake_timeout_safety_reason}",
            f"- Runtime stop reason: {report.ollama_fake_timeout_runtime_stop_reason}",
            f"- Retryable: {report.ollama_fake_timeout_retryable}",
            "",
            "Trace matrix:",
            f"- Passed: {report.trace_matrix_passed}",
            f"- Record count: {report.trace_matrix_record_count}",
            f"- Successful continue count: {report.trace_matrix_successful_continue_count}",
            f"- Safe stop count: {report.trace_matrix_safe_stop_count}",
            f"- Trusted-state block count: {report.trace_matrix_trusted_state_block_count}",
            f"- Provider-called count: {report.trace_matrix_provider_called_count}",
            f"- Real provider call count: {report.trace_matrix_real_provider_call_count}",
            f"- Live network call count: {report.trace_matrix_live_network_call_count}",
            f"- Retryable count: {report.trace_matrix_retryable_count}",
            "",
            "Freeze behavior:",
            f"- Freezes provider probe contract: {report.freezes_provider_probe_contract}",
            f"- Freezes deterministic provider probe: {report.freezes_deterministic_provider_probe}",
            f"- Freezes disabled provider probe safety: {report.freezes_disabled_provider_probe_safety}",
            f"- Freezes Ollama probe adapter: {report.freezes_ollama_probe_adapter}",
            f"- Freezes provider probe trace matrix: {report.freezes_provider_probe_trace_matrix}",
            f"- Supports disabled safe stop: {report.supports_disabled_safe_stop}",
            f"- Supports deterministic fixture success: {report.supports_deterministic_fixture_success}",
            f"- Supports Ollama fake success: {report.supports_ollama_fake_success}",
            f"- Supports Ollama fake timeout: {report.supports_ollama_fake_timeout}",
            f"- Uses ProviderResult envelopes: {report.uses_provider_result_envelopes}",
            f"- Maps provider safety: {report.maps_provider_safety}",
            f"- Builds budget traces: {report.builds_budget_traces}",
            f"- Smoke-safe without real provider: {report.smoke_safe_without_real_provider}",
            f"- Provider-neutral probe layer: {report.provider_neutral_probe_layer}",
            "",
            "Protected boundaries:",
            f"- Calls real provider: {report.calls_real_provider}",
            f"- Calls live network: {report.calls_live_network}",
            f"- Executes runtime step: {report.executes_runtime_step}",
            f"- Scans runtime state: {report.scans_runtime_state}",
            f"- Plans runtime step: {report.plans_runtime_step}",
            f"- Runs runtime loop: {report.runs_runtime_loop}",
            f"- Mutates trusted state: {report.mutates_trusted_state}",
            f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
            f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
            f"- Mutates ObjectiveTree structure: {report.mutates_objective_tree_structure}",
            f"- Recursive execution started: {report.recursive_execution_started}",
            f"- Routes/controls Judgment: {report.routes_or_controls_judgment}",
            f"- Organic growth enabled: {report.organic_growth_enabled}",
        ]
    )

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()