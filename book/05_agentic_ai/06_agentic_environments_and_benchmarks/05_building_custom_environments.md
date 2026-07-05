---
title: "Building Custom Environments"
chapter: "Agentic Environments and Benchmarks"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "377–378"
file_path: "book/05_agentic_ai/06_agentic_environments_and_benchmarks/05_building_custom_environments.md"
tags: []
---
## **20.5 Building Custom Environments**

## **20.5.1 Gymnasium-Style API for LLM Agents**

The Gymnasium API [367]7 (successor to OpenAI Gym) is the de facto standard for RL environments. Adapting it for LLM agents requires two modifications: (1) observations and actions are strings (or dicts containing strings) rather than numeric arrays, and (2) the `step` method must handle asynchronous tool execution.

## **20.5.2 Reward Function Engineering**

Reward functions for LLM agent environments are typically _execution-based_ : the environment runs a verifier after each episode and returns 1 if the task is solved, 0 otherwise. For tasks without a clear verifier, options include:

- **LLM-as-judge** : a separate LLM scores the agent’s final state against the task description.

- **Rubric-based scoring** : a structured rubric decomposes the task into sub-criteria, each scored independently.

- **Human annotation** : a human evaluator scores a random sample of trajectories; the scores are used to calibrate an automated proxy.

## **20.5.3 State Management and Checkpointing**

Long-horizon tasks may require hours of wall time. Environments should support:

- **State serialization** : the full environment state (filesystem, browser cookies, database contents) can be serialized to disk and restored.

- **Mid-episode checkpointing** : the agent can save a checkpoint at any step and resume from it, enabling tree-search-style exploration.

- **Trajectory logging** : every observation, action, and reward is logged to a structured file for offline analysis and reward model training.

## **20.5.4 Parallelization for Training Data Collection**

Training LLM agents via RL requires millions of environment interactions. Parallelization strategies include:

- **Process-level parallelism** : spawn _N_ independent environment processes; collect trajectories in parallel.

- **Async rollout workers** : use an async event loop (e.g., `asyncio` ) to overlap LLM inference latency with environment execution.

- **Vectorized environments** : batch multiple environments into a single `step` call, amortizing Python overhead.

- **Cloud-native scaling** : use a job scheduler (Ray, SLURM) to distribute environment workers across a cluster, with a central replay buffer aggregating trajectories.
