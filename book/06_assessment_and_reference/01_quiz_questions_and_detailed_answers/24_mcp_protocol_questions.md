---
title: "MCP Protocol Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "562–563"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/24_mcp_protocol_questions.md"
tags: []
---
## **27.24 MCP Protocol Questions**

## **Q: Explain MCP’s N+M architecture and why it matters for the agent ecosystem**

**Answer** : **The N** _×_ **M problem** : Without MCP, _N_ agent frameworks must each implement integrations with _M_ tools = _N × M_ total integrations. Adding one new tool requires _N_ implementations.

**MCP’s N+M solution** : Standardize the interface. Each agent implements one MCP client ( _N_ total). Each tool implements one MCP server ( _M_ total). Total integrations = _N_ + _M_ .

**Concrete example** : 5 agent frameworks (LangChain/AutoGen/CrewAI/Claude/custom) _×_ 20 tools (GitHub/Slack/DB/filesystem/. . . ) = 100 integrations without MCP. With MCP: 5 clients + 20 servers = 25 implementations.

**Why it matters** :

1. **Tool reuse** : Build a tool server once; use from any MCP-compatible agent

2. **Agent portability** : Switch from Claude to a custom agent without rewriting tool integrations

3. **Ecosystem growth** : Lower barrier to adding new tools incentivizes the community to build more

4. **Composability** : Connect multiple servers to one agent dynamically at runtime

**Analogy** : USB standardized peripheral connections. Before USB: every device had a proprietary connector. After USB: one port fits all. MCP does the same for agent-tool connections. _**Review:** Chapter 20 (Model Context Protocol)._

## **Q: What are MCP’s four core primitives and when do you use each?**

|**Answer**:||||
|---|---|---|---|
|**Primitive**|**Direction**|**Purpose**|**Example**|
|Tools|Client _→_Server|Execute actions|`create_issue`; `query_db`|
|Resources|Client _→_Server|Read data|File contents; DB records|
|Prompts|Client _→_Server|Get templates|“Summarize this PR” template|
|Sampling|Server _→_Client|Request LLM gen|Server asks LLM to classify|
|**Key distinctions**:||||



- **Tools vs Resources** : Tools have _side effects_ (create/modify/delete). Resources are _readonly_ . This distinction matters for safety — an agent can freely read resources but must get approval for tools.

- **Sampling** reverses the direction: normally the client (agent) calls the server (tool). With Sampling the server asks the client’s LLM for help. Use case: a code analysis server needs the LLM to interpret a code snippet.

- **Prompts** are metadata (reusable templates) not execution. They help the agent formulate better tool calls.

_**Review:** Chapter 20 (Model Context Protocol)._
