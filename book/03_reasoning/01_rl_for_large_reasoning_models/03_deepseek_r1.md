---
title: "DeepSeek-R1"
chapter: "RL for Large Reasoning Models"
part: "Part III — Reasoning"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "256–259"
file_path: "book/03_reasoning/01_rl_for_large_reasoning_models/03_deepseek_r1.md"
tags: []
---
## **13.3 DeepSeek-R1**

DeepSeek-R1 [15] is the first fully open-source large reasoning model to match or exceed OpenAI o1 on major benchmarks. Its training pipeline is technically transparent and has become the de facto reference implementation for RL-based reasoning.

## **13.3.1 Two-Stage Training Pipeline**

**Stage 1: Cold-Start Supervised Fine-Tuning** The base model (DeepSeek-V3) is first fine-tuned on a small, carefully curated dataset of long chain-of-thought examples. This “cold start” phase serves two purposes:

1. **Format initialization** : The model learns to produce reasoning in the `<think>...</think>` format before emitting a final answer.

2. **Stability** : Without cold-start SFT, pure RL from scratch on the base model produces unstable training dynamics and degenerate outputs (e.g., language mixing, repetitive loops).

The cold-start dataset contains only _∼_ thousands of examples, deliberately kept small to avoid over-constraining the reasoning style that RL will later discover.

**Stage 2: GRPO-Based Reinforcement Learning** After cold-start SFT, the model undergoes large-scale RL using Group Relative Policy Optimization (GRPO). The full GRPO objective as used in R1 is described in Section 13.3.3.



## **R1 Training Pipeline Summary**

1. **Base model** : DeepSeek-V3 (671B MoE, 37B active parameters)

2. **Cold-start SFT** : _∼_ thousands of long-CoT examples, format: `<think>...</think><answer>...</answer>`

3. **RL phase** : GRPO with verifiable rewards on math + code problems

4. **Rejection sampling** : Generate multiple solutions, keep correct ones

5. **SFT on RL outputs** : Fine-tune on high-quality RL-generated chains

6. **Final RL** : Second RL phase for alignment + helpfulness

## **13.3.2 Reward Design: Accuracy and Format Rewards**

A key design choice in R1 is the **absence of a process reward model** . Instead, R1 uses two simple, automatically computable rewards:

**Accuracy Reward** For math problems with verifiable answers:

> 🖼 [Figure: image omitted from PDF extraction]

where _y_ is the model’s final answer (extracted from `<answer>` tags) and _y[∗]_ is the ground-truth answer. The `verify` function uses symbolic math comparison (e.g., SymPy) to handle equivalent forms. For code problems, the accuracy reward is determined by passing test cases:

> 🖼 [Figure: image omitted from PDF extraction]

**Format Reward** To enforce the `<think>...</think>` structure:

> 🖼 [Figure: image omitted from PDF extraction]

## **Combined Reward**

> 🖼 [Figure: image omitted from PDF extraction]

with _λ_ fmt = 0 _._ 1 in the original implementation (small enough not to dominate, large enough to prevent format collapse).

## **No Process Reward Model**

A notable and surprising finding of R1 is that **no process reward model (PRM) is needed** . Despite the long reasoning chains, outcome-only rewards are sufficient for RL to discover highquality reasoning strategies. The authors hypothesize that the verifiable nature of math/code rewards provides sufficient signal, and that PRMs introduce their own failure modes (reward hacking at the step level). This contrasts with the approach taken by OpenAI (Section 13.4).

## **13.3.3 GRPO Formulation for R1**

GRPO [14] is a policy gradient method that avoids training a separate value network by estimating advantages from a _group_ of sampled responses. For a question _q_ , GRPO samples _G_ responses _{y_ 1 _, y_ 2 _, . . . , yG}_ from the current policy _πθ_ and computes advantages relative to the group mean.



**Group Sampling and Advantage Normalization** Given question _q_ , sample _G_ outputs:

> 🖼 [Figure: image omitted from PDF extraction]

Compute rewards _{ri}[G] i_ =1[using][the][reward][function][from][Eq.][[eq:r1_combined_reward].][The] normalized advantage for response _i_ is:

> 🖼 [Figure: image omitted from PDF extraction]

> 🖼 [Figure: image omitted from PDF extraction]

**GRPO Objective** The GRPO objective clips the probability ratio (as in PPO) and adds a KL penalty against a reference policy _π_ ref:

> 🖼 [Figure: image omitted from PDF extraction]

where:

> 🖼 [Figure: image omitted from PDF extraction]

- _ε ∈{_ 0 _._ 1 _,_ 0 _._ 2 _}_ is the PPO clipping parameter

- _β >_ 0 controls the KL penalty strength

- _|yi|_ is the length of response _i_ (length normalization prevents bias toward short responses)

**KL Penalty Formulation** The KL divergence term is computed token-by-token:

> 🖼 [Figure: image omitted from PDF extraction]

In practice, R1 uses an unbiased estimator of the KL that avoids computing _π_ ref at every step by using the approximation:

> 🖼 [Figure: image omitted from PDF extraction]

which is always non-negative and equals zero when _πθ_ = _π_ ref.

## **GRPO in Practice: Group Size and Stability**

- In R1’s training, _G_ = 8 responses are sampled per question. This is a critical hyperparameter:

   - Too small ( _G_ = 2): High variance in advantage estimates; training is noisy.

   - Too large ( _G_ = 32): Computational cost scales linearly; diminishing returns.

   - _G_ = 8: Empirically found to balance variance reduction and compute cost.

The group sampling also provides a natural **curriculum signal** : as training progresses, the model’s average reward _µr_ increases, and the variance _σr_ decreases. Problems where all _G_ responses are correct (or all wrong) contribute zero gradient, naturally focusing learning on problems at the frontier of the model’s capability.



## **13.3.4 Distillation: The R1-Distill Series**

A major practical contribution of R1 is demonstrating that **reasoning capabilities can be distilled into much smaller models** via supervised fine-tuning on R1-generated chains. The R1-Distill series (1.5B, 7B, 8B, 14B, 32B, 70B parameters) is trained by:

1. Generating long-CoT solutions to a large problem set using R1 (671B)

2. Filtering to keep only correct solutions

3. Fine-tuning smaller base models (Qwen2.5, Llama-3) on these solutions

## **Distillation vs. RL for Small Models**

A striking finding: **distillation outperforms RL training from scratch on small models** . DeepSeek-R1-Distill-Qwen-7B achieves higher MATH benchmark scores than a 7B model trained with GRPO directly. This suggests that:

- Small models lack the capacity to discover reasoning strategies via RL exploration

- But they _can_ learn to imitate reasoning strategies discovered by larger models

- The bottleneck for small models is _exploration_ , not _representation_

The distillation approach raises an important question about the nature of reasoning: is the small model truly “reasoning,” or is it pattern-matching on the surface form of reasoning chains? Empirically, distilled models show some generalization to novel problem types, suggesting genuine internalization of reasoning strategies rather than pure memorization.
