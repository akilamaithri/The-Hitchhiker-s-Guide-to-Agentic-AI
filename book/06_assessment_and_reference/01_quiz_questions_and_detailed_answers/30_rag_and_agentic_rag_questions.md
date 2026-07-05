---
title: "RAG and Agentic RAG Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "569–572"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/30_rag_and_agentic_rag_questions.md"
tags: []
---
## **27.30 RAG and Agentic RAG Questions**



## **Q: Explain Reciprocal Rank Fusion (RRF) and why it works for hybrid retrieval**

**Answer** : RRF combines rankings from multiple retrieval systems without needing score calibration:

1 RRF( _d_ ) = � _r∈R k_ + _r_ ( _d_ )

where _r_ ( _d_ ) is the rank of document _d_ in retriever _r_ , and _k_ = 60 is a constant that prevents high-ranked documents from dominating.

**Why it works** :

1. **No score normalization needed** : BM25 scores are unbounded; dense similarity is in [ _−_ 1 _,_ 1]. RRF uses only ranks, making them directly comparable.

2. **Robust to outliers** : A single retriever giving anomalously high scores doesn’t dominate because 1 _/_ ( _k_ + 1) _≈_ 0 _._ 016 even for rank 1.

3. **Complementary signals** : BM25 catches exact keyword matches; dense retrieval catches semantic similarity. Documents ranked highly by both get boosted.

**Example** : Document _d_ is rank 3 in BM25 and rank 7 in dense. RRF score = 1 _/_ (60 + 3) + 1 _/_ (60 + 7) = 0 _._ 0159 + 0 _._ 0149 = 0 _._ 0308. A document at rank 1 in one but rank 100 in the other gets 1 _/_ 61 + 1 _/_ 160 = 0 _._ 0226 — lower despite having a top-1 ranking.

**In practice** : Hybrid (BM25 + dense + RRF) outperforms either alone on 85%+ of benchmarks. _**Review:** Chapter 15 (Retrieval-Augmented Generation)._

## **Q: What is Agentic RAG and how does it differ from standard RAG?**

**Answer** : **Standard RAG** follows a fixed pipeline: query _→_ retrieve _→_ generate. It has no ability to:

   - Decide whether retrieval is needed at all

   - Evaluate if retrieved documents are sufficient

   - Reformulate queries when retrieval fails

   - Combine information from multiple retrieval steps

- **Agentic RAG** treats retrieval as an _action_ in the agent’s MDP:

   - **Retrieve-or-not decision** : Agent assesses if it already knows the answer (skip retrieval for factual questions in its training data)

   - **Query planning** : Decomposes complex questions into sub-queries (“What year did X happen?” + “Who was president then?”)

   - **Self-evaluation** : After retrieval, grades relevance. If insufficient, reformulates query or tries different source.

   - **Multi-hop reasoning** : Retrieves _→_ reasons _→_ identifies knowledge gaps _→_ retrieves again

   - **Source routing** : Routes queries to appropriate knowledge bases (web for current events; internal docs for company info; code search for programming)

**Key architectural difference** : Standard RAG = deterministic pipeline. Agentic RAG = state machine with conditional transitions (LangGraph pattern with retrieve/grade/rewrite/generate nodes).

**Trade-off** : Agentic RAG is more accurate on complex queries but adds latency (multiple LLM calls for routing/grading). Use standard RAG for simple factual lookups; agentic RAG for multi-hop or ambiguous queries.

_**Review:** Chapters 15 and 17 (RAG; Agent Harness)._



## **Q: Compare Self-RAG and CRAG approaches to improving retrieval quality**

**Answer** :

**Self-RAG** (Asai et al., 2023):

- Trains special _reflection tokens_ into the LLM vocabulary

- At inference, model outputs tokens like [Retrieve], [IsRel], [IsSup], [IsUse]

- Model decides _when_ to retrieve (not every query needs it)

- After retrieval, model self-grades: Is the retrieved passage relevant? Does my answer follow from it?

- **Training** : SFT on data augmented with reflection labels from GPT-4

- **Pro** : Single model handles everything. **Con** : Requires custom training.

**CRAG** (Corrective RAG, Yan et al., 2024):

- Uses a lightweight _retrieval evaluator_ (separate model) to grade retrieved docs

- Three actions based on confidence: `Correct` (use as-is), `Ambiguous` (augment with web search), `Incorrect` (discard; fallback to web)

- Adds a _knowledge refinement_ step: extract only relevant sentences from retrieved docs

- **Pro** : Works with any frozen LLM. **Con** : Extra model for evaluation; added latency.

**Key difference** : Self-RAG embeds retrieval decisions into the LLM itself (requires training). CRAG is a pipeline approach that wraps around any LLM (no training needed). Self-RAG is more elegant; CRAG is more practical for production with existing models. _**Review:** Chapter 15 (Retrieval-Augmented Generation)._

## **Q: What is the lost-in-the-middle problem and how do you mitigate it?**

**Answer** : **The problem** : When retrieved context is long (many passages), LLMs disproportionately attend to information at the _beginning_ and _end_ of the context, ignoring information in the middle. If the answer is in passage 5 of 10, the model may miss it.

**Empirical evidence** : Liu et al. (2023) showed that for 20-document retrieval, accuracy drops by 15–20% when the relevant document is in positions 5–15 vs positions 1–3. **Mitigation strategies** :

1. **Re-rank and truncate** : Use a cross-encoder to re-rank, then only include top-3 most relevant passages (fewer = less lost-in-middle).

2. **Strategic ordering** : Place highest-relevance passages at the start AND end of context, low-relevance in the middle.

3. **Contextual compression** : Summarize each passage to 1–2 sentences before insertion. Less text = less position bias.

4. **Map-reduce** : Process each passage independently (map), then combine answers (reduce). Eliminates position effects entirely.

5. **Citation prompting** : Ask model to cite which passage it used. This forces attention to all passages.

6. **Chunk size reduction** : Smaller chunks mean fewer total chunks needed to cover the answer.



**Best practice** : Retrieve many (20+), re-rank to top 3–5, order by relevance (best first). This sidesteps the problem entirely for most use cases.

_**Review:** Chapter 15 (Retrieval-Augmented Generation)._


## **Chapter 28**

## **Quick Reference**

This chapter consolidates key equations, architecture specifications, API references, and failure mode diagnostics for rapid lookup during development and debugging.
