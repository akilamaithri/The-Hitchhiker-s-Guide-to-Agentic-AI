---
title: "Foundations Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "519–521"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/01_foundations_questions.md"
tags: []
---
## **27.1 Foundations Questions**

## **Q0a: What is the role of the attention mechanism in a decoder-only Transformer? Why is it causal?**

**Answer** : The attention mechanism allows each token to attend to (i.e., compute a weighted combination of) representations from other tokens. In a decoder-only Transformer, attention is **causal** (also called _autoregressive_ ): token _t_ can only attend to tokens 1 _, . . . , t_ , never to future tokens _t_ + 1 _, . . . , T_ .

**Why causal?** Because the model generates text left-to-right. At inference time, future tokens literally do not exist yet. The causal mask during training simulates this constraint so that the model learns to predict each token using only its left context. Mathematically, the attention matrix is masked:

> 🖼 [Figure: image omitted from PDF extraction]

where _Mij_ = _−∞_ for _j > i_ (future positions), forcing those attention weights to zero. **Practical implication** : This enables the KV-cache optimization at inference—since past tokens’ keys and values never change, they can be cached and reused, reducing generation from _O_ ( _T_[2] ) to _O_ ( _T_ ) per new token.

_**Review:** Chapter 1 (LLM Architecture and Optimization Methods)._

## **Q0b: Explain Flash Attention. What problem does it solve and how?**

**Answer** : Standard attention computes the full _T × T_ attention matrix, which requires _O_ ( _T_[2] ) memory and is **memory-bandwidth bound** —the GPU spends most of its time moving data between HBM (slow, large) and SRAM (fast, small), not doing actual computation.

**Flash Attention’s insight** : Never materialize the full attention matrix in HBM. Instead, tile the computation into blocks that fit in SRAM, compute attention _block by block_ using an online softmax algorithm, and write only the final output to HBM.

**Key techniques** :

1. **Tiling** : Split Q, K, V into blocks of size _Br × Bc_ that fit in SRAM

2. **Online softmax** : Track running max and sum to compute softmax incrementally without



the full row

3. **Recomputation** : In the backward pass, recompute attention from Q, K, V (cheap) rather than storing the _T × T_ matrix (expensive)

**Result** : _O_ ( _T_ ) HBM memory (instead of _O_ ( _T_[2] )), 2–4 _×_ wall-clock speedup, exact same numerical output (not an approximation).

_**Review:** Chapters 1–2 (LLM Architecture; Systems Foundations)._

## **Q0c: What is the difference between SFT, RLHF, and DPO at a high level? When do you use each?**

**Answer** :

- **SFT (Supervised Fine-Tuning)** : Train the model to imitate high-quality demonstrations. Loss: next-token prediction on curated data. Teaches _format_ and _style_ .

- **RLHF** : Train a reward model from human preferences, then optimize the policy against it using RL (PPO). The model explores beyond the demonstration data. Teaches _what humans prefer_ .

- **DPO** : Skip the reward model. Directly optimize the policy on preference pairs ( _yw, yl_ ) using a contrastive loss. Same goal as RLHF but simpler pipeline.

**Typical pipeline** : SFT first (gives the model a good starting point), then RLHF or DPO (refines preferences). SFT alone tends to produce verbose, hedge-heavy responses. RLHF/DPO makes outputs more direct and aligned with human intent.

**When to use each** : SFT when you have gold-standard outputs. DPO when you have preference pairs but limited compute. RLHF (PPO) when you need maximum quality and can afford the infrastructure.

_**Review:** Chapters 5, 6, and 10 (PPO; DPO; SFT Best Practices)._

## **Q0d: What is a reward model? How is it trained and what can go wrong?**

**Answer** : A reward model (RM) is a neural network that takes a (prompt, response) pair and outputs a scalar score indicating quality. It is trained on human preference data: given pairs ( _yw, yl_ ) where _yw_ is preferred, the RM learns to assign _R_ ( _yw_ ) _> R_ ( _yl_ ).

**Training** : Bradley-Terry loss: _L_ = _−_ log _σ_ ( _R_ ( _yw_ ) _− R_ ( _yl_ )). Architecture: typically the same transformer as the policy, with the LM head replaced by a scalar projection. **What can go wrong** :

1. **Reward hacking** : The policy finds outputs that score high on the RM but are actually low quality (e.g., excessively long, repetitive, or containing specific phrases the RM was biased toward)

2. **Distribution shift** : The RM was trained on outputs from an earlier policy. As training progresses, the current policy generates out-of-distribution outputs the RM cannot score accurately

3. **Label noise** : Human annotators disagree, are tired, or apply inconsistent criteria. This noise propagates into RM predictions

4. **Overconfidence** : The RM assigns extreme scores to outputs it has never seen, providing misleading gradient signal

_**Review:** Chapter 9 (Reward Model Training)._



## **Q0e: Explain the exploration-exploitation trade-off in RL. How does it manifest in LLM training?**

**Answer** : In RL, an agent must balance:

- **Exploitation** : choosing actions known to yield high reward (greedy behavior)

• **Exploration** : trying new actions that might yield even higher reward (but might also fail) **In LLM training** : The policy is the language model. “Actions” are token choices. “Exploitation” means generating responses similar to what already scored well. “Exploration” means trying novel phrasings, structures, or reasoning paths.

**How it manifests** :

- **Temperature during generation** : Higher temperature = more exploration. GRPO uses temperature 1.0 to get diverse samples within each group.

- **KL penalty** : Acts as an anti-exploration brake—prevents the policy from straying too far from the reference model. Without it, the policy might collapse to a single high-reward template (mode collapse).

- **Group sampling in GRPO** : Generating _G_ responses per prompt explicitly explores the output space, then reinforces above-average responses.

**The tension** : Too little exploration _→_ the model gets stuck in local optima (always giving the same safe answer). Too much _→_ training is unstable, quality fluctuates wildly. _**Review:** Chapters 3 and 7 (Introduction to RL; GRPO)._
