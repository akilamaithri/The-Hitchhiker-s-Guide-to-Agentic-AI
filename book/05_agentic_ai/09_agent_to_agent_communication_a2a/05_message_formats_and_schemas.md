---
title: "Message Formats and Schemas"
chapter: "Agent-to-Agent Communication (A2A)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "420–423"
file_path: "book/05_agentic_ai/09_agent_to_agent_communication_a2a/05_message_formats_and_schemas.md"
tags: []
---
## **23.5 Message Formats and Schemas**

## **23.5.1 Structured vs. Unstructured Messages**

A2A supports a spectrum from fully unstructured (plain text) to fully structured (typed JSON schemas). The right choice depends on the agents involved:

## **23.5.2 Multi-Modal Messages**

A2A messages are structured as a **role** ( `user` or `agent` ) plus a list of typed **parts** :

Modern agents increasingly work with non-text modalities. A2A’s `FilePart` supports any MIME type, enabling rich multi-modal workflows:



**Table 23.2:** Structured vs. unstructured A2A message trade-offs.

|**Message Type**<br>**Advantages**<br>**Disadvantages**|**Message Type**<br>**Advantages**<br>**Disadvantages**|
|---|---|
|Plain text<br>Flexible,<br>human-readable,<br>easy to generate<br>Hard to parse reliably, no schema validation<br>Structured JSON<br>Machine-parseable,<br>validat-<br>able, typed<br>Requires schema agreement, less fexible<br>Hybrid (text + data)<br>Human-readable<br>intent<br>+<br>machine-parseable payload<br>More complex to construct and parse||
||**Table 23.3:** A2A message part types (wire format uses `"type":`<br>`"text"|"file"|"data"`).<br>**Part Type**<br>**Fields**<br>**Use Case**<br>`TextPart`<br>`text:`<br>`string`<br>Natural language instructions, responses<br>`FilePart`<br>`mimeType`, `uri` or `bytes`<br>Documents, images, audio, code fles<br>`DataPart`<br>`data:`<br>`object`<br>Structured JSON (tool results, schemas)|



## **Multi-Modal A2A Message: Data Analysis**

```
#Amessagecombiningtextinstructionswithadatapayloadandafile
message={
"role":"user",
"parts":[
{
"type":"text",
"text":"AnalyzetheattachedCSVandtheschemabelow."
"Identifyanomaliesandproduceasummaryreport."
},
{
"type":"file",
"mimeType":"text/csv",
"uri":"https :// storage.example.com/data/sales_q3.csv"
},
{
"type":"data",
"data":{
"schema":{
"columns":["date","region","product","revenue","units"
],
"types":["date","string","string","float","int"]
},
" expectedRowCount ":15000 ,
" anomalyThreshold ":3.0#z-scorethreshold
}
}
]
}
```

## **Multi-Modal A2A Message: Image Analysis**

```
#Multi -modalmessage:text+image+structureddata
multimodal_message={
"role":"user",
"parts":[
{"type":"text",
"text":"Describewhatiswrongwiththischartandsuggestfixes."},
{"type":"file",
"mimeType":"image/png",
"bytes":base64.b64encode( chart_image_bytes ).decode ()},
{"type":"data",
"data":{
```



```
"chartType":"bar",
```

```
"dataSource":"Q3RevenuebyRegion",
"knownIssues":["y-axisdoesnotstartatzero",
"missingerrorbars"]
}}
]
}
```

## **23.5.3 Context Passing: What to Share vs. What to Keep Private**

A critical design decision in multi-agent systems is _context scoping_ : how much of the conversation history and internal state to pass to a sub-agent.

## **Context Scoping Principles**

Minimal Context

Pass only what the sub-agent needs to complete its task. Reduces token usage, latency, and the risk of leaking sensitive information.

Summarized Context

Instead of passing raw conversation history, pass a structured summary: goals, constraints, decisions made, and relevant facts.

Private State

Internal reasoning, intermediate drafts, and user PII should generally _not_ be forwarded to subagents unless explicitly required.

Correlation IDs

Always pass a `correlationId` so that sub-agent actions can be traced back to the originating workflow in logs and audit trails.

## **23.5.4 Conversation Threading and Correlation IDs**

In complex workflows, many tasks may be in flight simultaneously. **Correlation IDs** link related tasks across agents:

```
importuuid
classWorkflowContext :
"""Carriescorrelationmetadatathroughamulti -agentworkflow."""
def__init__(self ,workflow_id:str|None=None):
self.workflow_id=workflow_idorstr(uuid.uuid4 ())
self.span_id=str(uuid.uuid4 ())
self.parent_span_id :str|None=None
defchild_context(self)->" WorkflowContext ":
"""Createachildcontextforasub -task."""
child=WorkflowContext (workflow_id=self.workflow_id)
child. parent_span_id=self.span_id
returnchild
defto_metadata(self)->dict:
return{
"x-workflow -id":self.workflow_id ,
"x-span -id":self.span_id ,
"x-parent -span -id":self. parent_span_id
}
#Usage:attachtoeveryA2Atasksubmission
ctx=WorkflowContext ()
task=awaitclient.send_task(
message=message ,
metadata=ctx.to_metadata ()
```



```
)
#Sub -tasksusechildcontextsfortracing
sub_ctx=ctx.child_context ()
```
