---
title: "7.5 GRPO Variants and Extensions (Part 1)"
chapter: "Chapter 7 — GRPO: Group Relative Policy Optimization"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "161–167"
file_path: "book/02_rl_methods_for_llms/04_grpo/05_grpo_variants_and_extensions_part1.md"
tags: []
---

# 7.5 GRPO Variants and Extensions (Part 1)

## 7.5.1 Diversity in GRPO Groups

### Mode Collapse in RL Training

Without diversity pressure, RL-trained LLMs collapse to a narrow set of high-reward responses:

- The model learns one "template" answer for each question type
- Entropy drops rapidly; the model becomes deterministic
- Reward hacking becomes easier (narrow outputs are easier to exploit)
- Generalization suffers: the model memorizes reward patterns, not reasoning

The KL penalty _βD_KL[_πθ∥π_ref] is the primary diversity mechanism, but it's not sufficient alone.

### GRPO Group Diversity

GRPO generates _N_ responses per prompt and uses within-group ranking. Diversity within the group is critical:

- **High temperature** (_τ_ = 0.8–1.0): Ensures varied responses for meaningful comparison
- **Large** _N_ (8–16): More samples = more likely to include both good and bad approaches
- **DAPO's "No Repeat" penalty**: Rejects duplicate responses within a group to force exploration
- If all _N_ responses are identical: advantage is zero, no learning signal
- If responses are too diverse (random): reward signal is noisy, slow learning

**Sweet spot**: Temperature that gives distinct approaches while staying on-topic.

**Table 7.1:** Diversity-promoting methods for RL training.

| Method | How It Promotes Diversity |
|---|---|
| Entropy bonus | Add αH(πθ) to the reward. Directly penalizes low-entropy (deterministic) policies. |
| KL penalty | −βD_KL[πθ∥π_ref] prevents collapse toward a single mode. |
| Rejection sampling | Generate many candidates, keep top-k by reward. Naturally selects for diverse high-quality responses. |
| Best-of-N | At inference: generate N responses, score all, return the best. Diversity comes from sampling. |
| DPO with diverse pairs | Train on pairs where chosen/rejected differ in approach, not just quality. |
| Multi-reward | Use multiple reward models (safety, helpfulness, code quality). Prevents collapsing to one dimension. |

### Diversity vs. Quality Tradeoff

More diversity is not always better:

- Too much diversity (high entropy) = random, unhelpful responses
- Too little diversity (low entropy) = repetitive, reward-hacked responses
- **Monitor**: Track response entropy, unique n-gram ratio, and reward distribution width during training. If all three are dropping simultaneously, you have a collapse problem.

### Verbalized Sampling for RL Data Collection

Post-training alignment (RLHF, DPO) often reduces output diversity due to _typicality bias_: human annotators systematically prefer familiar, "typical" text over novel alternatives. This mode collapse is a data-level phenomenon, not purely algorithmic.

Verbalized Sampling (VS) [111] is a training-free prompting strategy that circumvents this collapse by asking the model to **explicitly verbalize a probability distribution** over multiple responses in a single generation.

### Verbalized Sampling – Core Idea

Instead of sampling a single response (which collapses to the mode), prompt the model to output _multiple candidate responses along with their probabilities_:

`"Generate 5 jokes about coffee and their corresponding probabilities."`

The model produces a list like:

1. Joke A (probability: 0.35)
2. Joke B (probability: 0.25)
3. Joke C (probability: 0.20)
4. Joke D (probability: 0.12)
5. Joke E (probability: 0.08)

Then sample from this verbalized distribution. Because the model explicitly represents the full distribution (not just the argmax), lower-probability but creative/diverse responses become accessible.

```python
# Verbalized Sampling: prompt model to output distribution
def verbalized_sample(model, tokenizer, task, n=5):
    prompt = (
        f"{task}\n\n"
        f"Generate {n} different responses and assign a probability "
        f"to each (probabilities should sum to 1.0). "
        f"Format: [response](probability: X.XX)"
    )
    output = model.generate(
        tokenizer(prompt, return_tensors="pt").input_ids,
        max_new_tokens=1024,
        temperature=0.7,
        do_sample=True,
    )
    # Parse responses and probabilities from output
    responses, probs = parse_verbalized_distribution(
        tokenizer.decode(output[0])
    )
    # Sample from the verbalized distribution
    import random
    chosen = random.choices(responses, weights=probs, k=1)[0]
    return chosen
```

### Why Verbalized Sampling Works

- **Bypasses mode collapse**: Standard sampling from aligned models heavily concentrates on one or two "safe" responses. VS forces the model to articulate alternatives it _knows_ but wouldn't normally surface.
- **Diversity is semantic**: Unlike temperature scaling (lexical noise), VS produces genuinely different approaches—the model reasons about distinct options.
- **Scales with capability**: More capable models produce better-calibrated verbalized distributions—they benefit _more_ from VS (1.6–2.1× diversity gain in creative writing).
- **Training-free**: No fine-tuning or modified decoding; works with any instruction-following model at inference time.
- **For GRPO**: Use VS to generate the _G_ response candidates per prompt—ensures the group contains semantically diverse approaches rather than surface-level variations.

Before diving into the extensions, let us briefly recap the base GRPO algorithm established in the previous sections. The core mechanism—sampling a group of completions, normalizing their rewards, and applying a clipped policy gradient—is elegant in its simplicity. However, practitioners quickly discovered specific failure modes: pretraining bias diluting gradients (Dr. GRPO), symmetric clipping limiting exploration (DAPO), wasteful large group sizes (2-GRPO), and reward-scale imbalance in multi-objective settings (GDPO). The following sections address each of these in turn.

### GRPO Baseline Recap

Given a prompt _q_, sample _G_ completions {_o_1_, . . . , oG_} from the current policy _πθ_. Compute rewards {_r_1_, . . . , rG_} and normalise:

> 🖼 [Figure: GRPO advantage normalization formula Âi = (ri − µr)/(σr + ϵ), and the clipped surrogate loss L_GRPO per token]

The clipped surrogate loss (per token) is:

> 🖼 [Figure: GRPO per-token clipped surrogate loss formula, where ρi,t = πθ(oi,t|q, oi,<t) / πold(oi,t|q, oi,<t)]

## 7.5.2 DAPO — Dynamic Adaptive Policy Optimization

### Why DAPO?

Base GRPO uses _symmetric_ clipping: the policy is equally constrained whether it wants to increase or decrease the probability of a token. But exploration and exploitation have different risk profiles. Increasing the probability of a good token is generally safe; suppressing a token that happened to appear in a bad completion can be catastrophically wrong if the token itself is neutral. DAPO [184] introduces five targeted fixes that together substantially improve training stability and final performance.

### Component 1 – Asymmetric Clipping (Clip-Higher)

Standard PPO/GRPO clips the importance ratio symmetrically at [1−ϵ, 1+ϵ]. DAPO replaces this with an asymmetric band:

> 🖼 [Figure: DAPO asymmetric clipping band formula with epsilon_high]

where _ϵ_high _> ϵ_ (typical values: _ϵ_ = 0.2, _ϵ_high = 0.28). When the advantage is positive the policy is allowed to move further toward the good token; when the advantage is negative the usual conservative clipping applies to avoid over-suppression.

### Component 2 – Token-Level Loss Aggregation

Base GRPO divides the loss by the _number of sequences G_. DAPO divides by the _total number of tokens_ across all sequences:

> 🖼 [Figure: DAPO token-level loss aggregation formula]

This prevents long completions from dominating the gradient signal simply because they contain more tokens.

### Component 3 – Overlong Filtering

When a completion is truncated (no EOS token within the maximum length budget), it provides _misleading_ signal: the model is penalised for tokens that were generated correctly but happened to appear before the truncation boundary. DAPO masks these completions entirely:

> 🖼 [Figure: DAPO overlong filtering mask formula]

### Component 4 – Soft Overlong Punishment

Rather than a hard mask, a softer variant applies a length penalty that grows smoothly as completions approach the maximum length _L_max:

> 🖼 [Figure: DAPO soft overlong punishment formula with L_cache threshold]

where _L_cache is a "safe" length threshold.

### Component 5 – Dynamic Sampling

DAPO re-samples prompts whose entire group of completions receives the same reward (all correct or all incorrect), because such groups contribute zero gradient after normalisation. This keeps the effective batch size stable throughout training.

### DAPO in TRL

```python
from trl import GRPOConfig, GRPOTrainer

config = GRPOConfig(
    # Asymmetric clipping
    epsilon=0.2,
    epsilon_high=0.28,  # Clip-Higher
    # Token-level loss
    loss_type="dapo",  # enables token-level aggregation
    # Overlong filtering
    mask_truncated_completions=True,
    # Generation budget
    max_completion_length=1024,
    num_generations=8,
    # Note: DAPO loss internally handles zero-variance group filtering
)
trainer = GRPOTrainer(
    model=model,
    reward_funcs=[reward_fn],
    args=config,
    train_dataset=dataset,
)
trainer.train()
```

### When to Use DAPO

- Long-form reasoning tasks where completions frequently hit the length limit.
- Any setting where you observe reward variance collapsing mid-training.
- When base GRPO shows instability (loss spikes, entropy collapse).
- Recommended as a _drop-in improvement_ over base GRPO for most tasks.

## 7.5.3 GSPO — Group Sequence Policy Optimization

### The Off-Policy Problem

GRPO clips importance ratios _per token_. But a sequence of 500 tokens can have a product of per-token ratios that is astronomically large or small, even if each individual ratio is within [1−ϵ, 1+ϵ]. When training for multiple gradient steps on the same batch (off-policy), this mismatch grows rapidly and the clipping bound becomes meaningless at the sequence level.

GSPO [185] defines a _sequence-level_ importance weight as the geometric mean of per-token ratios, which equals the _|oi|_-th root of the full sequence probability ratio:

> 🖼 [Figure: GSPO sequence-level importance weight formula, geometric mean of per-token ratios]

This is the _length-normalised_ sequence probability ratio. The GSPO loss clips this single scalar per sequence:

> 🖼 [Figure: GSPO loss clipping a single sequence-level scalar]

### GSPO vs GRPO Clipping

- **GRPO**: clips each of the _|oi|_ per-token ratios independently. A sequence can have all ratios within bounds yet have a product ratio of 10^50.
- **GSPO**: clips the geometric mean once per sequence. Guarantees the _sequence-level_ policy shift is bounded.
- GSPO is theoretically correct for off-policy IS; GRPO is an approximation.

### GSPO in TRL

```python
from trl import GRPOConfig, GRPOTrainer

config = GRPOConfig(
    # Sequence-level importance sampling
    importance_sampling_level="sequence",  # GSPO mode
    # Off-policy: reuse each batch for multiple gradient steps
    steps_per_generation=4,
    num_generations=8,
    epsilon=0.2,
)
trainer = GRPOTrainer(
    model=model,
    reward_funcs=[reward_fn],
    args=config,
    train_dataset=dataset,
)
```

### When to Use GSPO

GSPO is most beneficial when `steps_per_generation > 1` (off-policy training). For purely on-policy training (steps_per_generation = 1) the difference from GRPO is negligible. Off-policy training can dramatically reduce generation cost (the most expensive step), making GSPO + off-policy a strong efficiency choice.

## 7.5.4 Dr. GRPO — Debiased Reward GRPO

### The Pretraining Bias Problem

Standard GRPO normalises advantages within a group, but the _pretraining distribution_ introduces a systematic bias: tokens that are common in pretraining data receive large gradients even when they carry no task-relevant information. Dr. GRPO [186] identifies and corrects this bias, focusing gradient signal on _informative_ tokens.

Dr. GRPO modifies the per-token gradient weight to account for the token's marginal contribution to the reward signal. Tokens that the model already assigns high probability to (regardless of the reward) are down-weighted:

> 🖼 [Figure: Dr. GRPO debiased gradient weight formula using reference model π_ref]

where _π_ref is the reference (pretrained) model. This is a form of _token efficiency_: the gradient is concentrated on tokens where the policy genuinely needs to change.

### Dr. GRPO in TRL

```python
from trl import GRPOConfig, GRPOTrainer

config = GRPOConfig(
    loss_type="dr_grpo",
    num_generations=8,
    beta=0.04,  # KL penalty coefficient
)
trainer = GRPOTrainer(
    model=model,
    ref_model=ref_model,  # required for token weighting
    reward_funcs=[reward_fn],
    args=config,
    train_dataset=dataset,
)
```

### When to Use Dr. GRPO

- When training on tasks with a large vocabulary mismatch between pretraining and RL.
- When you observe that common filler tokens dominate the gradient.
- Pairs well with a reference model that is close to the initial policy.

## 7.5.5 2-GRPO — Minimal Two-Rollout GRPO

### "It Takes Two" Insight

The "It Takes Two" paper [187] demonstrates empirically and theoretically that GRPO with _G_ = 2 (just two completions per prompt) matches or exceeds GRPO with _G_ = 16 on most reasoning benchmarks. This is surprising – why would fewer samples be sufficient?

The key insight is that GRPO's effectiveness does _not_ primarily come from accurate advantage estimation (which requires large _G_). Instead, it comes from an implicit _contrastive objective_ that is structurally similar to DPO:

> 🖼 [Figure: GRPO implicit contrastive objective formula, structurally similar to DPO]

where _o⁺_ is the higher-reward completion and _o⁻_ the lower-reward one. With _G_ = 2, this contrastive structure is explicit. With _G_ = 16, the same signal is present but diluted by redundant pairs.

### Compute Savings from 2-GRPO

- _G_ = 2 vs _G_ = 16: **8× less generation compute**.
- Generation is typically the bottleneck (60–80% of wall-clock time).
- Total training speedup: approximately 4–6× end-to-end.
- No accuracy loss on GSM8K, MATH, and code benchmarks.

### 2-GRPO in TRL

```python
from trl import GRPOConfig, GRPOTrainer

config = GRPOConfig(
    num_generations=2,  # The key change -- just two rollouts
    loss_type="grpo",  # Standard GRPO loss is fine
    epsilon=0.2,
    # With G=2, batch size must be at least 2*num_prompts_per_step
    per_device_train_batch_size=2,
)
trainer = GRPOTrainer(
    model=model,
    reward_funcs=[reward_fn],
    args=config,
    train_dataset=dataset,
)
```

### Caveats of 2-GRPO

With _G_ = 2, advantage normalisation is over only two values, so the normalised advantages are always {+1, −1} (or {0, 0} if rewards are equal). This means the gradient magnitude is fixed regardless of the reward gap. For tasks where the _magnitude_ of the reward difference matters (e.g., partial credit), larger _G_ may still be beneficial.

## 7.5.6 SAPO — Soft Adaptive Policy Optimization

### The Brittleness of Hard Clipping

PPO-style clipping creates a discontinuous gradient: the gradient is zero outside the clip band and non-zero inside. This "cliff edge" can cause instability near the boundary and makes the trust region sensitive to the choice of _ϵ_. SAPO [188] replaces the hard clip with a smooth, temperature-controlled gate function.

SAPO replaces the min(_ρA_, clip(_ρ, ·_)_A_) objective with a smooth surrogate:

> 🖼 [Figure: SAPO smooth surrogate objective formula using sigmoid gate]

where _σ_ is the sigmoid function and _τ_+_, τ_−_ are asymmetric temperature parameters. A higher temperature produces a softer gate (more exploration); a lower temperature approaches hard clipping.

### SAPO Temperature Intuition

- _τ_+ = 1.0: moderate gate for positive advantages (allow exploration).
- _τ_− = 1.05: slightly softer gate for negative advantages (avoid over-suppression).
- As _τ →_ 0: recovers hard PPO clipping.
- As _τ → ∞_: recovers unclipped policy gradient.

### SAPO in TRL

```python
from trl import GRPOConfig, GRPOTrainer

config = GRPOConfig(
    loss_type="sapo",
    sapo_temperature_pos=1.0,  # tau_+ for positive advantages
    sapo_temperature_neg=1.05,  # tau_- for negative advantages
    num_generations=8,
)
trainer = GRPOTrainer(
    model=model,
    reward_funcs=[reward_fn],
    args=config,
    train_dataset=dataset,
)
```
