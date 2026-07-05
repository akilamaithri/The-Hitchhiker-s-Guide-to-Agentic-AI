---
title: "Agentic Memory Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "558–560"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/22_agentic_memory_questions.md"
tags: []
---
## **27.22 Agentic Memory Questions**

## **Q: Compare the four types of agentic memory and when each is critical**

## **Answer** :

|**Answer**:||
|---|---|
|**Type**<br>**What it stores**<br>**Access pattern**|**Critical when**|
|Working<br>Current<br>contex-<br>Always in context|Complex multi-step reasoning|
|t/scratchpad||
|Episodic<br>Past experiences<br>Retrieved by similar-|Learning from past mistakes|
|ity||
|Semantic<br>Facts and knowledge<br>Retrieved by concept|Domain-specifc tasks|
|Procedural<br>Skills and patterns<br>Triggered<br>by<br>task|Repeated tool-use|
|type||
|**Key insight**: These aren’t independent — they interact. Episodic memory feeds semantic memory||
|(generalizing from episodes to facts). Procedural memory is|refned by episodic feedback (learning|
|which tool sequences work). Working memory orchestrates|retrieval from all other types.|
|**MemGPT analogy**: Working = hot (in-context), Episodic/Semantic = warm (vector store),||
|Procedural = cold (archived policies). The agent itself decides when to page information in/out.||
|**_Review:_** _Chapter 16 (Agentic Memory Systems)._||



## **Q: How does temporal decay work in memory retrieval and why is it important?**

**Answer** : **Temporal decay** down-weights older memories during retrieval:

score( _m_ ) = _α ·_ similarity( _q, m_ ) + (1 _− α_ ) _·_ recency( _m_ )

- where recency( _m_ ) = _e[−][λ][·]_[∆] _[t]_ with ∆ _t_ = time since last access. **Why it’s important** : 1. **Relevance decay** : User preferences change. A preference from 6 months ago may be outdated.

- 2. **Contradiction resolution** : When old and new information conflict, recency bias naturally prefers current truth.

- 3. **Retrieval efficiency** : Without decay, memory grows unbounded and retrieval returns increasingly irrelevant ancient items.

- 4. **Cognitive plausibility** : Humans forget too — recent events are more accessible. This mirrors the spacing effect.

**Access-based refresh** : When a memory is retrieved and used, its timestamp updates (similar to LRU caching). Frequently-accessed memories stay “fresh” regardless of creation date. **Decay rate tuning** : _λ_ depends on domain. Customer service: high decay (preferences change fast). Legal/medical: low decay (facts persist). Can be learned via RL. _**Review:** Chapter 16 (Agentic Memory Systems)._

## **Q: How can RL be used to train memory operations?**

**Answer** : Memory operations (write/read/update/delete) can be actions in the agent’s MDP: **Formulation** :

- **State** : Current context + memory state

• **Actions** : Standard actions + `memory_write(key/value)` , `memory_read(query)` , `memory_delete(key)`



- **Reward** : Task success (did memory help?) + memory efficiency penalty (fewer reads = better)

## **What RL learns** :

1. **What to store** : Important information (API keys/user preferences) vs ephemeral details

2. **When to retrieve** : Before answering domain questions vs during general chat

3. **Compression policy** : When to summarize old memories vs keep verbatim

4. **Forgetting** : When old information is stale and should be removed

**Training signal** : Counterfactual — “would the agent have succeeded if it hadn’t stored/retrieved this memory?” Implemented via trajectory comparison: trajectories with good memory use get higher rewards.

**Challenge** : Delayed reward — storing information now may only help 100 steps later. Requires long-horizon credit assignment (GAE with high _λ_ ).

_**Review:** Chapters 12 and 16 (LLM Agentic Training; Agentic Memory Systems)._
