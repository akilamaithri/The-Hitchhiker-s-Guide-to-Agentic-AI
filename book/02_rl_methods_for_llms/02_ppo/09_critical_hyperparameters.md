---
title: "5.9 Critical Hyperparameters"
chapter: "Chapter 5 — PPO: Proximal Policy Optimization"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "139–140"
file_path: "book/02_rl_methods_for_llms/02_ppo/09_critical_hyperparameters.md"
tags: []
---

# 5.9 Critical Hyperparameters

| Parameter | Typical | Effect of Getting It Wrong |
|---|---|---|
| `cliprange` | 0.2 | Too low: no learning. Too high: instability. |
| `init_kl_coef` | 0.01–0.1 | Too low: reward hacking. Too high: stuck at SFT. |
| `target_kl` | 4–8 | Adaptive controller target. Lower = conservative. |
| `ppo_epochs` | 4 | Too many: overfits to batch. Too few: wastes gen compute. |
| `learning_rate` | 1−5×10−6 | Too high: catastrophic forgetting. |
| `batch_size` | 64–256 | Larger = smoother gradients, more gen compute. |
| `temperature` | 0.7–1.0 | Lower: less exploration. Higher: noisier advantages. |
