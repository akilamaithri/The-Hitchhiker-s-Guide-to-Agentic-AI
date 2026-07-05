---
title: "22.3 Case Study: Anthropic's Agent Design"
chapter: "Chapter 22 — Agent Skills"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "407–409"
file_path: "book/05_agentic_ai/08_agent_skills/03_case_study_anthropic_agent_design.md"
tags: []
---

## 22.3 Case Study: Anthropic's Agent Design

Anthropic's approach to agent architecture [342] provides one of the clearest articulations of skill-based agent design in production. Their philosophy emphasizes **simplicity over complexity** and **composable building blocks over monolithic frameworks**. (These patterns are also covered from an orchestration perspective in Chapter 19.)

### 22.3.1 Core Principles

1. **Start with the simplest solution.** Don't reach for agentic patterns until simpler approaches (single LLM call, retrieval + generation) have been tried and found insufficient.

2. **Workflows vs. agents.** Anthropic distinguishes between:

   - **Workflows**: Predefined orchestration of LLM calls — deterministic control flow with LLM steps at specific nodes. More predictable, easier to debug.

   - **Agents**: The LLM dynamically decides what to do next — tool selection, iteration count, and stopping criteria are all model-driven. More flexible, harder to control.

3. **Augmented LLM as the atomic unit.** The primitive is never a bare model—it is always a model bundled with its retrieval sources, callable tools, and persistent memory. This composite unit is, in practice, a skill-equipped model.

### 22.3.2 Building Block Patterns

Anthropic identifies five composable workflow patterns that function as skill templates:

**Table 22.1:** Anthropic's composable agent patterns.

| **Pattern** | **Mechanism** | **When to Use** |
|---|---|---|
| **Prompt Chaining** | Sequential LLM calls where each step's output feeds the next. Gates between steps validate intermediate results. | Multi-step transformations with clear decomposition |
| **Routing** | A classifier or LLM directs input to a specialized handler (skill) based on task type. | Distinct task categories requiring different expertise |
| **Parallelization** | Multiple LLM calls run simultaneously — either sectioning (split task) or voting (same task, aggregate). | Independent subtasks; or confidence via consensus |
| **Orchestrator–Workers** | A central LLM breaks the task into subtasks, delegates to worker LLMs, then synthesizes results. | Complex tasks where subtasks aren't predictable in advance |
| **Evaluator–Optimizer** | One LLM generates, another evaluates; iterate until quality threshold is met. | Tasks with clear quality criteria (code, writing) |

### 22.3.3 The Augmented LLM

In Anthropic's framing, the fundamental unit is not the bare model but the **augmented LLM**:

Augmented LLM = Model + Retrieval + Tools + Memory

This maps directly to the skill concept: each skill configures which retrieval sources, tools, and memory stores the model has access to for a specific task. The skill boundary defines what the model _can see and do_ within a particular invocation.

### 22.3.4 Practical Implications

## Anthropic's Key Insight

The most effective agents aren't the most complex ones. They are **simple loops with good tools**:

```python
while not done:
    action = llm.decide(context, tools)
    result = execute(action)
    context.append(result)
    done = llm.should_stop(context)
```

The intelligence comes from (1) the model's capability, (2) the quality of tool descriptions, and (3) the clarity of the task framing — not from elaborate orchestration logic. Skills provide the structure for (2) and (3).

## Design recommendations from Anthropic's approach:

- **Keep agent loops simple**: Avoid over-engineering the control flow. Let the model decide.

- **Invest in tool quality**: Detailed, unambiguous tool descriptions are more valuable than complex routing logic.

- **Use structured outputs**: Force the model to output decisions in parseable formats (JSON, function calls) — reduces skill execution errors.

- **Build in recovery**: Skills should handle errors gracefully — retry with different parameters, ask for clarification, or escalate to a human.

- **Limit scope per skill**: A skill that tries to do everything will do nothing well. Narrow, well-defined skills compose better than broad ones.
