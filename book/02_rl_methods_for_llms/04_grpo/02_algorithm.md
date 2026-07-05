---
title: "7.2 Algorithm"
chapter: "Chapter 7 — GRPO: Group Relative Policy Optimization"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "158–159"
file_path: "book/02_rl_methods_for_llms/04_grpo/02_algorithm.md"
tags: []
---

# 7.2 Algorithm

1. For each prompt _x_, sample _G_ completions: {_y_1_, . . . , yG_} ∼ _πθ_(·|_x_)
2. Score each: _ri_ = _R_(_x, yi_)

> 🖼 [Figure: Group-normalized advantage formula]

4. Apply PPO-style clipped update using these advantages

> 🖼 [Figure: GRPO clipped policy update formula using group-normalized advantages]

## Why Group Normalization Works

**The group mean approximates** _V_(_s_): If you sample enough responses to the same prompt, their average reward is a Monte Carlo estimate of the expected reward = value function.

**Above mean = good move**: _Âi >_ 0 means this response is better than average for this prompt. Reinforce it.

**Below mean = bad move**: _Âi <_ 0 means worse than average. Suppress it.

**Normalization**: Dividing by _σG_ ensures advantages are scale-invariant across prompts with different reward ranges.

**DeepSeek-R1 breakthrough** [15]: Pure GRPO with binary correctness rewards (_r_ = 1 if answer correct, _r_ = 0 otherwise) trained on math/code spontaneously developed chain-of-thought reasoning, self-verification, and error correction — without any explicit instruction to do so.

> 🖼 [Figure 7.1: GRPO in action: G=5 responses are sampled for a single math prompt. Three are correct (r=1), two are wrong (r=0). The group mean µG=0.6 acts as the baseline; correct responses receive positive advantage (reinforced), wrong ones receive negative advantage (suppressed).]
