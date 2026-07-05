---
title: "Agent Communication (A2A) Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "563–564"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/25_agent_communication_a2a_questions.md"
tags: []
---
## **27.25 Agent Communication (A2A) Questions**

## **Q: How does Google’s A2A protocol differ from MCP and when do you need both?**

**Answer** : **Core distinction** :

- **MCP** : Agent _↔_ Tool (structured function calls with defined schemas)

- **A2A** : Agent _↔_ Agent (opaque task delegation — you don’t know how the other agent works)

**Key A2A concepts** :

- **Agent Cards** : JSON describing what an agent can do (like a resume). Discovery mechanism.

- **Opaque execution** : Requester doesn’t see internal reasoning of the delegate. Just sends task and gets result.

- **Task lifecycle** : submitted _→_ working _→_ completed/failed (with streaming updates via SSE)

## **When you need both** :

1. An orchestrator agent uses **A2A** to delegate “research this topic” to a research agent

2. The research agent uses **MCP** to call web search and file read and database tools

3. Results flow back via A2A to the orchestrator

**Architecture** : A2A sits at the _inter-agent_ layer; MCP sits at the _agent-tool_ layer. A complete system uses both: A2A for coordination between agents and MCP for each agent’s tool access. _**Review:** Chapters 20 and 22 (MCP; Agent-to-Agent Communication)._

## **Q: What is the Contract Net Protocol and how does it apply to LLM agents?**

**Answer** : The **Contract Net Protocol** (CNP) is a task allocation mechanism from distributed AI:

**Steps** :

1. **Announce** : Manager broadcasts task description to all available agents

2. **Bid** : Agents assess their capability and submit bids (confidence; estimated cost; estimated time)

3. **Award** : Manager selects best bid(s) based on criteria (capability/cost/availability)

4. **Execute** : Winning agent(s) perform the task

5. **Report** : Agent reports results back to manager

## **For LLM agents** :

- **Bidding = self-assessment** : Each agent LLM evaluates “can I do this task well?” and provides a confidence score. This requires calibrated self-knowledge.

- **Specialization emerges** : Code agents bid high on code tasks; research agents bid high on research tasks. No central routing logic needed.

- **Load balancing** : If one agent is busy (high estimated time) others win the contract.



- **Failure handling** : If awarded agent fails then re-announce to remaining agents (automatic failover).

**Limitation for LLMs** : LLMs often overestimate their capabilities (hallucinate confidence). Bids should incorporate track record (historical success rate on similar tasks) not just self-reported confidence.

_**Review:** Chapters 22 and 23 (A2A; Multi-Agent Systems)._
