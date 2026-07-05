---
title: "Coordination Mechanisms"
chapter: "Multi-Agent Systems"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "442–445"
file_path: "book/05_agentic_ai/10_multi_agent_systems/03_coordination_mechanisms.md"
tags: []
---
## **24.3 Coordination Mechanisms**

How agents coordinate—how they share information, divide work, and resolve conflicts—is as important as the topology. Six canonical coordination mechanisms apply to LLM-based multi-agent systems.

## **24.3.1 Shared State (Global Blackboard)**

The **blackboard architecture** [321] provides a shared data structure that all agents can read from and write to. In LLM systems, this is typically implemented as a shared dictionary, database, or structured document.

```
importthreading
fromdataclassesimportdataclass ,field
fromtypingimportAny ,Callable ,Dict ,List
@dataclass
classBlackboardEntry :
value:Any
author:str
timestamp:float
confidence:float=1.0
classBlackboard:
"""Thread -safesharedstateformulti -agentcoordination."""
def__init__(self):
self._data:Dict[str ,BlackboardEntry ]={}
self._lock=threading.RLock ()
self._subscribers:Dict[str ,List[Callable ]]={}
defwrite(self ,key:str ,value:Any ,author:str ,
confidence:float=1.0)->bool:
"""Writetoblackboard;higher -confidenceentrieswinconflicts."""
withself._lock:
existing=self._data.get(key)
ifexistingandexisting.confidence>confidence:
returnFalse#Conflict:existingentrywins
importtime
```



```
self._data[key]=BlackboardEntry (
value=value ,author=author ,
timestamp=time.time (),confidence=confidence
)
self._notify(key ,value)
returnTrue
defread(self ,key:str)->Any:
withself._lock:
entry=self._data.get(key)
returnentry.valueifentryelseNone
defsubscribe(self ,key:str ,callback:Callable):
"""Agentssubscribetochangesonspecifickeys."""
self._subscribers.setdefault(key ,[]).append(callback)
def_notify(self ,key:str ,value:Any):
forcbinself._subscribers .get(key ,[]):
cb(key ,value)
```

**Listing 24.1:** Shared blackboard with conflict resolution

## **24.3.2 Message Passing**

Message passing is the most natural coordination mechanism for LLM agents: agents communicate by sending structured text messages to one another. Key design decisions include:

- **Message format** : structured (JSON schema) vs. natural language vs. hybrid

- **Routing** : direct (agent-to-agent) vs. broadcast vs. topic-based pub/sub

- **Conversation threads** : maintaining context across multi-turn exchanges

- **Acknowledgment** : whether senders require confirmation of receipt/processing

## **24.3.3 Planning and Decomposition**

A manager agent decomposes a high-level task into a **directed acyclic graph (DAG)** of sub-tasks, assigns each to an appropriate worker, and tracks dependencies. This is the multi-agent analog of classical hierarchical task network (HTN) planning.

```
fromdataclassesimportdataclass ,field
fromtypingimportList ,Optional
importasyncio
@dataclass
classTask:
id:str
description:str
assigned_to:str
dependencies:List[str]=field( default_factory =list)
status:str="pending"#pending|running|done|failed
result:Optional[str]=None
classTaskDAG:
def__init__(self):
self.tasks:dict[str ,Task]={}
defadd_task(self ,task:Task):
self.tasks[task.id]=task
defready_tasks(self)->List[Task ]:
"""Returntaskswhosedependenciesareallcompleted."""
```



```
return[
tfortinself.tasks.values ()
ift.status=="pending"
andall(self.tasks[d]. status=="done"
fordint.dependencies )
]
asyncdefexecute(self ,agent_pool:dict):
whileany(t.status!="done"fortinself.tasks.values ()):
ready=self.ready_tasks ()
ifnotready:
awaitasyncio.sleep (0.1)
continue
#Executereadytasksinparallel
awaitasyncio.gather (*[
self._run_task(t,agent_pool[t.assigned_to ])
fortinready
])
asyncdef_run_task(self ,task:Task ,agent):
task.status="running"
try:
task.result=awaitagent.execute(task.description)
task.status="done"
exceptExceptionase:
task.status="failed"
raise
```

**Listing 24.2:** Task DAG decomposition

## **24.3.4 Voting and Consensus**

When multiple agents produce conflicting outputs, voting mechanisms aggregate their responses into a single decision. Common schemes include:

- **Majority voting** : the most common answer wins; effective for factual questions

- **Weighted voting** : agents with higher track records or confidence scores receive more weight

- **Debate-based resolution** : agents argue for their positions; a judge agent decides

- **Delphi method** : iterative rounds where agents revise their answers after seeing others’ reasoning

Formally, given _n_ agents producing outputs _{o_ 1 _, . . . , on}_ with weights _{w_ 1 _, . . . , wn}_ , the weighted consensus is:

> 🖼 [Figure: image omitted from PDF extraction]

For continuous outputs (e.g., probability estimates), weighted averaging applies:

> 🖼 [Figure: image omitted from PDF extraction]

## **24.3.5 Market-Based Coordination**

Market mechanisms allocate tasks and resources through **auctions and bidding** . The Contract Net Protocol [374], one of the oldest multi-agent coordination mechanisms, is a task auction:

1. A _manager_ broadcasts a task announcement with requirements

2. _Contractor_ agents submit bids (capability declarations + cost estimates)



3. The manager awards the contract to the best bidder

4. The winning contractor executes and reports results

In LLM systems, bids can be expressed in natural language (“I can complete this in 3 steps with high confidence”) or structured formats. Market mechanisms are particularly effective for resource-constrained settings where API costs must be minimized.

## **24.3.6 Stigmergy: Indirect Communication Through Environment**

**Stigmergy** [ **?** ] replaces explicit agent-to-agent messaging with a simpler mechanism: each agent modifies the shared environment as a side effect of its work, and other agents react to those modifications rather than to direct signals. The classic illustration is a foraging ant depositing pheromone on its return path; subsequent ants amplify successful routes without any ant “talking” to another.

In LLM multi-agent systems, stigmergy manifests as:

- **Shared documents** : agents write to a shared document; others read and build upon it

- **Code repositories** : one agent commits code; another reads and extends it

- **Annotation layers** : agents annotate shared artifacts (highlight errors, add comments)

- **Task queues** : agents add and consume tasks from a shared queue

Stigmergy enables coordination without explicit communication overhead—agents simply observe the state of the shared environment and act accordingly.
