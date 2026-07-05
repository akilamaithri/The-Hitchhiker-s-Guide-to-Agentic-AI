---
title: "GRPO Variants and Advanced RL Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "534–536"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/05_grpo_variants_and_advanced_rl_questions.md"
tags: []
---
## **27.5 GRPO Variants and Advanced RL Questions**

## **Q21: What is DAPO and how does it improve over standard GRPO?**

**Answer** : DAPO (Dynamic Adaptive Policy Optimization) introduces 5 key modifications:

**1. Clip-Higher (asymmetric clipping)** : Standard PPO/GRPO clips both directions equally at _ϵ_ = 0 _._ 2. DAPO uses _ϵ_ low = 0 _._ 2 but _ϵ_ high = 0 _._ 28. This allows the model to _increase_ good action probabilities more aggressively while still restricting how much it suppresses bad ones. Intuition: exploration needs more room than exploitation.

**2. Overlong Filtering** : If a response hits the max length limit (truncated, no EOS token), it’s masked entirely from the loss. Rationale: truncated responses contain no natural stopping signal

— training on them teaches the model that “stopping mid-sentence” is acceptable.

**3. Token-level Loss** : Loss is normalized by total token count across all sequences, not by number of sequences. This prevents longer sequences from dominating the gradient.

**4. Soft Overlong Punishment** : Instead of binary truncation filtering, apply a gradual penalty as responses approach max length. _r_ soft = _−c ·_ max(0 _,_ len _− L_ soft) _/_ ( _L_ max _− L_ soft).

**5. Dynamic Sampling** : Resample prompts during training to ensure each batch has a mix of success/failure (not yet in TRL).

- **When to use** : Large-scale reasoning RL where you need maximum exploration and long completions (32K+ tokens). The asymmetric clipping is particularly valuable.

_**Review:** Chapters 7 and 8 (GRPO; Preference Optimization Variants)._

## **Q22: Explain the vLLM train-inference mismatch. Why does it happen and how do TIS/MIS fix it?**

**Answer** : **The problem** : When using vLLM for generation and a training framework (DeepSpeed/FSDP) for updates, the same model with the same weights produces _different_ token probabilities. This happens because:

- Different numerical kernels (vLLM uses custom CUDA kernels optimized for throughput)

- Different attention implementations (Flash Attention in training vs PagedAttention in vLLM)

- Different precision handling (FP8/INT8 in vLLM vs BF16 in training)

- Batching differences affecting layer normalization numerics

This silently breaks PPO’s on-policy assumption: we compute the ratio _πθ/π_ old using _π_ old from vLLM but _πθ_ from the training framework. The ratio is wrong from step zero!

**TIS (Truncated Importance Sampling)** : Correct the gradient by multiplying by min( _π_ train _/π_ inference _, C_ ). The min with cap _C_ prevents extreme corrections from destabilizing training. Typical _C_ = 2 _._ 0.

**MIS (Masked Importance Sampling)** : More aggressive — simply discard any token where _π_ train _/π_ inference _> C_ . Zero contribution to gradient. Prevents any badly-estimated token from affecting the update.

**Sequence vs Token level** : Sequence-level IS is theoretically correct (unbiased); token-level IS is biased but lower variance. In practice, sequence-level with truncation works best. _**Review:** Chapters 7 and 11 (GRPO; System Architecture)._



## **Q23: GSPO vs GRPO — what’s the fundamental difference and when does it matter?**

**Answer** : **GRPO** : Computes importance ratio _per token_ : _wi,t_ = _πθ_ ( _oi,t|q, oi,<t_ ) _/π_ old( _oi,t|q, oi,<t_ ), then clips each token independently.

**GSPO** : Computes importance ratio at the _sequence level_ : _si_ ( _θ_ ) = ( _πθ_ ( _oi|q_ ) _/π_ old( _oi|q_ ))[1] _[/][|][o][i][|]_ — the geometric mean of token probabilities. Clips this single sequence-level ratio. **Why it matters** : GRPO’s per-token clipping treats each token as independent, but in language they’re deeply correlated. A small per-token change early in the sequence compounds exponentially over many tokens. GSPO captures this by looking at the full sequence probability. **Length normalization** : The 1 _/|oi|_ exponent ensures fair comparison across different-length sequences. Without it, longer sequences would always have lower probability ratios. **When to use GSPO** : When training goes off-policy ( `steps_per_generation > 1` or `num_iterations > 1` ). If fully on-policy (ratio _≈_ 1), GRPO and GSPO are equivalent. _**Review:** Chapters 7 and 8 (GRPO; Preference Optimization Variants)._

## **Q24: The paper “It Takes Two” shows G=2 matches G=16. How is that possible?**

**Answer** : The key insight is that GRPO’s effectiveness doesn’t come from accurate advantage estimation (which would need large _G_ ), but from an **implicit** ˆ **contrastive objective** ˆ . With _G_ = 2 and binary rewards (one correct, one wrong): _A_ correct = +1, _A_ wrong = _−_ 1 (after normalization). The loss becomes: increase probability of correct response, decrease probability of wrong response. This is essentially a DPO-style contrastive loss! **Why large** _G_ **doesn’t help much** : The normalized advantage _A_[ˆ] _i_ = ( _ri − µ_ ) _/σ_ already creates a contrast between good and bad. More samples give a better _µ_ estimate, but the gradient direction is dominated by the _contrast_ between best and worst, not the mean accuracy.

**Compute savings** : _G_ = 2 means 8 _×_ less generation compute than _G_ = 16. Since generation is 60% of training time, this translates to _∼_ 4 _×_ faster training. **Caveat** : Works best when pass rate is 30–70%. If pass rate is very low ( _<_ 10%), _G_ = 2 often gives two failures (no signal). Need larger _G_ for hard problems. _**Review:** Chapter 7 (GRPO)._

## **Q25: What is SAPO and how does its soft gating differ from hard clipping?**

**Answer** : Standard PPO/GRPO uses hard clipping: clip( _r,_ 1 _− ϵ,_ 1 + _ϵ_ ). At the boundary, the gradient suddenly drops to zero. This creates a “dead zone” where the model receives no learning signal.

**SAPO** replaces this with a smooth sigmoid gate: the gradient is gradually attenuated as the ratio moves away from 1, never suddenly zeroed out. It uses asymmetric temperatures:

- _τ_ + = 1 _._ 0 for positive advantages (standard attenuation)

- _τ−_ = 1 _._ 05 for negative advantages (slightly more aggressive attenuation for suppression)

**Benefits** : (1) No “cliff” in gradient landscape. (2) Tokens slightly outside the clip range still contribute (attenuated, not zeroed). (3) More stable optimization trajectory. (4) Sequence-coherent — considers the full sequence context.

**Trade-off** : Slightly less restrictive trust region than hard clipping, so requires careful temperature tuning. But more robust to hyperparameter choices overall.

_**Review:** Chapters 7 and 8 (GRPO; Preference Optimization Variants)._
