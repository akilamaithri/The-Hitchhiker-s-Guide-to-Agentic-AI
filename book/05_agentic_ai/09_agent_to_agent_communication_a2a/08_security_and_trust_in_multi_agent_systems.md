---
title: "Security and Trust in Multi-Agent Systems"
chapter: "Agent-to-Agent Communication (A2A)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "427–429"
file_path: "book/05_agentic_ai/09_agent_to_agent_communication_a2a/08_security_and_trust_in_multi_agent_systems.md"
tags: []
---
## **23.8 Security and Trust in Multi-Agent Systems**

Multi-agent systems introduce unique security challenges. When Agent A delegates to Agent B, which delegates to Agent C, the chain of trust must be carefully managed.

## **23.8.1 Agent Identity Verification**

Each agent must have a verifiable identity. Options include:

- **JWT tokens** [375] signed by a trusted identity provider, carrying the agent’s ID, issuer, and expiry. Verified by the receiving agent using the provider’s public key.

- **mTLS certificates** [376] issued by an internal CA, providing both authentication and transport encryption.

- **Decentralized identifiers (DIDs)** [377] for cross-organization scenarios where no single trusted authority exists.



## **23.8.2 Message Integrity and Encryption**

- All A2A communication should occur over **TLS 1.3** [378] to prevent eavesdropping and man-in-the-middle attacks.

- For sensitive payloads, **end-to-end encryption** (e.g., JWE) ensures that intermediate infrastructure (load balancers, proxies) cannot read message content.

- **Message signing** (JWS) provides non-repudiation: the receiving agent can prove that a specific message came from a specific sender.

## **23.8.3 Authorization Scopes**

Not every agent should be able to ask every other agent to do anything. OAuth 2.0 authorization scopes [379] define the boundaries:

```
#ExampleOAuth2.0scopesforaDataAgent
SCOPES={
"data:read":"Readdatafromconnecteddatabases",
"data:write":"Writeormodifydatainconnecteddatabases",
"data:export":"Exportdatatoexternalsystems",
"analysis:run":"Executestatisticalanalyses",
"analysis:schedule":"Schedulerecurringanalyses",
"admin:config":"Modifyagentconfiguration "
}
#AReportingAgentmightholdonly:data:read ,analysis:run
#AnETLpipelineagentmighthold:data:read ,data:write ,data:export
#Onlyahumanadminholds:admin:config
classA2AServer:
defverify_authorization (self ,token:str ,required_scope :str)->bool:
"""Verifythatthecallingagentholdstherequiredscope."""
claims=jwt.decode(token ,self.public_key ,algorithms =["RS256"])
granted_scopes=claims.get("scope","").split ()
ifrequired_scopenotingranted_scopes :
raisePermissionError (
f"Callerlacksrequiredscope’{ required_scope }’."
f"Granted:{ granted_scopes }"
)
returnTrue
```

## **23.8.4 Audit Trails and Accountability**

## **The Accountability Gap**

In a chain of agent delegations, it can become unclear _who_ is responsible for an action. If Agent A asks Agent B to delete a file, and Agent B does so, who is accountable? Every A2A interaction must be logged with: the calling agent’s identity, the task description, the authorization token used, the timestamp, and the outcome. This audit trail is essential for incident response, compliance, and debugging.

Every A2A server should emit structured audit logs:

```
@dataclass
classA2AAuditEvent:
timestamp:str#ISO8601
workflow_id:str#CorrelationIDforthetop -levelworkflow
span_id:str#Thistask ’sspan
parent_span_id :str#Callingtask ’sspan(fordelegationchains)
caller_agent_id :str#Verifiedidentityofthecallingagent
callee_agent_id :str#Thisagent ’sidentity
task_id:str
```



```
skill_invoked:str
authorization_scopes :list[str]
outcome:str#"completed"|"failed"|"rejected"
duration_ms:int
error_code:str|None
```
