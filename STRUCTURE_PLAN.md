# Structure Plan

## Book Title
The Hitchhiker's Guide to Agentic AI: From Foundations to Systems

## Author
Haggai Roitman

## Hierarchy Type
Parts > Chapters > Sections

## TOC Source
Found explicit TOC (raw_extracted.md lines 19–1180). Numbered heading patterns
(`## **N.N Title**` for sections, `## **Chapter N**` for chapters, `## **Part N**`
for parts) verified against the TOC and located in the raw file via heading grep.
Sub-subsections (e.g. 1.2.1) are kept as in-file markdown headers within their
parent section file rather than split into separate files, per the "capture up to
3 levels" rule (Part / Chapter / Section).

## Line Ranges in raw_extracted.md (for Phase 3 extraction)
| Part / Chapter | Start line | End line |
|---|---|---|
| Front matter (Disclaimer→Introduction) | 1182 | 1435 |
| Part I — Foundations | 1436 | 5936 |
| Ch1 LLM Architecture and Optimization Methods | 1442 | 4749 |
| Ch2 Systems Foundations for LLMs | 4750 | 5357 |
| Ch3 Introduction to Reinforcement Learning | 5358 | 5936 |
| Part II — RL Methods for LLMs | 5937 | 12030 |
| Ch4 RL Foundations for Language Models | 5943 | 6054 |
| Ch5 PPO | 6055 | 6483 |
| Ch6 DPO | 6484 | 7215 |
| Ch7 GRPO | 7216 | 8065 |
| Ch8 Preference Optimization Variants | 8066 | 8505 |
| Ch9 Reward Model Training | 8506 | 8920 |
| Ch10 SFT Best Practices and Techniques | 8921 | 9380 |
| Ch11 System Architecture & Infrastructure at Scale | 9381 | 10540 |
| Ch12 LLM Agentic Training | 10541 | 12030 |
| Part III — Reasoning | 12031 | 13035 |
| Ch13 RL for Large Reasoning Models | 12037 | 13035 |
| Part IV — Evaluation | 13036 | 13824 |
| Ch14 LLM Evaluation | 13042 | 13824 |
| Part V — Agentic AI | 13825 | 25182 |
| Ch15 Introduction to Agentic AI | 13829 | 13902 |
| Ch16 Retrieval-Augmented Generation (RAG) | 13903 | 15191 |
| Ch17 Agentic Memory Systems | 15192 | 16402 |
| Ch18 Agent Harness | 16403 | 17699 |
| Ch19 Agent Design Patterns | 17700 | 17946 |
| Ch20 Agentic Environments and Benchmarks | 17947 | 18700 |
| Ch21 Model Context Protocol (MCP) | 18701 | 19741 |
| Ch22 Agent Skills | 19742 | 19994 |
| Ch23 Agent-to-Agent Communication (A2A) | 19995 | 21222 |
| Ch24 Multi-Agent Systems | 21223 | 22287 |
| Ch25 Agent Development Frameworks | 22288 | 24049 |
| Ch26 Agentic UI Frameworks | 24050 | 25182 |
| Part VI — Assessment & Reference | 25183 | 29290 |
| Ch27 Quiz Questions & Detailed Answers | 25189 | 27761 |
| Ch28 Quick Reference | 27762 | 28166 |
| Ch29 Conclusion and Future Directions | 28167 | 29290 |

Total lines: 29290. Page estimate for any position = round(line / 29290 * 603).

## Planned Structure
```
book/
├── README.md
├── 00_frontmatter/
│   ├── 01_disclaimer.md
│   ├── 02_about_the_author.md
│   ├── 03_preface.md
│   └── 04_introduction.md
├── 01_foundations/                              (Part I)
│   ├── 01_llm_architecture_and_optimization_methods/   (Ch1)
│   │   ├── 01_how_llms_work.md
│   │   ├── 02_tokenization.md
│   │   ├── 03_transformer_architecture_part1.md   (split likely)
│   │   ├── 03_transformer_architecture_part2.md
│   │   ├── 04_prediction_heads.md
│   │   ├── 05_optimization_theory.md
│   │   ├── 06_flash_attention.md
│   │   ├── 07_pretraining_best_practices.md
│   │   ├── 08_supervised_fine_tuning.md
│   │   ├── 09_lora_and_peft.md
│   │   ├── 10_mixture_of_experts.md
│   │   ├── 11_diversity_in_llm_training.md
│   │   ├── 12_text_generation_decoding.md
│   │   ├── 13_prompt_engineering.md
│   │   ├── 14_model_compression_methods.md
│   │   ├── 15_speculative_decoding_methods.md
│   │   ├── 16_hallucination_detection.md
│   │   └── 17_llm_safety_and_responsible_ai.md
│   ├── 02_systems_foundations_for_llms/                (Ch2)
│   │   ├── 01_gpu_architecture.md
│   │   └── 02_vllm_pagedattention.md
│   └── 03_introduction_to_reinforcement_learning/      (Ch3)
│       ├── 01_markov_decision_process.md
│       ├── 02_core_concepts_and_definitions.md
│       ├── 03_taxonomy_of_rl_methods.md
│       ├── 04_temporal_difference_learning.md
│       ├── 05_q_learning.md
│       ├── 06_policy_gradient_reinforce.md
│       ├── 07_actor_critic_methods.md
│       ├── 08_generalized_advantage_estimation.md
│       ├── 09_on_policy_vs_off_policy.md
│       ├── 10_model_based_vs_model_free.md
│       └── 11_reward_shaping.md
├── 02_rl_methods_for_llms/                       (Part II)
│   ├── 01_rl_foundations_for_language_models/          (Ch4)
│   ├── 02_ppo/                                          (Ch5)
│   ├── 03_dpo/                                          (Ch6)
│   ├── 04_grpo/                                         (Ch7)
│   ├── 05_preference_optimization_variants/            (Ch8)
│   ├── 06_reward_model_training/                       (Ch9)
│   ├── 07_sft_best_practices_and_techniques/           (Ch10)
│   ├── 08_system_architecture_and_infrastructure/      (Ch11)
│   └── 09_llm_agentic_training/                        (Ch12)
├── 03_reasoning/                                 (Part III)
│   └── 01_rl_for_large_reasoning_models/               (Ch13)
├── 04_evaluation/                                (Part IV)
│   └── 01_llm_evaluation/                              (Ch14)
├── 05_agentic_ai/                                (Part V)
│   ├── 01_introduction_to_agentic_ai/                  (Ch15)
│   ├── 02_retrieval_augmented_generation_rag/          (Ch16)
│   ├── 03_agentic_memory_systems/                      (Ch17)
│   ├── 04_agent_harness/                               (Ch18)
│   ├── 05_agent_design_patterns/                       (Ch19)
│   ├── 06_agentic_environments_and_benchmarks/         (Ch20)
│   ├── 07_model_context_protocol_mcp/                  (Ch21)
│   ├── 08_agent_skills/                                (Ch22)
│   ├── 09_agent_to_agent_communication_a2a/            (Ch23)
│   ├── 10_multi_agent_systems/                         (Ch24)
│   ├── 11_agent_development_frameworks/                (Ch25)
│   └── 12_agentic_ui_frameworks/                       (Ch26)
└── 06_assessment_and_reference/                  (Part VI)
    ├── 01_quiz_questions_and_detailed_answers/         (Ch27 — files per topic, merges likely for short topics)
    ├── 02_quick_reference/                             (Ch28 — files per topic, merges likely for short topics)
    └── 03_conclusion_and_future_directions/            (Ch29)
```

Each chapter directory's section-level files (numbered `01_`, `02_`, ...) correspond to
that chapter's `N.M` TOC entries, one file per section, with `N.M.K` subsections kept as
in-file headers. Exact final filenames for Ch27/Ch28 (whose TOC subsections are numerous
and often short) are finalized during Phase 3 based on actual word counts, applying the
merge rule for sections under 300 words. Any deviations are logged in DONE.md.

## Section Count
Estimated 180–220 files (after merges/splits applied during Phase 3).
