#!/usr/bin/env python3
"""Generate book/README.md (Phase 4 of CLAUDE.md task)."""
import pathlib, re
from datetime import date

BASE = pathlib.Path("/Users/S4160163/Documents/Books/The-Hitchhiker-s-Guide-to-Agentic-AI")
BOOK = BASE / "book"

TITLE  = "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
AUTHOR = "Haggai Roitman"

def get_title_from_file(p):
    """Extract title from YAML header of a .md file."""
    try:
        text = p.read_text(encoding="utf-8", errors="replace")
        m = re.search(r'^title:\s*"(.+?)"', text, re.MULTILINE)
        return m.group(1) if m else p.stem
    except Exception:
        return p.stem

def file_tree_lines(root, indent=0):
    lines = []
    for item in sorted(root.iterdir()):
        prefix = "  " * indent + ("├── " if indent else "")
        if item.is_dir():
            lines.append(f"{prefix}{item.name}/")
            lines.extend(file_tree_lines(item, indent + 1))
        elif item.suffix == ".md" and item.name != "README.md":
            lines.append(f"{prefix}{item.name}")
    return lines

all_md = sorted([p for p in BOOK.rglob("*.md") if p.name != "README.md"])
total_files = len(all_md)
total_words = sum(
    sum(len(l.split()) for l in p.read_text(encoding="utf-8").splitlines())
    for p in all_md
)
est_tokens = round(total_words * 1.35)
today = date.today().isoformat()

readme = f"""---
type: index
book: "{TITLE}"
author: "{AUTHOR}"
total_files: {total_files}
generated: "{today}"
---

# {TITLE} — Structured Markdown Index

> **Author:** {AUTHOR} · **Source:** PDF extraction · **Files:** {total_files} sections

## How to Use This Index with LLMs

- **Broad question about the book** → load `README.md` + 2–3 relevant section files
- **Deep dive on a topic** → load the full chapter directory
- **Specific lookup** → use the Quick Reference below to find the right file
- **Full book context** → load `README.md` and request sections as needed

Each section file is self-contained with a metadata header.
Total estimated tokens across all files: ~{est_tokens:,} tokens.

---

## Contents

### 00 · Front Matter

"""

fm_dir = BOOK / "00_frontmatter"
for f in sorted(fm_dir.glob("*.md")):
    t = get_title_from_file(f)
    rel = f.relative_to(BOOK)
    readme += f"- [{t}](./{rel})\n"

readme += """
---

### Part I · Foundations

**Covers LLM architecture, GPU systems, and reinforcement learning fundamentals.**

"""

part1_chapters = [
    ("01_llm_architecture_and_optimization_methods", "Chapter 1 — LLM Architecture and Optimization Methods",
     "Tokenization, transformers, attention, optimization algorithms, LoRA, MoE, decoding, safety."),
    ("02_systems_foundations_for_llms", "Chapter 2 — Systems Foundations for LLMs",
     "GPU architecture, vLLM, PagedAttention, continuous batching, prefix caching."),
    ("03_introduction_to_reinforcement_learning", "Chapter 3 — Introduction to Reinforcement Learning",
     "MDPs, TD learning, Q-learning, policy gradients, actor-critic, GAE, reward shaping."),
]

for ch_dir_name, ch_label, ch_desc in part1_chapters:
    ch_dir = BOOK / "01_foundations" / ch_dir_name
    readme += f"#### {ch_label}\n**{ch_desc}**\n"
    for f in sorted(ch_dir.glob("*.md")):
        t = get_title_from_file(f)
        rel = f.relative_to(BOOK)
        readme += f"- [{t}](./{rel})\n"
    readme += "\n"

readme += """---

### Part II · RL Methods for LLMs

**Deep-dives into PPO, DPO, GRPO, reward modeling, SFT, and distributed training infrastructure.**

"""

part2_chapters = [
    ("01_rl_foundations_for_language_models", "Chapter 4 — RL Foundations for Language Models",
     "Text generation as MDP, RLHF pipeline, paradigm roadmap."),
    ("02_ppo", "Chapter 5 — PPO (Proximal Policy Optimization)",
     "Clipped objective, GAE, rollouts, full RLHF loop, TRL implementation."),
    ("03_dpo", "Chapter 6 — DPO (Direct Preference Optimization)",
     "Mathematical derivation, gradient analysis, TRL code, variants, beta selection."),
    ("04_grpo", "Chapter 7 — GRPO (Group Relative Policy Optimization)",
     "Algorithm, TRL implementation, group size analysis, variants."),
    ("05_preference_optimization_variants", "Chapter 8 — Preference Optimization Variants",
     "Online DPO, KTO, IPO, ORPO, best-of-N sampling."),
    ("06_reward_model_training", "Chapter 9 — Reward Model Training",
     "Bradley-Terry model, RM architectures, PRM vs ORM, rule-based rewards."),
    ("07_sft_best_practices_and_techniques", "Chapter 10 — SFT Best Practices",
     "Sequence packing, chat templates, completion masking, data mixing."),
    ("08_system_architecture_and_infrastructure", "Chapter 11 — System Architecture & Infrastructure",
     "Parallelism strategies, decoupled architecture, memory optimization, fault tolerance."),
    ("09_llm_agentic_training", "Chapter 12 — LLM Agentic Training",
     "Trajectory buffers, agentic RL paradigms, use cases, state-of-the-art systems."),
]

for ch_dir_name, ch_label, ch_desc in part2_chapters:
    ch_dir = BOOK / "02_rl_methods_for_llms" / ch_dir_name
    readme += f"#### {ch_label}\n**{ch_desc}**\n"
    for f in sorted(ch_dir.glob("*.md")):
        t = get_title_from_file(f)
        rel = f.relative_to(BOOK)
        readme += f"- [{t}](./{rel})\n"
    readme += "\n"

readme += """---

### Part III · Reasoning

**How RL methods produce chain-of-thought reasoning models.**

"""

ch_dir = BOOK / "03_reasoning/01_rl_for_large_reasoning_models"
readme += "#### Chapter 13 — RL for Large Reasoning Models\n**Motivation, test-time scaling, DeepSeek-R1, OpenAI o1/o3, QwQ, scaling laws, method comparisons.**\n"
for f in sorted(ch_dir.glob("*.md")):
    t = get_title_from_file(f)
    rel = f.relative_to(BOOK)
    readme += f"- [{t}](./{rel})\n"

readme += """
---

### Part IV · Evaluation

**Rigorous evaluation frameworks for ranking, generation, and agentic tasks.**

"""

ch_dir = BOOK / "04_evaluation/01_llm_evaluation"
readme += "#### Chapter 14 — LLM Evaluation\n**Scheme design, data collection, synthetic data, metrics (ranking/generation/agentic), LLM-as-judge, evaluation pitfalls.**\n"
for f in sorted(ch_dir.glob("*.md")):
    t = get_title_from_file(f)
    rel = f.relative_to(BOOK)
    readme += f"- [{t}](./{rel})\n"

readme += """
---

### Part V · Agentic AI

**End-to-end coverage of agentic systems: RAG, memory, orchestration, protocols, multi-agent systems, and UI.**

"""

part5_chapters = [
    ("01_introduction_to_agentic_ai", "Chapter 15 — Introduction to Agentic AI",
     "What makes an AI agent; core properties; landscape overview."),
    ("02_retrieval_augmented_generation_rag", "Chapter 16 — Retrieval-Augmented Generation (RAG)",
     "Core architecture, retrieval methods, chunking, advanced patterns, agentic RAG, evaluation."),
    ("03_agentic_memory_systems", "Chapter 17 — Agentic Memory Systems",
     "Memory taxonomy, architectures, operations, multi-agent memory, RL training for memory."),
    ("04_agent_harness", "Chapter 18 — Agent Harness",
     "Context window management, prompt architecture, tool integration, orchestration patterns."),
    ("05_agent_design_patterns", "Chapter 19 — Agent Design Patterns",
     "Workflow patterns, autonomous agent patterns, design principles, selection guide."),
    ("06_agentic_environments_and_benchmarks", "Chapter 20 — Agentic Environments and Benchmarks",
     "Environment design, standardized interfaces, custom environments, evaluation harness."),
    ("07_model_context_protocol_mcp", "Chapter 21 — Model Context Protocol (MCP)",
     "Architecture, primitives, tool discovery, security model, MCP ecosystem."),
    ("08_agent_skills", "Chapter 22 — Agent Skills",
     "Skill definition, architecture patterns, Anthropic case study, lifecycle, registries."),
    ("09_agent_to_agent_communication_a2a", "Chapter 23 — Agent-to-Agent Communication (A2A)",
     "Google A2A protocol, communication patterns, discovery, security, implementation."),
    ("10_multi_agent_systems", "Chapter 24 — Multi-Agent Systems",
     "Architectures, coordination mechanisms, role design, training with RL, real-world applications."),
    ("11_agent_development_frameworks", "Chapter 25 — Agent Development Frameworks",
     "LangChain, LlamaIndex, CrewAI, AutoGen; testing, observability, production deployment."),
    ("12_agentic_ui_frameworks", "Chapter 26 — Agentic UI Frameworks",
     "UI paradigms, generative UI, streaming, human-in-the-loop design, full-stack implementation."),
]

for ch_dir_name, ch_label, ch_desc in part5_chapters:
    ch_dir = BOOK / "05_agentic_ai" / ch_dir_name
    readme += f"#### {ch_label}\n**{ch_desc}**\n"
    for f in sorted(ch_dir.glob("*.md")):
        t = get_title_from_file(f)
        rel = f.relative_to(BOOK)
        readme += f"- [{t}](./{rel})\n"
    readme += "\n"

readme += """---

### Part VI · Assessment & Reference

**Quiz bank, quick-reference cheat sheets, and conclusion.**

"""

part6_chapters = [
    ("01_quiz_questions_and_detailed_answers", "Chapter 27 — Quiz Questions & Detailed Answers",
     "30 topic-grouped question sets covering every part of the book."),
    ("02_quick_reference", "Chapter 28 — Quick Reference",
     "Equations, formulas, hyperparameter ranges, decision trees, API references."),
    ("03_conclusion_and_future_directions", "Chapter 29 — Conclusion and Future Directions",
     "Summary, open challenges, the road ahead, further reading."),
]

for ch_dir_name, ch_label, ch_desc in part6_chapters:
    ch_dir = BOOK / "06_assessment_and_reference" / ch_dir_name
    readme += f"#### {ch_label}\n**{ch_desc}**\n"
    for f in sorted(ch_dir.glob("*.md")):
        t = get_title_from_file(f)
        rel = f.relative_to(BOOK)
        readme += f"- [{t}](./{rel})\n"
    readme += "\n"

readme += """---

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
"""

tree_lines = file_tree_lines(BOOK)
readme += "book/\n" + "\n".join(tree_lines) + "\n```\n"

out = BOOK / "README.md"
out.write_text(readme, encoding="utf-8")
print(f"Wrote {out} ({len(readme)} chars, {total_files} files, ~{est_tokens:,} tokens)")
