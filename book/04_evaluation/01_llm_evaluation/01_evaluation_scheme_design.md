---
title: "Evaluation Scheme Design"
chapter: "LLM Evaluation"
part: "Part IV — Evaluation"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "269–270"
file_path: "book/04_evaluation/01_llm_evaluation/01_evaluation_scheme_design.md"
tags: []
---
## **14.1 Evaluation Scheme Design**

Before collecting a single data point, practitioners must decide _what_ to measure and _how_ to measure it. A principled taxonomy prevents the common mistake of choosing metrics by convenience rather than by alignment with the deployment objective.

## **14.1.1 Taxonomy of Evaluation Types**

**Intrinsic vs. Extrinsic Evaluation.** _Intrinsic_ evaluation measures properties of the model output in isolation, without reference to a downstream application. Perplexity on a held-out corpus, BLEU score against reference translations, and pass@ _k_ on coding benchmarks are all intrinsic. _Extrinsic_ evaluation measures the impact of the model on a real-world task or system: does integrating the LLM into a customer-service pipeline reduce ticket escalation rates? Does the coding assistant increase developer velocity?

## **The Intrinsic–Extrinsic Gap**

Intrinsic metrics are cheap and reproducible but often poorly correlated with real-world utility. A model with lower perplexity is not necessarily more helpful. Extrinsic metrics are expensive and slow but directly measure what we care about. A mature evaluation strategy uses intrinsic metrics for rapid iteration and extrinsic metrics for final validation.


_The Hitchhiker’s Guide to Agentic AI: From Foundations to Systems_

_H. Roitman_

_—_

**Automatic vs. Human Evaluation.** _Automatic_ evaluation uses deterministic functions (BLEU, exact match) or learned models (BERTScore, LLM-as-judge) to score outputs without human involvement. _Human_ evaluation involves annotators rating or ranking model outputs. Table 14.1 summarises the trade-offs.

**Table 14.1:** Taxonomy of evaluation approaches with key trade-offs.

|**Type**|**Cost**|**Speed**|**Reproducibility**|**Validity**|
|---|---|---|---|---|
|Automatic (rule-based)|Very low|Very fast|Perfect|Low–Medium|
|Automatic (model-based)|Low|Fast|High|Medium–High|
|Crowdsourced human|Medium|Days|Medium|Medium|
|Expert human|High|Weeks|Low–Medium|High|
|Extrinsic / A/B test|Very high|Months|Low|Very high|



**Reference-Based vs. Reference-Free Evaluation.** Reference-based metrics (BLEU, ROUGE, BERTScore) compare model output to one or more gold-standard references. Reference-free metrics (perplexity, LLM-as-judge, human preference) assess quality without a reference. Reference-free approaches are essential when the output space is too large for exhaustive reference collection, as in open-ended dialogue.

## **14.1.2 When to Use What**

## **Evaluation Strategy for a Dialogue Assistant**

**Development phase:** Use automatic metrics (perplexity, ROUGE on summarisation sub-tasks, pass@ _k_ on tool-use) for rapid iteration. Run nightly benchmarks on standard suites (MMLU, HellaSwag, HumanEval).

**Pre-release phase:** Conduct a human preference study comparing the new model to the previous checkpoint. Use LLM-as-judge for scalable pairwise comparison on a diverse prompt set. **Post-release phase:** Monitor extrinsic metrics (user satisfaction scores, task completion rates) and watch for distribution shift in production prompts.

A useful decision framework:

- If the task has a clear correct answer (math, code, factual QA): use exact match or executionbased metrics.

- If the task is open-ended but has reference outputs: use reference-based metrics as a lower bound, supplement with LLM-as-judge.

- If the task is subjective (helpfulness, tone, creativity): use human evaluation or a well-calibrated LLM judge.

- If the task involves multi-step agent behaviour: use task success rate and trajectory efficiency (Section 14.6).
