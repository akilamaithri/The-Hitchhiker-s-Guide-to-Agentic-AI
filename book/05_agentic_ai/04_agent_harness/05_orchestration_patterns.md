---
title: "Orchestration Patterns"
chapter: "Agent Harness – Context Management and Orchestration"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "347–349"
file_path: "book/05_agentic_ai/04_agent_harness/05_orchestration_patterns.md"
tags: []
---
## **18.5 Orchestration Patterns**

Orchestration defines _how_ the agent decides what to do next. Different patterns suit different task structures.

## **18.5.1 ReAct Loop (Reason + Act)**

The **ReAct** pattern [127] interleaves reasoning (“Thought”) with action (“Act”) and observation (“Observe”) in a tight loop:

> 🖼 [Figure: image omitted from PDF extraction]

**----- Start of picture text -----**<br>
Thought t → Action t → Observation t → Thought t +1 →· · · (18.10)<br>**----- End of picture text -----**<br>


> 🖼 [Figure: image omitted from PDF extraction]

**Figure 18.5:** ReAct loop: the agent alternates between reasoning and acting until a termination condition is met.

## **Implementation Details.**

- The “Thought” step is typically a scratchpad—a chain-of-thought reasoning trace [122] that is _not_ shown to the user.



- The harness parses the model’s output to extract the action (tool name + arguments).

- A **max iterations** guard prevents infinite loops.

- The loop terminates when the model outputs a “Final Answer” action or a stop token.

## **18.5.2 Plan-and-Execute**

Rather than deciding one step at a time, the agent first generates a complete plan, then executes each step [126]:

1. **Planning phase:** Given the task, generate a structured plan (list of subtasks with dependencies).

2. **Execution phase:** Execute each subtask, potentially using a different (cheaper) model.

3. **Plan revision:** If a step fails or produces unexpected results, re-plan from the current state.

> 🖼 [Figure: image omitted from PDF extraction]

Plan-and-execute is more efficient for long-horizon tasks (fewer LLM calls) but less adaptive to unexpected observations.

## **18.5.3 Multi-Agent Orchestration**

Complex tasks benefit from multiple specialized agents working together. Four canonical patterns:

**Supervisor Pattern.** A central “supervisor” LLM receives the user request, decomposes it, and routes subtasks to specialist agents. Results are aggregated by the supervisor.

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 18.6:** Supervisor pattern: one orchestrator routes to specialist agents.

**Peer-to-Peer.** Agents communicate directly without a central coordinator. Each agent can invoke any other agent as a tool. Flexible but harder to debug and prone to circular dependencies.

**Hierarchical (Tree of Agents).** A tree structure where high-level agents delegate to mid-level agents, which delegate to leaf agents. Enables recursive task decomposition. Used in systems like AutoGen’s nested chat.



**Swarm Pattern.** Popularized by OpenAI’s Swarm library [336], this pattern uses **handoffs** : an agent can transfer control to another agent along with the full conversation context. Key concepts:

- **Agents** have instructions and tools.

- **Handoffs** are special tools that transfer control.

- **Context variables** are shared state passed between agents.

- The active agent changes dynamically based on task needs.

## **18.5.4 Human-in-the-Loop**

Production agents must know when to pause and ask for human input:

- **Approval gates:** Before irreversible actions (sending emails, deleting files, making purchases), require explicit human confirmation.

- **Escalation criteria:** Escalate when confidence is below a threshold, when the task is outside defined scope, or when a safety rule is triggered.

- **Feedback integration:** Human corrections are inserted into the context and can update the agent’s plan.

- **Async approval:** For long-running tasks, the agent can pause, notify the human via email/Slack, and resume when approved.

## **Escalation Decision Rule**

Escalate _⇐⇒ p_ success _< τ_ conf _∨_ action _∈A_ irreversible _∨_ cost _> B_ auto (18.12) � �� � � �� � � �� � low confidence irreversible over budget where _τ_ conf is the confidence threshold, _A_ irreversible is the set of irreversible actions, and _B_ auto is the autonomous spending limit.

## **18.5.5 Workflow Graphs**

For complex, structured workflows, the orchestration logic is expressed as a **directed acyclic graph** (DAG) or state machine:

- **LangGraph** [337]: Extends LangChain with a graph-based execution model. Nodes are agent steps; edges are conditional transitions. Supports cycles (for ReAct loops) and parallel branches.

- **AutoGen** [338]: Microsoft’s framework for multi-agent conversation graphs. Supports nested chats, group chats, and human-in-the-loop patterns.

- **State machines:** Explicit states (e.g., `PLANNING` , `EXECUTING` , `WAITING_FOR_HUMAN` , `DONE` ) with defined transitions. Easier to reason about and test than implicit loop logic.

_G_ = ( _V, E, σ_ 0) _, v ∈ V_ : agent step _, e ∈ E_ : conditional transition _, σ_ 0 : initial state (18.13)
