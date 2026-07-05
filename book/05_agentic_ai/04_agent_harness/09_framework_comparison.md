---
title: "Framework Comparison · Implementation: Production Agent Harness"
chapter: "Agent Harness – Context Management and Orchestration"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "353–365"
file_path: "book/05_agentic_ai/04_agent_harness/09_framework_comparison.md"
tags: []
---
## **18.9 Framework Comparison**

**Table 18.1:** Comparison of major agent orchestration frameworks.

|**Framework**|**Flex.**|**Complex.**|**Prod.**|**Multi-Agent**|**Best For**|
|---|---|---|---|---|---|
|LangChain|H|H|M|M|Rapid prototyping, chains|
|LangGraph|H|H|H|H|Complex stateful workfows|
|AutoGen|M|M|M|H|Multi-agent conversations|
|CrewAI|M|L|M|H|Role-based teams|
|OAI Assistants|L|L|H|L|Simple hosted agents|
|OpenAI Swarm|M|L|L|H|Handof patterns|
|Custom|H|H|H|H|Full control, no lock-in|



**Legend:** H = High, M = Medium, L = Low. **Flex.** = Flexibility, **Complex.** = Complexity, **Prod.** = Production-readiness.

- **LangChain** [340]1 provides a rich ecosystem of integrations but has a steep learning curve and abstractions that can obscure what is actually happening.

- **LangGraph** [337]2 adds explicit graph-based control flow to LangChain, making complex multi-step agents much more manageable.

- **AutoGen** [338]3 excels at multi-agent conversations and nested chats, with good support for human-in-the-loop patterns.

- **CrewAI** [341]4 offers a high-level, role-based abstraction (“crew of agents”) that is easy to get started with but less flexible for custom patterns.

- **OpenAI Assistants API** 5 is fully managed (no infrastructure to run) but offers limited customization and vendor lock-in.

- **OpenAI Swarm** [336]6 is a lightweight, educational framework demonstrating the handoff pattern; not production-ready.

- **Custom harness** offers maximum control and is the right choice for production systems with specific requirements, but requires significant engineering investment.

## **When to Use a Framework vs. Build Custom?**

Use a framework when: you are prototyping, your use case fits the framework’s abstractions, or you need rapid integration with many tools. Build custom when: you have strict latency/cost requirements, the framework’s abstractions leak in ways that cause bugs, you need fine-grained control over context management, or you are building a product where the agent harness is a core differentiator.



## **18.10 Implementation: Production Agent Harness**

The following is a complete, production-quality agent harness implementation demonstrating context management, tool integration, the ReAct orchestration loop, and error handling.

```
"""
production_harness .py--Aproduction -qualityagentharness.
Demonstrates:contextmanagement ,toolintegration ,
ReActloop ,errorhandling ,andobservability .
"""
from__future__importannotations
importasyncio
importhashlib
importjson
importlogging
importtime
fromdataclassesimportdataclass ,field
fromenumimportEnum
fromtypingimportAny ,Callable ,Optional
importtiktoken
fromopenaiimportAsyncOpenAI
#--Logging/Observability----------------------------------
logger=logging.getLogger("agent_harness ")
#--DataModels----------------------------------------------
classRole(str ,Enum):
SYSTEM="system"
USER="user"
ASSISTANT="assistant"
TOOL="tool"
@dataclass
classMessage:
role:Role
content:str
tool_calls:Optional[list[dict ]]=None
tool_call_id:Optional[str]=None
metadata:dict=field( default_factory =dict)
defto_api_dict(self)->dict:
d:dict={"role":self.role.value ,
"content":self.contentorNone}
ifself.tool_calls:
d["tool_calls"]=self.tool_calls
ifself.tool_call_id:
d["tool_call_id"]=self. tool_call_id
returnd
@dataclass
classToolDefinition:
name:str
description:str
parameters:dict
handler:Callable
requires_approval :bool=False
defto_api_dict(self)->dict:
return{
"type":"function",
"function":{
"name":self.name ,
"description":self.description ,
```



```
"parameters":self.parameters ,
}
}
#--ContextManager------------------------------------------
classContextManager:
"""
Managesthecontextwindowwithbudgetenforcement ,
compression ,andtokencounting.
"""
BUDGET_FRACTIONS={
"system":0.10,
"memory":0.20,
"tools":0.10,
"history":0.50,
"reserved":0.10,
}
def__init__(self ,model:str ,max_tokens:int):
self.model=model
self.max_tokens=max_tokens
self.enc=tiktoken. encoding_for_model (model)
self.history:list[Message]=[]
self.system_msg:Optional[Message]=None
defcount_tokens(self ,text:str)->int:
returnlen(self.enc.encode(text))
defcount_message_tokens (self ,msg:Message)->int:
#OpenAIoverhead:4tokenspermessage+role
returnself.count_tokens(msg.contentor"")+4
deftotal_history_tokens (self)->int:
returnsum(self. count_message_tokens (m)
forminself.history)
defhistory_budget (self)->int:
returnint(self.max_tokens
*self. BUDGET_FRACTIONS ["history"])
defadd_message(self ,msg:Message)->None:
self.history.append(msg)
self._enforce_budget ()
def_enforce_budget (self)->None:
budget=self.history_budget ()
while(self. total_history_tokens ()>budget
andlen(self.history)>2):
#Dropoldestnon -pinnedmessage(index1).
#Ifithastool_calls ,alsodropthetoolresults
#thatfollowittokeeptheconversationvalid.
dropped=self.history.pop (1)
ifdropped.tool_calls:
while(len(self.history)>1
andself.history [1]. role==Role.TOOL):
self.history.pop (1)
logger.debug(
"Context:%d/%dtokensused",
self. total_history_tokens (),budget
)
defpreflight_check (self ,tool_tokens:int)->bool:
"""ReturnsTrueifwearewithinbudget."""
sys_tokens=(self. count_message_tokens (self.system_msg)
ifself.system_msgelse0)
```



```
total=(sys_tokens
+tool_tokens
+self. total_history_tokens ())
reserved=int(self.max_tokens
*self. BUDGET_FRACTIONS ["reserved"])
ok=total<=(self.max_tokens-reserved)
ifnotok:
logger.warning(
"Contextoverflow:%d>%d",
total ,self.max_tokens-reserved
)
returnok
defbuild_messages (self)->list[dict ]:
msgs=[]
ifself.system_msg:
msgs.append(self.system_msg.to_api_dict ())
msgs.extend(m.to_api_dict ()forminself.history)
returnmsgs
#--ToolExecutor--------------------------------------------
classToolExecutor:
"""
Executestoolcallswithsandboxing ,retrylogic ,
andoutputtruncation.
"""
MAX_OUTPUT_TOKENS=2000
MAX_RETRIES=3
def__init__(self ,tools:list[ ToolDefinition ],
approval_callback :Optional[Callable]=None ,
encoding:str="cl100k_base"):
self.tools={t.name:tfortintools}
self.approval=approval_callback
self.enc=tiktoken.get_encoding (encoding)
asyncdefexecute(self ,tool_name:str ,
args:dict)->str:
tool=self.tools.get(tool_name)
ifnottool:
returnf"Error:unknowntool’{tool_name}’"
#Human -in -the -loopapprovalgate
iftool. requires_approvalandself.approval:
approved=awaitself.approval(tool_name ,args)
ifnotapproved:
return"Actionrejectedbyhumanreviewer."
forattemptinrange(self.MAX_RETRIES):
try:
result=awaitasyncio.wait_for(
self._call(tool ,args),timeout =30.0
)
returnself._truncate(result)
exceptasyncio.TimeoutError :
logger.warning("Tool%stimedout(attempt%d)",
tool_name ,attempt+1)
ifattempt==self.MAX_RETRIES-1:
returnf"Error:tool’{tool_name}’timedout"
awaitasyncio.sleep (2**attempt)#backoff
exceptExceptionasexc:
logger.error("Tool%serror:%s",tool_name ,exc)
ifattempt==self.MAX_RETRIES-1:
returnf"Error:{exc}"
awaitasyncio.sleep (2**attempt)
```



```
return"Error:maxretriesexceeded"
asyncdef_call(self ,tool:ToolDefinition ,
args:dict)->str:
ifasyncio. iscoroutinefunction (tool.handler):
result=awaittool.handler (** args)
else:
result=awaitasyncio. get_running_loop (). run_in_executor (
None ,lambda:tool.handler (** args)
)
returnstr(result)
def_truncate(self ,text:str)->str:
tokens=self.enc.encode(text)
iflen(tokens)<=self. MAX_OUTPUT_TOKENS :
returntext
truncated=self.enc.decode(
tokens [: self. MAX_OUTPUT_TOKENS ]
)
returntruncated+"\n[...outputtruncated...]"
#--LoopDetector--------------------------------------------
classLoopDetector:
"""Detectsrepeatedactionswithinaslidingwindow."""
def__init__(self ,window:int=5,max_repeats:int=2):
self.window=window
self.max_repeats=max_repeats
self.action_hashes:list[str]=[]
defrecord(self ,tool_name:str ,args:dict)->bool:
"""ReturnsTrueifaloopisdetected."""
h=hashlib.md5(
f"{tool_name }:{ json.dumps(args ,sort_keys=True)}"
.encode ()
).hexdigest ()
self.action_hashes.append(h)
recent=self.action_hashes [-self.window :]
ifrecent.count(h)>=self.max_repeats:
logger.warning("Loopdetected:%scalled%dtimes",
tool_name ,recent.count(h))
returnTrue
returnFalse
#--AgentHarness--------------------------------------------
classAgentHarness:
"""
ProductionagentharnessimplementingtheReActloop
withfullcontextmanagement ,toolintegration ,
errorhandling ,andobservability .
"""
MAX_ITERATIONS=50
def__init__(
self ,
model:str ,
system_prompt:str ,
tools:list[ ToolDefinition ],
max_tokens:int=128_000 ,
approval_cb:Optional[Callable]=None ,
client:Optional[AsyncOpenAI]=None ,
):
self.model=model
self.client=clientorAsyncOpenAI ()
self.ctx_mgr=ContextManager (model ,max_tokens)
```



```
self.executor=ToolExecutor (tools ,approval_cb)
self.loop_det=LoopDetector ()
self.tools=tools
#Setsystemmessage
sys_msg=Message(Role.SYSTEM ,system_prompt )
self.ctx_mgr.system_msg=sys_msg
```

```
asyncdefrun(self ,user_input:str)->str:
"""
ExecutetheReActloopforauserrequest.
Returnsthefinalresponsestring.
"""
run_id=hashlib.md5(
f"{time.time ()}:{ user_input}".encode ()
).hexdigest () [:8]
start_ts=time.monotonic ()
logger.info("[%s]Startingrun:%s",run_id ,
user_input [:80])
#Addusermessagetocontext
self.ctx_mgr.add_message(
Message(Role.USER ,user_input)
)
tool_defs=[t.to_api_dict ()fortinself.tools]
tool_tokens=sum(
self.ctx_mgr.count_tokens (json.dumps(t))
fortintool_defs
)
foriterationinrange(self. MAX_ITERATIONS ):
#Pre -flightcontextcheck
ifnotself.ctx_mgr. preflight_check (tool_tokens):
logger.error("[%s]Contextoverflowatiter%d",
run_id ,iteration)
return("I’verunoutofcontextspace."
"Pleasestartanewconversation.")
#--LLMCall----------------------------------
messages=self.ctx_mgr. build_messages ()
try:
response=awaitself.client.chat.completions.create(
model=self.model ,
messages=messages ,
tools=tool_defsifself.toolselseNone ,
tool_choice="auto",
temperature =0.0 ,
)
exceptExceptionasexc:
logger.error("[%s]LLMcallfailed:%s",
run_id ,exc)
returnf"Iencounteredanerror:{exc}"
choice=response.choices [0]
msg=choice.message
finish=choice.finish_reason
#Storeassistantmessage
assistant_msg=Message(
role=Role.ASSISTANT ,
content=msg.contentor"",
tool_calls =([tc.model_dump ()
fortcinmsg.tool_calls]
ifmsg.tool_callselseNone),
)
```



```
self.ctx_mgr.add_message( assistant_msg )
```

```
#--Terminalcondition-------------------------
iffinish=="stop"ornotmsg.tool_calls:
elapsed=time.monotonic ()-start_ts
logger.info(
"[%s]Donein%diters ,%.2fs",
run_id ,iteration+1,elapsed
)
returnmsg.contentor"Taskcomplete."
#--ToolExecution-----------------------------
tool_results=awaitself. _execute_tool_calls (
msg.tool_calls ,run_id
)
#Checkforloops
fortcinmsg.tool_calls:
args=json.loads(tc.function.arguments)
ifself.loop_det.record(tc.function.name ,args):
return("Iseemtobestuckinaloop."
"Pleaseclarifyyourrequest.")
#Addtoolresultstocontext
fortool_call_id ,resultintool_results.items ():
self.ctx_mgr.add_message(Message(
role=Role.TOOL ,
content=result ,
tool_call_id=tool_call_id ,
))
#Maxiterationsreached
logger.warning("[%s]Maxiterationsreached",run_id)
return("Ireachedthemaximumnumberofsteps"
"withoutcompletingthetask."
"HereiswhatIfoundsofar:"
+(msg.contentor""))
asyncdef_execute_tool_calls (
self ,
tool_calls:list ,
run_id:str ,
)->dict[str ,str]:
"""Executetoolcallsinparallel."""
tasks={}
fortcintool_calls:
name=tc.function.name
try:
args=json.loads(tc.function.arguments)
exceptjson. JSONDecodeError :
args={}
logger.info("[%s]Toolcall:%s(%s)",
run_id ,name ,args)
tasks[tc.id]=self.executor.execute(name ,args)
results=awaitasyncio.gather(
*tasks.values (),return_exceptions =True
)
output={}
fortool_id ,resultinzip(tasks.keys (),results):
ifisinstance(result ,Exception):
output[tool_id]=f"Error:{result}"
else:
output[tool_id]=result
returnoutput
```



```
#--ExampleUsage--------------------------------------------
asyncdefmain ():
#Definetools
asyncdefsearch_web(query:str ,
num_results:int=5)->str:
#Inproduction:callarealsearchAPI
returnf"[Searchresultsfor’{query }’:...]"
asyncdefrun_python(code:str)->str:
#Inproduction:executeinasandboxcontainer
returnf"[Executionresultofcode:...]"
tools=[
ToolDefinition (
name="search_web",
description =(
"Searchthewebforcurrentinformation."
"Usewhentheuserasksaboutrecentevents"
"orfactsbeyondyourknowledgecutoff."
),
parameters ={
"type":"object",
"properties":{
"query":{
"type":"string",
"description":"Searchquery"
},
"num_results":{
"type":"integer",
"default":5
},
},
"required":["query"],
},
handler=search_web ,
),
ToolDefinition (
name="run_python",
description =(
"ExecutePythoncodeinasandbox."
"Useforcalculations ,dataprocessing ,"
"orgeneratingvisualizations ."
),
parameters ={
"type":"object",
"properties":{
"code":{
"type":"string",
"description":"Pythoncodetoexecute"
},
},
"required":["code"],
},
handler=run_python ,
requires_approval =True ,#Requireshumansign -off
),
]
harness=AgentHarness(
model="gpt -4o",
system_prompt =(
"Youareahelpfulresearchassistant."
"Thinkstepbystepbeforeacting."
"Alwaysciteyoursources."
),
```



```
tools=tools ,
max_tokens =128 _000 ,
)
response=awaitharness.run(
"WhatwerethekeyAIresearchbreakthroughs"
"inthefirsthalfof2025?"
)
print(response)
if__name__=="__main__":
asyncio.run(main ())
```

**Listing 18.1:** Production Agent Harness – Core Implementation

## **Key Design Decisions in the Implementation**

- **Context enforcement** happens on every `add_message` call, not just before LLM calls. This prevents silent overflow.

- **Parallel tool execution** via `asyncio.gather` reduces latency when the model requests multiple tools simultaneously.

- **Loop detection** uses content hashing over a sliding window, catching both exact repeats and near-repeats.

- **Approval gates** are per-tool, not per-run, allowing fine-grained control over which actions require human sign-off.

- **Structured logging** with a `run_id` makes it easy to trace a single agent run across distributed logs.

- **Exponential backoff** is applied at the tool level, not the LLM level, since tool failures are more common and more recoverable.

## **How Do You Test an Agent Harness?**

Testing agents is fundamentally different from testing deterministic software. Key strategies: (1) **Unit test** each component (context manager, tool executor, loop detector) in isolation with mocked dependencies. (2) **Integration test** the full harness against a mock LLM that returns scripted responses. (3) **Evaluation harness** : run the agent on a benchmark of tasks with known correct answers and measure success rate. (4) **Adversarial testing** : deliberately inject malformed tool outputs and verify graceful failure. (5) **Regression testing** : replay past production traces and verify that outputs do not regress after changes.

## **Summary**

The agent harness is the engineering foundation that transforms a language model into a capable, reliable agent. The key takeaways from this section are:

- **Context is a finite, precious resource.** Enforce budgets explicitly, count tokens with the model’s exact tokenizer, and compress history proactively.

- **Prompts are code.** Version-control them, test them, and assemble them modularly from components.

- **Tools are the agent’s actuators.** Define them precisely, sandbox their execution, and handle their outputs defensively.

- **Orchestration patterns are not one-size-fits-all.** ReAct for exploratory tasks, Plan-andExecute for structured tasks, multi-agent for complex decomposable tasks.



- **State management is a first-class concern.** Design state schemas upfront; retrofitting them is painful.

- **Errors are inevitable; graceful recovery is a feature.** Implement retry logic, loop detection, and informative failure messages.

- **Observability is not optional.** You cannot debug what you cannot see. Instrument everything from day one.

- **Production concerns compound.** Latency, cost, rate limits, and evaluation all interact. Address them systematically, not as afterthoughts.


## **Chapter 19**

## **Agent Design Patterns**

Building effective agents requires more than a powerful model and a set of tools. The _architecture_ —how the LLM is orchestrated, how tasks are decomposed, and how control flows between components— determines whether an agent is reliable, debuggable, and cost-effective. This chapter presents the canonical design patterns that have emerged from production deployments at Anthropic, OpenAI, Google, and the open-source community.

## **When to Use Agents vs. Workflows**

Not every task requires an autonomous agent. The key distinction:

- **Workflows** : Predefined control flow, LLM calls at specific steps. Predictable, testable, cheaper. Use when the task structure is known.

- **Agents** : LLM dynamically decides what to do next. Flexible, handles novel situations. Use when tasks require adaptive decision-making.

**Start with workflows.** Graduate to agents only when the task genuinely requires dynamic routing or open-ended exploration.
