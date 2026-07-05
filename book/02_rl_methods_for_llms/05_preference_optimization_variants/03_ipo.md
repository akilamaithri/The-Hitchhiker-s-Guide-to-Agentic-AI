---
title: "8.3 IPO: Identity Preference Optimization"
chapter: "Chapter 8 — Preference Optimization Variants"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "176–177"
file_path: "book/02_rl_methods_for_llms/05_preference_optimization_variants/03_ipo.md"
tags: []
---

# 8.3 IPO: Identity Preference Optimization

## 8.3.1 Motivation

DPO has a degenerate solution: it can achieve zero loss by making the margin between chosen and rejected _infinitely large_. In practice, this means DPO overfits — pushing chosen probability to 1 and rejected to 0, memorizing training data.

**IPO's fix** [12]: Instead of log-sigmoid (which saturates), use a squared loss that targets a _specific_ margin. The loss is minimized at a finite gap, not at infinity.

## 8.3.2 Loss Function

> 🖼 [Figure: IPO squared loss function formula targeting a finite margin]

### IPO vs DPO: Regularization Through Target Margin

DPO: _σ_(margin) → 1 optimally. Margin → ∞. No natural stopping point.

IPO: Margin → 1/(2_β_) optimally. Squared loss penalizes **both** too-small and too-large margins.

Result: IPO is more robust to noisy labels (a mislabeled pair gets bounded influence), and generalizes better because it doesn't memorize.

## 8.3.3 TRL Implementation

The following shows a minimal working example using HuggingFace TRL.

```python
from trl import DPOConfig, DPOTrainer

# IPO is implemented as a DPO loss_type variant in TRL
ipo_config = DPOConfig(
    output_dir="./ipo_output",
    beta=0.1,
    loss_type="ipo",  # The key difference!
    learning_rate=5e-7,
    max_length=2048,
    per_device_train_batch_size=4,
    gradient_accumulation_steps=8,
    bf16=True,
    num_train_epochs=1,
)
trainer = DPOTrainer(
    model=model, ref_model=None, args=ipo_config,
    train_dataset=pref_dataset, tokenizer=tokenizer, peft_config=lora_config,
)
trainer.train()
```

## 8.3.4 When to Choose IPO over DPO

- Noisy preference data (crowdsourced, AI-judged with errors)
- Observing DPO overfitting (train loss → 0 but eval degrades)
- Want more conservative, robust alignment
- Multiple epochs needed (DPO degrades after epoch 1; IPO is more stable)
