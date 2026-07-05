---
title: "Workflow Patterns"
chapter: "Agent Design Patterns"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "365–366"
file_path: "book/05_agentic_ai/05_agent_design_patterns/01_workflow_patterns.md"
tags: []
---
## **19.1 Workflow Patterns**

These patterns—adapted from Anthropic’s taxonomy of agentic building blocks [342]—use LLMs within a _predefined_ control flow. The system (not the model) decides the execution order.

## **19.1.1 Prompt Chaining**

The simplest pattern: break a complex task into a fixed sequence of LLM calls, piping the result of one call as context into the next. Validation gates between steps catch errors early before they propagate downstream.

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 19.1:** Prompt chaining with quality gates. Each step is a separate LLM call. Gates can be LLM-based or programmatic.

**When to use** : Tasks that are naturally sequential—content generation, data transformation, multi-stage analysis.

**Key advantage** : Each step can use a different prompt, model, or temperature. Intermediate results are inspectable and debuggable.



## **19.1.2 Routing**

A classifier (LLM or traditional) examines the input and dispatches to a specialized handler.

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 19.2:** Routing pattern: input is classified once, then handled by a specialist.

**When to use** : Distinct task types with different optimal prompts, tools, or models. Customer support triage, multi-modal input handling.

## **19.1.3 Parallelization**

Multiple LLM calls run concurrently, with a programmatic layer combining their outputs. Two sub-patterns emerge:

- **Sectioning (fan-out)** : Partition the input into disjoint chunks and process each independently— e.g., run security, performance, and style checks on a codebase simultaneously.

- **Voting (redundancy)** : Issue the same prompt _N_ times with different seeds or temperatures, then select the best result via majority vote [343], reward-model scoring, or LLM-as-judge.

## **Parallelization Example: Code Review**

1. **Parallel calls** : Security review _∥_ Performance review _∥_ Style review

2. **Aggregation** : Merge all findings, deduplicate, rank by severity

Latency = max(individual calls) rather than[�] (individual calls).

## **19.1.4 Orchestrator-Workers**

Here the LLM itself decides how to split the work. An orchestrator model analyzes the task, produces a plan of subtasks, dispatches each subtask to a worker LLM (potentially with different prompts or tools), and finally merges their outputs into a coherent result. The key difference from parallelization is that the decomposition logic is model-generated, not hard-coded.

**When to use** : Open-ended problems where the number and nature of subtasks cannot be enumerated at design time—e.g., “refactor this codebase” requires first understanding the dependency graph before deciding which files to modify.

## **19.1.5 Evaluator-Optimizer**

A two-model feedback loop [240]: a generator produces candidate outputs while a separate evaluator scores them against explicit criteria. If the score falls below a threshold, the evaluator’s critique is appended to the generator’s context and the cycle repeats until the quality bar is met or a retry budget is exhausted.

**When to use** : Tasks with clear quality criteria—code that must pass tests, translations that must preserve meaning, writing that must match a style guide.



> 🖼 [Figure: image omitted from PDF extraction]

**Figure 19.3:** Orchestrator-workers: the LLM decides how to decompose the task and synthesizes worker results.

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 19.4:** Evaluator-optimizer: iterative refinement without training.
