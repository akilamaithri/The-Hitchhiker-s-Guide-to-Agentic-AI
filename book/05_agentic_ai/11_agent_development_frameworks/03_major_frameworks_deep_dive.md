---
title: "Major Frameworks: A Deep Dive"
chapter: "Agent Development Frameworks"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "461–474"
file_path: "book/05_agentic_ai/11_agent_development_frameworks/03_major_frameworks_deep_dive.md"
tags: []
---
## **25.3 Major Frameworks: A Deep Dive**

The agent framework ecosystem has grown rapidly, with each framework reflecting different design philosophies and target use cases. We examine the most widely adopted frameworks in depth.

## **25.3.1 LangGraph**

LangGraph [337], developed by LangChain Inc., models agent execution as a _directed graph_ where nodes represent computation steps and edges represent transitions between steps. This graph-based abstraction provides explicit control over agent flow, making it easier to reason about, test, and debug complex multi-step behaviors.

## **Core Concepts.**

- **State** : A typed dictionary (using Python’s `TypedDict` or Pydantic) that flows through the graph and is updated by each node

- **Nodes** : Python functions that receive the current state and return state updates

- **Edges** : Transitions between nodes, which can be unconditional or conditional (routing based on state)

- **Checkpointing** : Built-in persistence of graph state, enabling pause/resume and human-inthe-loop workflows

- **Subgraphs** : Composable graph components that can be nested within larger graphs



**State Management.** LangGraph’s state management is one of its most powerful features. The state schema acts as a contract between nodes, making data flow explicit and type-safe:

```
fromtypingimportTypedDict ,Annotated ,List
fromlanggraph.graph.messageimportadd_messages
classAgentState(TypedDict):
#Messagesaccumulateviatheadd_messagesreducer
messages:Annotated[List[BaseMessage],add_messages]
#Simplefieldsareoverwrittenoneachupdate
current_tool:str|None
iteration_count :int
final_answer:str|None
error:str|None
```

**Listing 25.1:** LangGraph state schema definition

**Checkpointing and Human-in-the-Loop.** LangGraph’s checkpointer saves graph state after every node execution. This enables:

- **Resumption** : Long-running agents can be paused and resumed without losing progress

- **Human approval** : The graph can pause at designated nodes and wait for human input before proceeding

- **Time travel** : Operators can replay execution from any checkpoint for debugging

**`from`** `langgraph.checkpoint.sqlite` **`import`** `SqliteSaver` **`from`** `langgraph.graph` **`import`** `StateGraph , START , END # Persistent checkpointer memory = SqliteSaver. from_conn_string ( "agent_state.db" ) # Build graph with interrupt point builder = StateGraph(AgentState) builder.add_node( "plan" , plan_node) builder.add_node( "human_review" , human_review_node ) builder.add_node( "execute" , execute_node ) builder.add_edge(START , "plan" ) builder.add_edge( "plan" , "human_review " ) builder.add_edge( "human_review" , "execute" ) builder.add_edge( "execute" , END) # Compile with checkpointer and interrupt before human_review graph = builder.` **`compile`** `( checkpointer=memory , interrupt_before =[ "human_review " ] ) # Run until interrupt config = { "configurable" : { "thread_id" : "task -001" }} result = graph.invoke ({ "messages" : [HumanMessage ( "Analyze Q3 sales" )]}, config) # Resume after human provides input graph.update_state(config , { " human_feedback " : "Approved , proceed" }) result = graph.invoke(None , config) # Resume from checkpoint` **Listing 25.2:** LangGraph checkpointing and human-in-the-loop

The following two listings combine every element above—state schemas, tool nodes, conditional routing, checkpointing, and invocation—into a complete research agent that iteratively gathers information and synthesizes a report.



```
fromtypingimportTypedDict ,Annotated ,List
fromlangchain_openaiimportChatOpenAI
fromlangchain_core .toolsimporttool
fromlangchain_core .messagesimportBaseMessage ,HumanMessage ,AIMessage
fromlanggraph.graphimportStateGraph ,START ,END
fromlanggraph.prebuiltimportToolNode
fromlanggraph.graph.messageimportadd_messages
fromlanggraph.checkpoint.sqliteimportSqliteSaver
#---ToolDefinitions---
@tool
defsearch_web(query:str)->str:
"""Searchthewebforcurrentinformationonatopic."""
returnf"Searchresultsfor:{query}"#stub;callrealAPI
@tool
defread_document(url:str)->str:
"""FetchandreadthecontentofadocumentataURL."""
returnf"Documentcontentfrom:{url}"
tools=[search_web ,read_document ]
#---StateSchema---
classResearchState(TypedDict):
messages:Annotated[List[BaseMessage],add_messages]
research_topic :str
iteration:int
status:str#"researching"|"drafting"|"done"|"error"
#---NodeFunctions---
defresearch_node(state:ResearchState )->dict:
"""LLMdecideswhattosearchnextorsignalscompletion."""
llm=ChatOpenAI(model="gpt -4o").bind_tools(tools)
response=llm.invoke(state["messages"])
return{"messages":[response],"iteration":state["iteration"]+1}
defshould_continue (state:ResearchState )->str:
"""Route:toolcalls->executetools;nocalls->synthesize."""
last=state["messages"][-1]
ifhasattr(last ,"tool_calls")andlast.tool_calls:
return"tools"
ifstate["iteration"]>=10:
return"error"
return"synthesize"
defsynthesize_node (state:ResearchState )->dict:
"""Producefinalreportfromaccumulatedresearch."""
llm=ChatOpenAI(model="gpt -4o")
prompt=(
f"Synthesizeacomprehensivereporton:{state[’ research_topic ’]}\n"
"Useallsearchresultsanddocumentsgatheredabove."
)
response=llm.invoke(
state["messages"]+[HumanMessage(content=prompt)]
)
return{"messages":[response],"status":"done"}
deferror_node(state:ResearchState )->dict:
return{"status":"error","messages":[
AIMessage(content="Researchexceededmaximumiterations.")
]}
```

**Listing 25.3:** Research agent – state, tools, and node functions

```
#---GraphConstruction
```

```
---
```



```
tool_node=ToolNode(tools)
builder=StateGraph(ResearchState )
builder.add_node("research",research_node )
builder.add_node("tools",tool_node)
builder.add_node("synthesize",synthesize_node )
builder.add_node("error",error_node)
builder.add_edge(START ,"research")
builder. add_conditional_edges (
"research",should_continue ,
{"tools":"tools","synthesize":"synthesize","error":"error"}
)
builder.add_edge("tools","research")#loopbackaftertoolexecution
builder.add_edge("synthesize",END)
builder.add_edge("error",END)
#Compilewithpersistenceforconversationmemory
withSqliteSaver. from_conn_string (":memory:")ascheckpointer :
graph=builder.compile(checkpointer= checkpointer)
#---Invoke---
result=graph.invoke(
{"messages":[HumanMessage(content="ResearchrecentadvancesinRLHF")],
" research_topic":"RecentadvancesinRLHF",
"iteration":0,"status":"researching"},
config ={"configurable":{"thread_id":"research -1"}}
)
```

**Listing 25.4:** Research agent – graph construction and invocation

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 25.2:** LangGraph execution graph for the research agent. Conditional edges implement the tool-use loop and error handling.

## **25.3.2 AutoGen (Microsoft)**

AutoGen [338], developed by Microsoft Research, takes a fundamentally different approach: it models agents as _conversable entities_ that communicate through structured message passing. Rather than a single agent loop, AutoGen enables multi-agent conversations where specialized agents collaborate to solve complex tasks.

**Conversable Agents.** Every AutoGen agent is a `ConversableAgent` with:

- A **system message** defining its role and capabilities

- A **human input mode** controlling when it solicits human input ( `ALWAYS` , `NEVER` , `TERMINATE` )

- A **code execution config** specifying whether and how it can run code

- A **function map** of callable tools

**Group Chat Patterns.** AutoGen’s `GroupChat` enables multiple agents to collaborate in a shared conversation. A `GroupChatManager` orchestrates turn-taking, either through round-robin, LLM-based speaker selection, or custom routing logic.



```
importautogen
config_list=[{"model":"gpt -4o","api_key":os.environ[" OPENAI_API_KEY "]}]
llm_config={"config_list":config_list ,"temperature":0}
#Specializedagents
planner=autogen.AssistantAgent (
name="Planner",
system_message ="""Youareastrategicplanner.Breakcomplextasksinto
clearsubtasksandassignthemtotheappropriatespecialistagents.
Alwaysendyourmessagewithaclearactionitemforanotheragent.""",
llm_config=llm_config ,
)
coder=autogen. AssistantAgent(
name="Coder",
system_message ="""YouareanexpertPythonprogrammer.Writeclean ,
well -documentedcode.Alwaystestyourcodebeforepresentingit.""",
llm_config=llm_config ,
code_execution_config ={"work_dir":"coding","use_docker":True},
)
critic=autogen.AssistantAgent (
name="Critic",
system_message ="""Youreviewcodeandplansforcorrectness ,efficiency ,
andsecurity.Providespecific ,actionablefeedback.""",
llm_config=llm_config ,
)
user_proxy=autogen. UserProxyAgent (
name="UserProxy",
human_input_mode ="TERMINATE",
max_consecutive_auto_reply =10,
is_termination_msg =lambdax:" TASK_COMPLETE "inx.get("content",""),
code_execution_config ={"work_dir":"output","use_docker":False},
)
#GroupchatwithLLM -basedspeakerselection
groupchat=autogen.GroupChat(
agents =[ user_proxy ,planner ,coder ,critic],
messages =[],
max_round =20,
speaker_selection_method ="auto",
)
manager=autogen. GroupChatManager (groupchat=groupchat ,llm_config=llm_config)
#Initiatetheconversation
user_proxy.initiate_chat(
manager ,
message="AnalyzetheCSVdatasetin’sales_data.csv’andgenerateasummary
reportwithvisualizations ."
)
```

**Listing 25.5:** AutoGen multi-agent group chat

**Code Execution Agents.** AutoGen’s code execution capability is a distinguishing feature. The `UserProxyAgent` can execute Python and shell code in a sandboxed environment (Docker container or local process), enabling agents to iteratively write, test, and fix code.

## **AutoGen Security Considerations**

Code execution agents can run arbitrary code. Always use Docker isolation in production environments. Configure `code_execution_config` with `"use_docker": True` and restrict network access. Never run AutoGen code execution agents with elevated privileges.



## **25.3.3 CrewAI**

CrewAI [341] introduces a _role-based_ paradigm for multi-agent systems, drawing inspiration from organizational management. Agents are defined by their professional roles, goals, and backstories—a design choice that leverages the LLM’s understanding of human organizational structures.

## **Core Abstractions.**

- **Agent** : Defined by `role` , `goal` , `backstory` , and available `tools`

- **Task** : A specific assignment with a `description` , `expected_output` , and assigned `agent`

- **Crew** : A collection of agents and tasks with an execution `process` (sequential or hierarchical)

- **Process** : Execution strategy— `sequential` (tasks run in order) or `hierarchical` (a manager agent delegates)

```
fromcrewaiimportAgent ,Task ,Crew ,Process
fromcrewai_toolsimportSerperDevTool ,WebsiteSearchTool
search_tool=SerperDevTool ()
web_tool=WebsiteSearchTool ()
#Defineagentswithrichroledescriptions
researcher=Agent(
role="SeniorResearchAnalyst",
goal="Uncovercutting -edgedevelopmentsinAIandprovide"
"comprehensive ,accurateresearchsummaries",
backstory="""Youareaseasonedresearchanalystwith15yearsof
experienceintechnologyresearch.Youhaveatalentforfinding
obscurebuthighlyrelevantinformationandsynthesizingitinto
clear ,actionableinsights.""",
tools =[ search_tool ,web_tool],
verbose=True ,
allow_delegation =False ,
)
writer=Agent(
role="TechContentStrategist",
goal="Craftcompelling ,technicallyaccuratecontentthat"
"engagesbothtechnicalandnon -technicalaudiences",
backstory="""Youarearenownedcontentstrategistknownfor
translatingcomplextechnicalconceptsintoengagingnarratives.
Yourwritinghasappearedinmajortechpublications .""",
tools =[ web_tool],
verbose=True ,
allow_delegation =True ,
)
#Definetaskswithclearexpectedoutputs
research_task=Task(
description="""Conductcomprehensiveresearchon{topic }.
Identifykeytrends ,majorplayers ,recentbreakthroughs ,
andpotentialfuturedirections.Focusondevelopmentsfrom
thepast6months.""",
expected_output ="""Adetailedresearchreportwith:
-Executivesummary(200words)
-Keyfindings(5-7bulletpoints)
-Detailedanalysis(500words)
-Sourcesandcitations""",
agent=researcher ,
)
```

```
writing_task=Task(
```



```
description="""Usingtheresearchprovided ,writeacompelling
blogpostabout{topic}foratechnicalaudience.""",
expected_output ="""Apolishedblogpost(800 -1000words)with:
-Engagingheadline
-Introductionhook
-3-4mainsectionswithsubheadings
-Conclusionwithcalltoaction""",
agent=writer ,
context =[ research_task],#Dependsonresearchoutput
)
#Assemblethecrew
crew=Crew(
agents =[ researcher ,writer],
tasks =[ research_task ,writing_task],
process=Process.sequential ,
verbose =2,
)
result=crew.kickoff(inputs ={"topic":" ReinforcementLearningforLLMs"})
```

**Listing 25.6:** CrewAI role-based agent team

**Hierarchical Process.** In hierarchical mode, CrewAI automatically creates a manager agent that delegates tasks to worker agents based on their roles and capabilities. This mirrors real organizational structures and can handle complex, interdependent workflows without explicit task ordering.

## **25.3.4 OpenAI Assistants API and Agents SDK**

OpenAI provides two complementary offerings for agent development: the **Assistants API** , a hosted infrastructure for stateful agents, and the **Agents SDK** [395] (formerly Swarm), a lightweight Python library for multi-agent orchestration.

**Assistants API Architecture.** The Assistants API manages agent state server-side through three core objects:

- **Assistant** : A configured agent with a model, instructions, and tools

- **Thread** : A persistent conversation history associated with a user session

- **Run** : An execution of an assistant on a thread, with a lifecycle of states ( `queued` _→_ `in_progress` _→_ `requires_action` _→_ `completed` )

**Built-in Tools.** The Assistants API provides three hosted tools that require no external infrastructure:

- **Code Interpreter** : Executes Python in a sandboxed environment with file I/O

- **File Search** : Vector-store-backed retrieval over uploaded documents

- **Web Search** : Real-time web browsing (available in select models)

```
fromopenaiimportOpenAI
importtime
client=OpenAI ()
#Createapersistentassistant
assistant=client.beta.assistants.create(
name="DataAnalysisAssistant",
```



```
instructions="""Youareanexpertdataanalyst.Whengivendatafiles ,
analyzethemthoroughlyandprovideactionableinsightswith
visualizationswhereappropriate.""",
model="gpt -4o",
tools =[
{"type":" code_interpreter "},
{"type":"file_search"},
],
)
#Createathreadforausersession
thread=client.beta.threads.create ()
#Uploadadatafile
withopen("sales_data.csv","rb")asf:
file=client.files.create(file=f,purpose="assistants")
#Addamessagewiththefileattachment
client.beta.threads.messages.create(
thread_id=thread.id ,
role="user",
content="Analyzethissalesdataandidentifythetop3trends.",
attachments =[{"file_id":file.id ,"tools":[{"type":" code_interpreter "}]}] ,
)
#Createandpollarun
run=client.beta.threads.runs. create_and_poll (
thread_id=thread.id ,
assistant_id=assistant.id ,
)
ifrun.status=="completed":
messages=client.beta.threads.messages.list(thread_id=thread.id)
print(messages.data [0]. content [0]. text.value)
elifrun.status==" requires_action ":
#Handlefunctiontoolcalls
tool_calls=run. required_action . submit_tool_outputs .tool_calls
outputs=[]
fortcintool_calls:
result=dispatch_tool(tc.function.name ,tc.function.arguments)
outputs.append ({"tool_call_id ":tc.id ,"output":result })
client.beta.threads.runs. submit_tool_outputs (
thread_id=thread.id ,run_id=run.id ,tool_outputs=outputs
)
```

**Listing 25.7:** OpenAI Assistants API with tool use

**OpenAI Agents SDK: Swarm Patterns.** The Agents SDK provides a lightweight framework for multi-agent handoffs. The key primitive is the _handoff_ : an agent can transfer control to another agent, passing along context. This enables modular agent architectures where specialized agents handle specific subtasks.

```
fromagentsimportAgent ,Runner ,RunConfig ,handoff ,InputGuardrail ,
GuardrailFunctionOutput
frompydanticimportBaseModel
#Inputvalidationguardrail
classSafetyCheck(BaseModel):
is_safe:bool
reason:str
asyncdefsafety_guardrail (ctx ,agent ,input_data):
result=awaitRunner.run(
Agent(
name="SafetyChecker",
```



```
instructions="Checkiftherequestissafeandappropriate.",
output_type=SafetyCheck ,
),
input_data ,
)
returnGuardrailFunctionOutput (
output_info=result.final_output ,
tripwire_triggered =notresult. final_output.is_safe ,
)
#Specializedagents
billing_agent=Agent(
name=" BillingAgent",
instructions="Handlebillinginquiries ,refunds ,andpaymentissues.",
tools =[ lookup_invoice ,process_refund ],
)
technical_agent=Agent(
name=" TechnicalAgent ",
instructions="Resolvetechnicalissuesandbugs.",
tools =[ check_system_status ,create_ticket ],
)
#Triageagentwithhandoffs
triage_agent=Agent(
name="TriageAgent",
instructions="""Classifycustomerrequestsandroutetotheappropriate
specialist.Usehandoffstotransfertobillingortechnicalagents.""",
handoffs =[
handoff(billing_agent ,tool_name_override =" transfer_to_billing "),
handoff(technical_agent ,tool_name_override =" transfer_to_technical "),
],
input_guardrails =[ InputGuardrail ( guardrail_function = safety_guardrail )],
)
#Runwithtracingenabled
result=awaitRunner.run(
triage_agent ,
"Iwaschargedtwiceformysubscriptionlastmonth.",
run_config=RunConfig( tracing_disabled =False),
)
```

**Listing 25.8:** OpenAI Agents SDK with handoffs and guardrails

## **25.3.5 DSPy**

DSPy [131] (Declarative Self-improving Python) takes a radically different approach to agent development: rather than manually engineering prompts, DSPy _compiles_ high-level program specifications into optimized prompts through automated optimization.

**Core Philosophy.** DSPy separates _what_ a module should do (its signature) from _how_ it should do it (the prompt). Optimizers then search for the best prompts and few-shot examples to maximize a metric on a development set. This makes DSPy programs more robust to model changes and eliminates the need for manual prompt tuning.

```
importdspy
#Configurethelanguagemodel
lm=dspy.LM("openai/gpt -4o",temperature =0.0)
dspy.configure(lm=lm)
#Signaturesdefineinput/outputcontracts
classGenerateAnswer(dspy.Signature):
```



```
"""Answerquestionswithfactual ,conciseresponses."""
context:list[str]=dspy.InputField(desc="Relevantpassages")
question:str=dspy.InputField ()
answer:str=dspy.OutputField(desc="Concisefactualanswer")
classAssessAnswer(dspy.Signature):
"""Assesswhetherananswerisfaithfultothecontext."""
context:list[str]=dspy.InputField ()
question:str=dspy.InputField ()
answer:str=dspy.InputField ()
faithful:bool=dspy.OutputField ()
confidence:float=dspy.OutputField(desc="Confidencescore0-1")
#Modulescomposesignaturesintoprograms
classRAGAgent(dspy.Module):
def__init__(self ,num_passages =3):
self.retrieve=dspy.Retrieve(k=num_passages )
self.generate=dspy.ChainOfThought ( GenerateAnswer )
self.assess=dspy.Predict(AssessAnswer )
defforward(self ,question:str)->dspy.Prediction:
context=self.retrieve(question).passages
prediction=self.generate(context=context ,question=question)
#Self -assessmentwithassertion
assessment=self.assess(
context=context ,
question=question ,
answer=prediction.answer ,
)
dspy.Assert(
assessment.faithful ,
"Answernotfaithfultocontext"
"(confidence:"+str(assessment.confidence)+")"
)
returnprediction
```

**Listing 25.9:** DSPy signatures and modules

**Optimizers.** DSPy’s optimizers automatically improve program performance:

```
fromdspy.telepromptimportMIPROv2
#Defineevaluationmetric
defanswer_metric(example ,prediction ,trace=None):
returnexample.answer.lower ()inprediction.answer.lower ()
#CompilewithMIPROoptimizer
optimizer=MIPROv2(
metric=answer_metric ,
auto="medium",#Controlsoptimizationbudget
)
compiled_agent=optimizer.compile(
RAGAgent (),
trainset=train_examples ,
num_candidates =30,
max_bootstrapped_demos =4,
max_labeled_demos =16,
)
#Saveoptimizedprogram
compiled_agent .save(" optimized_rag_agent .json")
```

**Listing 25.10:** DSPy optimization with MIPRO



## **When to Use DSPy**

DSPy excels when: (1) you have a clear evaluation metric, (2) you have a development dataset of 50+ examples, (3) you need to port your agent across different LLMs, or (4) manual prompt engineering has plateaued. It is less suitable for highly creative tasks where the “correct” output is subjective.

## **25.3.6 Semantic Kernel (Microsoft)**

Semantic Kernel [396] (SK) is Microsoft’s enterprise-focused agent framework, designed for integration with existing software systems and organizational workflows. It provides a _plugin architecture_ that allows developers to expose existing business logic as AI-callable functions.

**Plugin Architecture.** Plugins are collections of functions (“skills”) that the kernel can invoke. They can be defined as:

- **Native functions** : Regular Python/C# methods decorated with `@kernel_function`

- **Prompt functions** : Parameterized prompt templates stored as files

- **OpenAPI plugins** : Auto-generated from OpenAPI specifications

```
importsemantic_kernelassk
fromsemantic_kernel .functionsimportkernel_function
fromsemantic_kernel .connectors.ai.open_aiimportOpenAIChatCompletion
kernel=sk.Kernel ()
kernel.add_service( OpenAIChatCompletion (ai_model_id="gpt -4o"))
#Defineanativeplugin
classEmailPlugin:
@kernel_function (description="Sendanemailtoarecipient")
defsend_email(self ,recipient:str ,subject:str ,body:str)->str:
#Integrationwithemailservice
returnf"Emailsentto{recipient }:{subject}"
@kernel_function (description="Searchemailsbykeyword")
defsearch_emails(self ,query:str ,max_results:int=10)->str:
#IntegrationwithemailsearchAPI
returnf"Found{max_results}emailsmatching:{query}"
classCalendarPlugin:
@kernel_function (description="Scheduleameeting")
defschedule_meeting (
self ,title:str ,attendees:str ,datetime_str :str
)->str:
returnf"Meeting’{title}’scheduledfor{datetime_str }"
#Registerplugins
kernel.add_plugin(EmailPlugin (),plugin_name="Email")
kernel.add_plugin(CalendarPlugin (),plugin_name="Calendar")
#Usethefunction -callingplanner
fromsemantic_kernel .plannersimportFunctionCallingStepwisePlanner
planner=FunctionCallingStepwisePlanner (service_id="gpt -4o")
result=awaitplanner.invoke(
kernel ,
"Scheduleameetingwithalice@company .comtodiscussQ4planning"
"nextTuesdayat2pm ,thensendheraconfirmationemail."
)
print(str(result))
```



## **Listing 25.11:** Semantic Kernel plugin and planner

**Memory and Connectors.** Semantic Kernel’s memory system supports multiple backends (Azure Cognitive Search, Chroma, Pinecone, Weaviate) through a unified interface. The connector system enables integration with enterprise services including Microsoft 365, Azure DevOps, and custom REST APIs.

**Enterprise Integration Focus.** SK is particularly well-suited for enterprise deployments due to:

- Native C# support for .NET ecosystems

- Azure OpenAI integration with managed identity authentication

- Compliance-friendly architecture with audit logging

- Support for on-premises model deployments
