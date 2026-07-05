---
title: "Training Throughput and Model FLOPs Utilization"
chapter: "System Architecture & Infrastructure at Scale"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "208–210"
file_path: "book/02_rl_methods_for_llms/08_system_architecture_and_infrastructure/11_training_throughput_and_mfu.md"
tags: []
---
## **11.11 Training Throughput and Model FLOPs Utilization**

## **11.11.1 Measuring Training Efficiency: MFU**

**Model FLOPs Utilization (MFU)** [221] is the standard metric for training efficiency:

> 🖼 [Figure: image omitted from PDF extraction]

For a transformer with _P_ parameters, _s_ sequence length, and _b_ batch size:

> 🖼 [Figure: image omitted from PDF extraction]

The factor of 6 comes from: 2 (multiply-add) _×_ 3 (forward + backward, where backward _≈_ 2 _×_ forward). The second term accounts for attention’s _O_ ( _s_[2] ) cost.

## **Why MFU Decreases with Scale**

Larger models require more parallelism, which introduces:

1. **Communication overhead** : AllGather/ReduceScatter for FSDP ( _∼_ 10–15% at 64 GPUs)

2. **Pipeline bubbles** : PP introduces idle time at start/end of micro-batches ( _∼_ 15–25% with PP=4)

3. **Memory for auxiliary models** : Reference/RM take GPU memory that could hold larger batches

4. **Load imbalance** : Not all layers have equal compute (embeddings vs transformer blocks)



**Table 11.8:** MFU benchmarks across scales and hardware

|**Model**|**Hardware**|**MFU**|**Tokens/sec/GPU**|**Confguration**|
|---|---|---|---|---|
|LLaMA-7B|8_×_A100|57%|3,200|FSDP,<br>FlashAttn,|
|||||BF16|
|LLaMA-13B|16_×_A100|52%|1,750|FSDP,<br>FlashAttn,|
|||||BF16|
|LLaMA-70B|64_×_A100|45%|380|FSDP+TP=8,|
|||||FlashAttn|
|GPT-4 (est.)|10,000+ H100|40–50%|—|3D parallelism|
|PaLM-540B|6144 TPUv4|46%|—|DP+TP+PP|



**Rule of thumb** : Target MFU _>_ 40% for training. If below 30%, diagnose with profiling.

## **11.11.2 Compute-Optimal Batch Sizing**

The effective batch size interacts with hardware utilization in non-obvious ways:

Effective batch size = micro_batch _×_ grad_accum _×_ DP degree

> 🖼 [Figure: image omitted from PDF extraction]

- **Too small** : GPU underutilized (low arithmetic intensity), communication dominates.

- **Too large** : Diminishing learning per token (critical batch size exceeded), wastes compute.

- **Sweet spot** : The _critical batch size B_ crit where gradient noise equals gradient signal. For LLMs, _B_ crit _∼_ 1–4M tokens [222].

For RLHF specifically, the batch contains _rollouts_ (not just tokens):

> 🖼 [Figure: image omitted from PDF extraction]

Typical production values: _N_ = 128 prompts, _K_ = 1–4 generations, _L_ = 256–512 tokens _→_ 32K–256K tokens per step.

## **11.11.3 Profiling and Bottleneck Diagnosis**

Key profiling tools and what they reveal:

|**Tool**|**Captures**|**Best For**|
|---|---|---|
|`torch.profiler`|Kernel timing, memory|Finding slow ops, memory leaks|
|NVIDIA Nsight Systems|Full GPU timeline|Visualizing overlap, gaps between kernels|
|`nccl_debug=INFO`|Collective sizes/times|Diagnosing communication bottlenecks|
|`torch.cuda.memory_stats`|Allocation patterns|Finding fragmentation, peak usage|
|DeepSpeed Flops Profler|Per-layer FLOPs|Identifying load imbalance|
|`py-spy` / `scalene`|CPU profling|Data loading, tokenization bottlenecks|



## **Diagnosing Low MFU: A Checklist**

1. **GPU utilization** _<_ **80%?** _→_ Data loading bottleneck (check CPU, I/O).

2. **Large gaps between kernels?** _→_ Python overhead, synchronization points. Use CUDA graphs.

3. **Communication** _>_ **20% of step time?** _→_ Reduce TP degree, increase batch size, check network health.

4. **Memory at 99%?** _→_ Cannot increase batch. Try gradient checkpointing, offloading.

5. **OOM during generation?** _→_ KV cache too large. Reduce max_seq_len or batch size for



gen.
