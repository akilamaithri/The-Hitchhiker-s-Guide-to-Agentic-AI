---
title: "The MCP Ecosystem"
chapter: "Model Context Protocol (MCP)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "401–402"
file_path: "book/05_agentic_ai/07_model_context_protocol_mcp/08_the_mcp_ecosystem.md"
tags: []
---
## **21.8 The MCP Ecosystem**

Since its release, MCP has attracted a rapidly growing ecosystem of servers, clients, and tooling.2

## **21.8.1 Popular MCP Servers**



> 🖼 [Figure: image omitted from PDF extraction]

**----- Start of picture text -----**<br>
Notable MCP Servers (Official and Community)<br>Server Category Key Capabilities<br>server-filesystem Local I/O Read/write files, directory listing, search<br>server-github Version Control Issues, PRs, commits, code search, file access<br>server-postgres Database Read-only SQL queries, schema inspection<br>server-sqlite Database Full SQLite access, schema management<br>server-brave-search Web Web search, news search via Brave API<br>server-slack Communication Post messages, read channels, search<br>server-google-maps Geospatial Geocoding, directions, place search<br>server-puppeteer Browser Web scraping, screenshot, form interaction<br>server-memory Knowledge Persistent knowledge graph across sessions<br>server-sequential-thinking Reasoning Structured multi-step reasoning scaffolding<br>**----- End of picture text -----**<br>


## **21.8.2 MCP in Production Applications**

MCP has been adopted by several major AI development tools:

## **Claude Desktop**

Anthropic’s desktop application3 was the first major MCP host. Users configure servers in a JSON config file; Claude can then use tools from all connected servers in any conversation.

## **Cursor**

The AI-powered code editor4 supports MCP servers, allowing developers to connect their development tools (databases, issue trackers, documentation systems) directly to the coding assistant.

## **VS Code (GitHub Copilot)**

Microsoft added MCP support5 to GitHub Copilot in VS Code, enabling the coding assistant to access project-specific tools and data sources.

## **Custom Agents**

The open-source community has built MCP support into frameworks like LangChain6, LlamaIndex7, and AutoGen8, enabling any agent built on these frameworks to use MCP servers.

## **21.8.3 Server Registries and Discovery**

The MCP ecosystem is developing infrastructure for server discovery:

- **MCP Registry** 9: An official curated list of verified MCP servers maintained by Anthropic.

- **npm** : Many JavaScript/TypeScript MCP servers are published as npm packages under the `@modelcontextprotocol` scope.

- **PyPI** : Python servers are published as pip packages (e.g., `pip install mcp-server-sqlite` ).

- **GitHub** : The `modelcontextprotocol/servers` 10 repository maintains a reference collection of official servers.

- **Python SDK documentation** 11: Full API reference and examples for building servers and clients.
