---
type: index
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
total_files: 249
generated: "2026-07-06"
---

# The Hitchhiker's Guide to Agentic AI: From Foundations to Systems — Structured Markdown Index

> **Author:** Haggai Roitman · **Source:** PDF extraction · **Files:** 249 sections

## How to Use This Index with LLMs

- **Broad question about the book** → load `README.md` + 2–3 relevant section files
- **Deep dive on a topic** → load the full chapter directory
- **Specific lookup** → use the Quick Reference below to find the right file
- **Full book context** → load `README.md` and request sections as needed

Each section file is self-contained with a metadata header.
Total estimated tokens across all files: ~284,777 tokens.

---

## Contents

### 00 · Front Matter

- [Disclaimer · About the Author · Preface](./00_frontmatter/01_disclaimer.md)
- [About the Author](./00_frontmatter/02_about_the_author.md)
- [Preface](./00_frontmatter/03_preface.md)
- [Introduction](./00_frontmatter/04_introduction.md)

---

### Part I · Foundations

**Covers LLM architecture, GPU systems, and reinforcement learning fundamentals.**

#### Chapter 1 — LLM Architecture and Optimization Methods
**Tokenization, transformers, attention, optimization algorithms, LoRA, MoE, decoding, safety.**
- [How LLMs Work: An Intuitive Overview · Tokenization](./01_foundations/01_llm_architecture_and_optimization_methods/01_how_llms_work.md)
- [The Transformer Architecture (Part 1)](./01_foundations/01_llm_architecture_and_optimization_methods/03_transformer_architecture_part1.md)
- [The Transformer Architecture (Part 2)](./01_foundations/01_llm_architecture_and_optimization_methods/03_transformer_architecture_part2.md)
- [Prediction Heads: What Transformers Output](./01_foundations/01_llm_architecture_and_optimization_methods/04_prediction_heads.md)
- [Optimization Theory for LLM Training](./01_foundations/01_llm_architecture_and_optimization_methods/05_optimization_theory.md)
- [Flash Attention](./01_foundations/01_llm_architecture_and_optimization_methods/06_flash_attention.md)
- [Pretraining: Best Practices](./01_foundations/01_llm_architecture_and_optimization_methods/07_pretraining_best_practices.md)
- [Supervised Fine-Tuning (SFT)](./01_foundations/01_llm_architecture_and_optimization_methods/08_supervised_fine_tuning.md)
- [LoRA and Parameter-Efficient Fine-Tuning](./01_foundations/01_llm_architecture_and_optimization_methods/09_lora_and_peft.md)
- [Mixture of Experts (MoE)](./01_foundations/01_llm_architecture_and_optimization_methods/10_mixture_of_experts.md)
- [Diversity in LLM Training · Text Generation: Decoding Methods](./01_foundations/01_llm_architecture_and_optimization_methods/11_diversity_in_llm_training.md)
- [Text Generation: Decoding Methods](./01_foundations/01_llm_architecture_and_optimization_methods/12_text_generation_decoding.md)
- [Prompt Engineering](./01_foundations/01_llm_architecture_and_optimization_methods/13_prompt_engineering.md)
- [Model Compression Methods](./01_foundations/01_llm_architecture_and_optimization_methods/14_model_compression_methods.md)
- [Speculative Decoding Methods](./01_foundations/01_llm_architecture_and_optimization_methods/15_speculative_decoding_methods.md)
- [Hallucination Detection](./01_foundations/01_llm_architecture_and_optimization_methods/16_hallucination_detection.md)
- [LLM Safety and Responsible AI](./01_foundations/01_llm_architecture_and_optimization_methods/17_llm_safety_and_responsible_ai.md)

#### Chapter 2 — Systems Foundations for LLMs
**GPU architecture, vLLM, PagedAttention, continuous batching, prefix caching.**
- [GPU Architecture](./01_foundations/02_systems_foundations_for_llms/01_gpu_architecture.md)
- [vLLM and PagedAttention](./01_foundations/02_systems_foundations_for_llms/02_vllm_pagedattention.md)

#### Chapter 3 — Introduction to Reinforcement Learning
**MDPs, TD learning, Q-learning, policy gradients, actor-critic, GAE, reward shaping.**
- [The Markov Decision Process (MDP) · Core Concepts and Definitions · Taxonomy of RL Methods · Temporal Difference (TD) Learning](./01_foundations/03_introduction_to_reinforcement_learning/01_markov_decision_process.md)
- [Q-Learning](./01_foundations/03_introduction_to_reinforcement_learning/05_q_learning.md)
- [Actor-Critic Methods · Generalized Advantage Estimation (GAE)](./01_foundations/03_introduction_to_reinforcement_learning/07_actor_critic_methods.md)
- [On-Policy vs Off-Policy — Detailed Comparison · Model-Based vs Model-Free · Reward Shaping](./01_foundations/03_introduction_to_reinforcement_learning/09_on_policy_vs_off_policy.md)

---

### Part II · RL Methods for LLMs

**Deep-dives into PPO, DPO, GRPO, reward modeling, SFT, and distributed training infrastructure.**

#### Chapter 4 — RL Foundations for Language Models
**Text generation as MDP, RLHF pipeline, paradigm roadmap.**
- [Two Paradigms for RL in LLMs](./02_rl_methods_for_llms/01_rl_foundations_for_language_models/01_two_paradigms_for_rl_in_llms.md)
- [Text Generation as an MDP](./02_rl_methods_for_llms/01_rl_foundations_for_language_models/02_text_generation_as_an_mdp.md)
- [The RLHF Pipeline](./02_rl_methods_for_llms/01_rl_foundations_for_language_models/03_the_rlhf_pipeline.md)
- [Roadmap of This Part](./02_rl_methods_for_llms/01_rl_foundations_for_language_models/04_roadmap_of_this_part.md)

#### Chapter 5 — PPO (Proximal Policy Optimization)
**Clipped objective, GAE, rollouts, full RLHF loop, TRL implementation.**
- [Motivation and History · The Clipped Objective · Full PPO Loss · Derivation of the PPO Gradient and Update Rule](./02_rl_methods_for_llms/02_ppo/01_motivation_and_history.md)
- [5.2 The Clipped Objective · 5.3 Full PPO Loss](./02_rl_methods_for_llms/02_ppo/02_clipped_objective.md)
- [5.4 Derivation of the PPO Gradient and Update Rule](./02_rl_methods_for_llms/02_ppo/04_derivation_of_ppo_gradient.md)
- [Rollout Buffer and Rollouts](./02_rl_methods_for_llms/02_ppo/05_rollout_buffer_and_rollouts.md)
- [PPO for RLHF: The Full Loop](./02_rl_methods_for_llms/02_ppo/06_ppo_for_rlhf_full_loop.md)
- [Detailed Mechanics: Logits and Policy Updates · TRL Implementation · Critical Hyperparameters](./02_rl_methods_for_llms/02_ppo/07_detailed_mechanics_logits.md)
- [5.8 TRL Implementation](./02_rl_methods_for_llms/02_ppo/08_trl_implementation.md)
- [5.9 Critical Hyperparameters](./02_rl_methods_for_llms/02_ppo/09_critical_hyperparameters.md)

#### Chapter 6 — DPO (Direct Preference Optimization)
**Mathematical derivation, gradient analysis, TRL code, variants, beta selection.**
- [Motivation · Mathematical Derivation · Gradient Analysis · TRL Implementation · How DPO Works: Full Mechanics](./02_rl_methods_for_llms/03_dpo/01_motivation.md)
- [6.3 Gradient Analysis](./02_rl_methods_for_llms/03_dpo/03_gradient_analysis.md)
- [6.4 TRL Implementation](./02_rl_methods_for_llms/03_dpo/04_trl_implementation.md)
- [6.5 How DPO Works: Full Mechanics](./02_rl_methods_for_llms/03_dpo/05_how_dpo_works_full_mechanics.md)
- [DPO Variants and When Each Fails · DPO Batch Size Configuration and Scaling](./02_rl_methods_for_llms/03_dpo/06_dpo_variants_and_when_each_fails.md)
- [6.8 DPO Batch Size Configuration and Scaling](./02_rl_methods_for_llms/03_dpo/08_dpo_batch_size_configuration.md)
- [DPO Extensions and Variants](./02_rl_methods_for_llms/03_dpo/09_dpo_extensions_and_variants.md)

#### Chapter 7 — GRPO (Group Relative Policy Optimization)
**Algorithm, TRL implementation, group size analysis, variants.**
- [Motivation · Algorithm · TRL Implementation · Group Size Analysis · GRPO Variants and Extensions](./02_rl_methods_for_llms/04_grpo/01_motivation.md)
- [7.2 Algorithm](./02_rl_methods_for_llms/04_grpo/02_algorithm.md)
- [7.3 TRL Implementation](./02_rl_methods_for_llms/04_grpo/03_trl_implementation.md)
- [7.4 Group Size Analysis](./02_rl_methods_for_llms/04_grpo/04_group_size_analysis.md)
- [7.5 GRPO Variants and Extensions (Part 1)](./02_rl_methods_for_llms/04_grpo/05_grpo_variants_and_extensions_part1.md)
- [7.5 GRPO Variants and Extensions (Part 2)](./02_rl_methods_for_llms/04_grpo/05_grpo_variants_and_extensions_part2.md)

#### Chapter 8 — Preference Optimization Variants
**Online DPO, KTO, IPO, ORPO, best-of-N sampling.**
- [Online DPO](./02_rl_methods_for_llms/05_preference_optimization_variants/01_online_dpo.md)
- [8.2 KTO: Kahneman-Tversky Optimization](./02_rl_methods_for_llms/05_preference_optimization_variants/02_kto.md)
- [8.3 IPO: Identity Preference Optimization](./02_rl_methods_for_llms/05_preference_optimization_variants/03_ipo.md)
- [8.4 ORPO: Odds Ratio Preference Optimization](./02_rl_methods_for_llms/05_preference_optimization_variants/04_orpo.md)
- [Best-of-N Sampling (Rejection Sampling)](./02_rl_methods_for_llms/05_preference_optimization_variants/05_best_of_n_sampling.md)
- [Summary: Choosing an Alignment Method](./02_rl_methods_for_llms/05_preference_optimization_variants/06_summary_choosing_alignment_method.md)

#### Chapter 9 — Reward Model Training
**Bradley-Terry model, RM architectures, PRM vs ORM, rule-based rewards.**
- [Bradley-Terry Model Full Derivation · Reward Model Architectures](./02_rl_methods_for_llms/06_reward_model_training/01_bradley_terry_model.md)
- [Reward Model Architectures · Reward Model Training Tricks · Process Reward Models vs Outcome Reward Models](./02_rl_methods_for_llms/06_reward_model_training/02_reward_model_architectures.md)
- [Reward Model Training Tricks · Process Reward Models vs Outcome Reward Models](./02_rl_methods_for_llms/06_reward_model_training/03_reward_model_training_tricks.md)
- [Rule-Based Rewards for RLVR](./02_rl_methods_for_llms/06_reward_model_training/05_rule_based_rewards_for_rlvr.md)
- [Listwise Rank-Based Rewards](./02_rl_methods_for_llms/06_reward_model_training/07_listwise_rank_based_rewards.md)

#### Chapter 10 — SFT Best Practices
**Sequence packing, chat templates, completion masking, data mixing.**
- [Sequence Packing for Efficiency · Chat Templates and Formatting · Completion-Only Masking · Data Mixing Strategies for Multi-Task SFT](./02_rl_methods_for_llms/07_sft_best_practices_and_techniques/01_sequence_packing_for_efficiency.md)
- [Completion-Only Masking · Data Mixing Strategies for Multi-Task SFT](./02_rl_methods_for_llms/07_sft_best_practices_and_techniques/03_completion_only_masking.md)
- [When SFT Hurts – Catastrophic Forgetting and Alignment Tax](./02_rl_methods_for_llms/07_sft_best_practices_and_techniques/05_when_sft_hurts.md)
- [Connection to RL – SFT Quality Determines RL Ceiling](./02_rl_methods_for_llms/07_sft_best_practices_and_techniques/06_connection_to_rl.md)

#### Chapter 11 — System Architecture & Infrastructure
**Parallelism strategies, decoupled architecture, memory optimization, fault tolerance.**
- [The 4-Model Memory Challenge · Parallelism Strategies in Detail](./02_rl_methods_for_llms/08_system_architecture_and_infrastructure/01_the_4_model_memory_challenge.md)
- [Parallelism Strategies in Detail](./02_rl_methods_for_llms/08_system_architecture_and_infrastructure/02_parallelism_strategies_in_detail.md)
- [The Generation Bottleneck: Quantitative Analysis](./02_rl_methods_for_llms/08_system_architecture_and_infrastructure/03_the_generation_bottleneck.md)
- [Decoupled Architecture: Production Design · Weight Synchronization Strategies · Memory Optimization Techniques](./02_rl_methods_for_llms/08_system_architecture_and_infrastructure/04_decoupled_architecture.md)
- [Fault Tolerance at Scale · End-to-End Latency Breakdown · Monitoring and Observability · Network Topology and Communication Patterns](./02_rl_methods_for_llms/08_system_architecture_and_infrastructure/07_fault_tolerance_at_scale.md)
- [Network Topology and Communication Patterns](./02_rl_methods_for_llms/08_system_architecture_and_infrastructure/10_network_topology_and_communication.md)
- [Training Throughput and Model FLOPs Utilization](./02_rl_methods_for_llms/08_system_architecture_and_infrastructure/11_training_throughput_and_mfu.md)
- [Cost Analysis and Cloud Deployment · Distributed Checkpointing · Hardware Selection Guide · Optimizer Configuration for RL Training](./02_rl_methods_for_llms/08_system_architecture_and_infrastructure/12_cost_analysis_and_cloud_deployment.md)
- [Optimizer Configuration for RL Training](./02_rl_methods_for_llms/08_system_architecture_and_infrastructure/15_optimizer_configuration_for_rl.md)

#### Chapter 12 — LLM Agentic Training
**Trajectory buffers, agentic RL paradigms, use cases, state-of-the-art systems.**
- [Motivation: From Chatbots to Autonomous Agents · Trajectory Buffers for LLM Agents · Operational Paradigms](./02_rl_methods_for_llms/09_llm_agentic_training/01_motivation_chatbots_to_agents.md)
- [Trajectory Buffers for LLM Agents](./02_rl_methods_for_llms/09_llm_agentic_training/02_trajectory_buffers_for_llm_agents.md)
- [Operational Paradigms](./02_rl_methods_for_llms/09_llm_agentic_training/03_operational_paradigms.md)
- [Paradigm Comparison · Major Techniques in Agentic RL](./02_rl_methods_for_llms/09_llm_agentic_training/04_paradigm_comparison.md)
- [Use Case: Agentic RL for a Productivity Co-pilot](./02_rl_methods_for_llms/09_llm_agentic_training/06_use_case_productivity_copilot.md)
- [Use Case: Building a Research Agent from Scratch](./02_rl_methods_for_llms/09_llm_agentic_training/07_use_case_research_agent.md)
- [State-of-the-Art RL for LLM Agents](./02_rl_methods_for_llms/09_llm_agentic_training/08_state_of_the_art_rl_for_llm_agents.md)

---

### Part III · Reasoning

**How RL methods produce chain-of-thought reasoning models.**

#### Chapter 13 — RL for Large Reasoning Models
**Motivation, test-time scaling, DeepSeek-R1, OpenAI o1/o3, QwQ, scaling laws, method comparisons.**
- [Motivation and Background](./03_reasoning/01_rl_for_large_reasoning_models/01_motivation_and_background.md)
- [Test-Time Scaling Methods](./03_reasoning/01_rl_for_large_reasoning_models/02_test_time_scaling_methods.md)
- [DeepSeek-R1](./03_reasoning/01_rl_for_large_reasoning_models/03_deepseek_r1.md)
- [OpenAI o1/o3 Series](./03_reasoning/01_rl_for_large_reasoning_models/04_openai_o1_o3_series.md)
- [QwQ and Qwen Reasoning Models](./03_reasoning/01_rl_for_large_reasoning_models/05_qwq_and_qwen_reasoning_models.md)
- [Key Methods with Mathematical Foundations](./03_reasoning/01_rl_for_large_reasoning_models/06_key_methods_with_mathematical_foundations.md)
- [Scaling Laws for Reasoning](./03_reasoning/01_rl_for_large_reasoning_models/07_scaling_laws_for_reasoning.md)
- [Comparison of Reasoning Models · Summary and Open Problems](./03_reasoning/01_rl_for_large_reasoning_models/08_comparison_of_reasoning_models.md)

---

### Part IV · Evaluation

**Rigorous evaluation frameworks for ranking, generation, and agentic tasks.**

#### Chapter 14 — LLM Evaluation
**Scheme design, data collection, synthetic data, metrics (ranking/generation/agentic), LLM-as-judge, evaluation pitfalls.**
- [Evaluation Scheme Design](./04_evaluation/01_llm_evaluation/01_evaluation_scheme_design.md)
- [Data Collection for Evaluation](./04_evaluation/01_llm_evaluation/02_data_collection_for_evaluation.md)
- [Synthetic Data Generation for Evaluation](./04_evaluation/01_llm_evaluation/03_synthetic_data_generation.md)
- [Metrics for Ranking Tasks](./04_evaluation/01_llm_evaluation/04_metrics_for_ranking_tasks.md)
- [Metrics for Generation Tasks](./04_evaluation/01_llm_evaluation/05_metrics_for_generation_tasks.md)
- [Metrics for Agentic Tasks](./04_evaluation/01_llm_evaluation/06_metrics_for_agentic_tasks.md)
- [LLM-as-Judge](./04_evaluation/01_llm_evaluation/07_llm_as_judge.md)
- [Evaluation Pitfalls](./04_evaluation/01_llm_evaluation/08_evaluation_pitfalls.md)

---

### Part V · Agentic AI

**End-to-end coverage of agentic systems: RAG, memory, orchestration, protocols, multi-agent systems, and UI.**

#### Chapter 15 — Introduction to Agentic AI
**What makes an AI agent; core properties; landscape overview.**
- [Chapter 15](./05_agentic_ai/01_introduction_to_agentic_ai/01_introduction_to_agentic_ai.md)

#### Chapter 16 — Retrieval-Augmented Generation (RAG)
**Core architecture, retrieval methods, chunking, advanced patterns, agentic RAG, evaluation.**
- [Motivation and Problem Statement](./05_agentic_ai/02_retrieval_augmented_generation_rag/01_motivation_and_problem_statement.md)
- [Core RAG Architecture · Retrieval Methods](./05_agentic_ai/02_retrieval_augmented_generation_rag/02_core_rag_architecture.md)
- [16.3 Retrieval Methods](./05_agentic_ai/02_retrieval_augmented_generation_rag/03_retrieval_methods.md)
- [Chunking Strategies](./05_agentic_ai/02_retrieval_augmented_generation_rag/04_chunking_strategies.md)
- [Advanced RAG Patterns](./05_agentic_ai/02_retrieval_augmented_generation_rag/05_advanced_rag_patterns.md)
- [Efficient RAG Decoding: REFRAG · Agentic RAG](./05_agentic_ai/02_retrieval_augmented_generation_rag/06_efficient_rag_decoding_refrag.md)
- [Evaluation](./05_agentic_ai/02_retrieval_augmented_generation_rag/08_evaluation.md)
- [Production Considerations · RAG + Fine-Tuning Synergy · Comprehensive RAG Approach Comparison](./05_agentic_ai/02_retrieval_augmented_generation_rag/09_production_considerations.md)
- [16.10 RAG + Fine-Tuning Synergy](./05_agentic_ai/02_retrieval_augmented_generation_rag/10_rag_and_fine_tuning_synergy.md)
- [16.11 Comprehensive RAG Approach Comparison](./05_agentic_ai/02_retrieval_augmented_generation_rag/11_comprehensive_rag_comparison.md)

#### Chapter 17 — Agentic Memory Systems
**Memory taxonomy, architectures, operations, multi-agent memory, RL training for memory.**
- [Motivation: Why Agents Need Memory](./05_agentic_ai/03_agentic_memory_systems/01_motivation_why_agents_need_memory.md)
- [Taxonomy of Memory Types](./05_agentic_ai/03_agentic_memory_systems/02_taxonomy_of_memory_types.md)
- [Memory Architectures](./05_agentic_ai/03_agentic_memory_systems/03_memory_architectures.md)
- [Memory Operations](./05_agentic_ai/03_agentic_memory_systems/04_memory_operations.md)
- [Memory for Multi-Turn Conversations · Memory for Multi-Agent Systems](./05_agentic_ai/03_agentic_memory_systems/05_memory_for_multi_turn_conversations.md)
- [17.6 Memory for Multi-Agent Systems](./05_agentic_ai/03_agentic_memory_systems/06_memory_for_multi_agent_systems.md)
- [Training Memory Systems with Reinforcement Learning](./05_agentic_ai/03_agentic_memory_systems/07_training_memory_systems_with_rl.md)
- [Comparison of Memory Approaches · Evaluating Memory Systems](./05_agentic_ai/03_agentic_memory_systems/08_comparison_of_memory_approaches.md)
- [Implementation Patterns](./05_agentic_ai/03_agentic_memory_systems/10_implementation_patterns.md)
- [Recent Advances in Agentic Memory](./05_agentic_ai/03_agentic_memory_systems/11_recent_advances_in_agentic_memory.md)
- [Summary](./05_agentic_ai/03_agentic_memory_systems/12_summary.md)

#### Chapter 18 — Agent Harness
**Context window management, prompt architecture, tool integration, orchestration patterns.**
- [What Is an Agent Harness? · Context Window Management](./05_agentic_ai/04_agent_harness/01_what_is_an_agent_harness.md)
- [Prompt Architecture](./05_agentic_ai/04_agent_harness/03_prompt_architecture.md)
- [Tool Integration and Execution](./05_agentic_ai/04_agent_harness/04_tool_integration_and_execution.md)
- [Orchestration Patterns](./05_agentic_ai/04_agent_harness/05_orchestration_patterns.md)
- [State Management · Error Handling and Recovery](./05_agentic_ai/04_agent_harness/06_state_management.md)
- [Scaling and Production Concerns](./05_agentic_ai/04_agent_harness/08_scaling_and_production_concerns.md)
- [Framework Comparison · Implementation: Production Agent Harness](./05_agentic_ai/04_agent_harness/09_framework_comparison.md)

#### Chapter 19 — Agent Design Patterns
**Workflow patterns, autonomous agent patterns, design principles, selection guide.**
- [Workflow Patterns](./05_agentic_ai/05_agent_design_patterns/01_workflow_patterns.md)
- [Autonomous Agent Patterns · Design Principles · Pattern Selection Guide](./05_agentic_ai/05_agent_design_patterns/02_autonomous_agent_patterns.md)

#### Chapter 20 — Agentic Environments and Benchmarks
**Environment design, standardized interfaces, custom environments, evaluation harness.**
- [Motivation: Why Agents Need Environments](./05_agentic_ai/06_agentic_environments_and_benchmarks/01_motivation_why_agents_need_environments.md)
- [Environment Design Principles](./05_agentic_ai/06_agentic_environments_and_benchmarks/02_environment_design_principles.md)
- [Types of Agentic Environments](./05_agentic_ai/06_agentic_environments_and_benchmarks/03_types_of_agentic_environments.md)
- [OpenEnv: Standardized Agentic Environment Interfaces](./05_agentic_ai/06_agentic_environments_and_benchmarks/04_openenv_standardized_interfaces.md)
- [Building Custom Environments](./05_agentic_ai/06_agentic_environments_and_benchmarks/05_building_custom_environments.md)
- [Environment–Agent Interface Patterns · Evaluation Harness Design](./05_agentic_ai/06_agentic_environments_and_benchmarks/06_environment_agent_interface_patterns.md)
- [Code Example: Minimal Custom LLM Agent Environment](./05_agentic_ai/06_agentic_environments_and_benchmarks/08_code_example_minimal_environment.md)
- [Comparison of Major Agentic Environments · Summary](./05_agentic_ai/06_agentic_environments_and_benchmarks/09_comparison_of_major_environments.md)

#### Chapter 21 — Model Context Protocol (MCP)
**Architecture, primitives, tool discovery, security model, MCP ecosystem.**
- [Motivation: The Tool Integration Problem](./05_agentic_ai/07_model_context_protocol_mcp/01_motivation_tool_integration_problem.md)
- [Architecture Overview](./05_agentic_ai/07_model_context_protocol_mcp/02_architecture_overview.md)
- [Core Primitives](./05_agentic_ai/07_model_context_protocol_mcp/03_core_primitives.md)
- [Protocol Specification](./05_agentic_ai/07_model_context_protocol_mcp/04_protocol_specification.md)
- [Tool Definition and Discovery](./05_agentic_ai/07_model_context_protocol_mcp/05_tool_definition_and_discovery.md)
- [Security Model](./05_agentic_ai/07_model_context_protocol_mcp/06_security_model.md)
- [Implementation Patterns](./05_agentic_ai/07_model_context_protocol_mcp/07_implementation_patterns.md)
- [The MCP Ecosystem](./05_agentic_ai/07_model_context_protocol_mcp/08_the_mcp_ecosystem.md)
- [MCP vs. Alternatives · MCP for Agent Training](./05_agentic_ai/07_model_context_protocol_mcp/09_mcp_vs_alternatives.md)
- [21.10 MCP for Agent Training · 21.11 Summary](./05_agentic_ai/07_model_context_protocol_mcp/10_mcp_for_agent_training.md)
- [Summary](./05_agentic_ai/07_model_context_protocol_mcp/11_summary.md)

#### Chapter 22 — Agent Skills
**Skill definition, architecture patterns, Anthropic case study, lifecycle, registries.**
- [What Is a Skill? · Skill Architecture Patterns · Case Study: Anthropic’s Agent Design · Skill Lifecycle · Skill Registries and Marketplaces · Skills vs. Fine-Tuning](./05_agentic_ai/08_agent_skills/01_what_is_a_skill.md)
- [22.2 Skill Architecture Patterns](./05_agentic_ai/08_agent_skills/02_skill_architecture_patterns.md)
- [22.3 Case Study: Anthropic's Agent Design](./05_agentic_ai/08_agent_skills/03_case_study_anthropic_agent_design.md)
- [22.4 Skill Lifecycle · 22.5 Skill Registries and Marketplaces · 22.6 Skills vs. Fine-Tuning](./05_agentic_ai/08_agent_skills/04_skill_lifecycle.md)

#### Chapter 23 — Agent-to-Agent Communication (A2A)
**Google A2A protocol, communication patterns, discovery, security, implementation.**
- [Motivation: Why Agents Must Communicate](./05_agentic_ai/09_agent_to_agent_communication_a2a/01_motivation_why_agents_must_communicate.md)
- [The Google A2A Protocol](./05_agentic_ai/09_agent_to_agent_communication_a2a/02_the_google_a2a_protocol.md)
- [Communication Patterns](./05_agentic_ai/09_agent_to_agent_communication_a2a/03_communication_patterns.md)
- [Agent Discovery and Routing](./05_agentic_ai/09_agent_to_agent_communication_a2a/04_agent_discovery_and_routing.md)
- [Message Formats and Schemas](./05_agentic_ai/09_agent_to_agent_communication_a2a/05_message_formats_and_schemas.md)
- [Coordination Protocols](./05_agentic_ai/09_agent_to_agent_communication_a2a/06_coordination_protocols.md)
- [A2A vs. MCP: Complementary Protocols](./05_agentic_ai/09_agent_to_agent_communication_a2a/07_a2a_vs_mcp.md)
- [Security and Trust in Multi-Agent Systems](./05_agentic_ai/09_agent_to_agent_communication_a2a/08_security_and_trust_in_multi_agent_systems.md)
- [Implementation Example: Multi-Agent Research Workflow · Summary](./05_agentic_ai/09_agent_to_agent_communication_a2a/09_implementation_example_multi_agent_research_workflow.md)

#### Chapter 24 — Multi-Agent Systems
**Architectures, coordination mechanisms, role design, training with RL, real-world applications.**
- [Motivation: Why Multiple Agents?](./05_agentic_ai/10_multi_agent_systems/01_motivation_why_multiple_agents.md)
- [Multi-Agent Architectures](./05_agentic_ai/10_multi_agent_systems/02_multi_agent_architectures.md)
- [Coordination Mechanisms](./05_agentic_ai/10_multi_agent_systems/03_coordination_mechanisms.md)
- [Communication Protocols](./05_agentic_ai/10_multi_agent_systems/04_communication_protocols.md)
- [Role Design and Specialization](./05_agentic_ai/10_multi_agent_systems/05_role_design_and_specialization.md)
- [Multi-Agent Patterns for LLMs](./05_agentic_ai/10_multi_agent_systems/06_multi_agent_patterns_for_llms.md)
- [Training Multi-Agent Systems with Reinforcement Learning](./05_agentic_ai/10_multi_agent_systems/07_training_multi_agent_systems_with_rl.md)
- [Challenges and Solutions](./05_agentic_ai/10_multi_agent_systems/08_challenges_and_solutions.md)
- [Real-World Multi-Agent Applications · Architecture Comparison · Summary](./05_agentic_ai/10_multi_agent_systems/09_real_world_multi_agent_applications.md)

#### Chapter 25 — Agent Development Frameworks
**LangChain, LlamaIndex, CrewAI, AutoGen; testing, observability, production deployment.**
- [Motivation: The Engineering Gap](./05_agentic_ai/11_agent_development_frameworks/01_motivation_the_engineering_gap.md)
- [The Agent Development Lifecycle](./05_agentic_ai/11_agent_development_frameworks/02_agent_development_lifecycle.md)
- [Major Frameworks: A Deep Dive](./05_agentic_ai/11_agent_development_frameworks/03_major_frameworks_deep_dive.md)
- [Open-Source Agent Tooling](./05_agentic_ai/11_agent_development_frameworks/04_open_source_agent_tooling.md)
- [Agent Testing and Evaluation](./05_agentic_ai/11_agent_development_frameworks/05_agent_testing_and_evaluation.md)
- [Observability and Debugging](./05_agentic_ai/11_agent_development_frameworks/06_observability_and_debugging.md)
- [Production Deployment Patterns](./05_agentic_ai/11_agent_development_frameworks/07_production_deployment_patterns.md)
- [Framework Comparison · Complete Implementation Example: Production Research Agent](./05_agentic_ai/11_agent_development_frameworks/08_framework_comparison.md)
- [Summary](./05_agentic_ai/11_agent_development_frameworks/10_summary.md)

#### Chapter 26 — Agentic UI Frameworks
**UI paradigms, generative UI, streaming, human-in-the-loop design, full-stack implementation.**
- [Motivation: Beyond the Chat Box](./05_agentic_ai/12_agentic_ui_frameworks/01_motivation_beyond_the_chat_box.md)
- [UI Paradigms for Agents](./05_agentic_ai/12_agentic_ui_frameworks/02_ui_paradigms_for_agents.md)
- [Key UI Components for Agents](./05_agentic_ai/12_agentic_ui_frameworks/03_key_ui_components_for_agents.md)
- [Frameworks and Libraries](./05_agentic_ai/12_agentic_ui_frameworks/04_frameworks_and_libraries.md)
- [Generative UI](./05_agentic_ai/12_agentic_ui_frameworks/05_generative_ui.md)
- [Streaming and Real-Time Patterns](./05_agentic_ai/12_agentic_ui_frameworks/06_streaming_and_real_time_patterns.md)
- [Human-in-the-Loop UI Design](./05_agentic_ai/12_agentic_ui_frameworks/07_human_in_the_loop_ui_design.md)
- [Accessibility and Trust](./05_agentic_ai/12_agentic_ui_frameworks/08_accessibility_and_trust.md)
- [Implementation Example: A Full-Stack Agentic UI](./05_agentic_ai/12_agentic_ui_frameworks/09_implementation_example_full_stack_agentic_ui.md)
- [Summary](./05_agentic_ai/12_agentic_ui_frameworks/10_summary.md)

---

### Part VI · Assessment & Reference

**Quiz bank, quick-reference cheat sheets, and conclusion.**

#### Chapter 27 — Quiz Questions & Detailed Answers
**30 topic-grouped question sets covering every part of the book.**
- [Foundations Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/01_foundations_questions.md)
- [Core Algorithm Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/02_core_algorithm_questions.md)
- [System Design Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/03_system_design_questions.md)
- [Practical and Debugging Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/04_practical_and_debugging_questions.md)
- [GRPO Variants and Advanced RL Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/05_grpo_variants_and_advanced_rl_questions.md)
- [DPO Extensions Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/06_dpo_extensions_questions.md)
- [GPU Architecture and Hardware Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/07_gpu_architecture_and_hardware_questions.md)
- [Optimization and Training Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/08_optimization_and_training_questions.md)
- [Reward Model and SFT Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/09_reward_model_and_sft_questions.md)
- [System Architecture Extension Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/10_system_architecture_extension_questions.md)
- [Transformer Architecture Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/11_transformer_architecture_questions.md)
- [Flash Attention Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/12_flash_attention_questions.md)
- [LoRA and PEFT Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/13_lora_and_peft_questions.md)
- [Model Compression Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/14_model_compression_questions.md)
- [Mixture of Experts Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/15_mixture_of_experts_questions.md)
- [Diversity in Training Questions · Speculative Decoding Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/16_diversity_in_training_questions.md)
- [27.17 Speculative Decoding Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/17_speculative_decoding_questions.md)
- [Agentic RL Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/18_agentic_rl_questions.md)
- [Listwise Rewards and Advanced RM Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/19_listwise_rewards_and_advanced_rm_questions.md)
- [RL for Large Reasoning Models Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/20_rl_for_large_reasoning_models_questions.md)
- [LLM Evaluation Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/21_llm_evaluation_questions.md)
- [Agentic Memory Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/22_agentic_memory_questions.md)
- [Agent Orchestration Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/23_agent_orchestration_questions.md)
- [MCP Protocol Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/24_mcp_protocol_questions.md)
- [Agent Communication (A2A) Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/25_agent_communication_a2a_questions.md)
- [Multi-Agent Systems Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/26_multi_agent_systems_questions.md)
- [Agent Development Framework Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/27_agent_development_framework_questions.md)
- [Agentic Environments Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/28_agentic_environments_questions.md)
- [Agentic UI Framework Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/29_agentic_ui_framework_questions.md)
- [RAG and Agentic RAG Questions](./06_assessment_and_reference/01_quiz_questions_and_detailed_answers/30_rag_and_agentic_rag_questions.md)

#### Chapter 28 — Quick Reference
**Equations, formulas, hyperparameter ranges, decision trees, API references.**
- [Core RL & Alignment Equations](./06_assessment_and_reference/02_quick_reference/01_core_rl_and_alignment_equations.md)
- [Transformer & Architecture Formulas](./06_assessment_and_reference/02_quick_reference/02_transformer_and_architecture_formulas.md)
- [Decoding Methods](./06_assessment_and_reference/02_quick_reference/03_decoding_methods.md)
- [Systems & Parallelism](./06_assessment_and_reference/02_quick_reference/04_systems_and_parallelism.md)
- [GPU Hardware Specs](./06_assessment_and_reference/02_quick_reference/05_gpu_hardware_specs.md)
- [Hyperparameter Ranges](./06_assessment_and_reference/02_quick_reference/06_hyperparameter_ranges.md)
- [TRL API Quick Reference](./06_assessment_and_reference/02_quick_reference/07_trl_api_quick_reference.md)
- [RAG Pipeline Formulas](./06_assessment_and_reference/02_quick_reference/08_rag_pipeline_formulas.md)
- [Agentic Design Patterns](./06_assessment_and_reference/02_quick_reference/09_agentic_design_patterns.md)
- [Agent Communication Protocols](./06_assessment_and_reference/02_quick_reference/10_agent_communication_protocols.md)
- [Common Failure Modes & Fixes](./06_assessment_and_reference/02_quick_reference/12_common_failure_modes_and_fixes.md)
- [Method Selection Decision Tree](./06_assessment_and_reference/02_quick_reference/13_method_selection_decision_tree.md)
- [Evaluation Metrics](./06_assessment_and_reference/02_quick_reference/14_evaluation_metrics.md)
- [Reasoning & Test-Time Scaling](./06_assessment_and_reference/02_quick_reference/15_reasoning_and_test_time_scaling.md)
- [Memory System Types](./06_assessment_and_reference/02_quick_reference/16_memory_system_types.md)
- [MCP Quick Reference](./06_assessment_and_reference/02_quick_reference/17_mcp_quick_reference.md)
- [A2A Protocol Quick Reference](./06_assessment_and_reference/02_quick_reference/18_a2a_protocol_quick_reference.md)
- [Agent Framework Comparison](./06_assessment_and_reference/02_quick_reference/19_agent_framework_comparison.md)
- [Agentic RL Formulas](./06_assessment_and_reference/02_quick_reference/20_agentic_rl_formulas.md)
- [Agent Security Checklist](./06_assessment_and_reference/02_quick_reference/21_agent_security_checklist.md)
- [Agent Evaluation Metrics](./06_assessment_and_reference/02_quick_reference/22_agent_evaluation_metrics.md)
- [Key Agentic Benchmarks](./06_assessment_and_reference/02_quick_reference/23_key_agentic_benchmarks.md)

#### Chapter 29 — Conclusion and Future Directions
**Summary, open challenges, the road ahead, further reading.**
- [Summary](./06_assessment_and_reference/03_conclusion_and_future_directions/01_summary.md)
- [The Road Ahead: Open Challenges](./06_assessment_and_reference/03_conclusion_and_future_directions/02_the_road_ahead_open_challenges.md)
- [Further Reading](./06_assessment_and_reference/03_conclusion_and_future_directions/03_further_reading_part1.md)
- [Further Reading](./06_assessment_and_reference/03_conclusion_and_future_directions/03_further_reading_part2.md)
- [Further Reading](./06_assessment_and_reference/03_conclusion_and_future_directions/03_further_reading_part3.md)
- [Further Reading](./06_assessment_and_reference/03_conclusion_and_future_directions/03_further_reading_part4.md)
- [Further Reading](./06_assessment_and_reference/03_conclusion_and_future_directions/03_further_reading_part5.md)

---

## Quick Reference — Key Topics

| Topic | File(s) |
|---|---|
| PPO clipped objective & math | [02_clipped_objective.md](./02_rl_methods_for_llms/02_ppo/02_clipped_objective.md) |
| DPO mathematical derivation | [02_mathematical_derivation.md](./02_rl_methods_for_llms/03_dpo/02_mathematical_derivation.md) |
| GRPO algorithm | [02_algorithm.md](./02_rl_methods_for_llms/04_grpo/02_algorithm.md) |
| Transformer architecture | [03_transformer_architecture_part1.md](./01_foundations/01_llm_architecture_and_optimization_methods/03_transformer_architecture_part1.md) |
| Flash Attention | [06_flash_attention.md](./01_foundations/01_llm_architecture_and_optimization_methods/06_flash_attention.md) |
| LoRA / PEFT | [09_lora_and_peft.md](./01_foundations/01_llm_architecture_and_optimization_methods/09_lora_and_peft.md) |
| GPU architecture & roofline | [01_gpu_architecture.md](./01_foundations/02_systems_foundations_for_llms/01_gpu_architecture.md) |
| vLLM & PagedAttention | [02_vllm_pagedattention.md](./01_foundations/02_systems_foundations_for_llms/02_vllm_pagedattention.md) |
| RLHF pipeline | [03_the_rlhf_pipeline.md](./02_rl_methods_for_llms/01_rl_foundations_for_language_models/03_the_rlhf_pipeline.md) |
| Reward model training | [01_bradley_terry_model.md](./02_rl_methods_for_llms/06_reward_model_training/01_bradley_terry_model.md) |
| DeepSeek-R1 | [03_deepseek_r1.md](./03_reasoning/01_rl_for_large_reasoning_models/03_deepseek_r1.md) |
| OpenAI o1 / o3 | [04_openai_o1_o3_series.md](./03_reasoning/01_rl_for_large_reasoning_models/04_openai_o1_o3_series.md) |
| Test-time scaling | [02_test_time_scaling_methods.md](./03_reasoning/01_rl_for_large_reasoning_models/02_test_time_scaling_methods.md) |
| LLM evaluation metrics | [04_metrics_for_ranking_tasks.md](./04_evaluation/01_llm_evaluation/04_metrics_for_ranking_tasks.md) |
| LLM-as-judge | [07_llm_as_judge.md](./04_evaluation/01_llm_evaluation/07_llm_as_judge.md) |
| RAG architecture | [02_core_rag_architecture.md](./05_agentic_ai/02_retrieval_augmented_generation_rag/02_core_rag_architecture.md) |
| Agentic memory taxonomy | [02_taxonomy_of_memory_types.md](./05_agentic_ai/03_agentic_memory_systems/02_taxonomy_of_memory_types.md) |
| Context window management | [02_context_window_management.md](./05_agentic_ai/04_agent_harness/02_context_window_management.md) |
| Agent design patterns | [01_workflow_patterns.md](./05_agentic_ai/05_agent_design_patterns/01_workflow_patterns.md) |
| MCP protocol spec | [04_protocol_specification.md](./05_agentic_ai/07_model_context_protocol_mcp/04_protocol_specification.md) |
| A2A protocol | [02_the_google_a2a_protocol.md](./05_agentic_ai/09_agent_to_agent_communication_a2a/02_the_google_a2a_protocol.md) |
| Multi-agent architectures | [02_multi_agent_architectures.md](./05_agentic_ai/10_multi_agent_systems/02_multi_agent_architectures.md) |
| Agent framework comparison | [08_framework_comparison.md](./05_agentic_ai/11_agent_development_frameworks/08_framework_comparison.md) |
| Speculative decoding | [15_speculative_decoding_methods.md](./01_foundations/01_llm_architecture_and_optimization_methods/15_speculative_decoding_methods.md) |
| Mixture of Experts | [10_mixture_of_experts.md](./01_foundations/01_llm_architecture_and_optimization_methods/10_mixture_of_experts.md) |
| Hallucination detection | [16_hallucination_detection.md](./01_foundations/01_llm_architecture_and_optimization_methods/16_hallucination_detection.md) |
| Responsible AI & safety | [17_llm_safety_and_responsible_ai.md](./01_foundations/01_llm_architecture_and_optimization_methods/17_llm_safety_and_responsible_ai.md) |
| System infrastructure at scale | [02_parallelism_strategies.md](./02_rl_methods_for_llms/08_system_architecture_and_infrastructure/01_the_4_model_memory_challenge.md) |
| RL quick-reference equations | [01_core_rl_and_alignment_equations.md](./06_assessment_and_reference/02_quick_reference/01_core_rl_and_alignment_equations.md) |

---

## File Tree

```
book/
.obsidian/
00_frontmatter/
  ├── 01_disclaimer.md
  ├── 02_about_the_author.md
  ├── 03_preface.md
  ├── 04_introduction.md
01_foundations/
  ├── 01_llm_architecture_and_optimization_methods/
    ├── 01_how_llms_work.md
    ├── 03_transformer_architecture_part1.md
    ├── 03_transformer_architecture_part2.md
    ├── 04_prediction_heads.md
    ├── 05_optimization_theory.md
    ├── 06_flash_attention.md
    ├── 07_pretraining_best_practices.md
    ├── 08_supervised_fine_tuning.md
    ├── 09_lora_and_peft.md
    ├── 10_mixture_of_experts.md
    ├── 11_diversity_in_llm_training.md
    ├── 12_text_generation_decoding.md
    ├── 13_prompt_engineering.md
    ├── 14_model_compression_methods.md
    ├── 15_speculative_decoding_methods.md
    ├── 16_hallucination_detection.md
    ├── 17_llm_safety_and_responsible_ai.md
  ├── 02_systems_foundations_for_llms/
    ├── 01_gpu_architecture.md
    ├── 02_vllm_pagedattention.md
  ├── 03_introduction_to_reinforcement_learning/
    ├── 01_markov_decision_process.md
    ├── 05_q_learning.md
    ├── 07_actor_critic_methods.md
    ├── 09_on_policy_vs_off_policy.md
02_rl_methods_for_llms/
  ├── 01_rl_foundations_for_language_models/
    ├── 01_two_paradigms_for_rl_in_llms.md
    ├── 02_text_generation_as_an_mdp.md
    ├── 03_the_rlhf_pipeline.md
    ├── 04_roadmap_of_this_part.md
  ├── 02_ppo/
    ├── 01_motivation_and_history.md
    ├── 02_clipped_objective.md
    ├── 04_derivation_of_ppo_gradient.md
    ├── 05_rollout_buffer_and_rollouts.md
    ├── 06_ppo_for_rlhf_full_loop.md
    ├── 07_detailed_mechanics_logits.md
    ├── 08_trl_implementation.md
    ├── 09_critical_hyperparameters.md
  ├── 03_dpo/
    ├── 01_motivation.md
    ├── 03_gradient_analysis.md
    ├── 04_trl_implementation.md
    ├── 05_how_dpo_works_full_mechanics.md
    ├── 06_dpo_variants_and_when_each_fails.md
    ├── 08_dpo_batch_size_configuration.md
    ├── 09_dpo_extensions_and_variants.md
  ├── 04_grpo/
    ├── 01_motivation.md
    ├── 02_algorithm.md
    ├── 03_trl_implementation.md
    ├── 04_group_size_analysis.md
    ├── 05_grpo_variants_and_extensions_part1.md
    ├── 05_grpo_variants_and_extensions_part2.md
  ├── 05_preference_optimization_variants/
    ├── 01_online_dpo.md
    ├── 02_kto.md
    ├── 03_ipo.md
    ├── 04_orpo.md
    ├── 05_best_of_n_sampling.md
    ├── 06_summary_choosing_alignment_method.md
  ├── 06_reward_model_training/
    ├── 01_bradley_terry_model.md
    ├── 02_reward_model_architectures.md
    ├── 03_reward_model_training_tricks.md
    ├── 05_rule_based_rewards_for_rlvr.md
    ├── 07_listwise_rank_based_rewards.md
  ├── 07_sft_best_practices_and_techniques/
    ├── 01_sequence_packing_for_efficiency.md
    ├── 03_completion_only_masking.md
    ├── 05_when_sft_hurts.md
    ├── 06_connection_to_rl.md
  ├── 08_system_architecture_and_infrastructure/
    ├── 01_the_4_model_memory_challenge.md
    ├── 02_parallelism_strategies_in_detail.md
    ├── 03_the_generation_bottleneck.md
    ├── 04_decoupled_architecture.md
    ├── 07_fault_tolerance_at_scale.md
    ├── 10_network_topology_and_communication.md
    ├── 11_training_throughput_and_mfu.md
    ├── 12_cost_analysis_and_cloud_deployment.md
    ├── 15_optimizer_configuration_for_rl.md
  ├── 09_llm_agentic_training/
    ├── 01_motivation_chatbots_to_agents.md
    ├── 02_trajectory_buffers_for_llm_agents.md
    ├── 03_operational_paradigms.md
    ├── 04_paradigm_comparison.md
    ├── 06_use_case_productivity_copilot.md
    ├── 07_use_case_research_agent.md
    ├── 08_state_of_the_art_rl_for_llm_agents.md
03_reasoning/
  ├── 01_rl_for_large_reasoning_models/
    ├── 01_motivation_and_background.md
    ├── 02_test_time_scaling_methods.md
    ├── 03_deepseek_r1.md
    ├── 04_openai_o1_o3_series.md
    ├── 05_qwq_and_qwen_reasoning_models.md
    ├── 06_key_methods_with_mathematical_foundations.md
    ├── 07_scaling_laws_for_reasoning.md
    ├── 08_comparison_of_reasoning_models.md
04_evaluation/
  ├── 01_llm_evaluation/
    ├── 01_evaluation_scheme_design.md
    ├── 02_data_collection_for_evaluation.md
    ├── 03_synthetic_data_generation.md
    ├── 04_metrics_for_ranking_tasks.md
    ├── 05_metrics_for_generation_tasks.md
    ├── 06_metrics_for_agentic_tasks.md
    ├── 07_llm_as_judge.md
    ├── 08_evaluation_pitfalls.md
05_agentic_ai/
  ├── 01_introduction_to_agentic_ai/
    ├── 01_introduction_to_agentic_ai.md
  ├── 02_retrieval_augmented_generation_rag/
    ├── 01_motivation_and_problem_statement.md
    ├── 02_core_rag_architecture.md
    ├── 03_retrieval_methods.md
    ├── 04_chunking_strategies.md
    ├── 05_advanced_rag_patterns.md
    ├── 06_efficient_rag_decoding_refrag.md
    ├── 08_evaluation.md
    ├── 09_production_considerations.md
    ├── 10_rag_and_fine_tuning_synergy.md
    ├── 11_comprehensive_rag_comparison.md
  ├── 03_agentic_memory_systems/
    ├── 01_motivation_why_agents_need_memory.md
    ├── 02_taxonomy_of_memory_types.md
    ├── 03_memory_architectures.md
    ├── 04_memory_operations.md
    ├── 05_memory_for_multi_turn_conversations.md
    ├── 06_memory_for_multi_agent_systems.md
    ├── 07_training_memory_systems_with_rl.md
    ├── 08_comparison_of_memory_approaches.md
    ├── 10_implementation_patterns.md
    ├── 11_recent_advances_in_agentic_memory.md
    ├── 12_summary.md
  ├── 04_agent_harness/
    ├── 01_what_is_an_agent_harness.md
    ├── 03_prompt_architecture.md
    ├── 04_tool_integration_and_execution.md
    ├── 05_orchestration_patterns.md
    ├── 06_state_management.md
    ├── 08_scaling_and_production_concerns.md
    ├── 09_framework_comparison.md
  ├── 05_agent_design_patterns/
    ├── 01_workflow_patterns.md
    ├── 02_autonomous_agent_patterns.md
  ├── 06_agentic_environments_and_benchmarks/
    ├── 01_motivation_why_agents_need_environments.md
    ├── 02_environment_design_principles.md
    ├── 03_types_of_agentic_environments.md
    ├── 04_openenv_standardized_interfaces.md
    ├── 05_building_custom_environments.md
    ├── 06_environment_agent_interface_patterns.md
    ├── 08_code_example_minimal_environment.md
    ├── 09_comparison_of_major_environments.md
  ├── 07_model_context_protocol_mcp/
    ├── 01_motivation_tool_integration_problem.md
    ├── 02_architecture_overview.md
    ├── 03_core_primitives.md
    ├── 04_protocol_specification.md
    ├── 05_tool_definition_and_discovery.md
    ├── 06_security_model.md
    ├── 07_implementation_patterns.md
    ├── 08_the_mcp_ecosystem.md
    ├── 09_mcp_vs_alternatives.md
    ├── 10_mcp_for_agent_training.md
    ├── 11_summary.md
  ├── 08_agent_skills/
    ├── 01_what_is_a_skill.md
    ├── 02_skill_architecture_patterns.md
    ├── 03_case_study_anthropic_agent_design.md
    ├── 04_skill_lifecycle.md
  ├── 09_agent_to_agent_communication_a2a/
    ├── 01_motivation_why_agents_must_communicate.md
    ├── 02_the_google_a2a_protocol.md
    ├── 03_communication_patterns.md
    ├── 04_agent_discovery_and_routing.md
    ├── 05_message_formats_and_schemas.md
    ├── 06_coordination_protocols.md
    ├── 07_a2a_vs_mcp.md
    ├── 08_security_and_trust_in_multi_agent_systems.md
    ├── 09_implementation_example_multi_agent_research_workflow.md
  ├── 10_multi_agent_systems/
    ├── 01_motivation_why_multiple_agents.md
    ├── 02_multi_agent_architectures.md
    ├── 03_coordination_mechanisms.md
    ├── 04_communication_protocols.md
    ├── 05_role_design_and_specialization.md
    ├── 06_multi_agent_patterns_for_llms.md
    ├── 07_training_multi_agent_systems_with_rl.md
    ├── 08_challenges_and_solutions.md
    ├── 09_real_world_multi_agent_applications.md
  ├── 11_agent_development_frameworks/
    ├── 01_motivation_the_engineering_gap.md
    ├── 02_agent_development_lifecycle.md
    ├── 03_major_frameworks_deep_dive.md
    ├── 04_open_source_agent_tooling.md
    ├── 05_agent_testing_and_evaluation.md
    ├── 06_observability_and_debugging.md
    ├── 07_production_deployment_patterns.md
    ├── 08_framework_comparison.md
    ├── 10_summary.md
  ├── 12_agentic_ui_frameworks/
    ├── 01_motivation_beyond_the_chat_box.md
    ├── 02_ui_paradigms_for_agents.md
    ├── 03_key_ui_components_for_agents.md
    ├── 04_frameworks_and_libraries.md
    ├── 05_generative_ui.md
    ├── 06_streaming_and_real_time_patterns.md
    ├── 07_human_in_the_loop_ui_design.md
    ├── 08_accessibility_and_trust.md
    ├── 09_implementation_example_full_stack_agentic_ui.md
    ├── 10_summary.md
06_assessment_and_reference/
  ├── 01_quiz_questions_and_detailed_answers/
    ├── 01_foundations_questions.md
    ├── 02_core_algorithm_questions.md
    ├── 03_system_design_questions.md
    ├── 04_practical_and_debugging_questions.md
    ├── 05_grpo_variants_and_advanced_rl_questions.md
    ├── 06_dpo_extensions_questions.md
    ├── 07_gpu_architecture_and_hardware_questions.md
    ├── 08_optimization_and_training_questions.md
    ├── 09_reward_model_and_sft_questions.md
    ├── 10_system_architecture_extension_questions.md
    ├── 11_transformer_architecture_questions.md
    ├── 12_flash_attention_questions.md
    ├── 13_lora_and_peft_questions.md
    ├── 14_model_compression_questions.md
    ├── 15_mixture_of_experts_questions.md
    ├── 16_diversity_in_training_questions.md
    ├── 17_speculative_decoding_questions.md
    ├── 18_agentic_rl_questions.md
    ├── 19_listwise_rewards_and_advanced_rm_questions.md
    ├── 20_rl_for_large_reasoning_models_questions.md
    ├── 21_llm_evaluation_questions.md
    ├── 22_agentic_memory_questions.md
    ├── 23_agent_orchestration_questions.md
    ├── 24_mcp_protocol_questions.md
    ├── 25_agent_communication_a2a_questions.md
    ├── 26_multi_agent_systems_questions.md
    ├── 27_agent_development_framework_questions.md
    ├── 28_agentic_environments_questions.md
    ├── 29_agentic_ui_framework_questions.md
    ├── 30_rag_and_agentic_rag_questions.md
  ├── 02_quick_reference/
    ├── 01_core_rl_and_alignment_equations.md
    ├── 02_transformer_and_architecture_formulas.md
    ├── 03_decoding_methods.md
    ├── 04_systems_and_parallelism.md
    ├── 05_gpu_hardware_specs.md
    ├── 06_hyperparameter_ranges.md
    ├── 07_trl_api_quick_reference.md
    ├── 08_rag_pipeline_formulas.md
    ├── 09_agentic_design_patterns.md
    ├── 10_agent_communication_protocols.md
    ├── 12_common_failure_modes_and_fixes.md
    ├── 13_method_selection_decision_tree.md
    ├── 14_evaluation_metrics.md
    ├── 15_reasoning_and_test_time_scaling.md
    ├── 16_memory_system_types.md
    ├── 17_mcp_quick_reference.md
    ├── 18_a2a_protocol_quick_reference.md
    ├── 19_agent_framework_comparison.md
    ├── 20_agentic_rl_formulas.md
    ├── 21_agent_security_checklist.md
    ├── 22_agent_evaluation_metrics.md
    ├── 23_key_agentic_benchmarks.md
  ├── 03_conclusion_and_future_directions/
    ├── 01_summary.md
    ├── 02_the_road_ahead_open_challenges.md
    ├── 03_further_reading_part1.md
    ├── 03_further_reading_part2.md
    ├── 03_further_reading_part3.md
    ├── 03_further_reading_part4.md
    ├── 03_further_reading_part5.md
```
