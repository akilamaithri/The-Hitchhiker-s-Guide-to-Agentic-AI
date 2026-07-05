---
title: "Agent Framework Comparison"
chapter: "Quick Reference"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "578–579"
file_path: "book/06_assessment_and_reference/02_quick_reference/19_agent_framework_comparison.md"
tags: []
---
## **28.19 Agent Framework Comparison**

|**Framework**|**Orchestration**|**Multi-Agent**|**Best For**|||
|---|---|---|---|---|---|
|LangGraph|Explicit state graph|Conditional routing|Production: persistence, HITL, fne|||
||||control|||
|OpenAI Agents SDK|Declarative handofs|Handof-based|Simplicity: guardrails, tracing, fast|||
||||start|||
|AutoGen (AG2)|Conversation-driven|GroupChat|Prototyping:|code execution, re-||
||||search|||
|CrewAI|Role-based teams|Sequential/parallel|Low-code:|quick demos,|simple|
||||pipelines|||
|Google ADK|Session + events|A2A native|Enterprise:|artifact mgmt,|multi-|
||||modal|||
