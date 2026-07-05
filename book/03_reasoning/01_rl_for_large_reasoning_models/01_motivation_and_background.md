---
title: "Motivation and Background"
chapter: "RL for Large Reasoning Models"
part: "Part III — Reasoning"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "248–249"
file_path: "book/03_reasoning/01_rl_for_large_reasoning_models/01_motivation_and_background.md"
tags: []
---
## **13.1 Motivation and Background**

## **13.1.1 Why Reasoning Requires Different RL Approaches**

Standard RLHF (Section 4.3) optimizes a single scalar reward over a complete response. For tasks requiring multi-step reasoning—mathematics, formal verification, competitive programming, scientific derivation—this formulation is insufficient for several reasons:

- **Sparse rewards** : A math problem may require 20 intermediate steps; a single outcome reward provides no gradient signal for the intermediate steps that led to an error.

- **Long horizons** : Reasoning chains can span hundreds to thousands of tokens, creating severe credit assignment problems.

- **Combinatorial search** : The space of valid reasoning paths is exponentially large; the model must learn to search this space efficiently.

- **Verifiability** : Unlike subjective text quality, mathematical and logical correctness is objectively verifiable, enabling automated reward computation without human annotation.

## **Key Insight: Reasoning as a Search Problem**

Multi-step reasoning can be framed as a **search problem** over a tree of partial solutions. Each node in the tree is a reasoning state (prefix of the chain-of-thought), each edge is a reasoning step (a token or sentence), and the leaves are final answers. RL for reasoning teaches the model to navigate this tree efficiently—exploring promising branches, backtracking from dead ends, and allocating compute where it matters most.

## **13.1.2 Chain-of-Thought: Emergent Behavior vs. Trained Capability**

Chain-of-thought (CoT) reasoning was first observed as an _emergent_ capability in sufficiently large language models [122]: when prompted with step-by-step examples, large models (typically _≥_ 100B parameters) spontaneously produced intermediate reasoning steps that improved accuracy. This raised a fundamental question: is CoT an emergent property of scale, or can it be explicitly trained? The answer, as demonstrated by DeepSeek-R1 and related work, is **both** —but with important nuances:



- **Emergent CoT** arises from in-context learning and requires large base models. It is brittle, prompt-sensitive, and does not generalize robustly.

- **Trained CoT** via RL produces models that _intrinsically_ generate reasoning chains as part of their generation process, independent of prompting style. These chains are longer, more exploratory, and exhibit qualitatively different behaviors (self-correction, backtracking, verification).

## **The “Aha Moment” Phenomenon (DeepSeek-AI et al. 2025)**

During RL training of reasoning models, researchers at DeepSeek observed a striking emergent behavior: at a certain point in training, models spontaneously began to _reconsider_ their initial approaches mid-chain, using phrases like “Wait, let me reconsider. . . ” or “Actually, I think I made an error. . . ”. This self-correction behavior—which was _not_ explicitly trained—emerged purely from the RL objective of maximizing final-answer accuracy. It suggests that RL can discover meta-cognitive strategies that are instrumentally useful for solving hard problems.

## **13.1.3 Test-Time Compute Scaling Laws**

A central empirical finding motivating reasoning model research is that **test-time compute scales predictably with performance** . Let _C_ train denote training compute (FLOPs) and _C_ test denote inference compute (tokens generated). The key observation is:

> 🖼 [Figure: image omitted from PDF extraction]

for some monotone function _f_ and constants _α, β >_ 0. This implies that a smaller model with more inference compute can match a larger model with less inference compute—a fundamental shift in the compute-performance tradeoff.

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 13.1:** Schematic test-time compute scaling curves. Performance improves log-linearly with inference tokens across model sizes, and smaller models with more compute can approach larger models with less compute.

The practical implication is profound: **reasoning models trade training compute for inference compute** . Rather than always deploying the largest possible model, one can deploy a smaller, reasoning-capable model and allocate more tokens to “thinking” on hard problems.
