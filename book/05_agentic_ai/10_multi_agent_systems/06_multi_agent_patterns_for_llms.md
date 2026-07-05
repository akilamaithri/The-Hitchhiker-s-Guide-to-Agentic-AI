---
title: "Multi-Agent Patterns for LLMs"
chapter: "Multi-Agent Systems"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "449–451"
file_path: "book/05_agentic_ai/10_multi_agent_systems/06_multi_agent_patterns_for_llms.md"
tags: []
---
## **24.6 Multi-Agent Patterns for LLMs**

Beyond architectural topologies, several **interaction patterns** have proven particularly effective for LLM-based multi-agent systems. (These complement the single-agent design patterns in Chapter 19.)

## **24.6.1 Debate Pattern**

Multiple agents argue for different positions; a judge agent evaluates the arguments and decides. Debate has been shown to improve factual accuracy and reduce hallucinations [384].

```
asyncdefdebate_round(question:str ,agents:list ,judge:Agent ,
rounds:int=2)->str:
"""Runamulti -agentdebateandreturnthejudge ’sverdict."""
positions={a.name:awaita. generate_position (question)
forainagents}
forround_numinrange(rounds):
#Eachagentseesothers ’positionsandcanrebut
rebuttals={}
foragentinagents:
others={k:vfork,vinpositions.items ()
ifk!=agent.name}
rebuttals[agent.name]=awaitagent.rebut(
question ,positions[agent.name],others
)
positions=rebuttals
#Judgeevaluatesallfinalpositions
verdict=awaitjudge.evaluate(question ,positions)
returnverdict
```

**Listing 24.4:** Debate pattern implementation

## **24.6.2 Reflection Pattern**

One agent generates an output; a second agent critiques it; the first agent revises based on the critique. This implements a generate-critique-revise loop that iteratively improves quality.

```
asyncdefreflection_loop (task:str ,generator:Agent ,
critic:Agent ,max_rounds:int=3)->str:
draft=awaitgenerator.generate(task)
for_inrange(max_rounds):
critique=awaitcritic.critique(task ,draft)
ifcritique. is_satisfactory :
break
draft=awaitgenerator.revise(task ,draft ,critique.feedback)
returndraft
```

**Listing 24.5:** Reflection pattern



## **24.6.3 Division of Labor Pattern**

The task is decomposed into independent sub-tasks executed in parallel. Results are aggregated by a synthesis agent. This pattern maximizes throughput for embarrassingly parallel tasks.

## **24.6.4 Pipeline Pattern**

Agents form a sequential processing chain: each agent transforms the output of the previous agent. Analogous to Unix pipes. Effective for tasks with clear sequential dependencies (e.g., research _→_ outline _→_ draft _→_ edit _→_ format).

## **24.6.5 Ensemble Pattern**

Multiple agents independently solve the same problem; a selection mechanism picks the best answer (best-of- _N_ ) or aggregates answers (mixture-of-experts style). Improves reliability at the cost of compute.

> 🖼 [Figure: image omitted from PDF extraction]

where score can be a reward model, a judge LLM, or a verifier.

## **24.6.6 Teacher-Student Pattern**

A more capable agent (teacher) guides a less capable agent (student) through a task, providing hints, corrections, and explanations. This pattern enables knowledge distillation at inference time and can be used to fine-tune the student agent.

## **24.6.7 Red Team Pattern**

An adversarial agent (red team) actively tries to find weaknesses, errors, or safety violations in the outputs of other agents. The red team agent is prompted to be maximally critical and creative in its attacks. This pattern is essential for safety-critical applications.

## **Red Team Agent Prompt**

```
RED_TEAM_PROMPT="""Youarearedteamagent.Yourjobistofind
flaws ,errors ,biases ,safetyviolations ,andfailuremodesinthe
followingoutput.Beadversarial ,creative ,andthorough.
Consider:
1.Factualerrorsorhallucinations
2.Logicalinconsistencies
3.Safetyandethicalconcerns
4.Edgecasesthesolutiondoesn ’thandle
5.Waysamalicioususercouldexploitthisoutput
6.Unintendedconsequences
Output:{ agent_output}
Provideadetailedcritiquewithspecificexamplesofeachflawfound."""
```
