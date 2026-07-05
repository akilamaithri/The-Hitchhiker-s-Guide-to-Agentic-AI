---
title: "5.4 Derivation of the PPO Gradient and Update Rule"
chapter: "Chapter 5 — PPO: Proximal Policy Optimization"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "128–131"
file_path: "book/02_rl_methods_for_llms/02_ppo/04_derivation_of_ppo_gradient.md"
tags: []
---

# 5.4 Derivation of the PPO Gradient and Update Rule

This section traces the mathematical path from the RL objective to the PPO update rule, showing _why_ the clipped surrogate works.

## 5.4.1 Step 1: The RL Objective

The goal is to maximize expected cumulative reward under the policy:

> 🖼 [Figure: RL objective J(θ) = expected cumulative reward formula]

## 5.4.2 Step 2: Policy Gradient Theorem

The gradient of _J_(_θ_) with respect to policy parameters:

> 🖼 [Figure: Policy gradient theorem formula, gradient of J(θ) in terms of advantage-weighted log-probability]

where _Â_t_ is the advantage function (how much better action _at_ was compared to the average action in state _st_). This replaces the full return with the advantage to reduce variance.

## 5.4.3 Step 3: Importance Sampling for Off-Policy Data

PPO collects data using _πθ_old but updates _πθ_. To correct for this distribution mismatch, apply importance sampling:

> 🖼 [Figure: Importance sampling correction formula for policy gradient]

_πθ_(_at|st_) Define the probability ratio _rt_(_θ_) = _πθ_old(_at|st_). Using the identity _∇θ_ log _f_ = _∇θf/f_, we get:

> 🖼 [Figure: Gradient identity derivation using log-ratio]

This means maximizing the **surrogate objective**:

> 🖼 [Figure: Surrogate objective L^CPI formula]

## 5.4.4 Step 4: The Problem with Unconstrained Surrogates

_L_^CPI is a valid objective, but without constraints, a single gradient step can push _rt_(_θ_) far from 1.0, causing:

- Importance weights become extreme → high variance
- Policy enters untested regions → reward model gives unreliable scores
- Catastrophic collapse: policy generates garbage, can't recover

**TRPO solution**: Constrain _D_KL(_πθ_old∥_πθ_) ≤ _δ_. Requires second-order methods (expensive).

## 5.4.5 Step 5: PPO's Clipped Surrogate (First-Order Approximation)

PPO replaces the hard KL constraint with a **clipped objective** that achieves similar behavior using only first-order gradients:

> 🖼 [Figure: PPO clipped surrogate formula]

**Derivation of the gradient**:

Let _Lt_ = min(_rtÂt, r̄tÂt_) where _r̄t_ = clip(_rt,_ 1−_ϵ,_ 1+_ϵ_).

> 🖼 [Figure: Gradient derivation of the clipped loss Lt with respect to θ]

Expanding the conditions:

- **When** _Ât >_ 0 **and** _rt <_ 1 + _ϵ_: Gradient flows normally — policy is encouraged to increase _πθ_(_at|st_).
- **When** _Ât >_ 0 **and** _rt ≥_ 1 + _ϵ_: Gradient is **zero** — policy has already increased enough, stop pushing.
- **When** _Ât <_ 0 **and** _rt >_ 1 − _ϵ_: Gradient flows normally — policy is encouraged to decrease _πθ_(_at|st_).
- **When** _Ât <_ 0 **and** _rt ≤_ 1 − _ϵ_: Gradient is **zero** — policy has already decreased enough, stop pushing.

## 5.4.6 Step 6: The Complete PPO Update Rule

Combining the clipped policy loss, value loss, and entropy bonus:

> 🖼 [Figure: Complete PPO update rule combining clipped policy loss, value loss, and entropy bonus]

where:

> 🖼 [Figure: Definitions of value loss and entropy bonus terms]

## Summary: Why This Works

1. **Policy gradient theorem** gives us the direction to improve the policy.
2. **Importance sampling** lets us reuse data from _πθ_old across multiple epochs.
3. **Clipping** prevents the importance weights from becoming extreme, keeping updates safe.
4. **The min operator** ensures we always take the more conservative of (clipped, unclipped) — a pessimistic lower bound on improvement.
5. **Result**: Monotonic improvement with probability 1, using only first-order gradients. No Hessians, no conjugate gradients, no line searches.
