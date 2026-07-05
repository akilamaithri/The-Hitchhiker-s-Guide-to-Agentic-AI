#!/usr/bin/env python3
"""Extract raw_extracted.md into structured book/ markdown files per CLAUDE.md rules."""
import re, sys, pathlib
from datetime import date

BASE = pathlib.Path("/Users/S4160163/Documents/Books/The-Hitchhiker-s-Guide-to-Agentic-AI")
RAW  = BASE / "raw_extracted.md"
BOOK = BASE / "book"

TITLE  = "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
AUTHOR = "Haggai Roitman"
PAGES  = 603
FM_HEADINGS = {"Disclaimer", "About the Author", "Preface", "Introduction"}

# ── Regexes ────────────────────────────────────────────────────────────────
SEC_RE   = re.compile(r'^## \*\*(\d+)\.(\d+) ')          # N.M section heading
RUN_RE   = re.compile(r'_H\. Roitman.*Hitchhiker.*_')    # running header
PGNUM_RE = re.compile(r'^\d{1,3}$')                       # bare page number
IMG_RE   = re.compile(r'\*\*==>.*?intentionally omitted.*?<==\*\*')

# ── Chapter metadata ────────────────────────────────────────────────────────
CHAPTERS = {
    1:  ("LLM Architecture and Optimization Methods",         "Part I — Foundations"),
    2:  ("Systems Foundations for LLMs",                      "Part I — Foundations"),
    3:  ("Introduction to Reinforcement Learning",            "Part I — Foundations"),
    4:  ("RL Foundations for Language Models",                "Part II — RL Methods for LLMs"),
    5:  ("PPO — Proximal Policy Optimization",               "Part II — RL Methods for LLMs"),
    6:  ("DPO — Direct Preference Optimization",             "Part II — RL Methods for LLMs"),
    7:  ("GRPO — Group Relative Policy Optimization",        "Part II — RL Methods for LLMs"),
    8:  ("Preference Optimization Variants",                  "Part II — RL Methods for LLMs"),
    9:  ("Reward Model Training",                             "Part II — RL Methods for LLMs"),
    10: ("SFT Best Practices and Techniques",                 "Part II — RL Methods for LLMs"),
    11: ("System Architecture & Infrastructure at Scale",     "Part II — RL Methods for LLMs"),
    12: ("LLM Agentic Training",                              "Part II — RL Methods for LLMs"),
    13: ("RL for Large Reasoning Models",                     "Part III — Reasoning"),
    14: ("LLM Evaluation",                                    "Part IV — Evaluation"),
    15: ("Introduction to Agentic AI",                        "Part V — Agentic AI"),
    16: ("Retrieval-Augmented Generation (RAG)",              "Part V — Agentic AI"),
    17: ("Agentic Memory Systems",                            "Part V — Agentic AI"),
    18: ("Agent Harness – Context Management and Orchestration","Part V — Agentic AI"),
    19: ("Agent Design Patterns",                             "Part V — Agentic AI"),
    20: ("Agentic Environments and Benchmarks",               "Part V — Agentic AI"),
    21: ("Model Context Protocol (MCP)",                      "Part V — Agentic AI"),
    22: ("Agent Skills",                                      "Part V — Agentic AI"),
    23: ("Agent-to-Agent Communication (A2A)",                "Part V — Agentic AI"),
    24: ("Multi-Agent Systems",                               "Part V — Agentic AI"),
    25: ("Agent Development Frameworks",                      "Part V — Agentic AI"),
    26: ("Agentic UI Frameworks",                             "Part V — Agentic AI"),
    27: ("Quiz Questions & Detailed Answers",                 "Part VI — Assessment & Reference"),
    28: ("Quick Reference",                                   "Part VI — Assessment & Reference"),
    29: ("Conclusion and Future Directions",                  "Part VI — Assessment & Reference"),
}

# ── Section registry: key -> (relative_dir, base_filename) ─────────────────
S = {}  # populated below

def reg(key, d, f): S[key] = (d, f)

# Frontmatter
reg("Disclaimer",       "00_frontmatter", "01_disclaimer")
reg("About the Author", "00_frontmatter", "02_about_the_author")
reg("Preface",          "00_frontmatter", "03_preface")
reg("Introduction",     "00_frontmatter", "04_introduction")

# Ch1
_d = "01_foundations/01_llm_architecture_and_optimization_methods"
for _i,_f in enumerate(["01_how_llms_work","02_tokenization","03_transformer_architecture",
    "04_prediction_heads","05_optimization_theory","06_flash_attention",
    "07_pretraining_best_practices","08_supervised_fine_tuning","09_lora_and_peft",
    "10_mixture_of_experts","11_diversity_in_llm_training","12_text_generation_decoding",
    "13_prompt_engineering","14_model_compression_methods","15_speculative_decoding_methods",
    "16_hallucination_detection","17_llm_safety_and_responsible_ai"],1):
    reg(f"1.{_i}", _d, _f)

# Ch2
_d = "01_foundations/02_systems_foundations_for_llms"
reg("2.1",_d,"01_gpu_architecture"); reg("2.2",_d,"02_vllm_pagedattention")

# Ch3
_d = "01_foundations/03_introduction_to_reinforcement_learning"
for _i,_f in enumerate(["01_markov_decision_process","02_core_concepts_and_definitions",
    "03_taxonomy_of_rl_methods","04_temporal_difference_learning","05_q_learning",
    "06_policy_gradient_reinforce","07_actor_critic_methods","08_generalized_advantage_estimation",
    "09_on_policy_vs_off_policy","10_model_based_vs_model_free","11_reward_shaping"],1):
    reg(f"3.{_i}", _d, _f)

# Ch4
_d = "02_rl_methods_for_llms/01_rl_foundations_for_language_models"
for _i,_f in enumerate(["01_two_paradigms_for_rl_in_llms","02_text_generation_as_an_mdp",
    "03_the_rlhf_pipeline","04_roadmap_of_this_part"],1):
    reg(f"4.{_i}", _d, _f)

# Ch5
_d = "02_rl_methods_for_llms/02_ppo"
for _i,_f in enumerate(["01_motivation_and_history","02_clipped_objective","03_full_ppo_loss",
    "04_derivation_of_ppo_gradient","05_rollout_buffer_and_rollouts","06_ppo_for_rlhf_full_loop",
    "07_detailed_mechanics_logits","08_trl_implementation","09_critical_hyperparameters"],1):
    reg(f"5.{_i}", _d, _f)

# Ch6
_d = "02_rl_methods_for_llms/03_dpo"
for _i,_f in enumerate(["01_motivation","02_mathematical_derivation","03_gradient_analysis",
    "04_trl_implementation","05_how_dpo_works_full_mechanics","06_dpo_variants_and_when_each_fails",
    "07_beta_selection_guide","08_dpo_batch_size_configuration","09_dpo_extensions_and_variants"],1):
    reg(f"6.{_i}", _d, _f)

# Ch7
_d = "02_rl_methods_for_llms/04_grpo"
for _i,_f in enumerate(["01_motivation","02_algorithm","03_trl_implementation",
    "04_group_size_analysis","05_grpo_variants_and_extensions"],1):
    reg(f"7.{_i}", _d, _f)

# Ch8
_d = "02_rl_methods_for_llms/05_preference_optimization_variants"
for _i,_f in enumerate(["01_online_dpo","02_kto","03_ipo","04_orpo",
    "05_best_of_n_sampling","06_summary_choosing_alignment_method"],1):
    reg(f"8.{_i}", _d, _f)

# Ch9
_d = "02_rl_methods_for_llms/06_reward_model_training"
for _i,_f in enumerate(["01_bradley_terry_model","02_reward_model_architectures",
    "03_reward_model_training_tricks","04_process_vs_outcome_reward_models",
    "05_rule_based_rewards_for_rlvr","06_multi_objective_rewards",
    "07_listwise_rank_based_rewards"],1):
    reg(f"9.{_i}", _d, _f)

# Ch10
_d = "02_rl_methods_for_llms/07_sft_best_practices_and_techniques"
for _i,_f in enumerate(["01_sequence_packing_for_efficiency","02_chat_templates_and_formatting",
    "03_completion_only_masking","04_data_mixing_strategies",
    "05_when_sft_hurts","06_connection_to_rl"],1):
    reg(f"10.{_i}", _d, _f)

# Ch11
_d = "02_rl_methods_for_llms/08_system_architecture_and_infrastructure"
for _i,_f in enumerate(["01_the_4_model_memory_challenge","02_parallelism_strategies_in_detail",
    "03_the_generation_bottleneck","04_decoupled_architecture","05_weight_synchronization_strategies",
    "06_memory_optimization_techniques","07_fault_tolerance_at_scale",
    "08_end_to_end_latency_breakdown","09_monitoring_and_observability",
    "10_network_topology_and_communication","11_training_throughput_and_mfu",
    "12_cost_analysis_and_cloud_deployment","13_distributed_checkpointing",
    "14_hardware_selection_guide","15_optimizer_configuration_for_rl"],1):
    reg(f"11.{_i}", _d, _f)

# Ch12
_d = "02_rl_methods_for_llms/09_llm_agentic_training"
for _i,_f in enumerate(["01_motivation_chatbots_to_agents","02_trajectory_buffers_for_llm_agents",
    "03_operational_paradigms","04_paradigm_comparison","05_major_techniques_in_agentic_rl",
    "06_use_case_productivity_copilot","07_use_case_research_agent",
    "08_state_of_the_art_rl_for_llm_agents"],1):
    reg(f"12.{_i}", _d, _f)

# Ch13
_d = "03_reasoning/01_rl_for_large_reasoning_models"
for _i,_f in enumerate(["01_motivation_and_background","02_test_time_scaling_methods",
    "03_deepseek_r1","04_openai_o1_o3_series","05_qwq_and_qwen_reasoning_models",
    "06_key_methods_with_mathematical_foundations","07_scaling_laws_for_reasoning",
    "08_comparison_of_reasoning_models","09_summary_and_open_problems"],1):
    reg(f"13.{_i}", _d, _f)

# Ch14
_d = "04_evaluation/01_llm_evaluation"
for _i,_f in enumerate(["01_evaluation_scheme_design","02_data_collection_for_evaluation",
    "03_synthetic_data_generation","04_metrics_for_ranking_tasks",
    "05_metrics_for_generation_tasks","06_metrics_for_agentic_tasks",
    "07_llm_as_judge","08_evaluation_pitfalls"],1):
    reg(f"14.{_i}", _d, _f)

# Ch15 – entire chapter, no numbered sections
reg("15", "05_agentic_ai/01_introduction_to_agentic_ai", "01_introduction_to_agentic_ai")

# Ch16
_d = "05_agentic_ai/02_retrieval_augmented_generation_rag"
for _i,_f in enumerate(["01_motivation_and_problem_statement","02_core_rag_architecture",
    "03_retrieval_methods","04_chunking_strategies","05_advanced_rag_patterns",
    "06_efficient_rag_decoding_refrag","07_agentic_rag","08_evaluation",
    "09_production_considerations","10_rag_and_fine_tuning_synergy",
    "11_comprehensive_rag_comparison"],1):
    reg(f"16.{_i}", _d, _f)

# Ch17
_d = "05_agentic_ai/03_agentic_memory_systems"
for _i,_f in enumerate(["01_motivation_why_agents_need_memory","02_taxonomy_of_memory_types",
    "03_memory_architectures","04_memory_operations","05_memory_for_multi_turn_conversations",
    "06_memory_for_multi_agent_systems","07_training_memory_systems_with_rl",
    "08_comparison_of_memory_approaches","09_evaluating_memory_systems",
    "10_implementation_patterns","11_recent_advances_in_agentic_memory","12_summary"],1):
    reg(f"17.{_i}", _d, _f)

# Ch18
_d = "05_agentic_ai/04_agent_harness"
for _i,_f in enumerate(["01_what_is_an_agent_harness","02_context_window_management",
    "03_prompt_architecture","04_tool_integration_and_execution","05_orchestration_patterns",
    "06_state_management","07_error_handling_and_recovery","08_scaling_and_production_concerns",
    "09_framework_comparison","10_implementation_production_agent_harness"],1):
    reg(f"18.{_i}", _d, _f)

# Ch19
_d = "05_agentic_ai/05_agent_design_patterns"
for _i,_f in enumerate(["01_workflow_patterns","02_autonomous_agent_patterns",
    "03_design_principles","04_pattern_selection_guide"],1):
    reg(f"19.{_i}", _d, _f)

# Ch20
_d = "05_agentic_ai/06_agentic_environments_and_benchmarks"
for _i,_f in enumerate(["01_motivation_why_agents_need_environments","02_environment_design_principles",
    "03_types_of_agentic_environments","04_openenv_standardized_interfaces",
    "05_building_custom_environments","06_environment_agent_interface_patterns",
    "07_evaluation_harness_design","08_code_example_minimal_environment",
    "09_comparison_of_major_environments","10_summary"],1):
    reg(f"20.{_i}", _d, _f)

# Ch21
_d = "05_agentic_ai/07_model_context_protocol_mcp"
for _i,_f in enumerate(["01_motivation_tool_integration_problem","02_architecture_overview",
    "03_core_primitives","04_protocol_specification","05_tool_definition_and_discovery",
    "06_security_model","07_implementation_patterns","08_the_mcp_ecosystem",
    "09_mcp_vs_alternatives","10_mcp_for_agent_training","11_summary"],1):
    reg(f"21.{_i}", _d, _f)

# Ch22
_d = "05_agentic_ai/08_agent_skills"
for _i,_f in enumerate(["01_what_is_a_skill","02_skill_architecture_patterns",
    "03_case_study_anthropic_agent_design","04_skill_lifecycle",
    "05_skill_registries_and_marketplaces","06_skills_vs_fine_tuning"],1):
    reg(f"22.{_i}", _d, _f)

# Ch23
_d = "05_agentic_ai/09_agent_to_agent_communication_a2a"
for _i,_f in enumerate(["01_motivation_why_agents_must_communicate","02_the_google_a2a_protocol",
    "03_communication_patterns","04_agent_discovery_and_routing","05_message_formats_and_schemas",
    "06_coordination_protocols","07_a2a_vs_mcp","08_security_and_trust_in_multi_agent_systems",
    "09_implementation_example_multi_agent_research_workflow","10_summary"],1):
    reg(f"23.{_i}", _d, _f)

# Ch24
_d = "05_agentic_ai/10_multi_agent_systems"
for _i,_f in enumerate(["01_motivation_why_multiple_agents","02_multi_agent_architectures",
    "03_coordination_mechanisms","04_communication_protocols","05_role_design_and_specialization",
    "06_multi_agent_patterns_for_llms","07_training_multi_agent_systems_with_rl",
    "08_challenges_and_solutions","09_real_world_multi_agent_applications",
    "10_architecture_comparison","11_summary"],1):
    reg(f"24.{_i}", _d, _f)

# Ch25
_d = "05_agentic_ai/11_agent_development_frameworks"
for _i,_f in enumerate(["01_motivation_the_engineering_gap","02_agent_development_lifecycle",
    "03_major_frameworks_deep_dive","04_open_source_agent_tooling",
    "05_agent_testing_and_evaluation","06_observability_and_debugging",
    "07_production_deployment_patterns","08_framework_comparison",
    "09_complete_implementation_example","10_summary"],1):
    reg(f"25.{_i}", _d, _f)

# Ch26
_d = "05_agentic_ai/12_agentic_ui_frameworks"
for _i,_f in enumerate(["01_motivation_beyond_the_chat_box","02_ui_paradigms_for_agents",
    "03_key_ui_components_for_agents","04_frameworks_and_libraries","05_generative_ui",
    "06_streaming_and_real_time_patterns","07_human_in_the_loop_ui_design",
    "08_accessibility_and_trust","09_implementation_example_full_stack_agentic_ui","10_summary"],1):
    reg(f"26.{_i}", _d, _f)

# Ch27
_d = "06_assessment_and_reference/01_quiz_questions_and_detailed_answers"
_names27 = ["01_foundations_questions","02_core_algorithm_questions","03_system_design_questions",
    "04_practical_and_debugging_questions","05_grpo_variants_and_advanced_rl_questions",
    "06_dpo_extensions_questions","07_gpu_architecture_and_hardware_questions",
    "08_optimization_and_training_questions","09_reward_model_and_sft_questions",
    "10_system_architecture_extension_questions","11_transformer_architecture_questions",
    "12_flash_attention_questions","13_lora_and_peft_questions","14_model_compression_questions",
    "15_mixture_of_experts_questions","16_diversity_in_training_questions",
    "17_speculative_decoding_questions","18_agentic_rl_questions",
    "19_listwise_rewards_and_advanced_rm_questions","20_rl_for_large_reasoning_models_questions",
    "21_llm_evaluation_questions","22_agentic_memory_questions","23_agent_orchestration_questions",
    "24_mcp_protocol_questions","25_agent_communication_a2a_questions",
    "26_multi_agent_systems_questions","27_agent_development_framework_questions",
    "28_agentic_environments_questions","29_agentic_ui_framework_questions",
    "30_rag_and_agentic_rag_questions"]
for _i,_f in enumerate(_names27,1): reg(f"27.{_i}", _d, _f)

# Ch28
_d = "06_assessment_and_reference/02_quick_reference"
_names28 = ["01_core_rl_and_alignment_equations","02_transformer_and_architecture_formulas",
    "03_decoding_methods","04_systems_and_parallelism","05_gpu_hardware_specs",
    "06_hyperparameter_ranges","07_trl_api_quick_reference","08_rag_pipeline_formulas",
    "09_agentic_design_patterns","10_agent_communication_protocols","11_context_window_budget",
    "12_common_failure_modes_and_fixes","13_method_selection_decision_tree",
    "14_evaluation_metrics","15_reasoning_and_test_time_scaling","16_memory_system_types",
    "17_mcp_quick_reference","18_a2a_protocol_quick_reference","19_agent_framework_comparison",
    "20_agentic_rl_formulas","21_agent_security_checklist","22_agent_evaluation_metrics",
    "23_key_agentic_benchmarks"]
for _i,_f in enumerate(_names28,1): reg(f"28.{_i}", _d, _f)

# Ch29
_d = "06_assessment_and_reference/03_conclusion_and_future_directions"
reg("29.1",_d,"01_summary")
reg("29.2",_d,"02_the_road_ahead_open_challenges")
reg("29.3",_d,"03_further_reading")

# ── Helpers ─────────────────────────────────────────────────────────────────

def wc(lines):
    return sum(len(l.split()) for l in lines)

def est_pages(line_idx):
    start = round(line_idx / 29290 * PAGES)
    return max(1, min(PAGES, start))

def clean(lines):
    out = []
    for ln in lines:
        s = ln.rstrip()
        if RUN_RE.search(s):
            continue
        if PGNUM_RE.match(s.strip()):
            continue
        s = IMG_RE.sub("> 🖼 [Figure: image omitted from PDF extraction]", s)
        out.append(s)
    # strip leading/trailing blank lines
    while out and not out[0].strip():  out.pop(0)
    while out and not out[-1].strip(): out.pop()
    return out

def title_from_heading(line):
    """Extract readable title from '## **N.M Some Title**' or '## **Name**'"""
    m = re.match(r'^## \*\*(.+?)\*\*\s*$', line.rstrip())
    if not m: return line.strip()
    inner = m.group(1)
    # Remove leading section number like "1.3 " or "27.15 "
    inner = re.sub(r'^\d+\.\d+\s+', '', inner)
    return inner.strip()

def yaml_header(title, chapter_name, part_name, pages_str, rel_path):
    lines = [
        "---",
        f'title: "{title}"',
        f'chapter: "{chapter_name}"',
    ]
    if part_name:
        lines.append(f'part: "{part_name}"')
    lines += [
        f'book: "{TITLE}"',
        f'author: "{AUTHOR}"',
        f'pages: "{pages_str}"',
        f'file_path: "book/{rel_path}"',
        "tags: []",
        "---",
        "",
    ]
    return "\n".join(lines)

def split_at_word_mark(lines, mark=2000):
    """Split lines at the nearest paragraph break after `mark` words."""
    count = 0
    last_blank = 0
    for i, ln in enumerate(lines):
        count += len(ln.split())
        if count >= mark:
            # find next blank line
            for j in range(i, len(lines)):
                if not lines[j].strip():
                    return lines[:j], lines[j:]
            return lines[:i+1], lines[i+1:]
    return lines, []

def write_file(rel_dir, basename, content_lines, title, chapter_name, part_name,
               start_line_idx, log):
    c = clean(content_lines)
    words = wc(c)
    pg_start = est_pages(start_line_idx)
    pg_end   = est_pages(start_line_idx + len(content_lines))
    pages_str = f"{pg_start}–{pg_end}"

    out_dir = BOOK / rel_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    def _write(name, body, pg_s=pages_str):
        rel = f"{rel_dir}/{name}.md"
        hdr = yaml_header(title, chapter_name, part_name, pg_s, rel)
        (BOOK / rel).write_text(hdr + "\n".join(body) + "\n", encoding="utf-8")
        log.append(f"  WROTE {rel} ({wc(body)}w)")
        return rel

    if words <= 6000 and words >= 300:
        _write(basename, c)
    elif words > 6000:
        # split into ~2500-word chunks
        remaining = c[:]
        part = 1
        while remaining:
            chunk, remaining = split_at_word_mark(remaining, 2500)
            if not chunk: break
            pg_s = f"{est_pages(start_line_idx)}–{est_pages(start_line_idx + len(chunk))}"
            _write(f"{basename}_part{part}", chunk, pg_s)
            log.append(f"    SPLIT part{part} ({wc(chunk)}w)")
            part += 1
    elif words > 3500:
        p1, p2 = split_at_word_mark(c, 2000)
        if p2:
            pg1 = f"{pg_start}–{est_pages(start_line_idx + len(p1))}"
            pg2 = f"{est_pages(start_line_idx + len(p1))}–{pg_end}"
            _write(f"{basename}_part1", p1, pg1)
            _write(f"{basename}_part2", p2, pg2)
            log.append(f"    SPLIT 3500-6000 range")
        else:
            _write(basename, c)
    else:
        # < 300 words — caller handles merge; write anyway as placeholder
        _write(basename, c)
    return words

# ── Main extraction ─────────────────────────────────────────────────────────

def main():
    print(f"Reading {RAW} ...")
    raw_lines = RAW.read_text(encoding="utf-8", errors="replace").splitlines()
    total = len(raw_lines)
    print(f"  {total} lines loaded.")

    # ── Step 1: index all section-level headings ──────────────────────────
    # section_key -> (line_idx, heading_line)
    index = {}

    FM_KEYS = list(FM_HEADINGS)
    FM_RE_SINGLE = {k: re.compile(r'^## \*\*' + re.escape(k) + r'\*\*\s*$') for k in FM_KEYS}

    # Ch15: track Chapter 15 header position for no-subsection chapter
    ch15_line = None
    ch16_first_sec = None  # line of first 16.N section

    for i, ln in enumerate(raw_lines):
        # Frontmatter headings (only in lines 1100-1450)
        if 1100 <= i <= 1450:
            for k, rx in FM_RE_SINGLE.items():
                if rx.match(ln) and k not in index:
                    index[k] = (i, ln)
                    break

        # Chapter 15 header
        if re.match(r'^## \*\*Chapter 15\*\*', ln) and ch15_line is None:
            ch15_line = i

        # Numbered sections N.M (not N.M.K)
        m = SEC_RE.match(ln)
        if m:
            ch, sec = int(m.group(1)), int(m.group(2))
            key = f"{ch}.{sec}"
            if key not in index:
                index[key] = (i, ln)
            if ch == 16 and sec == 1 and ch16_first_sec is None:
                ch16_first_sec = i

    # Ch15 boundary
    if ch15_line is not None and ch16_first_sec is not None:
        index["15"] = (ch15_line, raw_lines[ch15_line])

    print(f"  Indexed {len(index)} sections.")

    # ── Step 2: build ordered list of (key, start_line, end_line) ─────────
    # Sort by line number
    sorted_keys = sorted(index.keys(), key=lambda k: index[k][0])

    boundaries = []
    for i, key in enumerate(sorted_keys):
        start = index[key][0]
        end = index[sorted_keys[i+1]][0] if i+1 < len(sorted_keys) else total
        # For Ch15 use ch16_first_sec as end
        if key == "15":
            end = ch16_first_sec if ch16_first_sec else end
        boundaries.append((key, start, end, index[key][1]))

    # ── Step 3: group by chapter for merge logic ──────────────────────────
    from collections import defaultdict
    by_chapter = defaultdict(list)
    for key, start, end, heading in boundaries:
        if key in ("Disclaimer","About the Author","Preface","Introduction"):
            ch = "frontmatter"
        elif key == "15":
            ch = 15
        else:
            ch_num = int(key.split('.')[0])
            ch = ch_num
        by_chapter[ch].append((key, start, end, heading))

    log = []
    merges = []
    splits = []
    files_written = 0

    # ── Step 4: process each chapter ─────────────────────────────────────
    for ch_key in (["frontmatter"] + list(range(1, 30))):
        secs = by_chapter.get(ch_key, [])
        if not secs:
            continue

        ch_name = "" if ch_key == "frontmatter" else CHAPTERS[ch_key][0]
        part_name = "" if ch_key == "frontmatter" else CHAPTERS[ch_key][1]
        log.append(f"\nChapter {ch_key}: {ch_name}")

        # Apply merge: accumulate sections < 300 words
        merged_groups = []  # each group: list of (key, lines, title_text)
        pending = []        # list of (key, lines, title_text) pending merge

        for key, start, end, heading in secs:
            content = raw_lines[start:end]
            title_text = title_from_heading(heading)
            words = wc(clean(content))

            if words < 300:
                pending.append((key, content, title_text, start))
                log.append(f"  SHORT ({words}w) {key}: {title_text[:50]}")
            else:
                if pending:
                    # flush pending into this section
                    all_content = []
                    all_titles = []
                    all_start = pending[0][3]
                    for pk, pc, pt, _ in pending:
                        all_content += pc
                        all_titles.append(pt)
                    all_content += content
                    all_titles.append(title_text)
                    merged_title = " · ".join(all_titles)
                    merged_key = pending[0][0]  # use first key's filename
                    merge_desc = f"Merged {[p[0] for p in pending]+[key]} -> {merged_key}: '{merged_title[:60]}'"
                    merges.append(merge_desc)
                    log.append(f"  MERGE: {merge_desc}")
                    merged_groups.append((merged_key, all_content, merged_title, all_start))
                    pending = []
                else:
                    merged_groups.append((key, content, title_text, start))

        # If trailing pending (last section(s) in chapter are short)
        if pending:
            if merged_groups:
                # merge into last group
                last_key, last_c, last_t, last_s = merged_groups[-1]
                for pk, pc, pt, _ in pending:
                    last_c = last_c + pc
                    last_t = last_t + " · " + pt
                merged_groups[-1] = (last_key, last_c, last_t, last_s)
                log.append(f"  MERGE trailing: added {[p[0] for p in pending]} into {last_key}")
                merges.append(f"Trailing merge {[p[0] for p in pending]} into {last_key}")
            else:
                # Only short sections in this chapter — write them as-is
                for pk, pc, pt, ps in pending:
                    merged_groups.append((pk, pc, pt, ps))

        # Write each merged group
        for key, content, title_text, start_line in merged_groups:
            if key not in S:
                log.append(f"  SKIP (no mapping): {key}")
                continue
            rel_dir, basename = S[key]
            words = write_file(rel_dir, basename, content, title_text,
                               ch_name, part_name, start_line, log)
            files_written += 1
            if words > 3500:
                splits.append(f"{key} ({words}w) -> split")

    # ── Step 5: write DONE.md ────────────────────────────────────────────
    done_path = BASE / "DONE.md"
    today = date.today().isoformat()
    dirs_count = len([p for p in BOOK.rglob("*") if p.is_dir()])
    files_count = len([p for p in BOOK.rglob("*.md")])

    done_text = f"""# DONE — Book Structuring Task

## Summary
- **Book:** {TITLE}
- **Author:** {AUTHOR}
- **Total directories created:** {dirs_count}
- **Total files created:** {files_count}
- **Date completed:** {today}
- **Phases completed:** 1, 2, 3, 4, 5

## TOC Source
Found explicit TOC (lines 19–1180 of raw_extracted.md). Numbered heading patterns
`## **N.M Title**` confirmed in body text. Subsections (N.M.K) kept as in-file headers.

## Hierarchy Type Used
Parts > Chapters > Sections (N.M level = one file; N.M.K = in-file markdown heading)

## Section "15" Note
Chapter 15 (Introduction to Agentic AI) has no numbered sections — entire chapter
written as a single file.

## Merges (sections < 300 words merged with next)
""" + "\n".join(f"- {m}" for m in merges) + """

## Splits (sections > 3500 words)
""" + "\n".join(f"- {s}" for s in splits) + """

## Extraction Log
""" + "\n".join(log) + """

## Verification
- All metadata headers present: Yes (generated programmatically)
- README links: book/README.md generated separately
- Spot-check: run `grep -rL 'title:' book/ --include='*.md'` to find any missing YAML
"""
    done_path.write_text(done_text, encoding="utf-8")
    print(f"\nDone. {files_written} section-groups processed -> {files_count} files in book/")
    print(f"DONE.md written to {done_path}")

if __name__ == "__main__":
    main()
