---
title: "7.4 Group Size Analysis"
chapter: "Chapter 7 — GRPO: Group Relative Policy Optimization"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "160–161"
file_path: "book/02_rl_methods_for_llms/04_grpo/04_group_size_analysis.md"
tags: []
---

# 7.4 Group Size Analysis

| G | Signal Quality | Compute | When to Use |
|---|---|---|---|
| 2 | Very noisy (coin flip) | Low | Never recommended — too noisy for stable learning |
| 4 | Moderate | Moderate | Quick experiments, easy tasks (pass rate >50%) |
| 8 | Good (standard) | High | Default. Good balance for most tasks |
| 16 | Excellent | Very high | Hard tasks (pass rate <20%), need many attempts to get positives |
| 32 | Near-perfect | Extreme | Only if you have massive compute and very hard task |

## Critical: Group Must Contain Both Successes and Failures

If all _G_ responses are correct (_ri_ = 1 ∀_i_): all advantages = 0, no learning signal!

If all wrong: same problem. The prompt's difficulty must match model's capability.

**Goldilocks rule**: Filter prompts to 20–80% pass rate for current model. Re-filter every 500 steps as model improves.
