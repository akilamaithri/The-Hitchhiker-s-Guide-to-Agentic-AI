---
title: "System Design Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "523–526"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/03_system_design_questions.md"
tags: []
---
## **27.3 System Design Questions**

## **Q6: Design an RLHF system for training a 70B model. Walk through every component.**

**Answer** : Three-cluster decoupled architecture on 72 A100-80GB GPUs: **Cluster 1 — Generation (32 GPUs)** :

- 8 vLLM instances, TP=4 each. PagedAttention + speculative decoding (1B draft model).

- Continuous batching, max 256 sequences in flight. INT8 weights for bandwidth.

- Output: (prompt, response, per-token log-probs). Throughput: _∼_ 500 responses/minute.

- Stateless: just loads latest weights from shared store. Trivial recovery.

**Cluster 2 — Scoring (8 GPUs)** :

   - Reward model (70B, INT8 = 70GB) on 4 GPUs (TP=4).

   - Reference model (70B, INT8) on 4 GPUs (TP=4). Computes per-token log-probs for KL.

   - Output: reward scores + KL per token. Lightweight, batch inference.

- **Cluster 3 — Training (32 GPUs)** :

   - Policy model with FSDP (ZeRO-3). Flash Attention 2. Gradient checkpointing.

   - Consumes scored experiences from buffer. PPO update: 4 epochs on mini-batch of 16.

   - Pushes updated weights to shared store every 50 steps (async, background transfer).

   - Async checkpoint every 100 steps (non-blocking write to NVMe + S3 backup).

## **Connection fabric** :



- Gen _→_ Score: Ray/Redis queue ( _∼_ 10 MB per batch: token IDs + log-probs)

- Score _→_ Train: Experience buffer (circular, holds last 500 steps)

- Train _→_ Gen: Weight store on shared parallel FS (Lustre/GPFS). 140GB push every 50 steps, async.

**Overlap** : While training processes step _N_ , generation is already producing data for step _N_ + 1. This hides generation latency, achieving 1.3–1.5 _×_ throughput vs monolithic. _**Review:** Chapter 11 (System Architecture & Infrastructure at Scale)._

## **Q7: How do you handle the generation bottleneck? Quantify the solutions.**

**Answer** : Generation = 60–70% of total RLHF wall-clock time. Root cause: autoregressive decoding is memory-bandwidth bound (arithmetic intensity _≈_ 1 FLOP/byte vs roofline of 156 FLOP/byte on A100).

**Solutions ranked by impact** :

**1. Decouple gen from training** (1.3–1.5 _×_ end-to-end): Run generation on separate hardware, overlap with training. The single biggest architectural win.

**2. vLLM with PagedAttention** (2–4 _×_ ): Eliminates 60–80% KV cache memory waste from internal fragmentation. Enables 3–4 _×_ larger batches = better bandwidth utilization.

**3. Continuous batching** (1.5–2 _×_ ): Don’t wait for longest sequence to finish. Start new sequences immediately in freed slots. Keeps GPUs busy.

**4. Speculative decoding** (2–3 _×_ ): 1B draft model proposes 5 tokens. 70B model verifies all 5 in one forward pass (parallel!). Accept 3–4 on average _→_ 3–4 tokens per forward pass instead of 1. **5. INT8/FP8 for generation weights** (2 _×_ ): Halves the 140GB weight read per token. Quality loss is minimal because (a) we’re sampling with temperature anyway, and (b) only generation uses INT8, training stays BF16.

**6. CUDA graphs + kernel fusion** (1.1–1.3 _×_ ): Eliminate Python/CUDA launch overhead. Fuse layernorm+attention+MLP into fewer kernels.

- **Combined** : 1 _._ 5 _×_ 3 _×_ 1 _._ 5 _×_ 2 _._ 5 _×_ 2 _×_ 1 _._ 2 = 40 _×_ over naive. In practice, diminishing returns limit total to _∼_ 10–20 _×_ over naive implementation.

_**Review:** Chapters 2 and 11 (Systems Foundations; System Architecture)._

## **Q8: Explain weight synchronization in a decoupled system. How much staleness can you tolerate?**

## **Answer** :

- **The problem** : Generation cluster uses policy weights to produce responses. Training cluster updates those weights. They’re on different hardware. How to keep them in sync?

- **Why perfect sync is wasteful** : Full sync of 70B BF16 = 140GB. At InfiniBand 400Gb/s (50GB/s): 2.8s per sync. If you sync every step (every 50–90s), you spend 3–5% of time on weight transfer. Acceptable, but unnecessary.

## **Staleness tolerance analysis** :

- Per-step policy change: _∼_ 0.1% (measured by mean param delta)

- 50 steps: _∼_ 5% cumulative drift

- PPO clip range: handles up to 20% probability ratio deviation

- Empirical: 50-step staleness _→ <_ 2% quality degradation (measured by win-rate)

## **Production strategy** :

1. Every 50 training steps: push full BF16 checkpoint to shared store (2.8s transfer)

2. Generation cluster: non-blocking weight reload between batches



3. Delta compression (optional): Only send changed parameters (INT8 delta _≈_ 5GB), apply as offset. 10 _×_ less bandwidth.

4. For very large scale (256+ GPUs): streaming sync — continuously send small chunks in background. Average staleness: 5–10 steps.

**Important subtlety** : Log-probs computed during generation use stale weights. The PPO ratio _π_ new _/π_ old computes _π_ old using these stale log-probs. This is fine because PPO is designed for off-policy corrections.

_**Review:** Chapter 11 (System Architecture & Infrastructure at Scale)._

## **Q9: How would you make this fault-tolerant at 512 GPUs?**

**Answer** : At 512 GPUs, MTBF is 4–8 hours. A 5-day training run will see 15–30 failures. **Architecture-level resilience** :

- Generation cluster = stateless. Failed instance restarts in _<_ 60s (just load weights, no state).

- Training cluster = stateful. Needs checkpoint-based recovery.

- Scoring cluster = stateless. Same as generation.

## **Checkpointing strategy** :

- Frequency: Every 50–100 steps (5–10 min of training).

- Method: Async (non-blocking). Background thread writes while next step proceeds. Uses FSDP’s distributed save (each rank saves its shard in parallel).

- Contents: Model weights, optimizer states (Adam m/v), LR scheduler, RNG states, KL adaptive coefficient, global step counter, replay buffer pointer.

- Storage: Local NVMe (fast, 30s for 70B) + async copy to S3/shared FS (durable).

- Retention: Keep last 3 checkpoints. Auto-delete older ones.

## **Detection and recovery flow** :

1. NCCL collective timeout (60s) or heartbeat miss (10s) _→_ failure detected.

2. Identify failed node(s) via NVML health check.

3. Option A (fast, _<_ 2 min): Torch Elastic shrinks world size, redistributes shards, continue with _N −_ 1 nodes. Request replacement in background.

4. Option B (clean, _∼_ 5 min): Bring up replacement node, rebuild process group, load last checkpoint, resume.

5. Experience buffer is persisted — no regeneration needed.

**Prevention** : Pre-screening stress test (GEMM, memory, NVLink). ECC error monitoring (preemptive migration if errors spike). Hot spare nodes (pre-loaded with environment). Dual-rail InfiniBand for network redundancy.

_**Review:** Chapter 11 (System Architecture & Infrastructure at Scale)._

## **Q10: How do you scale from 7B to 70B to 405B? What changes at each scale?**

**Answer** :

**7B (single 8-GPU node, hours)** :



- Architecture: Monolithic (TRL default). All models on same GPUs.

- Memory: LoRA + INT8 ref/RM fits in 8 _×_ 80GB easily.

- Parallelism: DP=8 or FSDP within node. No network communication.

- Hyperparams: LR=5 _×_ 10 _[−]_[6] , aggressive _β_ =0.02, 50K–100K steps.

- Time: 4–12 hours per run. Fast iteration.

## **70B (32–64 GPUs, 2–5 days)** :

   - Architecture: Semi-decoupled. vLLM generation + FSDP training.

   - Memory: ZeRO-3 essential. Gradient checkpointing. INT8 ref/RM.

   - Parallelism: TP=8 intra-node (gen), FSDP inter-node (training).

   - Hyperparams: LR=1 _._ 5 _×_ 10 _[−]_[6] , moderate _β_ =0.05, 10K–30K steps.

   - Fault tolerance: Async checkpoints, monitoring, but manageable manually.

- **405B (256–512 GPUs, 1–3 weeks)** :

   - Architecture: Fully decoupled. Separate clusters. Weight store + queue.

   - Memory: ZeRO-3 + TP=8 + PP=2 for training. INT4 generation.

   - Parallelism: 3D parallelism (TP _×_ PP _×_ DP = 8 _×_ 2 _×_ 16 = 256 GPUs training).

   - Hyperparams: LR=5 _×_ 10 _[−]_[7] , very conservative _β_ =0.1, 2K–5K steps.

   - Fault tolerance: Mandatory. Elastic training, redundant checkpoints, hot spares.

   - Key change: Much less RL training needed (model is already very capable from pretraining). But each step is 50 _×_ more expensive, so instability is catastrophic.

**Paradox** : Larger models are actually _easier to RL-train per step_ (more stable, smoother loss landscape). But the cost of instability scales with model size — a bad run at 405B wastes $100K+ in compute.

_**Review:** Chapter 11 (System Architecture & Infrastructure at Scale)._
