---
title: "Coordination Protocols"
chapter: "Agent-to-Agent Communication (A2A)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "423–426"
file_path: "book/05_agentic_ai/09_agent_to_agent_communication_a2a/06_coordination_protocols.md"
tags: []
---
## **23.6 Coordination Protocols**

Beyond point-to-point communication, multi-agent systems benefit from higher-level **coordination protocols** —structured interaction patterns that enable collective decision-making and problemsolving.

## **23.6.1 Contract Net Protocol**

The **Contract Net Protocol (CNP)** [374] is a classic multi-agent coordination mechanism adapted for LLM-based systems:

1. **Announcement** : The manager agent broadcasts a task announcement to all potential contractor agents, including task requirements and evaluation criteria.

2. **Bidding** : Contractor agents evaluate the task against their capabilities and submit bids containing estimated completion time, confidence, and resource requirements.

3. **Award** : The manager selects the winning bid (or multiple bids for parallel subtasks) and awards the contract.

4. **Execution and Reporting** : The contractor executes the task and reports results back to the manager.

## **Contract Net Protocol Implementation**

```
importdataclasses
classContractNetManager :
"""ImplementstheContractNetProtocolfortaskallocation."""
asyncdefallocate_task(self ,task:Task ,
candidate_agents :list[AgentCard ])->AgentCard:
#Phase1:Announcetasktoallcandidates
announcement={
"type":"task -announcement",
"task":dataclasses.asdict(task),
"deadline":(datetime.now(timezone.utc)+timedelta(seconds =10)).
isoformat (),
" evaluationCriteria ":["confidence"," estimatedTime ","cost"]
}
#Phase2:Collectbids
bids=awaitasyncio.gather (*[
self._request_bid(agent ,announcement )
foragentincandidate_agents
],return_exceptions =True)
valid_bids=[(agent ,bid)foragent ,bidinzip(candidate_agents ,bids
)
ifnotisinstance(bid ,Exception)andbidisnotNone]
ifnotvalid_bids:
raiseRuntimeError(f"Noagentsbidontask{task.id}")
#Phase3:Awardtobestbidder(highestconfidence ,lowesttime)
defscore_bid(agent_bid):
_,bid=agent_bid
```



```
returnbid["confidence"]-0.1*bid[" estimatedSeconds "]
winner_agent ,winning_bid=max(valid_bids ,key=score_bid)
#Notifywinnerandlosers
awaitself. _award_contract (winner_agent ,task)
awaitasyncio.gather (*[
self._reject_bid(agent ,task.id)
foragent ,_invalid_bidsifagent!=winner_agent
])
returnwinner_agent
asyncdef_request_bid(self ,agent:AgentCard ,
announcement :dict)->dict|None:
"""Askanagenttobidonatask."""
try:
result=awaitself.client.send_task(
agent_url=agent.url ,
message ={"role":"user",
"parts":[{"type":"data","data":announcement }]}
)
returnresult.artifacts [0]. parts [0]["data"]
exceptException:
returnNone
```

## **23.6.2 Blackboard Systems**

A **blackboard system** [321] provides a shared workspace (the “blackboard”) where agents post partial solutions, observations, and hypotheses. Other agents monitor the blackboard and contribute when they can add value—an _opportunistic_ problem-solving approach.

Blackboard systems are well-suited to problems where the solution path is not known in advance and different agents may contribute at different stages—such as scientific hypothesis generation, complex debugging, or multi-source intelligence analysis.

## **23.6.3 Consensus Protocols**

When multiple agents must agree on a decision (e.g., which plan to execute, whether a result is correct), **consensus protocols** provide structured voting mechanisms:

Simple Majority Voting

Each agent votes; the option with _>_ 50% of votes wins. Fast but vulnerable to correlated errors if agents share the same base model.

Weighted Voting

Votes are weighted by agent confidence or historical accuracy. More robust but requires calibrated confidence estimates.

Quorum-Based

A decision requires agreement from at least _k_ of _n_ agents. Provides fault tolerance: up to _n − k_ agents can fail or disagree without blocking.

Delphi Method

Agents vote, see anonymized results, revise their votes, and repeat until convergence. Reduces anchoring bias and encourages genuine deliberation.

```
asyncdefquorum_vote(agents:list[AgentCard],question:str ,
options:list[str],quorum:int)->str|None:
"""Runaquorumvoteacrossagents.ReturnswinningoptionorNone."""
votes=awaitasyncio.gather (*[
ask_agent_to_vote (agent ,question ,options)
foragentinagents
])
```



```
counts:dict[str ,int]={}
forvoteinvotes:
ifvoteinoptions:
counts[vote]=counts.get(vote ,0)+1
#Returnfirstoptionthatreachesquorum
foroption ,countinsorted(counts.items (),key=lambdax:-x[1]):
ifcount>=quorum:
returnoption
returnNone#Noquorumreached
```

## **23.6.4 Leader Election**

In dynamic multi-agent systems, a **leader** (orchestrator) may need to be elected at runtime—for example, when the original orchestrator fails or when agents self-organize without a pre-assigned coordinator. Classic distributed systems algorithms (Bully, Ring) can be adapted for agent networks, with agents exchanging capability scores or priority tokens to elect the most capable available agent as leader.
