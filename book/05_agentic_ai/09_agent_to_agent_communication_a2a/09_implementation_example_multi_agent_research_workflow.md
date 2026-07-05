---
title: "Implementation Example: Multi-Agent Research Workflow · Summary"
chapter: "Agent-to-Agent Communication (A2A)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "429–437"
file_path: "book/05_agentic_ai/09_agent_to_agent_communication_a2a/09_implementation_example_multi_agent_research_workflow.md"
tags: []
---
## **23.9 Implementation Example: Multi-Agent Research Workflow**

The following example demonstrates a complete multi-agent research workflow using A2A: an `OrchestratorAgent` decomposes a research question, delegates to specialist agents, and synthesizes their results.

```
"""
Multi -agentresearchworkflowusingA2Aprotocol.
Demonstrates:AgentCards ,A2Aclient/server ,tasklifecycle ,
multi -turninteraction ,andagenthandoffs.
"""
importasyncio
importjson
importuuid
fromcollections.abcimportAsyncIterator
fromdatetimeimportdatetime ,timedelta ,timezone
importhttpx
fromfastapiimportFastAPI ,HTTPException ,Request
fromfastapi.responsesimportStreamingResponse
frompydanticimportBaseModel ,Field
#--DataModels--------------------------------------------------------------
classPart(BaseModel):
type:str#"text"|"file"|"data"
text:str|None=None
data:dict|None=None
mimeType:str|None=None
uri:str|None=None
classMessage(BaseModel):
role:str#"user"|"agent"
parts:list[Part]
classTaskStatus(BaseModel):
state:str#submitted|working|input -required|completed|
failed
message:str|None=None
timestamp:str=Field(
default_factory =lambda:datetime.now(timezone.utc).isoformat ()
)
classArtifact(BaseModel):
parts:list[Part]
index:int=0
append:bool=False
lastChunk:bool=True
classTask(BaseModel):
id:str
status:TaskStatus
messages:list[Message]=[]
artifacts:list[Artifact]=[]
metadata:dict={}
#--A2AClient(HTTP/RESTbinding)--------------------------------------------
```



```
#Note:A2Av1.0definesthreeprotocolbindings:JSON -RPC2.0,gRPC ,and
#HTTP+JSON/REST.ThisexampleusestheRESTbindingforreadability.
classA2AClient:
"""ClientforsendingtaskstoA2A -compliantagents."""
def__init__(self ,agent_url:str ,auth_token:str):
self.agent_url=agent_url.rstrip("/")
self.headers={
"Authorization":f"Bearer{auth_token}",
"Content -Type":"application/json"
}
asyncdefget_agent_card(self)->dict:
"""Fetchtheagent ’scapabilitycard."""
asyncwithhttpx.AsyncClient ()asclient:
resp=awaitclient.get(
f"{self.agent_url }/.well -known/agent.json",
headers=self.headers
)
resp. raise_for_status ()
returnresp.json ()
asyncdefsend_task(self ,message:Message ,
task_id:str|None=None ,
metadata:dict|None=None)->Task:
"""Submitataskandreturntheinitialtaskobject."""
payload={
"id":task_idorstr(uuid.uuid4 ()),
"message":message.model_dump (),
"metadata":metadataor{}
}
asyncwithhttpx.AsyncClient ()asclient:
resp=awaitclient.post(
f"{self.agent_url }/ tasks/send",
json=payload ,
headers=self.headers ,
timeout =30.0
)
resp. raise_for_status ()
returnTask (** resp.json ())
asyncdefstream_task(self ,message:Message ,
metadata:dict|None=None)->AsyncIterator [dict ]:
"""SubmitataskandstreamSSEevents."""
payload={
"id":str(uuid.uuid4 ()),
"message":message.model_dump (),
"metadata":metadataor{}
}
asyncwithhttpx.AsyncClient ()asclient:
asyncwithclient.stream(
"POST",
f"{self.agent_url }/ tasks/ sendSubscribe ",
json=payload ,
headers ={** self.headers ,"Accept":"text/event -stream"},
timeout =300.0
)asresponse:
asyncforlineinresponse.aiter_lines ():
ifline.startswith("data:"):
event_data=json.loads(line [6:])
yieldevent_data
ifevent_data.get("final"):
break
asyncdefget_task(self ,task_id:str)->Task:
```



```
"""Pollfortaskstatus."""
asyncwithhttpx.AsyncClient ()asclient:
resp=awaitclient.get(
f"{self.agent_url }/ tasks /{ task_id}",
headers=self.headers
)
resp. raise_for_status ()
returnTask (** resp.json ())
asyncdefwait_for_completion (self ,task:Task ,
poll_interval :float=2.0)->Task:
"""Polluntiltaskreachesaterminalstate."""
terminal_states={"completed","failed","canceled"}
whiletask.status.statenotinterminal_states :
awaitasyncio.sleep(poll_interval )
task=awaitself.get_task(task.id)
returntask
#--A2AServer(FastAPI)-----------------------------------------------------
classResearchAgent:
"""
Aspecialistresearchagentthatsearchesliteratureand
summarizesfindingsonagiventopic.
"""
AGENT_CARD={
"name":"ResearchAgent",
"description":"Searchesacademicliteratureandsynthesizesresearch
findings.",
"url":"https :// research -agent.example.com/a2a",
"version":"1.0.0",
"capabilities":{
"streaming":True ,
" pushNotifications ":False ,
" stateTransitionHistory ":True
},
" authentication":{"schemes":["Bearer"]},
"skills":[{
"id":"literature -search",
"name":"LiteratureSearch",
"description":"Searchandsummarizeacademicpapersonatopic.",
"tags":["research","literature","academic","papers"],
"examples":[
"Summarizerecentpapersontransformerattentionmechanisms.",
"WhatdoestheliteraturesayaboutRLHFforcodegeneration?"
],
"inputModes":["text"],
"outputModes":["text","data"]
}]
}
def__init__(self):
self.tasks:dict[str ,Task]={}
self.app=FastAPI(title=" ResearchAgentA2AServer")
self. _register_routes ()
def_register_routes (self):
@self.app.get("/.well -known/agent.json")
asyncdefagent_card ():
returnself.AGENT_CARD
@self.app.post("/tasks/send")
asyncdefsend_task(request:Request):
body=awaitrequest.json ()
task=awaitself. _create_and_run_task (body)
```



```
returntask.model_dump ()
@self.app.post("/tasks/sendSubscribe ")
asyncdefsend_subscribe(request:Request):
body=awaitrequest.json ()
returnStreamingResponse (
self._stream_task(body),
media_type="text/event -stream"
)
@self.app.get("/tasks /{ task_id}")
asyncdefget_task(task_id:str):
iftask_idnotinself.tasks:
raiseHTTPException (status_code =404 ,detail="Tasknotfound")
returnself.tasks[task_id ]. model_dump ()
asyncdef_create_and_run_task (self ,body:dict)->Task:
task_id=body.get("id",str(uuid.uuid4 ()))
message=Message (** body["message"])
task=Task(
id=task_id ,
status=TaskStatus(state="submitted"),
messages =[ message],
metadata=body.get("metadata",{})
)
self.tasks[task_id]=task
#Runasynchronously
asyncio.create_task(self._execute_task (task_id))
returntask
asyncdef_execute_task(self ,task_id:str):
task=self.tasks[task_id]
task.status=TaskStatus(state="working")
try:
#Extracttheresearchquestionfromthemessage
question=task.messages [0]. parts [0]. text
#Simulateliteraturesearch(replacewithrealsearchtool)
awaitasyncio.sleep (1)#Simulatedlatency
findings=awaitself. _search_literature (question)
#Produceartifact
task.artifacts=[Artifact(parts =[
Part(type="text",text=findings["summary"]),
Part(type="data",data ={"papers":findings["papers"],
"query":question })
])]
task.status=TaskStatus(state="completed")
exceptExceptionase:
task.status=TaskStatus(state="failed",message=str(e))
self.tasks[task_id]=task
asyncdef_search_literature (self ,question:str)->dict:
"""Placeholder:inproduction ,callsarealsearchAPI."""
return{
"summary":f"Basedonasearchofrecentliteratureregarding"
f" ’{question}’,keyfindingsinclude:...",
"papers":[
{"title":"AttentionIsAllYouNeed","year":2017 ,
"relevance":0.95} ,
{"title":"RLHF:TrainingLanguageModelstoFollowInstructions",
```



```
"year":2022,"relevance":0.88}
]
}
asyncdef_stream_task(self ,body:dict)->AsyncIterator [str]:
task=awaitself. _create_and_run_task (body)
#Streamstatusupdates
yieldf"data:{json.dumps ({’id ’:task.id ,’status ’:{’state ’:’submitted
’},’final ’:False })}\n\n"
yieldf"data:{json.dumps ({’id ’:task.id ,’status ’:{’state ’:’working ’},
’final ’:False })}\n\n"
#Waitforcompletion
whiletask.status.statenotin("completed","failed","canceled"):
awaitasyncio.sleep (0.5)
task=self.tasks[task.id]
#Streamtheartifact
iftask.artifacts:
forpartintask.artifacts [0]. parts:
event={
"id":task.id ,
"artifact":{
"parts":[part.model_dump ()],
"index":0,
"append":False ,
"lastChunk":True
},
"final":False
}
yieldf"data:{json.dumps(event)}\n\n"
#Finalstatus
yieldf"data:{json.dumps ({’id ’:task.id ,’status ’:task.status.model_dump
(),’final ’:True })}\n\n"
#--Orchestrator:Multi -AgentWorkflow----------------------------------------
classResearchOrchestrator :
"""
Orchestratesamulti -agentresearchworkflow:
1.Decomposestheresearchquestionintosub -questions
2.Dispatcheseachsub -questiontoaResearchAgent
3.Synthesizesresultsintoafinalreport
"""
def__init__(self ,research_agent_url :str ,auth_token:str):
self.research_client=A2AClient(research_agent_url ,auth_token)
self.workflow_id=str(uuid.uuid4 ())
asyncdefrun(self ,research_question :str)->str:
print(f"[Orchestrator]Startingworkflow{self.workflow_id}")
print(f"[Orchestrator]Question:{ research_question }")
#Step1:Decomposeintosub -questions
sub_questions=self._decompose( research_question )
print(f"[Orchestrator]Decomposedinto{len( sub_questions )}sub -questions"
)
#Step2:Dispatchsub -questionsinparallel
tasks=awaitasyncio.gather (*[
self. research_client .send_task(
message=Message(role="user",parts =[ Part(type="text",text=q)]),
metadata ={"workflowId":self.workflow_id ,"subQuestion":i}
)
```



```
fori,qinenumerate( sub_questions )
])
#Step3:Waitforalltaskstocomplete
completed_tasks=awaitasyncio.gather (*[
self. research_client . wait_for_completion (task)
fortaskintasks
])
#Step4:Checkforfailures
failed=[tfortincompleted_tasksift.status.state=="failed"]
iffailed:
print(f"[Orchestrator]Warning:{len(failed)}sub -tasksfailed")
#Step5:Synthesizeresults
findings=[]
fortask ,questioninzip(completed_tasks ,sub_questions ):
iftask.status.state=="completed"andtask.artifacts:
summary=task.artifacts [0]. parts [0]. text
findings.append(f"###{question }\n{summary}")
report=self._synthesize(research_question ,findings)
print(f"[Orchestrator]Workflowcomplete.Report:{len(report)}chars")
returnreport
def_decompose(self ,question:str)->list[str]:
"""Decomposeacomplexquestionintofocusedsub -questions."""
#Inproduction:useanLLMtodecompose
return[
f"Whatarethefoundationalmethodsfor:{question }?",
f"Whatarethemostrecentadvancesin:{question }?",
f"Whataretheopenchallengesandlimitationsin:{question }?"
]
def_synthesize(self ,question:str ,findings:list[str])->str:
"""Synthesizesub -findingsintoacoherentreport."""
#Inproduction:useanLLMtosynthesize
sections="\n\n".join(findings)
returnf"#ResearchReport:{question }\n\n{sections}"
#--EntryPoint---------------------------------------------------------------
asyncdefmain ():
orchestrator=ResearchOrchestrator (
research_agent_url ="https :// research -agent.example.com/a2a",
auth_token=" eyJhbGciOiJSUzI1NiJ9 ..."
)
report=awaitorchestrator.run(
" Reinforcementlearningfromhumanfeedbackforlargelanguagemodels"
)
print(report)
if__name__=="__main__":
asyncio.run(main ())
```

## **23.10 Summary**

## **Key Takeaways: Agent-to-Agent Communication**

> 1. **A2A enables specialization at scale** : By routing tasks to specialist agents, multiagent systems achieve depth and breadth simultaneously. (Chapter 24 covers multi-agent architectures in depth.)



2. **Google’s A2A Protocol** provides a production-ready, open standard for interoperable agent communication, with Agent Cards, task lifecycle management, SSE streaming, and enterprise authentication.

3. **Communication patterns** range from simple request-response to complex negotiation and auction-based allocation—choose based on task complexity and latency needs.

4. **A2A and MCP are complementary** : A2A connects agents to agents; MCP connects agents to tools. Most production systems use both.

5. **Security is non-negotiable** : Agent identity verification, authorization scopes, and audit trails are essential in any multi-agent deployment.

6. **Coordination protocols** (Contract Net, Blackboard, Consensus) provide structured mechanisms for collective decision-making beyond simple delegation.

7. **Observability through correlation IDs** is critical for debugging and auditing complex multi-agent workflows spanning many agents and tools.

## **Open Research Questions in A2A**

- How should agents handle _conflicting instructions_ from multiple orchestrators in a hierarchy? What conflict resolution mechanisms are most effective?

- Can agents _learn_ better routing and delegation strategies through experience, rather than relying on static capability declarations?

- How do we prevent _prompt injection attacks_ where a malicious agent manipulates a downstream agent by embedding adversarial instructions in its messages?

- What are the right _privacy boundaries_ for context passing—how much conversation history should a sub-agent see, and how do we enforce these boundaries technically?

- As agent networks grow to hundreds or thousands of agents, how do we maintain _coherent global state_ without creating bottlenecks or consistency violations?


## **Chapter 24**

## **Multi-Agent Systems**
