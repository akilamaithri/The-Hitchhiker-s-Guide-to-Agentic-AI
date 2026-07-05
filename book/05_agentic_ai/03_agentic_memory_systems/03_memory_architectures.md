---
title: "Memory Architectures"
chapter: "Agentic Memory Systems"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "315–317"
file_path: "book/05_agentic_ai/03_agentic_memory_systems/03_memory_architectures.md"
tags: []
---
## **17.3 Memory Architectures**

## **17.3.1 RAG-Based Memory**

Retrieval-Augmented Generation (RAG) [128] is the dominant paradigm for external memory in LLM agents. The memory store _M_ is a collection of documents _{di}[N] i_ =1[;][retrieval][maps][a][query] _[q]_[to] a ranked subset.

**Embedding Stores and Vector Databases.** Each document _di_ is encoded by an embedding model _ϕ_ : **v** _i_ = _ϕ_ ( _di_ ) _∈_ R _[D]_ . Queries are similarly encoded: **q** = _ϕ_ ( _q_ ). Retrieval returns the top- _k_ documents by similarity:

> 🖼 [Figure: image omitted from PDF extraction]

where sim( _·, ·_ ) is typically cosine similarity. Approximate nearest-neighbor (ANN) indices (FAISS [275], HNSW [276], ScaNN [308]) make this tractable for _N ∼_ 10[7] .



## **Retrieval Strategies.**

- **Dense retrieval.** Both query and documents are encoded by neural encoders (e.g. DPR [274], `text-embedding-3-large` ). Captures semantic similarity but requires GPU inference.

- **Sparse retrieval.** BM25 or TF-IDF over token overlap. Fast, interpretable, strong for exact keyword matches.

- **Hybrid retrieval.** Combine dense and sparse scores via reciprocal rank fusion (RRF):

> 🖼 [Figure: image omitted from PDF extraction]

where _k_ = 60 is a smoothing constant. Hybrid consistently outperforms either alone [309].

**Re-ranking.** A cross-encoder re-ranker _fψ_ ( _q, d_ ) _∈_ [0 _,_ 1] scores each retrieved document jointly with the query, providing higher accuracy at the cost of _O_ ( _k_ ) forward passes. The pipeline is: retrieve _k[′] ≫ k_ candidates with ANN, re-rank with cross-encoder, return top _k_ .

## **Retrieval Hallucination Risk**

RAG does not eliminate hallucination—it can _introduce_ it. If the retrieved document is outdated, incorrect, or only superficially relevant, the model may confidently incorporate false information. Always include provenance metadata (source, timestamp, confidence) and consider faithfulness verification steps.

## **17.3.2 Summarization-Based Memory**

When verbatim storage is too expensive or noisy, _summarization_ compresses information before storage.

**Progressive Summarization.** At each step _t_ , the agent maintains a running summary _St_ . When new information _et_ arrives:

> 🖼 [Figure: image omitted from PDF extraction]

This keeps memory size _O_ (1) but risks losing detail.

**Hierarchical Compression.** Organize memory in levels _L_ 0 _⊃ L_ 1 _⊃· · · ⊃ LK_ where _L_ 0 is verbatim and each _Li_ +1 is a summary of _Li_ . Retrieval first checks _LK_ (most compressed, fastest) and drills down as needed. This mirrors the _progressive summarization_ technique of Forte [310].

## **When to Summarize vs. Store Verbatim.**

- Store verbatim: precise facts, code snippets, numerical results, user quotes.

- Summarize: narrative context, reasoning chains, redundant observations.

- Discard: noise, failed tool calls with no informational content.

## **17.3.3 Graph-Based Memory**

**Knowledge Graphs.** A knowledge graph _G_ = ( _V, E, R_ ) stores facts as triples ( _h, r, t_ ) where _h, t ∈V_ are entities and _r ∈R_ is a relation. Agents can query via SPARQL [311], Cypher [312], or natural-language-to-graph translation.

**Entity-Relation Extraction.** New observations are parsed by an extraction model IE : text _→ {_ ( _hi, ri, ti_ ) _}_ and merged into _G_ . Coreference resolution and entity linking ensure consistency.



**GraphRAG.** GraphRAG [290] augments RAG with graph traversal: given a query, retrieve seed entities, then expand via _k_ -hop neighborhood traversal to surface related facts not directly matched by embedding similarity. This is particularly powerful for multi-hop reasoning:

> 🖼 [Figure: image omitted from PDF extraction]

where _Nk_ ( _v, G_ ) is the _k_ -hop neighborhood of _v_ .

**Temporal Knowledge Graphs.** Facts have validity intervals: ( _h, r, t,_ [ _t_ start _, t_ end]). Temporal KGs [313] enable queries like “Who was the CEO of OpenAI in 2023?” without conflating past and present states.

## **17.3.4 Key-Value Memory Networks**

Differentiable memory networks [314, 315] represent memory as a set of key-value pairs _{_ ( **k** _i,_ **v** _i_ ) _}[M] i_ =1 with soft attention-based retrieval:

> 🖼 [Figure: image omitted from PDF extraction]

The retrieved context **c** is a differentiable function of the query, enabling end-to-end training. Modern transformer attention is a special case of this mechanism. For agentic use, memory slots can be updated via gradient descent or via explicit write operations.

## **17.3.5 MemGPT and Virtual Context Management**

MemGPT [316] introduces a _virtual context_ abstraction analogous to virtual memory in operating systems. Memory is organized in tiers:

**Page-In / Page-Out Strategies.** The agent decides _which_ memory to promote to hot context (page-in) and _which_ to evict (page-out) based on:

- **Recency:** recently accessed items are more likely to be needed.

- **Relevance:** items with high similarity to the current query.

- **Importance:** items tagged as high-importance during write.

**Self-Directed Memory Management.** In MemGPT, the LLM itself issues memory management function calls ( `memory_search` , `memory_insert` , `memory_delete` ) as part of its action space. This makes memory management a _learned behavior_ rather than a hard-coded policy—a natural target for RL training (Section 17.7).
