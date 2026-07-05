---
title: "Listwise Rewards and Advanced RM Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "554–554"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/19_listwise_rewards_and_advanced_rm_questions.md"
tags: []
---
## **27.19 Listwise Rewards and Advanced RM Questions**

## **Q: Explain the Plackett-Luce model. How does it generalize Bradley-Terry?**

**Answer** : Bradley-Terry models _pairwise_ preferences: _P_ ( _y_ 1 _≻ y_ 2) = _σ_ ( _r_ ( _y_ 1) _− r_ ( _y_ 2)). Plackett-Luce models _full rankings_ of _K_ items as sequential selection:

> 🖼 [Figure: image omitted from PDF extraction]

Interpretation: Sequentially pick the best remaining item. Position 1 = softmax over all _K_ ; position 2 = softmax over remaining _K −_ 1; etc.

_e[r]_[(] _[y]_[1)] **Generalization** : For _K_ = 2, PL reduces exactly to BT: _P_ ( _y_ 1 _≻ y_ 2) = _e[r]_[(] _[y]_[1)] + _e[r]_[(] _[y]_[2)][=] _[ σ]_[(] _[r]_[(] _[y]_[1][)] _[ −] r_ ( _y_ 2)).

8 **Advantage** : A ranking of _K_ = 8 items provides �2� = 28 implicit pairwise comparisons plus relative margin information — much richer training signal than a single pair. _**Review:** Chapter 9 (Reward Model Training)._



## **Q: What is a Process Reward Model (PRM) and when is it better than an Outcome Reward Model (ORM)?**

**Answer** : **ORM** : Scores the final output only. _r_ ( _x, y_ final) = one scalar for the complete response. **PRM** : Scores each _step_ of reasoning. _r_ ( _x, y_ step _t_ ) = scalar per intermediate step. **PRM is better when** :

1. **Long reasoning chains** : Math problems with 10+ steps. ORM can’t tell which step went wrong; PRM provides per-step credit assignment.

2. **Search/verification** : PRM enables tree search (beam search over reasoning steps, prune branches with low step-reward).

3. **Training signal density** : PRM gives _T_ rewards per trajectory (one per step) vs. ORM’s single reward _→_ lower variance advantage estimates.

**ORM is better when** : Tasks are short (single-turn); step boundaries are unclear; annotation cost for per-step labels is prohibitive.

**PRM annotation** : Can be automated via “Math-Shepherd” approach: for each step, complete the solution from that point multiple times. If completions from step _t_ succeed but completions from step _t_ + 1 fail, step _t_ + 1 is likely wrong.

_**Review:** Chapters 9 and 13 (Reward Model Training; RL for Large Reasoning Models)._
