---
title: "Summary"
chapter: "Model Context Protocol (MCP)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "406–407"
file_path: "book/05_agentic_ai/07_model_context_protocol_mcp/11_summary.md"
tags: []
---
## **21.11 Summary**

The Model Context Protocol represents a significant step toward standardizing how AI agents interact with the world. By reducing the _N × M_ integration problem to _N_ + _M_ , MCP lowers the barrier to building capable, tool-augmented AI systems. Its key design decisions—JSON-RPC 2.0 as the wire format, stateful sessions, four core primitives (tools, resources, prompts, sampling), and a clear security model—reflect hard-won lessons from the LSP and USB ecosystems.

For practitioners building RL-trained agents, MCP offers a particularly compelling value proposition: a standardized, extensible interface for defining action spaces, collecting training trajectories, and deploying trained agents across diverse environments. As the ecosystem matures and benchmark suites emerge, MCP may become the de facto substrate for tool-using agent research—the gymnasium of the LLM era.



> 🖼 [Figure: image omitted from PDF extraction]

**----- Start of picture text -----**<br>
MCP at a Glance<br>Property Value<br>Wire protocol JSON-RPC 2.0<br>Transports stdio, Streamable HTTP<br>Core primitives Tools, Resources, Prompts, Sampling<br>Session model Stateful (persistent connection)<br>Tool schema format JSON Schema (Draft 7)<br>Security model Host-enforced consent + trust hierarchy<br>Primary use case Standardized LLM ↔ tool integration<br>RL relevance Standardized action spaces + trajectory recording<br>Official SDKs Python, TypeScript (Node.js)<br>License Open standard (MIT)<br>**----- End of picture text -----**<br>



## **Chapter 22**

## **Agent Skills**

As agents evolve from monolithic prompt-and-tool systems into modular architectures, a key design question emerges: _how should an agent’s capabilities be organized, discovered, and composed?_ The answer increasingly converges on the concept of **skills** — discrete, reusable units of behaviour that can be loaded, combined, and swapped without retraining.

The idea was popularized by Voyager [228], which demonstrated that an LLM agent in Minecraft could accumulate a growing library of executable code skills, each verified and stored for later reuse. The same principle applies to production agents: skills encapsulate domain expertise in a composable, versionable format that scales beyond what any single prompt can hold. Skills frequently wrap MCP servers (Chapter 21) for tool access, connecting the skill abstraction to the standardized tool layer.
