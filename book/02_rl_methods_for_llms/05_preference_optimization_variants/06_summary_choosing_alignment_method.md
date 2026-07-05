---
title: "Summary: Choosing an Alignment Method"
chapter: "Preference Optimization Variants"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "174–176"
file_path: "book/02_rl_methods_for_llms/05_preference_optimization_variants/06_summary_choosing_alignment_method.md"
tags: []
---
## **8.6 Summary: Choosing an Alignment Method**

We have now surveyed the full landscape of preference optimization and RL-based alignment methods. This section consolidates the key trade-offs into a single reference to help practitioners select the right approach for their constraints.



**Table 8.1:** Cross-method comparison of alignment approaches.

|**Method**|**Models**|**Data**|**Compute**|**Stability**|**Best For**|
|---|---|---|---|---|---|
|PPO|4|Online (gen)|Very high|Low|Max quality, complex reasoning|
|GRPO|2 (no critic)|Online (gen)|High|Medium|Math/code (verifable rewards)|
|DPO|2|Ofine pairs|Low|High|Style/safety, limited compute|
|Online DPO|3|Online (gen)|Medium|Medium-High|DPO without distribution shift|
|KTO|2|Unpaired binary|Low|High|Production feedback, thumbs up/down|
|IPO|2|Ofine pairs|Low|Very high|Noisy labels, anti-overftting|
|ORPO|1|Ofine pairs|Very low|High|Memory-limited, SFT+align combined|
|Best-of-N|1+RM|Online (gen)|Medium|Perfect|Strong baseline, data generation|



> 🖼 [Figure: image omitted from PDF extraction]

**Figure 8.1:** Approximate quality vs. compute frontier. Methods above the SFT ceiling line improve beyond what supervised fine-tuning alone achieves. Position is illustrative and model-dependent.

## **Decision Tree: Which Method to Use?**

1. **Do you have verifiable rewards?** (math/code) _→_ **GRPO**

2. **Do you need max quality on complex tasks?** _→_ **PPO**

3. **Do you have paired preferences?** _→_ **DPO** (or IPO if noisy)

4. **Only unpaired binary feedback?** _→_ **KTO**

5. **Memory-limited, starting from base model?** _→_ **ORPO**

6. **DPO plateauing, want on-policy?** _→_ **Online DPO**

7. **Need a strong baseline quickly?** _→_ **Best-of-N / RFT**


## **Chapter 9**

## **Reward Model Training**

Reward models are the bridge between human preferences and the RL training signal. A well-trained reward model is essential for successful RLHF; a poorly trained one leads to reward hacking and misaligned behaviour. This section covers the theoretical foundations, practical training techniques, and architectural choices for reward models.

## **– 9.1 Bradley-Terry Model Full Derivation**

The Bradley-Terry model [198] is the standard probabilistic framework for pairwise preference learning. Given two responses _y_ 1 and _y_ 2 to a prompt _q_ , the model assumes:

> 🖼 [Figure: image omitted from PDF extraction]

where _r_ : _Y × Q →_ R is the scalar reward function and _σ_ is the sigmoid function.

## **Maximum Likelihood Estimation**

Given a dataset _D_ = _{_ ( _q_[(] _[k]_[)] _, yw_[(] _[k]_[)] _[, y] l_[(] _[k]_[)] ) _}[N] k_ =1[of][preference][pairs,][the][MLE][objective][is:]

> 🖼 [Figure: image omitted from PDF extraction]

where _rϕ_ is a neural network parameterised by _ϕ_ . This is a binary cross-entropy loss where the “positive” class is the preferred response.

## **Bradley-Terry Assumptions**

1. Preferences are _transitive_ : if _y_ 1 _≻ y_ 2 and _y_ 2 _≻ y_ 3, then _y_ 1 _≻ y_ 3.

2. Preferences are determined by a _scalar_ reward (no multi-dimensional preferences).

3. The preference probability depends only on the _difference_ in rewards.

4. Preferences are _independent_ across pairs (no annotator effects).

These assumptions are often violated in practice, motivating extensions like Plackett-Luce models for ranking and multi-dimensional reward models.

## **Margin Loss Extension**

A common extension adds a margin _m_ to ensure a minimum gap between winning and losing rewards:

> 🖼 [Figure: image omitted from PDF extraction]
