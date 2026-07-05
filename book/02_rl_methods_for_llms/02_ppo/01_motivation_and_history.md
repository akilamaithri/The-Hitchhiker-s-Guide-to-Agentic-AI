---
title: "Motivation and History · The Clipped Objective · Full PPO Loss · Derivation of the PPO Gradient and Update Rule"
chapter: "PPO — Proximal Policy Optimization"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "125–127"
file_path: "book/02_rl_methods_for_llms/02_ppo/01_motivation_and_history.md"
tags: []
---
## **5.1 Motivation and History**

**Problem** : Vanilla policy gradient updates have no constraint on step size. A single unlucky batch can push the policy into a region where it generates garbage _→_ garbage gets low rewards _→_ next gradient makes things worse _→_ unrecoverable collapse.

**Solution history** :

1. **TRPO** [167] (2015): Constrain KL divergence between old and new policy. Works perfectly but requires expensive second-order optimization (Fisher information matrix, conjugate gradients).

2. **PPO** (2017) [168]: Achieve similar stability with a simple first-order clipped objective. 10 _×_ simpler to implement, works almost as well, scales to distributed training trivially.

## **5.2 The Clipped Objective**

The core innovation of PPO is a clipped surrogate objective that prevents destructively large policy updates while remaining simple to implement.

> 🖼 [Figure: image omitted from PDF extraction]

_πθ_ ( _at|st_ ) where _rt_ ( _θ_ ) = _πθ_ old ( _at|st_ )[is][the][probability][ratio.]

## **Clipping Intuition — The Key Insight**

The min operator creates a **pessimistic bound** :

- **Good action (** _A >_[ˆ] 0 **)** : We want to increase its probability. The surrogate _rA_[ˆ] grows as _r_ increases. But clip caps benefit at _r_ = 1 + _ϵ_ . _“Don’t get greedy on one good example.”_

- **Bad action (** _A <_[ˆ] 0 **)** : We want to decrease its probability. _rA_[ˆ] improves as _r_ decreases. But clip caps benefit at _r_ = 1 _− ϵ_ . _“Don’t forget too aggressively based on one bad example.”_

Net effect: policy changes by at most _±_ 20% per update step. Prevents both catastrophic collapse and overconfident specialization.

## **5.3 Full PPO Loss**

> 🖼 [Figure: image omitted from PDF extraction]

- **Value loss** ( _c_ 1 = 0 _._ 1): Trains the critic to predict returns. Also clipped for stability.



- **Entropy bonus** ( _c_ 2 = 0 _._ 01): Prevents premature convergence to deterministic policy. Critical for exploration.

## **5.4 Derivation of the PPO Gradient and Update Rule**

This section traces the mathematical path from the RL objective to the PPO update rule, showing _why_ the clipped surrogate works.

## **5.4.1 Step 1: The RL Objective**

The goal is to maximize expected cumulative reward under the policy:

> 🖼 [Figure: image omitted from PDF extraction]

## **5.4.2 Step 2: Policy Gradient Theorem**

The gradient of _J_ ( _θ_ ) with respect to policy parameters:

> 🖼 [Figure: image omitted from PDF extraction]

where _A_[ˆ] _t_ is the advantage function (how much better action _at_ was compared to the average action in state _st_ ). This replaces the full return with the advantage to reduce variance.

## **5.4.3 Step 3: Importance Sampling for Off-Policy Data**

PPO collects data using _πθ_ old but updates _πθ_ . To correct for this distribution mismatch, apply importance sampling:

> 🖼 [Figure: image omitted from PDF extraction]

_πθ_ ( _at|st_ ) Define the probability ratio _rt_ ( _θ_ ) = _πθ_ old ( _at|st_ )[.][Using][the][identity] _[∇][θ]_[ log] _[ f]_[=] _[∇] f[θ][f]_[,][we][get:]

> 🖼 [Figure: image omitted from PDF extraction]

This means maximizing the **surrogate objective** :

> 🖼 [Figure: image omitted from PDF extraction]

**5.4.4 Step 4: The Problem with Unconstrained Surrogates** _L_[CPI] is a valid objective, but without constraints, a single gradient step can push _rt_ ( _θ_ ) far from 1.0, causing:

- Importance weights become extreme _→_ high variance

- Policy enters untested regions _→_ reward model gives unreliable scores

- Catastrophic collapse: policy generates garbage, can’t recover

**TRPO solution** : Constrain _D_ KL( _πθ_ old _∥πθ_ ) _≤ δ_ . Requires second-order methods (expensive).



## **5.4.5 Step 5: PPO’s Clipped Surrogate (First-Order Approximation)**

PPO replaces the hard KL constraint with a **clipped objective** that achieves similar behavior using only first-order gradients:

> 🖼 [Figure: image omitted from PDF extraction]

**Derivation of the gradient** :

¯ ¯ Let _Lt_ = min( _rtA_[ˆ] _t, rtA_[ˆ] _t_ ) where _rt_ = clip( _rt,_ 1 _−ϵ,_ 1+ _ϵ_ ).

> 🖼 [Figure: image omitted from PDF extraction]

Expanding the conditions:

- **When** _A_[ˆ] _t >_ 0 **and** _rt <_ 1 + _ϵ_ : Gradient flows normally — policy is encouraged to increase _πθ_ ( _at|st_ ).

- **When** _A_[ˆ] _t >_ 0 **and** _rt ≥_ 1 + _ϵ_ : Gradient is **zero** — policy has already increased enough, stop pushing.

- **When** _A_[ˆ] _t <_ 0 **and** _rt >_ 1 _− ϵ_ : Gradient flows normally — policy is encouraged to decrease _πθ_ ( _at|st_ ).

- **When** _A_[ˆ] _t <_ 0 **and** _rt ≤_ 1 _− ϵ_ : Gradient is **zero** — policy has already decreased enough, stop pushing.

## **5.4.6 Step 6: The Complete PPO Update Rule**

Combining the clipped policy loss, value loss, and entropy bonus:

> 🖼 [Figure: image omitted from PDF extraction]

where:

> 🖼 [Figure: image omitted from PDF extraction]

## **Summary: Why This Works**

1. **Policy gradient theorem** gives us the direction to improve the policy.

2. **Importance sampling** lets us reuse data from _πθ_ old across multiple epochs.

3. **Clipping** prevents the importance weights from becoming extreme, keeping updates safe.

4. **The min operator** ensures we always take the more conservative of (clipped, unclipped) — a pessimistic lower bound on improvement.

5. **Result** : Monotonic improvement with probability 1, using only first-order gradients. No Hessians, no conjugate gradients, no line searches.
