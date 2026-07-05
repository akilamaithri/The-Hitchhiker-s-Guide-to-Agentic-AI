---
title: "What Is a Skill? · Skill Architecture Patterns · Case Study: Anthropic’s Agent Design · Skill Lifecycle · Skill Registries and Marketplaces · Skills vs. Fine-Tuning"
chapter: "Agent Skills"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "407–412"
file_path: "book/05_agentic_ai/08_agent_skills/01_what_is_a_skill.md"
tags: []
---
## **22.1 What Is a Skill?**

A **skill** is a self-contained capability module that gives an agent expertise in a specific domain or task. Unlike a raw tool (which exposes a single function), a skill encompasses:

- **System prompt augmentation** : Domain-specific instructions, constraints, and persona elements injected into the agent’s context.

- **Tool bindings** : One or more tools the skill requires (APIs, MCP servers, local commands).

- **Knowledge** : Reference material, examples, or few-shot demonstrations the agent needs to execute the skill correctly.

- **Workflow logic** : Multi-step procedures, decision trees, or conditional flows that guide the agent through complex tasks.

- **Guardrails** : Skill-specific safety constraints, output format requirements, and validation rules.

## **Skill vs. Tool vs. Agent**

> 🖼 [Figure: image omitted from PDF extraction]

**----- Start of picture text -----**<br>
Concept Scope Example<br>Tool Single function call web_search(query)<br>Skill Coherent capability (prompts “Research Analyst” skill<br>+ tools + knowledge)<br>Agent Autonomous entity with mul- A coding assistant<br>tiple skills<br>A tool is a hammer. A skill is knowing how to frame a house . An agent is the carpenter who<br>selects which skills to apply.<br>**----- End of picture text -----**<br>




## **22.2 Skill Architecture Patterns**

## **22.2.1 Static Skill Loading**

The simplest pattern: skills are loaded at agent initialization based on configuration. The agent always has access to all its skills.

```
#Pseudocode--framework -agnosticpattern
agent=Agent(
model="claude -sonnet -4 -20250514",
skills =["code -review","documentation ","testing"],
#Eachskilladdsprompts ,tools ,andknowledgetotheagent
)
```

**Pros:** Simple, predictable, low latency.

**Cons:** Context window waste when skills are unused; doesn’t scale to hundreds of skills.

## **22.2.2 Dynamic Skill Discovery**

The agent selects which skills to activate based on the current task. A skill router (often a lightweight classifier or embedding-based matcher) determines relevance:

```
#Pseudocode--framework -agnosticpattern
relevant_skills=skill_router.match(
user_request=message ,
available_skills =skill_registry ,
max_skills =3
)
agent.activate( relevant_skills )
```

**Pros:** Scales to large skill libraries; context-efficient.

**Cons:** Routing errors can miss relevant skills; adds latency.

## **22.2.3 Hierarchical Skill Composition**

Skills can depend on other skills, forming a DAG. A high-level skill (e.g., “Deploy Application”) may invoke sub-skills (“Run Tests”, “Build Docker Image”, “Update DNS”):

- Skills declare dependencies explicitly

- The orchestrator resolves the dependency graph before execution

- Sub-skills can be shared across multiple parent skills

## **22.3 Case Study: Anthropic’s Agent Design**

Anthropic’s approach to agent architecture [342] provides one of the clearest articulations of skillbased agent design in production. Their philosophy emphasizes **simplicity over complexity** and **composable building blocks over monolithic frameworks** . (These patterns are also covered from an orchestration perspective in Chapter 19.)

## **22.3.1 Core Principles**

1. **Start with the simplest solution.** Don’t reach for agentic patterns until simpler approaches (single LLM call, retrieval + generation) have been tried and found insufficient.

2. **Workflows vs. agents.** Anthropic distinguishes between:



   - **Workflows** : Predefined orchestration of LLM calls — deterministic control flow with LLM steps at specific nodes. More predictable, easier to debug.

   - **Agents** : The LLM dynamically decides what to do next — tool selection, iteration count, and stopping criteria are all model-driven. More flexible, harder to control.

3. **Augmented LLM as the atomic unit.** The primitive is never a bare model—it is always a model bundled with its retrieval sources, callable tools, and persistent memory. This composite unit is, in practice, a skill-equipped model.

## **22.3.2 Building Block Patterns**

Anthropic identifies five composable workflow patterns that function as skill templates:

**Table 22.1:** Anthropic’s composable agent patterns.

|**Pattern**|**Mechanism**|**When to Use**|
|---|---|---|
|**Prompt Chaining**|Sequential LLM calls where|Multi-step transformations with clear decompo-|
||each step’s output feeds the|sition|
||next. Gates between steps val-||
||idate intermediate results.||
|**Routing**|A classifer or LLM directs in-|Distinct task categories requiring diferent exper-|
||put to a specialized handler|tise|
||(skill) based on task type.||
|**Parallelization**|Multiple LLM calls run simul-|Independent subtasks; or confdence via consen-|
||taneously — either sectioning|sus|
||(split task) or voting (same||
||task, aggregate).||
|**Orchestrator–Workers**|A central LLM breaks the|Complex tasks where subtasks aren’t predictable|
||task into subtasks, delegates|in advance|
||to worker LLMs, then synthe-||
||sizes results.||
|**Evaluator–Optimizer**|One LLM generates, another|Tasks with clear quality criteria (code, writing)|
||evaluates; iterate until quality||
||threshold is met.||



## **22.3.3 The Augmented LLM**

In Anthropic’s framing, the fundamental unit is not the bare model but the **augmented LLM** :

Augmented LLM = Model + Retrieval + Tools + Memory

This maps directly to the skill concept: each skill configures which retrieval sources, tools, and memory stores the model has access to for a specific task. The skill boundary defines what the model _can see and do_ within a particular invocation.

## **22.3.4 Practical Implications**

## **Anthropic’s Key Insight**

The most effective agents aren’t the most complex ones. They are **simple loops with good tools** :

```
whilenotdone:
action=llm.decide(context ,tools)
result=execute(action)
context.append(result)
done=llm.should_stop(context)
```



The intelligence comes from (1) the model’s capability, (2) the quality of tool descriptions, and (3) the clarity of the task framing — not from elaborate orchestration logic. Skills provide the structure for (2) and (3).

## **Design recommendations from Anthropic’s approach:**

- **Keep agent loops simple** : Avoid over-engineering the control flow. Let the model decide.

- **Invest in tool quality** : Detailed, unambiguous tool descriptions are more valuable than complex routing logic.

- **Use structured outputs** : Force the model to output decisions in parseable formats (JSON, function calls) — reduces skill execution errors.

- **Build in recovery** : Skills should handle errors gracefully — retry with different parameters, ask for clarification, or escalate to a human.

- **Limit scope per skill** : A skill that tries to do everything will do nothing well. Narrow, well-defined skills compose better than broad ones.

## **22.4 Skill Lifecycle**

1. **Discovery** : The system identifies which skills are available (registry, marketplace, local definitions).

2. **Selection** : Based on the user request, relevant skills are matched and loaded.

3. **Activation** : Skill prompts, tools, and knowledge are injected into the agent’s context.

4. **Execution** : The agent uses the skill’s capabilities to accomplish the task.

5. **Deactivation** : Skill context is removed to free context window space for subsequent tasks.

6. **Learning** : Execution results may update the skill’s few-shot examples or fine-tune routing.

## **22.5 Skill Registries and Marketplaces**

Production skill systems require infrastructure:

- **Skill manifest** : A structured description (name, capabilities, required tools, input/output schema) enabling automatic discovery and routing.

- **Version control** : Skills evolve; agents need to pin specific versions for reproducibility.

- **Dependency resolution** : Skills may require specific MCP servers, API keys, or other skills.

- **Permission model** : Not all agents should have access to all skills (security, cost, capability boundaries).

- **Marketplace** : Organizations can publish, share, and install skills — analogous to package managers for code.

## **Skill Manifest Example**

A skill manifest declares everything an orchestrator needs to load and invoke a skill. No industrystandard schema exists yet; below is an illustrative format that captures common fields across real implementations (Anthropic MCP, OpenAI function specs, LangChain tool definitions):

```
//Illustrativeschema--notaspecificSDKformat
```



```
{
"name":"code -review",
"description":"Reviewcodechangesforbugs ,style ,andsecurityissues",
"version":"2.1.0",
"requires":{
"tools":["file_read","grep","git_diff"],
"mcp_servers":["github"],
"models":["claude -sonnet -4 -20250514"]
},
"input_schema":{
"type":"object",
"properties":{
"repo":{"type":"string"},
"pr_number":{"type":"integer"}
}
},
"prompts":["skills/code -review/system.md"],
"knowledge":["skills/code -review/style -guide.md"]
}
```

## **22.6 Skills vs. Fine-Tuning**

A natural question: why use runtime skill injection instead of fine-tuning the model?

**Table 22.2:** Skills (in-context) vs. fine-tuning for adding capabilities.

|**Dimension**|**Skills (In-Context)**|**Fine-Tuning**|
|---|---|---|
|Deployment speed|Instant|Hours–days|
|Flexibility|Swap/combine at runtime|Fixed at training time|
|Context cost|Uses context window|Zero runtime cost|
|Deep behavior change|Limited by context length|Deep parametric change|
|Multi-tenant|Diferent skills per user|Same model for all|
|Maintenance|Update text fles|Retrain on new data|



In practice, the two approaches are complementary: fine-tuning provides _base capabilities_ (instruction following, tool use format, reasoning), while skills provide _task-specific expertise_ layered on top at runtime.


## **Chapter 23**

## **Agent-to-Agent Communication (A2A)**

As large language models evolve from isolated assistants into collaborative networks of specialized agents, the question of _how agents talk to each other_ becomes as important as how they reason internally. This section covers the protocols, patterns, and engineering practices that enable multiagent systems to coordinate, delegate, and collectively solve problems that no single agent could handle alone.
