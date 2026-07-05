---
title: "Mixture of Experts Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "549–549"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/15_mixture_of_experts_questions.md"
tags: []
---
## **27.15 Mixture of Experts Questions**

## **Q: Mixtral 8x7B has 47B total parameters but only 13B active per token. Explain how this works and why it’s efficient.**

**Answer** : Mixtral replaces each FFN layer with 8 parallel expert FFNs (each _∼_ 7B params for the FFN portion). A router network selects the Top-2 experts per token.

**Why 47B total** : Attention layers are shared (not replicated) = _∼_ 5B. FFN experts: 8 _× ∼_ 5.25B = 42B. Total: _∼_ 47B.

**Why 13B active** : Per token, only 2 experts fire. Active params = attention ( _∼_ 5B) + 2 FFN experts ( _∼_ 2 _×_ 5.25B) _≈_ 13B.

**Why efficient** : Compute cost scales with _active_ params (13B), matching a 13B dense model. But capacity (knowledge stored) scales with _total_ params (47B), matching much larger models. Result: Mixtral matches Llama-2 70B quality at 13B compute cost.

**Memory cost** : Still need all 47B params in memory (all experts loaded), so memory = 47B model, but compute = 13B model.

_**Review:** Chapter 1 (LLM Architecture and Optimization Methods)._

## **Q: What is the load balancing problem in MoE and how is it solved?**

**Answer** : Without constraints, the router tends to send most tokens to 1–2 “popular” experts (rich-get-richer dynamics). This causes:

- Capacity waste: 6 of 8 experts are unused, model effectively shrinks to 2-expert size.

- Compute imbalance: If each expert is on a different GPU, popular experts become bottlenecks while others idle.

**Solution** : Auxiliary load-balancing loss: _L_ bal = _α · N_[�] _[N] i_ =1 _[f][i][ ·][ p][i]_[,][where] _[f][i]_[=][fraction][of][tokens] routed to expert _i_ , _pi_ = mean router probability for expert _i_ . This penalizes uneven distributions. **Alternative** : Expert capacity factor — hard cap on max tokens per expert per batch. Overflow tokens are dropped or re-routed.

Typical _α_ : 0.01–0.1 (small enough not to hurt main loss, large enough to prevent collapse). _**Review:** Chapter 1 (LLM Architecture and Optimization Methods)._
