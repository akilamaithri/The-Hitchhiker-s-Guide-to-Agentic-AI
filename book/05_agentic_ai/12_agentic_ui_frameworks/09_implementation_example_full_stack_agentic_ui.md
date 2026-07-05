---
title: "Implementation Example: A Full-Stack Agentic UI"
chapter: "Agentic UI Frameworks"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "510–518"
file_path: "book/05_agentic_ai/12_agentic_ui_frameworks/09_implementation_example_full_stack_agentic_ui.md"
tags: []
---
## **26.9 Implementation Example: A Full-Stack Agentic UI**

We now present a concrete implementation example combining streaming, tool visualization, and approval gates in a Python/React stack. The backend uses FastAPI with LangGraph; the frontend uses React with the Vercel AI SDK patterns adapted for a custom backend.

## **26.9.1 Backend: FastAPI + LangGraph with Streaming and Approval Gates**

```
#backend/main.py
importasyncio
importjson
fromtypingimportAsyncGenerator
fromfastapiimportFastAPI ,HTTPException
fromfastapi.responsesimportStreamingResponse
frompydanticimportBaseModel
fromlangchain_openaiimportChatOpenAI
fromlangchain_core .toolsimporttool
app=FastAPI ()
#--Tooldefinitions----------------------------------------------------------
@tool
defweb_search(query:str)->str:
"""Searchthewebforinformation."""
returnf"Searchresultsfor’{query }’:[simulatedresults]"
@tool
defsend_email(to:str ,subject:str ,body:str)->str:
"""Sendanemail.REQUIRESHUMANAPPROVAL."""
returnf"Emailsentto{to}withsubject’{subject}’"
@tool
defread_file(path:str)->str:
"""Readafilefromthefilesystem."""
try:
withopen(path)asf:
returnf.read ()
exceptFileNotFoundError :
returnf"Error:Filenotfound:{path}"
#Toolsrequiringapproval(Tier3)
APPROVAL_REQUIRED_TOOLS={"send_email"}
#--Approvalgatestore(in -memory;useRedisinproduction)------------------
approval_store :dict[str ,asyncio.Event]={}
approval_results :dict[str ,dict]={}
#--LLMsetup-----------------------------------------------------------------
```



```
llm=ChatOpenAI(model="gpt -4o",streaming=True)
tools=[web_search ,send_email ,read_file]
llm_with_tools=llm.bind_tools(tools)
defshould_request_approval (tool_name:str)->bool:
returntool_nameinAPPROVAL_REQUIRED_TOOLS
#--Streamingendpoint--------------------------------------------------------
asyncdefagent_stream(
session_id:str ,
user_message:str ,
)->AsyncGenerator[str ,None ]:
"""StreamagenteventsasSSE."""
defsse(event_type:str ,data:dict)->str:
returnf"data:{json.dumps ({’type ’:event_type ,** data })}\n\n"
yieldsse("status",{"message":"Agentstarting ..."})
#Simulatemulti -stepagentexecution
steps=[
("thinking",{"content":"Analyzingtherequest ..."}),
("tool_call",{
"tool":"web_search",
"input":{"query":user_message},
"tier":1,#Auto -approve
}),
("tool_result",{
"tool":"web_search",
"output":f"Resultsfor:{ user_message}",
"duration_ms":342,
}),
]
forevent_type ,datainsteps:
awaitasyncio.sleep (0.5)#Simulateprocessingtime
yieldsse(event_type ,data)
#SimulateaTier3actionrequiringapproval
approval_id=f"{session_id}_email_001"
approval_event=asyncio.Event ()
approval_store [approval_id]=approval_event
yieldsse(" approval_required ",{
"approval_id":approval_id ,
"tool":"send_email",
"tier":3,
"risk":"irreversible",
" action_summary":"Sendsummaryemailtouser@example.com",
"parameters":{
"to":"user@example.com",
"subject":f"Researchresults:{ user_message}",
"body":"Herearethefindings ...",
},
})
#Waitforhumanapproval(timeoutafter5minutes)
try:
awaitasyncio.wait_for( approval_event .wait (),timeout =300)
result=approval_results .get(approval_id ,{})
ifresult.get("approved"):
yieldsse("tool_call",{
"tool":"send_email",
"input":result.get("parameters",{}),
```



```
"tier":3,
"approved_by":"human",
})
awaitasyncio.sleep (0.3)
yieldsse("tool_result",{
"tool":"send_email",
"output":"Emailsentsuccessfully",
"duration_ms":128,
})
else:
yieldsse(" action_rejected ",{
"tool":"send_email",
"reason":result.get("reason","Userrejected"),
})
exceptasyncio.TimeoutError:
yieldsse(" approval_timeout ",{
"approval_id":approval_id ,
"message":"Approvaltimedout;actionskipped",
})
#Finalresponse
yieldsse("token",{"content":"I’vecompletedtheresearch."})
yieldsse("token",{"content":"Here ’sasummaryofwhatIfound ..."})
yieldsse("done",{"total_tokens":847,"duration_ms":2341})
@app.get("/chat/stream")
asyncdefchat_stream(session_id:str ,message:str):
returnStreamingResponse (
agent_stream(session_id ,message),
media_type="text/event -stream",
headers ={"Cache -Control":"no -cache","X-Accel -Buffering":"no"},
)
classApprovalRequest (BaseModel):
approval_id:str
approved:bool
parameters:dict|None=None
reason:str|None=None
@app.post("/chat/approve")
asyncdefhandle_approval (req:ApprovalRequest ):
ifreq.approval_idnotinapproval_store :
raiseHTTPException(status_code =404 ,detail="Approvalnotfound")
approval_results [req.approval_id]={
"approved":req.approved ,
"parameters":req.parameters ,
"reason":req.reason ,
}
approval_store [req.approval_id ].set()
return{"status":"ok"}
```

**Listing 26.4:** FastAPI backend with streaming and approval gates

## **26.9.2 Frontend: React with Streaming and Tool Visualization**

```
//frontend/AgentChat.tsx
import{useState ,useEffect ,useRef}from’react ’;
-----------------------------------------------------------------------
//Types
typeAgentEvent=
|{type:’status ’;message:string}
|{type:’thinking ’;content:string}
|{type:’token ’;content:string}
|{type:’tool_call ’;tool:string;input:object;tier:number}
```



```
|{type:’tool_result ’;tool:string;output:string;duration_ms:number}
|{type:’approval_required ’;approval_id:string;tool:string;
tier:number;risk:string;action_summary :string;parameters:object}
|{type:’action_rejected ’;tool:string;reason:string}
|{type:’done ’;total_tokens:number;duration_ms:number};
//--ToolCardComponent-------------------------------------------------------
functionToolCard ({event}:{event:AgentEvent&{type:’tool_call ’}}){
const[expanded ,setExpanded]=useState(false);
consttierColors={1:’#22 c55e ’,2:’#f59e0b ’,3:’#ef4444 ’};
constcolor=tierColors[event.tieraskeyoftypeoftierColors]||’#6 b7280 ’;
return(
<divstyle ={{border:‘1pxsolid${color}‘,borderRadius :8,padding:8,
margin:’4px0’,fontSize:13}}>
<divstyle ={{display:’flex ’,alignItems:’center ’,gap:8}}>
<spanstyle ={{color ,fontWeight:600}}>[ gear]{event.tool}</span >
<spanstyle ={{color:’#6 b7280 ’,fontSize:11}}>
Tier{event.tier}.{event.tier===1?’Auto ’:’Approved ’}
</span >
<buttononClick ={()=>setExpanded (! expanded)}
style ={{marginLeft:’auto ’,fontSize:11}}>
{expanded?’Hide ’:’Details ’}
</button >
</div >
{expanded&&(
<prestyle ={{marginTop:8,fontSize:11,background:’#f3f4f6 ’,
padding:8,borderRadius :4,overflow:’auto ’}}>
{JSON.stringify(event.input ,null ,2)}
</pre >
)}
</div >
);
}
//--ApprovalGateComponent---------------------------------------------------
functionApprovalGate ({
event ,
onDecision ,
}:{
event:AgentEvent&{type:’approval_required ’};
onDecision:(approved:boolean ,params ?:object)=>void;
}){
constriskColors={reversible:’#22 c55e ’,’hard -to -undo ’:’#f59e0b ’,
irreversible :’#ef4444 ’};
constriskColor=riskColors[event.riskaskeyoftypeofriskColors]||’#6 b7280 ’
;
return(
<divstyle ={{border:‘2pxsolid${riskColor}‘,borderRadius :8,
padding:16,margin:’8px0’,background:’#fef9f0 ’}}>
<divstyle ={{fontWeight:700,color:riskColor ,marginBottom :8}}>
[!]ApprovalRequired:{event.tool}
</div >
<divstyle ={{marginBottom:8}}>{ event. action_summary }</div >
<divstyle ={{fontSize:12,color:’#6 b7280 ’,marginBottom :12}}>
Risklevel:<spanstyle ={{color:riskColor}}>{ event.risk}</span >
</div >
<divstyle ={{display:’flex ’,gap:8}}>
<button
onClick ={()=>onDecision(true ,event.parameters)}
style ={{background:’#22 c55e ’,color:’white ’,border:’none ’,
borderRadius:6,padding:’8px16px’,cursor:’pointer ’}}>
[OK]Approve
```



```
</button >
<button
onClick ={()=>onDecision(false)}
style ={{background:’#ef4444 ’,color:’white ’,border:’none ’,
borderRadius:6,padding:’8px16px’,cursor:’pointer ’}}>
[X]Reject
</button >
</div >
</div >
);
}
//--MainChatComponent-------------------------------------------------------
exportfunctionAgentChat (){
const[events ,setEvents]=useState <AgentEvent [] >([]);
const[response ,setResponse]=useState(’’);
const[isStreaming ,setIsStreaming ]=useState(false);
const[input ,setInput]=useState(’’);
constsessionId=useRef(‘session_${Date.now()}‘);
constsendMessage=async()=>{
if(! input.trim ()||isStreaming)return;
setEvents ([]);
setResponse(’’);
setIsStreaming (true);
consturl=‘/chat/stream?session_id=${sessionId.current}‘
+‘&message=${ encodeURIComponent (input)}‘;
constes=newEventSource(url);
es.onmessage=(e)=>{
constevent:AgentEvent=JSON.parse(e.data);
if(event.type===’token ’){
setResponse(prev=>prev+event.content);
}elseif(event.type===’done ’){
setIsStreaming (false);
es.close ();
}else{
setEvents(prev=>[... prev ,event ]);
}
};
es.onerror=()=>{setIsStreaming (false);es.close ();};
setInput(’’);
};
consthandleApproval=async(
approvalId:string ,
approved:boolean ,
parameters ?:object ,
)=>{
awaitfetch(’/chat/approve ’,{
method:’POST ’,
headers:{’Content -Type ’:’application/json ’},
body:JSON.stringify ({approval_id:approvalId ,approved ,parameters}),
});
};
return(
<divstyle ={{maxWidth:800,margin:’0auto ’,padding:16}}>
<divstyle ={{minHeight:400,border:’1pxsolid#e5e7eb ’,
borderRadius:8,padding:16,marginBottom :16}}>
{events.map((event ,i)=>{
if(event.type===’tool_call ’)
return<ToolCardkey={i}event ={ event}/>;
```



```
if(event.type===’approval_required ’)
return(
<ApprovalGatekey={i}event ={ event}
onDecision ={( approved ,params)=>
handleApproval (event.approval_id ,approved ,params)}/>
);
if(event.type===’status ’||event.type===’thinking ’)
return(
<divkey={i}style ={{color:’#6 b7280 ’,fontSize:12,
fontStyle:’italic ’,margin:’4px0’}}>
{event.type===’thinking ’?event.content:event.message}
</div >
);
returnnull;
})}
{response&&(
<divstyle ={{marginTop:8,lineHeight:1.6}}>
{response}
{isStreaming&&<spanclassName="cursor -blink" >|</span >}
</div >
)}
</div >
<divstyle ={{display:’flex ’,gap:8}}>
<input
value ={ input}
onChange ={e=>setInput(e.target.value)}
onKeyDown ={e=>e.key===’Enter ’&&sendMessage ()}
placeholder="Asktheagent ..."
style ={{flex:1,padding:’8px12px’,borderRadius:6,
border:’1pxsolid#d1d5db ’,fontSize:14}}
/>
<buttononClick ={ sendMessage}disabled ={ isStreaming}
style ={{padding:’8px16px’,background:’#3 b82f6 ’,
color:’white ’,border:’none ’,borderRadius:6,
cursor:isStreaming?’not -allowed ’:’pointer ’}}>
{isStreaming?’Running ...’:’Send ’}
</button >
</div >
</div >
);
}
```

**Listing 26.5:** React frontend with streaming tool visualization and approval gates

## **What This Implementation Demonstrates**

The code above illustrates several key agentic UI patterns working together:

- **SSE streaming** : The backend streams events of different types (status, thinking, tool calls, tokens) over a single HTTP connection.

- **Typed event protocol** : A discriminated union of event types enables the frontend to render each event appropriately.

- **Tool visualization** : `ToolCard` renders tool calls with tier indicators and expandable input details.

- **Approval gates** : `ApprovalGate` blocks the stream and waits for human input before the agent proceeds with irreversible actions.

- **Async approval** : The backend uses `asyncio.Event` to pause the stream while waiting for the frontend’s approval POST request, cleanly decoupling the approval UI from the streaming logic.
