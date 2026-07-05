---
title: "Optimization and Training Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "539–541"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/08_optimization_and_training_questions.md"
tags: []
---
## **27.8 Optimization and Training Questions**

## **Q34: Explain Adam vs AdamW. Why does the difference matter for LLMs?**

ˆ **Answer** : **Adam with L2 regularization** : _θt_ +1 = _θt − α ·_ ( _m_ ˆ _t/_ ( _[√] vt_ + _ϵ_ ) + _λθt_ ). The weight decay term _λθt_ is _inside_ the adaptive scaling. Parameters with large gradients (large _vt_ ) get _less_ weight decay (divided by _[√] vt_ ). This is not true weight decay — it’s scale-dependent.

**AdamW (decoupled weight decay)** : _θt_ +1 = (1 _− αλ_ ) _θt − α · m_ ˆ _t/_ ( _[√] v_ ˆ _t_ + _ϵ_ ). Weight decay is applied _outside_ and _before_ the adaptive update. Every parameter gets the same proportional decay regardless of gradient history.

**Why it matters for LLMs** :

1. LLMs have parameters spanning many orders of magnitude (embedding layers vs attention vs FFN). Adam’s coupled L2 effectively penalizes small-gradient params more than largegradient ones — wrong behavior.

2. Decoupled WD provides uniform regularization across all layers, preventing some layers from growing unbounded while others over-shrink.

3. Empirically: AdamW gives 2–5% better perplexity on long pretraining runs compared to Adam+L2 with the same effective regularization.

**For RL specifically** : Often use _λ_ = 0 (no weight decay). The KL penalty provides regularization. But for SFT: _λ_ = 0 _._ 01–0 _._ 1 with AdamW is standard.

_**Review:** Chapter 1 (LLM Architecture and Optimization Methods)._



## **Q35: Why is learning rate warmup necessary? What happens without it?**

**Answer** : **The problem** : Adam’s second moment estimate _vt_ = _β_ 2 _vt−_ 1 + (1 _− β_ 2) _gt_[2][starts][at] ˆ _v_ 0 = 0. The bias correction _vt_ = _vt/_ (1 _− β_ 2 _[t]_[)][compensates][mathematically,][but][in][practice:]

- First few steps: _vt_ is based on 1–5 gradient samples. Highly inaccurate estimate of true variance.

- If a parameter happens to get a small gradient initially, _vt_ is tiny _→_ effective LR is huge _→_ catastrophic update.

- ˆ

- • The bias correction amplifies early updates: at step 1, _v_ 1 = _v_ 1 _/_ (1 _−_ 0 _._ 999) = 1000 _· v_ 1.

**Without warmup** : First 10–100 steps often have gradient spikes that permanently damage the model. Early representations get scrambled before the optimizer stabilizes.

**Warmup fix** : Start with LR _≈_ 0 and linearly increase to target over _W_ steps (typically 3–10% of training). By the time LR reaches full value, _vt_ has accumulated enough samples to be accurate. **Typical settings** :

- Pretraining: 2000 steps warmup ( _∼_ 1% of 200K steps)

- SFT: 100 steps warmup ( _∼_ 5% of 2000 steps)

- RL (PPO/GRPO): 20–50 steps warmup (short, model already stable from SFT)

_**Review:** Chapters 1 and 10 (LLM Architecture; SFT Best Practices)._

## **Q36: Compare learning rate schedules. Which would you choose for RL fine-tuning?**

**Answer** :

**Cosine decay** : _ηt_ = _η_ min +[1] 2[(] _[η]_[max] _[ −][η]_[min][)(1 +][ cos][(] _[πt/T]_[)).][Standard][for][pretraining][and][SFT.] Smooth decay, most time at moderate LR.

**Linear decay** : _ηt_ = _η_ max(1 _− t/T_ ). Simpler, similar results to cosine for short runs. **WSD (Warmup-Stable-Decay)** : Warmup _→_ constant LR for 80% _→_ rapid decay in last 20%. New standard for pretraining. The “stable” phase gives consistent learning; the final decay squeezes out remaining gains.

**Constant** : No decay. _ηt_ = _η_ max after warmup.

**For RL fine-tuning (PPO/GRPO), I’d choose: Constant with short warmup** . Reasons:

1. RL training length is highly unpredictable (you stop based on win-rate, not epochs).

2. Cosine/linear decay assumes you know the total steps in advance.

3. The LR is already very low (10 _[−]_[6] ), further decay makes updates invisible.

4. PPO’s adaptive KL controller already modulates the effective step size.

5. If you must decay: use linear decay over a generous budget, stop early when metrics plateau.

_**Review:** Chapters 1 and 5 (LLM Architecture; PPO)._

## **Q37: Why is gradient clipping critical for RL training but less important for SFT?**

**Answer** : **SFT** : Supervised loss is smooth and well-behaved. Gradient norms are consistent across batches (typically 0.1–1.0). Clipping at 1.0 rarely activates — it’s a safety net. **RL (PPO/GRPO)** : Gradient norms are highly variable because:

1. **Reward variance** : One batch might have all high-reward responses, next might have all low. The advantage _A_[ˆ] swings wildly.

2. **Ratio explosion** : If a rare token’s probability changed a lot, _rt_ = _π_ new _/π_ old can be very



large _→_ large gradient before clipping kicks in.

3. **Sparse reward** : In GRPO with binary rewards, some prompts give all-correct (advantage _≈_ 0) then suddenly a hard prompt gives extreme advantages.

4. **KL term** : The KL penalty gradient can spike when policy diverges.

**Without clipping** : A single bad batch can produce a gradient 100 _×_ normal magnitude _→_ destroys the model in one step. Recovery is impossible (catastrophic forgetting of all pretraining). **Typical setting** : `max_grad_norm=1.0` . Some use 0.5 for extra safety in early RL training. The norm is computed globally across all parameters (not per-layer).

**Monitoring** : If clipping activates more than 20% of steps, your LR is probably too high or your batch size too small.

_**Review:** Chapters 5 and 7 (PPO; GRPO)._

## **Q38: BF16 vs FP16 for training. When does the choice matter?**

## **Answer** :

**FP16** : 1 sign + 5 exponent + 10 mantissa bits. Range: _±_ 65504. Precision: _∼_ 3.3 decimal digits. **BF16** : 1 sign + 8 exponent + 7 mantissa bits. Range: _±_ 3 _._ 4 _×_ 10[38] (same as FP32!). Precision: _∼_ 2.4 decimal digits.

**Why BF16 wins for LLMs** :

1. **No loss scaling needed** : FP16’s small range ( _±_ 65K) means gradients and activations frequently overflow/underflow. Requires dynamic loss scaling (multiply loss by 1024, divide gradients back). BF16 has FP32’s range — overflow is essentially impossible.

2. **Simpler code** : No loss scaler, no inf/nan checking, no dynamic scaling adjustment.

3. **Critical for RL** : RL gradients are noisier and spikier than SFT. FP16 loss scaling often fails (picks wrong scale, causes NaN). BF16 “just works.”

**When FP16 might be better** : If you need maximum precision (some scientific computing tasks) and can manage the loss scaling. FP16 has 3 more mantissa bits = slightly more accurate results. **FP32 master weights** : Even with BF16 forward/backward, accumulate gradient updates in FP32 to prevent rounding errors from compounding over thousands of small steps. Standard practice for all LLM training.

_**Review:** Chapter 2 (Systems Foundations for LLMs)._
