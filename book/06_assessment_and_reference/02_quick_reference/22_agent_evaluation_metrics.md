---
title: "Agent Evaluation Metrics"
chapter: "Quick Reference"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "579–580"
file_path: "book/06_assessment_and_reference/02_quick_reference/22_agent_evaluation_metrics.md"
tags: []
---
## **28.22 Agent Evaluation Metrics**

|**Metric**|**Formula / Defnition**|**Target**|
|---|---|---|
|Task Success Rate (TSR)|Correct completions / total|_>_85% (production)|
||tasks||
|Steps to completion|Avg agent actions per success-|Lower = more efcient|
||ful task||
|Cost per task|Total tokens _×_ price/token|Budget-dependent|
|Latency (TTFC)|Time from request to frst use-|_<_5s for interactive|
||ful output||
|Tool call accuracy|Correct tool selections / total|_>_90%|
||calls||
|Recovery rate|Successful retries / initial fail-|_>_60%|
||ures||
|Human escalation rate|Tasks requiring human / total|_<_15%|
||tasks||
