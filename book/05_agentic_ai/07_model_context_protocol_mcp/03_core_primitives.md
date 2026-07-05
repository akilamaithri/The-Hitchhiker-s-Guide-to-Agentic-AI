---
title: "Core Primitives"
chapter: "Model Context Protocol (MCP)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "388–388"
file_path: "book/05_agentic_ai/07_model_context_protocol_mcp/03_core_primitives.md"
tags: []
---
## **21.3 Core Primitives**

MCP defines four core primitives that servers can expose to clients. Each primitive has a distinct purpose, direction of control, and use case.

## **21.3.1 Tools**

**Tools** are the most important primitive—they are function-like operations that the server exposes for the LLM to invoke. A tool has:

- A **name** (unique identifier within the server)

- A **description** (natural language explanation for the LLM)

- An **inputSchema** (JSON Schema defining the parameters)

- An optional **outputSchema** (JSON Schema for the return value)

Tools represent _actions with side effects_ : creating files, sending messages, executing code, querying databases. The LLM decides when and how to call tools; the server executes them.



## **21.3.2 Resources**

**Resources** are data that the server can provide to the client. Unlike tools (which are invoked by the LLM), resources are typically _read by the host application_ to populate the LLM’s context window. Resources have URIs (e.g., `file:///home/user/notes.txt` , `db://customers/42` ) and can be static or dynamic.

Resources support **subscriptions** : the client can subscribe to a resource URI and receive notifications when the underlying data changes. This enables reactive agents that respond to real-world events.

## **21.3.3 Prompts**

**Prompts** are reusable prompt templates that the server offers. They allow server authors to encode domain expertise into structured prompts that the host can present to users or inject into conversations. For example, a GitHub MCP server might offer a “code review” prompt template that takes a PR number as input and generates a structured review request.

## **21.3.4 Sampling**

**Sampling** is the most unusual primitive—it runs in the _reverse direction_ . Instead of the client asking the server to do something, the _server asks the client to perform LLM inference_ . This reverse flow allows tool servers to incorporate model-driven reasoning steps (e.g., summarizing retrieved data before returning it) without needing their own LLM deployment. The host retains full control over whether to honor sampling requests, maintaining the security boundary.

> 🖼 [Figure: image omitted from PDF extraction]

**----- Start of picture text -----**<br>
MCP Primitives Comparison<br>Primitive Direction Use Case Example<br>Tools Client → Server LLM-invoked actions create_file , send_email ,<br>with side effects run_query<br>Resources Client ← Server Context data for the File contents, DB records, API re-<br>LLM’s window sponses<br>Prompts Client ← Server Reusable prompt “Summarize PR #id”, “Debug this<br>templates error”<br>Sampling Server → Client Server requests LLM Agentic sub-tasks, recursive reason-<br>inference ing<br>**----- End of picture text -----**<br>
