---
title: "State Management · Error Handling and Recovery"
chapter: "Agent Harness – Context Management and Orchestration"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "349–352"
file_path: "book/05_agentic_ai/04_agent_harness/06_state_management.md"
tags: []
---
## **18.6 State Management**

Agents are inherently stateful. The harness must manage multiple layers of state:



> 🖼 [Figure: image omitted from PDF extraction]

**Figure 18.7:** Example workflow graph for a human-in-the-loop agent. States and conditional transitions are explicit, making the control flow auditable.

## **18.6.1 Conversation State**

The message history is the primary state artifact. Each message has:

- **Role:** `system` , `user` , `assistant` , `tool` .

- **Content:** Text, tool call, or tool result.

- **Metadata:** Timestamp, token count, importance score, compression status.

## **18.6.2 Task State**

For long-running tasks, the harness tracks:

- **Progress:** Which subtasks are complete, in-progress, or pending.

- **Checkpoints:** Serialized state snapshots that allow resumption after failure.

- **Rollback:** The ability to undo the last _k_ actions if a mistake is detected.

## **18.6.3 Agent State**

The agent’s internal state includes:

- **Current plan:** The sequence of steps the agent intends to take.

- **Pending actions:** Tool calls that have been issued but not yet returned.

- **Beliefs:** Facts the agent has established (e.g., “the user’s timezone is UTC+9”).

## **18.6.4 Persistent State**

For cross-session continuity [228, 316]:

- **User profiles:** Preferences, past interactions, learned facts about the user.

- **Long-term memory:** Vector database of past conversations, searchable by semantic similarity.

- **Task history:** Completed tasks with outcomes, used for few-shot retrieval.

## **State as a First-Class Citizen**

In early agent frameworks, state was an afterthought—a global dictionary passed around. Production systems treat state as a first-class citizen with explicit schemas, versioning, and migration paths. Think of agent state like a database schema: define it carefully upfront, because changing it later is painful.



## **18.7 Error Handling and Recovery**

Agents operate in adversarial, unpredictable environments. Robust error handling is non-negotiable.

## **18.7.1 Retry Strategies**

- **Exponential backoff:** For transient failures (rate limits, network errors), retry after min(2 _[k] · t_ 0 + _ϵ, t_ max) seconds, where _k_ is the retry count and _ϵ_ is random jitter.

- **Fallback models:** If the primary model is unavailable or returns an error, fall back to a secondary model (potentially less capable but available).

- **Graceful degradation:** If a tool is unavailable, inform the model and let it attempt the task without that tool.

The backoff delay for the _k_ -th retry is:

> 🖼 [Figure: image omitted from PDF extraction]

## **18.7.2 Loop Detection**

Agents can get stuck in infinite loops—repeatedly calling the same tool with the same arguments, or oscillating between two states. Detection and self-correction strategies [224]:

- **Max iteration guard:** Hard limit on the number of steps per task (e.g., 50 steps).

- **Action deduplication:** Hash each (tool, args) pair; if the same call appears _k_ times, break the loop.

- **Progress detection:** If the agent’s state has not changed in _k_ steps, trigger a “stuck” handler.

Formally, a loop is detected when the same action hash appears within a sliding window of size _W_ :

loop_detected _⇐⇒∃ i < j ≤ t_ : hash(action _i_ ) = hash(action _j_ ) _∧ j − i ≤ W_ (18.15)

## **18.7.3 Graceful Failure**

When the agent cannot complete a task:

1. Explain what was accomplished (partial results).

2. Explain why the task could not be completed.

3. Suggest recovery actions (e.g., “Please provide your API key to enable web search”).

4. Preserve state so the task can be resumed.

## **18.7.4 Observability**

## **The Observability Triad for Agents**

- **Traces:** End-to-end trace of each agent run, with spans for each LLM call, tool call, and state transition. Tools: LangSmith, Arize Phoenix, OpenTelemetry.

- **Logs:** Structured logs for every event (prompt sent, response received, tool called, error raised). Include token counts, latency, and cost.

- **Metrics:** Aggregate statistics—task success rate, average steps per task, tool error rate, cost per task, p95 latency.



## **The Debugging Gap**

LLM agents are notoriously hard to debug because failures are often _semantic_ (the model made a wrong decision) rather than _syntactic_ (a code exception). Invest in replay tooling: the ability to re-run any past agent trace with a modified prompt or model, and compare outputs side-by-side.
