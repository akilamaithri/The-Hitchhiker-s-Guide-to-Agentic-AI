---
title: "8.4 ORPO: Odds Ratio Preference Optimization"
chapter: "Chapter 8 — Preference Optimization Variants"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "177–179"
file_path: "book/02_rl_methods_for_llms/05_preference_optimization_variants/04_orpo.md"
tags: []
---

# 8.4 ORPO: Odds Ratio Preference Optimization

## 8.4.1 Motivation

All methods so far need a reference model — either as a separate copy (doubles memory) or implicitly via LoRA. ORPO [13] eliminates the reference entirely by combining SFT and preference alignment in a single loss.

**Key insight**: Use the _odds ratio_ of generating chosen vs rejected as the preference signal. The SFT component naturally prevents collapse (no need for KL regularization).

## 8.4.2 Loss Function

_L_ORPO = _L_SFT(_yw_) − _λ_ · log _σ_(log(odds_θ_(_yw|x_)/odds_θ_(_yl|x_)))   (8.3)

— standard NLL on chosen, plus preference alignment via odds ratio.

where odds_θ_(_y|x_) = _Pθ_(_y|x_)/(1 − _Pθ_(_y|x_)).

### ORPO: SFT + Alignment in One Shot

**SFT term**: Trains the model to generate the chosen response well (standard language modeling).

**Odds ratio term**: Additionally pushes the model to prefer chosen over rejected. The odds ratio is a natural contrast that doesn't require a reference model.

**Why no reference needed?**: The SFT loss already anchors the model to reasonable text. It serves the same role as KL-to-reference in other methods. One model, one forward pass, one loss. 50% less memory!

## 8.4.3 TRL Implementation

The following shows a minimal working example using HuggingFace TRL.

```python
from trl import ORPOConfig, ORPOTrainer

orpo_config = ORPOConfig(
    output_dir="./orpo_output",
    beta=0.1,  # Odds ratio weight (lambda)
    learning_rate=5e-7,
    max_length=2048,
    per_device_train_batch_size=2,
    gradient_accumulation_steps=8,
    bf16=True,
    num_train_epochs=1,
    gradient_checkpointing=True,
)
trainer = ORPOTrainer(
    model=model,  # No ref_model needed!
    args=orpo_config,
    train_dataset=pref_dataset,  # Same format as DPO: prompt/chosen/rejected
    tokenizer=tokenizer,
    peft_config=lora_config,
)
trainer.train()
```

## 8.4.4 When to Choose ORPO

- Memory-constrained: can't afford reference model copy (saves 70–140GB for 70B)
- Starting from base model (not SFT'd yet) — ORPO does SFT simultaneously
- Want simplest possible pipeline: one model, one loss, one training run
- Good preference data available from the start

### ORPO Limitations

- Less studied than DPO/PPO — fewer proven recipes at 70B+ scale
- The SFT component means it needs high-quality chosen responses (not just relative preference)
- Harder to debug: two loss components can conflict

### See Also: SimPO

**SimPO** [183] is another reference-free preference method that uses length-normalized log-probability as an implicit reward, eliminating the reference model entirely. It is covered in Section 6.9.8 alongside other DPO extensions due to its shared reference-free philosophy.
