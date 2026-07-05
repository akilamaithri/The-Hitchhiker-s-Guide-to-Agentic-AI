---
title: "Open-Source Agent Tooling"
chapter: "Agent Development Frameworks"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "474–477"
file_path: "book/05_agentic_ai/11_agent_development_frameworks/04_open_source_agent_tooling.md"
tags: []
---
## **25.4 Open-Source Agent Tooling**

Beyond the major commercial frameworks, a rich ecosystem of open-source tools has emerged around specific aspects of agent development. These tools often provide more flexibility and transparency than full-stack frameworks.

## **The Open Agent Philosophy**

Open-source agent tooling prioritizes composability over convenience. Rather than prescribing a complete architecture, these tools provide well-defined building blocks that developers can assemble according to their specific requirements.

## **25.4.1 Modular Agent Architectures**

The modular approach decomposes an agent system into independently replaceable components:

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 25.3:** Modular agent architecture. The orchestrator delegates to core services; each service owns its storage. Dashed lines show optional cross-service communication.

## **25.4.2 Key Open-Source Building Blocks**

## **Prompt Management.**

- **Promptflow**[1] (Microsoft): Visual prompt engineering and evaluation

- **Guidance**[2] (Microsoft): Constrained generation with interleaved code and prompts

> 1 `https://github.com/microsoft/promptflow`

> 2 `https://github.com/guidance-ai/guidance`



- **LMQL** [397]: SQL-like query language for LLM prompting with constraints

- **Outlines** [115]: Structured generation with regex and JSON schema constraints

## **Tool Registries.**

- **Composio**[3] : 250+ pre-built tool integrations with OAuth management

- **Toolhouse**[4] : Hosted tool execution with sandboxing

- **E2B**[5] : Code execution sandboxes for agent code running

## **Memory Stores.**

- **Mem0**[6] : Adaptive memory layer with automatic summarization

- **Zep**[7] : Long-term memory with temporal awareness

- **Letta** [316] (formerly MemGPT): Agents with self-managed memory hierarchies

## **Evaluation Harnesses.**

- **RAGAS**[8] : RAG-specific evaluation metrics

- **DeepEval**[9] : Unit testing framework for LLM outputs

- **Promptfoo**[10] : CLI-based prompt evaluation and red-teaming

- **AgentBench**[11] : Standardized benchmarks for agent capabilities

**Self-Hosted Agent Runtimes. OpenClaw**[12] is a self-hosted gateway that connects LLMs to realworld tools through a modular _skill_ system. Unlike the development frameworks above, OpenClaw emphasizes the _deployment_ layer: multi-channel integration (Slack, Discord, WhatsApp, Teams), event-driven always-on execution, sandboxed tool running, and approval gates for high-impact actions. Its architecture separates _tools_ (low-level actions such as shell commands or API calls) from _skills_ (higher-level capabilities that orchestrate tools with planning logic), making it straightforward to extend an agent’s surface area without rewriting core code.

## **25.4.3 Interoperability Standards**

The agent ecosystem is converging on several interoperability standards:

- **Model Context Protocol (MCP)** [335]: Anthropic’s open standard for tool and resource exposure, enabling any MCP-compatible tool to work with any MCP-compatible agent (see Chapter 21)

- **Agent-to-Agent Protocol (A2A)** [372]: Google’s open standard for inter-agent communication and task delegation (see Chapter 23)

- **OpenAPI for Tools** : Using OpenAPI specifications to define tool interfaces, enabling automatic tool discovery and integration (see below)

> 3 `https://composio.dev`

> 4 `https://toolhouse.ai`

> 5 `https://e2b.dev`

> 6 `https://mem0.ai`

> 7 `https://www.getzep.com`

> 8 `https://github.com/explodinggradients/ragas`

> 9 `https://github.com/confident-ai/deepeval`

> 10 `https://github.com/promptfoo/promptfoo`

> 11 `https://github.com/THUDM/AgentBench`

> 12 `https://github.com/open-claw/open-claw`



**OpenAPI as a Tool Interface Layer.** The OpenAPI Specification13 (formerly Swagger) provides a machine-readable description of REST APIs—endpoints, parameters, request/response schemas, and authentication requirements. Agent frameworks increasingly use OpenAPI specs as a _zero-code tool definition_ layer: rather than manually writing tool wrappers for each API, the agent parses the spec and auto-generates callable tools at runtime.

The conversion pipeline works as follows:

1. **Parse** : Read the OpenAPI spec (JSON/YAML), resolve `$ref` references.

2. **Discover** : Extract each operation ( `GET /pets/{id}` , `POST /orders` , etc.).

3. **Generate** : Convert each operation into a function-calling schema—tool name from `operationId` , description from `summary` , and parameters from the spec’s `parameters` and `requestBody` fields.

4. **Execute** : When the LLM emits a tool call, construct the HTTP request (URL, headers, query params, body) from the LLM-provided arguments and send it.

5. **Return** : Feed the API response back into the agent’s context.

```
fromopenapi_toolsetimportOpenAPIToolset#e.g.,google.adk ,LangChain ,etc.
#LoadanyOpenAPI3.xspec--couldbealocalfileorfetchedURL
spec="""
openapi:"3.0.3"
info:
title:WeatherAPI
version:"1.0"
paths:
/forecast:
get:
operationId:get_forecast
summary:Getweatherforecastforalocation
parameters:
-name:city
in:query
required:true
schema:{type:string}
-name:days
in:query
schema:{type:integer ,default:3}
responses:
’200’:
description:Forecastdata
"""
#Oneline:spec->ready -to -usetools
toolset=OpenAPIToolset (spec_str=spec ,spec_str_type ="yaml")
tools=toolset.get_tools ()#[RestApiTool (" get_forecast",...)]
#Attachtoanyagentframework
agent=Agent(model="gpt -4o",tools=tools)
#TheLLMsees:functionget_forecast(city:str ,days:int=3)->dict
#andcaninvokeitautonomouslyduringplanning
```

**Listing 25.12:** Auto-generating agent tools from an OpenAPI specification

This pattern is supported by Google ADK14, Semantic Kernel (as “OpenAPI plugins”), LangChain’s `OpenAPIToolkit` , and standalone libraries such as `openapi-llm` 15. The key advantage is that any organization with existing API documentation can make those APIs agent-accessible with no additional code—the spec _is_ the tool definition.
