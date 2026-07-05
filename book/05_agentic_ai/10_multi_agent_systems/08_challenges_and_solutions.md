---
title: "Challenges and Solutions"
chapter: "Multi-Agent Systems"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "453–455"
file_path: "book/05_agentic_ai/10_multi_agent_systems/08_challenges_and_solutions.md"
tags: []
---
## **24.8 Challenges and Solutions**

## **24.8.1 Coordination Overhead**

Every inter-agent message consumes tokens—and therefore time and money. In a naive implementation, agents communicate constantly, even when unnecessary.

## **When NOT to Communicate**

- When the information is already in the shared blackboard

- When the receiving agent doesn’t need the information for its current task

- When the message would duplicate information already sent

- When the task is simple enough for a single agent

**Rule** : communicate only when the expected value of the information exceeds the cost of the message.

Quantifying communication cost: if a message costs _c_ tokens and the receiving agent’s task has value _v_ , communicate only if the expected improvement in task value ∆ _v > c ·_ cost_per_token.

## **24.8.2 Redundancy vs. Efficiency**

Multiple agents may independently solve the same sub-problem, wasting compute. Solutions:

- **Duplicate detection** : before starting a task, check the blackboard for existing results

- **Result caching** : store completed sub-task results with semantic keys for retrieval

- **Task locking** : mark tasks as “in progress” to prevent duplicate execution

## **24.8.3 Attribution**

When a multi-agent system succeeds or fails, which agent is responsible? Attribution is critical for:

- RL reward assignment (credit assignment problem)

- Debugging and improvement

- Trust calibration (which agents to rely on)

The **counterfactual credit assignment** approach estimates each agent’s contribution by asking: “How much would the outcome have changed if this agent had acted differently?”

> 🖼 [Figure: image omitted from PDF extraction]

## **24.8.4 Scalability**

Naive message passing scales as _O_ ( _n_[2] ) with the number of agents. Solutions:

- **Hierarchical communication** : agents communicate only within their subtree

- **Topic-based pub/sub** : agents subscribe only to relevant message topics



- **Sparse communication graphs** : only connect agents that need to interact

- **Asynchronous communication** : agents don’t block waiting for responses

## **24.8.5 Emergent Behavior and Safety**

Multi-agent systems can exhibit unexpected emergent behaviors—interactions between agents that produce outcomes no individual agent was designed to produce. This is both a feature (emergent capabilities) and a risk (emergent failures).

## **Safety Concerns in Multi-Agent Systems**

- **Prompt injection cascades** : a malicious input to one agent propagates through the system

- **Reward hacking** : agents find unexpected ways to maximize reward that violate intent

- **Collusion** : in competitive settings, agents may develop implicit collusion strategies

- **Amplification** : errors or biases in one agent are amplified by downstream agents

Always include a **safety monitor agent** that observes all inter-agent communications and can halt the system if unsafe behavior is detected.

## **24.8.6 Evaluation**

Evaluating multi-agent systems requires metrics at multiple levels:

**Table 24.3:** Multi-level evaluation metrics for multi-agent systems.

|**Level**|**Metric**|**Example**|
|---|---|---|
|System|Task completion rate|% of tasks completed correctly|
|System|End-to-end latency|Time from task to fnal output|
|System|Total token cost|Tokens consumed across all agents|
|Agent|Individual accuracy|Per-agent task success rate|
|Agent|Communication efciency|Useful messages / total messages|
|Agent|Contribution score|Counterfactual credit (Eq. 24.13)|
|Emergent|Coordination quality|Degree of task overlap / gaps|
