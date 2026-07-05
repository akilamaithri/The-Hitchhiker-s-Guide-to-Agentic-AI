---
title: "Prompt Engineering"
chapter: "LLM Architecture and Optimization Methods"
part: "Part I — Foundations"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "81–88"
file_path: "book/01_foundations/01_llm_architecture_and_optimization_methods/13_prompt_engineering.md"
tags: []
---
## **1.13 Prompt Engineering**

Prompt engineering is the discipline of designing inputs to LLMs that reliably elicit desired behaviour— without changing model weights. While fine-tuning modifies the model, prompt engineering exploits the model’s _existing_ capabilities through careful framing, examples, and structure. It is the fastest, cheapest, and most accessible lever for improving LLM outputs, and remains essential even when using fine-tuned models.

## **1.13.1 In-Context Learning (ICL)**

In-context learning [21] is the remarkable ability of large language models to learn tasks at inference time purely from examples provided in the prompt—with no gradient updates. The model implicitly infers the task from the pattern of input–output pairs and generalizes to new inputs.

## **Why In-Context Learning Works**

- **Implicit Bayesian inference** : The model has seen millions of tasks during pretraining. The prompt examples _locate_ the relevant task in the model’s learned distribution [117].

> 1 `https://github.com/noamgat/lm-format-enforcer`

> 2 `https://github.com/guidance-ai/guidance`



- **Induction heads** : Specific attention heads learn to copy patterns (“A is to B as C is to ”), enabling in-context generalization [67].

- **Task vectors** : ICL creates implicit task representations in the residual stream that steer generation toward the demonstrated format and content [118].

**Scaling behaviour.** ICL emerges primarily in models above _∼_ 1B parameters and improves loglinearly with model scale [21]. Smaller models can memorize examples but struggle to generalize to novel inputs within the same context window.

## **1.13.2 Zero-Shot Prompting**

Zero-shot prompting provides _no_ examples—only a task description or instruction. The model must rely entirely on its pretrained knowledge and instruction-tuning to produce the correct format and content.

## **Zero-Shot Classification**

```
ClassifythefollowingmoviereviewasPOSITIVEorNEGATIVE.
Review:"Thecinematographywasbreathtakingbuttheplot
feltrushedandpredictable."
Sentiment:
```

## **When zero-shot works well:**

- Tasks the model has seen extensively during pretraining/SFT (translation, summarization, sentiment)

- Well-specified instructions with unambiguous output format

- Instruction-tuned models (e.g., ChatGPT, Claude, Llama-3-Instruct) significantly outperform base models at zero-shot tasks [9]

**When zero-shot fails:** Novel formats, domain-specific labeling schemes, or ambiguous tasks where the model cannot infer your exact requirements from the instruction alone.

## **1.13.3 Few-Shot Prompting**

Few-shot prompting [21] provides _k_ input–output examples (“shots”) before the actual query. This is the most common form of in-context learning and remains one of the most effective prompting strategies.

## **Few-Shot Named Entity Recognition**

```
Extractnamedentitiesfromthetext.Format:[ENTITY ]( TYPE)
Text:"ApplereleasedtheiPhone15inCupertino."
Entities:[Apple ](ORG),[iPhone15]( PRODUCT),[Cupertino ](LOC)
Text:"ElonMuskannouncedTesla ’snewfactoryinBerlin."
Entities:[ElonMusk ](PER),[Tesla ](ORG),[Berlin ](LOC)
Text:"OpenAIpartneredwithMicrosofttodeployGPT -4."
Entities:
```



## **Key design principles for few-shot examples:**

1. **Diversity** : Cover the range of expected inputs (different lengths, edge cases, categories).

2. **Ordering** : Place harder or more representative examples last (recency bias) [119].

3. **Label balance** : If classifying, include examples from all classes to avoid majority-class bias.

4. **Format consistency** : Every example must follow the _exact_ same structure. The model mimics the pattern.

5. **Relevance** : Use examples semantically similar to the target query for best results [120].

**How many shots?** Performance typically improves from 0 to 4–8 examples, then plateaus. Beyond _∼_ 20 examples, gains are marginal and you risk filling the context window. Min et al. [121] showed that the _format_ and _label space_ of examples matter more than label correctness—even random labels help (though correct labels help more).

## **1.13.4 Instruction-Following Prompts**

Instruction-tuned models respond best to clear, structured instructions. The key insight: treat the prompt as a _specification_ , not a suggestion.

## **Anatomy of an Effective Instruction Prompt**

1. **Role/Persona** : Define who the model is (“You are a senior data scientist...”)

2. **Task** : What to do, stated clearly and unambiguously

3. **Context** : Background information the model needs

4. **Constraints** : Length limits, tone, what to avoid, output format

5. **Examples** (optional): Show the desired output format

6. **Input** : The actual data to process

## **Instruction Prompt with Constraints**

```
Role:Youareamedicalliteraturereviewer.
Task:Summarizethefollowingresearchabstractfora
generalaudience.
Constraints:
-Maximum3sentences
-Nojargon(explainanytechnicalterms)
-Includethekeyfindinganditsclinicalimplication
-DoNOTspeculatebeyondwhattheabstractstates
Abstract:[...]
```

**System prompts vs. user prompts.** Modern chat APIs separate the _system_ prompt (persistent instructions, role definition) from the _user_ message (per-turn input). System prompts are processed with higher attention priority in most models and provide a natural place for role definitions, constraints, and output format specifications [23].

## **1.13.5 Structured Output Prompts (JSON/XML)**

For programmatic use, the most critical prompting technique is enforcing structured output— particularly JSON.



## **JSON Output Prompt**

```
Extractthefollowinginformationfromthecustomeremail.
RespondONLYwithvalidJSON ,noothertext.
Schema:
{
"intent":"refund|complaint|question|praise",
"urgency":"low|medium|high",
" product_mentioned ":"stringornull",
"summary":"onesentencesummary"
}
Email:[...]
```

**Techniques for reliable structured output:**

- **Schema-first** : Show the exact JSON schema _before_ the input. The model treats it as a template.

- **Constrained decoding** : Use grammar-based sampling (e.g., Outlines [115], Guidance) to guarantee syntactically valid JSON at the token level.

- **XML tags** : For nested or multi-part outputs, XML tags (e.g., `<thinking>...</thinking>` ) provide unambiguous delimiters that models follow reliably.

- **Pydantic/TypeScript types** : Providing type definitions helps models understand field constraints (OpenAI’s function calling uses JSON Schema internally).

## **JSON in Prompts — Common Pitfalls**

- Models may add markdown fences ( `“‘json ... “‘` ) — instruct explicitly to output raw JSON.

- Nested objects and arrays increase hallucination risk — flatten schemas where possible.

- Enum fields (fixed choices) are much more reliable than free-text fields.

- Always validate outputs programmatically; no prompt guarantees 100% compliance without constrained decoding.

**JSON Prompting: Structuring the Input.** A distinct but complementary technique is _JSON prompting_ —formatting the prompt _itself_ as JSON rather than natural language. This exploits the model’s extensive pre-training on structured data (APIs, configs, code) to improve instruction adherence, reduce ambiguity, and enable deterministic parsing of multi-field requests. **JSON Prompting with System Prompt** `=== SYSTEM === You are a senior code reviewer. Analyze code` **`for`** `bugs , security issues ,` **`and`** `style violations. Always respond` **`in`** `the JSON schema provided. === USER (JSON prompt) === { "task" : "code_review" , "language" : "python" , " severity_filter " : "high" , "code" : "def login(user , pw):\n query = ..." , " output_schema" : { "issues" : [{ "line" : "int" ,`



```
"severity":"critical|high|medium|low",
"category":"security|bug|style|performance",
"description":"string",
"fix":"string"
}],
"overall_risk":"critical|high|medium|low"
}
}
```

## **Why JSON prompting works:**

- **Unambiguous field boundaries** : No confusion about where one instruction ends and another begins.

- **Typed constraints** : Fields like `"severity_filter": "high"` are clearer than “only show high severity issues.”

- **Schema-as-contract** : Including `output_schema` in the input mirrors API design patterns the model has seen extensively during pre-training.

- **System prompt still essential** : The system message provides _role_ , _tone_ , and _behavioral constraints_ that don’t fit naturally in a JSON payload.

## **1.13.6 Chain-of-Thought (CoT) Prompting**

Chain-of-thought prompting [122] asks the model to produce intermediate reasoning steps before giving a final answer. This simple technique dramatically improves performance on tasks requiring multi-step reasoning: arithmetic, logic, commonsense inference, and code generation.

## **Why CoT works:**

- **Serializes computation** : Transformers have fixed depth but variable-length generation. CoT converts parallel (hard) problems into sequential (easy) steps, effectively increasing the model’s computational budget.

- **Reduces compounding errors** : Each step is a simpler sub-problem with lower per-step error rate.

- **Exposes intermediate state** : Makes reasoning auditable and debuggable.

## **Chain-of-Thought Variants**

**Method Description** Zero-shot CoT [123] Append “Let’s think step by step” to any prompt Few-shot CoT [122] Provide examples with explicit reasoning chains Self-Consistency [124] Sample _N_ CoT paths; majority-vote the final answer Tree of Thoughts [125] Explore multiple reasoning branches with backtracking Plan-and-Solve [126] First plan the steps; then execute each step ReAct [127] Interleave Reasoning and Acting (tool use) **Zero-Shot Chain-of-Thought** `Q: A store has 45 apples. They sell 3/5 of them` **`in`** `the morning` **`and`** `1/3 of the remaining` **`in`** `the afternoon. How many apples are left? Let ’s think step by step. A: Morning sales: 45 * 3/5 = 27 apples sold. Remaining after morning: 45 - 27 = 18.`



```
Afternoonsales:18*1/3=6applessold.
Remaining:18-6=12apples.
```

**Self-Consistency.** Wang et al. [124] showed that sampling multiple chain-of-thought reasoning paths and taking a majority vote over final answers significantly outperforms single-path CoT. The intuition: correct reasoning paths tend to converge on the same answer, while errors are typically idiosyncratic. This trades compute (generating _N_ samples) for accuracy—practical when latency is less important than correctness.

**When CoT hurts.** CoT is not universally beneficial. For simple tasks (single-step classification, retrieval, formatting), CoT adds unnecessary tokens, increases latency, and can even introduce errors through overthinking. Use CoT selectively for tasks where you expect multi-step reasoning to be required.

## **1.13.7 Advanced Prompting Techniques**

**Retrieval-Augmented Generation (RAG).** Rather than relying solely on the model’s parametric memory, RAG [128] retrieves relevant documents and includes them in the prompt:

```
Context(retrieved):[documentchunks]
Question:[userquery]
AnswerbasedONLYontheprovidedcontext.
```

This grounds the model’s responses in verifiable sources and dramatically reduces hallucinations for knowledge-intensive tasks.

**Prompt Chaining and Decomposition.** Complex tasks benefit from being broken into a pipeline of simpler prompts, where the output of one becomes the input to the next:

1. _Extract_ key facts from document

2. _Reason_ over extracted facts

3. _Format_ final answer

Each step can use a different prompt template, model, or temperature setting. This is more controllable than a single monolithic prompt and enables targeted debugging.

**Constitutional AI / Self-Critique.** Bai et al. [129] introduce prompts that ask the model to critique and revise its own output against a set of principles:

```
[Generateinitialresponse]
Critique:Doesthisresponseviolateanyofthefollowing
principles?[listprinciples]
Revision:Rewritetheresponseaddressingthecritique.
```

**Meta-Prompting and Prompt Optimization.** Rather than hand-crafting prompts, recent work automates prompt design:

- **APE** [130]: Uses an LLM to generate and score candidate prompts automatically.

- **DSPy** [131]: Compiles declarative task descriptions into optimized prompt pipelines with learned few-shot examples.

- **OPRO** [132]: Treats prompt optimization as an optimization problem, using an LLM as the optimizer.



**Attentive Reasoning Queries (ARQ).** ARQ [133] addresses a fundamental weakness of standard prompting: as context length grows, models increasingly “lose” critical information in the middle of the prompt (the _lost-in-the-middle_ effect). ARQ mitigates this by decomposing a complex query into multiple focused sub-queries, each designed to direct the model’s attention to a specific part of the context:

1. **Query decomposition** : Break the user question into atomic sub-questions that each target a narrow aspect.

2. **Attentive retrieval** : For each sub-query, retrieve or highlight only the relevant context slice—forcing the model to attend to it.

3. **Aggregation** : Combine sub-answers into a coherent final response.

This is particularly effective for long-document QA, multi-hop reasoning over large retrieval sets, and agentic tasks where the context window contains many tool outputs. ARQ can be seen as a structured form of chain-of-thought that explicitly manages _where_ the model looks, not just _how_ it reasons.

## **1.13.8 Best Practices: Crafting Effective Prompts**

Based on empirical findings across the literature and practitioner experience, the following principles reliably improve prompt quality:

## **The Prompt Engineering Checklist**

1. **Be specific and unambiguous** : Replace “summarize this” with “summarize in 2–3 bullet points, each under 20 words, focusing on actionable findings.”

2. **Show, don’t tell** : One good example is worth 100 words of instruction. When in doubt, add a few-shot example.

3. **Define the output format explicitly** : Specify JSON schema, bullet points, table format, or exact delimiters. Never leave format to interpretation.

4. **Use delimiters for input data** : Wrap user inputs in clear delimiters ( `"""` , `<input>...</input>` , `–-` ) to separate instructions from data.

5. **Assign a role** : “You are a [domain expert] who [specific behaviour]” primes relevant knowledge and tone.

6. **Specify what NOT to do** : Negative constraints (“do not explain your reasoning”, “never output more than 5 items”) are often more effective than positive ones.

7. **Add chain-of-thought for reasoning tasks** : Append “Think step by step” or provide worked examples for math, logic, or multi-hop questions.

8. **Control temperature appropriately** : Use _T ≈_ 0 for factual/deterministic tasks; _T ≈_ 0 _._ 7– 1 _._ 0 for creative/diverse outputs.

9. **Iterate empirically** : Treat prompts as code—version them, A/B test them, and measure performance on representative eval sets.

10. **Leverage recency bias** : Place the most critical instructions and examples at the _end_ of the prompt (closest to the generation point).

## **The Prompt Engineering Mindset**

Think of prompt engineering as _programming in natural language_ . The model is a powerful but literal interpreter—it will do exactly what you ask, interpreted in the most likely way given its training distribution. Common principles from software engineering apply:



**Table 1.16:** Common prompting failure modes and solutions.

|**Failure Mode**|**Symptom**|**Solution**|
|---|---|---|
|Instruction amnesia|Model ignores constraints in|Move constraints to end; repeat key|
||long prompts|rules; use system prompt|
|Format drift|Output starts correct but de-|Use constrained decoding; break into|
||grades over long generations|shorter chained prompts|
|Sycophancy|Model agrees with incorrect|Add “challenge assumptions if incor-|
||premises in the prompt|rect”; use system-level instruction|
|Hallucinated details|Model invents facts not in pro-|Add “if unknown, say I don’t know”;|
||vided context|use RAG with source attribution|
|Refusal over-triggering|Model refuses benign requests|Rephrase to clarify legitimate intent;|
||due to safety training|provide explicit context for why the re-|
|||quest is appropriate|



- **DRY (Don’t Repeat Yourself)** : Unless fighting attention decay in long contexts

- **Separation of concerns** : Different prompt sections for role, constraints, examples, and input

- **Test-driven development** : Define expected outputs before writing the prompt

- **Version control** : Track prompt iterations and their eval scores

- **Modularity** : Build reusable prompt templates; parameterize variable parts

When prompting fails to achieve the desired quality after systematic iteration, that is the signal to move to fine-tuning (SFT) or reinforcement learning (RLHF/DPO).
