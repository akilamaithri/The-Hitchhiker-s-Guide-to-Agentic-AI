---
title: "Practical and Debugging Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "526–534"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/04_practical_and_debugging_questions.md"
tags: []
---
## **27.4 Practical and Debugging Questions**

**Q11: Reward score is increasing but model quality is declining. Diagnose and fix. Answer** : Classic **reward hacking / Goodhart’s Law** . **Diagnostic protocol** :

1. **Check response length** : Plot mean length over training. Growing monotonically? = Length exploit (RM gives higher scores to longer responses).

2. **Check KL divergence** : _>_ 15? = Policy has diverged too far from reference. Lost capabilities.

3. **Check diversity** : Unique trigrams per response. Dropping? = Mode collapse (repeating same high-reward pattern).

4. **Manual inspection** : Read 20 highest-reward responses. What pattern do they share? (e.g., all start with “Great question!”, all use bullet points, excessive hedging).



5. **Win-rate** : Evaluate against SFT baseline on held-out prompts. If flat/declining while RM rises = confirmed exploit.

## **Immediate fixes** :

- Roll back to last checkpoint where win-rate was improving

- Increase _β_ by 2–3 _×_ (stronger KL penalty)

- Add explicit length penalty: _r[′]_ = _r −_ 0 _._ 001 _·_ max(0 _,_ len _−_ 500)

**Structural fixes (prevent recurrence)** :

- RM ensemble: Train 3–5 RMs on different data splits. Use min or mean. Exploits are model-specific.

- RM refresh: Every 2000 steps, generate from current policy, get human labels, retrain RM.

- Multi-objective reward: Combine helpfulness + harmlessness + conciseness with separate RMs.

- Early stopping on win-rate (not RM score). The metric you optimize should differ from training signal.

_**Review:** Chapters 9 and 11 (Reward Model Training; System Architecture)._

## **Q12: How do you decide the prompt distribution for RL training?**

**Answer** : Prompt quality is the most underrated factor in RLHF. Bad prompts = no learning signal.

**Composition (my default mix)** :

- 40% real user traffic (represents actual use cases)

- 30% synthetic (LLM-generated, fills gaps in coverage — rare topics, edge cases)

- 20% curriculum (graduated difficulty — start easy, increase complexity as model improves)

- 10% adversarial (red-team prompts, jailbreak attempts, ambiguous instructions)

## **Critical: The Goldilocks Filter** :

1. For each candidate prompt, generate 4–8 responses with current model.

2. Score with RM. Compute pass rate (fraction above threshold).

3. Keep only prompts with 20–80% pass rate:

   - _<_ 20%: Too hard. Model almost always fails _→_ all negative advantages _→_ no useful gradient.

   - _>_ 80%: Too easy. Model almost always succeeds _→_ all positive advantages _→_ no contrast.

   - 20–80%: Perfect. Mix of successes and failures _→_ clear signal about what works.

4. Re-filter every 500 training steps (model improves, difficulty distribution shifts).

**Topic diversity** : Ensure no single topic dominates ( _<_ 10% per category). Use embedding clustering to verify coverage. Otherwise the model over-optimizes for dominant topics. _**Review:** Chapters 7 and 9 (GRPO; Reward Model Training)._



## **Q13: LoRA vs full fine-tuning for RLHF. When would you use each?**

## **Answer** :

**LoRA** (Low-Rank Adaptation, _r_ =64, _α_ =16):

- Trainable params: _∼_ 0.2% of model (200M for 70B)

- Memory savings: No separate reference model needed (base model = reference)! Saves 140GB.

- Stability: Inherently more stable (low-rank constraint limits how far policy can drift)

- Speed: Faster per-step (fewer params to update), but may need more steps

- Quality ceiling: 90–95% of full FT quality typically

## **Full fine-tuning** :

- All parameters updated. Maximum expressiveness.

- Needs separate reference model copy (140GB for 70B). Or very frequent checkpointing to “anchor.”

- Higher risk of catastrophic forgetting. Need lower LR (3 _×_ lower than LoRA) and stronger _β_ .

- Better when: large distributional shift needed (new language, very different style), LoRA hits capacity limit.

## **My decision framework** :

1. Start with LoRA ( _r_ =64). It’s 3 _×_ cheaper and more stable.

2. Monitor gradient norms on LoRA matrices. If consistently _>_ 1.0 (high relative to parameter count): LoRA is capacity-limited.

3. Switch to full FT only when: win-rate plateaus AND gradient analysis suggests capacity limitation.

4. For full FT: use LR _/_ 3, _β ×_ 2, more frequent checkpointing, and early stopping based on win-rate.

**Hybrid** : LoRA for alignment/safety (small behavioral shift) + Full FT for capabilities/reasoning (large shift needed).

_**Review:** Chapters 1 and 10 (LLM Architecture; SFT Best Practices)._

## **Q14: Process Reward Models (PRM) vs Outcome Reward Models (ORM). Design a PRM system.**

## **Answer** :

- **ORM** : Scores the final answer only. “Is the response good overall?” Simple but can’t identify _where_ reasoning went wrong.

- **PRM** : Scores each intermediate step. “Is step 3 of this derivation correct?” Much more informative but harder to train.

## **PRM advantages for reasoning** :

- Identifies exactly where reasoning fails (step-level credit assignment)

- Enables tree search: expand only branches with high step scores

- Less reward hacking: can’t get high score from wrong steps + lucky final answer



- PRM + best-of-N beats ORM + best-of-N by 10–20% on MATH benchmarks

## **Training a PRM** :

1. **Data collection** (Monte Carlo approach):

   - For each problem, generate reasoning trace step by step

   - At each step _k_ , complete the solution _M_ times ( _M_ = 32) from that point

   - Step score = fraction of completions that reach correct answer

   - Steps where score drops significantly = the “mistake” steps

2. **Labeling** : Step is “correct” if its completion rate _>_ 50%, “incorrect” if _<_ 20%.

3. **Model** : Same architecture as base model + classification head per token position. Train with binary cross-entropy on step labels.

4. **Inference** : Score each step. If any step scores _<_ 0.3, flag the trace as flawed.

**Using PRM in RLHF** : Per-token rewards from PRM feed directly into GAE. Each token gets immediate feedback, not just end-of-sequence. This dramatically improves credit assignment for long reasoning chains.

_**Review:** Chapters 9 and 13 (Reward Model Training; RL for Large Reasoning Models)._

## **Q15: How do you evaluate whether RL actually improved the model?**

**Answer** : Multi-faceted evaluation (no single metric captures “quality”):

**1. Win-rate** (most important, most reliable):

   - 500+ diverse prompts. LLM judge (GPT-4 or Claude) picks winner in blind A/B comparison vs SFT baseline.

   - Target: _>_ 55% win-rate = meaningful improvement. _>_ 65% = strong improvement.

   - Use position-debiasing (swap A/B order, average). Report confidence intervals.

**2. Capability benchmarks** (regression detection):

   - MMLU (knowledge), HumanEval (code), MATH (reasoning), MT-Bench (multi-turn).

   - Any _>_ 2% drop = concerning alignment tax. Investigate which categories degraded.

**3. Category-specific evals** :

   - Safety: refusal rate on harmful prompts (should increase)

   - Truthfulness: TruthfulQA score (should increase or stay flat)

   - Helpfulness: task completion rate on instruction-following benchmarks

**4. Distributional metrics** :

   - Response length distribution (shouldn’t shift dramatically)

   - Vocabulary diversity (unique tokens per response)

   - Format compliance (if trained for specific format)

**5. Human evaluation** (gold standard, expensive):



- Blind A/B with 3+ skilled annotators per example. Inter-annotator agreement _>_ 70%.

- Only for final model selection, not during training (too slow/expensive).

**Red flags** : RM score up + win-rate flat = reward hacking, not real improvement. Win-rate up + benchmarks down = alignment tax too high, reduce RL strength. _**Review:** Chapter 14 (LLM Evaluation)._

## **Q16: Describe the reward model training pipeline end-to-end.**

## **Answer** :

## **Phase 1 — Data Generation** :

- Collect 50K–100K diverse prompts (real traffic + synthetic)

- Generate 4–8 responses per prompt at varying temperatures (0.3, 0.7, 1.0) and from multiple models (diversity is key — if all responses are similar, preferences are uninformative)

- Total: 200K–800K candidate responses

## **Phase 2 — Preference Collection** :

- Option A (expensive, best quality): Human annotators compare pairs. 3 annotators per pair. Cost: $2–5 per comparison.

- Option B (cheap, 85–90% agreement with humans): LLM judge (GPT-4/Claude). 10 _×_ cheaper. Good for scale.

- Format: (prompt, chosen response, rejected response). Pairs with annotator disagreement ( _<_ 70% agreement) are discarded.

- Final dataset: 100K–500K pairs.

## **Phase 3 — Training** :

- Architecture: Same as base LLM + scalar head (one regression output per sequence).

- Loss: _L_ = _−_ E[log _σ_ ( _r_ ( _x, yw_ ) _− r_ ( _x, yl_ ))] (Bradley-Terry).

- Training: **1 epoch only!** RMs overfit extremely fast. Validation accuracy 68–75% is good (higher often means overfitting to annotation artifacts).

- Tricks: Center rewards around 0 (subtract running mean). Check for length bias (if correlation between length and score _>_ 0.3, add length penalty to training).

## **Phase 4 — Validation** :

- Hold-out preference pairs: accuracy should be 68–75%.

- Agreement with humans on new data: _>_ 80%.

- Length bias check: correlation between response length and RM score should be _<_ 0.2.

- Consistency check: same prompt, paraphrased responses should get similar scores.

## _**Review:** Chapter 9 (Reward Model Training)._



## **Q17: What happens when KL divergence explodes? Root cause and fix.**

> 🖼 [Figure: image omitted from PDF extraction]

**----- Start of picture text -----**<br>
Answer :<br>**----- End of picture text -----**<br>


**What KL measures** : Average log-ratio between current policy and reference: _D_ KL = E _y∼πθ_ [log( _πθ_ ( _y|x_ ) _/π_ ref( _y|x_ ))]. KL=0 means identical to reference. KL=10 means the policy puts 10 nats more probability on its preferred outputs. **Healthy range** : 3–10 during training. Slowly increasing is fine. Sudden spike = problem. **Root causes of KL explosion** :

1. **Learning rate too high** : Policy takes giant step, diverges from reference. Fix: reduce LR by 2–5 _×_ .

2. **Reward hacking** : Found an exploit that gets high reward far from reference behavior. Fix: increase _β_ , add RM ensemble.

3. **Mode collapse** : Policy concentrates on one response template. KL is high at that template, low everywhere else. Fix: increase entropy bonus, increase temperature.

4. **Bad batch** : One unlucky batch with extreme advantages pushed the policy. Fix: gradient clipping, reduce mini-batch size.

5. **Value function diverged** : Wrong advantage estimates cause wrong updates. Fix: reduce value function LR, or switch to GRPO (no value function).

## **Recovery protocol** :

1. Detect: KL _>_ 15 for 50+ steps, or KL jumps _>_ 5 in one step.

2. Immediate: Load last clean checkpoint (KL _<_ 10).

3. Adjust: Reduce LR by 50%. Increase _β_ by 2 _×_ . Lower cliprange to 0.1.

4. Resume: Monitor closely for first 200 steps.

_**Review:** Chapters 5 and 7 (PPO; GRPO)._

**Q18: Compare monolithic vs decoupled RLHF architectures. When does each make sense?**

## **Answer** :

**Monolithic** (TRL default: single process, all models on same GPUs):

- Pros: Simple code. No distributed systems complexity. Easy debugging.

- Cons: GPUs idle 60% of time (compute idle during gen, bandwidth idle during training). Doesn’t scale past _∼_ 16 GPUs efficiently. All models compete for same memory.

- Use when: Model _≤_ 13B, single node, research/prototyping.

**Semi-decoupled** (vLLM gen + FSDP training, same cluster):

   - Pros: Better utilization (gen and training can partially overlap). Scales to 64 GPUs.

   - Cons: Still shares hardware, can’t optimize independently. More complex than monolithic.

   - Use when: 13B–70B, 2–8 nodes, production experiments.

- **Fully decoupled** (separate clusters connected by queues):

   - Pros: Each cluster optimized for its workload. Gen scales independently from training. Gen cluster is stateless (trivial fault tolerance). Scales to hundreds of GPUs.



- Cons: Distributed systems complexity. Weight staleness. Queue management. Network overhead.

- Use when: _≥_ 70B production training. Need scale, fault tolerance, high utilization.

**The key insight** : Generation is bandwidth-bound, training is compute-bound. Same hardware can’t optimize for both. Decoupling lets gen nodes have: more memory bandwidth, INT8 weights, large batch. Training nodes have: full BF16 precision, Flash Attention, FSDP sharding. _**Review:** Chapter 11 (System Architecture & Infrastructure at Scale)._

## **Q19: How do you set up curriculum learning for RL training?**

**Answer** : Curriculum = gradually increasing difficulty so the model learns progressively. **Why it matters** : If you throw the hardest prompts at a weak model, it gets all-negative rewards _→_ no learning signal (everything is equally bad). If you start easy, the model develops basic capabilities, then builds on them.

## **Implementation** :

1. **Difficulty scoring** : Rate each prompt by current model’s pass rate (from Goldilocks filtering). Easy = _>_ 80% pass, Medium = 30–80%, Hard = _<_ 30%.

2. **Schedule** : Steps 0–1000: 70% easy, 20% medium, 10% hard. Steps 1000–5000: 30% easy, 50% medium, 20% hard. Steps 5000+: 10% easy, 40% medium, 50% hard.

3. **Dynamic adjustment** : Every 500 steps, re-evaluate difficulty distribution. Prompts the model has “mastered” (pass rate _>_ 95%) get retired. New harder prompts are introduced.

4. **For GRPO specifically** : Curriculum ensures groups always have a mix of successes and failures. Without curriculum, hard prompts give all-zero groups (useless).

**Evidence** : DeepSeek-R1 used implicit curriculum — starting with easy math/code problems, the model developed basic reasoning, then solved progressively harder problems without explicit scheduling.

_**Review:** Chapters 7 and 12 (GRPO; LLM Agentic Training)._

**Q20: You have a budget of 64 A100-80GB GPUs and need to RL-train a 70B model. Design the allocation.**

**Answer** : 8 nodes _×_ 8 GPUs = 64 total. Need to split across generation, scoring, and training. **My allocation** :

- **Generation** : 24 GPUs (3 nodes). 6 vLLM instances with TP=4. INT8 weights = 70GB/model, leaves room for KV cache. Continuous batching, batch _≈_ 128 total.

- **Scoring** : 8 GPUs (1 node). RM (INT8, TP=4) + Reference model (INT8, TP=4) on same node. Or share 4 GPUs with TP=4 alternating between RM and ref.

- **Training** : 32 GPUs (4 nodes). FSDP across all 32. Each GPU holds _∼_ 70B/32 = 2.2GB params + optimizer fraction. Plenty of headroom for activations. Gradient checkpointing for safety.

## **Expected throughput** :

- Generation: 6 instances _× ∼_ 80 responses/min = 480 responses/min

- Training: Batch of 128, one step every _∼_ 15s (training only, no gen wait)

- Overlap: While training step _N_ (15s), generation produces _∼_ 120 responses for step _N_ + 1. Perfect pipeline.



**Bottleneck analysis** : Generation takes _∼_ 45s for 128 responses. Training takes _∼_ 15s. Scoring takes _∼_ 5s. Generation is bottleneck. Could move 8 GPUs from training to gen (40 gen, 24 training) to balance, but then training is bottleneck. Current allocation is near-optimal.

**Alternative if memory-tight** : Move scoring onto training nodes (time-share: score during gen, train during training). Saves 8 GPUs. Slightly worse pipelining but works. _**Review:** Chapters 2 and 11 (Systems Foundations; System Architecture)._
