---
title: "8.2 KTO: Kahneman-Tversky Optimization"
chapter: "Chapter 8 — Preference Optimization Variants"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "175–176"
file_path: "book/02_rl_methods_for_llms/05_preference_optimization_variants/02_kto.md"
tags: []
---

# 8.2 KTO: Kahneman-Tversky Optimization

## 8.2.1 Motivation

DPO requires _paired_ preferences: for the same prompt, you need both a good and bad response. In practice, most feedback is _unpaired_: users give thumbs up/down on individual responses, with no matched pair.

**KTO's insight** [11]: Use prospect theory (from behavioral economics). Humans feel losses more strongly than gains. A "thumbs down" should produce a stronger gradient than a "thumbs up."

## 8.2.2 Loss Function

> 🖼 [Figure: KTO loss function formula]

where _v_(_x, y_) = _σ_(_β_ log(_πθ_(_y|x_)/_π_ref(_y|x_)) − _z_ref), and _z_ref is the expected KL divergence (a running baseline).

### KTO Intuition via Prospect Theory

**Desirable responses** (_yw_): The model gets "utility" from increasing their probability. But with diminishing returns — once it's already quite likely, don't push harder.

**Undesirable responses** (_yl_): Loss aversion means the penalty for generating bad text is weighted more strongly than the reward for good text. Default: _λl_ = 1.0, _λw_ = 1.0, but you can set _λl > λw_.

**Key advantage**: Each training example is independent! No need to find matched pairs. Can use thumbs-up/down data directly.

### KTO Data Format

Unlike DPO which needs: `{"prompt": ..., "chosen": ..., "rejected": ...}`

KTO only needs: `{"prompt": ..., "completion": ..., "label": true/false}`

This means you can use:

- Thumbs up/down from production traffic
- Upvotes/downvotes from forums
- Human ratings binarized (4–5 stars = good, 1–2 = bad)
- Any per-response quality signal

## 8.2.3 TRL Implementation

The following shows a minimal working example using HuggingFace TRL.

```python
from trl import KTOConfig, KTOTrainer

# Dataset format: {"prompt": str, "completion": str, "label": bool}
# label=True for desirable, label=False for undesirable
kto_dataset = [
    {"prompt": "What's 2+2?", "completion": "The answer is 4.", "label": True},
    {"prompt": "What's 2+2?", "completion": "It might be 5.", "label": False},
]
kto_config = KTOConfig(
    output_dir="./kto_output",
    beta=0.1,
    desirable_weight=1.0,  # Weight for good examples
    undesirable_weight=1.0,  # Weight for bad examples (increase for loss aversion)
    learning_rate=5e-7,
    max_length=2048,
    per_device_train_batch_size=4,
    gradient_accumulation_steps=4,
    num_train_epochs=1,
    bf16=True,
)
trainer = KTOTrainer(
    model=model,
    ref_model=ref_model,  # Or None with LoRA
    args=kto_config,
    train_dataset=kto_dataset,
    tokenizer=tokenizer,
)
trainer.train()
```

## 8.2.4 When to Choose KTO

- You have binary feedback but _not_ matched pairs
- Production thumbs-up/down data at scale
- One class dominates (e.g., 90% good, 10% bad) — KTO handles imbalance better
- Rapid iteration with noisy labels (more robust than DPO to noise)
