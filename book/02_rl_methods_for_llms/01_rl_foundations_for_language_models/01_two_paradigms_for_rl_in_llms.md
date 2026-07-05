---
title: "Two Paradigms for RL in LLMs"
chapter: "RL Foundations for Language Models"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "122–123"
file_path: "book/02_rl_methods_for_llms/01_rl_foundations_for_language_models/01_two_paradigms_for_rl_in_llms.md"
tags: []
---
## **4.1 Two Paradigms for RL in LLMs**

RL methods for language models fall into two broad paradigms, each suited to different goals:

**Paradigm 1: Alignment via Human Preferences (RLHF/DPO).** The original motivation for applying RL to LLMs was **alignment** —making models helpful, harmless, and honest. **Reinforcement Learning from Human Feedback (RLHF)** [9, 174, 175] trains a reward model from pairwise human judgments (“which response is better?”) and then optimizes the policy to maximize that learned reward. **DPO** [10] simplifies this by eliminating the reward model entirely, converting preferences directly into a supervised loss. Both approaches produce aligned assistants that follow instructions and respect safety constraints.

**Paradigm 2: Capability Enhancement via Verifiable Rewards (RLVR).** More recently, RL has been used not just for alignment but for **teaching new capabilities** —particularly reasoning, mathematics, and code generation. Here the reward comes not from human preferences but from **verifiable outcomes** : did the model produce the correct answer? Did the code pass all tests? DeepSeek-R1 [15] demonstrated that GRPO with rule-based rewards (format correctness + answer accuracy) can train models to develop sophisticated chain-of-thought reasoning _without any human preference data_ . This paradigm—RL from Verifiable Rewards (RLVR)—is now the dominant approach for building reasoning models and agentic systems.

## **The Shared Foundation**

Despite their different goals, both paradigms share the same core machinery:

- A **policy** _πθ_ (the LLM) that generates text autoregressively

- A **reward signal** _r_ ( _x, y_ ) (learned from preferences or computed from verification)

- A **KL constraint** against a reference policy to prevent degenerate solutions

- **Policy gradient optimization** (PPO or GRPO) to update the model toward higher reward

The chapters in this part develop each component in detail.
