---
title: "Model Compression Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "548–549"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/14_model_compression_questions.md"
tags: []
---
## **27.14 Model Compression Questions**

## **Q: Explain AWQ. Why does protecting 1% of weights preserve 99% of quality?**

**Answer** : AWQ (Activation-Aware Weight Quantization) observes that weight importance is highly non-uniform: weights that multiply large activations contribute disproportionately to the output. The key insight: _∥W · X∥_ depends on both _W_ and _X_ . A small weight multiplied by a large activation matters more than a large weight multiplied by a near-zero activation.

AWQ identifies the top 1% of “salient” channels (those with consistently large activation magnitudes across calibration data) and protects them by scaling: multiply salient channels by a factor _s >_ 1 before quantization (then divide by _s_ in the activation). This reduces relative quantization error for important channels.

Result: 4-bit quantization with _<_ 1% quality loss on 70B models, because the 99% of non-salient weights can tolerate aggressive quantization.

_**Review:** Chapters 1 and 2 (LLM Architecture; Systems Foundations)._

## **Q: When should you use FP8 vs. 4-bit quantization vs. BF16?**

**Answer** :

- **BF16** : Training (policy model in RLHF), when precision matters. Default for any model being updated by gradients.

- **FP8 (E4M3)** : H100 training with Transformer Engine (2 _×_ throughput, _<_ 0.5% quality loss). Also for inference on H100 when you need maximum throughput.

- **INT8/FP8 inference** : Frozen models in RLHF (reference model, reward model) — not being trained, so reduced precision is safe.

- **4-bit (AWQ/GPTQ)** : Inference serving at scale. Best memory/quality tradeoff for deployment. Also for QLoRA base model.

- **2-bit** : Experimental; edge deployment where memory is extreme constraint. Quality loss 5–10%.

**Rule** : quantize as aggressively as possible for inference, keep BF16 (or FP8 on H100) for training. _**Review:** Chapter 2 (Systems Foundations for LLMs)._

## **Q: Explain NVIDIA 2:4 structured sparsity. What’s the speedup and constraint?**

**Answer** : 2:4 sparsity means: in every group of 4 consecutive elements, exactly 2 must be zero. This is enforced at the weight level.

**Hardware support** : A100/H100 Tensor Cores have dedicated 2:4 sparse GEMM instructions that skip the zero elements, achieving exactly **2** _×_ **throughput** with no software overhead. **Constraint** : You must achieve _exactly_ 50% sparsity in this specific pattern. You can’t have 30% or 70% sparsity; you can’t have arbitrary sparsity patterns. The pruning must respect the 4-element group structure.

**How to achieve it** : After training (or during fine-tuning), for each group of 4 weights, zero out the 2 smallest by magnitude. Then fine-tune for a few hundred steps to recover quality. Quality loss: typically _<_ 1% for large models (70B+).

_**Review:** Chapter 2 (Systems Foundations for LLMs)._
