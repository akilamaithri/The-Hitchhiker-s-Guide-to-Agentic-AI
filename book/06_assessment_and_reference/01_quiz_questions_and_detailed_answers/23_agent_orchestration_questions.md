---
title: "Agent Orchestration Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "560–562"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/23_agent_orchestration_questions.md"
tags: []
---
## **27.23 Agent Orchestration Questions**

## **Q: Explain the context budget problem and how to solve it with dynamic allocation**

**Answer** : **The problem** : An agent has context window _L_ tokens but needs space for:

_C_ = _S_ + _M_ + _T_ + _H_ + _R ≤ L_

where _S_ = system prompt, _M_ = memory/retrieved context, _T_ = tool descriptions, _H_ = conversation history, _R_ = reserved for response.

As conversations grow, _H_ increases and pushes out other components.

**Dynamic allocation strategy** :

1. **Fixed minimums** : _S_ min, _R_ min are non-negotiable

2. **Adaptive history** : Summarize old turns when _H > H_ max. Keep last _k_ turns verbatim; summarize the rest.

3. **On-demand tools** : Only include tool descriptions relevant to current query (not all 50 tools). Use a classifier or embedding similarity to select top- _k_ tools.

4. **Lazy memory** : Retrieve memory only when needed (after analyzing the query) rather than pre-loading.

**Overflow handling** : When total exceeds _L_ even after compression:

- Drop least-important tool descriptions

- Aggressively summarize history to 1-sentence-per-turn

- Reduce memory slots

- If still over: truncate with warning to user

**Pre-flight check** : Always count tokens BEFORE calling the LLM. Never discover overflow at inference time.

_**Review:** Chapter 17 (Agent Harness – Context Management and Orchestration)._



## **Q: Compare ReAct vs Plan-and-Execute orchestration patterns**

**Answer** :

**ReAct** (Reason + Act):

- Loop: Thought _→_ Action _→_ Observation _→_ Thought _→_ . . .

- Each step decides the next action based on all previous observations

- **Pro** : Adaptive — can change direction based on tool outputs

- **Con** : Myopic — no upfront planning; can get stuck in loops; each LLM call sees entire history (expensive)

## **Plan-and-Execute** :

- Phase 1: Generate full plan (list of steps)

- Phase 2: Execute steps sequentially (simpler executor; possibly cheaper model)

- Phase 3: Re-plan if execution fails

- **Pro** : Efficient (planning once is cheaper than reasoning every step); parallelizable independent steps

- **Con** : Brittle plans — if early steps fail the plan may be invalid. Re-planning adds latency.

## **When to use which** :

- ReAct: Exploratory tasks; unknown environments; tasks where each step’s result determines the next

- Plan-and-Execute: Well-defined tasks; known tool set; parallelizable sub-tasks; cost-sensitive deployments

- **Hybrid** : Plan at high level then ReAct within each plan step (LangGraph’s recommended pattern)

## _**Review:** Chapters 17 and 18 (Agent Harness; Agent Design Patterns)._

## **Q: How do you detect and prevent infinite loops in agent execution?**

**Answer** : Agents can enter infinite loops when they repeat the same action expecting different results.

## **Detection methods** :

1. **Max iteration guard** : Hard limit (e.g., 25 steps). Simple but loses work on genuinely long tasks.

2. **Action hash window** : Hash the last _k_ (action/observation) pairs. If current hash matches a hash from the last _w_ steps then loop detected.

3. **Semantic similarity** : Embed recent actions. If cosine similarity between consecutive actions exceeds threshold ( _>_ 0.95) then likely stuck.

4. **Progress monitoring** : Define task-specific progress metrics. If no progress in _N_ steps then intervene.

## **Recovery strategies** :

1. **Inject hint** : Add system message: “You seem to be repeating actions. Try a different approach.”



2. **Force different action** : Mask the repeated action from the action space for the next step.

3. **Escalate** : Return to user with partial results and ask for guidance.

4. **Backtrack** : Reset to a checkpoint before the loop began and try alternative path.

**Best practice** : Combine max iterations (safety net) + hash-based detection (early intervention) + graceful escalation (preserve user trust).

_**Review:** Chapters 17 and 18 (Agent Harness; Agent Design Patterns)._
