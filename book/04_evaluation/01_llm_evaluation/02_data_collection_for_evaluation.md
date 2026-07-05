---
title: "Data Collection for Evaluation"
chapter: "LLM Evaluation"
part: "Part IV — Evaluation"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "270–272"
file_path: "book/04_evaluation/01_llm_evaluation/02_data_collection_for_evaluation.md"
tags: []
---
## **14.2 Data Collection for Evaluation**

High-quality evaluation data is the foundation of trustworthy benchmarks. This section covers the design of human annotation pipelines, statistical measures of annotation quality, and the choice between crowdsourcing and expert annotation.

## **14.2.1 Human Annotation Pipelines**

A robust annotation pipeline consists of five stages:

1. **Task definition.** Specify the annotation task precisely: what is being rated, on what scale, and with what criteria. Ambiguity at this stage propagates into noisy labels.



2. **Guideline development.** Write annotation guidelines with worked examples covering edge cases. Iterate with a small pilot group before full deployment.

3. **Annotator recruitment and training.** Select annotators with appropriate background knowledge. Conduct a calibration session where annotators label the same examples and discuss disagreements.

4. **Quality control.** Embed gold-standard examples with known labels into the annotation queue. Flag annotators whose accuracy on gold examples falls below a threshold.

5. **Aggregation.** Combine multiple annotations per item using majority vote, averaging, or a probabilistic model (e.g., Dawid–Skene).

## **14.2.2 Inter-Annotator Agreement**

Raw agreement (fraction of items where all annotators agree) is an inadequate measure because it does not account for chance agreement. Two standard chance-corrected measures are Cohen’s _κ_ [252] (two annotators) and Fleiss’ _κ_ [253] (multiple annotators).

**Cohen’s Kappa.** Given two annotators labelling _N_ items into _k_ categories, let _po_ be the observed agreement and _pe_ be the expected agreement under independence:

> 🖼 [Figure: image omitted from PDF extraction]

where

> 🖼 [Figure: image omitted from PDF extraction]

and

> 🖼 [Figure: image omitted from PDF extraction]

with _pjc_ being the proportion of items assigned to category _c_ by annotator _j_ . Cohen’s _κ_ ranges from _−_ 1 (perfect disagreement) through 0 (chance agreement) to 1 (perfect agreement). Values above 0 _._ 6 are generally considered acceptable; above 0 _._ 8 is strong agreement.

**Fleiss’ Kappa.** For _n_ annotators labelling _N_ items into _k_ categories, let _nij_ be the number of annotators who assigned item _i_ to category _j_ . Define:

> 🖼 [Figure: image omitted from PDF extraction]

> 🖼 [Figure: image omitted from PDF extraction]

> 🖼 [Figure: image omitted from PDF extraction]

## **Kappa Limitations**

Kappa is sensitive to the prevalence of categories: when one category dominates, kappa can be low even when raw agreement is high (the _kappa paradox_ ). For ordinal scales, weighted kappa (which penalises disagreements proportionally to their distance) is more appropriate. For LLM evaluation, where ratings are often on a 1–5 Likert scale, always report weighted kappa.



## **14.2.3 Annotation Guideline Design**

Effective annotation guidelines share several properties:

- **Operationalised criteria.** Replace vague terms like “helpful” with concrete, observable behaviours: “The response directly addresses the user’s question and provides all information needed to complete the stated task.”

- **Worked examples.** Provide at least two examples per rating level, including borderline cases.

- **Decision trees.** For complex tasks, a flowchart that guides annotators through a sequence of binary decisions reduces cognitive load and improves consistency.

- **Explicit scope.** State what annotators should _not_ consider (e.g., “Do not penalise for stylistic preferences; focus only on factual accuracy”).

## **14.2.4 Crowdsourcing vs. Expert Annotation**

**Table 14.2:** Comparison of crowdsourcing and expert annotation for LLM evaluation.

|**Dimension**|**Crowdsourcing**||**Expert Annotation**|
|---|---|---|---|
|Cost per item|Low (0_._01_−−_0.10)||High (1_−−_50)|
|Throughput|Very high||Low|
|Domain knowledge|Low||High|
|Consistency|Variable||High|
|Suitable tasks|Simple preference, fuency||Technical accuracy, safety|
|Platforms|MTurk, Prolifc, Scale AI||Domain specialists, in-house|
|Quality control|Gold<br>examples,|attention|Calibration sessions, peer review|
||checks|||



For safety-critical evaluation (e.g., detecting harmful outputs, evaluating medical advice), expert annotation is non-negotiable. For large-scale preference collection (e.g., building a reward model training set), crowdsourcing with rigorous quality control is often the only feasible option.
