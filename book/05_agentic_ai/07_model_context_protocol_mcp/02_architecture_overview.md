---
title: "Architecture Overview"
chapter: "Model Context Protocol (MCP)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "386–388"
file_path: "book/05_agentic_ai/07_model_context_protocol_mcp/02_architecture_overview.md"
tags: []
---
## **21.2 Architecture Overview**

MCP follows a **client-server architecture** with three distinct roles, connected by a well-defined protocol layer.

## **21.2.1 The Three-Role Model**

## **MCP Host**

The LLM application that the end user interacts with directly. Examples include Claude Desktop, a VS Code extension, a custom chatbot, or an autonomous agent. The host is responsible for managing the overall user experience, deciding which MCP servers to connect to, and enforcing security policies. The host contains one or more MCP clients.

## **MCP Client**

A protocol-level component embedded within the host application. Each client maintains a _stateful, one-to-one connection_ with a single MCP server. The client handles protocol negotiation, message serialization, and the lifecycle of the connection. A single host may run multiple clients simultaneously, each connected to a different server.

## **MCP Server**

A lightweight process or service that exposes capabilities (tools, resources, prompts) to clients. Servers are typically thin wrappers around existing APIs, databases, or system interfaces. They are designed to be simple to implement—the complexity of the protocol is handled by the client/host layer.



## **Concrete Example: A Coding Assistant**

A developer uses a VS Code extension powered by Claude (the **Host** ). The extension runs three **Clients** , each connected to a different **Server** :

- A _filesystem server_ that can read and write local files

- A _GitHub server_ that can query issues, PRs, and commit history

- A _PostgreSQL server_ that can run read-only SQL queries against the dev database

When the developer asks “Fix the bug in `auth.py` that’s causing the login failures shown in issue #42”, the LLM can simultaneously read the file, fetch the GitHub issue, and query relevant database logs—all through standardized MCP calls.

## **21.2.2 Transport Layers**

MCP is transport-agnostic at the protocol level, but defines two standard transport mechanisms: **stdio (Standard I/O)**

The client spawns the server as a child process and communicates via standard input/output streams. This is the simplest and most common transport for local tools. It provides strong isolation (the server runs in a separate process) and requires no network configuration. Ideal for filesystem access, local code execution, and developer tools.

## **Streamable HTTP**

The server runs as an HTTP service. The client sends JSON-RPC requests via HTTP POST; the server may respond with a single JSON response or upgrade to a Server-Sent Events (SSE) stream for incremental results. This transport supports remote servers, enables server-side push notifications, and works through standard web infrastructure (proxies, load balancers, firewalls). Suitable for cloud-hosted tools and enterprise deployments. (This replaced the earlier HTTP+SSE-only transport in the 2025-03-26 protocol revision.)

## **21.2.3 Protocol Lifecycle**

Every MCP connection follows a four-phase lifecycle:

1. **Initialization** : The client sends an `initialize` request containing its protocol version and supported capabilities. The server responds with its own version and capabilities. This establishes the feature set available for the session.

2. **Capability Negotiation** : Both sides declare what they support (e.g., whether the server offers tools, resources, or prompts; whether the client supports sampling). Capabilities not declared by both sides are not used.

3. **Operation** : The main phase. The client sends requests (tool calls, resource reads, prompt fetches) and the server responds. The server may also send notifications (e.g., resource change events) without being asked.

4. **Shutdown** : Either side can initiate a graceful shutdown. The client sends a `shutdown` notification; the server cleans up resources and terminates.

## **21.2.4 Stateful Sessions vs. Stateless Requests**

A key design decision in MCP is that connections are **stateful sessions** , not stateless HTTP requests. This matters for several reasons:

- **Efficiency** : Capability negotiation happens once at connection time, not on every request.



- **Context** : Servers can maintain session state (e.g., an open database transaction, a checked-out file lock).

- **Subscriptions** : Servers can push notifications to clients when resources change.

- **Long-running operations** : Progress reporting is natural in a stateful session.

The tradeoff is that stateful sessions require connection management (reconnection logic, session recovery) that stateless APIs avoid.

## **21.2.5 Full Architecture Diagram**

Figure 21.2 illustrates the full MCP stack, from the user interface down to external services.

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 21.2:** Full MCP architecture stack. The Host manages one or more Clients, each maintaining a stateful session with an MCP Server over a transport layer (stdio or Streamable HTTP). All client–server communication uses JSON-RPC 2.0. Servers wrap external services and expose them as standardized Tools, Resources, and Prompts.
