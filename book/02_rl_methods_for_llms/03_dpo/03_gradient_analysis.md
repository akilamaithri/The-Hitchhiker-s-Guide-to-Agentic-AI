---
title: "6.3 Gradient Analysis"
chapter: "Chapter 6 — DPO: Direct Preference Optimization"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "141–142"
file_path: "book/02_rl_methods_for_llms/03_dpo/03_gradient_analysis.md"
tags: []
---

# 6.3 Gradient Analysis

The DPO gradient decomposes as:

> 🖼 [Figure: DPO gradient decomposition formula, weighted by sigmoid of implicit reward difference]

**Interpretation**: The gradient increases probability of chosen and decreases rejected. The weight is largest when the model currently prefers the wrong answer — it focuses learning on "confusing" pairs.

## Concrete DPO Example

**Prompt**: "Explain quantum entanglement to a 10-year-old."

**Chosen** (_yw_): "Imagine you have two magic coins. When you flip one and it's heads, the other one instantly becomes tails, no matter how far apart they are!"

log _πθ_(_yw|x_) = −15.3, log _π_ref(_yw|x_) = −16.1

**Rejected** (_yl_): "Quantum entanglement is a phenomenon where two particles become correlated such that the quantum state of one particle cannot be described independently."

log _πθ_(_yl|x_) = −12.8, log _π_ref(_yl|x_) = −12.5

**Implicit rewards**: _r̂w_ = 0.1 × ((−15.3) − (−16.1)) = 0.08, _r̂l_ = 0.1 × ((−12.8) − (−12.5)) = −0.03

**Loss input**: _σ_(0.08 − (−0.03)) = _σ_(0.11) = 0.527

**Loss**: −log(0.527) = 0.64 — The model barely prefers the chosen. Gradient will push hard. After training: chosen probability increases, rejected decreases, until margin stabilizes around 1/(2_β_).
