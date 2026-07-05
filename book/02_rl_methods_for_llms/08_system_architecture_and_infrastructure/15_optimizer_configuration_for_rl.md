---
title: "Optimizer Configuration for RL Training"
chapter: "Chapter 11 — System Architecture & Infrastructure at Scale"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "213–221"
file_path: "book/02_rl_methods_for_llms/08_system_architecture_and_infrastructure/15_optimizer_configuration_for_rl.md"
tags: []
---

# 11.15 Optimizer Configuration for RL Training

RL training (PPO, GRPO, DPO) imposes unique demands on the optimizer compared to pretraining or SFT. The loss landscape is non-stationary (the policy changes what data is generated), gradients are noisier (reward signal variance), and training is more prone to catastrophic forgetting or reward hacking. This section consolidates RL-specific optimizer guidance, using AdamW [80] as the default optimizer.

## 11.15.1 Why RL Requires Different Optimizer Settings

## RL vs. SFT Optimization – Key Differences

- **Non-stationary data distribution** : unlike SFT where the dataset is fixed, RL generates new rollouts each iteration—the data distribution shifts with the policy.

- **High gradient variance** : reward signals are sparse and noisy; gradients have much higher variance than cross-entropy on curated data.

- **Smaller updates required** : the policy must stay close to the reference model (KL constraint), so learning rates are 10–100× smaller than SFT.

- **No weight decay** : regularization comes from the KL penalty, not weight decay. Adding WD on top can fight the KL constraint.

- **Shorter warmup** : RL starts from a converged SFT checkpoint—the optimizer state needs minimal warmup.

## 11.15.2 Recommended Hyperparameters by RL Method

**Table 11.12:** Optimizer settings for RL training phases. All use _β_1 = 0.9, _β_2 = 0.95, _ϵ_ = 10⁻⁸, `max_grad_norm`=1.0, BF16.

| Method | Optimizer | LR | WD | Warmup | Schedule |
|---|---|---|---|---|---|
| DPO | AdamW | 5e-7 | 0.0 | 50 steps | Constant or Linear |
| PPO (policy) | AdamW | 1e-6 | 0.0 | 20 steps | Constant |
| PPO (critic) | AdamW | 1e-6 | 0.0 | 20 steps | Constant |
| GRPO | AdamW | 1e-6 | 0.0 | 20 steps | Constant |

## Why Constant Schedule for RL?

Cosine and linear-decay schedules assume a fixed training horizon and monotonically decreasing loss. RL training has neither: reward may plateau, spike, or oscillate unpredictably. A constant LR (after brief warmup) keeps the optimizer responsive throughout training. If you must decay, use a very gentle linear schedule with a high minimum LR ratio ( ≥0.5).

## 11.15.3 Beta-2 = 0.95 for RL: Faster Adaptation

The default Adam _β_2 = 0.999 gives a very long memory for the second moment (∼1000-step effective window). In RL training, the loss landscape changes rapidly as the policy evolves—the gradient variance from 1000 steps ago is irrelevant. Using _β_2 = 0.95 shortens the window to ∼20 steps, making the adaptive learning rate respond quickly to changing gradient statistics.

## When beta2 = 0.95 Hurts

For very small batch sizes (e.g., batch=1 in online RL), _β_2 = 0.95 can make the second moment estimates too noisy. In this regime, use _β_2 = 0.99 as a compromise, or increase the effective batch size via gradient accumulation.

## 11.15.4 Mixed Precision for RL: FP32 Master Weights Are Critical

RL training is particularly sensitive to numerical precision:

- Gradients are noisier—small updates must accumulate accurately over many steps

- Learning rates are very small (10⁻⁶–10⁻⁷), making Δθ ≪ θ

- BF16 mantissa (7 bits ≈ 0.8% relative precision) cannot represent updates of magnitude 10⁻⁶ relative to weights of magnitude 10⁰

**Always use FP32 master weights for RL training.** BF16-only training (no FP32 copy) reliably causes reward collapse in PPO/GRPO after 100–500 steps.

## 11.15.5 Gradient Clipping is Critical for RL

In PPO and GRPO, the reward signal can be highly variable, especially early in training. A single bad batch can produce gradients with norm >100, which would completely destroy the model weights. `max_grad_norm=1.0` is the standard setting. For SFT, clipping is less critical but still recommended.

## Never Disable Gradient Clipping for RL

Unlike SFT where gradient norms are typically stable (0.1–1.0 range), RL gradients are spiky because: (1) reward variance propagates through the policy gradient, (2) rare high-reward trajectories create outsized updates, and (3) the KL penalty term can produce large gradients when the policy drifts. A single unclipped step with ∥∇∥ > 50 can undo hundreds of training steps.

## 11.15.6 Diagnosing RL Training Instability

## Red Flags and Fixes for RL Optimization

> 🖼 [Figure: table of RL training instability symptoms, likely causes, and fixes]

| Symptom | Likely Cause and Fix |
|---|---|
| Reward improves then collapses | LR too high or KL coefficient too low. Reduce LR by 2–5× or increase β_KL. |
| Gradient norm constantly at clip threshold | Updates too aggressive. Reduce LR (clipping means you're losing gradient direction info every step). |
| KL divergence explodes (>15 nats) | LR too high. Reduce by 10× or add adaptive KL penalty. |
| Reward stuck at baseline | LR too low, or reward model has low signal. Try 2–5× higher LR. Check reward model calibration. |
| Loss NaN after 100+ steps | FP32 master weights missing, or grad norm overflow. Enable FP32 master weights; verify BF16 mode. |

## 11.15.7 HuggingFace TRL Configuration for RL

The TRL library [176] provides production-ready implementations of PPO, DPO, and other RL methods for LLMs.

```python
from trl import PPOConfig, PPOTrainer, DPOConfig, DPOTrainer

# --- PPO Configuration ---
ppo_config = PPOConfig(
    # Optimizer (AdamW with RL-specific settings)
    learning_rate=1e-6,  # 10-100x smaller than SFT
    # PPO-specific
    ppo_epochs=4,  # mini-batch updates per rollout
    mini_batch_size=16,
    batch_size=64,  # rollout batch size
    # Gradient control
    max_grad_norm=1.0,
    # KL penalty (replaces weight decay as regularizer)
    init_kl_coef=0.2,  # initial KL penalty coefficient
    adap_kl_ctrl=True,  # adaptive KL targeting
    target_kl=6.0,  # target KL divergence
    # Mixed precision
    bf16=True,  # BF16 compute, FP32 master weights
)
ppo_trainer = PPOTrainer(
    model=model,
    ref_model=ref_model,
    config=ppo_config,
    tokenizer=tokenizer,
    dataset=dataset,
)

# --- DPO Configuration ---
dpo_config = DPOConfig(
    output_dir="./dpo_output",
    # Optimizer
    learning_rate=5e-7,  # even smaller than PPO
    optim="adamw_torch",
    adam_beta1=0.9,
    adam_beta2=0.95,  # shorter memory for RL
    weight_decay=0.0,  # no WD -- KL provides regularization
    # Schedule
    lr_scheduler_type="constant_with_warmup",
    warmup_steps=50,
    # Gradient control
    max_grad_norm=1.0,
    # DPO-specific
    beta=0.1,  # KL constraint strength
    loss_type="sigmoid",  # standard DPO loss
    # Mixed precision
    bf16=True,
    # Training
    num_train_epochs=1,  # DPO typically 1 epoch
    per_device_train_batch_size=4,
    gradient_accumulation_steps=8,
)
dpo_trainer = DPOTrainer(
    model=model,
    ref_model=ref_model,
    args=dpo_config,
    train_dataset=dataset,
    tokenizer=tokenizer,
)
dpo_trainer.train()
```

**Listing 11.1:** Complete PPO and DPO optimizer configuration using TRL.

## 11.15.8 MoE Considerations for RL Training

## MoE for RLHF

Mixture-of-Experts (MoE) models [109] are increasingly used in RLHF:

- **Advantage** : 3–4× more capacity at same compute cost. Better for reward models (more capacity to judge).

- **Challenge** : Expert parallelism requires all-to-all communication (tokens routed across GPUs). This conflicts with pipeline parallelism.

- **GRPO with MoE** : Works well since generation cost is dominated by active params (not total params).

- **LoRA for MoE** : Can apply LoRA to router + shared layers only, or to all experts (expensive).

## The RL Optimizer Mantra

For RL fine-tuning: **small LR, no weight decay, constant schedule, FP32 master weights, aggressive clipping**. Let the KL penalty handle regularization—the optimizer's job is just to follow the policy gradient without overshooting.
