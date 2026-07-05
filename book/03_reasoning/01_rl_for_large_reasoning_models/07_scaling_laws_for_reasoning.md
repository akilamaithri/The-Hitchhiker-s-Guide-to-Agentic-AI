---
title: "Scaling Laws for Reasoning"
chapter: "RL for Large Reasoning Models"
part: "Part III — Reasoning"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "266–267"
file_path: "book/03_reasoning/01_rl_for_large_reasoning_models/07_scaling_laws_for_reasoning.md"
tags: []
---
## **13.7 Scaling Laws for Reasoning**

Recent work [249, 250] has established that test-time compute scales predictably with reasoning performance, extending the classical scaling laws [251] into the inference regime.

## **13.7.1 Training Compute vs. Test-Time Compute Tradeoff**

The fundamental scaling question for reasoning models is: **given a fixed total compute budget** _C_ **total** = _C_ **train** + _N · C_ **test (where** _N_ **is the number of queries), how should compute be allocated?**

Let _A_ ( _C_ train _, C_ test) denote the accuracy of a model trained with _C_ train FLOPs and given _C_ test inference FLOPs per query. Empirically:

> 🖼 [Figure: image omitted from PDF extraction]

for constants _a, α, β >_ 0. The optimal allocation for a fixed total budget _C_ total satisfies the condition that marginal return per FLOP is equalized between training and inference:

> 🖼 [Figure: image omitted from PDF extraction]

Intuitively: one FLOP of training benefits all _N_ queries, while one FLOP of test-time benefits only one query. At the optimum, the per-query marginal value of test-time compute is _N_ times larger than training compute (because training is amortized). Applying this to Eq. [eq:reasoning_scaling_law] gives the optimal training compute fraction:

> 🖼 [Figure: image omitted from PDF extraction]

For the specific budget structure _C_ total = _C_ train + _N · C_ test, this fraction is independent of _N_ under the multiplicative accuracy model. However, in practice _α_ and _β_ are problem-dependent: for high-volume deployments (large _N_ ), even small improvements in the base model dominate, favoring training investment. For low-volume, high-stakes queries (small _N_ ), test-time compute is more cost-effective.

## **13.7.2 When to Invest in Longer Chains vs. Better Base Models**

## **Reasoning Chain Length vs. Model Capacity**

The optimal reasoning chain length _L[∗]_ for a model of capacity _C_ on a problem of difficulty _D_ satisfies:

> 🖼 [Figure: image omitted from PDF extraction]

for some _γ >_ 0. This implies:

- **Hard problems** require longer chains regardless of model size

- **Larger models** require shorter chains for the same problem difficulty

- **Diminishing returns** : Beyond _L[∗]_ , additional tokens provide no benefit and may hurt (overthinking)



The “overthinking” phenomenon—where models with very long reasoning chains perform _worse_ than those with moderate chains—has been empirically observed and is attributed to:

- Accumulation of errors in long chains (error propagation)

- Distraction from the main solution path

- Overconfidence in incorrect intermediate conclusions

## **13.7.3 Optimal Token Budget Allocation**

For a model with a fixed token budget _B_ , the allocation between “thinking” tokens _T_ think and “answering” tokens _T_ answer should satisfy:

> 🖼 [Figure: image omitted from PDF extraction]

Empirically, the optimal split is problem-dependent:

- **Simple problems** : _T_ think _[∗][/B][≈]_[0] _[.]_[3][(30%][thinking)]

- **Hard problems** : _T_ think _[∗][/B][≈]_[0] _[.]_[8][(80%][thinking)]

- **Very hard problems** : _T_ think _[∗][/B][≈]_[0] _[.]_[95][(95%][thinking,][minimal][answer)]

This motivates **adaptive thinking budgets** : allocating more tokens to harder problems, which can be estimated by the model’s uncertainty on initial solution attempts.
