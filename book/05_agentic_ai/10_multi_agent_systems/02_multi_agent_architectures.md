---
title: "Multi-Agent Architectures"
chapter: "Multi-Agent Systems"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "438–442"
file_path: "book/05_agentic_ai/10_multi_agent_systems/02_multi_agent_architectures.md"
tags: []
---
## **24.2 Multi-Agent Architectures**

The topology of a multi-agent system—how agents are connected and how authority flows among them—is the most consequential architectural decision. Four canonical patterns have emerged, each with distinct trade-offs.

## **24.2.1 Centralized (Supervisor/Manager) Architecture**

In a centralized architecture, a single _orchestrator_ agent (variously called supervisor, manager, or planner) holds global state, decomposes tasks, delegates sub-tasks to worker agents, and aggregates their results. The topology is a **hub-and-spoke** : all communication flows through the central node.

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 24.1:** Centralized (Supervisor) architecture. The manager delegates tasks to specialized workers and aggregates their outputs. All communication flows through the central hub.

The manager’s responsibilities include:

- **Task routing** : deciding which worker is best suited for each sub-task

- **Context management** : providing each worker with the relevant subset of global context

- **Result aggregation** : synthesizing worker outputs into a coherent whole

- **Error handling** : detecting worker failures and re-routing or retrying



## **Supervisor Pattern in LangGraph**

```
fromlanggraph.graphimportStateGraph ,START ,END
fromtypingimportTypedDict ,Literal
classTeamState(TypedDict):
task:str
plan:str
code:str
tests:str
review:str
next_agent:str
final_output:str
defsupervisor_node (state:TeamState)->TeamState:
"""Centralorchestrator:decideswhichagenttoinvokenext."""
messages=[
{"role":"system","content":SUPERVISOR_PROMPT },
{"role":"user","content":f"Task:{state[’task ’]}\n"
f"Plan:{state.get(’plan ’,’’)}\n"
f"Code:{state.get(’code ’,’’)}\n"
f"Tests:{state.get(’tests ’,’’)}\n"
"Whichagentshouldactnext?"
"Options:planner ,coder ,tester ,
reviewer ,FINISH"}
]
response=llm.invoke(messages)
return{** state ,"next_agent":response.content.strip ()}
defroute(state:TeamState)->Literal["planner","coder","tester","reviewer","
__end__"]:
returnstate["next_agent"]ifstate["next_agent"]!="FINISH"elseEND
builder=StateGraph(TeamState)
builder.add_node("supervisor",supervisor_node )
builder.add_node("planner",planner_node )
builder.add_node("coder",coder_node)
builder.add_node("tester",tester_node)
builder.add_node("reviewer",reviewer_node )
builder.add_edge(START ,"supervisor")
builder. add_conditional_edges ("supervisor",route)
foragentin["planner","coder","tester","reviewer"]:
builder.add_edge(agent ,"supervisor")#alwaysreturntosupervisor
graph=builder.compile ()
```

## **Centralized Architecture Trade-offs**

**Pros:** Simple control flow; clear accountability; easy to debug (all decisions in one place); straightforward to implement.

**Cons:** Single point of failure—if the manager hallucinates or gets confused, the entire system fails; the manager becomes a bottleneck under high load; the manager’s context window must hold the global state, limiting scalability.

## **24.2.2 Decentralized (Peer-to-Peer) Architecture**

In a decentralized architecture, agents interact directly with one another without a central coordinator. The topology is a **mesh** : any agent can communicate with any other. Coordination emerges from local interactions rather than global planning.

Emergent coordination in peer-to-peer systems arises through mechanisms such as:



> 🖼 [Figure: image omitted from PDF extraction]

**Figure 24.2:** Decentralized (peer-to-peer) architecture. Agents communicate directly; coordination emerges from local interactions.

- **Negotiation** : agents bid for tasks or resources

- **Stigmergy** : agents modify shared state that others observe (see Section 24.3.6)

- **Gossip protocols** : agents propagate information through the network

- **Local consensus** : small groups of agents reach agreement without global coordination

## **Decentralized Architecture Trade-offs**

**Pros:** Resilient to individual agent failures; scales naturally as agents are added; no bottleneck.

**Cons:** Hard to debug—emergent behavior is difficult to trace; potential for conflicts when agents have inconsistent views of state; coordination overhead grows as _O_ ( _n_[2] ) with naive message passing; difficult to guarantee global consistency.

## **24.2.3 Hierarchical Architecture**

Hierarchical architectures generalize the centralized pattern into a **tree structure** with multiple levels of management. A top-level orchestrator delegates to domain-specific sub-managers, who in turn delegate to specialized workers. This mirrors the organizational structure of large enterprises. Key features of hierarchical systems:

- **Delegation chains** : authority and context flow down the tree; results flow up

- **Escalation paths** : workers can escalate unresolvable issues to their manager

- **Domain isolation** : sub-managers maintain domain-specific context, reducing the cognitive load on the top-level orchestrator

- **Scope limitation** : each agent only needs to know about its immediate superiors and subordinates



> 🖼 [Figure: image omitted from PDF extraction]

**Figure 24.3:** Hierarchical architecture. A top-level orchestrator delegates to domain sub-managers, who delegate to specialized workers. Dashed arrow shows an escalation path.

The enterprise analogy is apt: a CEO (top orchestrator) sets strategy; VPs (sub-managers) translate strategy into domain plans; individual contributors (workers) execute. The hierarchy enables scale while preserving accountability.

## **24.2.4 Swarm Architecture**

Swarm architectures, inspired by biological systems (ant colonies, bird flocking), consist of many **loosely coupled agents** that follow simple local rules, producing complex global behavior without any central coordinator or global state.

OpenAI’s **Swarm** framework [336] (now superseded by the OpenAI Agents SDK, but its conceptual primitives remain influential) operationalizes this with two primitives:

- **Routines** : sequences of instructions an agent follows to complete a sub-task

- **Handoffs** : an agent transferring control (and relevant context) to another agent

## **OpenAI Swarm: Routines and Handoffs**

```
fromswarmimportSwarm ,Agent
client=Swarm ()
deftransfer_to_billing ():
"""Handoff:transfercontroltothebillingspecialist."""
returnbilling_agent
deftransfer_to_technical ():
"""Handoff:transfercontroltothetechnicalsupportagent."""
returntechnical_agent
triage_agent=Agent(
name="TriageAgent",
instructions="""Youareacustomerservicetriageagent.
Determinethenatureofthecustomer ’sissue:
-Forbillingquestions ,transfertobilling.
-Fortechnicalissues ,transfertotechnicalsupport.
-Forgeneralquestions ,answerdirectly.""",
functions =[ transfer_to_billing ,transfer_to_technical ],
)
billing_agent=Agent(
name="BillingSpecialist",
instructions="Youhandlebillinginquiries."
"Accessaccountdataandresolvepaymentissues.",
functions =[ lookup_account ,process_refund ],
)
technical_agent=Agent(
```



```
name="TechnicalSupport",
instructions="Youresolvetechnicalissues."
"Diagnoseproblemsandprovidestep -by -stepsolutions.",
functions =[ run_diagnostics ,escalate_to_engineering ],
)
#Noglobalstate---eachagentoperatesonitslocalcontext
response=client.run(
agent=triage_agent ,
messages =[{"role":"user","content":"Myinvoiceiswrong"}]
)
```

## **Swarm Properties**

- **No global state** : each agent maintains only its local context window

- **Local decisions** : routing decisions are made by the current agent, not a central planner

- **Task completion through collective behavior** : complex tasks are completed through a chain of handoffs, each agent contributing its specialty

- **Lightweight** : no orchestration overhead; agents are stateless between handoffs
