---
title: "Key UI Components for Agents"
chapter: "Agentic UI Frameworks"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "498–500"
file_path: "book/05_agentic_ai/12_agentic_ui_frameworks/03_key_ui_components_for_agents.md"
tags: []
---
## **26.3 Key UI Components for Agents**

Regardless of the overarching paradigm, agentic UIs share a set of recurring components. This section catalogs the most important, with design guidance for each.

## **26.3.1 Thought and Reasoning Display**

Modern LLMs, particularly those trained with chain-of-thought or extended thinking (e.g., OpenAI o1/o3, Anthropic Claude with extended thinking), generate substantial internal reasoning before producing a final response. Surfacing this reasoning is a double-edged sword: it increases transparency but can overwhelm users with verbose internal monologue.

Best practices:

- **Collapsible reasoning blocks** : Show a summary (“Thought for 12 seconds”) with an expand toggle for users who want details.

- **Progressive disclosure** : Show only the final conclusion by default; reasoning is available on demand.

- **Structured reasoning** : If the model produces structured thoughts (hypotheses, evidence, conclusions), render them with visual hierarchy rather than as a wall of text.

- **Reasoning vs. response distinction** : Clearly visually distinguish internal reasoning (which may contain errors or false starts) from the final response.

## **26.3.2 Tool Use Visualization**

Tool calls are the primary mechanism by which agents interact with the world. Visualizing them is essential for trust and debugging.

## **Tool Call Anatomy**

Each tool invocation has four components worth displaying: (1) the **tool name** and icon, (2) the **input arguments** (potentially large JSON), (3) the **output/result** (potentially large), and (4) **timing** (latency). The UI must balance completeness with readability.

Design patterns for tool visualization:



- **Inline tool cards** : Compact cards within the message stream showing tool name, a one-line summary of inputs, and status (running/success/error). Expandable for full details.

- **Tool timeline** : A horizontal timeline showing all tool calls in a turn, with durations, enabling identification of bottlenecks.

- **Input/output diff** : For tools that modify state (e.g., file editing), show a before/after diff.

- **Tool icons and branding** : Recognizable icons for common tools (web search, code execution, file system, APIs) enable rapid scanning.

- **Error highlighting** : Failed tool calls shown in red with the error message and any retry attempts.

## **26.3.3 Progress Indicators**

Multi-step agentic tasks require rich progress feedback:

- **Step-level progress** : A numbered list of planned steps with checkmarks as each completes. For dynamic plans, steps can be added or removed as the agent adapts.

- **Token streaming indicators** : A blinking cursor or animated ellipsis during generation; a token-per-second counter for power users.

- **Estimated completion** : Where feasible, an ETA based on task complexity and historical performance. Displayed with appropriate uncertainty (“approximately 2–5 minutes”).

- **Subtask nesting** : For hierarchical tasks, a tree-structured progress view with expandable subtasks.

- **Cancellation** : A clearly visible “Stop” button that gracefully halts the agent and summarizes work completed so far.

## **26.3.4 Approval Gates**

Approval gates are the primary mechanism for human-in-the-loop control. They must be designed to be _informative_ (giving users enough context to make a good decision) without being _fatiguing_ (requiring approval for every trivial action).

## **Alert Fatigue in Approval Gates**

If an agent requests approval too frequently, users will begin approving reflexively without reading— defeating the purpose of the gate. Tiered approval policies (see Section 26.7) are essential to maintain meaningful oversight.

Approval gate UI elements:

- **Action summary** : Plain-language description of what the agent wants to do (“Send an email to john@example.com with the attached report”).

- **Risk indicator** : Visual signal of action reversibility (green = easily undoable, yellow = hard to undo, red = irreversible).

- **Approve / Reject / Modify** : Three-option interface; “Modify” opens an editor for the action parameters before approval.

- **Context panel** : Expandable section showing why the agent wants to take this action (relevant reasoning, prior steps).

- **Timeout behavior** : Clear indication of what happens if the user doesn’t respond (agent pauses, not proceeds).



## **26.3.5 Context Display**

Agents maintain internal state—memory, active tools, retrieved documents, conversation history— that influences their behavior. Making this state visible helps users understand and predict agent behavior.

- **Memory panel** : Shows what the agent currently “remembers” about the user, task, and prior interactions. Editable by the user.

- **Active tools list** : Which tools are currently available to the agent, with enable/disable toggles.

- **Retrieved context** : Documents or data chunks currently in the agent’s context window, with source citations.

- **Token budget indicator** : How much of the context window is consumed, helping users understand when to start a new session.

## **26.3.6 Error and Recovery UI**

Agents fail—tools return errors, models hallucinate, plans become infeasible. The UI must handle failures gracefully:

- **Error cards** : Inline display of failures with the error type, message, and the agent’s interpretation.

- **Retry controls** : Manual retry button with optional parameter adjustment.

- **Alternative approaches** : When the primary approach fails, the agent proposes alternatives; the UI presents them as selectable options.

- **Partial results** : If a multi-step task fails midway, the UI shows completed steps and their outputs, preserving partial value.

- **Escalation path** : A clear path to human support or manual completion when the agent cannot proceed.

## **26.3.7 Confidence Indicators**

LLMs are probabilistic systems with calibrated (or miscalibrated) uncertainty. Surfacing confidence helps users know when to trust and when to verify:

- **Verbal hedging display** : Highlight phrases like “I’m not certain” or “you may want to verify” to draw attention to low-confidence claims.

- **Source quality indicators** : For retrieved information, show source recency, authority, and relevance scores.

- **Explicit uncertainty requests** : A “How confident are you?” button that prompts the agent to self-assess and explain its uncertainty.

- **Verification suggestions** : For high-stakes outputs, the agent proactively suggests verification steps (“I recommend checking this calculation independently”).
