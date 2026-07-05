---
title: "Bradley-Terry Model Full Derivation · Reward Model Architectures"
chapter: "Chapter 9 — Reward Model Training"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "175–177"
file_path: "book/02_rl_methods_for_llms/06_reward_model_training/01_bradley_terry_model.md"
tags: []
---

# 9.1 Bradley-Terry Model — Full Derivation · 9.2 Reward Model Architectures

Reward models are the bridge between human preferences and the RL training signal. A well-trained reward model is essential for successful RLHF; a poorly trained one leads to reward hacking and misaligned behaviour. This section covers the theoretical foundations, practical training techniques, and architectural choices for reward models.

## 9.1 Bradley-Terry Model Full Derivation

The Bradley-Terry model [198] is the standard probabilistic framework for pairwise preference learning. Given two responses _y_ 1 and _y_ 2 to a prompt _q_, the model assumes:

> 🖼 [Figure: Bradley-Terry preference probability equation, P(y1 ≻ y2) = σ(r(y1,q) − r(y2,q))]

where _r_ : _Y × Q →_ R is the scalar reward function and _σ_ is the sigmoid function.

## Maximum Likelihood Estimation

Given a dataset _D_ = _{_ ( _q_[(] _[k]_[)] _, yw_[(] _[k]_[)] _[, y] l_[(] _[k]_[)] ) _}[N] k_ =1[of][preference][pairs,][the][MLE][objective][is:]

> 🖼 [Figure: Bradley-Terry MLE / binary cross-entropy loss equation over preference pairs]

where _rϕ_ is a neural network parameterised by _ϕ_. This is a binary cross-entropy loss where the "positive" class is the preferred response.

## Bradley-Terry Assumptions

1. Preferences are _transitive_ : if _y_ 1 _≻ y_ 2 and _y_ 2 _≻ y_ 3, then _y_ 1 _≻ y_ 3.

2. Preferences are determined by a _scalar_ reward (no multi-dimensional preferences).

3. The preference probability depends only on the _difference_ in rewards.

4. Preferences are _independent_ across pairs (no annotator effects).

These assumptions are often violated in practice, motivating extensions like Plackett-Luce models for ranking and multi-dimensional reward models.

## Margin Loss Extension

A common extension adds a margin _m_ to ensure a minimum gap between winning and losing rewards:

> 🖼 [Figure: Bradley-Terry margin loss equation with margin term m]

## 9.2 Reward Model Architectures

## Classification Head on LLM

The standard reward model architecture takes a pretrained LLM and replaces the language modelling head (which maps hidden states to vocabulary logits) with a scalar regression head (which maps the final hidden state to a single reward value).

The architecture is:

1. **Backbone** : a pretrained LLM (e.g., Llama, Mistral) that encodes the prompt-response pair into a sequence of hidden states.

2. **Pooling** : extract the hidden state at the last token position (for decoder-only models) or the `[CLS]` token (for encoder models).

3. **Regression head** : a linear layer _W ∈_ R _[d][×]_[1] that maps the pooled hidden state to a scalar reward.

## Reward Model Training in TRL

```python
from trl import RewardConfig, RewardTrainer
from transformers import AutoModelForSequenceClassification

# Load model with scalar head (num_labels=1)
model = AutoModelForSequenceClassification.from_pretrained(
    "meta-llama/Llama-3.1-8B-Instruct",
    num_labels=1,
)
config = RewardConfig(
    output_dir="reward_model",
    per_device_train_batch_size=4,
    gradient_accumulation_steps=4,
    learning_rate=1e-5,
    num_train_epochs=1,
    # Margin loss
    center_rewards_coefficient=0.01,
)
trainer = RewardTrainer(
    model=model,
    args=config,
    train_dataset=dataset,  # must have chosen/rejected columns
)
trainer.train()
```
