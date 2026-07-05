---
title: "Multi-Agent Systems Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "564–565"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/26_multi_agent_systems_questions.md"
tags: []
---
## **27.26 Multi-Agent Systems Questions**

## **Q: Compare centralized vs decentralized multi-agent architectures for LLMs**

**Answer** :

## **Centralized (Supervisor)** :

- One orchestrator LLM routes tasks to specialist workers

- Clear control flow; easy to debug (inspect supervisor decisions)

- Single point of failure; supervisor becomes token bottleneck

- Best for: well-defined workflows; small agent teams (3–5 agents)

**Decentralized (Peer-to-Peer)** :

- Agents communicate directly; no central coordinator

- Resilient (no single point of failure); scales horizontally

- Hard to debug (emergent behavior); potential for conflicts and deadlocks

- Communication scales _O_ ( _n_[2] ) without structure

- Best for: resilient systems; large agent populations; creative tasks where emergent behavior is desired

**Hybrid (Hierarchical)** : Tree structure with sub-managers. Combines benefits: local autonomy within groups and global coordination at the top. Communication scales _O_ ( _n_ log _n_ ). **Decision framework** : Use centralized if you need predictability and auditability. Use decentralized if you need resilience and creativity. Use hierarchical for large ( _>_ 10 agent) systems. _**Review:** Chapter 23 (Multi-Agent Systems)._

## **Q: What is CTDE and why is it important for training multi-agent LLM systems?**

**Answer** : **CTDE** = Centralized Training; Decentralized Execution.

**The problem** : In multi-agent RL each agent’s environment is non-stationary (other agents are changing their policies simultaneously). This makes independent training unstable. **CTDE solution** :

- **During training** : A centralized critic has access to all agents’ observations and actions: _V_ ( _s_ 1 _, s_ 2 _, . . . , sn, a_ 1 _, a_ 2 _, . . . , an_ ). This stabilizes training by removing non-stationarity from the value function.

- **During execution** : Each agent acts based only on its own observation: _ai_ = _πi_ ( _oi_ ). No communication overhead at inference time.

**For LLM agents** : The centralized critic can be a reward model that evaluates the _joint_ output of all agents (e.g., did the team of agents produce a correct software system?) while each agent is trained to maximize its contribution to the team reward using counterfactual credit assignment.



**Practical challenge** : Full CTDE requires all agents to train simultaneously with shared state — expensive for LLMs. Approximations: train agents in rounds (freeze others and train one) or use population-based training with periodic synchronization. _**Review:** Chapter 23 (Multi-Agent Systems)._
