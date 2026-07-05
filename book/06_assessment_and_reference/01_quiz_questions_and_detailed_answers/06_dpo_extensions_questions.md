---
title: "DPO Extensions Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "536–537"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/06_dpo_extensions_questions.md"
tags: []
---
## **27.6 DPO Extensions Questions**

## **Q26: Compare f-DPO divergence choices. When would you use forward KL vs JS vs reverse KL?**

**Answer** : Standard DPO uses reverse KL implicitly ( _D_ KL[ _πθ∥π_ ref]):

- **Reverse KL** (default): Mode-seeking. The policy concentrates probability where the reference is high. Avoids generating text the reference wouldn’t. Good for safety (conservative).

- **Forward KL** : Mass-covering. The policy tries to cover all modes of the reference, even low-probability ones. Good for diversity but can generate low-quality outputs.

- **Jensen-Shannon** : Symmetric compromise between forward and reverse. Balanced modecoverage and mode-seeking. Often best for general alignment.

- **Alpha-divergence** ( _α_ = 0 _._ 5): Interpolates between forward ( _α_ = 0) and reverse ( _α_ = 1). Tunable.

**Practical recommendation** : Start with reverse KL (standard DPO). If the model is too conservative (won’t try creative solutions), switch to JS divergence. If diversity is critical (creative writing, brainstorming), try forward KL.

_**Review:** Chapters 6 and 8 (DPO; Preference Optimization Variants)._

## **Q27: Your DPO preference data has 15% label noise. What do you do?**

**Answer** : Three options in order of sophistication:

**1. Robust DPO** (best for known noise rate): Analytically debiases the loss: _L_ robust = (1 _−ε_ ) _L_ DPO( _yw_ 1 _,y−l_ 2) _−ε εL_ DPO( _yl,yw_ ) . Set _ε_ = 0 _._ 15. This provably recovers the clean DPO objective in expectation. TRL: `loss_type="robust", label_smoothing=0.15` .

**2. IPO** (best when noise rate unknown): Squared loss with target margin. Mislabeled pairs have bounded influence (the squared loss doesn’t diverge). More robust to arbitrary noise patterns without needing to know _ε_ . TRL: `loss_type="ipo"` .

**3. TR-DPO** (best for distribution shift): Updates the reference model via EMA during training. Even if early data is noisy, the evolving reference helps the model self-correct. TRL: `sync_ref_model=True, ref_model_mixup_alpha=0.6` .

**Data-side fixes** : (1) Filter pairs with _<_ 70% inter-annotator agreement. (2) Use RM to score pairs; discard those where RM disagrees with label. (3) Active learning: re-label the most uncertain pairs.

_**Review:** Chapters 6 and 8 (DPO; Preference Optimization Variants)._

## **Q28: What is SimPO and why is being reference-free advantageous?**

**Answer** : SimPO uses the average log-probability of a response as an implicit reward signal: 1 _r_ ( _x, y_ ) = _|y|_ � _t_[log] _[ π][θ]_[(] _[y][t][|][x, y][<t]_[)][—][no][reference][model][needed.] The loss adds a target margin _γ_ : the chosen response should have average log-prob at least _γ_ higher than rejected.

**Why reference-free matters** :

1. **Memory** : No reference model = 70–140GB saved for 70B models. Can train larger models on same hardware.

2. **Simplicity** : No need to manage/load/serve a second model copy.

3. **No stale reference** : DPO’s reference becomes increasingly irrelevant as training progresses. SimPO doesn’t have this problem.

4. **Length normalization built in** : The 1 _/|y|_ naturally prevents length bias (DPO needs explicit handling).



**Trade-off** : Without a reference anchor, the model has more freedom to collapse or drift. The _γ_ margin and length normalization partially mitigate this, but SimPO can be less stable than DPO for aggressive training.

_**Review:** Chapter 8 (Preference Optimization Variants)._

## **Q29: Explain Iterative RPO. Why combine DPO with NLL loss for reasoning?**

**Answer** : Standard DPO for reasoning has a subtle failure mode: it learns to _discriminate_ (assign higher implicit reward to correct traces) but doesn’t necessarily learn to _generate_ them. **Why** : DPO’s gradient pushes chosen probability up and rejected probability down. But the chosen response might be so different from what the model would generate that increasing its probability doesn’t teach the model how to produce similar reasoning patterns. **RPO’s fix** : Add a negative log-likelihood (NLL/SFT) loss on the chosen response: _L_ = _L_ DPO + _α · L_ NLL( _yw_ ).

The NLL term explicitly trains the model to generate the winning response step by step. The DPO term ensures it also learns to avoid the losing response. Combined: the model learns both “how to reason correctly” (NLL) and “what to avoid” (DPO).

**Iterative** : Generate responses _→_ check correctness _→_ create pairs _→_ train with RPO _→_ repeat. Each iteration the model gets better at generating correct reasoning, creating higher-quality training data for the next round.

TRL: `loss_type=["sigmoid", "sft"], loss_weights=[1.0, 1.0]`

_**Review:** Chapters 8 and 13 (Preference Optimization Variants; RL for Large Reasoning Models)._
