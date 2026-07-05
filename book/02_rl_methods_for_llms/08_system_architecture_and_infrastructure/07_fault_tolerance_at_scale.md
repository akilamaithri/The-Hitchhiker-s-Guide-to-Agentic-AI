---
title: "Fault Tolerance at Scale · End-to-End Latency Breakdown · Monitoring and Observability · Network Topology and Communication Patterns"
chapter: "System Architecture & Infrastructure at Scale"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "204–208"
file_path: "book/02_rl_methods_for_llms/08_system_architecture_and_infrastructure/07_fault_tolerance_at_scale.md"
tags: []
---
## **11.7 Fault Tolerance at Scale**

## **Hardware Failure Reality**

**Individual GPU MTBF** : _∼_ 10,000 hours.

**512-GPU cluster MTBF** : 10000 _/_ 512 _≈_ 20 hours. But with software/network: **4–8 hours realistically** .

**Multi-day training run** : Will see 5–15 failures. Without fault tolerance, one failure kills everything.

**Production fault tolerance stack** :

1. **Detection** : NCCL timeout (60s), GPU heartbeat (10s), NVML health monitoring, ECC error counting.

2. **Checkpointing** : Async every 50–100 steps. Non-blocking (background thread). Save: model weights, optimizer states (Adam m/v), scheduler state, RNG states, KL coefficient, replay buffer. Keep last 3 checkpoints. Time: _∼_ 30s for 70B (parallel write to NVMe).

3. **Recovery** : (a) Generation cluster = stateless, just restart and load latest weights. (b) Training cluster: load checkpoint, rebuild NCCL process group excluding failed node, redistribute FSDP shards, resume from last checkpoint.

4. **Elastic training** : Torch Elastic / Kubernetes auto-scaling. Replace failed node within minutes. Training continues with _N −_ 1 GPUs temporarily.

5. **Prevention** : GPU health pre-screening (run GEMM stress test before starting). Hot spares on standby. Redundant network paths (dual-rail InfiniBand).

## **11.8 End-to-End Latency Breakdown**

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 11.11:** Without overlap (monolithic). With decoupled: gen overlaps with training, effective 1.4 _×_ speedup.

|**Phase**|**Time (70B)**|**Bound By**|**Optimization**|
|---|---|---|---|
|Generation (128_×_512 tok)|30–45s|Memory bandwidth|vLLM, spec decoding, INT|
|Reward scoring|5–8s|Compute (batch for-|INT8 RM, batch=128|
|||ward)||
|Reference log-probs|4–6s|Compute (batch for-|INT8 ref, or LoRA (free)|
|||ward)||
|PPO update (4 epochs)|8–12s|Compute (backprop)|FSDP, Flash Attention|
|Weight sync|0–3s|Network (async)|Delta compression, async|
|**Total (monolithic)**|**50–75s**|||
|**Total (decoupled, overlapped)**|**35–50s**||Gen overlaps with prev tr|





## **11.9 Monitoring and Observability**

## **Key Metrics to Track During RLHF Training**

**Quality metrics** (log every 10 steps):

   - Mean reward (should increase then plateau)

   - KL divergence from reference (should stay 3–10)

   - Response length distribution (watch for length hacking)

   - Entropy (should decrease slowly, not collapse)

- **System metrics** (log every step):

   - GPU utilization (target: _>_ 80% during training, _>_ 60% during gen)

   - Memory watermark per GPU (catch OOM before it happens)

   - Generation throughput (tokens/sec, should be stable)

   - Gradient norm (spikes = instability incoming)

   - NCCL communication time (detect network degradation)

## **11.10 Network Topology and Communication Patterns**

Efficient distributed training requires understanding the hierarchical communication fabric that connects GPUs. Modern clusters use a two-tier architecture: ultra-fast intra-node links and slower but scalable inter-node networks.

## **11.10.1 Intra-Node: NVLink and NVSwitch**

**Table 11.5:** NVLink generations and their impact on LLM training

|**Generation**|**BW per link**|**Links/GPU**|**Total BW**|**Platform**|
|---|---|---|---|---|
|NVLink 3.0|50 GB/s|12|600 GB/s|A100 (DGX A100)|
|NVLink 4.0|50 GB/s|18|900 GB/s|H100 (DGX H100)|
|NVLink 5.0|100 GB/s|18|1800 GB/s|B200 (DGX B200)|



Within a single node (typically 8 GPUs), **NVSwitch** provides full-bisection bandwidth between all GPU pairs. This means any GPU can communicate with any other at full NVLink speed simultaneously—critical for Tensor Parallelism where every layer requires an AllReduce across all 8 GPUs.

## **NVSwitch vs PCIe Topology**

**With NVSwitch** (DGX/HGX): All 8 GPUs connected all-to-all at 600–1800 GB/s. AllReduce for TP takes _∼_ 0.2ms per layer.

**Without NVSwitch** (PCIe-only servers): GPUs communicate through CPU PCIe root complex at 32–64 GB/s. TP across 8 GPUs becomes 10–30 _×_ slower. **Never use TP** _>_ **2 on PCIe-only systems.**

## **11.10.2 Inter-Node: InfiniBand and RoCE**

For FSDP/ZeRO-3 AllGather and ReduceScatter operations across nodes, the inter-node network dominates.



**Table 11.6:** Inter-node networking options for LLM training clusters

|**Technology**|**Bandwidth**|**Latency**|**Notes**|
|---|---|---|---|
|InfniBand NDR|400 Gb/s (50 GB/s)|1–2 _µ_s|Gold standard, RDMA, lossless|
|InfniBand NDR (dual-rail)|800 Gb/s (100 GB/s)|1–2 _µ_s|Used in H100 clusters|
|RoCE v2|100–400 Gb/s|2–5 _µ_s|Cheaper, needs PFC/ECN tuning|
|Ethernet (TCP)|100–400 Gb/s|10–50 _µ_s|Not suitable for _>_16 GPU training|



## **11.10.3 Communication Primitives and Their Costs**

Understanding when each collective is used helps diagnose bottlenecks:

**Table 11.7:** NCCL collective operations in distributed LLM training

|**Collective**|**Data Moved**|**Data Moved**|**Data Moved**|**Used By**|**When**||||||
|---|---|---|---|---|---|---|---|---|---|---|
|AllReduce|2_· N−_1<br>_N_||_· M_|TP, DP|Sum gradients or activations|||||across|
||||||GPUs||||||
|AllGather|_N−_1<br>_N_|_· M_||FSDP forward|Reconstruct|full parameter|||tensor be-||
||||||fore matmul||||||
|ReduceScatter|_N−_1<br>_N_|_· M_||FSDP backward|Distribute|gradient||shards||after|
||||||backprop||||||
|Broadcast|_M_|||PP|Send activations to|||next|pipeline||
||||||stage||||||
|Send/Recv|_M_|||PP|Point-to-point||between||adjacent||
||||||stages||||||



where _M_ is the message size (bytes) and _N_ is the number of participants.



## **Communication-Computation Overlap**

Modern frameworks (FSDP, DeepSpeed) aggressively overlap communication with computation: **Forward pass** : While layer _i_ computes, AllGather prefetches parameters for layer _i_ + 1. After layer _i_ finishes, its parameters are immediately discarded (“free-after-forward”).

**Backward pass** : While layer _i_ computes gradients, ReduceScatter sends layer _i_ + 1’s gradients. This overlap hides 70–90% of communication latency when properly tuned.

**Tuning knobs** : `prefetch_factor` (how many layers ahead to prefetch), `reduce_bucket_size` (granularity of gradient reduction), `backward_prefetch` (“pre” vs “post” backward prefetch strategy).

## **11.10.4 Network Topology Design**

Production clusters use **fat-tree** or **rail-optimized** topologies:

- **Fat-tree** : Full bisection bandwidth at every level. Any node can communicate with any other at full speed. Expensive (many switches) but maximally flexible.

- **Rail-optimized** : GPU _i_ on every node connects to the same leaf switch (“rail _i_ ”). AllReduce within a rail is cheap; cross-rail traffic is expensive. Used by Meta’s RSC and Google’s TPU pods.

- **3D torus / Dragonfly** : Used in HPC clusters (Frontier, Aurora). Topology-aware job placement is critical.

## **Job Placement Matters**

On a 512-GPU cluster, random node assignment can cause 2–3 _×_ slowdown due to network congestion. **Always request contiguous node blocks.** Production schedulers (Slurm, Kubernetes) should enforce locality: all nodes in a training job should be on the same leaf switch or within one hop of each other.
