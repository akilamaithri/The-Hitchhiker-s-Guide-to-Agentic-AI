---
title: "OpenAI o1/o3 Series"
chapter: "RL for Large Reasoning Models"
part: "Part III — Reasoning"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "259–261"
file_path: "book/03_reasoning/01_rl_for_large_reasoning_models/04_openai_o1_o3_series.md"
tags: []
---
## **13.4 OpenAI o1/o3 Series**

OpenAI’s o1 [241] (released September 2024) and subsequent o3/o4-mini [242] models represent the commercial frontier of reasoning model development. While full technical details remain proprietary, the published system cards, technical reports, and empirical observations provide substantial insight into the methodology.

## **13.4.1 Chain-of-Thought RL with Hidden Reasoning Tokens**

The defining architectural choice of o1 is the use of **hidden reasoning tokens** : the model generates an internal chain-of-thought (called a “reasoning trace” or “thinking tokens”) that is not shown to the user. Only the final answer is returned. This design has several implications:

- **No format constraints** : The hidden reasoning can use any format, including scratchpad notation, pseudocode, or even non-English reasoning.

- **No reward hacking on style** : Since users never see the reasoning, there is no pressure to make it look “good” rather than be useful.

- **Proprietary protection** : The reasoning process is not exposed, preventing direct imitation.

The training procedure is described as “training models to reason using RL,” with the RL objective applied to the complete (hidden reasoning + final answer) sequence, rewarded only on the quality of the final answer.

## **13.4.2 Process Reward Models vs. Outcome Reward Models**

OpenAI’s approach is believed to use **Process Reward Models (PRMs)** [243] in addition to outcome rewards, in contrast to DeepSeek-R1’s outcome-only approach. This inference is based on OpenAI’s published PRM research (PRM800K dataset, “Let’s Verify Step by Step”) and the o1 system card’s description of RL training on reasoning chains, though the exact o1/o3 training recipe has not been publicly disclosed.



**Outcome Reward Model (ORM)** An ORM scores the complete response ( _q, y_ ):

> 🖼 [Figure: image omitted from PDF extraction]

For verifiable tasks (math, code), this reduces to exact-match verification. For open-ended tasks, a learned reward model is used.

**Process Reward Model (PRM)** A PRM assigns a reward to each reasoning step _sk_ in the chain _y_ = ( _s_ 1 _, s_ 2 _, . . . , sK_ ):

> 🖼 [Figure: image omitted from PDF extraction]

where _rk ∈_ [0 _,_ 1] is the step-level reward and _γ ∈_ (0 _,_ 1] is a discount factor. The step-level reward _rk_ estimates the probability that the partial solution ( _s_ 1 _, . . . , sk_ ) leads to a correct final answer:

_rk_ ( _q, s_ 1 _, . . . , sk_ ) = _P_ (correct final answer _| q, s_ 1 _, . . . , sk_ ) (13.27)

## **PRM vs. ORM: The Credit Assignment Tradeoff**

**ORM** provides clean, unambiguous rewards but suffers from severe credit assignment problems: a single wrong step early in a 50-step chain receives the same zero reward as a completely random response.

**PRM** provides dense rewards that directly address credit assignment, but introduces new challenges:

- **Training data** : Step-level labels require human annotation or automated generation (MathShepherd, Section 13.6.2).

- **Reward hacking** : Models can learn to produce steps that _look_ correct to the PRM without actually being correct.

- **Distribution shift** : PRMs trained on one distribution of reasoning chains may not generalize to the novel chains produced by RL.

The empirical evidence suggests PRMs are beneficial for _search_ (selecting among candidate solutions) but their benefit for _training_ is less clear.

## **13.4.3 Inference-Time Compute Scaling**

The o1 technical report demonstrates a clear scaling law: **more thinking tokens monotonically improve performance** on hard reasoning tasks. This is operationalized through a “thinking budget” parameter that controls the maximum number of hidden reasoning tokens.

Let _T_ be the thinking token budget. The empirical scaling law observed is approximately:

Pass@1( _T_ ) _≈ a − b · T[−][c]_ (13.28)

for constants _a, b, c >_ 0, where _a_ represents the asymptotic accuracy ceiling and _c_ characterizes the rate of improvement. For AIME 2024, o1 with full thinking budget achieves _∼_ 83% accuracy, compared to _∼_ 13% for GPT-4o (which uses no extended thinking).

## **13.4.4 Training Compute vs. Test-Time Compute**

A fundamental insight from the o1/o3 series is the **compute equivalence principle** : there exists a tradeoff curve between training compute _C_ train and test-time compute _C_ test such that points on the curve achieve similar performance:

> 🖼 [Figure: image omitted from PDF extraction]

Empirically, _p ≈ q_ for reasoning tasks, suggesting that training and test-time compute are roughly substitutable. This has profound implications for deployment: a smaller, cheaper model with extended thinking can match a larger model on hard problems, at the cost of higher latency.



## **13.4.5 o3 and o4-mini Architecture Insights**

While o3 and o4-mini details remain largely proprietary, several observations have emerged:

- **o3** : Substantially larger thinking budgets than o1; achieves near-human performance on ARCAGI (87.5% with high compute). Believed to use more sophisticated search strategies during inference.

- **o4-mini** : Demonstrates that _smaller_ models with RL-trained reasoning can be highly competitive. Achieves 93% on AIME 2025 with extended thinking, suggesting that model size is less important than reasoning capability for math.

- **Tool use** : o3/o4-mini integrate tool use (code execution, web search) into the reasoning process, allowing the model to verify intermediate steps programmatically.
