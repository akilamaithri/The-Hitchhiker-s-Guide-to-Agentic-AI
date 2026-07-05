---
title: "Frameworks and Libraries"
chapter: "Agentic UI Frameworks"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "500–504"
file_path: "book/05_agentic_ai/12_agentic_ui_frameworks/04_frameworks_and_libraries.md"
tags: []
---
## **26.4 Frameworks and Libraries**

A growing ecosystem of frameworks accelerates the development of agentic UIs. We survey the most widely adopted, organized by primary language and use case.



## **26.4.1 Vercel AI SDK**

The Vercel AI SDK [399] is a TypeScript/JavaScript library for building streaming AI interfaces in React, Next.js, Svelte, and Vue. It is the most widely used framework for production web-based agent UIs.

## **Core abstractions:**

- `useChat` : A React hook managing a chat conversation with streaming support, message history, and loading states.

- `useCompletion` : A hook for single-turn text completion with streaming.

- `useObject` : Streams structured JSON objects, enabling progressive rendering of complex outputs.

- `streamText` / `streamObject` : Server-side functions that stream LLM responses over HTTP.

**Generative UI (AI SDK RSC):** The most distinctive feature of the Vercel AI SDK is its support for _generative UI_ via React Server Components (RSC). Rather than returning text, the LLM can invoke tools whose results are rendered as arbitrary React components—a weather widget, a stock chart, a booking form—streamed directly into the UI. This is discussed further in Section 26.5.

## **26.4.2 Chainlit**

Chainlit [400] is a Python framework for building production-ready agent UIs with minimal boilerplate. It is particularly popular in the LangChain and LlamaIndex ecosystems.

## **Key features:**

- **Step visualization** : Chainlit natively renders LangChain and LlamaIndex execution steps as a collapsible tree, showing each chain call, retrieval, and tool invocation.

- **Multi-modal support** : File uploads, image display, audio playback, and PDF rendering out of the box.

- **Authentication and sessions** : Built-in user authentication, persistent conversation history, and multi-user support.

- **Custom elements** : React components can be registered and rendered from Python, enabling rich custom visualizations.

- **Feedback collection** : Built-in thumbs up/down feedback with optional comments, stored to a database.

```
importchainlitascl
fromlangchain_openaiimportChatOpenAI
fromlangchain_core .toolsimporttool
fromlanggraph.prebuiltimportcreate_react_agent
@tool
defsearch(query:str)->str:
"""Searchforinformation."""
returnf"Resultsfor:{query}"
agent=create_react_agent (
ChatOpenAI(model="gpt -4o"),tools =[ search]
)
@cl.on_message
asyncdefon_message(message:cl.Message):
#ChainlitautomaticallyrenderseachstepasacollapsibleUIelement
```



```
#whenusingthecallbackhandler
asyncwithcl.Step(name="Agent",type="run")asstep:
step.input=message.content
result=awaitagent.ainvoke(
{"messages":[{"role":"user","content":message.content }]},
config ={"callbacks":[cl. LangchainCallbackHandler ()]}
)
output=result["messages"][ -1]. content
step.output=output
awaitcl.Message(content=output).send ()
```

**Listing 26.1:** Minimal Chainlit agent with step visualization

## **26.4.3 Gradio**

Gradio [401] is a Python library for rapidly building ML demos and agent interfaces. Its `gr.ChatInterface` and `gr.Blocks` API enable quick prototyping of conversational agents with minimal code. **Strengths for agentic UIs:**

- **Zero-configuration deployment** : One-line sharing via Hugging Face Spaces.

- **Custom components** : The Gradio Custom Components system allows building React components that integrate seamlessly with Python backends.

- **Multi-modal inputs** : File upload, image, audio, video, and webcam inputs with minimal configuration.

- **Streaming** : Native support for generator-based streaming responses.

**Limitations:** Gradio’s layout system is less flexible than full React frameworks, and its state management is session-scoped, making complex multi-agent coordination challenging.

## **26.4.4 Streamlit**

Streamlit [402] is a Python framework for data applications that has been widely adopted for agent dashboards and monitoring UIs. Its reactive execution model—the entire script reruns on each interaction—is simple but can be limiting for complex agentic workflows.

**Agentic use cases:**

- **Agent dashboards** : Real-time metrics, task queues, and status displays using `st.metric` , `st.dataframe` , and `st.status` .

- **Session state** : `st.session_state` persists agent state across reruns, enabling multi-turn conversations.

- **Streaming** : `st.write_stream` renders generator outputs progressively.

- **Fragments** : `@st.fragment` decorator enables partial reruns, improving performance for liveupdating dashboards.

## **26.4.5 OpenAI Assistants Playground**

The OpenAI Assistants Playground serves as a reference implementation for agentic UI design. It demonstrates:

- Thread-based conversation management with persistent history.

- File attachment and retrieval visualization.



- Code interpreter execution with output display (stdout, images, files).

- Function call display with input/output inspection.

- Run step visualization showing the sequence of model calls and tool invocations.

While not a framework for building custom UIs, the Playground’s design patterns are widely emulated.

## **26.4.6 LangGraph Studio**

LangGraph Studio [403] is a desktop application providing a visual IDE for LangGraph agents. It is the most sophisticated tool-use and workflow visualization environment currently available. **Features:**

- **Graph visualization** : Interactive rendering of the agent’s state machine, with nodes representing agent steps and edges representing transitions.

- **State inspection** : At any point in execution, the full agent state (all variables, memory, tool results) can be inspected as structured JSON.

- **Time-travel debugging** : Replay any prior execution step, modify the state, and re-run from that point.

- **Human-in-the-loop integration** : Breakpoints can be set on any node; execution pauses and waits for human input before proceeding.

- **Multi-agent support** : Visualizes supervisor-subagent hierarchies and inter-agent message passing.

## **26.4.7 Framework Comparison**

Table 26.1 summarizes the key characteristics of the frameworks discussed above.

||**Table 26.1:**|Agentic UI|framework|comparison.|||
|---|---|---|---|---|---|---|
|**Framework**|**Language**|**Stream**|**Tool Viz**|**Multi-Ag.**|**Gen UI**|**Prod**|
|Vercel AI SDK|TypeScript|✓|Partial|Partial|✓|✓|
|Chainlit|Python|✓|✓|Partial|Partial|✓|
|Gradio|Python|✓|_◦_|_×_|_◦_|✓|
|Streamlit|Python|✓|_◦_|_×_|_×_|✓|
|OAI Playground|N/A (hosted)|✓|✓|_×_|_×_|_×_|
|LangGraph Studio|Python/TS|✓|✓|✓|_×_|Partial|
