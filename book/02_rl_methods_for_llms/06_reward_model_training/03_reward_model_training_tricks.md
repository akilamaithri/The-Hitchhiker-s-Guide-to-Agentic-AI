---
title: "Reward Model Training Tricks · Process Reward Models vs Outcome Reward Models"
chapter: "Chapter 9 — Reward Model Training"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "177–179"
file_path: "book/02_rl_methods_for_llms/06_reward_model_training/03_reward_model_training_tricks.md"
tags: []
---

# 9.3 Reward Model Training Tricks · 9.4 Process Reward Models vs Outcome Reward Models

## 9.3 Reward Model Training Tricks

## Reward Centering

Raw reward model outputs can have arbitrary scale and offset. Centering the rewards (subtracting the mean) stabilises RL training:

> 🖼 [Figure: reward centering equation, r_centered = r − mean(r)]

In TRL, this is implemented via the `center_rewards_coefficient` parameter, which adds a regularisation term to the reward model loss that penalises non-zero mean rewards.

## Length Bias Correction

Reward models are known to exhibit _length bias_ : they tend to assign higher rewards to longer responses, regardless of quality. This can be corrected by:

1. **Length normalisation** : divide the reward by the response length.

2. **Length-controlled training** : include length as a feature and train the model to be length-invariant.

3. **Calibration** : post-hoc regression to remove the length effect.

## Margin Losses

Adding a margin _m_ to the Bradley-Terry loss ensures the reward model assigns meaningfully different scores to preferred and dispreferred responses:

> 🖼 [Figure: margin loss equation for reward model training]

## 9.4 Process Reward Models vs Outcome Reward Models

## PRM vs ORM Comparison

> 🖼 [Figure: table comparing Process Reward Models (PRM) and Outcome Reward Models (ORM)]

| Property | ORM | PRM |
|---|---|---|
| Reward signal | Final answer only | Each reasoning step |
| Training data | (prompt, answer, correct?) | (prompt, steps, step labels) |
| Annotation cost | Low | High |
| Credit assignment | Sparse | Dense |
| Reward hacking | Easier to hack | Harder to hack |
| Best for | Simple tasks | Multi-step reasoning |
| Inference cost | Low | High (score each step) |

## When to Use PRMs

Process Reward Models are most valuable when:

- The task requires multi-step reasoning (math, code, logic).

- The final answer is binary (correct/incorrect) but intermediate steps vary in quality.

- You want to use the reward model for _search_ (e.g., beam search with step scores).

- You have access to step-level annotations (or can generate them automatically).

For simple tasks (sentiment, toxicity, factuality), ORMs are sufficient and much cheaper.

## PBRS in RLHF for LLMs

**Original reward** : Binary correctness (1 if final answer is right, 0 otherwise) — extremely sparse for multi-step reasoning.

**Potential function** : Φ( _s_ ) = partial credit from a verifier (e.g., fraction of intermediate reasoning steps that are logically valid).

**Shaped reward** : Agent gets incremental signal for each valid reasoning step while preserving the guarantee that the optimal policy still maximizes final-answer correctness.

**Practical implementations** :

- Process reward models (PRMs) that score each step in a chain-of-thought

- Intermediate compilation checks in code generation

- Partial match scores for multi-part answers

This is a direct application of Potential-Based Reward Shaping (PBRS) [173] to the LLM setting—the theoretical guarantee that shaped rewards preserve the optimal policy makes PRMs a principled approach to dense reward in reasoning tasks.

## Automatic PRM Annotation

Step-level annotations can be generated automatically using:

1. **Monte Carlo rollouts** : for each intermediate step, sample multiple completions and use the fraction that reach the correct answer as the step reward.

2. **LLM-as-judge** : use a strong LLM to evaluate each step.

3. **Formal verification** : for math/code, use a verifier to check each step.
