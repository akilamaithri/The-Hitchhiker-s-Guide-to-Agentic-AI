---
title: "TRL API Quick Reference"
chapter: "Quick Reference"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "574–574"
file_path: "book/06_assessment_and_reference/02_quick_reference/07_trl_api_quick_reference.md"
tags: []
---
## **28.7 TRL API Quick Reference**

|**Trainer**|**Method**|**Key Confg**|**Data Format**|
|---|---|---|---|
|`SFTTrainer`|Supervised FT|`packing,`|prompt + completion|
|||`max_seq_length`||
|`RewardTrainer`|Reward model|`center_rewards_coefficient`<br>prompt + chosen + rejected||
|`PPOTrainer`|PPO|`init_kl_coef,`|prompts (online gen)|
|||`target_kl,`||
|||`cliprange`||
|`DPOTrainer`|DPO/IPO|`beta,`|prompt + chosen + rejected|
|||`loss_type="sigmoid"/"ipo"`||
|`GRPOTrainer`|GRPO|`num_generations,`|prompts + reward_fn|
|||`beta, use_vllm`||
|`OnlineDPOTrainer`|Online DPO|`num_generations,`|prompts (online gen)|
|||`reward_model_path`||
|`KTOTrainer`|KTO|`desirable_weight,`|prompt + completion + label|
|||`undesirable_weight`||
|`ORPOTrainer`|ORPO|`beta`|prompt + chosen + rejected|
|`Best-of-N (manual)`|Best-of-N|`n_samples`|prompts (inference)|
