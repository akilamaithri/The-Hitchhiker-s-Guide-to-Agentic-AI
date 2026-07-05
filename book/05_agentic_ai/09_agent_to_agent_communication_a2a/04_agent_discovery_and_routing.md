---
title: "Agent Discovery and Routing"
chapter: "Agent-to-Agent Communication (A2A)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "418–420"
file_path: "book/05_agentic_ai/09_agent_to_agent_communication_a2a/04_agent_discovery_and_routing.md"
tags: []
---
## **23.4 Agent Discovery and Routing**

Before an agent can communicate with another, it must _find_ it. Agent discovery is the process of locating agents that can handle a given task.

## **23.4.1 Agent Registries**

An **agent registry** is a directory service that indexes Agent Cards and provides search and lookup APIs. Two deployment models exist:

Centralized Registry

A single authoritative registry (e.g., an enterprise service catalog) indexes all agents. Simple to operate but creates a single point of failure and may not scale to cross-organization deployments.

Federated Registry

Multiple registries, each authoritative for a domain or organization, with cross-registry search protocols. More resilient and privacy-preserving, but requires standardized federation protocols.

## **23.4.2 Capability-Based Routing**

Rather than hardcoding agent URLs, orchestrators perform **capability-based routing** : they query the registry for agents matching required skills, then select the best match.

```
classAgentRouter:
"""Routestaskstoagentsbasedoncapabilitymatching."""
def__init__(self ,registry_url :str):
self.registry_url=registry_url
self._cache:dict[str ,list[AgentCard ]]={}
asyncdeffind_agents(self ,required_skill :str ,
tags:list[str]|None=None)->list[AgentCard ]:
"""Queryregistryforagentswiththerequiredskill."""
params={"skill":required_skill }
iftags:
params["tags"]=",".join(tags)
asyncwithhttpx.AsyncClient ()asclient:
resp=awaitclient.get(f"{self.registry_url }/ agents",params=params)
return[AgentCard (** card)forcardinresp.json ()["agents"]]
```

```
asyncdefroute(self ,task_description :str)->AgentCard:
```


_The Hitchhiker’s Guide to Agentic AI: From Foundations to Systems_

_H. Roitman_

_—_

```
"""Semanticallymatchataskdescriptiontothebestavailableagent."""
#Embedthetaskdescription
task_embedding=awaitembed( task_description )
#Fetchallregisteredagents
all_agents=awaitself.find_agents( required_skill ="*")
#Scoreeachagentbycosinesimilarityoftasktoagentdescription
scored=[]
foragentinall_agents:
agent_embedding=awaitembed(agent.description)
score=cosine_similarity (task_embedding ,agent_embedding )
scored.append ((score ,agent))
#Returnthehighest -scoringagent
scored.sort(key=lambdax:x[0],reverse=True)
returnscored [0][1]
```

## **23.4.3 Load Balancing Across Equivalent Agents**

When multiple agents offer the same capability, the router must distribute load. Common strategies:

- **Round-robin** : Distribute tasks evenly across all available agents.

- **Least-loaded** : Route to the agent with the fewest active tasks (requires health/metrics endpoints).

- **Latency-aware** : Route to the agent with the lowest recent response time.

- **Affinity-based** : Route related tasks to the same agent to exploit cached context.

## **23.4.4 Version Management and Compatibility**

Agent Cards include a `version` field. Orchestrators should specify minimum version requirements and handle graceful degradation when only older versions are available. Semantic versioning [373] ( `MAJOR.MINOR.PATCH` ) is recommended: breaking interface changes increment `MAJOR` , new capabilities increment `MINOR` .

## **Version Skew in Long-Running Systems**

In production multi-agent systems, different agents may be updated at different times, creating version skew. An orchestrator compiled against Agent Card v2.1 may encounter agents still running v1.3. Always implement backward-compatible message handling and test cross-version scenarios explicitly.
