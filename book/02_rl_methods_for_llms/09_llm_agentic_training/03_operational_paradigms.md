---
title: "Operational Paradigms"
chapter: "Chapter 12 — LLM Agentic Training"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "219–220"
file_path: "book/02_rl_methods_for_llms/09_llm_agentic_training/03_operational_paradigms.md"
tags: []
---

# 12.3 Operational Paradigms

LLM agents leverage specialized trajectory buffers through three primary optimization methodologies:

## 12.3.1 A. Self-Correction and Thought Refinement

Two representative methods in this category are STaR [223] and Reflexion [224]. When an agent fails a multi-step execution trace, the sub-optimal sequence is saved to the buffer. The framework later samples this trajectory and prompts the LLM to generate an explicit textual critique of its past performance:

> 🖼 [Figure: equation for generating a critique conditioned on a failed trajectory]

Once a corrected trajectory achieves a positive reward, it is moved to an optimal experience pool used to update the network weights via fine-tuning (SFT on successful trajectories) or RL (GRPO [14] with binary pass/fail rewards).

## STaR: Self-Taught Reasoner

1. Generate reasoning traces for a batch of problems

2. Filter: keep only traces that lead to correct answers

3. Fine-tune the model on successful traces (SFT)

4. Repeat: the improved model generates better traces in the next iteration

Each iteration bootstraps the model's reasoning ability using its own successful outputs as training data.

## Reflexion: Verbal Reinforcement Learning

1. Agent attempts a task, fails

2. Agent generates a **verbal reflection** : "I failed because I didn't check the return type before calling the API"

3. Reflection is stored in an episodic memory buffer

4. On the next attempt, reflections are injected into the prompt as lessons learned

5. No weight updates needed — pure in-context learning from self-critique

## 12.3.2 B. Off-Policy Exploration

This paradigm, exemplified by ReAct [127] and related tool-use frameworks, involves extensive autonomous exploration. During autonomous exploration (web navigation, database querying, code generation), agents log thousands of exploratory execution paths. The trajectory buffer acts as a filter:

- **Success filtering** : Only trajectories achieving the goal are kept for training.

- **Efficiency ranking** : Among successful traces, prefer the shortest/most efficient tool-use paths.

- **Diversity sampling** : Maintain a diverse set of solution strategies to prevent mode collapse.

The optimization algorithm (typically GRPO [14] or filtered SFT) computes losses exclusively over efficient, successful trajectories while discarding meandering runs.

## 12.3.3 C. Non-Parametric In-Context Learning (RAG over Experiences)

Instead of modifying neural network weights, the trajectory buffer can function as a **vector database**. Given a new user goal _G_new, the system retrieves the most relevant past experiences:

> 🖼 [Figure: equation for retrieving top-k similar past experiences via embedding similarity]

The top- _k_ similar successful historical runs are injected directly into the prompt context as few-shot demonstrations. This approach:

- Requires **zero training** — pure retrieval-augmented generation

- Adapts instantly to new tasks if similar experiences exist in the buffer

- Scales with buffer size (more experiences = better coverage)

- Complements parametric learning (use retrieval for rare cases, weights for common patterns)
