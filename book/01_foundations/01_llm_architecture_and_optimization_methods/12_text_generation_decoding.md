---
title: "Text Generation: Decoding Methods"
chapter: "Chapter 1 — LLM Architecture and Optimization Methods"
part: "Part I — Foundations"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "82–87"
file_path: "book/01_foundations/01_llm_architecture_and_optimization_methods/12_text_generation_decoding.md"
tags: []
---

# 1.12 Text Generation: Decoding Methods

A trained language model outputs a probability distribution over the vocabulary at each step: P(xt|x<t). The **decoding strategy** determines how we select the next token from this distribution. This choice profoundly affects output quality, diversity, and coherence.

## 1.12.1 Greedy Decoding

The simplest strategy: always pick the highest-probability token.

**Intuition:** Like always taking the most obvious next word in a sentence. "The capital of France is..." → "Paris" (probability 0.92).

**Pros:** Deterministic, fast, no hyperparameters.

**Cons:** Produces repetitive, generic text. Misses high-quality sequences where an early low-probability token leads to a globally better output. No diversity.

## 1.12.2 Beam Search

Maintain B (beam width) partial hypotheses in parallel, expanding each by the top-k tokens and keeping the B highest-scoring complete sequences, with **length normalization** to avoid favoring short sequences.

**Intuition:** Like exploring multiple paths in a maze simultaneously, keeping only the B most promising ones at each junction.

**Pros:** Finds higher-likelihood sequences than greedy; good for translation and summarization where there's a single "correct" output.

**Cons:** Still tends toward generic, repetitive text for open-ended generation; B× more compute; all beams often converge to similar outputs.

> 🖼 [Figure 1.12: Beam search with B = 2. At each step, only the 2 highest-scoring partial sequences survive (blue). Lower-scoring alternatives are pruned (gray).]

## 1.12.3 Diverse Beam Search

Standard beam search produces near-duplicate beams. Diverse beam search [112] partitions beams into G groups and adds a **dissimilarity penalty** between groups, where ∆ measures overlap (e.g., Hamming diversity) with tokens already selected by earlier groups, and λ controls diversity strength.

**Intuition:** Like forcing a brainstorming group to generate different ideas — each subgroup is penalized for repeating what earlier subgroups said.

**Pros:** Produces genuinely different candidate sequences; useful for reranking pipelines.

**Cons:** Diversity penalty can degrade individual beam quality; more hyperparameters (G, λ).

## 1.12.4 Top-k Sampling

Sample from only the k most probable tokens, redistributing probability mass.

**Intuition:** After "The cat sat on the...", only consider the top k plausible continuations ("mat", "floor", "couch", ...) and ignore extremely unlikely ones ("quantum", "archipelago").

**Pros:** Removes tail noise; simple to implement.

**Cons:** Fixed k is too restrictive for peaked distributions (wastes probability mass) and too permissive for flat distributions (lets in garbage tokens).

## 1.12.5 Top-p (Nucleus) Sampling

Sample from the smallest set of tokens whose cumulative probability exceeds p, where tokens are sorted by descending probability and added until the threshold p is reached.

**Intuition:** Adaptively resize the candidate pool. If the model is confident ("Paris" at 95%), the nucleus is tiny. If uncertain ("The movie was..."), the nucleus expands to include many plausible adjectives.

**Pros:** Adapts to distribution shape; widely used default (p = 0.9–0.95).

**Cons:** Still includes some low-quality tokens at the tail of the nucleus; the threshold is a single global hyperparameter.

> 🖼 [Figure 1.13: Top-p (nucleus) sampling: tokens are sorted by probability and included until cumulative mass reaches p = 0.9. The nucleus (dark blue) adapts its size to the distribution shape — here 5 tokens suffice.]

## Top-k vs. Top-p

Consider predicting the next word:

- After "2 + 2 =": distribution is peaked — top-1 token ("4") has 99% mass. Top-k=50 wastefully considers 49 wrong answers. Top-p=0.9 correctly picks just "4".

- After "I enjoy eating": distribution is flat — many foods are plausible. Top-k=5 is too restrictive. Top-p=0.9 might include 50+ tokens, matching the actual uncertainty.

Top-p adapts; top-k doesn't. In practice, both are often combined: sample from top-p intersected with top-k.

## 1.12.6 Min-p Sampling

A recent alternative that sets a **relative** probability floor [113]. Only tokens with probability at least p_min times the top token's probability are kept.

**Intuition:** "Only consider tokens that are at least 10% as likely as the best token." If the top token has probability 0.8, only tokens above 0.08 survive. If the top token has probability 0.05 (very uncertain), tokens above 0.005 survive — naturally expanding the pool.

**Pros:** Scales naturally with model confidence; fewer degenerate samples than top-p on peaked distributions; single intuitive parameter.

**Cons:** Newer, less battle-tested; not yet standard in all inference frameworks.

## 1.12.7 Temperature Scaling

Before applying any sampling strategy, logits are divided by temperature T:

- T < 1: Sharpens distribution → more deterministic, focused outputs.

- T = 1: Unmodified model distribution.

- T > 1: Flattens distribution → more random, creative outputs.

- T → 0: Becomes greedy decoding. T → ∞: Becomes uniform sampling.

**Common settings:** T = 0.7 for factual tasks, T = 1.0–1.2 for creative writing, T = 0.0 (greedy) for code/math.

## 1.12.8 Contrastive Decoding

Contrastive decoding [114] exploits the difference between a strong model (expert) and a weak model (amateur) to amplify the expert's unique knowledge, where V(x<t) = {v : P_expert(v|x<t) ≥ α · max_v' P_expert(v'|x<t)} is an adaptive plausibility constraint.

**Intuition:** The amateur model captures generic, obvious patterns (common words, repetition). Subtracting its log-probabilities removes this "generic signal," leaving the expert's distinctive knowledge and reasoning. Like removing background noise from a recording to hear the signal.

**Pros:** Reduces repetition and generic phrasing; improves factuality and coherence without additional training; works with any model pair.

**Cons:** Requires running two models (2× compute); sensitive to amateur model choice; the plausibility threshold α needs tuning.

## 1.12.9 Repetition Penalties

Orthogonal to the sampling strategy, repetition penalties discourage the model from repeating tokens. Given the raw logit zv for token v (i.e., the unnormalized score output by the LM head _before_ softmax), the penalized logit pushes the logit toward zero where θ > 1 is the penalty factor (typically 1.1–1.3). Frequency and presence penalties are simpler additive variants used by OpenAI APIs, where α is the frequency penalty (proportional to how many times v appeared) and β is the presence penalty (flat penalty for any prior occurrence).

## 1.12.10 Practical Comparison

**Table 1.15:** Decoding method comparison for LLM text generation.

| **Method** | **Deterministic** | **Diversity** | **Quality** | **Best For** |
|---|---|---|---|---|
| Greedy | Yes | None | Medium | Code, factual QA |
| Beam Search (B=4–8) | Yes | Low | High (narrow) | Translation, summarization |
| Diverse Beam Search | Yes | Medium | High | Candidate generation for reranking |
| Top-k (k=50) | No | Medium | Medium | General-purpose generation |
| Top-p (p=0.9) | No | Adaptive | High | Default for open-ended tasks |
| Min-p (p_min=0.1) | No | Adaptive | High | Robust alternative to top-p |
| Contrastive | Yes | Low | Very High | Factual, coherent long-form |

## Decoding in Practice: "Once upon a time"

Given the prompt "Once upon a time,":

- **Greedy**: "there was a young girl who lived in a small village..." (generic fairy tale)

- **Top-p=0.9, T=1.0**: "the rivers ran backwards and the fish learned to fly..." (creative, surprising)

- **Top-p=0.9, T=0.3**: "there was a kingdom ruled by a wise and just king..." (coherent, conventional)

- **Contrastive**: "in the amber-lit corridors of a collapsing star, two minds argued about the nature of time..." (distinctive, avoids clichés)

Same model, same prompt — decoding strategy determines the character of the output.

## 1.12.11 Constrained Decoding (Structured Generation)

All methods above sample from the _full_ vocabulary at each step. **Constrained decoding** restricts the set of allowed tokens so that the output is _guaranteed_ to conform to a formal grammar—typically a JSON schema, regex, or context-free grammar (CFG).

**Core mechanism.** At each decoding step t, a **token mask** Mt ⊆ V is computed from the current parser state. Only tokens in Mt receive their original logits; all others are set to −∞ before softmax, where Z normalizes. Because the mask changes every step (it depends on what has been generated so far), the constraint is enforced _incrementally_ —the model cannot produce an invalid prefix at any point.

**From schema to mask.** The compilation pipeline is: JSON Schema → (compile) → Regex → (compile) → FSM (DFA) → (index) → Token Mask per State.

The FSM states correspond to positions in the regex. For each state, all vocabulary tokens that would keep the string in the language are precomputed into an index (a one-time cost per schema). At runtime, looking up the mask is an O(1) table access—adding negligible latency to each decoding step.

## Key libraries.

- **Outlines** [115]: Compiles JSON schemas and regexes into interleaved FSM-guided generation. Supports any model with a logits interface.

- **lm-format-enforcer**: Similar FSM approach with a focus on integration with serving frameworks (vLLM, TGI).

- **Guidance** (Microsoft): Interleaves constrained generation with control flow (loops, conditions), enabling complex structured outputs beyond flat schemas.

- **XGrammar** [116]: Pushdown-automaton-based engine supporting full context-free grammars (not just regular languages), used in MLC-LLM and vLLM for grammar-mode decoding.

**Trade-offs.** Constrained decoding _guarantees_ syntactic validity—no post-hoc parsing failures, no retries. However:

- **Semantic quality**: Forcing structure can degrade content quality if the model's probability mass for the "correct" answer lies outside the grammar. In practice this is rare for well-trained models on well-designed schemas.

- **Compilation cost**: The FSM index must be built per schema. For complex schemas this can take 1–5 s, but it is amortized over all requests using that schema.

- **Grammar coverage**: Regex/FSM handles JSON, YAML, SQL fragments, and most structured formats. Full CFGs (via XGrammar or LALR parsers) cover languages like Python or XML.

## When to Use Constrained Decoding

Use constrained decoding whenever the consumer of the model's output is a program rather than a human. Tool-calling agents, API backends, and data-extraction pipelines all benefit from _guaranteed_ valid structure. For free-form prose or creative text, unconstrained sampling remains appropriate.
