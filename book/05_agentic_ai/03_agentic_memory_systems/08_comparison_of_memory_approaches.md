---
title: "Comparison of Memory Approaches · Evaluating Memory Systems"
chapter: "Agentic Memory Systems"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "322–324"
file_path: "book/05_agentic_ai/03_agentic_memory_systems/08_comparison_of_memory_approaches.md"
tags: []
---
## **17.8 Comparison of Memory Approaches**

**Table 17.2:** Comparison of agentic memory architectures across key dimensions.

|**Architecture**|**Capacity**|**Retrieval**|**Update Cost**|**Trainable**|**Best For**|
|---|---|---|---|---|---|
|In-context (working)|_O_(_L_) tokens|0 ms|Free|Via fne-tuning|Short tasks, active reasoning|
|Dense RAG [128]|_O_(107) docs|10–50 ms|_O_(1) embed|Encoder only|Semantic search, QA|
|Sparse (BM25) [273]|_O_(108) docs|1–5 ms|_O_(_|d|_) index|No|Keyword search, legal/medical|
|Hybrid RAG [309]|_O_(107) docs|15–60 ms|_O_(1) embed|Encoder only|General-purpose retrieval|
|Summarization|Unlimited|0 ms (in-ctx)|_O_(_|e|_) LLM call|Via fne-tuning|Long conversations, narratives|
|Knowledge Graph [313]|_O_(109) triples|5–100 ms|_O_(1) insert|Embedding layer|Structured facts, multi-hop|
|KV Memory Net [315]|_O_(_M_) slots|_O_(_M_) attn|Gradient step|Fully|End-to-end diferentiable tasks|
|MemGPT tiered [316]|Unlimited|0–100 ms|Mixed|Via RL|Long-horizon agents, assistants|
|Graph RAG [290]|_O_(107) nodes|20–200 ms|_O_(1) insert|Encoder only|Complex reasoning, communities|



## **17.9 Evaluating Memory Systems**

Evaluating agentic memory is challenging because the quality of memory operations is only revealed _indirectly_ —through downstream task performance over long horizons. A memory system that achieves perfect recall of stored facts can still fail if it retrieves irrelevant context or overwhelms the LLM’s context window.



## **17.9.1 Evaluation Dimensions**

LongMemEval [326] identifies five core capabilities that a long-term memory system must demonstrate:

1. **Information extraction.** Can the system identify and store salient facts from conversational turns? Measured by fact recall: what fraction of ground-truth facts are recoverable from memory?

2. **Multi-session reasoning.** Can the system synthesize information scattered across multiple past sessions? E.g., “Based on our conversations last week and yesterday, what changed in the project scope?”

3. **Temporal reasoning.** Can the system correctly answer time-dependent queries? E.g., “What did I say was my priority _before_ the reorg?” requires distinguishing temporal states.

4. **Knowledge updates.** When facts change (user moves cities, preferences shift), does memory reflect the latest state while preserving history?

5. **Abstention.** When the system has no relevant memory, does it correctly say “I don’t know” rather than hallucinate a plausible but fabricated recollection?

## **17.9.2 Benchmarks**

**Table 17.3:** Benchmarks for evaluating agentic memory systems.

|**Benchmark**|**Venue**|**Scale**||**Focus**|
|---|---|---|---|---|
|LongMemEval [326]|ICLR 2025|500 questions,|scal-|Five memory abilities; multi-session|
|||able histories||chat|
|LOCOMO [327]|EMNLP 2024|Multi-session|dia-|Single-hop,<br>temporal,<br>multi-hop,|
|||logues||open-domain QA over conversations|
|InfniteBench [328]|ACL 2024|100K+<br>token|con-|Long-context recall, not memory-|
|||texts||specifc but tests limits|



## **17.9.3 Metrics**

## **Memory-Level Metrics.**

- [g][round-truth][facts][retrievable][from][memor][y]

- • **Memory Recall** :[#] # total ground-truth facts . Measures completeness of storage.

- [relevant][items][in][to][p][-] _[k]_[retrieval]

- • **Memory Precision** :[#] _k_ . Measures noise in retrieval.

- **Latency** : time from query to retrieved context (p50 and p95).

- **Token efficiency** : total tokens injected into context per query. Lower is better—unnecessary context degrades LLM accuracy and increases cost.

## **Downstream Metrics.**

- **Answer accuracy** : correctness of the final response conditioned on memory (EM, F1, or LLM-as-judge).

- **Faithfulness** : does the response accurately reflect what memory contains, without fabrication?

- **Personalization quality** : user satisfaction, measured via preference ratings or A/B tests between memory-augmented and memoryless systems.

- **Contradiction rate** : how often the system produces responses inconsistent with previously stated facts.



## **Operational Metrics.**

- **Write selectivity** : fraction of turns that trigger a memory write. Too high _→_ noise; too low _→_ gaps.

- **Staleness** : how often outdated facts are retrieved despite an update existing.

- **Storage growth rate** : tokens stored per interaction hour. Unbounded growth is unsustainable.

## **The Evaluation Gap**

Most memory papers evaluate on short benchmarks (10–50 sessions). Real production agents run for months with thousands of sessions. Long-horizon evaluation—where memory drift, contradiction accumulation, and storage bloat become dominant failure modes—remains an open challenge. Practitioners should complement benchmark scores with longitudinal monitoring of operational metrics.
