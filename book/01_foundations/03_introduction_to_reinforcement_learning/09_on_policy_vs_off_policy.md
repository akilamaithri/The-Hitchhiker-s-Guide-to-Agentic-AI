---
title: "On-Policy vs Off-Policy — Detailed Comparison · Model-Based vs Model-Free · Reward Shaping"
chapter: "Introduction to Reinforcement Learning"
part: "Part I — Foundations"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "120–122"
file_path: "book/01_foundations/03_introduction_to_reinforcement_learning/09_on_policy_vs_off_policy.md"
tags: []
---
## **3.9 On-Policy vs Off-Policy — Detailed Comparison**

||**On-Policy**||**Of-Policy**|
|---|---|---|---|
|**Data source**|Current policy _πθ_ only||Any policy (replay bufer)|
|**After update**|Old data is invalid, must re-||Old data still usable|
||generate|||
|**Sample efciency**|Low (data used once)||High (data reused many times)|
|**Stability**|More stable (consistent|distri-|Can diverge (distribution mismatch)|
||bution)|||
|**Examples**|REINFORCE,<br>PPO,|A2C,|Q-Learning, DQN, SAC, DPO|
||GRPO|||
|**For LLMs**|PPO, GRPO (generate|fresh|DPO (static preference dataset)|
||each step)|||



## **On/Off-Policy for RLHF Methods**

**PPO/GRPO are on-policy** : Generate responses with current policy, compute advantages, update, discard data, generate again. This is why generation is 60% of compute — you regenerate every step.

**DPO is off-policy** : Train on a fixed preference dataset. No generation during training. Much cheaper but suffers from distribution shift (data becomes stale as policy changes). **Online DPO is a hybrid** : Generates fresh data (on-policy generation) but uses DPO’s supervised



loss (off-policy-style optimization). Gets benefits of both.

**PPO’s cleverness** : Uses the clip ratio _r_ = _π_ new _/π_ old to squeeze multiple gradient steps from one batch of on-policy data (4 epochs), making it “slightly off-policy” in a controlled way.

## **3.10 Model-Based vs Model-Free**

||**Model-Free**|**Model-Based**|
|---|---|---|
|**What’s learned**|Policy _π_ and/or value _V_/_Q_ di-|Environment model ˆ_P_(_s′|s, a_)|
||rectly||
|**Planning**|No planning, reactive decisions|Can simulate future trajectories|
|**Sample efciency**|Low (must experience every-|High (can plan in imagination)|
||thing)||
|**Accuracy**|No model bias|Model errors compound|
|**When to use**|Complex/unknown dynamics|Simple dynamics, need efciency|
|**Examples**|PPO, DQN, SAC [170]|MuZero [171], Dreamer [172], AlphaGo [19]|



## **Why LLM RL is Model-Free**

Language generation dynamics are trivial (append token to sequence — deterministic transitions). The “model” of the environment is not the bottleneck. What’s hard is the **reward** — predicting what humans will prefer. This makes model-based methods unnecessary for LLM RL. The reward model in RLHF could be seen as a “model” in some sense (it predicts human preference), but it’s used as a reward signal, not for planning/simulation. LLM RL is fundamentally model-free policy optimization.

## **3.11 Reward Shaping**

**Reward shaping** [173] is a technique where a developer modifies or supplements the environment’s original reward function. Its primary objective is to transform a **sparse reward** scenario — where the agent receives feedback only upon final task completion — into a **dense reward** scenario with intermediate feedback signals to accelerate convergence.

## **3.11.1 The Mathematical Framework**

Let the original reward at time step _t_ be _Rt_ ( _s, a, s[′]_ ). The reshaped reward adds an auxiliary shaping function _F_ :

> 🖼 [Figure: image omitted from PDF extraction]

## **The Risk of Naive Reshaping: Reward Hacking**

If _F_ ( _s, a, s[′]_ ) is arbitrarily designed, the agent will find structural loopholes to maximize auxiliary signals while ignoring the global objective.

**Example** : A navigation agent rewarded for reaching intermediate landmarks might learn to loop indefinitely around a single checkpoint to accumulate infinite rewards — without ever reaching the destination.

In LLMs: a model rewarded for “sounding confident” might learn to always start with “Absolutely!” regardless of accuracy.

## **3.11.2 Potential-Based Reward Shaping (PBRS)**

To mathematically guarantee that reshaping does **not** alter the optimal policy, use **Potential-Based Reward Shaping** . The shaping function _F_ is constrained to the difference in a scalar potential function Φ across states:

> 🖼 [Figure: image omitted from PDF extraction]



where Φ : _S →_ R is a real-valued potential function evaluating the desirable proximity of a state to the goal, and _γ_ is the discount factor.

The complete PBRS reward:

> 🖼 [Figure: image omitted from PDF extraction]

> 🖼 [Figure: image omitted from PDF extraction]

## **3.11.3 Theoretical Guarantees**

## **PBRS Policy Invariance Theorem**

- **Policy Invariance** : The optimal policy _π[∗]_ under the reshaped reward _R[′]_ is **identical** to the optimal policy under the original reward _R_ . The shaping cannot introduce sub-optimal behaviors.

- **Loop Immunity** : Any cyclic trajectory starting and ending at the same state results in net potential change of exactly zero (Φ( _s_ ) _−_ Φ( _s_ ) = 0). The agent cannot exploit loops to hack the reward.

- **Convergence Acceleration** : While the optimal policy is unchanged, the shaped reward provides denser gradient signals, enabling the agent to converge 5–50 _×_ faster in sparse reward environments.


## **Part II**

## **RL Methods for LLMs**


## **Chapter 4**

## **RL Foundations for Language Models**

Supervised fine-tuning (SFT) teaches a model to imitate demonstrations, but imitation has a ceiling: the model can never exceed the quality of its training data. Reinforcement learning breaks this barrier. By generating novel text, receiving reward feedback, and updating toward higher-reward behaviours, an RL-trained model can _discover_ strategies that no human demonstrator wrote—producing outputs that are more helpful, more accurate, and better aligned with human preferences [9].

This is the mechanism behind every frontier model: GPT-4 [23], Claude, Llama-3 [25], and DeepSeek-R1 [15] all apply RL after SFT as the critical step that transforms a capable but unsteered model into an aligned assistant.
