---
title: "Trajectory Buffers for LLM Agents"
chapter: "Chapter 12 — LLM Agentic Training"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "218–219"
file_path: "book/02_rl_methods_for_llms/09_llm_agentic_training/02_trajectory_buffers_for_llm_agents.md"
tags: []
---

# 12.2 Trajectory Buffers for LLM Agents

In the context of LLM agents, traditional RL replay buffers undergo a structural transformation. Instead of storing low-dimensional numerical tensors, agentic buffers — often called **Trajectory Buffers**, **Experience Pools**, or **Memory Banks** — manage complex textual histories, tool execution outputs, and explicit reasoning steps.

## 12.2.1 Mathematical Structure of an LLM Agent Buffer

In classic RL, a replay buffer stores a flat tuple ( _s, a, r, s′_ ). For an LLM agent, this expands into high-dimensional tokenized text structures:

_et_ = ( _St, At, Rt, St_+1) (12.1)

- _St_ : The **complete context state** — system prompt, user objective, conversation history, and current environmental variables (e.g., HTML source code, directory structures, database schemas).

- _At_ : The agent's **generated output**, typically composed of a Chain-of-Thought (CoT) reasoning string followed by a structured tool call:

  _At_ = { text_reasoning, json_tool_call } (12.2)

- _Rt_ : **Evaluation signals** derived from external execution environments (unit test passes, compiler flags, API response codes) or verified by an LLM-as-a-judge system.

- _St_+1: The **updated context window**, which appends tool output text or error logs directly into the conversation history.

**Concrete Agent Trajectory: Code Debugging**

**Step 1** : _S_1 = "Fix the failing test in `utils.py`"

_A_1 = _"Let me read the file first"_ + `read_file("utils.py")`
_R_1 = 0 (intermediate step)

**Step 2** : _S_2 = [previous context + file contents]

_A_2 = _"The bug is on line 42, off-by-one error"_ + `edit_file("utils.py", ...)`

_R_2 = 0 (intermediate step)

**Step 3** : _S_3 = [previous context + edit confirmation]
_A_3 = _"Let me verify the fix"_ + `run_tests()`
_R_3 = +1.0 (all tests pass — sparse terminal reward)
