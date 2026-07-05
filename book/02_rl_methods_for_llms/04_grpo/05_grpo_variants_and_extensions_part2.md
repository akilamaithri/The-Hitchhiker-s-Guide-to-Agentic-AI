---
title: "7.5 GRPO Variants and Extensions (Part 2)"
chapter: "Chapter 7 — GRPO: Group Relative Policy Optimization"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "167–173"
file_path: "book/02_rl_methods_for_llms/04_grpo/05_grpo_variants_and_extensions_part2.md"
tags: []
---

# 7.5 GRPO Variants and Extensions (Part 2)

## 7.5.7 TIS and MIS — Truncated and Masked Importance Sampling

### The Silent vLLM Probability Mismatch

When using vLLM for fast generation, the log-probabilities returned by vLLM differ from those computed during the training forward pass [189]. This is _not_ a bug – it arises from different CUDA kernels, different floating-point precision, and different attention implementations (e.g., FlashAttention vs PagedAttention). The mismatch silently breaks the on-policy assumption: the "old policy" probabilities used to compute importance ratios are wrong, leading to biased gradient estimates.

### Truncated Importance Sampling (TIS)

TIS corrects the bias by multiplying the gradient by a truncated correction factor:

> 🖼 [Figure: TIS truncated correction factor formula using π_train and π_vllm]

where _π_train is the probability from the training forward pass and _π_vllm is the probability reported by vLLM. The truncation at _C_ prevents extreme corrections from destabilising training.

### Masked Importance Sampling (MIS)

MIS takes a harder approach: it zeros out the gradient for any sequence where the correction ratio exceeds a threshold _C_:

> 🖼 [Figure: MIS masking formula zeroing gradient above threshold C]

This is more conservative but avoids the risk of large (even truncated) correction weights.

### Sequence-Level vs Token-Level IS

Both TIS and MIS can be applied at the token level or the sequence level:

- **Sequence-level**: compute the ratio as the geometric mean over all tokens (as in GSPO). Theoretically correct but higher variance.
- **Token-level**: compute a separate ratio for each token. Biased (the product of per-token corrections is not the sequence correction) but lower variance.

### TIS and MIS in TRL

```python
from trl import GRPOConfig, GRPOTrainer

# Truncated IS correction for vLLM probability mismatch
config_tis = GRPOConfig(
    use_vllm=True,
    vllm_importance_sampling_correction=True,
    vllm_importance_sampling_mode="sequence_truncate",  # TIS
    vllm_importance_sampling_cap=5.0,  # C threshold
)
# Masked IS correction
config_mis = GRPOConfig(
    use_vllm=True,
    vllm_importance_sampling_correction=True,
    vllm_importance_sampling_mode="sequence_mask",  # MIS
    vllm_importance_sampling_cap=3.0,
)
```

### When to Use TIS/MIS

- **Always** consider enabling when using vLLM for generation.
- TIS is preferred when the mismatch is small (same model, different precision).
- MIS is preferred when the mismatch is large or unpredictable.
- Sequence-level IS is theoretically preferred; token-level is a practical compromise.

## 7.5.8 VESPO — Variational Sequence-Level Soft Policy Optimization

### Principled Reward Reshaping

Most GRPO variants modify the clipping mechanism heuristically. VESPO derives a principled reward-reshaping kernel from a variational inference framework, treating policy optimisation as approximate posterior inference. VESPO [190] derives a resulting kernel that is smooth, asymmetric, and naturally handles staleness in asynchronous or off-policy training.

VESPO derives a weighting function _W_(_τ_) for each trajectory _τ_ from the variational objective. The final gradient weight takes the form:

> 🖼 [Figure: VESPO gradient weight formula using W(τ) = πθ(τ)/πold(τ)]

where _W_(_τ_) = _πθ_(_τ_)/_π_old(_τ_) is the sequence-level importance weight, _k_ controls the sharpness of the weighting, and _λ_ controls the exponential decay for stale (low-weight) trajectories. This kernel:

- Is smooth everywhere (no discontinuous gradient at clip boundaries).
- Naturally down-weights stale trajectories (_W ≪_ 1) via the exponential term.
- Is asymmetric: high-weight trajectories (_W >_ 1) are treated differently from low-weight ones.

### VESPO in TRL

```python
from trl import GRPOConfig, GRPOTrainer

config = GRPOConfig(
    loss_type="vespo",
    vespo_k_pos=2.0,  # sharpness exponent (positive advantages)
    vespo_lambda_pos=3.0,  # staleness decay (positive advantages)
    num_generations=8,
    steps_per_generation=2,  # off-policy; VESPO handles staleness
)
trainer = GRPOTrainer(
    model=model,
    reward_funcs=[reward_fn],
    args=config,
    train_dataset=dataset,
)
```

## 7.5.9 DPPO — Direct Policy Divergence Policy Optimization

### The Problem with Ratio Clipping

PPO's ratio clipping is a proxy for constraining the KL divergence between old and new policy. But the proxy is imperfect: clipping over-penalises low-probability tokens (where a small absolute change in probability corresponds to a large ratio change) and under-penalises high-probability tokens (where a large absolute change corresponds to a small ratio change). DPPO [191] replaces ratio clipping with _direct divergence estimates_.

DPPO computes the trust region constraint directly using either Total Variation (TV) or KL divergence between the old and new policy distributions:

_L_DPPO = −E[_A_ · _πθ_(_o|q_) · **1**[_D_(_πθ∥π_old) ≤ _δ_]],

where _D_ is the chosen divergence measure. In practice, DPPO approximates this with token-level binary or top-_k_ masks:

- **binary_tv**: mask tokens where _|πθ − π_old_| > δ_.
- **binary_kl**: mask tokens where _πθ_ log(_πθ/π_old) _> δ_.
- **topk_tv**: keep only the top-_k_ tokens by TV contribution.
- **topk_kl**: keep only the top-_k_ tokens by KL contribution.

### DPPO – Conceptual Implementation

DPPO is not yet available as a built-in TRL trainer. A custom implementation would use GRPOTrainer with a modified loss that clips based on distributional divergence (TV or KL) rather than the standard probability ratio:

```python
# Pseudocode: DPPO requires a custom trainer subclass
from trl import GRPOConfig, GRPOTrainer

config = GRPOConfig(
    num_generations=8,
    beta=0.04,
)
# Override the loss computation to use distributional clipping:
# clip when TV(pi_new||pi_old) > delta, rather than when
# pi_new/pi_old exceeds [1-eps, 1+eps]
```

### DPPO is Research-Stage

DPPO is a recent research contribution and is not yet integrated into mainstream RL libraries. It is most useful when you observe that standard ratio clipping is failing (e.g., on tasks with highly skewed token probability distributions).

## 7.5.10 ScaleRL and CISPO

### Scaling Laws for RL

The ScaleRL paper [192] conducts a systematic study of what makes RL training for LLMs scale effectively. The key finding is that two modifications – batch-level reward scaling and DAPO-style token-level loss – together unlock strong performance at scale, while neither alone is sufficient. CISPO (Clipped IS Policy Optimization) is the resulting algorithm.

### Batch-Level Reward Scaling

Standard GRPO normalises rewards within a group of _G_ completions for a single prompt. CISPO normalises rewards across the _entire batch_:

> 🖼 [Figure: CISPO batch-level reward normalization formula using µ_batch and σ_batch]

where _µ_batch and _σ_batch are computed over all rewards in the current training batch. This provides a more stable baseline and prevents any single prompt from dominating the gradient.

### CISPO Loss

CISPO combines batch-level scaling with DAPO's token-level loss aggregation and asymmetric clipping:

> 🖼 [Figure: CISPO combined loss formula with overlong-filtering mask m_i,t]

where _mi,t_ is the overlong-filtering mask.

### CISPO in TRL

```python
from trl import GRPOConfig, GRPOTrainer

config = GRPOConfig(
    loss_type="cispo",
    scale_rewards="batch",  # batch-level reward normalisation
    mask_truncated_completions=True,
    epsilon=0.2,
    epsilon_high=5.0,  # epsilon_max for CISPO (ScaleRL paper)
    num_generations=8,
)
trainer = GRPOTrainer(
    model=model,
    reward_funcs=[reward_fn],
    args=config,
    train_dataset=dataset,
)
```

### ScaleRL Key Findings

1. Batch-level reward scaling alone: modest improvement.
2. Token-level loss alone: modest improvement.
3. Both together: **synergistic** – significantly better than either alone.
4. Larger batch sizes benefit more from batch-level scaling.
5. CISPO is the recommended default for large-scale RL training.

## 7.5.11 GDPO — Group Reward-Decoupled Policy Optimization

### The Multi-Reward Collapse Problem

In multi-objective RL (e.g., optimising for both correctness and format), standard GRPO normalises the _combined_ reward. If one reward has much higher variance than another, it dominates the normalised advantage, effectively ignoring the other reward. This is _advantage collapse_: the low-variance reward contributes near-zero gradient. GDPO [193] normalises each reward _independently_ before aggregating.

The core mechanism normalises each reward _independently_ before aggregating:

> 🖼 [Figure: GDPO per-reward independent normalization formula with weights w_n]

where _rn_⁽ⁱ⁾ is the _n_-th reward for completion _i_, _µn_ and _σn_ are the mean and standard deviation of reward _n_ within the group, and _wn_ are user-specified weights.

### GDPO vs Standard Multi-Reward GRPO

- **Standard**: _Âi_ = Σn wn (rn_combined⁽ⁱ⁾ − µ_combined)/σ_combined. High-variance rewards dominate.
- **GDPO**: normalise each reward separately, then combine. Each reward contributes proportionally to its weight _wn_.
- GDPO is essential when rewards have very different scales or variances.

### GDPO in TRL

```python
from trl import GRPOConfig, GRPOTrainer

config = GRPOConfig(
    multi_objective_aggregation="normalize_then_sum",
    reward_weights=[1.0, 0.5],  # weights for [correctness, format]
    num_generations=8,
)

def correctness_reward(completions, **kwargs):
    return [1.0 if is_correct(c) else 0.0 for c in completions]

def format_reward(completions, **kwargs):
    return [0.1 if has_good_format(c) else 0.0 for c in completions]

trainer = GRPOTrainer(
    model=model,
    reward_funcs=[correctness_reward, format_reward],
    args=config,
    train_dataset=dataset,
)
```

## 7.5.12 GOPO — Group Ordinal Policy Optimization

GOPO [194] starts from a simple observation: reward models are trained with pairwise comparisons ("is A better than B?"), so only the **rank order** of their outputs is trustworthy—the raw numeric scores carry no inherent meaning. Yet GRPO feeds those raw magnitudes directly into the advantage calculation. For tasks with non-verifiable rewards—summarization, open-ended chat, instruction following—this mismatch introduces noise, because a gap of 0.6 reward points might reflect genuine quality in one region of the output space and mean nothing in another.

**Key Insight**: Discard reward magnitudes entirely. Use only the **ordinal ranking** of rewards within a group.

**Algorithm**: Given a group of _N_ responses {_o_1_, . . . , oN_} with rewards {_r_1_, . . . , rN_}:

1. Rank responses by reward: assign rank rank(_oi_) ∈ {1, . . . , _N_} (1 = worst, _N_ = best).
2. Replace raw advantages with rank-based scores:

_Âi_^GOPO = _f_(rank(_oi_)/_N_)   (7.2)

where _f_ is a monotonic transformation (e.g., linear mapping to [−1, 1] or quantile normalization).

3. Apply PPO-style clipped objective using rank-based advantages.

### Comparison with GRPO

| Aspect | GRPO | GOPO |
|---|---|---|
| Advantage signal | Âi = (ri − µ)/σ (uses magnitudes) | Âi = f(ranki/N) (uses ordinal rank only) |
| Sensitivity to reward scale | High — miscalibrated RM scores distort advantages | None — invariant to monotonic reward transformations |
| Best for | Verifiable rewards (binary, well-calibrated) | Non-verifiable rewards (RM-based, noisy magnitudes) |

**Empirical gains** (over GRPO on non-verifiable tasks):

- Reward curves (both training and held-out) sit above GRPO throughout optimization
- Win-rates judged by a separate LLM evaluator improve at most training checkpoints
- Convergence is markedly faster—matching GRPO's final quality with fewer gradient steps
- The advantage grows as the reward model becomes noisier or more poorly calibrated

### When to Use GOPO vs. GRPO

- **Use GRPO**: When rewards are verifiable and exact (math correctness, code tests pass/fail, binary signals). Magnitudes carry meaningful information.
- **Use GOPO**: When rewards come from a learned reward model on subjective tasks (helpfulness, style, safety). The RM's relative ordering is trustworthy but its absolute scores are arbitrary.
