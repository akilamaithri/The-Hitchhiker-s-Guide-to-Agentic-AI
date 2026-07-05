---
title: "Roadmap of This Part"
chapter: "RL Foundations for Language Models"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "124–125"
file_path: "book/02_rl_methods_for_llms/01_rl_foundations_for_language_models/04_roadmap_of_this_part.md"
tags: []
---
## **4.4 Roadmap of This Part**

The chapters ahead build the complete RL-for-LLMs toolkit:

1. **PPO** (Chapter 5) — The clipped surrogate objective, GAE for advantage estimation, the critic network, and the full RLHF training loop. The workhorse behind GPT-4 and Claude.

2. **DPO** (Chapter 6) — Bypassing RL entirely by converting preferences into a contrastive supervised loss. Simpler but less flexible than online RL.

3. **GRPO** (Chapter 7) — DeepSeek’s critic-free algorithm that uses group-level reward normalization. The method behind DeepSeek-R1 and the dominant choice for reasoning model training.

4. **Preference optimization variants** (Chapter 8) — Online DPO, KTO, Best-of-N, and guidance on method selection.

5. **Reward modeling** (Chapter 9) — Bradley-Terry models, process vs. outcome rewards, rule-based rewards for RLVR, and multi-objective combinations.

6. **SFT best practices** (Chapter 10) — Sequence packing, chat templates, data mixing, and how SFT quality determines the RL ceiling.

7. **Systems engineering** (Chapter 11) — Distributed training at scale: parallelism strategies, generation–training decoupling, and infrastructure for hundreds of GPUs.


## **Chapter 5**

## **— PPO Proximal Policy Optimization**
