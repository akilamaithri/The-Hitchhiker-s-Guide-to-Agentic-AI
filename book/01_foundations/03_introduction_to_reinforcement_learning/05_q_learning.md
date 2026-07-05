---
title: "Q-Learning"
chapter: "Introduction to Reinforcement Learning"
part: "Part I — Foundations"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "114–117"
file_path: "book/01_foundations/03_introduction_to_reinforcement_learning/05_q_learning.md"
tags: []
---
## **3.5 Q-Learning**

Q-Learning [160] is the foundational **off-policy, value-based** algorithm. It learns the optimal _Q[∗]_ directly, regardless of the policy being followed.

**Update rule** :

> 🖼 [Figure: image omitted from PDF extraction]

## **Why Q-Learning is Off-Policy**

The update uses max _a′ Q_ ( _st_ +1 _, a[′]_ ) — the value of the _best_ action at the next state, regardless of which action the agent actually took. This means the target is always computed under the optimal policy, even if the behavior policy explores randomly ( _ϵ_ -greedy).

This is why Q-Learning can learn from replay buffers, demonstrations, or any source of experience. The data doesn’t need to come from the current policy.

**SARSA** [161] (on-policy alternative): Uses the action _actually taken_ instead of the max:

> 🖼 [Figure: image omitted from PDF extraction]

**Deep Q-Networks (DQN)** [162]: Replace tabular _Q_ ( _s, a_ ) with a neural network _Qθ_ ( _s, a_ ). Key innovations: experience replay buffer (off-policy data reuse), target network (stability), _ϵ_ -greedy exploration.

**DQN Loss Function** : The network is trained to minimize the mean squared TD error over mini-batches sampled from the replay buffer:

> 🖼 [Figure: image omitted from PDF extraction]

where _Qθ_ ¯ is the **target network** — a frozen copy of _Qθ_ updated only every _C_ steps (e.g., _C_ = 10 _,_ 000). This prevents the moving target problem: without it, both the prediction and the target shift simultaneously, causing divergence.

**Gradient update** : Taking the gradient of the loss w.r.t. _θ_ (note: the target _y_ is treated as a constant — no gradient flows through _θ_[¯] ):

> 🖼 [Figure: image omitted from PDF extraction]

> 🖼 [Figure: image omitted from PDF extraction]

**Learning scheme** (per training step):

1. **Act** : Select action via _ϵ_ -greedy: with probability _ϵ_ take random action, otherwise _a_ = arg max _a Qθ_ ( _s, a_ ). Anneal _ϵ_ from 1.0 _→_ 0.01 over first 1M steps.

2. **Store** : Save transition ( _s, a, r, s[′] , d_ ) in replay buffer _B_ (capacity _∼_ 1M).

3. **Sample** : Draw mini-batch of 32 transitions uniformly from _B_ .

4. **Compute target** : _y_ = _r_ + _γ_ (1 _− d_ ) max _a′ Qθ_ ¯( _s[′] , a[′]_ ) (zero future value if terminal).

5. **Update** : Gradient descent on ( _y − Qθ_ ( _s, a_ ))[2] . Clip gradients to [ _−_ 1 _,_ 1] (Huber loss variant).

6. **Sync target** : Every _C_ steps, copy _θ_[¯] _← θ_ .



## **3.5.1 Understanding Replay Buffers**

A **replay buffer** [163] (experience replay) is a data storage mechanism that saves past experiences so an agent can relearn from them later. Instead of discarding data immediately after an action, the agent stores transitions in a memory bank and samples random mini-batches for training. **What’s stored** : Each transition is a tuple:

> 🖼 [Figure: image omitted from PDF extraction]

(3.18)

where _dt_ is a boolean flag indicating if the episode ended.

## **Why Replay Buffers Are Essential**

- **Breaks data correlation** : Consecutive steps are highly correlated. Neural networks generalize poorly on sequential data. Random sampling from a buffer makes training samples approximately i.i.d.

- **Prevents catastrophic forgetting** : Without a buffer, an agent that passes a difficult level might forget how to clear it while spending the next 10K steps failing on a later level. The buffer ensures it continues to practice old scenarios.

- **Improves sample efficiency** : Running environments can be slow. A replay buffer allows multiple weight updates from the same transition, extracting more value from every step.

```
importrandom
fromcollectionsimportdeque
classReplayBuffer:
def__init__(self ,capacity):
self.buffer=deque(maxlen=capacity)#Boundedqueue
defpush(self ,state ,action ,reward ,next_state ,done):
self.buffer.append ((state ,action ,reward ,next_state ,done))
defsample(self ,batch_size):
#Breakcorrelationbyselectingrandomexperiences
returnrandom.sample(self.buffer ,batch_size)
def__len__(self):
returnlen(self.buffer)
```

## **Prioritized Experience Replay (PER)**

In a standard buffer, all experiences have equal sampling probability. But some are much more educational. **PER** [164] scales sampling probability by **TD error magnitude** — if a transition caused massive “surprise” (high _|δt|_ ), the agent samples it more frequently to correct its model faster. This accelerates learning by 2–3 _×_ on Atari benchmarks.

## **Why Q-Learning Fails for LLMs**

The action space in language generation is the full vocabulary ( _|A|_ = 32K–128K), and the state space is all possible token sequences (infinite). Computing max _a Q_ ( _s, a_ ) over 128K actions at every token position is intractable. This is why LLM RL uses **policy-based** methods (PPO, GRPO) instead.



## **— 3.6 Policy Gradient Methods REINFORCE**

Instead of learning a value function and deriving a policy, directly optimize the policy parameters _θ_ to maximize expected return [165].

_T_ **Objective** : _J_ ( _θ_ ) = E _τ ∼πθ_ [ _R_ ( _τ_ )] = E _πθ t_ =0 _[r][t]_ �� �

**Policy Gradient Theorem** :

> 🖼 [Figure: image omitted from PDF extraction]

## **Policy Gradient Theorem — Formal Derivation (5 Steps)**

**Step 1** : Define the objective. We want to maximize expected return:

_T J_ ( _θ_ ) = E _τ ∼πθ_ � _rt_ = � _P_ ( _τ |θ_ ) _R_ ( _τ_ ) � _t_ =0 � _τ_ where _P_ ( _τ |θ_ ) = _p_ ( _s_ 0)[�] _[T] t_ =0 _[π][θ]_[(] _[a][t][|][s][t]_[)] _[ p]_[(] _[s][t]_[+1] _[|][s][t][, a][t]_[)][is][the][trajectory][probability.] **Step 2** : Take the gradient. Only _πθ_ terms depend on _θ_ (dynamics _p_ doesn’t): _∇θJ_ = � _∇θP_ ( _τ |θ_ ) _R_ ( _τ_ ) _τ_ **Step 3** : Apply the **log-derivative trick** : _∇θP_ ( _τ |θ_ ) = _P_ ( _τ |θ_ ) _∇θ_ log _P_ ( _τ |θ_ ): _∇θJ_ = E _τ ∼πθ_ [ _∇θ_ log _P_ ( _τ |θ_ ) _R_ ( _τ_ )] **Step 4** : Expand log _P_ ( _τ |θθ_ ). The log _p_ ( _s_ 0)) and log _p_ ( _stt_ +1 _|st, atst, att, at, att_ ) terms vanish _T ∇θ_ log _P_ ( _τ |θ_ ) = � _∇θ_ log _πθ_ ( _at|st_ ) _t_ =0

**Step 4** : Expand log _P_ ( _τ |θθ_ ). The log _p_ ( _s_ 0)) and log _p_ ( _stt_ +1 _|st, atst, att, at, att_ ) terms vanish under _∇θ_ :

**Step 5** : Combine. Future rewards don’t depend on past actions (causality), so each _∇_ log _π_ pairs only with future return _Gt_ =[�] _[T] t[′]_ = _t[r][t][′]_[:] _T ∇θJ_ = E _πθ_ � _∇θ_ log _πθ_ ( _at|st_ ) _· Gt_ � _t_ =0 �

## **Why This Is Beautiful**

The gradient does **not require differentiating through the environment dynamics** _p_ ( _s[′] |s, a_ ). The log-derivative trick converts it into an expectation we can estimate by simply _running the policy and observing rewards_ . Replacing _Gt_ with advantage _A_[ˆ] _t_ = _Gt − V_ ( _st_ ) reduces variance without bias (since E[ _∇_ log _π · b_ ( _s_ )] = 0 for any state-dependent baseline).

**REINFORCE Algorithm** [165] (Williams, 1992):

1. Sample complete trajectory _τ_ = ( _s_ 0 _, a_ 0 _, r_ 0 _, s_ 1 _, a_ 1 _, r_ 1 _, . . ._ ) under _πθ_

2. Compute return _Gt_ =[�] _[T] k_ =0 _[−][t][γ][k][r][t]_[+] _[k]_[for][each][time][step]

3. Update: _θ ← θ_ + _α_[�] _t[∇][θ]_[log] _[ π][θ]_[(] _[a][t][|][s][t]_[)] _[ ·][ G][t]_

## **REINFORCE Intuition — “Reward-Weighted Maximum Likelihood”**

_∇θ_ log _πθ_ ( _at|st_ ) is the direction that increases the probability of action _at_ . Multiplying by _Gt_ means:



- High-reward trajectories: increase probability of all actions taken (positive _Gt_ )

- Low-reward trajectories: decrease probability of actions taken (negative _Gt_ after baseline)

It’s supervised learning where the “labels” are the actions you took, weighted by how good they turned out to be.

**Variance Reduction with Baseline** :

> 🖼 [Figure: image omitted from PDF extraction]

Any baseline _b_ ( _st_ ) that doesn’t depend on _at_ keeps the gradient unbiased but reduces variance. Best choice: _b_ ( _st_ ) = _V[π]_ ( _st_ ). Then _Gt − V_ ( _st_ ) _≈ A[π]_ ( _st, at_ ) = advantage.

## **REINFORCE Limitations**

- **High variance** : Each gradient uses one trajectory. Thousands of samples needed for stable updates.

- **No bootstrapping** : Must wait for full episode (no partial credit).

- **Sample inefficient** : Data is used once then discarded (on-policy).

- **No step-size control** : Can take catastrophically large policy steps.

These limitations motivate the progression: REINFORCE _→_ Actor-Critic _→_ TRPO _→_ **PPO** .
