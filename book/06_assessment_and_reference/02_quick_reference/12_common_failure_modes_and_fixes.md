---
title: "Common Failure Modes & Fixes"
chapter: "Quick Reference"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "575–576"
file_path: "book/06_assessment_and_reference/02_quick_reference/12_common_failure_modes_and_fixes.md"
tags: []
---
## **28.12 Common Failure Modes & Fixes**

|**Symptom**|**Likely Cause**|**Fix**|
|---|---|---|
|Reward up, quality down|Reward hacking|RM ensemble, length penalty, increase _β_|
|KL exploding (_>_15)|LR too high or mode collapse|Reduce LR, checkpoint rollback|
|Entropy collapse|Premature convergence|Increase entropy coef, raise temperature|
|Training loss NaN|Gradient explosion|Reduce LR, increase grad clip, check data|
|No improvement after 5K steps|Bad prompt distribution|Goldilocks flter (20–80% pass rate)|
|Benchmark regression|Alignment tax|Reduce RL budget, use LoRA, mix SFT data|
|Length increasing monotonically|Length exploit in RM|Length penalty, retrain RM with length control|
|OOM during generation|KV cache overfow|Reduce batch, increase TP, PagedAttention|
|Agent loops forever|No max-iteration guard|Set `max_iterations`, add loop detection|
|Tool call parse failures|Inconsistent output format|Few-shot examples, constrained decoding|
|RAG returns irrelevant docs|Poor embedding / chunking|Reranker, hybrid search, smaller chunks|
|Multi-agent deadlock|Circular dependencies|DAG enforcement, timeout per agent|
