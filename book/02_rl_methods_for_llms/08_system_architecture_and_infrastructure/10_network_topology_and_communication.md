---
title: "Network Topology and Communication Patterns"
chapter: "Chapter 11 — System Architecture & Infrastructure at Scale"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "206–208"
file_path: "book/02_rl_methods_for_llms/08_system_architecture_and_infrastructure/10_network_topology_and_communication.md"
tags: []
---

# 11.10 Network Topology and Communication Patterns

Efficient distributed training requires understanding the hierarchical communication fabric that connects GPUs. Modern clusters use a two-tier architecture: ultra-fast intra-node links and slower but scalable inter-node networks.

## 11.10.1 Intra-Node: NVLink and NVSwitch

**Table 11.5:** NVLink generations and their impact on LLM training

| Generation | BW per link | Links/GPU | Total BW | Platform |
|---|---|---|---|---|
| NVLink 3.0 | 50 GB/s | 12 | 600 GB/s | A100 (DGX A100) |
| NVLink 4.0 | 50 GB/s | 18 | 900 GB/s | H100 (DGX H100) |
| NVLink 5.0 | 100 GB/s | 18 | 1800 GB/s | B200 (DGX B200) |

Within a single node (typically 8 GPUs), **NVSwitch** provides full-bisection bandwidth between all GPU pairs. This means any GPU can communicate with any other at full NVLink speed simultaneously—critical for Tensor Parallelism where every layer requires an AllReduce across all 8 GPUs.

## NVSwitch vs PCIe Topology

**With NVSwitch** (DGX/HGX): All 8 GPUs connected all-to-all at 600–1800 GB/s. AllReduce for TP takes ∼0.2ms per layer.

**Without NVSwitch** (PCIe-only servers): GPUs communicate through CPU PCIe root complex at 32–64 GB/s. TP across 8 GPUs becomes 10–30× slower. **Never use TP > 2 on PCIe-only systems.**

## 11.10.2 Inter-Node: InfiniBand and RoCE

For FSDP/ZeRO-3 AllGather and ReduceScatter operations across nodes, the inter-node network dominates.

**Table 11.6:** Inter-node networking options for LLM training clusters

| Technology | Bandwidth | Latency | Notes |
|---|---|---|---|
| InfiniBand NDR | 400 Gb/s (50 GB/s) | 1–2 µs | Gold standard, RDMA, lossless |
| InfiniBand NDR (dual-rail) | 800 Gb/s (100 GB/s) | 1–2 µs | Used in H100 clusters |
| RoCE v2 | 100–400 Gb/s | 2–5 µs | Cheaper, needs PFC/ECN tuning |
| Ethernet (TCP) | 100–400 Gb/s | 10–50 µs | Not suitable for >16 GPU training |

## 11.10.3 Communication Primitives and Their Costs

Understanding when each collective is used helps diagnose bottlenecks:

**Table 11.7:** NCCL collective operations in distributed LLM training

| Collective | Data Moved | Used By | When |
|---|---|---|---|
| AllReduce | 2·(N−1)/N · M | TP, DP | Sum gradients or activations across GPUs |
| AllGather | (N−1)/N · M | FSDP forward | Reconstruct full parameter tensor before matmul |
| ReduceScatter | (N−1)/N · M | FSDP backward | Distribute gradient shards after backprop |
| Broadcast | M | PP | Send activations to next pipeline stage |
| Send/Recv | M | PP | Point-to-point between adjacent stages |

where _M_ is the message size (bytes) and _N_ is the number of participants.

## Communication-Computation Overlap

Modern frameworks (FSDP, DeepSpeed) aggressively overlap communication with computation: **Forward pass** : While layer _i_ computes, AllGather prefetches parameters for layer _i_ + 1. After layer _i_ finishes, its parameters are immediately discarded ("free-after-forward").

**Backward pass** : While layer _i_ computes gradients, ReduceScatter sends layer _i_ + 1's gradients. This overlap hides 70–90% of communication latency when properly tuned.

**Tuning knobs** : `prefetch_factor` (how many layers ahead to prefetch), `reduce_bucket_size` (granularity of gradient reduction), `backward_prefetch` ("pre" vs "post" backward prefetch strategy).

## 11.10.4 Network Topology Design

Production clusters use **fat-tree** or **rail-optimized** topologies:

- **Fat-tree** : Full bisection bandwidth at every level. Any node can communicate with any other at full speed. Expensive (many switches) but maximally flexible.

- **Rail-optimized** : GPU _i_ on every node connects to the same leaf switch ("rail _i_ "). AllReduce within a rail is cheap; cross-rail traffic is expensive. Used by Meta's RSC and Google's TPU pods.

- **3D torus / Dragonfly** : Used in HPC clusters (Frontier, Aurora). Topology-aware job placement is critical.

## Job Placement Matters

On a 512-GPU cluster, random node assignment can cause 2–3× slowdown due to network congestion. **Always request contiguous node blocks.** Production schedulers (Slurm, Kubernetes) should enforce locality: all nodes in a training job should be on the same leaf switch or within one hop of each other.
