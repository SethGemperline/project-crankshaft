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
    ("V5.31.1 provider output candidate material", "v5_31_1_provider_output_candidate_material_tests.py"),
    ("V5.31.2 provider candidate review gate", "v5_31_2_provider_candidate_review_gate_tests.py"),
    ("V5.31.3 provider candidate runtime intake", "v5_31_3_provider_candidate_runtime_intake_tests.py"),
    ("V5.41.1 runtime bridge", "v5_41_1_runtime_bridge_tests.py"),
    ("V5.42.1 workflow bootstrap", "v5_42_1_workflow_bootstrap_tests.py"),
    ("V5.42.2 bootstrap bridge integration", "v5_42_2_bootstrap_bridge_integration_tests.py"),
    ("V5.42.3 trace ownership registry", "v5_42_3_trace_ownership_registry_tests.py"),
    ("V5.42.4 trace registry UI wiring", "v5_42_4_trace_registry_ui_wiring_tests.py"),
    ("V5.42.5 registry lifecycle", "v5_42_5_registry_lifecycle_tests.py"),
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
    ("V5.45.10 live provider loop permission gate", "v5_45_10_live_provider_loop_permission_gate_tests.py"),
    ("V5.46.1 diagnostic panel polish", "v5_46_1_diagnostic_panel_polish_tests.py"),
    ("V5.46.2 play timer live mode", "v5_46_2_play_timer_live_mode_tests.py"),
    ("V5.46.3 live success path opt-in", "v5_46_3_live_success_path_opt_in_tests.py"),
    ("V5.46.4.1 UI live provider timeout", "v5_46_4_1_ui_live_provider_timeout_tests.py"),
    ("V5.46.4.2 live route step boundary permission", "v5_46_4_2_live_route_step_boundary_permission_tests.py"),
    ("V5.46.5 live success path signoff", "v5_46_5_live_success_path_signoff_tests.py"),
    ("V5.47.1 live candidate carryforward", "v5_47_1_live_candidate_carryforward_tests.py"),
    ("V5.47.2 live seam continuation", "v5_47_2_live_seam_continuation_tests.py"),
    ("V5.47.3 threaded provider call", "v5_47_3_threaded_provider_call_tests.py"),
    ("V5.47.4 run capture module", "v5_47_4_run_capture_module_tests.py"),
    ("V5.47.5 save run capture UI", "v5_47_5_save_run_capture_ui_tests.py"),
    ("V5.47.6 live continuity validation", "v5_47_6_live_continuity_validation_tests.py"),
    ("V5.47.7 smoke integration and signoff", "v5_47_7_smoke_integration_and_signoff_tests.py"),
    ("V5.47.y live proposal review pause", "v5_47_y_live_proposal_review_pause_tests.py"),
    ("V5.58 full cycle regression", "v5_58_full_cycle_regression_tests.py"),
    ("V7.7 leaf coherence guard", "v7_7_leaf_coherence_guard_smoke.py"),
    ("V7.8 chainmail scope resolver", "v7_8_chainmail_scope_smoke.py"),
    ("V7.8 synthesis packet", "v7_8_synthesis_packet_smoke.py"),
    ("V7.8 synthesis prompt", "v7_8_synthesis_prompt_smoke.py"),
    ("V7.8 synthesis packet UI fallback", "v7_8_synthesis_packet_ui_fallback_smoke.py"),
    ("V7.9 compact diagnostic corpse", "v7_9_compact_corpse_smoke.py"),
    ("V7.10 seed child visibility", "v7_10_seed_child_visibility_smoke.py"),
    ("V7.10.1 seed diagnostic capture", "v7_10_1_seed_diagnostic_capture_smoke.py"),
    ("V7.11 seed nucleus rewrite", "v7_11_seed_nucleus_rewrite_smoke.py"),
    ("V7.12 routing recency and seed vocabulary", "v7_12_routing_recency_and_seed_vocab_smoke.py"),
    ("V7.13 chainmail load cap", "v7_13_chainmail_load_cap_smoke.py"),
    ("V7.15 recursive maturity and trunk visibility", "v7_15_recursive_maturity_and_trunk_visibility_smoke.py"),
    ("V7.16 trace summary and context pressure", "v7_16_trace_summary_and_context_pressure_smoke.py"),
    ("V8.1 sprout skeleton", "v8_1_sprout_skeleton_smoke.py"),
    ("V8.1.2 objective and heading repair", "v8_1_2_objective_and_heading_smoke.py"),
    ("V8.1.3 blind Sprout and label leak repair", "v8_1_3_blind_sprout_and_label_leak_smoke.py"),
    ("V8.1.3.1 Seed label normalization", "v8_1_3_1_seed_label_normalization_smoke.py"),
    ("V8.1.3.2 prompt-visible label contract", "v8_1_3_2_prompt_visible_label_smoke.py"),
    ("V8.1.3.3 width cap and fresh ZIP export", "v8_1_3_3_width_cap_and_fresh_zip_smoke.py"),
    ("V8.1.3.4 Seed domain count contract", "v8_1_3_4_seed_domain_count_contract_smoke.py"),
    ("V8.1.3.5 universal growth boundary", "v8_1_3_5_universal_growth_boundary_smoke.py"),
    ("V8.1.3.6 recursive pending depth guard", "v8_1_3_6_recursive_pending_depth_guard_smoke.py"),
    ("V8.1.3.7 stable maturity threshold lock", "v8_1_3_7_stable_maturity_lock_smoke.py"),
    ("V8.2 deterministic immediate-prior lookup", "v8_2_deterministic_immediate_prior_lookup_smoke.py"),
    ("V8.3 first canopy writing leaf", "v8_3_first_canopy_writing_leaf_smoke.py"),
    ("V8.4 sequential canopy completion and assembly", "v8_4_sequential_canopy_completion_and_assembly_smoke.py"),
    ("V8.6 deterministic core facts and leakage detection", "v8_6_deterministic_core_facts_and_leakage_detection_smoke.py"),
    ("V8.7 Sprout label integrity and concrete Core Facts", "v8_7_sprout_label_integrity_and_concrete_core_facts_smoke.py"),
    ("V8.8 root operational shape and identity anchor", "v8_8_root_operational_shape_and_identity_anchor_smoke.py"),
    ("V8.9 deep-pending routing aging and export stripping", "v8_9_deep_pending_routing_aging_and_export_stripping_smoke.py"),
    ("V8-UI.1 production canopy visibility", "v8_ui_1_production_canopy_visibility_smoke.py"),
    ("V8.10 trunk retrieval integrity", "v8_10_trunk_retrieval_integrity_smoke.py"),
    ("V8.11 identifier leak root-cause closure", "v8_11_identifier_leak_root_cause_smoke.py"),
    ("V8.12 provider pipe defenses", "v8_12_provider_pipe_defenses_smoke.py"),
    ("V8.13.1 canon storage foundation", "v8_13_1_canon_storage_foundation_smoke.py"),
    ("V8.13.2 leaf candidate facts", "v8_13_2_leaf_candidate_facts_smoke.py"),
    ("V8.13.2 leaf origin integration", "v8_13_2_leaf_origin_integration_smoke.py"),
    ("V8.13.3 canon candidate packet", "v8_13_3_canon_candidate_packet_smoke.py"),
    ("V8.13.3 synthesis prompt and parser", "v8_13_3_synthesis_prompt_parser_smoke.py"),
    ("V8.13.3 reconciliation writer", "v8_13_3_reconciliation_writer_smoke.py"),
    ("V8.13.3 synthesis handler integration", "v8_13_3_synthesis_handler_integration_smoke.py"),
    ("V8.13.3 production callback wiring", "v8_13_3_production_callback_wiring_smoke.py"),
    ("V8.13.3 synthesis truncation policy", "v8_13_3_synthesis_truncation_policy_smoke.py"),
    ("V8.13.3 root canon production prompt", "v8_13_3_root_canon_production_prompt_smoke.py"),
    ("V8.13.3 multilevel canon propagation", "v8_13_3_multilevel_canon_propagation_smoke.py"),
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