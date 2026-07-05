---
title: "Production Deployment Patterns"
chapter: "Agent Development Frameworks"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "483–486"
file_path: "book/05_agentic_ai/11_agent_development_frameworks/07_production_deployment_patterns.md"
tags: []
---
## **25.7 Production Deployment Patterns**

Deploying agents at scale requires careful attention to execution model, state management, and resource allocation.

## **25.7.1 Async Agent Execution**

Long-running agents should execute asynchronously to avoid blocking API connections. Celery20 is a widely-used distributed task queue for Python that handles retries, worker scaling, and result persistence:



> 🖼 [Figure: image omitted from PDF extraction]

**Figure 25.5:** Queue-based async agent deployment. Workers pull tasks from a queue and persist state independently.

```
fromceleryimportCelery
frommyagentimportResearchAgent
importredis
importtime
```

```
app=Celery("agent_tasks",broker="redis :// localhost :6379/0")
state_store=redis.Redis(host="localhost",port =6379 ,db=1)
```

```
@app.task(bind=True ,max_retries =3,default_retry_delay =60)
defrun_agent_task (self ,task_id:str ,task_input:str ,config:dict):
"""Executeanagenttaskasynchronously ."""
try:
#Updatetaskstatus
state_store.hset(f"task :{ task_id}",mapping ={
"status":"running",
"started_at":time.time (),
"worker":self.request.hostname ,
})
agent=ResearchAgent (** config)
result=agent.run(task_input)
#Storeresult
state_store.hset(f"task :{ task_id}",mapping ={
"status":"completed",
"result":result.to_json (),
"completed_at":time.time (),
"cost_usd":result.cost_usd ,
})
return{"task_id":task_id ,"status":"completed"}
exceptExceptionasexc:
state_store.hset(f"task :{ task_id}",mapping ={
"status":"failed",
"error":str(exc),
"failed_at":time.time (),
})
raiseself.retry(exc=exc)
#APIendpoint(separateFlask/FastAPIapp)
fromflaskimportFlask ,request ,jsonify
importuuid
web_app=Flask(__name__)
@web_app.route("/tasks",methods =["POST"])
defsubmit_task ():
task_id=str(uuid.uuid4 ())
task=run_agent_task .delay(
task_id=task_id ,
```



```
task_input=request.json["input"],
config=request.json.get("config",{}),
)
returnjsonify ({"task_id":task_id ,"celery_id":task.id}),202
```

**Listing 25.20:** Async agent execution with Celery

## **25.7.2 Multi-Tenant Isolation**

Production agent systems serving multiple customers require strict isolation:

- **Namespace isolation** : Each tenant’s state, memory, and tool configurations are stored in separate namespaces

- **Rate limiting** : Per-tenant rate limits on LLM calls, tool invocations, and compute time

- **Resource quotas** : Maximum concurrent agents, token budgets, and storage limits per tenant

- **Audit logging** : All agent actions are logged with tenant ID for compliance and billing

## **25.7.3 Cost Optimization Strategies**

- **Model routing** : Use smaller, cheaper models for simple subtasks (classification, extraction) and reserve large models for complex reasoning

- **Prompt caching** : OpenAI and Anthropic offer prompt caching for repeated system prompts, reducing costs by up to 90% for high-traffic agents

- **Result caching** : Cache tool results for identical inputs within a time window

- **Batching** : Batch multiple independent LLM calls when latency permits

- **Early termination** : Detect when the agent has sufficient information to answer and terminate the loop early

```
classCostOptimizedRouter :
TASK_MODEL_MAP={
" classification":"gpt -4o-mini",
"extraction":"gpt -4o-mini",
" summarization":"gpt -4o-mini",
"reasoning":"gpt -4o",
" code_generation ":"gpt -4o",
" complex_analysis ":"o1",
}
defroute(self ,task_type:str ,complexity:float)->str:
base_model=self. TASK_MODEL_MAP .get(task_type ,"gpt -4o-mini")
#Upgradetomorecapablemodelforhigh -complexitytasks
ifcomplexity>0.8andbase_model=="gpt -4o-mini":
return"gpt -4o"
returnbase_model
defestimate_cost(self ,model:str ,input_tokens :int ,output_tokens :int)->
float:
pricing={
"gpt -4o-mini":(0.15e-6,0.60e-6),
"gpt -4o":(2.50e-6,10.0e-6),
"o1":(15.0e-6,60.0e-6),
}
in_price ,out_price=pricing[model]
returninput_tokens*in_price+output_tokens*out_price
```

**Listing 25.21:** Model routing for cost optimization



## **25.7.4 Auto-Scaling Strategies**

Agent workloads are bursty and unpredictable. Effective auto-scaling requires:

- **Queue-depth scaling** : Scale worker count based on task queue depth, not CPU utilization

- **Predictive scaling** : Use historical patterns (time-of-day, day-of-week) to pre-scale before demand spikes

- **Spot instance usage** : Long-running agent tasks can use spot/preemptible instances with checkpointing for cost savings

- **Graceful shutdown** : Workers complete current tasks before scaling down, preventing state corruption
