---
title: "Observability and Debugging"
chapter: "Agent Development Frameworks"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "481–483"
file_path: "book/05_agentic_ai/11_agent_development_frameworks/06_observability_and_debugging.md"
tags: []
---
## **25.6 Observability and Debugging**

Production agent systems require comprehensive observability to diagnose failures, optimize performance, and ensure compliance.

## **The Three Pillars of Agent Observability**

1. **Traces** : Complete execution records of every LLM call, tool invocation, and state transition

2. **Metrics** : Aggregated statistics on cost, latency, success rate, and tool usage

3. **Logs** : Structured event logs for debugging and audit trails

## **25.6.1 Tracing Agent Execution**

Modern agent observability platforms provide distributed tracing adapted for LLM workloads:

- **LangSmith** 16: Deep integration with LangChain/LangGraph; captures full prompt/response pairs, token counts, and latency at every step

- **Arize Phoenix** 17: Open-source observability with LLM-specific metrics (hallucination detection, relevance scoring)

- **Braintrust** 18: Evaluation-focused platform with A/B testing and prompt versioning

- **Weights & Biases Weave** : Experiment tracking extended to agent traces

- **OpenTelemetry** 19: Standard instrumentation protocol with growing LLM support

```
fromopentelemetryimporttrace
fromopentelemetry.sdk.traceimportTracerProvider
fromopentelemetry.sdk.trace.exportimportBatchSpanProcessor
fromopentelemetry.exporter.otlp.proto.grpc. trace_exporterimportOTLPSpanExporter
#Configuretracing
provider=TracerProvider ()
provider. add_span_processor (
BatchSpanProcessor ( OTLPSpanExporter (endpoint="http :// collector :4317"))
)
trace. set_tracer_provider (provider)
tracer=trace.get_tracer("agent.tracer")
classInstrumentedAgent :
defrun(self ,task:str)->AgentResult:
withtracer. start_as_current_span ("agent.run")asspan:
span.set_attribute("agent.task",task)
span.set_attribute("agent.model",self.model)
```



```
result=self._execute(task)
span.set_attribute("agent.status",result.status)
span.set_attribute("agent.tool_calls",result. tool_call_count )
span.set_attribute("agent.tokens_used",result.tokens_used)
span.set_attribute("agent.cost_usd",result.cost_usd)
returnresult
def_call_llm(self ,messages:list)->str:
withtracer. start_as_current_span ("llm.call")asspan:
span.set_attribute("llm.model",self.model)
span.set_attribute("llm. prompt_tokens ",count_tokens (messages))
response=self.llm.invoke(messages)
span.set_attribute("llm. completion_tokens ",count_tokens ([ response ]))
returnresponse
def_call_tool(self ,tool_name:str ,args:dict)->str:
withtracer. start_as_current_span (f"tool .{ tool_name}")asspan:
span.set_attribute("tool.name",tool_name)
span.set_attribute("tool.args",json.dumps(args))
try:
result=self.tools[tool_name ](** args)
span.set_attribute ("tool.success",True)
returnresult
exceptExceptionase:
span.set_attribute ("tool.success",False)
span.set_attribute ("tool.error",str(e))
span. record_exception (e)
raise
```

**Listing 25.18:** Structured agent tracing with OpenTelemetry

## **25.6.2 Failure Categorization**

Systematic failure analysis requires a taxonomy of failure modes. Without a structured classification, engineering teams waste cycles on ad-hoc debugging—treating symptoms rather than root causes. The taxonomy below captures the six most common failure classes observed in production agent systems, along with their observable symptoms, automated detection mechanisms, and proven remediation strategies.

Each failure type has different implications for system design: _tool errors_ are infrastructure failures that require retry logic and circuit breakers; _reasoning errors_ are model-level failures that require prompt iteration; _hallucinations_ require grounding mechanisms; _infinite loops_ require hard architectural safeguards. In practice, a single user-visible failure often involves a cascade across multiple categories (e.g., a tool error triggers a reasoning error as the agent attempts to recover, which spirals into an infinite loop).

## **25.6.3 Replay and Debugging Workflows**

When a production failure occurs, the ability to replay the exact execution is invaluable:

```
fromlangsmithimportClient
fromdatetimeimportdatetime ,timezone
ls=Client ()#UsesLANGSMITH_API_KEYenvvar
#LoadafailedexecutiontracebyitsrunID
root_run=ls.read_run("run -abc123 -def456")
child_runs=list(ls.list_runs(
project_name="research -agent",
filter=f’eq(parent_run_id ,"{ root_run.id}")’,
order="asc",
```



**Table 25.1:** Agent failure taxonomy with detection and remediation strategies

**Failure Type Symptoms Detection Remediation** Tool Error Exception in tool call, Error rate monitorRetry logic, fallback tools empty result ing Reasoning Error Wrong tool selected, Trajectory analysis Prompt improvement, few-shot exincorrect arguments amples Hallucination Fabricated facts, inFact-checking, RAG, citation requirements vented tool results grounding checks Infinite Loop Repeated tool calls, Loop detection, max Hard limits, loop-breaking prompts no progress iterations Context Overflow Truncated history, Token counting Summarization, context managelost context ment Refusal Agent declines valid Output classification Prompt adjustment, guardrail tuntask ing `))` **`print`** `(f "Trace: {root_run.id} | Status: {root_run.status}" )` **`print`** `(f "Error: {root_run.error}"` **`if`** `root_run.error` **`else`** `"" )` **`print`** `(f "Total tokens: {root_run.total_tokens }\n" ) # Step through each child run (LLM call , tool call , etc.)` **`for`** `i, run` **`in enumerate`** `(child_runs):` **`print`** `(f "Step {i}: [{run.run_type }] {run.name}" )` **`print`** `(f " Input: {str(run.inputs)[:200]}" )` **`print`** `(f " Output: {str(run.outputs)[:200]}" )` **`if`** `run.error:` **`print`** `(f " ERROR: {run.error}" ) # Inspect the exact prompt that caused failure` **`if`** `run.run_type == "llm" :` **`print`** `(f " Model: {run.extra.get(’ invocation_params ’, {}).get(’model ’)} " )` **`print`** `(f " Messages: {run.inputs.get(’messages ’, []) [ -1]}" )` **`print`** `() # Re -run the failing step with a modified prompt or model` **`from`** `openai` **`import`** `OpenAI client = OpenAI () failing_run = child_runs [4] # e.g., step that errored response = client.chat.completions.create( model= "gpt -4o" , # try a stronger model messages=failing_run.inputs[ "messages" ], temperature =0, )` **`print`** `(f "Replay output: {response.choices [0]. message.content [:300]}" )`

**Listing 25.19:** Agent execution replay for debugging
