from __future__ import annotations

import subprocess
import sys
from pathlib import Path


SMOKE_TESTS = [
    ("V5.16.1 objective agent state contract", "v5_16_1_objective_agent_state_contract_tests.py"),
    ("V5.16.2 agent registry node binding", "v5_16_2_agent_registry_node_binding_tests.py"),
    ("V5.16.3 single agent activation cycle", "v5_16_3_single_agent_activation_cycle_tests.py"),
    ("V5.16.4 sleep wake reactivation", "v5_16_4_sleep_wake_reactivation_tests.py"),
    ("V5.16.5 agent cycle budget contract", "v5_16_5_agent_cycle_budget_contract_tests.py"),
    ("V5.16.6 objective agent leaf task contract", "v5_16_6_objective_agent_leaf_task_contract_tests.py"),
    ("V5.16.7 deterministic leaf task execution", "v5_16_7_deterministic_leaf_task_execution_tests.py"),
    ("V5.16.8 agent owned leaf delegation bridge", "v5_16_8_agent_owned_leaf_delegation_bridge_tests.py"),
    ("V5.16.9 child agent output packet parent bridge", "v5_16_9_child_agent_output_packet_parent_bridge_tests.py"),
    ("V5.16.10 parent agent child packet cycle", "v5_16_10_parent_agent_child_packet_cycle_tests.py"),
    ("V5.16.11 parent agent output packet higher bridge", "v5_16_11_parent_agent_output_packet_higher_bridge_tests.py"),
    ("V5.16.12 higher root agent parent packet cycle", "v5_16_12_higher_root_agent_parent_packet_cycle_tests.py"),
    ("V5.16.13 end to end objective agent chain demo", "v5_16_13_end_to_end_objective_agent_chain_demo_tests.py"),
    ("V5.16.14 bounded multi step agent cycle", "v5_16_14_bounded_multi_step_agent_cycle_tests.py"),
    ("V5.16.15 objective agent foundation freeze", "v5_16_15_objective_agent_foundation_freeze_tests.py"),
    ("V5.17.1 objective agent provider contract", "v5_17_1_objective_agent_provider_contract_tests.py"),
    ("V5.17.2 objective agent chainmail context", "v5_17_2_objective_agent_chainmail_context_tests.py"),
    ("V5.17.3 deterministic provider adapter harness", "v5_17_3_deterministic_provider_adapter_harness_tests.py"),
    ("V5.17.4 objective agent behavior cycle", "v5_17_4_objective_agent_behavior_cycle_tests.py"),
    ("V5.17.5 objective agent decision policy", "v5_17_5_objective_agent_decision_policy_tests.py"),
    ("V5.17.6 agent chosen leaf request realization", "v5_17_6_agent_chosen_leaf_request_realization_tests.py"),
    ("V5.17.7 objective agent self check", "v5_17_7_objective_agent_self_check_tests.py"),
    ("V5.17.8 objective agent policy checked cycle", "v5_17_8_objective_agent_policy_checked_cycle_tests.py"),
    ("V5.17.9 policy checked child packet bridge", "v5_17_9_policy_checked_child_packet_bridge_tests.py"),
    ("V5.17.10 objective agent behavior intelligence freeze", "v5_17_10_objective_agent_behavior_intelligence_freeze_tests.py"),
    ("V5.18.1 multi child trusted packet runner", "v5_18_1_multi_child_trusted_packet_runner_tests.py"),
    ("V5.18.2 immediate child packet readiness", "v5_18_2_immediate_child_packet_readiness_tests.py"),
    ("V5.18.3 parent child packet consumption contract", "v5_18_3_parent_child_packet_consumption_contract_tests.py"),
    ("V5.18.4 parent agent consumption cycle", "v5_18_4_parent_agent_consumption_cycle_tests.py"),
    ("V5.18.5 parent workstream packet bridge", "v5_18_5_parent_workstream_packet_bridge_tests.py"),
    ("V5.18.6 local family flow freeze", "v5_18_6_local_family_flow_freeze_tests.py"),
    ("V5.19.1 generic node family role resolver", "v5_19_1_generic_node_family_role_resolver_tests.py"),
    ("V5.19.2 any node child readiness scanner", "v5_19_2_any_node_child_readiness_scanner_tests.py"),
    ("V5.19.3 any node parent consumption cycle", "v5_19_3_any_node_parent_consumption_cycle_tests.py"),
    ("V5.19.4 any node upward packet bridge", "v5_19_4_any_node_upward_packet_bridge_tests.py"),
    ("V5.19.5 multi role node transition validation", "v5_19_5_multi_role_node_transition_validation_tests.py"),
    ("V5.19.6 generic hierarchy behavior freeze", "v5_19_6_generic_hierarchy_behavior_freeze_tests.py"),
    ("V5.20.1 workstream packet readiness", "v5_20_1_workstream_packet_readiness_tests.py"),
    ("V5.20.2 higher root workstream consumption contract", "v5_20_2_higher_root_workstream_consumption_contract_tests.py"),
    ("V5.20.3 higher root workstream consumption cycle", "v5_20_3_higher_root_workstream_consumption_cycle_tests.py"),
    ("V5.20.4 higher root output artifact", "v5_20_4_higher_root_output_artifact_tests.py"),
    ("V5.20.5 multi level uphill flow freeze", "v5_20_5_multi_level_uphill_flow_freeze_tests.py"),
    ("V5.21.1 downhill question contract", "v5_21_1_downhill_question_contract_tests.py"),
    ("V5.21.2 downhill question router", "v5_21_2_downhill_question_router_tests.py"),
    ("V5.21.3 child question intake answer readiness", "v5_21_3_child_question_intake_answer_readiness_tests.py"),
    ("V5.21.4 child downhill question answer packet", "v5_21_4_child_downhill_question_answer_packet_tests.py"),
    ("V5.21.5 parent downhill answer consumption", "v5_21_5_parent_downhill_answer_consumption_tests.py"),
    ("V5.21.6 downhill uphill clarification freeze", "v5_21_6_downhill_uphill_clarification_freeze_tests.py"),
    ("V5.22.1 question response strategy contract", "v5_22_1_question_response_strategy_contract_tests.py"),
    ("V5.22.2 downhill question propagation plan", "v5_22_2_downhill_question_propagation_plan_tests.py"),
    ("V5.22.3 question response leaf need plan", "v5_22_3_question_response_leaf_need_plan_tests.py"),
    ("V5.22.4 mixed question handling plan", "v5_22_4_mixed_question_handling_plan_tests.py"),
    ("V5.22.5 recursive clarification foundation freeze", "v5_22_5_recursive_clarification_foundation_freeze_tests.py"),
    ("V5.23.1 bidirectional growth workflow contract", "v5_23_1_bidirectional_growth_workflow_contract_tests.py"),
    ("V5.23.2 plan inspector report layer", "v5_23_2_plan_inspector_report_layer_tests.py"),
    ("V5.23.3 planned child question route preview", "v5_23_3_planned_child_question_route_preview_tests.py"),
    ("V5.23.4 execute planned child question routing", "v5_23_4_execute_planned_child_question_routing_tests.py"),
    ("V5.23.5 planned leaf need preview", "v5_23_5_planned_leaf_need_preview_tests.py"),
    ("V5.23.6 realize planned leaf needs", "v5_23_6_realize_planned_leaf_needs_tests.py"),
    ("V5.23.7 leaf execution result capture", "v5_23_7_leaf_execution_result_capture_tests.py"),
    ("V5.23.8 agent consumes leaf result", "v5_23_8_agent_consumes_leaf_result_tests.py"),
    ("V5.23.9 prerequisite readiness rollup", "v5_23_9_prerequisite_readiness_rollup_tests.py"),
    ("V5.23.10 ready workflow uphill answer", "v5_23_10_ready_workflow_uphill_answer_tests.py"),
    ("V5.23.11 parent consumes ready uphill answer", "v5_23_11_parent_consumes_ready_uphill_answer_tests.py"),
    ("V5.23.12 bidirectional growth workflow freeze", "v5_23_12_bidirectional_growth_workflow_freeze_tests.py"),
    ("V5.24.1 child question completion contract", "v5_24_1_child_question_completion_contract_tests.py"),
    ("V5.24.2 pending child question answer context", "v5_24_2_pending_child_question_answer_context_tests.py"),
    ("V5.24.3 child answers routed question", "v5_24_3_child_answers_routed_question_tests.py"),
    ("V5.24.4 asking node consumes child answers", "v5_24_4_asking_node_consumes_child_answers_tests.py"),
    ("V5.24.5 child question prerequisite completion rollup", "v5_24_5_child_question_prerequisite_completion_rollup_tests.py"),
    ("V5.24.6 child question completion freeze", "v5_24_6_child_question_completion_freeze_tests.py"),
    ("V5.25.1 runtime step contract", "v5_25_1_runtime_step_contract_tests.py"),
    ("V5.25.2 runtime eligibility scanner", "v5_25_2_runtime_eligibility_scanner_tests.py"),
    ("V5.25.3 runtime step planner", "v5_25_3_runtime_step_planner_tests.py"),
    ("V5.25.4 runtime step executor", "v5_25_4_runtime_step_executor_tests.py"),
    ("V5.25.5 runtime step trace report", "v5_25_5_runtime_step_trace_report_tests.py"),
    ("V5.25.6 runtime one-step driver", "v5_25_6_runtime_one_step_driver_tests.py"),
    ("V5.25.7 fixed-tree runtime one-step proof", "v5_25_7_fixed_tree_runtime_one_step_proof_tests.py"),
    ("V5.25.8 runtime one-step freeze", "v5_25_8_runtime_one_step_freeze_tests.py"),
    ("V5.26.1 runtime loop contract", "v5_26_1_runtime_loop_contract_tests.py"),
    ("V5.26.2 runtime loop stop evaluator", "v5_26_2_runtime_loop_stop_evaluator_tests.py"),
    ("V5.26.3 runtime bounded loop runner", "v5_26_3_runtime_bounded_loop_runner_tests.py"),
    ("V5.26.4 runtime loop history report", "v5_26_4_runtime_loop_history_report_tests.py"),
    ("V5.26.5 fixed-tree runtime bounded loop proof", "v5_26_5_fixed_tree_runtime_bounded_loop_proof_tests.py"),
    ("V5.26.6 runtime bounded loop freeze", "v5_26_6_runtime_bounded_loop_freeze_tests.py"),
    ("V5.27.1 runtime handler registry", "v5_27_1_runtime_handler_registry_tests.py"),
    ("V5.27.2 child answer context runtime handler", "v5_27_2_child_answer_context_runtime_handler_tests.py"),
    ("V5.27.3 child answer packet runtime handler", "v5_27_3_child_answer_packet_runtime_handler_tests.py"),
    ("V5.27.4 child answer consumption runtime handler", "v5_27_4_child_answer_consumption_runtime_handler_tests.py"),
    ("V5.27.5 child-question prerequisite completion runtime handler", "v5_27_5_child_question_prerequisite_completion_runtime_handler_tests.py"),
    ("V5.27.6 child-answer runtime chain proof", "v5_27_6_child_answer_chain_runtime_proof_tests.py"),
    ("V5.27.7 child-answer chain freeze", "v5_27_7_child_answer_chain_freeze_tests.py"),
    ("V5.28.1 ready uphill answer runtime handler", "v5_28_1_ready_uphill_answer_runtime_handler_tests.py"),
    ("V5.28.2 ready uphill answer consumption runtime handler", "v5_28_2_ready_uphill_answer_consumption_runtime_handler_tests.py"),
    ("V5.28.3 uphill runtime chain proof", "v5_28_3_uphill_runtime_chain_proof_tests.py"),
    ("V5.28.4 full down/up breath proof", "v5_28_4_full_down_up_breath_proof_tests.py"),
    ("V5.28.5 down-up breath freeze", "v5_28_5_down_up_breath_freeze_tests.py"),
    ("V5.29.1 provider result envelope contract", "v5_29_1_provider_result_envelope_contract_tests.py"),
    ("V5.29.2 provider mode disabled default", "v5_29_2_provider_mode_disabled_default_tests.py"),
    ("V5.29.3 provider error timeout mapping", "v5_29_3_provider_error_timeout_mapping_tests.py"),
    ("V5.29.4 provider prompt snapshot contract", "v5_29_4_provider_prompt_snapshot_contract_tests.py"),
    ("V5.29.5 provider budget trace contract", "v5_29_5_provider_budget_trace_contract_tests.py"),
    ("V5.29.6 provider readiness boundary freeze", "v5_29_6_provider_readiness_boundary_freeze_tests.py"),
    ("V5.30.1 provider probe contract", "v5_30_1_provider_probe_contract_tests.py"),
    ("V5.30.2 deterministic provider probe fixture", "v5_30_2_deterministic_provider_probe_fixture_tests.py"),
    ("V5.30.3 disabled provider probe safety", "v5_30_3_disabled_provider_probe_safety_tests.py"),
    ("V5.30.4 Ollama provider probe adapter", "v5_30_4_ollama_provider_probe_adapter_tests.py"),
    ("V5.30.5 provider probe trace matrix", "v5_30_5_provider_probe_trace_matrix_tests.py"),
    ("V5.30.6 provider probe boundary freeze", "v5_30_6_provider_probe_boundary_freeze_tests.py"),
    ("V5.31.1 provider output candidate material", "v5_31_1_provider_output_candidate_material_tests.py"),
    ("V5.31.2 provider candidate review gate", "v5_31_2_provider_candidate_review_gate_tests.py"),
    ("V5.31.3 provider candidate runtime intake", "v5_31_3_provider_candidate_runtime_intake_tests.py"),
    ("V5.31.4 provider candidate intake non-consumption proof", "v5_31_4_provider_candidate_intake_non_consumption_proof_tests.py"),
    ("V5.31.5 provider candidate intake trace matrix", "v5_31_5_provider_candidate_intake_trace_matrix_tests.py"),
    ("V5.31.6 provider candidate intake boundary freeze", "v5_31_6_provider_candidate_intake_boundary_freeze_tests.py"),
    ("V5.32.1 provider candidate runtime visibility handler", "v5_32_1_provider_candidate_runtime_visibility_handler_tests.py"),
    ("V5.32.2 provider candidate visibility registry adapter", "v5_32_2_provider_candidate_visibility_registry_adapter_tests.py"),
    ("V5.32.3 provider candidate visibility executor proof", "v5_32_3_provider_candidate_visibility_executor_proof_tests.py"),
    ("V5.32.4 provider candidate visibility executor trace matrix", "v5_32_4_provider_candidate_visibility_executor_trace_matrix_tests.py"),
    ("V5.32.5 provider candidate visibility boundary freeze", "v5_32_5_provider_candidate_visibility_boundary_freeze_tests.py"),
    ("V5.33.1 provider candidate consumption contract", "v5_33_1_provider_candidate_consumption_contract_tests.py"),
    ("V5.33.2 answer-shaped artifact model", "v5_33_2_answer_shaped_artifact_model_tests.py"),
    ("V5.33.3 provider candidate consumption handler", "v5_33_3_provider_candidate_consumption_handler_tests.py"),
    ("V5.33.4 provider candidate consumption registry adapter", "v5_33_4_provider_candidate_consumption_registry_adapter_tests.py"),
    ("V5.33.5 provider candidate consumption non-completion proof", "v5_33_5_provider_candidate_consumption_non_completion_proof_tests.py"),
    ("V5.33.6 provider candidate consumption trace matrix", "v5_33_6_provider_candidate_consumption_trace_matrix_tests.py"),
    ("V5.33.6b provider candidate rejection record", "v5_33_6b_provider_candidate_rejection_record_tests.py"),
    ("V5.34.1 answer artifact child-answer packet contract", "v5_34_1_answer_artifact_child_answer_packet_contract_tests.py"),
    ("V5.34.2 question prerequisite ref binding", "v5_34_2_question_prerequisite_ref_binding_tests.py"),
    ("V5.34.3 child-answer packet builder handler", "v5_34_3_child_answer_packet_builder_handler_tests.py"),
    ("V5.34.4 packet shape validation", "v5_34_4_packet_shape_validation_tests.py"),
    ("V5.34.5 child-answer packet non-consumption proof", "v5_34_5_child_answer_packet_non_consumption_proof_tests.py"),
    ("V5.34.6 child-answer packet trace matrix", "v5_34_6_child_answer_packet_trace_matrix_tests.py"),
    ("V5.34.7 child-answer packet boundary freeze", "v5_34_7_child_answer_packet_boundary_freeze_tests.py"),
    ("V5.35.1 provider child-answer consumption contract", "v5_35_1_provider_child_answer_consumption_contract_tests.py"),
    ("V5.35.2 specific prerequisite completion binding", "v5_35_2_specific_prerequisite_completion_binding_tests.py"),
    ("V5.35.3 provider child-answer consumption guard", "v5_35_3_provider_child_answer_consumption_guard_tests.py"),
    ("V5.35.4 provider child-answer consumption handler", "v5_35_4_provider_child_answer_consumption_handler_tests.py"),
    ("V5.35.5 provider prerequisite completion handler", "v5_35_5_provider_prerequisite_completion_handler_tests.py"),
    ("V5.35.6 provider consumption completion trace matrix", "v5_35_6_provider_consumption_completion_trace_matrix_tests.py"),
    ("V5.35.7 provider consumption completion boundary freeze", "v5_35_7_provider_consumption_completion_boundary_freeze_tests.py"),
    ("V5.36.1 provider prerequisite readiness rollup contract", "v5_36_1_provider_prerequisite_readiness_rollup_contract_tests.py"),
    ("V5.36.2 provider prerequisite readiness rollup handler", "v5_36_2_provider_prerequisite_readiness_rollup_handler_tests.py"),
    ("V5.36.3 provider prerequisite readiness rollup registry adapter", "v5_36_3_provider_prerequisite_readiness_rollup_registry_adapter_tests.py"),
    ("V5.36.4 provider prerequisite readiness rollup executor proof", "v5_36_4_provider_prerequisite_readiness_rollup_executor_proof_tests.py"),
    ("V5.36.5 provider prerequisite readiness non-uphill proof", "v5_36_5_provider_prerequisite_readiness_non_uphill_proof_tests.py"),
    ("V5.36.6 provider prerequisite readiness trace matrix", "v5_36_6_provider_prerequisite_readiness_trace_matrix_tests.py"),
    ("V5.36.7 provider prerequisite readiness boundary freeze", "v5_36_7_provider_prerequisite_readiness_boundary_freeze_tests.py"),
    ("V5.37.1 uphill answer readiness contract", "v5_37_1_uphill_answer_readiness_contract_tests.py"),
    ("V5.37.2 uphill answer build status enum", "v5_37_2_uphill_answer_build_status_enum_tests.py"),
    ("V5.37.3 uphill answer build contract", "v5_37_3_uphill_answer_build_contract_tests.py"),
    ("V5.37.4 uphill answer build handler", "v5_37_4_uphill_answer_build_handler_tests.py"),
    ("V5.37.5 uphill answer build registry adapter", "v5_37_5_uphill_answer_build_registry_adapter_tests.py"),
    ("V5.37.6 uphill answer build executor proof", "v5_37_6_uphill_answer_build_executor_proof_tests.py"),
    ("V5.37.7 uphill answer build non-consumption proof", "v5_37_7_uphill_answer_build_non_consumption_proof_tests.py"),
    ("V5.37.8 uphill answer build trace matrix", "v5_37_8_uphill_answer_build_trace_matrix_tests.py"),
    ("V5.37.9 uphill answer build boundary freeze", "v5_37_9_uphill_answer_build_boundary_freeze_tests.py"),
    ("V5.38.1 uphill answer consumption readiness contract", "v5_38_1_uphill_answer_consumption_readiness_contract_tests.py"),
    ("V5.38.2 uphill answer consumption contract", "v5_38_2_uphill_answer_consumption_contract_tests.py"),
    ("V5.38.3 uphill answer consumption handler", "v5_38_3_uphill_answer_consumption_handler_tests.py"),
    ("V5.38.4 uphill answer consumption registry adapter", "v5_38_4_uphill_answer_consumption_registry_adapter_tests.py"),
    ("V5.38.5 uphill answer consumption executor proof", "v5_38_5_uphill_answer_consumption_executor_proof_tests.py"),
    ("V5.38.6 uphill answer consumption non-completion proof", "v5_38_6_uphill_answer_consumption_non_completion_proof_tests.py"),
    ("V5.38.7 uphill answer consumption trace matrix", "v5_38_7_uphill_answer_consumption_trace_matrix_tests.py"),
    ("V5.38.8 uphill answer consumption boundary freeze", "v5_38_8_uphill_answer_consumption_boundary_freeze_tests.py"),
    ("V5.39.1 phase1 backbone integration checkpoint", "v5_39_1_phase1_backbone_integration_checkpoint_tests.py"),
    ("V5.39.2 phase1 stage trace audit checkpoint", "v5_39_2_phase1_stage_trace_audit_checkpoint_tests.py"),
    ("V5.39.3 phase1 partial-completion audit checkpoint", "v5_39_3_phase1_partial_completion_audit_checkpoint_tests.py"),
    ("V5.39.4 phase1 AJ trace schema checkpoint", "v5_39_4_phase1_aj_trace_schema_checkpoint_tests.py"),
    ("V5.39.5 phase1 smoke provider isolation checkpoint", "v5_39_5_phase1_smoke_provider_isolation_checkpoint_tests.py"),
    ("V5.39.6 phase1 multi-child parent consumption checkpoint", "v5_39_6_phase1_multi_child_parent_consumption_checkpoint_tests.py"),
    ("V5.39.7 phase1 signoff boundary freeze", "v5_39_7_phase1_signoff_boundary_freeze_tests.py"),
    ("V5.39.8 phase1 architecture handoff freeze", "v5_39_8_phase1_architecture_handoff_freeze_tests.py"),
    ("V5.40.1 deterministic backbone stub handlers", "v5_40_1_stub_handler_implementation_tests.py"),
    ("V5.40.2 handler registry population", "v5_40_2_handler_registry_population_tests.py"),
    ("V5.40.3 full backbone chain stub flow", "v5_40_3_backbone_chain_stub_flow_tests.py"),
    ("V5.40.4 smoke_all integration and signoff", "v5_40_4_smoke_all_integration_and_signoff_tests.py"),
    ("V5.41.1 runtime bridge", "v5_41_1_runtime_bridge_tests.py"),
    ("V5.41.7 smoke integration", "v5_41_7_smoke_integration_tests.py"),
    ("V5.42.1 workflow bootstrap", "v5_42_1_workflow_bootstrap_tests.py"),
    ("V5.42.2 bootstrap bridge integration", "v5_42_2_bootstrap_bridge_integration_tests.py"),
    ("V5.42.3 trace ownership registry", "v5_42_3_trace_ownership_registry_tests.py"),
    ("V5.42.4 trace registry UI wiring", "v5_42_4_trace_registry_ui_wiring_tests.py"),
    ("V5.42.5 registry lifecycle", "v5_42_5_registry_lifecycle_tests.py"),
    ("V5.42.6 smoke integration and signoff", "v5_42_6_smoke_integration_and_signoff_tests.py"),
    ("V5.43.1 step carryforward", "v5_43_1_step_carryforward_tests.py"),
    ("V5.43.2 runtime history list", "v5_43_2_runtime_history_list_tests.py"),
    ("V5.43.3 map stage blocking visibility", "v5_43_3_map_stage_blocking_visibility_tests.py"),
    ("V5.43.4 top bar step counter", "v5_43_4_top_bar_step_counter_tests.py"),
    ("V5.43.5 play semantics", "v5_43_5_play_semantics_tests.py"),
    ("V5.43.6 smoke integration and signoff", "v5_43_6_smoke_integration_and_signoff_tests.py"),
    ("V5.44.1 Ollama config module", "v5_44_1_ollama_config_tests.py"),
    ("V5.44.2 provider bridge", "v5_44_2_provider_bridge_tests.py"),
    ("V5.44.3 live provider probe", "v5_44_3_live_provider_probe_tests.py"),
    ("V5.44.4 safe failure tests", "v5_44_4_safe_failure_tests.py"),
    ("V5.44.5 UI provider status", "v5_44_5_ui_provider_status_tests.py"),
    ("V5.44.6 smoke integration and signoff", "v5_44_6_smoke_integration_and_signoff_tests.py"),
    ("V5.45.1 agent prompt builder", "v5_45_1_agent_prompt_builder_tests.py"),
    ("V5.45.2 agent output parser", "v5_45_2_agent_output_parser_tests.py"),
    ("V5.45.3 live leaf execution handler", "v5_45_3_live_leaf_execution_handler_tests.py"),
    ("V5.45.4 live objective interpretation handler", "v5_45_4_live_objective_interpretation_handler_tests.py"),
    ("V5.45.5 live child proposal handler", "v5_45_5_live_child_proposal_handler_tests.py"),
    ("V5.45.6 live answer synthesis handler", "v5_45_6_live_answer_synthesis_handler_tests.py"),
    ("V5.45.7 diagnostic panel live call section", "v5_45_7_diagnostic_panel_live_call_section_tests.py"),
    ("V5.45.8 live intelligence smoke signoff", "v5_45_8_live_intelligence_smoke_signoff_tests.py"),
    ("V5.45.9 live runtime wiring", "v5_45_9_live_runtime_wiring_tests.py"),
]


def run_smoke_test(label: str, filename: str) -> None:
    path = Path(filename)

    if not path.exists():
        raise FileNotFoundError(f"Missing smoke test file: {filename}")

    print()
    print("=" * 80)
    print(f"RUNNING: {label}")
    print(f"FILE: {filename}")
    print("=" * 80)

    result = subprocess.run(
        [sys.executable, filename],
        check=False,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"FAILED: {label} exited with code {result.returncode}"
        )

    print()
    print(f"PASS: {label}")


def main() -> None:
    print("=" * 80)
    print("PROJECT CRANKSHAFT — FULL SMOKE TEST PASS")
    print("=" * 80)

    for label, filename in SMOKE_TESTS:
        run_smoke_test(label, filename)

    print()
    print("=" * 80)
    print("ALL SMOKE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()