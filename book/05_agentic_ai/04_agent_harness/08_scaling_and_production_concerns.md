---
title: "Scaling and Production Concerns"
chapter: "Agent Harness – Context Management and Orchestration"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "352–353"
file_path: "book/05_agentic_ai/04_agent_harness/08_scaling_and_production_concerns.md"
tags: []
---
## **18.8 Scaling and Production Concerns**

## **18.8.1 Latency Optimization**

- **Parallel tool calls:** Execute independent tool calls concurrently using `asyncio` or thread pools. Can reduce multi-tool latency by _N ×_ for _N_ parallel calls.

- **Streaming:** Use streaming APIs to begin processing the model’s response before it is complete. Reduces time-to-first-token for the user.

- **Prompt caching:** Many providers (Anthropic, OpenAI) offer prompt caching for repeated prefixes (e.g., system prompt + tool definitions). Can reduce latency and cost by 50–90% for the cached portion.

- **Speculative execution:** Begin executing the most likely next tool call before the model has finished generating, and cancel if the prediction was wrong.

## **18.8.2 Cost Management**

- **Token budgets:** Enforce per-task and per-user token budgets. Alert when approaching limits.

- **Model routing:** Use a cheap, fast model (e.g., GPT-4o-mini, Claude Haiku) for simple steps (tool selection, formatting) and an expensive model (GPT-4o, Claude Opus) only for complex reasoning [339].

- **Caching:** Cache deterministic tool outputs (e.g., database lookups, static web pages) to avoid redundant API calls.

The total cost of an agent task with _T_ LLM steps and _K_ tool calls is:

> 🖼 [Figure: image omitted from PDF extraction]

where _p_ in _, p_ out are per-token prices, _n_ in _,i, n_ out _,i_ are input/output token counts for step _i_ , and _cj_ is the cost of tool call _j_ .

## **18.8.3 Rate Limiting and Queuing**

When running many agents concurrently:

- **Token bucket rate limiter:** Enforce per-minute token limits across all agents sharing an API key.

- **Priority queues:** High-priority tasks (interactive user requests) preempt low-priority tasks (batch processing).

- **Backpressure:** When the queue is full, reject new tasks with a `503 Service Unavailable` rather than silently queuing indefinitely.



## **18.8.4 Evaluation in Production**

- **A/B testing:** Route a fraction of traffic to a new agent version and compare success rates, cost, and latency.

- **Canary deployments:** Gradually increase traffic to a new version while monitoring for regressions.

- **Shadow mode:** Run a new agent in parallel with the production agent, compare outputs, but only serve the production output to users.

- **LLM-as-judge:** Use a separate LLM to evaluate agent outputs on dimensions like helpfulness, accuracy, and safety [257].
