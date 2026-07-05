---
title: "Agent Communication Protocols"
chapter: "Quick Reference"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "575–575"
file_path: "book/06_assessment_and_reference/02_quick_reference/10_agent_communication_protocols.md"
tags: []
---
## **28.10 Agent Communication Protocols**

|**Protocol**||**Scope**|||**Transport**|||**Key Concept**|**Key Concept**|||
|---|---|---|---|---|---|---|---|---|---|---|---|
|MCP||Tool integration|||stdio / HTTP+SSE|||Server exposes|tools; client||discovers|
|||||||||& calls||||
|A2A||Agent-to-agent|||HTTP + JSON-RPC|||Tasks|with||lifecycle|
|||||||||(submitted_→_working_→_done)||||
|OpenAI Function Calling||Tool use|||API payload|||JSON schema|in|`tools[]`|array|
|**28.11**|**Context Window **||**Budget**|||||||||
||_C ≥_|_S_<br>����<br>+|_M_<br>����|+|_T_<br>����<br>+<br>_H_<br>����|+|_R_<br>����|||(28.22)||
|||system<br>memory/RAG|||tool defs<br>history||reserved output|||||



**Rule of thumb** for 128K context:

- System prompt: 1–4K tokens (fixed)

- Tool definitions: 2–8K (scales with # tools)

- RAG context: 4–16K (top- _k_ chunks)

- History: grows unbounded _→_ summarize/truncate

- Reserved output: 2–8K
