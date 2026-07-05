---
title: "Efficient RAG Decoding: REFRAG · Agentic RAG"
chapter: "Retrieval-Augmented Generation (RAG)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "298–305"
file_path: "book/05_agentic_ai/02_retrieval_augmented_generation_rag/06_efficient_rag_decoding_refrag.md"
tags: []
---
## **16.6 Efficient RAG Decoding: REFRAG**

A practical bottleneck of RAG is _decoding latency_ : the retrieved passages concatenated into the LLM context are often long yet sparsely relevant, inflating time-to-first-token (TTFT) and KV-cache memory. REFRAG [292] observes that because retrieved passages are independently sourced (via diversity or deduplication during re-ranking), their attention patterns are _block-diagonal_ —most cross-passage attention is near zero. This sparsity means that the majority of computations over the RAG context during decoding are unnecessary.

**Compress–Sense–Expand Framework.** REFRAG exploits this structure via a three-phase decoding strategy:

1. **Compress** : Replace full KV representations of retrieved passages with compact summaries (e.g., mean-pooled keys/values per passage block), drastically reducing memory.

2. **Sense** : At each decoding step, use lightweight attention over the compressed representations to identify which passage blocks are relevant to the current token.

3. **Expand** : Reconstruct full KV entries only for the selected blocks, performing exact attention over the sparse active set.

**Results.** On LLaMA-based models, REFRAG achieves up to 30 _._ 85 _×_ TTFT speedup (a 3 _._ 75 _×_ improvement over prior sparse-attention baselines) with no loss in perplexity. It also extends effective context length by 16 _×_ under fixed memory budgets. These gains hold across RAG, multi-turn conversation, and long-document summarization tasks.

## **Why REFRAG Matters for Agentic RAG**

Agentic RAG (Section 16.7) requires _multiple_ retrieval rounds per query, compounding latency. Efficient decoding methods like REFRAG are essential infrastructure: they make iterative retrievereason-generate loops practical at scale by ensuring each round’s decoding cost is sublinear in context length.

## **16.7 Agentic RAG**

## **16.7.1 Motivation: Limits of Static RAG**

Standard RAG follows a fixed retrieve-then-generate pattern. This fails on:

- **Multi-hop questions** : “Who founded the company that acquired OpenAI’s main competitor in 2023?” requires chaining multiple retrievals

- **Ambiguous queries** : the right retrieval strategy depends on what is found

- **Heterogeneous sources** : different sub-questions require different knowledge bases

- **Iterative refinement** : initial retrieval may reveal that a different query is needed



## **RAG as a Markov Decision Process**

Agentic RAG frames retrieval as a sequential decision problem. The _state_ is the current context (query + retrieved documents so far); the _actions_ include retrieve, reason, generate, and stop; the _reward_ is answer correctness. The agent learns a policy for when and what to retrieve.

## **16.7.2 Agentic RAG Architecture**

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 16.2:** Agentic RAG control flow. The agent iteratively plans, retrieves, evaluates sufficiency, and self-checks grounding before returning an answer.

## **16.7.3 Multi-Source Routing**

An agentic RAG system can route sub-queries to specialized knowledge sources. The core insight is that different question types demand different retrieval backends—no single index excels at everything.

**Why Route?** Consider a financial analyst’s assistant handling four queries:

- “What is our company’s PTO policy?” _→_ **Vector DB** (internal documents)

- “What did the Fed announce yesterday?” _→_ **Web search** (real-time)

- “Show Q3 revenue by region” _→_ **SQL database** (structured data)

- “How does our auth middleware validate tokens?” _→_ **Code index** (codebase)

A flat retrieve-from-one-index approach either misses the answer or returns irrelevant passages. Routing selects the _right tool for the right sub-question_ before retrieval begins.

**Routing Strategies.** Three main approaches, in increasing sophistication:

1. **Rule-based routing.** Keyword triggers (e.g., SQL keywords _→_ database, URL patterns _→_ web). Fast and interpretable but brittle for ambiguous queries.



2. **Classifier-based routing.** A lightweight model (e.g., a fine-tuned BERT classifier or logistic regression over query embeddings) predicts the best source. Low latency ( _<_ 10 ms) and trainable on routing logs, but requires labeled data.

3. **LLM-based routing.** The LLM itself decides the source in a structured-output call (see Listing below). Most flexible—handles novel query types and can explain its reasoning—but adds one LLM call of latency.

## **Router as a Learned Policy**

Multi-source routing is a _classification_ problem at its simplest and a _planning_ problem at its richest. When treated as an RL policy—where the state is the query plus conversation history, the action is the choice of source (and optional query rewrite), and the reward is downstream answer quality—the router can be optimized end-to-end via policy gradient techniques (Chapter 8).

## **Practical Considerations.**

- **Fallback chains** : If the primary source returns low-confidence results, try the next-best source.

- **Parallel fan-out** : For ambiguous queries, retrieve from multiple sources simultaneously and fuse results via Reciprocal Rank Fusion (Table 16.2).

- **Cost awareness** : Web search and API calls may have monetary cost or rate limits; the router should factor these in.

- **Observability** : Log every routing decision with its reasoning—essential for debugging and retraining.

```
fromenumimportEnum
frompydanticimportBaseModel
classKnowledgeSource (str ,Enum):
VECTOR_DB="vector_db"#internaldocuments
WEB_SEARCH="web_search"#real -timeweb
SQL_DB="sql_db"#structureddata
CODE_INDEX="code_index"#codebase
API="api"#externalAPIs
classRouteDecision(BaseModel):
source:KnowledgeSource
refined_query:str
reasoning:str
defroute_query(query:str ,llm)->RouteDecision :
"""UseLLMtodecidewhichknowledgesourcetoquery."""
prompt=f"""Giventhequery:"{query}"
Decidewhichknowledgesourcetouse:
-vector_db:forinternaldocuments ,policies ,pastreports
-web_search:forcurrentevents ,recentinformation
-sql_db:fornumericaldata ,statistics ,structuredrecords
-code_index:forcodeexamples ,APIdocumentation
-api:forreal -timedata(weather ,stockprices ,etc.)
ReturnaJSONwith:source ,refined_query ,reasoning."""
returnllm. with_structured_output ( RouteDecision ).invoke(prompt)
```

**Listing 16.9:** Multi-source agentic RAG router



## **16.7.4 Full Agentic RAG Implementation**

The previous sections introduced individual components—routing, retrieval, evaluation. A full agentic RAG system orchestrates these as a _graph of stateful nodes_ , where control flow depends on intermediate results. The implementation below uses LangGraph to wire four nodes into a loop:

1. **Plan** : Decompose the user query into sub-queries (one per information need).

2. **Retrieve** : Route each sub-query to the appropriate source and fetch documents.

3. **Evaluate** : Judge whether the accumulated context is sufficient to answer the original query.

4. **Generate** : Synthesize a final answer with citations from the retrieved documents.

The key design pattern is the _conditional loop_ : after evaluation, the agent either proceeds to generation (if context is sufficient or the iteration budget is exhausted) or loops back to retrieval with refined sub-queries. This mirrors the sense–act–evaluate cycle of an RL agent operating over information-gathering actions.

```
fromtypingimportTypedDict ,Annotated
fromlanggraph.graphimportStateGraph ,END
fromlanggraph.prebuiltimportToolNode
importoperator
classAgentState(TypedDict):
query:str
sub_queries:list[str]
retrieved_docs :Annotated[list[dict],operator.add]
context_sufficient :bool
answer:str
iterations:int
max_iterations :int
defplan_node(state:AgentState)->AgentState:
"""Decomposequeryintosub -queries."""
sub_queries=decompose_query (state["query"])
return{** state ,"sub_queries":sub_queries ,"iterations":0}
defretrieve_node(state:AgentState)->AgentState:
"""Retrievedocumentsforcurrentsub -queries."""
new_docs=[]
forsqinstate["sub_queries"]:
source=route_query(sq)
docs=retrieve_from_source (sq ,source)
new_docs.extend(docs)
return{** state ,"retrieved_docs ":new_docs ,
"iterations":state["iterations"]+1}
defevaluate_node(state:AgentState)->AgentState:
"""Evaluatewhetherretrievedcontextissufficient."""
sufficient=evaluate_context_sufficiency (
query=state["query"],
docs=state["retrieved_docs "]
)
return{** state ," context_sufficient ":sufficient}
defgenerate_node(state:AgentState)->AgentState:
"""Generateanswerfromretrievedcontext."""
answer=generate_with_citations (
query=state["query"],
docs=state["retrieved_docs "]
)
return{** state ,"answer":answer}
defshould_retrieve (state:AgentState)->str:
```



```
ifstate[" context_sufficient "]:
return"generate"
ifstate["iterations"]>=state[" max_iterations "]:
return"generate"#giveupandgeneratewithwhatwehave
return"retrieve"
#Buildthegraph
workflow=StateGraph(AgentState)
workflow.add_node("plan",plan_node)
workflow.add_node("retrieve",retrieve_node )
workflow.add_node("evaluate",evaluate_node )
workflow.add_node("generate",generate_node )
workflow. set_entry_point ("plan")
workflow.add_edge("plan","retrieve")
workflow.add_edge("retrieve","evaluate")
workflow. add_conditional_edges ("evaluate",should_retrieve ,
{"retrieve":"retrieve","generate":"generate"})
workflow.add_edge("generate",END)
agent=workflow.compile ()
#Run
result=agent.invoke ({
"query":"Whatwerethemaincausesofthe2023bankingcrisis?",
" max_iterations":3,
" retrieved_docs":[],
"iterations":0,
})
```

**Listing 16.10:** LangGraph-based agentic RAG

## **16.7.5 Tool-Augmented RAG**

Agentic RAG can combine retrieval with computation tools:

```
fromlangchain.agentsimportcreate_tool_calling_agent ,AgentExecutor
fromlangchain.toolsimporttool
@tool
defsearch_documents (query:str)->str:
"""Searchinternaldocumentknowledgebase."""
docs=vectorstore. similarity_search (query ,k=5)
return"\n\n".join(d.page_contentfordindocs)
@tool
defquery_database (sql:str)->str:
"""ExecuteSQLqueryontheanalyticsdatabase."""
returndb.run(sql)
@tool
defweb_search(query:str)->str:
"""Searchthewebforcurrentinformation."""
returntavily_client.search(query)
@tool
defexecute_python (code:str)->str:
"""ExecutePythoncodeforcalculations."""
returnpython_repl.run(code)
tools=[search_documents ,query_database ,web_search ,execute_python ]
agent=create_tool_calling_agent (llm ,tools ,prompt)
executor=AgentExecutor(agent=agent ,tools=tools ,verbose=True)
```

**Listing 16.11:** Tool-augmented RAG with SQL and retrieval



## **16.7.6 Search-R1: RL-Trained Agentic RAG**

The agentic RAG approaches above rely on _prompt-engineered_ orchestration — the agent’s search behavior is controlled by instructions, not learned through training. **Search-R1** [293] takes a fundamentally different approach: it trains the LLM via reinforcement learning to _learn when, what, and how many times to search_ as part of its reasoning process.

**Core Idea.** Search-R1 extends the DeepSeek-R1 [15] reasoning framework by treating search engine queries as **actions** within the RL training loop. During chain-of-thought generation, the model can emit special tokens `<search>query</search>` that trigger real-time retrieval from a search engine. The retrieved results are injected back into the reasoning context, and the model continues generating.

**Formal Setup.** The model generates a reasoning trace interleaved with search actions:

> 🖼 [Figure: image omitted from PDF extraction]

The entire trajectory (reasoning + searches + final answer) is scored by a terminal reward: correctness of the final answer against a ground-truth label.

**Training Algorithm.** Search-R1 uses GRPO (Group Relative Policy Optimization):

1. **Sample** _N_ **trajectories** per question, each potentially containing 0–5 search calls

2. **Execute searches in real-time** — the environment returns actual search engine results

3. **Score terminal answer correctness** (exact match or F1 against ground truth)

4. **Compute group-relative advantage** : _A_[ˆ] _i_ = ( _Ri − µG_ ) _/σG_

5. **Update policy** with GRPO clipped objective — reinforcing trajectories that searched effectively

The model learns to:

- **Search when uncertain** — avoid unnecessary searches for knowledge it already has

- **Formulate effective queries** — learn query phrasing that returns relevant results

- **Search multiple times** — iteratively refine queries based on initial results

- **Integrate retrieved context** — use search results to support or correct its reasoning

**Table 16.4:** Search-R1 (RL-trained) vs. prompt-based Agentic RAG.

|**Dimension**|**Prompt-Based**|**Agentic**|**Search-R1**|
|---|---|---|---|
||**RAG**|||
|Search decision|Prompt/heuristic||Learned via RL|
|Query formulation|Prompted (“rewrite query”)||Trained end-to-end|
|# searches|Fixed or LLM-decided at infer-||Learned optimal count|
||ence|||
|Training signal|None (frozen model)||Correctness reward|
|Search integration|Append to context||Interleaved in CoT|
|Failure recovery|Retry heuristics||Learned backof/reformulation|
|Overhead at inference|Framework overhead (Lang-||Native model behavior|
||Graph)|||



**How Search-R1 Differs from Prompt-Based Agentic RAG.**



**Results.** On open-domain QA benchmarks (NQ [294], TriviaQA [295], HotpotQA [296]), Search-R1 with a 7B model outperforms:

- Standard RAG (single retrieval) by 15–20% accuracy

- Prompted agentic RAG (ReAct-style) by 8–12% accuracy

- Approaches the performance of much larger models (70B) with standard RAG

The key insight: **learning when and how to search is more valuable than having a larger model that knows more** . A small model that searches well beats a large model that doesn’t search.

## **Search-R1: The Paradigm Shift**

Traditional RAG asks: “Given this query, what should I retrieve?” (a pipeline decision made before generation).

Search-R1 asks: “Given what I’ve reasoned so far, do I need more information? If so, what specific question would fill this gap?” (a learned decision made _during_ generation).

This is the difference between a student who looks up the textbook before starting an exam, versus one who consults references mid-problem when they realize they’re stuck. The latter is more efficient and more targeted.
