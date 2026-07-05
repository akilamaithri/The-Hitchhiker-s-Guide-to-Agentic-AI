---
title: "Communication Protocols"
chapter: "Multi-Agent Systems"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "445–447"
file_path: "book/05_agentic_ai/10_multi_agent_systems/04_communication_protocols.md"
tags: []
---
## **24.4 Communication Protocols**

Effective multi-agent systems require well-defined communication protocols: agreed-upon formats, semantics, and patterns for agent-to-agent messages. (For the standardized inter-agent protocol, see Chapter 23.)

## **24.4.1 Structured Message Formats**

Messages between LLM agents should be structured to enable reliable parsing and routing. A minimal message schema:

```
frompydanticimportBaseModel ,Field
fromtypingimportLiteral ,Optional ,Dict ,Any
fromdatetimeimportdatetime ,timezone
importuuid
PerformativeType=Literal[
"inform",#Shareinformation
"request",#Requestanaction
"propose",#Proposeacourseofaction
"accept",#Acceptaproposal
"reject",#Rejectaproposal
"query",#Askaquestion
"confirm",#Confirmreceipt/completion
"failure",#Reportafailure
]
classAgentMessage(BaseModel):
message_id:str=Field( default_factory =lambda:str(uuid.uuid4 ()))
conversation_id :str#Groupsrelatedmessages
sender:str#Agentidentifier
receiver:str#Targetagent(or"broadcast ")
```



```
performative:PerformativeType
content:str#Naturallanguagecontent
metadata:Dict[str ,Any]={}#Structuredpayload
reply_to:Optional[str]=None#message_idbeingrepliedto
timestamp:datetime=Field( default_factory =lambda:datetime.now(timezone.utc)
)
defto_llm_prompt(self)->str:
"""Rendermessageasapromptfragmentforthereceivingagent."""
return(
f"[MESSAGEfrom{self.sender }]\n"
f"Type:{self.performative }\n"
f"Content:{self.content }\n"
+(f"Metadata:{self.metadata }\n"ifself.metadataelse"")
)
```

**Listing 24.3:** Agent message schema

## **24.4.2 Performative Types (FIPA-ACL Inspired)**

Drawing from the FIPA Agent Communication Language [3], modernized for LLM agents:

**Table 24.1:** FIPA-ACL-inspired performative types for LLM agent messages.

|**Performative**|**Semantics**|**Example Use**|
|---|---|---|
|`inform`|Sender believes _ϕ_ is true|Share research fndings|
|`request`|Sender wants receiver to do _α_|Delegate a sub-task|
|`propose`|Sender proposes plan _π_|Suggest an approach|
|`accept`|Receiver agrees to proposal|Confrm task assignment|
|`reject`|Receiver declines proposal|Refuse incompatible task|
|`query`|Sender wants to know _ϕ_|Ask for clarifcation|
|`confirm`|Sender confrms _ϕ_ occurred|Acknowledge completion|
|`failure`|Sender failed to achieve _α_|Report error|



## **24.4.3 Context Sharing Strategies**

A critical challenge in multi-agent communication is **context management** : how much history does each agent need? Three strategies:

- **Full history** : pass the entire conversation history to each agent. Maximally informative but expensive; context windows fill quickly.

- **Summary** : a summarizer agent condenses prior exchanges into a compact summary. Efficient but lossy; important details may be dropped.

- **Relevant excerpt** : retrieve only the most relevant prior messages using semantic search. Balances cost and informativeness; requires a retrieval mechanism.

## **Context Sharing Rule of Thumb**

Use **full history** for short conversations ( _<_ 10 turns); **summaries** for medium-length conversations; **retrieval-augmented excerpts** for long-running agent sessions. Always include the most recent _k_ messages verbatim to preserve immediate context.
