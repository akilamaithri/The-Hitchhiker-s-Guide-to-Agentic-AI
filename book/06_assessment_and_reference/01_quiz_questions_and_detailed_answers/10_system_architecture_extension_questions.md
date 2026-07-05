---
title: "System Architecture Extension Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "544–545"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/10_system_architecture_extension_questions.md"
tags: []
---
## **27.10 System Architecture Extension Questions**

## **Q44: How does speculative decoding work? When does it help for RLHF?**

**Answer** : **Problem** : Large model generates one token per forward pass ( _∼_ 70ms for 70B). Slow. **Speculative decoding** :

1. **Draft** : Small model (1–7B) generates _k_ candidate tokens quickly ( _∼_ 5ms for all _k_ ).

2. **Verify** : Large model does one forward pass scoring all _k_ tokens in parallel. Accepts tokens where _p_ large( _ti_ ) _≥ p_ draft( _ti_ ) (always). Probabilistically accepts others.

3. **Result** : On average, 3–4 tokens accepted per verification step. Speedup: 2–3 _×_ .

**Key property** : The output distribution is _identical_ to sampling from the large model alone. No quality loss. The draft model only affects speed, not output.



**For RLHF specifically** : Generation is 60% of compute. 2–3 _×_ speedup on generation = 1.5–2 _×_ end-to-end speedup. Combined with vLLM + INT8: generation goes from the bottleneck to parity with training.

**Limitations** : (1) Draft model must share tokenizer. (2) Less effective at high temperature (draft model less accurate). (3) Needs additional GPU memory for draft model. (4) Diminishing returns beyond _k_ = 5 (acceptance rate drops).

_**Review:** Chapters 2 and 11 (Systems Foundations; System Architecture)._

## **Q45: Explain the roofline model. How do you determine if a kernel is compute-bound or memory-bound?**

**Answer** : The roofline model plots achievable performance (FLOPS) as a function of arithmetic intensity (FLOPS per byte of memory traffic).

**Two regimes** :

- **Memory-bound** (left of crossover): Performance limited by how fast you can feed data to compute units. Actual FLOPS = bandwidth _×_ arithmetic intensity. GPU utilization _<_ 100%.

- **Compute-bound** (right of crossover): Performance limited by peak FLOPS. Memory is fast enough. GPU at max utilization.

**Crossover point** : Peak FLOPS / Peak Bandwidth. For A100: 312 TF / 2 TB/s = 156 FLOP/byte.

**LLM operations** :

- **Autoregressive generation** (batch=1): Read 140GB weights, do 140G FLOPs = 1 FLOP/byte. _Extremely_ memory-bound (156 _×_ below crossover). Only 0.6% GPU utilization.

- **Training forward pass** (batch=128, seq=2048): Arithmetic intensity _≈_ 200+ FLOP/byte. Compute-bound. Near peak utilization.

- **Attention** (long sequence): _O_ ( _n_[2] _d_ ) FLOPs / _O_ ( _n_[2] + _nd_ ) bytes. For long _n_ : compute-bound. For short _n_ : memory-bound. Flash Attention keeps it in SRAM regardless.

**Practical use** : If your kernel is memory-bound, reduce memory traffic (quantization, caching, tiling). If compute-bound, reduce FLOPs (pruning, distillation, lower precision). _**Review:** Chapter 2 (Systems Foundations for LLMs)._

## **Q46: How does continuous batching work and why is it essential for RLHF generation?**

**Answer** : **Static batching** : Start _B_ sequences. Wait for ALL to finish. If one sequence generates 500 tokens and another generates 50 tokens, the 50-token sequence’s GPU slot sits idle for 450 tokens.

**Continuous batching** (iteration-level scheduling): After each generation step, check which sequences are done. Immediately insert new sequences into freed slots. GPU slots are never idle. **Why essential for RLHF** :

1. RLHF generates diverse outputs (high temperature). Length variance is huge — some responses are 50 tokens, others 2000+.

2. Without continuous batching: average utilization _∼_ 40–50% (waiting for slowest sequence).

3. With continuous batching: utilization _>_ 90%. Throughput 2–3 _×_ higher.

4. RLHF needs large batches (128+ responses per step). Generating 128 responses with static batching requires max_tokens _×_ 128 sequential steps. Continuous batching amortizes this.



**Implementation** : vLLM’s scheduler checks after every decode step. Preemption: if a new high-priority request arrives and memory is full, can swap out a low-priority sequence’s KV cache to CPU and resume later.

_**Review:** Chapters 2 and 11 (Systems Foundations; System Architecture)._
