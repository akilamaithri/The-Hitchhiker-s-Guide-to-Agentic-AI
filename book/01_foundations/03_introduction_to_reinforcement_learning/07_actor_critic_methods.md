---
title: "Actor-Critic Methods · Generalized Advantage Estimation (GAE)"
chapter: "Introduction to Reinforcement Learning"
part: "Part I — Foundations"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "117–120"
file_path: "book/01_foundations/03_introduction_to_reinforcement_learning/07_actor_critic_methods.md"
tags: []
---
## **3.7 Actor-Critic Methods**

Combine policy gradient (actor) with learned value function (critic) to reduce variance while maintaining the flexibility of policy optimization.

## **Architecture** :

- **Actor** _πθ_ ( _a|s_ ): The policy. Proposes actions.

- **Critic** _Vϕ_ ( _s_ ) or _Qϕ_ ( _s, a_ ): Evaluates how good a state/action is. Provides low-variance baseline.

**Actor update** (using advantage from critic):

> 🖼 [Figure: image omitted from PDF extraction]

**Critic update** (minimize TD error):

> 🖼 [Figure: image omitted from PDF extraction]

## **Evolution to PPO for LLMs**

1. **REINFORCE** [165]: High variance, no bootstrapping _→_ impractical for LLMs

2. **A2C/A3C** [166] (Advantage Actor-Critic): Uses TD-based advantage. Lower variance. But unbounded step sizes.

3. **TRPO** [167]: Constrains KL divergence between policy updates. Stable but expensive (second-order).

4. **PPO** [168]: Clips the policy ratio to achieve similar stability as TRPO with first-order optimization only. The standard for LLM RL training.

5. **GRPO** : Removes the critic entirely. Uses group statistics as baseline. Simpler and effective for verifiable rewards.



## **3.8 Generalized Advantage Estimation (GAE)**

**Motivation** : The Actor-Critic framework needs a good estimate of the advantage _A_ ( _s, a_ ) = _Q_ ( _s, a_ ) _− V_ ( _s_ ) — how much better was this action than average? But there’s a fundamental tension:

- **1-step TD advantage** ( _rt_ + _γV_ ( _st_ +1) _− V_ ( _st_ )): Low variance (only one random step), but **biased** — if the value function _V_ is wrong, the advantage estimate is systematically off.

- **Monte Carlo advantage** ( _Gt − V_ ( _st_ )): Unbiased (uses actual returns), but **high variance** — the sum of many random rewards fluctuates wildly between episodes.

GAE [169] (Schulman et al., 2016) provides a **smooth interpolation** between these extremes via a single parameter _λ ∈_ [0 _,_ 1]. It takes an exponentially-weighted average of _n_ -step advantage estimates for all _n_ , giving a principled way to trade bias for variance.

**Core idea** : Compute the 1-step TD error _δt_ at each timestep, then blend them with exponentially decaying weights ( _γλ_ ) _[l]_ — recent TD errors get full weight, distant ones are down-weighted:

> 🖼 [Figure: image omitted from PDF extraction]

**----- Start of picture text -----**<br>
T −t<br>ˆ<br>A [GAE] t = �( γλ ) [l] δt + l, δt =  rt  +  γV  ( st +1)  − V  ( st ) (3.23)<br>l =0<br>**----- End of picture text -----**<br>


> 🖼 [Figure: image omitted from PDF extraction]

**Figure 3.2:** GAE data flow: each TD residual _δt[V]_ + _l_[is][weighted][by][(] _[γλ]_[)] _[l]_[before][summation.][Higher] _[λ]_[includes] more future residuals (lower bias, higher variance).

## **What** _λ_ **Controls — Bias-Variance Tradeoff**

- _λ_ = 0: _A_[ˆ] _t_ = _δt_ = _rt_ + _γV_ ( _st_ +1) _− V_ ( _st_ ). Trust value function completely. Low variance, but biased if _V_ is inaccurate.

- _λ_ = 1: _A_[ˆ] _t_ =[�] _l[γ][l][r][t]_[+] _[l][−][V]_[ (] _[s][t]_[).][Full][Monte][Carlo][return][minus][baseline.][Unbiased][but][very] high variance.

- _λ_ = 0 _._ 95 (standard): Sweet spot. Mostly trusts _V_ but corrects with actual returns for distant effects. Works because value head becomes accurate after initial training.

For LLMs specifically: _γ_ = 1 _._ 0 (no time discounting — all tokens matter equally in single-turn), _λ_ = 0 _._ 95.

## **3.8.1 Intuitive Mapping of Bias and Variance in GAE**

In supervised learning, bias and variance stem from structural model assumptions. In reinforcement learning via GAE, they stem from **how much you trust a flawed model versus how much you trust a chaotic environment** :



- **Bias (Systemic Misalignment):** Arises when the estimator relies on the structural assumptions and imperfect predictions of the value network _Vθ_ . If _θ_ is under-trained or lacks capacity, the baseline guesses are systematically wrong.

- **Variance (Sample Jitteriness):** Arises when the estimator relies on long, unconstrained environmental trajectories. Stochastic transitions, random seeds, and policy execution noise accumulate over long horizons, causing empirical sample rewards to swing wildly between rollouts.

## **3.8.2 The Architectural Spectrum: Boundary Analysis**

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 3.3:** Bias vs. Variance in GAE: _λ_ controls the trade-off. Small _λ_ (left) yields high bias / low variance via bootstrapping; large _λ_ (right) yields low bias / high variance using full Monte Carlo returns. The optimal choice ( _λ ∈_ [0 _._ 9 _,_ 0 _._ 95]) balances stable training with accurate long-horizon credit assignment.

The hyperparameter _λ_ serves as a slide-rule between two fundamental estimation paradigms.

## **High Bias / Low Variance Limit (** _λ_ = 0 **)**

> 🖼 [Figure: image omitted from PDF extraction]

- **Behavior** : The advantage is heavily dictated by the current state of parameters _θ_ .

- **Intuition** : Highly **biased** because the network is grading its own performance over a 1-step window; if _Vθ_ is inaccurate, the gradient step is corrupted. Low **variance** because it ignores future stochastic events beyond step _t_ + 1, leading to smooth, stable parameter updates.

- **Risk** : Policy traps in sub-optimal local minima — never discovers complex delayed reward sequences.

## **Low Bias / High Variance Limit (** _λ_ = 1 **)**

When _λ_ = 1, intermediate value terms telescopically cancel, reducing GAE to Monte Carlo return minus baseline:

_∞_ ˆ _A_[GAE(] _t[γ,]_[1)] = � _γ[l] rt_ + _l − Vθ_ ( _st_ ) (3.25) _l_ =0

- **Behavior** : Discards bootstrap look-aheads and sums up the literal reality of the entire episode.

- **Intuition** : Completely **unbiased** with respect to true environment dynamics — measures actual rewards instead of neural approximations. However, exhibits extreme **variance** :



   - minor perturbations early in an episode can result in completely divergent total returns, causing policy updates to become erratic.

- **Risk** : Destructive gradient updates; training explosions.

## **3.8.3 The Trade-off Matrix**

By selecting _λ ∈_ [0 _._ 95 _,_ 0 _._ 99], GAE minimizes the total mean squared error of the advantage estimate:

**Table 3.1:** Operational comparison of GAE parameter choices.

|**Confguration**|**Statistical Proper-**|**Core Reliance**|**Practical Risk**|
|---|---|---|---|
||**ties**|||
|_λ_= 0|High Bias, Low Vari-|Model<br>parameters|Policy traps in sub-optimal local min-|
||ance|(_θ_)|ima|
|_λ ∈_[0_._95_,_0_._99]|Balanced<br>(Optimal|Hybrid blending|Requires tuning based on environ-|
||MSE)||ment stochasticity|
|_λ_= 1|Low Bias, High Vari-|Empirical<br>environ-|Destructive gradient updates; train-|
||ance|ment rollout|ing explosion|



## **3.8.4 Diagnostics for Tuning** _λ_

Monitoring training curves yields direct insight into whether bias or variance dominates:

1. **High Variance Indicators** : Policy entropy drops precipitously while explained variance of the value function becomes highly negative or erratic _→_ policy updates are noisy. **Remedy** : Lower _λ_ to smooth target updates.

2. **High Bias Indicators** : Agent achieves early stable training but completely fails to discover complex delayed reward sequences _→_ under-estimating long-horizon dependencies due to bootstrapping. **Remedy** : Raise _λ_ closer to 1 _._ 0 to expose policy to real downstream trajectory signals.
