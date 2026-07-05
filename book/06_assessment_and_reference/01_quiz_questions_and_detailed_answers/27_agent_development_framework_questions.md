---
title: "Agent Development Framework Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "565–567"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/27_agent_development_framework_questions.md"
tags: []
---
## **27.27 Agent Development Framework Questions**

## **Q: Compare LangGraph vs AutoGen vs CrewAI for building multi-agent systems**

## **Answer** :

|**Dimension**|**LangGraph**|**AutoGen / CrewAI**|
|---|---|---|
|Orchestration|Explicit state graph (nodes +|Implicit (conversation / role-based)|
||edges)||
|State mgmt|TypedDict schemas;<br>check-|Conversation history as state|
||pointing||
|Multi-agent|Graph with conditional rout-|GroupChat / Crew|
||ing||
|Debugging|Graph visualization; step re-|Chat logs|
||play||
|HITL|First-class (interrupt nodes)|Via approval tools|
|Production|LangGraph Cloud; persistence|Limited (AutoGen); growing (CrewAI)|
|Learning curve|High (graph concepts)|Low (AutoGen); Very low (CrewAI)|



**Choose LangGraph when** : You need fine-grained control; complex conditional flows; production deployment with persistence and human-in-the-loop.

- **Choose AutoGen when** : Rapid prototyping of multi-agent conversations; code execution agents; research experimentation.

- **Choose CrewAI when** : Simple role-based teams; sequential task execution; quick demos; minimal code.

**Choose none (custom) when** : You need maximum performance/control; don’t want framework lock-in; or have non-standard orchestration patterns.

_**Review:** Chapter 24 (Agent Development Frameworks)._

## **Q: How do you test and evaluate an agent system in production?**

**Answer** : Agent testing follows a **testing pyramid** : **Level 1 — Unit Tests** (fast; many):

- Test individual tools in isolation (mock LLM; verify tool logic)

- Test prompt templates (given context; verify correct prompt construction)

- Test parsers (given LLM output; verify correct extraction)

**Level 2 — Integration Tests** (medium speed):

   - Test complete agent loops with deterministic inputs

   - “Golden trajectory” tests: known-good execution traces that must reproduce

   - Tool chain tests: verify multi-tool sequences work end-to-end

- **Level 3 — Behavioral Tests** (slow; few):

   - Does the agent follow safety constraints? (adversarial inputs)

   - Does it ask for clarification when appropriate?



- Does it stay within token/cost budgets?

## **Production evaluation** :

- **A/B testing** : Route 5% of traffic to new agent version

- **Shadow mode** : Run new agent alongside old; compare outputs without serving

- **LLM-as-judge** : Automated quality scoring of agent responses

- **User satisfaction** : Thumbs up/down; task completion rate; time-to-resolution

**Key metric** : **Task Success Rate** (TSR) — fraction of tasks the agent completes correctly without human intervention.

_**Review:** Chapters 14 and 24 (LLM Evaluation; Agent Development Frameworks)._
