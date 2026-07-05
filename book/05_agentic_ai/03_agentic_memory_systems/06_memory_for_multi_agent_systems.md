---
title: "17.6 Memory for Multi-Agent Systems"
chapter: "Chapter 17 — Agentic Memory Systems"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "331–332"
file_path: "book/05_agentic_ai/03_agentic_memory_systems/06_memory_for_multi_agent_systems.md"
tags: []
---

# 17.6 Memory for Multi-Agent Systems

When multiple agents collaborate on a shared task, memory becomes a _coordination mechanism_ —not just a personal knowledge store. A planning agent that decomposes a task must communicate sub-goals to executor agents; a critic agent must access the same context as the agent it evaluates; a research team of agents must avoid duplicating work. Without shared memory, agents must communicate everything through direct messages, creating bandwidth bottlenecks and losing information when conversations scroll out of context. Shared memory solves this by providing a persistent, queryable substrate that all agents can read from and write to—turning implicit coordination ("I hope the other agent remembers") into explicit state ("the answer is on the blackboard").

## 17.6.1 Shared Memory Pools

In multi-agent systems, agents may share a common memory store _M_ shared alongside private stores _Mi_ :

context _i_ ( _t_ ) = _R_ ( _Mi, qi_ ) _∪R_ ( _M_ shared _, qi_ ).

Shared memory enables _implicit coordination_ : agent _A_ writes a finding; agent _B_ retrieves it without explicit communication.

## 17.6.2 Blackboard Architecture

The _blackboard_ pattern [321] is a classic multi-agent coordination mechanism:

Each agent reads from and writes to the blackboard. A _controller_ monitors the blackboard and activates agents when their preconditions are met. This decouples agents: they communicate through shared state rather than direct messaging.

## 17.6.3 Consensus and Conflict in Shared Knowledge

When multiple agents write to shared memory, conflicts arise. Resolution strategies:

- **Last-write-wins:** simple but loses information.

- **Versioned memory:** maintain a history of all writes; agents can query any version.

- **Voting / consensus:** require _k_ -of- _n_ agents to agree before a fact is committed.

- **Confidence-weighted merging:** _f_ merged = sum over _i_ of _wi · fi_ where _wi_ is agent _i_'s confidence.

- **Designated authority:** assign ownership of memory regions to specific agents.

## Open Problem: Distributed Memory Consistency

How should a multi-agent system maintain memory consistency under concurrent writes, network partitions, and adversarial agents? Classical distributed systems solutions (Paxos, Raft) apply but are expensive. Approximate consistency with bounded staleness may be sufficient for many agentic tasks—but the right trade-off is an open research question.
