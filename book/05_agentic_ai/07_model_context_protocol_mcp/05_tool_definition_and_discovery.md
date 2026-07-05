---
title: "Tool Definition and Discovery"
chapter: "Model Context Protocol (MCP)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "392–394"
file_path: "book/05_agentic_ai/07_model_context_protocol_mcp/05_tool_definition_and_discovery.md"
tags: []
---
## **21.5 Tool Definition and Discovery**

Tools are the heart of MCP. Getting tool definitions right is critical because the LLM uses the name and description to decide _which tool to call and when_ .

## **21.5.1 Tool Schema Format**

A complete tool definition:

```
{
"name":" search_codebase ",
"description":"Searchforapatternacrossallfilesintherepository.
Returnsmatchingfilepathsandlinenumbers.Usethiswhenyouneed
tofindwhereafunctionisdefined ,whereavariableisused ,or
whereaspecificstringappears.Supportsregexpatterns.",
```



```
"inputSchema":{
"type":"object",
"properties":{
"pattern":{
"type":"string",
"description":"Regexpatterntosearchfor"
},
"path":{
"type":"string",
"description":"Directorytosearchin(default:reporoot)",
"default":"."
},
" case_sensitive":{
"type":"boolean",
"description":"Whetherthesearchiscase -sensitive",
"default":false
}
},
"required":["pattern"]
}
}
```

## **21.5.2 Dynamic Tool Registration**

Servers can add, remove, or modify tools during a session by sending a `notifications/tools/list_changed` notification. The client then re-fetches the tool list with a `tools/list` request. This enables:

- **Context-sensitive tools** : A code editor server might expose different tools depending on the currently open file type.

- **Permission-gated tools** : Tools that become available only after the user grants specific permissions.

- **Dynamic plugin systems** : Tools loaded from external registries at runtime.

## **21.5.3 Tool Annotations**

MCP introduced **tool annotations** —metadata hints that help hosts make better decisions about tool execution (added in the 2025-03-26 protocol revision):

```
{
"name":"delete_file",
"description":"Permanentlydeleteafilefromthefilesystem.",
"inputSchema":{...},
"annotations":{
"readOnlyHint":false ,//Thistoolmodifiesstate
" destructiveHint ":true ,//Changesareirreversible
" idempotentHint":false ,//Callingtwicehasdifferenteffects
" openWorldHint":false//Doesnotinteractwithexternalservices
}
}
```

## `readOnlyHint`

If `true` , the tool only reads data and has no side effects. Hosts may auto-approve read-only tools without user confirmation.

## `destructiveHint`

If `true` , the tool performs irreversible actions. Hosts should require explicit user confirmation.

## `idempotentHint`

If `true` , calling the tool multiple times with the same arguments has the same effect as calling it once. Safe to retry on failure.



## `openWorldHint`

If `true` , the tool interacts with external services beyond the server’s direct control (e.g., sending an email, posting to social media).

## **Tool Descriptions Are Critical**

The LLM selects tools based almost entirely on the `name` and `description` fields. Vague or ambiguous descriptions lead to incorrect tool selection, missed opportunities to use the right tool, and hallucinated tool calls. Best practices:

- **Be specific about what the tool does and does not do.** “Search files by content” is better than “Search files”.

- **Describe when to use it.** “Use this when you need to find where a symbol is defined” guides the LLM’s decision.

- **Describe the output format.** “Returns a JSON array of file, line, match objects” helps the LLM parse results.

- **Mention limitations.** “Only searches `.py` files; use `search_all` for other types” prevents misuse.

- **Avoid jargon** the LLM might not associate with the tool’s actual behavior.
