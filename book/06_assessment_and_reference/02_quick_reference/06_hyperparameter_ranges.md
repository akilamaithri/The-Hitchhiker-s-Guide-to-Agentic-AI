---
title: "Hyperparameter Ranges"
chapter: "Quick Reference"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "573–574"
file_path: "book/06_assessment_and_reference/02_quick_reference/06_hyperparameter_ranges.md"
tags: []
---
## **28.6 Hyperparameter Ranges**

|**Parameter**|**Typical Range**|**Default**|**Notes**|
|---|---|---|---|
|_β_ (DPO/KTO)|0.05–0.5|0.1|Higher = more conservative|
|_ϵ_ (PPO clip)|0.1–0.3|0.2|Higher = more aggressive updates|
|_γ_ (GAE discount)|0.99–1.0|1.0|Use 1.0 for episodic tasks|
|_λ_ (GAE)|0.9–0.99|0.95|Lower = more biased, less variance|
|KL coef (_β_KL)|0.01–0.2|0.05|Auto-adapt to target KL _≈_5–8|
|LR (RLHF)|1e-7 – 5e-6|5e-7|Much lower than pre-training|
|LR (SFT)|1e-5 – 5e-5|2e-5|Standard fne-tuning range|
|LoRA rank _r_|8–128|16–64|Higher _r_ = more capacity, more|
||||memory|
|LoRA alpha _α_|_r_ – 2_r_|2_r_|Scaling factor; _α/r_ is the efective|
||||scale|
|Temperature (gen)|0.6–1.0|0.7|Lower = less diverse candidates|
|Num generations _K_|4–64|4–16|For GRPO/Online DPO/Best-of-N|
|Grad clip norm|0.5–2.0|1.0|Prevents gradient explosion|
