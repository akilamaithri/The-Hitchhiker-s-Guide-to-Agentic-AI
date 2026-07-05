---
title: "Diversity in Training Questions · Speculative Decoding Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "549–551"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/16_diversity_in_training_questions.md"
tags: []
---
## **27.16 Diversity in Training Questions**

## **Q: What happens if all N responses in a GRPO group are identical?**

**Answer** _A_ ˆ _i_ = ( _ri −_ : If _µG_ all) _/σNG_ responsesare undefinedare identical:(division byallzero).rewardsIn practice, _ri_ are equal,implementationsso _σG_ = 0 andsetadvantages _A_ ˆ _i_ = 0 for all, meaning **zero learning signal** — the step is wasted. **Prevention** :

1. **Temperature** : Use _τ_ = 0 _._ 7–1 _._ 0 during generation (not greedy).

2. **Large** _N_ : _N_ = 8–16 increases probability of diverse responses.

3. **Duplicate rejection** : DAPO’s approach — reject duplicate responses and resample.

4. **Frequency penalty** : Penalize repeated n-grams during generation.

5. **Monitor** : Track unique-response ratio per group. If _<_ 50%, increase temperature.

_**Review:** Chapter 7 (GRPO)._



## **Q: Explain the diversity-quality tradeoff in RLHF. How do you detect mode collapse?**

**Answer** : **Tradeoff** : High diversity (high entropy/temperature) = varied but potentially random/low-quality responses. Low diversity = consistent but repetitive, reward-hacked responses. **Detecting mode collapse** (all should be monitored during training):

1. **Response entropy** : Compute per-token entropy _H_ = _−_[�] _pi_ log _pi_ . If dropping rapidly _→_ collapse.

2. **Unique n-gram ratio** : Fraction of unique 4-grams across responses to same prompt. Healthy: _>_ 0.6.

3. **Reward distribution width** : If _σ_ (rewards) shrinks to near-zero _→_ all responses are the same quality _→_ likely identical.

4. **KL divergence** : If _D_ KL[ _πθ∥π_ ref] is growing rapidly, the policy is moving far from reference _→_ often toward a narrow mode.

5. **Length histogram** : If all responses converge to same length _→_ template behavior.

**Fix** : Increase KL coefficient _β_ , increase entropy bonus, increase sampling temperature, or rollback to earlier checkpoint.

_**Review:** Chapters 7 and 9 (GRPO; Reward Model Training)._

## **27.17 Speculative Decoding Questions**

## **Q: Speculative decoding claims “no quality loss.” How can generating tokens differently produce identical output distribution?**

**Answer** : The acceptance/rejection scheme guarantees distributional equivalence: For each draft token _x_ ˆ with draft probability _q_ (ˆ _x_ ) and target probability _p_ (ˆ _x_ ):

- Accept with probability min(1 _, p_ (ˆ _x_ ) _/q_ (ˆ _x_ ))

- On rejection: sample from the _residual distribution ∝_ max(0 _, p_ ( _x_ ) _− q_ ( _x_ ))

This is mathematically equivalent to sampling directly from _p_ (the target). Proof sketch: the max(0 _,p_ ( _x_ ) _−q_ ( _x_ )) probability of outputting token _x_ is _q_ ( _x_ ) _·_ min(1 _, p_ ( _x_ ) _/q_ ( _x_ )) + _P_ (reject) _·_ � _y_[max(0] _[,p]_[(] _[y]_[)] _[−][q]_[(] _[y]_[))][=] _[ p]_[(] _[x]_[).] The speedup comes from amortizing: when the draft is good (high acceptance), multiple tokens are confirmed in one target forward pass. The guarantee holds regardless of draft quality — bad drafts just give lower speedup (more rejections), not worse quality.

_**Review:** Chapter 2 (Systems Foundations for LLMs)._

## **Q: Compare Medusa vs. Eagle for speculative decoding. When would you choose each?**

**Answer** :

**Medusa** : Adds _k_ parallel prediction heads to the target model. Each head independently predicts token at position _t_ + _i_ . _Pro_ : No separate model, _<_ 1% memory overhead. _Con_ : Heads predict independently — cannot condition position _t_ + 2 on what was predicted at _t_ + 1. Acceptance rate: 60–80%.

**Eagle** : Lightweight autoregressive decoder on target model’s hidden states. Draft tokens are generated autoregressively (each conditioned on previous). _Pro_ : Captures inter-token dependencies _→_ 85–95% acceptance rate. _Con_ : Slightly more memory (small decoder) and sequential draft generation.

**Choose Medusa when** : Memory is extremely tight; simple integration; moderate speedup is sufficient (2–2.5 _×_ ).



**Choose Eagle when** : Maximum speedup needed (3–4 _×_ ); can afford small extra model; latencycritical single-stream generation.

**Choose N-gram when** : Repetitive outputs (code, structured data); zero cost; no training needed.

_**Review:** Chapter 2 (Systems Foundations for LLMs)._

## **Q: Why does speculative decoding NOT help at high batch sizes?**

**Answer** : At high batch sizes ( _≥_ 64), autoregressive generation is already _compute-efficient_ : the weight-read cost is amortized across many sequences. The arithmetic intensity approaches the roofline ridge point.

Speculative decoding adds overhead:

1. Draft generation cost (even if small model, it’s not free at high batch)

2. Verification forward pass processes _k_ extra tokens per sequence (batch _× k_ tokens)

3. Memory for draft model or Medusa heads

4. Rejected tokens waste compute

At batch=1 (latency-bound, memory-bound): speculation turns 1 token/step into 3–4 tokens/step — huge win.

At batch=128 (already compute-efficient): the extra tokens from speculation barely help throughput because the GPU is already near-saturated. The overhead may even _reduce_ throughput. **Rule** : Speculative decoding is for latency (small batch); batching is for throughput (large batch). Don’t combine them.

_**Review:** Chapter 2 (Systems Foundations for LLMs)._
