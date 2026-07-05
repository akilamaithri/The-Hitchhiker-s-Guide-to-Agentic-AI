---
title: "Training Multi-Agent Systems with Reinforcement Learning"
chapter: "Multi-Agent Systems"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "451–453"
file_path: "book/05_agentic_ai/10_multi_agent_systems/07_training_multi_agent_systems_with_rl.md"
tags: []
---
## **24.7 Training Multi-Agent Systems with Reinforcement Learning**

Training multi-agent systems with RL introduces challenges that go beyond single-agent RL. The fundamental difficulty is that each agent’s environment includes other learning agents, making the environment **non-stationary** from any single agent’s perspective.



## **24.7.1 Mathematical Formulation**

A multi-agent system is formalized as a **Markov Game** (also called a stochastic game) [385]:

> 🖼 [Figure: image omitted from PDF extraction]

where _N_ = _{_ 1 _, . . . , n}_ is the set of agents, _S_ is the shared state space, _A[i]_ is agent _i_ ’s action space, _T_ : _S × A_[1] _× · · · × A[n] →_ ∆( _S_ ) is the transition function, _R[i]_ : _S × A_[1] _× · · · × A[n] →_ R is agent _i_ ’s reward function, and _γ_ is the discount factor.

Each agent _i_ seeks to maximize its expected discounted return:

> 🖼 [Figure: image omitted from PDF extraction]

## **24.7.2 Independent Learning**

The simplest approach: each agent _i_ treats other agents as part of its environment and optimizes its own policy _π[i]_ independently using standard single-agent RL (e.g., PPO, REINFORCE).

> 🖼 [Figure: image omitted from PDF extraction]

## **Non-Stationarity Problem**

Independent learning violates the Markov assumption: as other agents update their policies, the transition and reward distributions seen by agent _i_ change. This can cause training instability, oscillation, and failure to converge. Independent learning works in practice for simple cooperative tasks but struggles in competitive or complex cooperative settings.

## **24.7.3 Centralized Training, Decentralized Execution (CTDE)**

CTDE [386, 387] is the dominant paradigm for cooperative multi-agent RL. During training, a centralized critic has access to the global state _s_ and all agents’ actions **a** = ( _a_[1] _, . . . , a[n]_ ). During execution, each agent acts using only its local observation _o[i]_ .

The centralized critic for agent _i_ :

> 🖼 [Figure: image omitted from PDF extraction]

The decentralized actor for agent _i_ :

> 🖼 [Figure: image omitted from PDF extraction]

The policy gradient with centralized critic:

> 🖼 [Figure: image omitted from PDF extraction]

CTDE resolves non-stationarity during training (the centralized critic sees the full joint state) while preserving decentralized execution (no communication required at inference time).

## **24.7.4 Communication Learning**

Rather than using fixed communication protocols, agents can **learn what to communicate** . In differentiable communication frameworks [388, 389], agents produce continuous communication vectors _m[i] t_[that][are][passed][to][other][agents:]

> 🖼 [Figure: image omitted from PDF extraction]

The communication vectors are optimized end-to-end via backpropagation through the joint reward signal. For LLM agents, this is approximated by training agents to produce structured natural language messages that maximize task performance.



## **24.7.5 Emergent Communication**

When agents are trained from scratch with only a reward signal (no predefined language), they can develop **emergent communication protocols** [390]: shared symbol systems that encode task-relevant information. While fascinating scientifically, emergent communication in LLM systems is typically undesirable—we want agents to communicate in human-interpretable language.

## **24.7.6 Self-Play**

In competitive or mixed-motive settings, **self-play** [20] trains agents by having them compete against copies of themselves. This generates an automatic curriculum: as the agent improves, its opponent (a previous version of itself) becomes harder to beat.

- For LLM agents, self-play is used in:

- Red team vs. blue team training

- Debate training (agents argue against each other)

- Negotiation training (agents negotiate with each other)

## **24.7.7 Population-Based Training**

**Population-Based Training (PBT)** [391] maintains a diverse population of agents with different policies, hyperparameters, and specializations. Agents are periodically evaluated; underperforming agents are replaced by mutated copies of high-performing agents. For multi-agent LLM systems, PBT enables:

- Automatic discovery of effective role specializations

- Robustness to individual agent failures (diverse population)

- Avoidance of local optima through population diversity

## **24.7.8 Social Welfare and Nash Equilibrium**

In multi-agent settings, the notion of optimality is more complex than in single-agent settings. Two key solution concepts:

**Nash Equilibrium** : a joint policy ( _π_[1] _[∗] , . . . , π[n][∗]_ ) such that no agent can improve its expected return by unilaterally deviating:

> 🖼 [Figure: image omitted from PDF extraction]

where _π[−][i]_ denotes the joint policy of all agents except _i_ .

**Social Welfare Maximization** : optimize the sum of all agents’ returns:

> 🖼 [Figure: image omitted from PDF extraction]

In fully cooperative settings (all agents share the same reward), social welfare maximization is the appropriate objective. In competitive settings, Nash equilibrium is the relevant solution concept. Most real-world multi-agent LLM systems are **mixed-motive** : agents have partially aligned, partially conflicting objectives.

## **Further Reading: Game Theory for Multi-Agent RL**

For readers interested in the game-theoretic foundations of multi-agent systems:

- **Shoham & Leyton-Brown** [392] — comprehensive textbook covering Nash equilibria, mechanism design, and social choice theory for agent systems.



- **Zhang et al.** [393] — survey of multi-agent RL algorithms with convergence guarantees under cooperative, competitive, and mixed settings.

- **Nisan et al.** [394] — the definitive reference on algorithmic game theory, covering auctions, equilibria computation, and price of anarchy.
