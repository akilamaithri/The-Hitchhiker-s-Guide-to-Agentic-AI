---
title: "Autonomous Agent Patterns · Design Principles · Pattern Selection Guide"
chapter: "Agent Design Patterns"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "366–370"
file_path: "book/05_agentic_ai/05_agent_design_patterns/02_autonomous_agent_patterns.md"
tags: []
---
## **19.2 Autonomous Agent Patterns**

These patterns give the LLM control over the execution flow itself.

## **19.2.1 ReAct (Reason + Act)**

The foundational agent pattern [127]. The LLM alternates between thinking (internal reasoning), acting (tool calls), and observing (processing results) in a loop until it produces a final answer.

## **ReAct Implementation Essentials**

- **Scratchpad** : The “Thought” step is logged but not shown to the user.

- **Tool parsing** : The harness extracts structured tool calls from model output.

- **Max iterations** : Always cap the loop (typical: 10–25 iterations).

- **Termination** : Model outputs a special action (e.g., `final_answer` ) or no tool call is detected.

## **19.2.2 Planning Agents**

The agent generates an explicit plan before executing, and can revise the plan mid-execution [126].

## **Planning Agent: Research Report Generation**

**User request** : “Write a 2-page report comparing transformer architectures for time-series forecasting.”

**Step 1 — Plan generation** (single LLM call):



**Table 19.1:** Planning strategies compared

|**Strategy**|**Replanning**|**Characteristics**|
|---|---|---|
|Plan-then-Execute|Never|Simple; fragile to unexpected results|
|Adaptive|On failure|Replans only when a step fails; moderate cost|
|Continuous|Every step|Full re-evaluation after each observation; expen-|
|||sive but robust|
|Hierarchical|On sub-plan done|High-level plan fxed; sub-plans generated dy-|
|||namically|



```
plan=[
{"id":1,"task":"Searchforrecenttransformer -based"
"time -seriesmodels(2023 -2025)",
"tool":"search_web","deps":[]},
{"id":2,"task":"Readtop5papers ,extractkeymethods",
"tool":"read_papers","deps":[1]} ,
{"id":3,"task":"Buildcomparisontable(architecture ,"
"dataset ,metrics)",
"tool":"none","deps":[2]} ,
{"id":4,"task":"Writeintroduction+methodologysection",
"tool":"none","deps":[2]} ,
{"id":5,"task":"Writeresults+conclusion",
"tool":"none","deps":[3,4]},
{"id":6,"task":"Reviewandpolishfinalreport",
"tool":"none","deps":[5]} ,
]
```

**Step 2 — Execution with adaptive replanning** : The agent executes steps in dependency order. After step 1, the search returns only 3 relevant papers. The agent _replans_ : it adds a sub-step to broaden the search to adjacent domains (e.g., PatchTST, iTransformer). The revised plan continues from step 2 with the expanded corpus.

**Key insight** : The plan is a _living document_ —it provides structure but adapts to observations. The harness tracks dependencies as a DAG and only executes steps whose predecessors have completed.

## **19.2.3 Reflection and Self-Critique**

The agent pauses to evaluate its own trajectory and correct course:

1. **Output validation** : “Is this correct? Did I miss anything?”

2. **Trajectory review** : Review last _k_ steps, identify mistakes or inefficiencies.

3. **Strategy revision** : Reconsider the overall approach (“Am I solving the right problem?”).

## **Reflexion: Learning from Failure**

The **Reflexion** pattern [224] maintains a persistent “reflection memory.” After each failed attempt, the agent writes a natural-language reflection (“I failed because I didn’t check the edge case”). On the next attempt, these reflections are included in the prompt—enabling learning across episodes without weight updates.

## **19.2.4 Tool-Use Patterns**

How an agent invokes tools significantly affects its reliability, latency, and cost. Five canonical patterns have emerged [332]:

**Single-Turn Tool Use.** The simplest pattern: the model issues one tool call, receives the result, and produces a final answer. Sufficient for factual lookups, unit conversions, or single API queries. The harness makes exactly two LLM calls (one to decide on the tool, one to synthesize the result).



**Table 19.2:** Tool invocation patterns

|**Pattern**|**Description**|**Description**||**Example**|
|---|---|---|---|---|
|Single-turn|One tool|call per LLM re-||Simple Q&A with search|
||sponse||||
|Multi-tool|Multiple parallel tool calls in|||Search + calculate + format|
||one response||||
|Sequential|Tool output feeds into next|||Search _→_read _→_extract|
||tool call||||
|Nested|Tool<br>call|triggers|another|Code agent calls test-runner|
||agent||||
|Fallback|Preferred|tool fails; try alter-||API _→_scrape _→_cache|
||native||||



**Multi-Tool (Parallel).** Modern APIs (OpenAI, Anthropic) allow the model to request multiple tool calls in a single response. The harness executes them concurrently and returns all results together. This dramatically reduces latency for tasks requiring independent information from multiple sources— e.g., fetching stock price, weather, and calendar simultaneously. The key constraint: the tools must be _independent_ (no tool’s output is needed as input to another).

**Sequential (Pipeline).** Each tool’s output feeds into the next tool’s input, forming a data pipeline. The model decides the next tool based on the previous result. Common in research workflows: `search` _→_ `fetch_page` _→_ `extract_data` _→_ `analyze` . The harness must track the growing context and may need to summarize intermediate results to stay within budget.

**Nested (Agent-as-Tool).** A tool call invokes an entirely separate agent—with its own prompt, tools, and context. The parent agent treats the sub-agent as a black-box function. This enables specialization: a research agent delegates code execution to a coding agent, which has access to a sandbox and test runner. The Swarm pattern [336] generalizes this via handoffs between specialized agents.

**Fallback (Graceful Degradation).** The harness tries tools in priority order: if the preferred tool fails (timeout, rate limit, API error), it automatically falls back to an alternative. The model need not be aware of the fallback logic—the harness handles it transparently. Example: primary search API _→_ backup search _→_ cached results _→_ inform model that search is unavailable.

## **19.3 Design Principles**

The following principles, distilled from Anthropic’s guide to building effective agents [342], apply across all patterns:

1. **Keep it simple.** Use the simplest architecture that works. Add complexity only when demonstrated necessary. A prompt chain that solves the problem is always preferable to a multi-agent system that might.

2. **Transparency over cleverness.** Every step should be inspectable. Avoid hidden state or implicit reasoning. When an agent fails, you need to understand _why_ —opaque architectures make debugging impossible.

3. **Provide good tools.** Well-documented, well-typed tools with clear error messages are force multipliers. A tool with a vague description will be misused; a tool with a precise schema and usage guidance will be selected correctly.

4. **Plan for failure.** Every tool call can fail. Build retry logic, fallbacks, and graceful degradation at the harness level so the model does not need to reason about infrastructure failures.



5. **Use structured outputs.** Constrained generation (JSON schema, function calling) prevents parse failures. An agent that produces free-form text requiring regex parsing is fragile; one that produces validated JSON is robust.

6. **Test with diverse inputs.** Agent behaviour is more variable than single-turn chat. The same prompt can produce different tool-call sequences on different runs. Test adversarially, with edge cases, ambiguous requests, and malformed inputs.

## **19.4 Pattern Selection Guide**

Choosing the right pattern depends on three factors: (1) how predictable the task structure is, (2) how many LLM calls you can afford in latency and cost, and (3) whether quality requires iteration. Use the table below as a decision matrix—start from the top (simplest) and move down only when the simpler pattern demonstrably fails.

**Table 19.3:** When to use each agent design pattern

|**Pattern**|**Complexity**|**LLM Calls**|**Best For**|
|---|---|---|---|
|Prompt chaining|Low|_N_ (fxed)|Sequential tasks, content pipelines|
|Routing|Low|1 + 1|Multi-type inputs, triage|
|Parallelization|Low|_N_ (parallel)|Independent subtasks, voting|
|Orchestrator-workers|Medium|Variable|Unknown decomposition|
|Evaluator-optimizer|Medium|2–10 (loop)|Quality-critical outputs|
|ReAct|Medium|3–25 (loop)|General tool-use, exploration|
|Planning agent|High|5–50+|Long-horizon, multi-step tasks|
|Refection|High|+50% overhead|Tasks where frst attempt often fails|
|Multi-agent|High|Many|Complex domains, specialization|



Patterns are composable: a planning agent may use prompt chaining for individual steps, an evaluator-optimizer within its review phase, and routing to dispatch subtasks to specialists. The art is knowing when to stop adding layers.


## **Chapter 20**

## **Agentic Environments and Benchmarks**
