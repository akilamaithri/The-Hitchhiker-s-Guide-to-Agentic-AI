---
title: "Framework Comparison · Complete Implementation Example: Production Research Agent"
chapter: "Agent Development Frameworks"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "486–495"
file_path: "book/05_agentic_ai/11_agent_development_frameworks/08_framework_comparison.md"
tags: []
---
## **25.8 Framework Comparison**

## **Choosing the Right Framework**

The “best” framework depends on your specific requirements. Ask yourself:

- Do you need explicit control over agent flow? _→_ **LangGraph**

- Are you building a multi-agent system with code execution? _→_ **AutoGen**

- Do you want role-based agents with minimal boilerplate? _→_ **CrewAI**

- Are you building on OpenAI’s ecosystem? _→_ **Agents SDK**

- Do you want automated prompt optimization? _→_ **DSPy**

- Are you in an enterprise .NET/Azure environment? _→_ **Semantic Kernel**

## **25.9 Complete Implementation Example: Production Research Agent**

We now present a complete, production-ready research agent built with LangGraph, demonstrating tool definition, state schema, graph construction, error handling, and deployment configuration.

## **Production Research Agent Architecture**

This example implements a research agent that: (1) accepts a research topic, (2) searches the web for relevant sources, (3) reads and synthesizes key documents, (4) writes a structured report, and (5) handles errors gracefully with retry logic. The agent uses checkpointing for resumability and structured logging for observability.

```
#===tools.py===
importhttpx
importjson
importos
importuuid
fromdatetimeimportdatetime ,timezone
fromurllib.parseimporturlparse
fromlangchain_core .toolsimporttool
fromtenacityimportretry ,stop_after_attempt ,wait_exponential
fromutilsimportextract_text#HTML->plaintexthelper(e.g.,BeautifulSoup )
fromdatabaseimportdb#applicationdatabaseconnection
@tool
@retry(stop= stop_after_attempt (3),wait= wait_exponential (min=1,max =10))
defsearch_web(query:str ,num_results:int=5)->str:
```



```
"""Searchthewebforinformation.ReturnsJSONlistofresults."""
ifnotquery.strip ():
raiseValueError("Searchquerycannotbeempty")
response=httpx.get(
"https :// api.search.example.com/search",
params ={"q":query ,"n":num_results},
headers ={"Authorization":f"Bearer{os.environ[’ SEARCH_API_KEY ’]}"},
timeout =10.0 ,
)
response. raise_for_status ()
results=response.json ()["results"]
returnjson.dumps ([{"title":r["title"],"url":r["url"],
"snippet":r["snippet"]}forrinresults ])
@tool
@retry(stop= stop_after_attempt (2),wait= wait_exponential (min=1,max =5))
deffetch_document (url:str ,max_chars:int=5000)->str:
"""FetchandextracttextcontentfromaURL."""
allowed_domains=os.environ.get(" ALLOWED_DOMAINS ","").split(",")
domain=urlparse(url).netloc
ifallowed_domains [0]anddomainnotinallowed_domains :
raisePermissionError (f"Domain{domain}notinallowedlist")
response=httpx.get(url ,timeout =15.0 ,follow_redirects =True)
response. raise_for_status ()
returnextract_text(response.text)[: max_chars]
@tool
defsave_report(title:str ,summary:str ,sections:list[dict ])->str:
"""Saveastructuredresearchreporttothedatabase."""
report_id=str(uuid.uuid4 ())
db.reports.insert_one ({
"id":report_id ,"title":title ,
"summary":summary ,"sections":sections ,
"created_at":datetime.now(timezone.utc).isoformat (),
})
returnjson.dumps ({"report_id":report_id ,"status":"saved"})
TOOLS=[search_web ,fetch_document ,save_report]
```

**Listing 25.22:** Complete production research agent: tools and state

```
#===agent.py===
importjson
fromtypingimportTypedDict ,Annotated ,List ,Literal
fromlanggraph.graph.messageimportadd_messages
fromlanggraph.prebuiltimportToolNode
fromlangchain_openaiimportChatOpenAI
fromlangchain_core .messagesimportBaseMessage ,HumanMessage ,SystemMessage ,
AIMessage
fromtoolsimportTOOLS
SYSTEM_PROMPT="""Youareaprofessionalresearchanalyst.Yourtaskisto:
1.Searchforrelevantinformationonthegiventopic
2.Readandanalyzekeysources(aimfor3-5sources)
3.Synthesizefindingsintoastructuredreportusingsave_report
Guidelines:
-Alwaysverifyinformationacrossmultiplesources
-Citeyoursourcesinthereport
-Ifatoolfails ,tryanalternativeapproach
-Completethetaskinatmost15toolcalls
-Usesave_reportexactlyoncewhenyouhavesufficientinformation"""
classResearchState(TypedDict):
messages:Annotated[List[BaseMessage],add_messages]
topic:str
```



```
sources_found:List[str]
sources_read:List[str]
report_id:str|None
error_count:int
tool_call_count :int
status:Literal["researching","done","failed"]
tool_executor=ToolNode(TOOLS)
defresearch_node(state:ResearchState )->dict:
"""MainLLMreasoningnode."""
llm=ChatOpenAI(model="gpt -4o",temperature =0).bind_tools(TOOLS)
messages=[SystemMessage(content= SYSTEM_PROMPT )]+state["messages"]
response=llm.invoke(messages)
return{"messages":[response ]}
deftool_node_with_error_handling (state:ResearchState )->dict:
"""Executetoolcallswitherrorhandlingandstateupdates."""
try:
result=tool_executor.invoke(state)
return{
**result ,
" tool_call_count ":state[" tool_call_count "]+len(
state["messages"][ -1]. tool_calls
),
}
exceptExceptionase:
#ReturnanAIMessagesignalingtheerrorsotheLLMcanadapt
error_msg=AIMessage(content=f"Toolexecutionfailed:{e}.Trya
differentapproach.")
return{
"messages":[error_msg],
"error_count":state["error_count"]+1,
}
defcheck_completion (state:ResearchState )->dict:
"""Checkifthereporthasbeensavedandupdatestatus."""
formsginstate["messages"][ -5:]:
content=getattr(msg ,"content","")
if"report_id"incontent:
try:
data=json.loads(content)
return{"status":"done","report_id":data["report_id"]}
except(json.JSONDecodeError ,KeyError):
pass
return{}
defroute_after_llm (state:ResearchState )->str:
"""DeterminenextstepafterLLMresponse."""
ifstate["error_count"]>=5orstate[" tool_call_count "]>=15:
return"fail"
last_message=state["messages"][ -1]
ifhasattr(last_message ,"tool_calls")andlast_message .tool_calls:
return"tools"
iflen(state["messages"])>30:
return"fail"
return"research"#LLMneedstocontinuereasoning
deffail_node(state:ResearchState )->dict:
return{"status":"failed"}
```

**Listing 25.23:** Complete production research agent: state and nodes

```
#===graph.py===
fromlanggraph.graphimportStateGraph ,START ,END
fromlanggraph.graph.stateimportCompiledStateGraph
```



```
fromlanggraph.checkpoint.postgres.aioimportAsyncPostgresSaver
```

```
asyncdefbuild_graph(db_url:str)->CompiledStateGraph :
"""Buildandcompiletheresearchagentgraph."""
checkpointer=AsyncPostgresSaver . from_conn_string (db_url)
awaitcheckpointer.setup ()#Createtablesifneeded
builder=StateGraph(ResearchState )
#Addnodes
builder.add_node("research",research_node )
builder.add_node("tools",tool_node_with_error_handling )
builder.add_node("check",check_completion )
builder.add_node("fail",fail_node)
#Defineedges
builder.add_edge(START ,"research")
builder. add_conditional_edges (
"research",
route_after_llm ,
{"tools":"tools","research":"research","fail":"fail"}
)
builder.add_edge("tools","check")
builder. add_conditional_edges (
"check",
lambdas:"end"ifs["status"]=="done"else"research",
{"end":END ,"research":"research"}
)
builder.add_edge("fail",END)
```

```
returnbuilder.compile(checkpointer =checkpointer )
```

```
#===deployment.py===
importos
importuuid
fromcontextlibimportasynccontextmanager
fromfastapiimportFastAPI ,BackgroundTasks ,HTTPException
frompydanticimportBaseModel
fromlangchain_core .messagesimportHumanMessage
graph:CompiledStateGraph=None#Initializedatstartup
```

```
@asynccontextmanager
asyncdeflifespan(app:FastAPI):
globalgraph
graph=awaitbuild_graph(os.environ[" DATABASE_URL"])
yield
```

```
app=FastAPI(title="ResearchAgentAPI",lifespan=lifespan)
```

```
classResearchRequest (BaseModel):
topic:str
user_id:str
classResearchResponse (BaseModel):
task_id:str
status:str
@app.post("/research",response_model = ResearchResponse )
asyncdefstart_research(request:ResearchRequest ,background_tasks :
BackgroundTasks ):
task_id=str(uuid.uuid4 ())
config={"configurable":{"thread_id":task_id ,"user_id":request.user_id }}
initial_state={
"messages":[HumanMessage(content=f"Researchtopic:{request.topic}")],
"topic":request.topic ,
```



```
" sources_found":[],"sources_read":[],
"report_id":None ,"error_count":0,
" tool_call_count ":0,"status":"researching",
}
background_tasks .add_task(graph.ainvoke ,initial_state ,config)
returnResearchResponse (task_id=task_id ,status="started")
```

```
@app.get("/research /{ task_id}")
asyncdefget_research_status (task_id:str):
config={"configurable":{"thread_id":task_id }}
state=awaitgraph.aget_state(config)
ifstateisNone:
raiseHTTPException(status_code =404 ,detail="Tasknotfound")
return{
"task_id":task_id ,
"status":state.values.get("status","unknown"),
"report_id":state.values.get("report_id"),
"tool_calls":state.values.get(" tool_call_count ",0),
"error_count":state.values.get("error_count",0),
}
```

**Listing 25.24:** Complete production research agent: graph and deployment

```
#===Dockerfile===
#FROMpython :3.11 - slim
#WORKDIR/app
#COPYrequirements.txt.
#RUNpipinstall--no -cache -dir-rrequirements.txt
#COPY..
#CMD[" uvicorn","deployment:app","--host","0.0.0.0" ,"--port","8000"]
#===kubernetes/deployment.yaml(asPythondictforillustration)===
k8s_deployment={
"apiVersion":"apps/v1",
"kind":"Deployment",
"metadata":{"name":"research -agent","namespace":"agents"},
"spec":{
"replicas":3,
"selector":{"matchLabels":{"app":"research -agent"}},
"template":{
"metadata":{"labels":{"app":"research -agent"}},
"spec":{
"containers":[{
"name":"agent",
"image":"myregistry/research -agent:latest",
"ports":[{"containerPort ":8000}] ,
"resources":{
"requests":{"memory":"512Mi","cpu":"250m"},
"limits":{"memory":"2Gi","cpu":"1000m"},
},
"env":[
{"name":" DATABASE_URL","valueFrom":{
"secretKeyRef":{"name":"agent -secrets","key":"db -
url"}}},
{"name":" OPENAI_API_KEY ","valueFrom":{
"secretKeyRef":{"name":"agent -secrets","key":"
openai -key"}}},
],
"livenessProbe ":{"httpGet":{"path":"/health","port":
8000} ,
" initialDelaySeconds ":30," periodSeconds ":
10},
" readinessProbe ":{"httpGet":{"path":"/ready","port":
8000} ,
" initialDelaySeconds ":10," periodSeconds ":
5},
```



```
}]
}
}
}
}
#HorizontalPodAutoscalerscalesonqueuedepthmetric
hpa_config={
"apiVersion":"autoscaling/v2",
"kind":" HorizontalPodAutoscaler ",
"metadata":{"name":"research -agent -hpa","namespace":"agents"},
"spec":{
" scaleTargetRef":{
"apiVersion":"apps/v1",
"kind":"Deployment",
"name":"research -agent",
},
"minReplicas":2,
"maxReplicas":20,
"metrics":[{
"type":"External",
"external":{
"metric":{"name":" agent_task_queue_depth "},
"target":{"type":"AverageValue"," averageValue":"10"},
}
}]
}
}
```

**Listing 25.25:** Deployment configuration: Docker and Kubernetes

## **Production Checklist**

Before deploying an agent to production, verify:

- All tools have retry logic and error handling

- Maximum iteration limits are enforced

- Sensitive data is not logged in traces

- Rate limiting is configured per tenant

- Checkpointing is enabled for long-running tasks

- Behavioral tests pass (no harmful outputs)

- Cost and latency bounds are validated

- Rollback procedure is documented and tested

- On-call runbook covers common failure modes
