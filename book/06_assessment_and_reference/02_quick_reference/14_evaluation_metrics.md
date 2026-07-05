---
title: "Evaluation Metrics"
chapter: "Quick Reference"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "576–577"
file_path: "book/06_assessment_and_reference/02_quick_reference/14_evaluation_metrics.md"
tags: []
---
## **28.14 Evaluation Metrics**

|**Metric**|**Range**|**What It Measures**|
|---|---|---|
|Perplexity|[1_, ∞_)|Model’s surprise; lower = better language mod-|
|||eling|
|Win Rate (vs. baseline)|[0_,_1]|Fraction of outputs preferred by judge/human|
|BLEU|[0_,_1]|_n_-gram overlap with reference (precision-focused)|
|ROUGE-L|[0_,_1]|Longest common subsequence with reference|
|Pass@_k_|[0_,_1]|Probability _≥_1 of _k_ code samples passes tests|
|MMLU / GPQA|[0_,_1]|Multi-choice accuracy on knowledge/reasoning|
|||benchmarks|
|HumanEval|[0_,_1]|Functional correctness of generated code|
|Faithfulness (RAG)|[0_,_1]|Fraction of claims supported by retrieved context|
|Context Relevancy|[0_,_1]|Fraction of retrieved content relevant to query|
|Answer Relevancy|[0_,_1]|Degree to which answer addresses the question|
