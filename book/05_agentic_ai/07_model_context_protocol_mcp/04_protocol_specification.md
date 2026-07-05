---
title: "Protocol Specification"
chapter: "Model Context Protocol (MCP)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "388–392"
file_path: "book/05_agentic_ai/07_model_context_protocol_mcp/04_protocol_specification.md"
tags: []
---
## **21.4 Protocol Specification**

MCP is built on **JSON-RPC 2.0** [371], a lightweight remote procedure call protocol that uses JSON for message encoding. This choice provides a well-understood, language-agnostic foundation with broad library support.

## **21.4.1 JSON-RPC 2.0 Message Format**

There are three message types in JSON-RPC 2.0: **Request** (client _→_ server, expects a response):

```
{
"jsonrpc":"2.0",
"id":42,
"method":"tools/call",
"params":{
"name":"read_file",
"arguments":{"path":"/home/user/notes.txt"}
}
}
```



**Response** (server _→_ client, in reply to a request):

```
{
"jsonrpc":"2.0",
"id":42,
"result":{
"content":[
{"type":"text","text":"Meetingnotes:..."}
],
"isError":false
}
}
```

**Notification** (either direction, no response expected):

```
{
"jsonrpc":"2.0",
"method":"notifications/resources/updated",
"params":{"uri":"file :/// home/user/notes.txt"}
}
```

## **21.4.2 Capability Negotiation Handshake**

The initialization handshake establishes what both sides can do:

```
//Clientsends:
{
"jsonrpc":"2.0","id":1,
"method":"initialize",
"params":{
" protocolVersion ":"2024 -11 -05",
"capabilities":{
"sampling":{},//clientsupportssamplingrequests
"roots":{"listChanged":true}
},
"clientInfo":{"name":"MyAgent","version":"1.0.0"}
}
}
//Serverresponds:
{
"jsonrpc":"2.0","id":1,
"result":{
" protocolVersion ":"2024 -11 -05",
"capabilities":{
"tools":{"listChanged":true},//serverhastools
"resources":{"subscribe":true},//serversupportssubscriptions
"prompts":{}
},
"serverInfo":{"name":"filesystem","version":"0.6.2"}
}
}
```

## **21.4.3 Error Handling**

JSON-RPC errors follow a standard format with numeric error codes. MCP defines additional codes beyond the JSON-RPC standard:

```
{
"jsonrpc":"2.0","id":42,
"error":{
"code":-32602,//Invalidparams(JSON -RPCstandard)
"message":"Invalidfilepath:pathmustbeabsolute",
```



```
"data":{"path":"relative/path.txt"}
```

```
}
```

```
}
```

|**MCP Error Codes**|**MCP Error Codes**||
|---|---|---|
|**Code**|**Name**|**Meaning**|
|_−_32700|Parse Error|Invalid JSON received|
|_−_32600|Invalid Request|Not a valid JSON-RPC object|
|_−_32601|Method Not Found|Method does not exist|
|_−_32602|Invalid Params|Invalid method parameters|
|_−_32603|Internal Error|Internal server error|



Cancellation is handled via `notifications/cancelled` (a notification, not an error response). Servers may define additional application-level error codes in the _−_ 32000 to _−_ 32099 range per JSON-RPC convention.

## **21.4.4 Progress Reporting**

For long-running operations, MCP supports progress notifications. The client includes a `progressToken` in the request; the server sends periodic `notifications/progress` messages:

```
//Requestwithprogresstoken
{
"jsonrpc":"2.0","id":10,
"method":"tools/call",
"params":{
"name":" index_codebase",
"arguments":{"path":"/repo"},
"_meta":{"progressToken":"index -op -1"}
}
}
//Serversendsprogressnotifications(noid=notification )
{
"jsonrpc":"2.0",
"method":"notifications/progress",
"params":{
" progressToken":"index -op -1",
"progress":45,
"total":100,
"message":"Indexed450/1000files ..."
}
}
```
