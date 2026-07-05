---
title: "Parallelism Strategies in Detail"
chapter: "Chapter 11 — System Architecture & Infrastructure at Scale"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "194–200"
file_path: "book/02_rl_methods_for_llms/08_system_architecture_and_infrastructure/02_parallelism_strategies_in_detail.md"
tags: []
---

# 11.2 Parallelism Strategies in Detail

Training large language models requires distributing computation across many GPUs. There are fundamentally different _axes_ along which to parallelize, each with distinct trade-offs. This section provides detailed coverage of each strategy with mathematical formulations, diagrams, and practical guidance.

> 🖼 [Figure 11.2: Overview of the four parallelism strategies. Production systems typically combine 2–3 of these simultaneously.]

## 11.2.1 Data Parallelism (DP) and Distributed Data Parallelism (DDP)

Data Parallelism is the simplest and most common form of distributed training [205]. Each GPU holds a _complete copy_ of the model, processes a different mini-batch, and synchronizes gradients.

**Vanilla DP (PyTorch `DataParallel`).** A single-process approach where one "master" GPU scatters input, gathers outputs, and broadcasts gradients. Limited by GIL and PCIe bandwidth to the master GPU.

**Distributed Data Parallelism (DDP, `DistributedDataParallel`).** Multi-process: each GPU runs its own process. Gradients are synchronized via ring-AllReduce [206] in the background while backward computation continues.

> 🖼 [Figure 11.3: DDP — each GPU holds a full model replica and processes a different batch. Gradients are averaged via ring AllReduce, overlapped with backward computation.]

**Key properties of DDP** :

- **Memory** : Each GPU stores full model + optimizer + gradients. For 70B BF16: ∼560 GB/GPU—impossible without memory optimizations.

- **Communication** : One AllReduce of gradient tensor per step. Size = model parameters × 2 bytes (BF16). Ring AllReduce cost: 2·(N−1)/N · M bytes transferred per GPU.

- **Scaling** : Near-linear up to ∼64 GPUs. Beyond that, communication starts to dominate.

- **Gradient bucketing** : DDP groups parameters into buckets (default 25 MB) and starts AllReduce as soon as a bucket's gradients are ready—overlapping communication with backward computation.

```python
import torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP

dist.init_process_group(backend="nccl")  # NCCL for GPU communication
model = model.to(local_rank)
model = DDP(model, device_ids=[local_rank],
            gradient_as_bucket_view=True,  # Memory optimization
            static_graph=True)  # Enable comm optimizations
```

## DP vs DDP — Always Use DDP

PyTorch's legacy `DataParallel` (DP) should **never** be used for LLM training:

- Single-process, limited by Python GIL

- All gradients funnel through GPU 0 (bottleneck)

- 2–3× slower than DDP even on a single node

- Cannot scale beyond one machine

DDP is the _minimum_ parallelism strategy. For LLMs >7B, FSDP/ZeRO is preferred.

## 11.2.2 Tensor Parallelism (TP)

Tensor Parallelism (Megatron-LM style [207]) splits _individual weight matrices_ across GPUs. Each GPU computes a partial result, and an AllReduce combines them.

**Column-Parallel Linear Layer.** The weight matrix _W ∈_ R^(d×h) is split column-wise across _T_ GPUs:

> 🖼 [Figure: column-parallel weight split equation]

Each GPU _i_ computes _Yi_ = _XWi_ independently (no communication). The output is split along the hidden dimension.

**Row-Parallel Linear Layer.** The weight matrix is split row-wise: _W_ = [ _W_ 0; _W_ 1; ... ; _WT−1_ ] where _Wi ∈_ R^(d/T×h). Input _X_ must also be split. Each GPU computes a partial sum, then an **AllReduce** produces the final output.

> 🖼 [Figure 11.4: Column-parallel linear layer (TP=2). The weight is split column-wise; each GPU computes XWi independently. The MLP pairs this with a row-parallel layer to avoid redundant AllReduce.]

**Transformer Block with TP.** In a Transformer layer, Megatron-LM applies TP as follows:

1. **MLP** : Column-parallel for the first linear ( _h → 4h_ ), row-parallel for the second (4 _h → h_ ). One AllReduce after the row-parallel layer.

2. **Attention** : _Q_, _K_, _V_ projections are column-parallel (split heads across GPUs). Output projection is row-parallel. One AllReduce after output projection.

3. **Total** : 2 AllReduce per transformer layer (one for attention, one for MLP).

> 🖼 [Figure 11.5: Tensor Parallel communication pattern in one Transformer block. Two AllReduce operations are required per layer—one after attention, one after MLP.]

## Why TP is Restricted to Intra-Node

Each transformer layer requires 2 AllReduce operations. For a 70B model with 80 layers, that's 160 AllReduce operations per forward pass (320 including backward). At NVLink speeds (600 GB/s), each AllReduce takes <0.5 ms. But over InfiniBand (50 GB/s), the same operation takes ∼4 ms, making the total overhead 160 × 4 = 640 ms—_longer than the computation itself_.

**Rule** : TP degree ≤ GPUs per node (typically TP ≤ 8). Use DP/FSDP for inter-node scaling.

## TP Degree Selection

- **TP=1** : No tensor parallelism. Model fits on one GPU (typically ≤13B with BF16).

- **TP=2** : Minimal split. Good for 13–34B inference on 2 GPUs. Low overhead (<5%).

- **TP=4** : Standard for 34–70B inference. Overhead 8–12%.

- **TP=8** : Full node. Required for 70B+ training. Overhead 12–18%.

- **TP>8** : Cross-node TP. Rarely used—only for 200B+ models where PP alone is insufficient. Overhead 30–50%.

**Important** : Number of attention heads must be divisible by TP degree. For LLaMA-70B (64 heads), valid TP = 1, 2, 4, 8, 16, 32, 64.

## 11.2.3 Sequence Parallelism (SP)

Sequence Parallelism [208] addresses a memory bottleneck that Tensor Parallelism alone cannot solve: the **activation memory** in LayerNorm and Dropout layers.

**The Problem.** With TP, weight memory is split across GPUs. But LayerNorm and Dropout operate on the _full_ hidden dimension and are replicated on every GPU. Their activations (needed for backward pass) consume memory proportional to _b × s × d_ —the same on every GPU, unreduced by TP.

**The Solution.** Split the _sequence dimension_ for operations that don't require cross-GPU communication (LayerNorm, Dropout, residual connections). Each GPU processes a _s/T_ slice of the sequence for these operations, then gathers the full sequence only where needed (attention, linear layers).

> 🖼 [Figure 11.6: Sequence Parallelism reduces activation memory for LayerNorm/Dropout by splitting along the sequence dimension. Communication (AllGather/ReduceScatter) replaces the AllReduce used in standard TP—same total bytes transferred, but memory is saved.]

## SP Communication is "Free"

Standard TP uses AllReduce after each sub-layer, which is equivalent to ReduceScatter + AllGather. SP simply _reorders_ these primitives:

- TP without SP: AllReduce (= ReduceScatter + AllGather) → same data on all GPUs → LayerNorm on full tensor (wasteful).

- TP with SP: ReduceScatter → each GPU has 1/T of sequence → LayerNorm on partial tensor → AllGather before next TP layer.

The total communication volume is identical! SP is purely a memory optimization with **zero additional communication cost**. It should always be enabled when using TP.

**Memory savings from SP (70B model, TP=8, batch=4, seq=2048)** :

Activation savings = ( _T −_ 1) × b × s × d × n_layers × 2 bytes = 7 × 4 × 2048 × 8192 × 80 × 2 ≈ **59 GB/GPU** (11.2)

## 11.2.4 Pipeline Parallelism (PP)

Pipeline Parallelism splits the model _vertically_ by layers, assigning consecutive groups of layers to different devices (stages). Activations flow forward through stages; gradients flow backward.

**The Bubble Problem.** Naive pipeline execution creates "bubbles"—idle time while a stage waits for input from the previous stage or gradients from the next:

> 🖼 [Figure 11.7: Pipeline bubble comparison. Left: naive pipeline with one micro-batch has 75% idle time. Right: GPipe with M=4 micro-batches reduces bubbles significantly. With M≫P, bubble fraction approaches zero.]

**Bubble Fraction Formula.** For _P_ pipeline stages and _M_ micro-batches per step:

> 🖼 [Figure: bubble fraction formula, (P−1)/M]

To keep bubble overhead <10%, you need M ≥ 10·(P−1). For PP=4: at least 30 micro-batches.

**Table 11.1:** Pipeline scheduling strategies

| Schedule | Bubble | Memory | Characteristics |
|---|---|---|---|
| GPipe | (P−1)/M | M× activations | Simple; all-forward then all-backward [209] |
| 1F1B | (P−1)/(M+P−1) | P× activations | Interleaved; steady-state memory bounded [210] |
| Interleaved 1F1B | (P−1)/(M·V+P−1) | P× activations | Virtual stages (V); further reduces bubble [211] |
| Zero-Bubble (ZB-H1) | ≈0 | P× activations | Splits backward into B and W phases [212] |

## Pipeline Schedules.

## 1F1B: The Production Standard

The **1F1B** (one-forward-one-backward) schedule [210] is used in most production systems (Megatron-LM [211], DeepSpeed [213]):

**Warmup** : Forward passes fill the pipeline (P-1 micro-batches).

**Steady state** : Alternate one forward and one backward per time slot. This bounds peak activation memory to _P_ micro-batches (vs _M_ for GPipe).

**Cooldown** : Remaining backward passes drain the pipeline.

**Memory advantage** : GPipe must store activations for _all M_ micro-batches simultaneously. 1F1B only stores _P_ sets of activations at steady state—critical when _M_ = 32 but _P_ = 4.

**Communication in PP.** Unlike TP (AllReduce), PP only requires **point-to-point** communication of activations between adjacent stages:

Data per transfer = b_micro × s × d × 2 bytes (BF16) (11.4)

For micro-batch=4, seq=2048, d=8192: 4 × 2048 × 8192 × 2 = 128 MB per transfer. At InfiniBand 50 GB/s: 2.6 ms per transfer—small relative to compute per stage.

**Load Balancing.** Not all layers have equal compute:

- **Embedding layer** : Very cheap (lookup table).

- **Transformer blocks** : Uniform compute.

- **Final LM head** : Moderate (large matrix multiply for vocabulary projection).

Assign more transformer layers to middle stages and fewer to the first/last stages to balance compute.

## 11.2.5 Fully Sharded Data Parallelism (FSDP / ZeRO-3)

FSDP [214] (PyTorch) and ZeRO-3 [213] (DeepSpeed) address the memory duplication inherent in DDP: instead of every GPU holding a full copy of parameters, gradients, and optimizer states, each GPU owns only a 1/N slice and reconstructs the full tensor on-the-fly when needed.

> 🖼 [Figure 11.8: FSDP shards all model state across GPUs. Each GPU owns 1/N of parameters, optimizer states, and gradients. Full parameters are reconstructed on-demand via AllGather before each layer's computation.]

## FSDP execution flow per layer:

1. **Forward** : AllGather parameters → compute → discard non-owned shards.

2. **Backward** : AllGather parameters (again) → compute gradients → ReduceScatter gradients (each GPU gets its gradient shard) → discard non-owned parameter shards.

3. **Optimizer step** : Each GPU updates only its owned shard using its gradient shard and optimizer states.

```python
from functools import partial
from torch.distributed.fsdp import FullyShardedDataParallel as FSDP
from torch.distributed.fsdp import ShardingStrategy, MixedPrecision, BackwardPrefetch
from torch.distributed.fsdp.wrap import transformer_auto_wrap_policy
from transformers.models.llama.modeling_llama import LlamaDecoderLayer
```

**Table 11.2:** Memory comparison: DDP vs FSDP/ZeRO stages (70B model, 8 GPUs). Baseline: BF16 params (140 GB) + BF16 grads (140 GB) + FP32 master+m+v (840 GB) = 1120 GB per GPU.

| Strategy | Sharded | Memory/GPU | Communication |
|---|---|---|---|
| DDP (no sharding) | Nothing | 1120 GB × | AllReduce (gradients only) |
| ZeRO-1 | Optimizer states | 385 GB × | AllReduce (gradients) |
| ZeRO-2 | Optimizer + gradients | 368 GB × | AllReduce (gradients) |
| ZeRO-3 / FSDP | Everything | **140 GB** ✓ | AllGather + ReduceScatter (per layer) |

```python
# Wrap model with FSDP
auto_wrap = partial(transformer_auto_wrap_policy,
                     transformer_layer_cls={LlamaDecoderLayer})
mp_policy = MixedPrecision(
    param_dtype=torch.bfloat16,
    reduce_dtype=torch.bfloat16,
    buffer_dtype=torch.bfloat16,
)
model = FSDP(
    model,
    sharding_strategy=ShardingStrategy.FULL_SHARD,  # ZeRO-3
    mixed_precision=mp_policy,
    auto_wrap_policy=auto_wrap,  # Wrap each transformer layer
    use_orig_params=True,  # Required for torch.compile compatibility
    limit_all_gathers=True,  # Bound peak memory (1 AllGather in flight at a time)
    forward_prefetch=True,  # Prefetch next layer's params during current layer
    backward_prefetch=BackwardPrefetch.BACKWARD_PRE,  # Prefetch during backward
)
```

## FSDP Communication Volume

FSDP communicates **3× more data** than DDP per step:

- DDP: 1 AllReduce of gradients = 2M bytes total across ring (where M = model size in bytes).

- FSDP: 2 AllGather (forward + backward) + 1 ReduceScatter = 3M bytes.

This is the memory–communication trade-off. FSDP is worthwhile when: (a) model doesn't fit in GPU memory with DDP, or (b) communication is well-overlapped with compute (modern frameworks achieve 70–90% overlap).

## 11.2.6 3D Parallelism: Combining Strategies

Production systems at scale (70B+) combine TP, PP, and DP/FSDP simultaneously:

## Production Recipe: 70B on 64 A100-80GB (8 nodes)

**Intra-node** (NVLink 600GB/s): TP=8 for generation, FSDP within node for training.

**Inter-node** (InfiniBand 400Gb/s): FSDP across nodes (8-way data parallel).

**Result** : Each GPU holds ∼70GB. Policy weights gathered per-layer during forward/backward.

**Pipeline Parallel** : Only if model exceeds 100B+ and won't fit with TP+ZeRO. Adds complexity (bubble overhead 10–20%) and scheduling headaches.

> 🖼 [Figure 11.9: 3D parallelism layout for 16 GPUs: TP=4 (within each box, using NVLink), PP=2 (orange arrows, stages), DP=2 (red arrows, gradient sync). Each dimension exploits a different level of the communication hierarchy.]

## Decision flowchart :

1. Does the model fit on 1 GPU? → Use DDP.

2. Does it fit on 1 node with FSDP? → Use FSDP (ZeRO-3).

3. Does it fit on 1 node with TP+FSDP? → Use TP (intra-node) + FSDP (inter-node).

4. Still doesn't fit? → Add PP across nodes. This is the last resort.

**Table 11.3:** Parallelism strategy comparison summary

| Strategy | Splits | Communication | Scaling Limit | Overhead | When to Use |
|---|---|---|---|---|---|
| DP/DDP | Batch | AllReduce (grads) | ∼64 GPUs | 5–10% | Model fits on 1 GPU |
| FSDP | Params+Opt+Grad | AllGather+RS | 100s of GPUs | 10–20% | Default for >13B |
| TP | Weight matrices | AllReduce (2/layer) | 8 GPUs (1 node) | 12–18% | Large model inference+train |
| SP | Activations (seq) | Reuses TP comms | Same as TP | ≈0% extra | Always with TP |
| PP | Layers (stages) | Point-to-point | ∼16 stages | 15–30% | 100B+ models only |
