---
title: "27.17 Speculative Decoding Questions"
chapter: "Chapter 27 — Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "558–559"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/17_speculative_decoding_questions.md"
tags: []
---

# 27.17 Speculative Decoding Questions

## Q: Speculative decoding claims "no quality loss." How can generating tokens differently produce identical output distribution?

**Answer**: The acceptance/rejection scheme guarantees distributional equivalence: For each draft token x̂ with draft probability q(x̂) and target probability p(x̂):

- Accept with probability min(1, p(x̂)/q(x̂))

- On rejection: sample from the *residual distribution* ∝ max(0, p(x) − q(x))

This is mathematically equivalent to sampling directly from p (the target). Proof sketch: the probability of outputting token x is q(x) · min(1, p(x)/q(x)) + P(reject) · [max(0, p(x) − q(x)) normalized] = p(x).

The speedup comes from amortizing: when the draft is good (high acceptance), multiple tokens are confirmed in one target forward pass. The guarantee holds regardless of draft quality — bad drafts just give lower speedup (more rejections), not worse quality.

***Review:** Chapter 2 (Systems Foundations for LLMs).*

## Q: Compare Medusa vs. Eagle for speculative decoding. When would you choose each?

**Answer**:

**Medusa**: Adds k parallel prediction heads to the target model. Each head independently predicts token at position t+i. *Pro*: No separate model, <1% memory overhead. *Con*: Heads predict independently — cannot condition position t+2 on what was predicted at t+1. Acceptance rate: 60–80%.

**Eagle**: Lightweight autoregressive decoder on target model's hidden states. Draft tokens are generated autoregressively (each conditioned on previous). *Pro*: Captures inter-token dependencies → 85–95% acceptance rate. *Con*: Slightly more memory (small decoder) and sequential draft generation.

**Choose Medusa when**: Memory is extremely tight; simple integration; moderate speedup is sufficient (2–2.5×).

**Choose Eagle when**: Maximum speedup needed (3–4×); can afford small extra model; latency-critical single-stream generation.

**Choose N-gram when**: Repetitive outputs (code, structured data); zero cost; no training needed.

***Review:** Chapter 2 (Systems Foundations for LLMs).*

## Q: Why does speculative decoding NOT help at high batch sizes?

**Answer**: At high batch sizes (≥64), autoregressive generation is already *compute-efficient*: the weight-read cost is amortized across many sequences. The arithmetic intensity approaches the roofline ridge point.

Speculative decoding adds overhead:

1. Draft generation cost (even if small model, it's not free at high batch)

2. Verification forward pass processes k extra tokens per sequence (batch × k tokens)

3. Memory for draft model or Medusa heads

4. Rejected tokens waste compute

At batch=1 (latency-bound, memory-bound): speculation turns 1 token/step into 3–4 tokens/step — huge win.

At batch=128 (already compute-efficient): the extra tokens from speculation barely help throughput because the GPU is already near-saturated. The overhead may even *reduce* throughput.

**Rule**: Speculative decoding is for latency (small batch); batching is for throughput (large batch). Don't combine them.

***Review:** Chapter 2 (Systems Foundations for LLMs).*
