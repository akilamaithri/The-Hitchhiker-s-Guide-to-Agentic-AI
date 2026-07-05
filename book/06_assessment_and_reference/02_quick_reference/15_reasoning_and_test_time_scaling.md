---
title: "Reasoning & Test-Time Scaling"
chapter: "Quick Reference"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "577–577"
file_path: "book/06_assessment_and_reference/02_quick_reference/15_reasoning_and_test_time_scaling.md"
tags: []
---
## **28.15 Reasoning & Test-Time Scaling**

|**Method**|**Compute Cost**|**Mechanism**|
|---|---|---|
|Chain-of-Thought (CoT)|1.5–3_×_ tokens|“Think step by step” in prompt|
|Self-Consistency|_N×_ generation|Sample _N_ CoT paths, majority vote on fnal|
|||answer|
|Tree-of-Thought (ToT)|_B × D×_ generation|BFS/DFS over reasoning tree; evaluate branches|
|Best-of-_N_|_N×_ generation|Sample _N_, score with RM, pick highest|
|Beam search (on reasoning)|_B×_ generation|Maintain top-_B_ partial reasoning chains|
|Budget forcing|Variable|Allocate more tokens to harder problems dynam-|
|||ically|
|Verifcation (ORM/PRM)|_N×_ gen + scoring|Generate _N_ solutions, rank by outcome/process|
|||RM|
