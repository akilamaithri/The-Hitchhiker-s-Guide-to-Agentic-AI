---
title: "16.10 RAG + Fine-Tuning Synergy"
chapter: "Chapter 16 — Retrieval-Augmented Generation (RAG)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "317–318"
file_path: "book/05_agentic_ai/02_retrieval_augmented_generation_rag/10_rag_and_fine_tuning_synergy.md"
tags: []
---

# 16.10 RAG + Fine-Tuning Synergy

## 16.10.1 When to Combine RAG with Fine-Tuning

Fine-tuning and RAG address complementary weaknesses:

- **Fine-tuning alone**: model learns style and format but may hallucinate facts

- **RAG alone**: model has access to facts but may not know how to use them optimally

- **Combined**: fine-tune the model to _use retrieved context well_ —cite sources, acknowledge uncertainty, and ignore irrelevant context

## 16.10.2 RAFT: Retrieval-Augmented Fine-Tuning

RAFT [303] trains models to answer questions given a mix of relevant and _distractor_ documents, teaching the model to identify and use only the relevant context:

1. For each training example ( _q, a, d[∗]_ ), sample _k −_ 1 distractor documents _{d[−] i[}]_

> 🖼 [Figure: RAFT training example construction equation]

3. The chain-of-thought explicitly quotes from _d[∗]_ , teaching the model to ground answers

> 🖼 [Figure: RAFT chain-of-thought grounding equation]

## 16.10.3 Joint Retriever-Generator Training

For maximum performance, the retriever and generator can be trained jointly. The REALM [304] and RAG [128] papers propose end-to-end training where gradients flow through the retrieval step:

> 🖼 [Figure: joint retriever-generator training objective equation]

The retriever parameters _ϕ_ are updated using the REINFORCE estimator or by treating _Pϕ_ ( _d | q_ ) as a differentiable attention over documents.

## Joint Training Challenges

Joint retriever-generator training is powerful but complex: (1) the document index must be periodically refreshed as _ϕ_ changes (asynchronous index refresh), (2) the training signal is sparse (only top- _k_ documents contribute), and (3) training is unstable without careful initialization from a pre-trained retriever.
