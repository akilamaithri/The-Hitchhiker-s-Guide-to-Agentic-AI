---
title: "Systems & Parallelism"
chapter: "Quick Reference"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "573–573"
file_path: "book/06_assessment_and_reference/02_quick_reference/04_systems_and_parallelism.md"
tags: []
---
## **28.4 Systems & Parallelism**

|**Formula**|**Value (70B, BF16)**|||**Description**|
|---|---|---|---|---|
|Model memory|2_P_ bytes|||140 GB (weights only)|
|Adam optimizer|2_P ×_4 bytes (m + v)|||280 GB|
|Full training footprint|_∼_8_P_ bytes|||560 GB (weights + opt + grad)|
|FSDP memory/GPU|8_P/N_GPUs|||70 GB with 8 GPUs|
|Gen arithmetic intensity|2_P/_2_P_ = 1 FLOP/byte|||Heavily memory-bound|
|Token rate (gen)|HBM_BW _/_(2_P_)|||_∼_14 tok/s (A100, batch=1)|
|TP AllReduce / layer|2_×_2_· T−_1<br>_T_<br>_· bsd_ bytes|||_∼_188 MB (70B, TP=8)|
|PP bubble fraction|(_P −_1)_/_(_P_ +_M −_1)|||_P_=stages, _M_=micro-batches|
|MFU|observed_toks<br>_×_|6_P_|/|Target: _>_40%|
||peak_FLOPS||||
