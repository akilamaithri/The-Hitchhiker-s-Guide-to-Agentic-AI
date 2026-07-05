---
title: "Key Methods with Mathematical Foundations"
chapter: "RL for Large Reasoning Models"
part: "Part III — Reasoning"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "262–266"
file_path: "book/03_reasoning/01_rl_for_large_reasoning_models/06_key_methods_with_mathematical_foundations.md"
tags: []
---
## **13.6 Key Methods with Mathematical Foundations**

## **13.6.1 Monte Carlo Tree Search for Reasoning**

Monte Carlo Tree Search (MCTS) provides a principled framework for reasoning as tree search. In the AlphaProof [238] and related systems, MCTS is applied over reasoning steps rather than game moves.

## **State and Action Space**

- **State** _sk_ : The partial reasoning chain ( _q, r_ 1 _, r_ 2 _, . . . , rk_ ) where _ri_ are reasoning steps

- **Action** _a_ : The next reasoning step (a sentence or paragraph)

- **Terminal state** : A state containing a final answer

- **Reward** : _R_ ( _s_ terminal) = _r_ acc (Eq. [eq:r1_accuracy_reward])

**Value Function for Partial Solutions** A value function _V_ ( _sk_ ) estimates the probability of reaching a correct answer from partial state _sk_ :

> 🖼 [Figure: image omitted from PDF extraction]

where rollout _m_ ( _sk_ ) is a Monte Carlo rollout from _sk_ to a terminal state using the current policy.

**UCB Exploration** Node selection uses the Upper Confidence Bound (UCB) formula adapted for reasoning:

> 🖼 [Figure: image omitted from PDF extraction]

where:



- 1

- • _Q_ ( _sk, a_ ) = _N_ ( _sk,a_ ) �visits _[V]_[ (] _[s][k]_[+1][)][is][the][mean][value][of][child][states]

- _πθ_ ( _a | sk_ ) is the policy prior (language model probability of step _a_ )

- _N_ ( _sk_ ) is the visit count of state _sk_

- _N_ ( _sk, a_ ) is the visit count of the ( _sk, a_ ) edge

- _c_ puct is the exploration constant

**MCTS-Guided Training** MCTS can be used to generate high-quality training data:

> 🖼 [Figure: image omitted from PDF extraction]

where _π_ MCTS( _a | sk_ ) _∝ N_ ( _sk, a_ )[1] _[/τ]_ is the MCTS policy (visit count distribution with temperature _τ_ ).

## **13.6.2 Process Reward Models**

**Math-Shepherd: Automated PRM Training** Math-Shepherd [246] proposes an automated method for training PRMs without human step-level annotations. The key insight is to use **outcomebased estimation** : a step _sk_ is labeled as correct if there exists a completion from _sk_ that reaches the correct answer.

Formally, for a partial solution ( _s_ 1 _, . . . , sk_ ):

> 🖼 [Figure: image omitted from PDF extraction]

In practice, this is estimated by sampling _M_ completions from _sk_ and checking if any are correct:

> 🖼 [Figure: image omitted from PDF extraction]

The PRM is then trained with binary cross-entropy:

> 🖼 [Figure: image omitted from PDF extraction]

**PRM for Best-of-N Selection** A primary application of PRMs is **best-of-N selection** : generate _N_ candidate solutions and select the one with the highest PRM score:

> 🖼 [Figure: image omitted from PDF extraction]

This is more effective than majority voting (which uses ORM) because PRM can distinguish between solutions that reach the same answer via different quality reasoning paths.

## **13.6.3 Outcome Reward Models and Majority Voting**

**Majority Voting (Self-Consistency)** The simplest form of test-time compute scaling is majority voting [124]: generate _N_ solutions and return the most common answer:

> 🖼 [Figure: image omitted from PDF extraction]

Under the assumption that each solution is independently correct with probability _p >_ 0 _._ 5, the probability that majority voting is correct is:

> 🖼 [Figure: image omitted from PDF extraction]



**Weighted Majority Voting with ORM** An ORM can improve majority voting by weighting votes by confidence:

> 🖼 [Figure: image omitted from PDF extraction]

## **13.6.4 Self-Play for Reasoning**

Self-play methods generate training data by having the model play both the _generator_ and _verifier_ roles.

**STaR: Self-Taught Reasoner** STaR [223] bootstraps reasoning capabilities iteratively:

1. Generate reasoning chains for a problem set

2. Keep chains that lead to correct answers (rejection sampling)

3. Fine-tune on kept chains

4. Repeat with the improved model

The key insight is that the model can _rationalize_ correct answers: even if it cannot solve a problem from scratch, it can generate a plausible reasoning chain given the answer, which can then be used as training data.

**Self-Play RL** In self-play RL for reasoning, the model generates both problems and solutions:

> 🖼 [Figure: image omitted from PDF extraction]

where _πθ_[gen] generates problems and _πθ_[solve] solves them. The generator is rewarded for producing problems that are challenging but solvable.

## **13.6.5 Reinforcement Learning from Verifiable Rewards (RLVR)**

RLVR [247] is a framework that uses **ground-truth verification** as the reward signal, applicable to any domain where correctness can be automatically checked.

## **Verifiable Domains**

- **Mathematics** : Symbolic verification via SymPy, Lean, or Isabelle

- **Code** : Unit test execution

- **Formal logic** : Proof checking

- **Factual QA** : Database lookup

- **Games** : Win/loss outcome

## **RLVR Objective**

> 🖼 [Figure: image omitted from PDF extraction]

The key advantage of RLVR over RLHF is the **absence of reward model error** : since the reward is computed by a deterministic verifier rather than a learned model, there is no reward hacking against a flawed reward model. The only failure mode is if the model finds solutions that pass verification but are not genuinely correct (e.g., exploiting test case weaknesses in code evaluation).



## **RLVR for Code: Reward Hacking Challenges**

In code generation, the verifier is a test suite. A model trained with RLVR can learn to:

- **Hardcode test outputs** : Return the expected output for each test input without implementing the actual algorithm

- **Exploit weak tests** : Pass all provided tests while failing on edge cases

Mitigations include: using large, diverse test suites; including adversarial test cases; using executionbased rewards that penalize hardcoding (e.g., checking that the solution runs in _O_ ( _n_ log _n_ ) time).

## **13.6.6 Journey Learning**

Journey Learning [248] proposes training on the **full reasoning trajectory** , including failed attempts and corrections, rather than only successful final solutions.

**Motivation** Standard rejection sampling discards failed attempts. But failed attempts contain valuable information:

- Which approaches don’t work (negative examples)

- How to recognize and recover from errors (correction patterns)

- The structure of the problem space (exploration data)

**Journey Learning Objective** Given a trajectory _τ_ = ( _s_ 0 _, a_ 0 _, s_ 1 _, a_ 1 _, . . . , sT_ ) that may include backtracking:

> 🖼 [Figure: image omitted from PDF extraction]

where the weights _wt_ are designed to emphasize:

- Steps that lead to eventual success ( _wt >_ 1)

- Correction steps after errors ( _wt >_ 1)

- Steps in failed branches ( _wt <_ 1, but _>_ 0)

## **13.6.7 Quiet-STaR: Reasoning at Every Token**

Quiet-STaR [230] extends the reasoning paradigm to **every token position** : rather than generating a reasoning chain only before the final answer, the model generates a “thought” at every token position.

**Formulation** For each token position _t_ , the model generates a hidden thought _zt_ before predicting the next token _xt_ +1:

> 🖼 [Figure: image omitted from PDF extraction]

In practice, this is approximated by mixing the predictions with and without the thought:

> 🖼 [Figure: image omitted from PDF extraction]

**Training with REINFORCE** Since the thought _zt_ is a discrete latent variable, the gradient is estimated using REINFORCE:

> 🖼 [Figure: image omitted from PDF extraction]

where _bt_ is a baseline (e.g., the no-thought prediction log _πθ_ ( _xt_ +1 _| x≤t_ )).



## **Computational Cost of Quiet-STaR**

Quiet-STaR increases inference cost by a factor of _Lz_ + 1 where _Lz_ is the thought length, applied at _every_ token position. For a sequence of length _T_ with thoughts of length _Lz_ = 8, this is a 9 _×_ increase in compute. This makes Quiet-STaR impractical for long sequences without significant engineering optimizations (e.g., speculative decoding for thoughts, caching).
