---
title: "6.5 How DPO Works: Full Mechanics"
chapter: "Chapter 6 — DPO: Direct Preference Optimization"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "144–148"
file_path: "book/02_rl_methods_for_llms/03_dpo/05_how_dpo_works_full_mechanics.md"
tags: []
---

# 6.5 How DPO Works: Full Mechanics

This section provides the complete computational details of DPO — what happens at the token level during training.

## 6.5.1 Sequence-Level Log-Probabilities

The key quantity in DPO is the log-probability of an **entire sequence** _y_ = (_y_1_, y_2_, . . . , yT_) given prompt _x_. This is computed as the **sum of per-token log-probabilities**:

> 🖼 [Figure: Sequence log-probability as sum of per-token log-probabilities]

Each term log _πθ_(_yt|x, y<t_) is the log-softmax output at position _t_ for the _actual_ token _yt_ in the sequence. This is identical to the cross-entropy loss used in standard language modeling — but here we **sum** rather than average.

**Critical detail**: The gradient flows through **every token position** in both _yw_ and _yl_. There is no masking of intermediate tokens — every token contributes to the sequence-level log-probability.

## 6.5.2 The DPO Loss Decomposed

Starting from the loss:

> 🖼 [Figure: DPO loss formula in terms of the implicit reward margin h_θ]

where the "implicit reward margin" _hθ_ is:

> 🖼 [Figure: Implicit reward margin h_θ formula]

Expanding into token-level terms:

> 🖼 [Figure: Token-level expansion of the implicit reward margin]

## 6.5.3 Forward Pass: Step by Step

For one training example (_x, yw, yl_):

1. **Concatenate**: Form two sequences: [_x_; _yw_] and [_x_; _yl_]. Pad to equal length within the batch.
2. **Forward pass (policy** _πθ_**)**: Run both sequences through the model. Collect logits at every response position.
3. **Extract log-probs**: At each position _t_ in the response, take log softmax(logits_t)[_yt_] — the log-probability of the actual token.
4. **Sum over tokens**:

> 🖼 [Figure: Sum of token log-probs over the response]

5. **Subtract reference** (pre-computed or from second forward pass):

> 🖼 [Figure: Subtracting reference log-probability ratio]

6. **Compute loss**: _L_ = −log _σ_(_β_ · (ratio_w − ratio_l))
7. **Backward pass**: Gradients flow back through steps 5 → 4 → 3 → 2 to update _θ_.

## 6.5.4 Token-Level Gradient Analysis

**Does every token get a gradient?** Yes. The gradient with respect to the logits at position _t_ in the chosen sequence is:

> 🖼 [Figure: Gradient of the loss with respect to logits at position t]

**Key insight**: The scaling factor _σ_(−_β_ · _hθ_) is **shared across all tokens** in both sequences. It acts as an adaptive learning rate:

- When _hθ_ is small (model can't distinguish chosen from rejected): scaling ≈ 0.5 — strong gradient, learn aggressively.
- When _hθ_ is large (model already prefers chosen): scaling ≈ 0 — negligible gradient, don't over-fit.

**Effect on chosen tokens**: Probability is _increased_ (log-prob pushed up).

**Effect on rejected tokens**: Probability is _decreased_ (log-prob pushed down).

**Relative to reference**: Only the _difference_ from _π_ref matters. If the model already assigns high probability to the chosen response (matching the reference), there's little gradient.

## 6.5.5 Per-Token vs. Sequence-Level: Length Normalization

A subtle issue: longer sequences naturally have lower log-probabilities (more terms summed, each ≤ 0). If _|yw| ≫ |yl|_, the loss can be biased toward preferring shorter responses.

**Solutions**:

- **Length-normalized DPO**: Replace log _πθ_(_y|x_) with (1/_|y|_) Σ_t log _πθ_(_yt|·_). Used in some implementations (SimPO adopts this).
- **Standard DPO**: Uses raw sum (no normalization). This _implicitly_ penalizes verbosity — the model must assign high probability to every token in the chosen response.
- **Practical impact**: On benchmarks, length-normalized DPO reduces length gaming but can hurt instruction-following quality. Standard (unnormalized) is more common in production.

## 6.5.6 Label Masking: What Gets Gradients

### Which Tokens Receive Gradient in DPO

- **Prompt tokens** (_x_): **NO gradient**. The loss is computed only over response positions. Prompt tokens provide context but their logits don't contribute to log _π_(_y|x_).
- **Chosen response tokens** (_yw_): **ALL tokens get gradient**. Each _yw_t_ contributes to the sum. Gradient pushes their probabilities up.
- **Rejected response tokens** (_yl_): **ALL tokens get gradient**. Each _yl_t_ contributes to the sum. Gradient pushes their probabilities down.
- **Padding tokens**: **NO gradient**. Masked out with attention mask.

## 6.5.7 Pseudocode: DPO Training Step

### DPO Forward + Backward (PyTorch-style)

```python
def dpo_loss(model, ref_model, batch, beta=0.1):
    """One DPO training step."""
    # batch contains: input_ids_chosen, input_ids_rejected,
    # labels_chosen, labels_rejected (prompt masked to -100)
    # 1. Forward pass: get per-token log-probs
    logps_chosen = get_sequence_logprob(model, batch["chosen"])
    logps_rejected = get_sequence_logprob(model, batch["rejected"])
    # 2. Reference log-probs (pre-computed or computed here)
    with torch.no_grad():
        ref_logps_chosen = get_sequence_logprob(ref_model, batch["chosen"])
        ref_logps_rejected = get_sequence_logprob(ref_model, batch["rejected"])
    # 3. Compute implicit reward margins
    chosen_rewards = beta * (logps_chosen - ref_logps_chosen)
    rejected_rewards = beta * (logps_rejected - ref_logps_rejected)
    # 4. DPO loss = -log(sigmoid(chosen_reward - rejected_reward))
    loss = -F.logsigmoid(chosen_rewards - rejected_rewards).mean()
    return loss

def get_sequence_logprob(model, sequences):
    """Sum of log-probs over response tokens only."""
    outputs = model(sequences["input_ids"], attention_mask=sequences["mask"])
    logits = outputs.logits[:, :-1, :]  # Shift for next-token prediction
    # Gather log-prob of actual tokens
    labels = sequences["labels"][:, 1:]  # Shifted labels
    log_probs = F.log_softmax(logits, dim=-1)
    token_logps = log_probs.gather(-1, labels.unsqueeze(-1)).squeeze(-1)
    # Mask: only sum over response tokens (labels != -100)
    mask = (labels != -100).float()
    return (token_logps * mask).sum(dim=-1)  # Shape: [batch_size]
```

## 6.5.8 Common Pitfalls

### DPO Implementation Pitfalls

- **Forgetting to mask the prompt**: If prompt tokens are included in the log-prob sum, the model optimizes for prompt likelihood (useless) and the effective _β_ is wrong.
- **Using mean instead of sum**: (1/_T_) Σ_t log _π_ vs. Σ_t log _π_ — these give different implicit length penalties. Must be consistent between _πθ_ and _π_ref.
- **Stale reference model**: If _π_ref is too far from _πθ_ (e.g., base model vs. fine-tuned), the KL term dominates and gradients vanish. Solution: use the SFT checkpoint (not base) as reference.
- _β_ **too large**: Magnifies log-prob differences → sigmoid saturates → zero gradients. Start with _β_ = 0.1, tune in [0.05, 0.5].
- _β_ **too small**: Theoretically allows more freedom from reference (weaker KL constraint), but the gradient ∝ _β_ · _σ_(−_βh_) becomes vanishingly small → loss landscape is flat → extremely slow convergence. The model has "permission" to move far but receives almost no signal telling it _where_ to move.
