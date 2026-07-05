---
title: "The Google A2A Protocol"
chapter: "Agent-to-Agent Communication (A2A)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "412–417"
file_path: "book/05_agentic_ai/09_agent_to_agent_communication_a2a/02_the_google_a2a_protocol.md"
tags: []
---
## **23.2 The Google A2A Protocol**

In April 2025, Google (with contributions from over 50 technology partners) released the **Agentto-Agent (A2A) Protocol** [372], an open specification for interoperable communication between AI agents. The protocol was subsequently donated to the **Linux Foundation** and has grown to over 150 supporting organizations as of 2026. A2A is designed around a set of core principles that distinguish it from earlier ad-hoc approaches.

## **23.2.1 Design Philosophy**

The A2A specification articulates five guiding principles (adapted from the official spec [372], §1.2):

**A2A Design Principles** Opaque execution Calling agents never inspect the internals of a remote agent—they interact solely through the declared interface. Whether the target is GPT-4, Gemini, or a rule-based system is irrelevant to the protocol, enabling genuinely heterogeneous agent ecosystems. Enterprise readiness Authentication (OAuth 2.0, API keys, JWT), audit logging, and regulatory compliance are not afterthoughts—they are integrated at the protocol level from the outset. Modality agnosticism A single message may combine text, binary files, and structured JSON payloads, accommodating agents that operate on images, audio, code, or documents without protocol extensions. Simplicity via existing standards Rather than inventing new transports, A2A reuses HTTP/HTTPS with JSON-RPC 2.0 messages, Server-Sent Events (SSE) for streaming, and gRPC as an alternative binding—technologies that every infrastructure team already operates. Async-first task model Long-running operations are the norm, not the exception. Push notifications and polling are both first-class mechanisms, so callers never need to hold open a connection for hours.

## **23.2.2 Agent Cards**

The foundation of A2A discoverability is the **Agent Card** —a machine-readable JSON manifest hosted at a well-known endpoint ( `/.well-known/agent.json` ). It advertises what the agent can do, how to authenticate, and where to send tasks—analogous to an OpenAPI spec but for autonomous agents rather than REST endpoints.

## **Agent Card Structure**

```
#AgentCardservedathttps :// agent.example.com/.well -known/agent.json
agent_card={
"name":" DataAnalysisAgent ",
"description":"Analyzesstructureddatasets ,producesstatistical
summaries ,"
```



```
"generatesvisualizations ,andanswersdataquestions.",
"url":"https :// agent.example.com/a2a",
"version":"1.2.0",
"capabilities":{
"streaming":True ,
" pushNotifications ":True ,
" stateTransitionHistory ":True
},
" authentication":{
"schemes":["Bearer","ApiKey"]
},
"skills":[
{
"id":"statistical -analysis",
"name":"StatisticalAnalysis",
"description":"Computedescriptivestatistics ,runhypothesis
tests ,"
"fitregressionmodelsontabulardata.",
"tags":["statistics","data","analysis","regression"],
"examples":[
"WhatisthecorrelationbetweencolumnsAandB?",
"Runat-testcomparingthesetwogroups.",
"Fitalinearregressionpredictingsalesfromadspend."
],
"inputModes":["text","data"],
"outputModes":["text","data","file"]
},
{
"id":"visualization",
"name":"DataVisualization ",
"description":"Generatecharts ,plots ,anddashboardsfromdata.",
"tags":["charts","plots"," visualization ","dashboard"],
"examples":[
"Createabarchartofmonthlyrevenue.",
"Plotthedistributionofcustomerages."
],
"inputModes":["text","data"],
"outputModes":["file","text"]
}
],
" defaultInputModes ":["text"],
" defaultOutputModes ":["text"]
}
```

Agent Cards enable _capability-based routing_ : an orchestrator agent can fetch cards from a registry, semantically match a subtask to the most appropriate agent, and dispatch accordingly—all without hardcoded routing logic.

## **23.2.3 Task Lifecycle**

A2A models all work as **Tasks** . A task progresses through a well-defined state machine: `submitted` The client has sent the task; the server has acknowledged receipt. `working` The agent is actively processing. The client may poll or await SSE events. `input-required`

The agent needs additional information from the user or calling agent before it can proceed (e.g., a clarifying question, a missing credential).

```
completed
```

The task finished successfully; results are available in the response.

```
failed
```



An unrecoverable error occurred; an error message explains the cause. `rejected` The agent declined the task (e.g., outside its capabilities or unauthorized). Added in A2A v1.0. `canceled`

The task was aborted, either by the client or by the server.

## **23.2.4 Streaming via Server-Sent Events**

For tasks that produce incremental output (e.g., a long report being written, a code file being generated), A2A uses **Server-Sent Events (SSE)** . The client opens a persistent HTTP connection and receives a stream of JSON events:

## **SSE Event Stream Example**

```
#EachSSEeventcarriesaTaskStatusUpdateEventorTaskArtifactUpdateEvent
#Examplestreamfora"writearesearchreport"task:
#Event1:statusupdate
data:{
"id":"task -abc123",
"status":{"state":"working"},
"final":false
}
#Event2:partialartifact(streamingtext)
data:{
"id":"task -abc123",
"artifact":{
"parts":[{"type":"text","text":"##Introduction\n\nRecentadvancesin
..."}],
"index":0,
"append":false ,
"lastChunk":false
},
"final":false
}
#Event3:moretextappended
data:{
"id":"task -abc123",
"artifact":{
"parts":[{"type":"text","text":"reinforcementlearninghaveshown ..."
}],
"index":0,
"append":true ,#appendtoexistingartifact
"lastChunk":false
},
"final":false
}
#Finalevent:taskcomplete
data:{
"id":"task -abc123",
"status":{"state":"completed"},
"final":true
}
```

## **23.2.5 Push Notifications for Long-Running Tasks**

When a task may take minutes or hours, maintaining an open SSE connection is impractical. A2A supports **push notifications** : the client registers a webhook URL, and the server POSTs status updates as the task progresses.



```
#Clientregistersapushnotificationendpointwhensubmittingthetask
task_request={
"id":"task -xyz789",
"message":{
"role":"user",
"parts":[{"type":"text","text":"AnalyzeQ3salesdataandproducea
report."}]
},
" pushNotification ":{
"url":"https ://my -orchestrator.example.com/webhooks/a2a",
"token":"secret -hmac -token -for - verification",
" authentication":{
"schemes":["Bearer"],
"credentials":" eyJhbGciOiJIUzI1NiJ9 ..."
}
}
}
#TheserverwillPOSTTaskStatusUpdateEventobjectstothewebhookURL
#asthetasktransitionsthroughstates.
```

## **23.2.6 Message Format**

A2A messages consist of a **role** ( `user` or `agent` ) plus a list of typed **parts** (text, file, or structured data). The full message schema, multi-modal examples, and context-passing guidelines are covered in Section 23.5.

## **23.2.7 Authentication and Authorization**

A2A supports multiple authentication schemes, declared in the Agent Card and enforced per-request:

- **Bearer tokens (JWT/OAuth 2.0)** : Standard for enterprise deployments; tokens carry scopes that limit what the calling agent is permitted to request.

- **API keys** : Simpler scheme for internal or trusted environments.

- **Mutual TLS (mTLS)** : Certificate-based authentication for high-security deployments.

- **OpenID Connect** : Federated identity, enabling cross-organization agent communication.

## **Authorization Scope Enforcement**

An agent receiving a task must verify not only _who_ is calling (authentication) but _what they are allowed to request_ (authorization). A `ReportingAgent` might accept read-only data queries from any authenticated agent, but restrict write operations to agents holding a specific OAuth scope. Failing to enforce this creates privilege escalation vulnerabilities in multi-agent systems.
