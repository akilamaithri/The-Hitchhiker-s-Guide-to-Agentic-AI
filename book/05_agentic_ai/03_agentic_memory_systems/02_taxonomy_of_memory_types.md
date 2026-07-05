---
title: "Taxonomy of Memory Types"
chapter: "Agentic Memory Systems"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "314–315"
file_path: "book/05_agentic_ai/03_agentic_memory_systems/02_taxonomy_of_memory_types.md"
tags: []
---
## **17.2 Taxonomy of Memory Types**

## **17.2.1 Working Memory (Short-Term)**

Working memory is the agent’s _active workspace_ : the information currently being manipulated. In LLM agents it corresponds to:

- **Scratchpads.** Intermediate reasoning steps written to a dedicated buffer before producing a final answer (e.g. chain-of-thought [122], scratchpad [307]).

- **Chain-of-thought buffers.** The sequence of reasoning tokens _z_ 1 _, z_ 2 _, . . . , zk_ generated before the answer token _a_ , modeled as _p_ ( _a | x_ ) =[�] _z[p]_[(] _[a][ |][ x, z]_[)] _[ p]_[(] _[z][|][ x]_[).]

- **Conversation context.** The recent turn history [( _u_ 1 _, a_ 1) _, . . . ,_ ( _ut, at_ )] kept in the context window.

Working memory is _fast_ (zero retrieval latency—it is already in context), _volatile_ (lost when the context is cleared), and _capacity-limited_ (bounded by _L_ ).

## **17.2.2 Episodic Memory (Experience-Based)**

Episodic memory stores _specific past events_ indexed by context and time. For agents:

- **Past interactions.** Full or summarized records of prior conversations, task attempts, and their outcomes.

- **Successful trajectories.** High-reward action sequences that can be retrieved as few-shot exemplars for similar future tasks.

- **Failure cases.** Documented mistakes with root-cause annotations, enabling the agent to avoid repeating errors.

- **Retrieval-augmented episodic recall.** Given a new task _q_ , retrieve the _k_ most similar past episodes _{ei}[k] i_ =1[and][include][them][in][context.]

Episodic memory is typically implemented as a vector store (Section 17.3.1) with embeddings over episode summaries.



## **17.2.3 Semantic Memory (World Knowledge)**

Semantic memory encodes _general facts and concepts_ decoupled from specific episodes:

- **Factual knowledge.** Entities, attributes, and relationships (e.g. “Paris is the capital of France”).

- **Domain concepts.** Definitions, taxonomies, and ontologies relevant to the agent’s task domain.

- **Knowledge graphs.** Structured representations _G_ = ( _V, E_ ) where nodes _v ∈V_ are entities and edges _e ∈E_ are typed relations.

Unlike episodic memory, semantic memory is _context-independent_ : the fact that water boils at 100 _[◦]_ C is true regardless of when or where it was learned.

## **17.2.4 Procedural Memory (Skills)**

Procedural memory encodes _how to do things_ —skills and action patterns that have been automatized:

- **Learned tool-use patterns.** Which API to call for which task, how to format inputs, how to handle errors.

- **Action sequences.** Multi-step procedures (e.g. “to deploy code: run tests _→_ build image _→_ push _→_ update manifest”).

- **Policies as memory.** The model weights _θ_ themselves encode procedural knowledge; finetuning on successful trajectories is a form of procedural memory consolidation.

## **Memory Type Classification**

An agent helping with software development uses:

- **Working** : the current file being edited, the error message just received.

- **Episodic** : “Last week I fixed a similar `NullPointerException` in module X by adding a null check at line 42.”

- **Semantic** : “Python’s `asyncio.gather` runs coroutines concurrently; exceptions propagate unless `return_exceptions=True` .”

- **Procedural** : the standard debugging workflow: reproduce _→_ isolate _→_ hypothesize _→_ test _→_ fix.
