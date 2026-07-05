---
title: "Memory Operations"
chapter: "Agentic Memory Systems"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "317–319"
file_path: "book/05_agentic_ai/03_agentic_memory_systems/04_memory_operations.md"
tags: []
---
## **17.4 Memory Operations**

## **17.4.1 Write: Committing to Memory**

Not every observation should be stored. The write decision is a filtering problem:

Write( _e_ ) = **1** [importance( _e_ ) _> τ_ ] _,_

where _τ_ is a threshold and importance( _e_ ) can be:

- **Surprise:** _−_ log _pθ_ ( _e |_ context)—unexpected events are more informative.

- **Reward signal:** events associated with high _|rt|_ (positive or negative) are worth remembering.

- **LLM self-assessment:** prompt the model to rate importance on a 1–10 scale.



**Contradiction Detection.** Before writing a new fact _f_ new, check for conflicts with existing memory:

Conflict( _f_ new _, M_ ) = _∃ f ∈M_ : Contradicts( _f_ new _, f_ ) _._

Contradiction detection can be implemented via NLI models or by prompting the LLM. On conflict, the agent must decide: overwrite, keep both with timestamps, or flag for human review.

**Memory Format and Granularity.** Beyond _what_ to store, the _how_ matters greatly. Memory entries range from atomic facts to verbose transcripts, with distinct trade-offs:

**Table 17.1:** Memory granularity trade-offs.

|**Format**|**Pros**|**Cons**|
|---|---|---|
|**Atomic facts**|||
|“User prefers Python.”|Precise retrieval; composable;|Loses context; extraction errors; brittle for nu-|
||easy deduplication and contra-|anced information|
||diction detection||
|**Structured notes**|||
|(A-MEM [317])|Rich metadata (tags, links);|Higher write cost; schema design required|
||supports graph traversal; bal-||
||ances precision and context||
|**Summarized episodes**|||
|(MemGPT [316])|Preserves narrative coherence;|Summarization lossy; hard to update partially|
||compact; good for multi-turn||
||reasoning||
|**Verbatim transcripts**|Lossless; no extraction errors;|Large storage; noisy retrieval; expensive to scan|
||supports exact quotation||



In practice, production systems often combine granularities [318]: extract atomic facts for precise recall, maintain summarized episodes for narrative context, and archive verbatim transcripts in cold storage for auditability. The Generative Agents architecture [319] stores observations as atomic “memory objects” with natural-language descriptions, importance scores, and timestamps—enabling both precise retrieval and temporal reasoning.

## **Design Guidelines.**

- **Match granularity to query type.** If users ask factoid questions (“What’s my API key?”), atomic facts win. If they ask contextual questions (“Why did we decide to use Redis?”), episode summaries are needed.

- **Store at the finest grain you can afford** , then build coarser views on top. It is easy to summarize atomic facts; it is impossible to recover atoms from a lossy summary.

- **Include provenance.** Every memory entry should link back to its source (conversation turn, document, tool output) so the agent can verify and the user can audit.

## **17.4.2 Read / Retrieve**

**Query Formulation.** The retrieval query _q_ need not be the raw observation. Better strategies:

- **HyDE (Hypothetical Document Embeddings) [286]:** generate a hypothetical answer, embed it, and use that embedding as the query.

- **Query expansion:** generate multiple paraphrases of the query and take the union of retrieved results.

- **Step-back prompting:** abstract the specific query to a more general question before retrieval.



**Temporal Decay and Recency Bias.** Older memories may be less relevant. A time-weighted score:

> 🖼 [Figure: image omitted from PDF extraction]

where _td_ is the memory’s creation time and _τ_ decay controls the decay rate. The Generative Agents paper [319] uses a similar recency-weighted retrieval.

## **17.4.3 Update: Conflict Resolution and Consolidation**

Memory consolidation merges related memories to reduce redundancy and surface higher-level patterns:

_M[′]_ = Consolidate( _M_ ) = Cluster( _M_ ) _∪_ Summarize(Cluster( _M_ )) _._

**Forgetting Mechanisms.** Biological memory forgets; so should artificial memory. Strategies:

- **LRU eviction:** remove least-recently-used entries when capacity is exceeded.

- **Importance-weighted forgetting:** _p_ (forget _| d_ ) _∝_ exp( _−_ importance( _d_ )).

- **Spaced repetition:** memories accessed repeatedly are retained longer, following the exponential forgetting curve [320].

## **17.4.4 Reflect: Meta-Cognitive Operations**

Reflection [224, 319] is a higher-order memory operation: the agent reads its own memory and generates _insights_ :

Reflect( _M_ ) _→{i_ 1 _, i_ 2 _, . . .} ⊂M_ semantic _,_

where each insight _ij_ is a higher-level abstraction derived from multiple episodic memories.

## **Reflection in Practice (Reflexion)**

After three failed attempts to solve a coding problem, the agent reflects:

1. Retrieves the three failure episodes from episodic memory.

2. Generates an insight: “I keep forgetting to handle the edge case where the input list is empty.”

3. Stores this insight in semantic memory.

4. On the next attempt, retrieves the insight and explicitly checks for empty inputs.

This is the core mechanism of Reflexion [224]: verbal reinforcement learning via self-reflection.

**Where Do Reflections Live?** Reflection _reads_ from episodic memory but _writes_ to semantic memory. The resulting insights are context-independent generalizations (“always check for empty inputs”), not episode-specific records—hence they belong in semantic memory _M_ semantic. However, during the reflection process itself, the intermediate reasoning (retrieved episodes + synthesis prompt + generated insight) occupies _working memory_ (the context window). In short:

- **Input** : episodic memory (specific past events)

- **Computation** : working memory (active reasoning in context)

- **Output** : semantic memory (durable, generalized insight)

This mirrors biological memory consolidation, where episodic experiences are gradually transformed into semantic knowledge during sleep and reflection.
