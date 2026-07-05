---
title: "RL for Large Reasoning Models Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "554–556"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/20_rl_for_large_reasoning_models_questions.md"
tags: []
---
## **27.20 RL for Large Reasoning Models Questions**

## **Q: Why does DeepSeek-R1 not use a Process Reward Model despite training on long reasoning chains?**

**Answer** : DeepSeek-R1 uses only **outcome-based rewards** (accuracy + format) for several reasons:

1. **Verifiable tasks** : Math and code have deterministic ground-truth answers. The binary accuracy reward provides sufficient signal even for long chains.

2. **PRM failure modes** : Step-level reward models introduce their own reward hacking — the model can learn to produce steps that “look correct” to the PRM without actually being correct.

3. **GRPO’s group normalization** : By sampling _G_ completions per prompt and normalizing advantages within each group, GRPO naturally provides relative signal about which reasoning _strategies_ work, even without per-step rewards.

4. **Emergent self-correction** : With outcome-only rewards, the model learns to self-correct within chains (the “aha moment”), which wouldn’t emerge if per-step rewards micromanage the reasoning process.

**Key insight** : The verifiability of the task domain is what makes PRMs unnecessary — for subjective tasks (creative writing), outcome-only rewards may not suffice. _**Review:** Chapter 13 (RL for Large Reasoning Models)._

## **Q: Explain the test-time compute scaling law and its implications for model deployment**

**Answer** : The test-time compute scaling law states:

Accuracy( _C_ train _, C_ test) _≈ f_ ( _α_ log _C_ train + _β_ log _C_ test)

**Implications** :

1. **Compute equivalence** : A 7B model with 64 _×_ more inference tokens can match a 70B



model with 1 _×_ tokens on reasoning tasks.

2. **Adaptive allocation** : Easy questions get short chains (cheap); hard questions get long chains (expensive). Average cost is lower than always using a large model.

3. **Deployment flexibility** : Instead of one large model, deploy a smaller reasoning model and scale inference compute per-query based on difficulty.

4. **Diminishing returns** : The log relationship means doubling test-time compute gives diminishing accuracy gains — there’s an optimal allocation between training and inference compute.

**The “overthinking” failure** : Very long chains can _decrease_ accuracy due to error accumulation and attention dilution. Optimal chain length depends on problem difficulty. _**Review:** Chapter 13 (RL for Large Reasoning Models)._

## **Q: How does MCTS (Monte Carlo Tree Search) apply to LLM reasoning?**

**Answer** : MCTS for reasoning treats each partial solution as a tree node: **Four phases per iteration** :

- ln _N_ (parent)

- 1. **Selection** : Navigate from root using UCB: UCB( _s_ ) = _Q_ ( _s_ ) + _c_ ~~�~~ _N_ ( _s_ ) 2. **Expansion** : Generate new reasoning steps (child nodes) from the LLM

3. **Simulation** : Complete the solution from the new node (rollout)

4. **Backpropagation** : Update Q-values along the path based on final correctness

## **Key differences from game MCTS** :

- **Branching factor** : Reasoning has enormous branching factor (any next sentence is possible). Practical implementations use the LLM’s top-k outputs to limit branches.

- **Value function** : A trained PRM estimates partial solution quality, replacing random rollouts.

- **Step granularity** : Each “step” might be one sentence, one equation, or one logical inference

- — choosing granularity matters.

**Used by** : AlphaProof (math olympiad), and hypothesized for OpenAI o1/o3’s hidden reasoning. _**Review:** Chapter 13 (RL for Large Reasoning Models)._

## **Q: Compare distillation vs direct RL for creating small reasoning models**

## **Answer** :

**Distillation** (DeepSeek-R1-Distill approach):

- Generate reasoning chains from large model (R1-671B)

- SFT small model on these chains

- Result: Small model mimics large model’s reasoning _format_

- Pro: Cheap (just SFT). Con: May learn surface patterns not true reasoning.

**Direct RL** on small model:

- Train small model with GRPO/PPO against verifiable rewards



- Model discovers its own reasoning strategies

- Pro: Genuine capability. Con: Much more compute; may not converge for very small models.

**Empirical finding** : R1-Distill-7B (distilled) outperforms direct-RL-7B on most benchmarks. The reasoning chains from the large model provide such strong supervision that SFT alone is competitive. However, distilled models show less generalization to truly novel problem types. **Best practice** : Distill first (cheap baseline), then optionally run RL on the distilled model for further gains (“distill + RL” combo used by Qwen). _**Review:** Chapter 13 (RL for Large Reasoning Models)._
