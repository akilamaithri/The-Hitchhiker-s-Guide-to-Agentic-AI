---
title: "Core Algorithm Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "521–523"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/02_core_algorithm_questions.md"
tags: []
---
## **27.2 Core Algorithm Questions**

## **Q1: Explain PPO’s clipped objective. Why does it work better than vanilla PG?**

**Answer** : Vanilla policy gradient: _∇J_ = E[ _∇_ log _π_ ( _a|s_ ) _· A_[ˆ] ]. Problem: one lucky/unlucky sample can produce a huge gradient _→_ policy jumps to a bad region _→_ generates garbage _→_ next gradient makes it worse _→_ unrecoverable “death spiral.”

**PPO’s solution** : Clip the probability ratio _r_ = _π_ new _/π_ old to [0 _._ 8 _,_ 1 _._ 2]. **Mechanics** : For good actions ( _A >_[ˆ] 0): objective is min( _rA,_[ˆ] 1 _._ 2 _A_[ˆ] ). Once _r_ exceeds 1.2, no further benefit — stops the policy from over-committing to one example. For bad actions ( _A_[ˆ] _<_ 0): objective is min( _rA,_[ˆ] 0 _._ 8 _A_[ˆ] ). Once _r_ drops below 0.8, penalty stops growing — prevents catastrophic forgetting.

**Key insight** : It’s a first-order approximation of TRPO’s KL constraint, but without expensive second-order optimization. Each update changes the policy by at most _±_ 20%. **For LLMs specifically** : The token-level ratio _rt_ = _πθ_ ( _yt|y<t_ ) _/π_ old( _yt|y<t_ ) prevents any single token’s probability from changing too drastically, preserving coherent generation. _**Review:** Chapter 5 (PPO)._

## **Q2: Derive DPO from first principles. What assumptions does it make?**

**Answer** : Start with RLHF objective: max _π_ E[ _r_ ( _x, y_ )] _− βD_ KL[ _π∥π_ ref]. **Step 1** : Write the KKT conditions. Optimal policy has closed form: _π[∗]_ ( _y|x_ ) _∝ π_ ref( _y|x_ ) exp( _r_ ( _x, y_ ) _/β_ ).

**Step 2** : Invert to express reward: _r_ ( _x, y_ ) = _β_ log( _π[∗] /π_ ref) + _β_ log _Z_ ( _x_ ).

**Step 3** : Substitute into Bradley-Terry model _P_ ( _yw ≻ yl_ ) = _σ_ ( _r_ ( _yw_ ) _− r_ ( _yl_ )). The partition function _Z_ ( _x_ ) cancels (same prompt).

**Step 4** : Replace _π[∗]_ with _πθ_ (parameterized policy we’re training): _L_ = _−_ E[log _σ_ ( _β_ log _π[π]_ ref _[θ]_[(] ( _[y] y[w] w_[)] ) _[−] β_ log _π[π]_ ref _[θ]_[(] ( _[y] y[l] l_[)] )[)].]



## **Assumptions** :

1. Bradley-Terry preference model (pairwise, no ties, transitive)

2. Optimal policy is achievable by _πθ_ (sufficient capacity)

3. Preferences are generated from the same distribution as training data (no distribution shift)

4. Reference model is fixed and reasonable

**When assumptions break** : Real preferences aren’t transitive, data shifts during training, labels are noisy _→_ that’s why Online DPO and IPO exist. _**Review:** Chapter 6 (DPO)._

## **Q3: GRPO vs PPO — when would you choose each? What’s the trade-off?**

## **Answer** :

## **GRPO advantages** :

- No value function needed: saves one model’s worth of memory and complexity

- Simpler: fewer hyperparameters, more intuitive (above-mean = good, below-mean = bad)

- Better for verifiable rewards: math/code where _r ∈{_ 0 _,_ 1 _}_ gives crisp signal

- DeepSeek-R1 proved it can teach emergent reasoning with just binary rewards

## **PPO advantages** :

- Per-token credit assignment: value function assigns reward to each token, not just sequencelevel

- More sample efficient: GAE uses value predictions to estimate advantage without generating _G_ samples

- Better for nuanced rewards: when reward is continuous and varies significantly across tokens

- More mature: battle-tested at OpenAI, Anthropic, etc.

**Rule of thumb** : If rewards are verifiable (right/wrong) _→_ GRPO. If rewards are nuanced (RM scores) and you need max quality _→_ PPO. If compute is limited _→_ GRPO (no critic training). **Compute comparison** : GRPO generates _G_ responses per prompt (8 _×_ more generation), but skips value function training. Net: similar total compute but distributed differently (more gen, less training).

_**Review:** Chapters 5 and 7 (PPO; GRPO)._

## **Q4: How does GAE work? Walk through a concrete example for LLMs.**

**Answer** : GAE = weighted sum of _n_ -step TD errors: _A_[ˆ] _t_ =[�] _[T] l_ =0 _[−][t]_[(] _[γλ]_[)] _[l][δ][t]_[+] _[l]_[.] **Concrete example** : Response has 5 tokens. Reward only at end ( _r_ 5 = 0 _._ 8). Value predictions: _V_ 1 = 0 _._ 5 _, V_ 2 = 0 _._ 55 _, V_ 3 = 0 _._ 6 _, V_ 4 = 0 _._ 65 _, V_ 5 = 0 _._ 7.

TD errors ( _γ_ = 1):ˆ _δ_ 1 = 0 + _V_ 2 _− V_ 1 = 0 _._ 05, _δ_ 2 = 0 + _V_ 3 _−_ ˆ _V_ 2 = 0 _._ 05, ..., _δ_ 5 = 0 _._ 8 + 0 _−_ 0 _._ 7 = 0ˆ _._ 1. With _λ_ = 0 _._ 95: _A_ 5 = 0 _._ 1 (just the final TD error), _A_ 4 = 0 _._ 05 + 0 _._ 95 _×_ 0 _._ 1 = 0 _._ 145, _A_ 3 = 0 _._ 05 + 0 _._ 95 _×_ 0 _._ 145 = 0 _._ 188, etc.

**Interpretation** : Token 3 gets advantage 0.188 because it contributed to a sequence that got higher reward than expected. Earlier tokens get credit through the exponential decay. **For LLMs** : _γ_ = 1 _._ 0 (all tokens matter, finite horizon). The advantage at token _t_ answers: “given what followed this token, was this token choice better or worse than expected?” _**Review:** Chapter 5 (PPO)._



## **Q5: How do you prevent reward hacking? Give a layered defense strategy.**

**Answer** : **Detection signals** : RM score rising but win-rate flat/declining. Response length growing monotonically. KL divergence _>_ 15. Diversity (unique n-grams) dropping. Reading high-reward outputs reveals exploits.

**Layered defense (in priority order)** :

1. **KL penalty** (primary): Adaptive controller targets KL _≈_ 6. If KL rises, _β_ increases automatically. Prevents drifting too far from reference.

2. **Reward model ensemble** (3–5 models): Use min or mean of scores. Individual models have different blind spots — exploits that fool one rarely fool all.

3. **Length penalty** : _r[′]_ = _r − c ·_ max(0 _,_ length _− L_ target). Prevents “just generate longer = higher score” exploit.

4. **Periodic RM refresh** : Every 2000 steps, generate data from current policy, relabel, add to RM training set. Closes the exploit as model finds it.

5. **Win-rate based stopping** : Track win-rate against SFT baseline. If RM score rises but win-rate stalls for 200+ steps, stop training. The model is exploiting, not improving.

**Post-detection recovery** : Roll back to last “clean” checkpoint. Increase _β_ by 2 _×_ . Add the discovered exploit to the RM’s negative examples.

_**Review:** Chapters 9 and 11 (Reward Model Training; System Architecture)._
