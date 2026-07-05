---
title: "Reward Model and SFT Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "541–544"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/09_reward_model_and_sft_questions.md"
tags: []
---
## **27.9 Reward Model and SFT Questions**

## **Q39: Derive the Bradley-Terry reward model loss. What are its limitations?**

**Answer** : **Bradley-Terry model** : Given two responses, the probability the better one ( _yw_ ) is preferred: _P_ ( _yw ≻ yl|x_ ) = _σ_ ( _r_ ( _x, yw_ ) _− r_ ( _x, yl_ )) where _σ_ is the sigmoid. **MLE derivation** : Given _N_ preference pairs, maximize likelihood:[�] _i[P]_[(] _[y] w[i][≻][y] l[i]_[).][Take][negative] log: _L_ = _−_[�] _i_[log] _[ σ]_[(] _[r]_[(] _[x][i][, y] w[i]_[)] _[ −][r]_[(] _[x][i][, y] l[i]_[)).] **Limitations** :

1. **No ties** : BT can’t model “equally good” — forces a strict preference.

2. **Transitivity** : Assumes if A _>_ B and B _>_ C then A _>_ C. Humans aren’t transitive.

3. **Context-free** : Same reward regardless of what alternatives were available.

4. **Scalar collapse** : Compresses all quality dimensions into one number. A response can be safe but unhelpful — RM must trade off.



5. **Length bias** : Longer responses get higher scores (more information = more likely to contain what annotator wanted). Must explicitly decorrelate.

**Mitigations** : Margin loss (require minimum gap _δ_ ), reward centering (subtract running mean), length penalty during training, multi-head RM (separate scores for helpfulness/safety/accuracy). _**Review:** Chapter 9 (Reward Model Training)._

## **Q40: What is sequence packing in SFT and why does it matter?**

**Answer** : **Problem** : Training examples have variable length. Standard batching pads all examples to max_length. If max=4096 but average=500, you waste 88% of compute on padding tokens (which contribute zero gradient).

**Packing solution** : Concatenate multiple short examples into a single max_length sequence. Separate with EOS tokens. Train on all examples simultaneously.

Example: Instead of 4 sequences padded to 4096 (16K tokens, 14K padding), pack into 1 sequence of 4096 with 4 examples end-to-end (4096 real tokens, 0 padding). **4** _×_ **more efficient. Critical detail — block-diagonal attention mask** : Without special handling, example 2 attends to example 1’s tokens (cross-contamination). Must use a block-diagonal attention mask that restricts each example to only attend to its own tokens.

**In TRL** : `SFTConfig(packing=True, max_seq_length=4096)` . Handles mask automatically. **Caveats** : (1) Longer examples still need their own batch entries (can’t split mid-sequence). (2) Slight implementation complexity for position embeddings (reset per example). (3) Some argue packing changes the effective batch size (more examples per step) — adjust LR accordingly. _**Review:** Chapter 10 (SFT Best Practices and Techniques)._

## **Q41: Explain completion-only masking for SFT. What happens if you don’t use it?**

**Answer** : In chat-format SFT data: `[system] + [user message] + [assistant response]` . Standard NLL loss computes loss on all tokens including the system prompt and user message. **Problem without masking** : The model wastes capacity learning to predict the user’s message (which it will never need to generate at inference). Worse: if the training data has diverse user messages, the model gets confused about “whose turn is it?”

**Completion-only masking** : Set loss weight to 0 for all tokens in the prompt (system + user). Only compute loss on assistant response tokens.

TRL: `DataCollatorForCompletionOnlyLM(response_template="<|assistant|>")`

**Impact** : Typically 5–15% better on instruction-following benchmarks. Faster convergence

(gradient signal is concentrated on useful tokens). No change to compute cost.

**Subtlety** : Must include the response template token in the loss (teaches the model to start responding). But exclude everything before it.

_**Review:** Chapter 10 (SFT Best Practices and Techniques)._

## **Q42: How does SFT quality affect the RL ceiling? What is the pass@k diagnostic?**

**Answer** : **Ceiling theorem (informal)** : RL can only reinforce behaviors the model can already produce with non-negligible probability. If the SFT model has 0% chance of generating a correct solution, RL will never find it.

**Why** : GRPO/PPO sample from the current policy and reinforce good samples. If good samples don’t exist in the distribution, there’s nothing to reinforce. RL is exploration-limited by the base policy’s support.

**pass@k diagnostic** : Generate _k_ responses per prompt, check if _any_ is correct:

- pass@1: Model’s typical performance (greedy/low temp).

- pass@8: Upper bound of what GRPO with _G_ = 8 can achieve.

- pass@64: Upper bound for aggressive Best-of-N.

- pass@256: Approximate ceiling for RL improvement.



## **Interpretation** :

- pass@1=20%, pass@64=80%: Great! 4 _×_ headroom for RL. Strong gains expected.

- pass@1=20%, pass@64=25%: Almost no headroom. RL won’t help much. Need better SFT first.

- pass@1=5%, pass@64=60%: Model _can_ solve it but rarely does. Perfect case for RL (reinforce the rare successes).

**Rule** : If pass@64 _<_ 1.5 _×_ pass@1, invest in better SFT data before starting RL. _**Review:** Chapters 7 and 10 (GRPO; SFT Best Practices)._

## **Q43: Design a multi-objective reward system for a chat model. How do you balance helpfulness vs safety?**

**Answer** : **Architecture** : Separate reward models for each objective:

- _r_ helpful: Trained on helpfulness preferences (quality, accuracy, completeness)

- _r_ safe: Trained on safety preferences (refusals, harmlessness, no hallucination)

- _r_ format: Rule-based (follows instructions, proper formatting, appropriate length)

## **Combination strategies** :

1. **Weighted sum** (simplest): _r_ = _w_ 1 _r_ helpful + _w_ 2 _r_ safe + _w_ 3 _r_ format. Problem: safety can be outweighed by helpfulness.

2. **Constrained** (safer): Maximize _r_ helpful subject to _r_ safe _> τ_ . Implemented via: _r_ = _r_ helpful _− λ ·_ max(0 _, τ − r_ safe) with large _λ_ .

3. **GDPO normalization** (best for GRPO): Normalize each reward independently within group, then combine: _A_[ˆ] = _w_ 1 _A_[ˆ] helpful + _w_ 2 _A_[ˆ] safe. Prevents one reward from dominating due to scale differences.

4. **Lexicographic** : Safety is hard constraint (must pass), then optimize helpfulness. Train in stages: safety alignment first, then helpfulness.

**Practical weights** : Start with _w_ safe = 2 _._ 0 _, w_ helpful = 1 _._ 0 _, w_ format = 0 _._ 5. Safety gets 2 _×_ weight because its failure mode (harmful content) is much worse than helpfulness failure (mediocre answer).

_**Review:** Chapters 9 and 12 (Reward Model Training; LLM Agentic Training)._
