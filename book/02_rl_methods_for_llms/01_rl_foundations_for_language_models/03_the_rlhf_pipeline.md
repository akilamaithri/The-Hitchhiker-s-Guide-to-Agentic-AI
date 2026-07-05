---
title: "The RLHF Pipeline"
chapter: "RL Foundations for Language Models"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "124–124"
file_path: "book/02_rl_methods_for_llms/01_rl_foundations_for_language_models/03_the_rlhf_pipeline.md"
tags: []
---
## **4.3 The RLHF Pipeline**

The classic RLHF pipeline [9] consists of four stages:

1. **Supervised Fine-Tuning (SFT)** : Train a base model on high-quality demonstrations to produce a policy _π_ SFT that can follow instructions.

2. **Reward Model Training** : Collect human preference comparisons ( _yw ≻ yl_ for the same prompt) and train a reward model _Rϕ_ ( _x, y_ ) using the Bradley-Terry objective.

3. **RL Optimization** : Use the reward model as a signal to optimize the policy via PPO or GRPO, subject to a KL constraint against _π_ SFT.

4. **Evaluation and Iteration** : Evaluate the aligned model, collect new failure cases, and iterate.

For RLVR (reasoning/agentic training), stages 1–2 are replaced: the SFT model is trained on reasoning traces, and the reward model is replaced by a verifier (e.g., checking mathematical correctness). Stage 3 remains the same—PPO or GRPO optimization against the reward signal.

## **How LLM RL Differs from Classical RL**

The LLM setting differs from classical RL in important ways:

- **Deterministic transitions** : The “next state” is just the concatenation of previous tokens— no stochastic environment.

- **Sparse reward** : Feedback is typically given once at the end of generation (outcome reward) or at key steps (process reward).



- **Massive action space** : 32K–128K possible tokens at every step, but exploration is implicit via temperature sampling.

- **KL anchor** : LLM RL is constrained to stay close to the SFT policy, preventing reward hacking at the cost of reduced exploration.

- **No value function needed** : GRPO eliminates the critic network entirely, using grouprelative normalization of rewards instead.

These differences explain why PPO and GRPO dominate over DQN-style approaches for LLMs.
