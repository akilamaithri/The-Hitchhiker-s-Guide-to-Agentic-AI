---
title: "Streaming and Real-Time Patterns"
chapter: "Agentic UI Frameworks"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "505–508"
file_path: "book/05_agentic_ai/12_agentic_ui_frameworks/06_streaming_and_real_time_patterns.md"
tags: []
---
## **26.6 Streaming and Real-Time Patterns**

Streaming is foundational to agentic UIs: it transforms the experience from “wait for a result” to “watch the agent work.” This section covers the key streaming patterns and their implementation considerations.

## **26.6.1 Token Streaming**

Token streaming delivers LLM output incrementally as tokens are generated, rather than waiting for the complete response. Two transport mechanisms are commonly used:

- **Server-Sent Events (SSE)** 12: A unidirectional HTTP stream from server to client. Each event carries a chunk of tokens. SSE is simple, works over standard HTTP/1.1, and is automatically reconnected by browsers. It is the dominant mechanism for LLM streaming APIs (OpenAI, Anthropic, Google all use SSE).

- **WebSockets** : Bidirectional persistent connections. More complex to implement but necessary for interactive streaming scenarios where the client needs to send data mid-stream (e.g., interrupting the agent, providing mid-generation feedback).

```
fromfastapiimportFastAPI
fromfastapi.responsesimportStreamingResponse
fromopenaiimportAsyncOpenAI
importjson
app=FastAPI ()
client=AsyncOpenAI ()
asyncdeftoken_stream(prompt:str):
"""GeneratorthatyieldsSSE -formattedtokenchunks."""
stream=awaitclient.chat.completions.create(
model="gpt -4o",
messages =[{"role":"user","content":prompt }],
stream=True ,
)
asyncforchunkinstream:
delta=chunk.choices [0]. delta
ifdelta.content:
#SSEformat:"data:<json >\n\n"
yieldf"data:{json.dumps ({’ token ’:delta.content })}\n\n"
elifchunk.choices [0]. finish_reason :
yieldf"data:{json.dumps ({’done ’:True })}\n\n"
```



```
@app.get("/stream")
asyncdefstream_endpoint (prompt:str):
returnStreamingResponse (
token_stream(prompt),
media_type="text/event -stream",
headers ={"Cache -Control":"no -cache","X-Accel -Buffering":"no"},
)
```

**Listing 26.3:** SSE token streaming with FastAPI

## **26.6.2 Tool Call Streaming**

Modern LLM APIs support streaming tool calls: the tool name and arguments are streamed incrementally, enabling the UI to show “Agent is calling `search_web` with query: ‘climate change 2024’. . . ” before the tool has even been invoked. This requires parsing partial JSON, which can be done with streaming JSON parsers.

Patterns for tool call streaming:

- **Progressive argument display** : Show tool arguments as they stream in, even before the call is complete.

- **Parallel tool call indicators** : When the model calls multiple tools simultaneously, show all of them as pending, then update each as results arrive.

- **Tool result streaming** : Some tools (e.g., code execution, web scraping) can themselves stream results; pipe these through to the UI progressively.

## **26.6.3 Multi-Agent Streaming**

In multi-agent systems, multiple agents may be generating output simultaneously. The UI must handle parallel streams:

- **Agent-labeled streams** : Each stream is tagged with the agent’s identity; the UI renders them in separate lanes or panels.

- **Stream merging** : For supervisor-subagent patterns, the supervisor’s stream may interleave with subagent streams; the UI must maintain coherent ordering.

- **Backpressure** : If the UI cannot render as fast as streams arrive (e.g., multiple agents generating simultaneously), a backpressure mechanism must prevent buffer overflow. Strategies include: dropping intermediate tokens (showing only the latest), batching updates, or pausing slower streams.

## **26.6.4 Optimistic UI Updates**

Optimistic UI updates improve perceived responsiveness by immediately reflecting user actions in the UI before server confirmation:

- When a user sends a message, it appears immediately in the chat history (optimistically) while the request is in flight.

- When an approval gate is accepted, the UI immediately shows the action as “approved” and begins showing the agent’s next steps, even before the server has processed the approval.

- If the server returns an error, the optimistic update is rolled back and an error state is shown.



## **26.6.5 Backpressure Handling**

In high-throughput agentic scenarios, the rate of incoming data can exceed the UI’s rendering capacity. Strategies for managing backpressure:

- **Token batching** : Buffer tokens for 50–100ms and render in batches rather than one-by-one, reducing DOM update frequency.

- **Virtual scrolling** : For long outputs, render only the visible portion of the content, discarding off-screen DOM nodes.

- **Throttled updates** : For metrics and status displays, update at a fixed rate (e.g., 10 Hz) regardless of the incoming data rate.

- **Progressive detail** : Show a summary view during high-throughput periods; full detail available on demand.
