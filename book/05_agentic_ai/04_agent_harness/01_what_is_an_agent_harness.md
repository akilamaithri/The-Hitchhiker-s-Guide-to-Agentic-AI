---
title: "What Is an Agent Harness? · Context Window Management"
chapter: "Agent Harness – Context Management and Orchestration"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "338–342"
file_path: "book/05_agentic_ai/04_agent_harness/01_what_is_an_agent_harness.md"
tags: []
---
## **18.1 What Is an Agent Harness?**

## **Definition: Agent Harness**

An **agent harness** is the runtime infrastructure that wraps an LLM to transform it from a stateless text-completion engine into a stateful, goal-directed agent capable of multi-step reasoning, tool use, memory retrieval, and interaction with external systems.

The harness enforces a clean **separation of concerns** :

- **Reasoning** – delegated entirely to the LLM; the harness does not second-guess model outputs.

- **Execution** – the harness dispatches tool calls, manages I/O, and enforces sandboxing.

- **Memory** – the harness maintains short-term (context window), working (scratchpad), and long-term (vector store / database) memory.

- **Communication** – the harness handles message routing between agents, users, and external services.

- **Observability** – the harness instruments every step for logging, tracing, and debugging.

## **Why Separate Concerns?**

A language model is a function _fθ_ : tokens _→_ tokens. It has no persistent state, no ability to call APIs, and no awareness of time. The harness is the “operating system” that gives the model a body—persistent memory, actuators (tools), and a scheduler (orchestrator) [316]. Just as an OS abstracts hardware from applications, the harness abstracts infrastructure from the model.



> 🖼 [Figure: image omitted from PDF extraction]

**Figure 18.1:** High-level architecture of an agent harness. The LLM handles only reasoning; all execution, memory, routing, and observability are managed by the harness.

## **18.2 Context Window Management**

The context window is the agent’s working memory. Every token in the window costs money and latency; every token _not_ in the window is invisible to the model. Managing this finite resource is one of the most consequential engineering decisions in agent design.

## **18.2.1 The Context Budget Problem**

Let _C_ be the maximum context length (in tokens) supported by the model. The context is partitioned into several competing components:

> 🖼 [Figure: image omitted from PDF extraction]

As a conversation grows, _H_ expands without bound while _C_ remains fixed. Tool outputs can be large (e.g., a web page, a code execution result), causing sudden spikes in _T_ + _H_ . The harness must continuously enforce Equation 18.1.

## **The Silent Truncation Trap**

Many LLM APIs silently truncate input that exceeds the context limit, dropping tokens from the _middle_ or _beginning_ of the prompt. This can cause the model to lose its system prompt, forget earlier instructions, or hallucinate based on incomplete context—all without any error signal. Always count tokens _before_ sending and handle overflow explicitly.

## **18.2.2 Context Allocation Strategies**

**Fixed Budget Allocation.** Assign hard token limits to each component:

> 🖼 [Figure: image omitted from PDF extraction]

Fixed allocation is simple and predictable but wastes capacity when some components are small.



**Dynamic Allocation.** Solve a constrained optimization at each turn:

> 🖼 [Figure: image omitted from PDF extraction]

where Utility is a task-specific scoring function (e.g., weighted sum of relevance scores). In practice, dynamic allocation is approximated greedily: fill the highest-priority components first, compress or truncate lower-priority ones.

## **18.2.3 Context Compression**

When _H_ exceeds its budget, the harness must compress history without losing critical information.

**Summarization of Old Turns.** Replace the oldest _k_ turns with an LLM-generated summary [316]:

> 🖼 [Figure: image omitted from PDF extraction]

The summary is typically 5–10 _×_ shorter than the original. A dedicated “summarizer” model (smaller and cheaper) can be used for this step.

**Selective Retention.** Score each message by relevance to the current query _q_ :

> 🖼 [Figure: image omitted from PDF extraction]

where _e_ ( _·_ ) is an embedding function and recency( _i_ ) = _i/n_ . Retain the top- _k_ messages by score.

**Importance-Weighted Truncation.** Assign importance weights _wi_ to each turn (e.g., turns containing tool results or user corrections get higher weight). Truncate lowest-weight turns first:

> 🖼 [Figure: image omitted from PDF extraction]

This is a variant of the 0/1 knapsack problem, solvable greedily by sorting on _wi/|mi|_ .

## **18.2.4 Sliding Window Approaches**

- **FIFO (First-In, First-Out):** Drop the oldest messages when the window fills. Simple but loses early context (e.g., original task description).

- **Importance-Ranked Retention:** Keep the system prompt and first user message pinned; apply importance scoring to the rest.

- **Hierarchical Summarization:** Maintain a multi-level summary pyramid—recent turns verbatim, older turns as paragraph summaries, oldest turns as a single abstract.

## **18.2.5 Recursive Context Decomposition**

The strategies above—summarization, selective retention, sliding windows—all accept a fundamental constraint: _everything must fit in one context window_ . A more radical approach rejects this constraint entirely: let the model **recursively call itself** (or a sub-model) on partitions of the context, aggregating results across calls [331].

## **Recursive Language Model (RLM)**

A **Recursive Language Model** replaces a single monolithic LLM call _M_ ( _q, C_ ) with a recursive decomposition:

RLM( _q, C_ ) = _M_ ( _q,_ RLM( _q_ 1 _, C_ 1) _,_ RLM( _q_ 2 _, C_ 2) _, . . ._ ) (18.7)



> 🖼 [Figure: image omitted from PDF extraction]

**Figure 18.2:** Three sliding-window strategies. Red = pinned, gray = dropped, blue = retained verbatim, yellow = summarized, green = new message.

where the root model partitions the context _C_ into chunks _{Ci}_ , formulates sub-queries _{qi}_ , spawns recursive calls to process each chunk, and then synthesizes the results into a final answer. No single call ever sees the full context—the model manages what to examine at each recursion level.

**Why Recursion Helps.** Context rot—the empirical degradation of model accuracy as context length grows—means that even models with large context windows (128k+) perform worse on long inputs. By keeping each individual call short and focused, recursive decomposition avoids this degradation entirely. Zhang et al. [331] demonstrated that a recursive GPT-5-mini _outperforms_ non-recursive GPT-5 on difficult long-context benchmarks, while being cheaper per query.

**Implementation Pattern.** A practical RLM harness provides the model with a REPL environment containing the context as a variable. The model can:

1. **Inspect** the context programmatically (regex, slicing, length checks).

2. **Partition** it into manageable chunks based on structure or relevance.

3. **Sub-query** by spawning recursive LLM calls over each chunk.

4. **Aggregate** sub-results into a final answer.

## **Recursive Summarization of a Large Codebase**

```
defrecursive_summarize (context:str ,query:str ,
model:LLM ,max_tokens:int=8000):
"""Recursivelysummarizecontextthatexceedswindow."""
ifcount_tokens(context)<=max_tokens:
#Basecase:contextfitsinonecall
returnmodel.call(f"{query }\n\nContext :\n{context}")
#Recursivecase:splitandsub -query
chunks=split_by_structure (context ,max_tokens//2)
sub_results=[]
fori,chunkinenumerate(chunks):
sub_q=f"Summarizethissectionrelevantto:{query}"
sub_results.append(
recursive_summarize (chunk ,sub_q ,model ,max_tokens)
)
#Aggregate:synthesizesub -results
combined="\n---\n".join(sub_results)
returnmodel.call(
f"Giventhesepartialsummaries ,answer:{query}"
f"\n\nSummaries :\n{combined}"
```



> 🖼 [Figure: image omitted from PDF extraction]

**----- Start of picture text -----**<br>
)<br>**----- End of picture text -----**<br>


This pattern generalizes beyond summarization: recursive search (find a needle across millions of tokens), recursive analysis (audit a large codebase), and recursive extraction (parse a corpus of documents) all follow the same decompose–recurse–aggregate structure.

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 18.3:** Recursive Language Model (RLM). The root model partitions the context into chunks, spawns sub-LLM calls at depth 1, which may recurse further (depth 2). Results flow back up (dashed green arrows) and are aggregated into a final answer. No single call processes the full context.

## **18.2.6 Token Counting and Budget Monitoring**

## **Pre-Flight Token Check**

Before every LLM call, the harness must:

1. Count tokens in the assembled prompt (using the model’s tokenizer, not a word-count approximation).

2. Compare against _C − R_ (context limit minus reserved output tokens).

3. If over budget: trigger compression, truncation, or raise an explicit error.

4. Log the token breakdown by component for observability.

Token counting should use the model’s _exact_ tokenizer (e.g., `tiktoken` for OpenAI models, `transformers` tokenizer for open-source models). Rule-of-thumb approximations (“4 chars per token”) can be off by 20–40% for code, JSON, or non-English text.
