---
title: "Pretraining: Best Practices"
chapter: "LLM Architecture and Optimization Methods"
part: "Part I — Foundations"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "64–65"
file_path: "book/01_foundations/01_llm_architecture_and_optimization_methods/07_pretraining_best_practices.md"
tags: []
---
## **1.7 Pretraining: Best Practices**

Pretraining is the most expensive phase of LLM development—consuming millions of GPU-hours and requiring careful orchestration of data, compute, and hyperparameters. This section distills key lessons from Llama-3 [25], Chinchilla [85], and GPT-4 [23].

## **1.7.1 Training Objective**

All modern decoder-only LLMs use **causal language modeling** (CLM):

> 🖼 [Figure: image omitted from PDF extraction]

This simple objective—with enough data and scale—produces emergent capabilities (in-context learning, reasoning, instruction following) without explicit supervision [21].

## **1.7.2 Data Pipeline**

## **Pretraining Data Recipe**

- **Scale** : 1–15 trillion tokens for frontier models (Llama-3: 15T tokens)

- **Sources** : Web crawl (80%), code (10%), books/papers (5%), curated (5%)

- **Deduplication** : MinHash + exact substring dedup reduces memorization [86]



- **Quality filtering** : Perplexity-based classifier, heuristic filters (length, language ID, toxicity)

- **Data mixing** : Temperature-weighted sampling across domains; upweight code and math for reasoning

## **1.7.3 Scaling Laws**

Hoffmann et al. [85] showed that compute-optimal training requires balancing model size _N_ and data size _D_ : _N_ opt _∝ C_[0] _[.]_[50] , _D_ opt _∝ C_[0] _[.]_[50] . A 70B model is compute-optimal at _∼_ 1.4T tokens. In practice, models are _over-trained_ (more tokens than Chinchilla-optimal) because inference cost scales with model size, not training tokens—smaller over-trained models are cheaper to deploy.

## **1.7.4 Key Hyperparameters**

**Table 1.10:** Pretraining hyperparameters from published models.

|**Setting**|**Llama-3**|**Llama-3 8B**|**Qwen-2.5 72B**|**Mistral 7B**|
|---|---|---|---|---|
||**405B**||||
|Tokens|15T|15T|18T|8T|
|Batch size (tokens)|16M|4M|4M|4M|
|Peak LR|8e-5|3e-4|3e-4|3e-4|
|Schedule|WSD|WSD|Cosine|Cosine|
|Weight decay|0.1|0.1|0.1|0.1|
|Context length|8192|8192|4096_→_32K|8192|



## **1.7.5 Common Failure Modes**

## **Pretraining Pitfalls**

- **Loss spikes** : Sudden loss increases from bad data batches or numerical instability. Llama-3 reports rolling back to checkpoints and skipping offending batches.

- **Memorization** : Model regurgitates training data verbatim. Fix: deduplicate aggressively; monitor extraction attacks.

- **Context length** : Training on short sequences then deploying at long context fails. Use continued pretraining on long documents + RoPE scaling.
