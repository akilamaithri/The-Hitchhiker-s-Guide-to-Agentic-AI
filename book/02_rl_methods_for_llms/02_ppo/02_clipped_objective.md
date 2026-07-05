---
title: "5.2 The Clipped Objective · 5.3 Full PPO Loss"
chapter: "Chapter 5 — PPO: Proximal Policy Optimization"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "127–128"
file_path: "book/02_rl_methods_for_llms/02_ppo/02_clipped_objective.md"
tags: []
---

# 5.2 The Clipped Objective · 5.3 Full PPO Loss

## 5.2 The Clipped Objective

The core innovation of PPO is a clipped surrogate objective that prevents destructively large policy updates while remaining simple to implement.

> 🖼 [Figure: PPO clipped surrogate objective formula, showing min(rt(θ)Â, clip(rt(θ), 1−ε, 1+ε)Â)]

_πθ_(_at|st_) where _rt_(_θ_) = _πθ_old(_at|st_) is the probability ratio.

## Clipping Intuition — The Key Insight

The min operator creates a **pessimistic bound**:

- **Good action (** _A >_ 0 **)**: We want to increase its probability. The surrogate _rA_ grows as _r_ increases. But clip caps benefit at _r_ = 1 + _ϵ_. _"Don't get greedy on one good example."_
- **Bad action (** _A <_ 0 **)**: We want to decrease its probability. _rA_ improves as _r_ decreases. But clip caps benefit at _r_ = 1 − _ϵ_. _"Don't forget too aggressively based on one bad example."_

Net effect: policy changes by at most ±20% per update step. Prevents both catastrophic collapse and overconfident specialization.

## 5.3 Full PPO Loss

> 🖼 [Figure: Full PPO loss formula combining clipped policy loss, value loss, and entropy bonus]

- **Value loss** (_c_1 = 0_._1): Trains the critic to predict returns. Also clipped for stability.
- **Entropy bonus** (_c_2 = 0_._01): Prevents premature convergence to deterministic policy. Critical for exploration.
