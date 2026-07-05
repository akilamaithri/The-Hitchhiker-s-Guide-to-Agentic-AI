---
title: "GPU Architecture and Hardware Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "537–539"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/07_gpu_architecture_and_hardware_questions.md"
tags: []
---
## **27.7 GPU Architecture and Hardware Questions**

## **Q30: Explain the GPU memory hierarchy. Why does it matter for LLM inference?**

**Answer** : From fastest to slowest:

1. **Registers** : Per-thread, _∼_ 256 KB/SM. Instant access (0 cycles latency).

2. **SRAM (Shared Memory)** : Per-SM, _∼_ 192–228 KB/SM (A100: 164 KB configurable). Bandwidth: _∼_ 19 TB/s aggregate. Latency: _∼_ 20 cycles.

3. **L2 Cache** : Shared across GPU, 40–60 MB (H100: 50 MB). Bandwidth: _∼_ 5 TB/s. Latency: _∼_ 200 cycles.

4. **HBM** : Main GPU memory, 80 GB (A100). Bandwidth: 2–3.35 TB/s. Latency: _∼_ 400 cycles.

5. **CPU DRAM** : Via PCIe, 512 GB+. Bandwidth: 32–64 GB/s. Latency: _∼_ 10K cycles.

**Why it matters for LLMs** : Autoregressive generation reads the full model weights ( _∼_ 140 GB for 70B) for every single token. At 2 TB/s HBM bandwidth, that’s 70ms just to stream the weights. The actual computation (one matrix-vector multiply) takes only 0.5ms. The GPU is 99% waiting for data.

**Flash Attention exploits this** : By keeping intermediate results (QK scores, softmax) in SRAM (19 TB/s) instead of writing them to HBM (2 TB/s), it eliminates 90% of the memory traffic for attention. The compute is the same, but HBM reads/writes drop 10 _×_ . _**Review:** Chapter 2 (Systems Foundations for LLMs)._

## **Q31: How does Flash Attention work? What is the online softmax trick?**

**Answer** : **Problem** : Standard attention materializes the _n × n_ attention matrix in HBM. For _n_ = 8192: 8192[2] _×_ 2 = 134 MB per head, 4.3 GB per layer with 32 heads. Must write to HBM then read back for softmax and multiply — 3 full HBM round-trips.

**Flash Attention solution** : Never store the full _n × n_ matrix. Process in tiles that fit in SRAM. **Algorithm** :



1. Split _Q_ into blocks of size _Br_ rows, _K/V_ into blocks of _Bc_ rows.

2. For each _Q_ block: iterate over all _K_ blocks, computing partial attention scores.

3. **Online softmax trick** : Maintain running max _m_ and running sum _ℓ_ for softmax normalization. When processing a new _K_ block, update: _m_ new = max( _m_ old _,_ max(scores)), rescale previous accumulator by _e[m]_[old] _[−][m]_[new] , add new contribution.

4. Output is accumulated incrementally — never needs the full _n × n_ matrix.

**Key insight** : Softmax is normally a global operation (max and[�] over all elements). The online trick decomposes it into local updates with a correction factor. Mathematically exact — no approximation.

**Result** : Memory _O_ ( _n_ ) instead of _O_ ( _n_[2] ). Speed 2–4 _×_ faster (fewer HBM accesses, more time in SRAM).

**Flash Attention 2** : Better work partitioning across warps, reduces non-matmul FLOPs by 2 _×_ . **Flash Attention 3** (H100/Hopper): Uses Tensor Memory Accelerator (TMA) for async loads, warp specialization (producer/consumer warps), FP8 support.

_**Review:** Chapters 1 and 2 (LLM Architecture; Systems Foundations)._

## **Q32: Explain PagedAttention. How does it solve the KV cache problem?**

**Answer** : **The problem** : During generation, each sequence needs a KV cache (stores K and V tensors for all previous tokens). For a 70B model: each token needs 2 _× n_ layers _× d_ model _×_ 2 bytes = 2 _×_ 80 _×_ 8192 _×_ 2 _≈_ 2 _._ 5 MB per token. A 2048-token sequence: _∼_ 5 GB of KV cache. **Traditional allocation** : Pre-allocate max_sequence_length for each active sequence. If max=2048 but average=500, you waste 75% of allocated memory. With 50 concurrent sequences, that’s hundreds of GB wasted.

**PagedAttention** : Inspired by OS virtual memory:

1. KV cache is split into fixed-size _blocks_ (pages), each holding KV for 16 tokens.

2. A _block table_ (like a page table) maps logical token positions to physical memory blocks.

3. Blocks are allocated on demand as the sequence grows. No pre-allocation waste.

4. Freed blocks return to a pool immediately when sequences finish.

## **Extra benefits** :

- **Prefix sharing** : Multiple sequences with the same system prompt share KV cache blocks (copy-on-write). Saves 30–50% memory for chat applications.

- **Preemption** : Can “swap out” a low-priority sequence’s blocks to CPU, freeing GPU memory for higher-priority requests.

- **Near-zero fragmentation** : Internal fragmentation limited to last block ( _<_ 16 tokens). External fragmentation eliminated (any free block can be used anywhere).

**Result** : 3–5 _×_ more concurrent sequences in the same memory _→_ 3–5 _×_ better throughput for serving.

_**Review:** Chapter 2 (Systems Foundations for LLMs)._

## **Q33: Compare NVLink vs InfiniBand. When do you use each in RLHF training?**

## **Answer** :

**NVLink** (intra-node, GPU-to-GPU):

- Bandwidth: 600 GB/s (A100), 900 GB/s (H100) — total bidirectional



- Latency: _∼_ 1 _µ_ s

- Scope: Within one physical node (8 GPUs connected via NVSwitch)

- Use case: **Tensor Parallelism** (TP=8). Each layer’s matrix multiply is split across GPUs, requiring AllReduce after every layer. Needs ultra-high bandwidth + low latency.

**InfiniBand NDR** (inter-node, node-to-node):

- Bandwidth: 400 Gb/s = 50 GB/s per port. With 8 ports (GPUDirect RDMA): 400 GB/s aggregate per node.

- Latency: _∼_ 1–5 _µ_ s (RDMA)

- Scope: Between nodes in a cluster. Requires switches (fat-tree topology).

- Use case: **Data Parallelism / FSDP** gradient synchronization. AllReduce of gradients happens once per training step (not per layer), so latency tolerance is higher.

## **In RLHF specifically** :

- _Generation_ : TP=8 over NVLink within node. Multiple vLLM instances across nodes don’t communicate (embarrassingly parallel).

- _Training_ : TP=8 over NVLink intra-node + FSDP over InfiniBand inter-node. Gradients synced after full backward pass.

- _Weight sync_ : Training _→_ Generation uses InfiniBand (140 GB transfer, async, takes _∼_ 3s at 50 GB/s).

_**Review:** Chapters 2 and 11 (Systems Foundations; System Architecture)._
