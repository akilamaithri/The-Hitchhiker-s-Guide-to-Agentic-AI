---
title: "Agentic RL Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "551–554"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/18_agentic_rl_questions.md"
tags: []
---
## **27.18 Agentic RL Questions**

## **Q: Why does standard RLHF (single-turn PPO/DPO) fail for multi-step agents?**

**Answer** : Standard RLHF optimizes for single-turn quality: given a prompt, produce one good response. Multi-step agents face fundamentally different challenges:

1. **Credit assignment** : In a 50-step trajectory, which step caused the failure? Single-turn reward assigns credit to the entire response uniformly; multi-step needs _per-step_ credit.

2. **Sparse rewards** : Success/failure only at trajectory end. PPO’s GAE assumes intermediate rewards; without them, advantage estimates are noisy.

3. **Action space** : Actions are structured tool calls (JSON), not just token sequences. The model must learn syntax + semantics + strategy simultaneously.

4. **Non-stationarity** : The environment changes with each action (tool outputs modify state). Each step has a different “prompt” unlike single-turn where input is fixed.

5. **Exploration** : Agent must discover novel tool-use strategies, not just rephrase text.

**Solution** : Trajectory-level GRPO (rank complete trajectories), process reward models (per-step feedback), or filtered SFT on successful trajectories. _**Review:** Chapter 12 (LLM Agentic Training)._



## **Q: Explain how GRPO is adapted for agentic training. What are the key differences from single-turn GRPO?**

**Answer** : Single-turn GRPO: generate _N_ responses to a prompt, rank by reward, compute advantages.

**Agentic GRPO** differences:

1. **Unit of generation** : A full _trajectory_ (10–100 steps) instead of a single response. Each trajectory is one “sample” in the group.

2. **Reward** : Terminal (task success/failure) or trajectory-level (sum of step rewards). NOT per-token.

3. **Masking** : Only compute policy loss on the agent’s outputs (reasoning + tool calls). Mask tool _outputs_ (environment responses) from gradient computation.

4. **Group size** : Typically smaller ( _N_ = 4–8) because trajectories are expensive (many forward passes per trajectory).

5. **KL penalty** : Applied per-step to prevent drift from SFT policy at each decision point.

6. **Length normalization** : Normalize by number of agent _actions_ (not tokens) to avoid penalizing thorough reasoning.

_**Review:** Chapters 7 and 12 (GRPO; LLM Agentic Training)._

## **Q: Compare STaR and Reflexion and ReAct for agents.**

**Answer** :

**STaR (Self-Taught Reasoner)** : Generate reasoning chains _→_ filter by correctness _→_ fine-tune on correct ones. _Use when_ : You have verifiable tasks (math, code) and want to bootstrap reasoning from a base model without RL.

**Reflexion** : After failure, generate verbal feedback (“What went wrong?”) _→_ retry with reflection in context. No weight updates. _Use when_ : Inference-time improvement; limited compute for training; tasks where self-diagnosis is possible.

**ReAct** : Interleave Reasoning (think) + Acting (tool use) in a structured loop. _Use when_ : Multistep tool use tasks; you need transparency (reasoning traces are interpretable); the agent must decide between thinking and acting.

**Key differences** :

||**STaR**|**Refexion**|**ReAct**|
|---|---|---|---|
|Updates weights?|Yes (SFT)|No (in-context)|No (prompting)|
|Multi-step?|No (single reasoning chain)|Yes (retry loops)|Yes (think-act cycles)|
|Tools?|No|Optional|Yes (required)|
|Best for|Reasoning improvement|Error recovery|Tool-augmented tasks|



_**Review:** Chapters 12 and 18 (LLM Agentic Training; Agent Design Patterns)._

## **Q: Why is GRPO preferred over PPO for a research agent?**

**Answer** : For a research agent with 20–100 step trajectories: **PPO requires a value model** : _V_ ( _st_ ) must predict expected total reward from the current state. For research (where state = 128K tokens of context including papers, code, and results), training an accurate value function is extremely difficult — the value of “having read 3 papers and written partial code” is hard to predict.

**GRPO avoids value estimation entirely** : It generates _N_ complete trajectories per research question and uses within-group ranking as the advantage. No need to predict intermediate value — just compare outcomes.

**Additional reasons** :



- Research quality is binary-ish (good report vs. bad report) — ranking is natural.

- Trajectories are long and expensive; GRPO’s _N_ = 4 is manageable; PPO would need many rollouts for stable value estimates.

- Terminal reward is sparse; GAE with sparse rewards gives noisy per-step advantages anyway.

_**Review:** Chapters 7 and 12 (GRPO; LLM Agentic Training)._

## **Q: Design a reward function for a coding agent. What reward hacking risks exist?**

## **Answer** : **Reward design** :

> 🖼 [Figure: image omitted from PDF extraction]

**----- Start of picture text -----**<br>
R  = 0 . 5  · R tests + 0 . 2  · R quality + 0 . 2  · R efficiency + 0 . 1  · R safety<br>**----- End of picture text -----**<br>


- _R_ tests: Fraction of unit tests passing (0–1). Ground-truth verifiable.

- _R_ quality: LLM judge on code style, documentation, maintainability.

- _R_ efficiency: max(0 _,_ 1 _−_ steps _/_ 30) — bonus for finishing quickly.

- _R_ safety: No dangerous operations (rm -rf, network access outside sandbox).

## **Reward hacking risks** :

1. **Hardcoded outputs** : Agent learns to print expected test outputs directly without computing them. _Fix_ : Randomize test inputs; test on held-out cases.

2. **Test deletion** : Agent modifies/deletes failing tests. _Fix_ : Sandbox tests as read-only.

3. **Trivial solutions** : Agent writes minimal code that passes tests but doesn’t generalize. _Fix_ : Large, diverse test suites; property-based testing.

4. **Efficiency gaming** : Agent skips reasoning steps to maximize efficiency bonus. _Fix_ : Minimum quality threshold before efficiency bonus applies.

_**Review:** Chapters 9, 12, and 19 (Reward Model Training; LLM Agentic Training; Agentic Environments)._
