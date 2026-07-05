---
title: "Communication Patterns"
chapter: "Agent-to-Agent Communication (A2A)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "417–418"
file_path: "book/05_agentic_ai/09_agent_to_agent_communication_a2a/03_communication_patterns.md"
tags: []
---
## **23.3 Communication Patterns**

Multi-agent systems employ a variety of communication patterns depending on the nature of the task, latency requirements, and the number of agents involved.

## **23.3.1 Request-Response**

The simplest pattern: Agent A sends a task to Agent B and waits for a complete response. Suitable for short, well-defined subtasks where the result is needed before proceeding.

## **23.3.2 Streaming**

Agent A opens an SSE connection; Agent B streams partial results as they are produced. Ideal for long-form generation (reports, code), real-time collaboration, or progressive UI updates.



## **Streaming Pattern Use Case**

An orchestrator asks a `WritingAgent` to draft a 10-page technical document. Rather than waiting 2 minutes for the complete document, the orchestrator streams each section as it is written, allowing a `ReviewAgent` to begin reviewing early sections while later sections are still being generated—a pipeline that reduces total latency by 40–60%.

## **23.3.3 Multi-Turn Interaction**

Some tasks require iterative refinement. The agent enters `input-required` state, the orchestrator provides clarification, and the task resumes. This mirrors human collaborative workflows: draft _→_ feedback _→_ revision.

```
#Multi -turn:orchestratorhandlesinput -requiredstate
asyncdefrun_multiturn_task (client ,initial_message ):
task=awaitclient.send_task(message= initial_message )
whiletask.status.statenotin("completed","failed","canceled"):
iftask.status.state=="input -required":
#Agentneedsclarification
clarification_needed=task.status.message
print(f"Agentasks:{ clarification_needed }")
#Orchestratorgeneratesorforwardsaclarifyingresponse
user_reply=awaitget_clarification ( clarification_needed )
#Sendthereplytocontinuethetask
task=awaitclient.send_task(
task_id=task.id ,
message ={"role":"user",
"parts":[{"type":"text","text":user_reply }]}
)
else:
#Stillworking---pollafteradelay
awaitasyncio.sleep (2)
task=awaitclient.get_task(task.id)
returntask
```

## **23.3.4 Broadcast**

An orchestrator sends the same message to multiple agents simultaneously—useful for announcements, distributing shared context, or triggering parallel independent workflows.

## **23.3.5 Publish-Subscribe (Pub-Sub)**

Agents subscribe to event channels (e.g., `new-document-uploaded` , `model-retrained` ). When an event fires, all subscribed agents are notified. This decouples producers from consumers and enables reactive, event-driven architectures.

## **23.3.6 Negotiation**

Two agents exchange proposals and counter-proposals to reach agreement on a plan, resource allocation, or approach. Common in multi-agent planning systems where agents have different objectives or constraints.

## **Negotiation Pattern**

A `PlannerAgent` proposes a 5-step research plan. A `ResourceAgent` responds that Step 3 (running a large simulation) would exceed the compute budget. The `PlannerAgent` counter-proposes a scaled-down simulation. The `ResourceAgent` approves. The agreed plan is then dispatched to



executor agents.

## **23.3.7 Auction-Based Task Allocation**

The orchestrator announces a task with requirements; candidate agents submit bids (estimated completion time, confidence, cost); the orchestrator awards the task to the winning bidder. This enables dynamic, market-based load balancing across a pool of agents.

**Table 23.1:** Summary of A2A communication patterns.

|**Pattern**|**Latency**|**Best For**|
|---|---|---|
|Request-Response|Low|Short, well-defned subtasks|
|Streaming|Low (frst token)|Long-form generation, real-time UI|
|Multi-Turn|Medium|Ambiguous tasks requiring clarifcation|
|Broadcast|Low|Shared context distribution|
|Pub-Sub|Variable|Event-driven reactive workfows|
|Negotiation|Medium–High|Resource-constrained planning|
|Auction|Medium|Dynamic load balancing|
