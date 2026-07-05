---
title: "MCP Quick Reference"
chapter: "Quick Reference"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "577–578"
file_path: "book/06_assessment_and_reference/02_quick_reference/17_mcp_quick_reference.md"
tags: []
---
## **28.17 MCP Quick Reference**

|**Primitive**|**Direction**|**Side Efects?**|**Purpose**||
|---|---|---|---|---|
|Tools|Client _→_Server|Yes|Execute actions (create,|modify,|
||||delete)||
|Resources|Client _→_Server|No (read-only)|Read data (fles, DB records, con-||
||||fgs)||
|Prompts|Client _→_Server|No|Reusable templates for|common|
||||tasks||
|Sampling|Server _→_Client|No|Server requests LLM generation||
||||from client||



**Transport** : `stdio` (local subprocess) or `HTTP+SSE` (remote, streamable).

**Discovery** : Client calls `tools/list` , `resources/list` , `prompts/list` at connection init.

**Tool annotations** : `readOnlyHint` , `destructiveHint` , `idempotentHint` , `openWorldHint` .
