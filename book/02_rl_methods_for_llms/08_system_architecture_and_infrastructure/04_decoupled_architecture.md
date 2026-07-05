---
title: "Decoupled Architecture: Production Design · Weight Synchronization Strategies · Memory Optimization Techniques"
chapter: "System Architecture & Infrastructure at Scale"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "202–204"
file_path: "book/02_rl_methods_for_llms/08_system_architecture_and_infrastructure/04_decoupled_architecture.md"
tags: []
---
## **11.4 Decoupled Architecture: Production Design**

Production RLHF systems such as DeepSpeed-Chat [216] and OpenRLHF [217] use a **decoupled architecture** that separates generation, scoring, and training into independently scalable clusters.

## **Why Decouple?**

**Generation** is memory-bandwidth bound (need fast HBM, waste compute).

**Training** is compute-bound (need tensor cores, waste bandwidth during backprop).

**Same hardware can’t optimize both** : If you put everything together, you either waste compute during generation or waste bandwidth during training. Decoupling lets each cluster use optimal hardware/config.

**Practical benefits** :

• Scale generation and training independently



> 🖼 [Figure: image omitted from PDF extraction]

**Figure 11.10:** Decoupled RLHF architecture. Each cluster optimized for its workload. Scored rollouts accumulate in the experience buffer before being consumed by training.

- Generation cluster is stateless _→_ trivial fault tolerance

- Can overlap gen(step _N_ + 1) with training(step _N_ ) _→_ 30–40% speedup

- Different quantization: INT8 for generation (bandwidth), BF16 for training (precision)

## **11.5 Weight Synchronization Strategies**

|**Strategy**|**Staleness**|**Bandwidth**|**Quality Impact**|
|---|---|---|---|
|Synchronous (every step)|0 steps|140 GB/step|Perfect but too slow|
|Periodic (every 50 steps)|25 avg|2.8 GB/step amortized|_<_2% quality loss|
|Delta compression (INT8)|25 avg|0.4 GB/step|_<_3% quality loss|
|Async streaming|5–10 steps|14 GB/step (background)|_<_1% quality loss|



## **Why Staleness is OK for PPO/GRPO**

PPO’s clipped objective was _designed_ for off-policy data! The clip [1 _− ϵ,_ 1 + _ϵ_ ] bounds the impact of stale data. With 10–50 steps of staleness:

- Policy changes _∼_ 0.1–1% per step (with proper LR)

- Over 50 steps: _∼_ 5% policy drift

- PPO clip handles up to 20% drift by design

- Empirically: quality loss _<_ 2% for 50-step staleness

**Bandwidth math** : 70B BF16 = 140GB. InfiniBand 400Gb/s = 50GB/s _→_ full sync in 2.8s. With delta compression: _<_ 0.5s. Async = free (runs in background).

## **11.6 Memory Optimization Techniques**

|**ZeRO Stage**|**What Gets Sharded**|**Memory/GPU (70B, 8 GPUs)**|
|---|---|---|
|None (Data Parallel)|Nothing (full replica)|560GB per GPU (impossible)|
|ZeRO-1|Optimizer states only|175GB|
|ZeRO-2|Optimizer states + Gradients|105GB|
|ZeRO-3 (FSDP)|Optimizer + Gradients + Pa-|**70GB (fts in A100-80GB!)**|
||rameters||



## **Additional techniques** :

- **Gradient checkpointing** [218]: Don’t store all activations; recompute during backward pass. Saves _∼_ 60% activation memory, costs _∼_ 33% extra compute. Selective: only checkpoint attention layers (memory-heavy), keep FFN activations (compute-heavy to recompute).



- **Mixed precision** [219]: Forward in BF16 (2 bytes/param), optimizer states in FP32 (4 bytes each for m,v). Master weights in FP32 for accumulation.

- **CPU offloading** (ZeRO-Infinity [220]): Move optimizer states to CPU RAM. 50% memory savings but 2–3 _×_ slower (PCIe 64GB/s bottleneck).

- **Activation offloading** : Move activations to CPU during forward, bring back for backward. Only when memory is truly critical.

- **Flash Attention** [7, 82]: O( _n_ ) memory instead of O( _n_[2] ) for attention. 2–4 _×_ faster + massive memory savings for long sequences.

## **11.6.1 Flash Attention’s Impact on RLHF**

## **Why Flash Attention Matters for RLHF**

RLHF involves generating long sequences (rollouts) and then training on them. Without Flash Attention:

- A 4K-token sequence with 32 heads requires _∼_ 4 GB just for attention matrices

- This severely limits batch size during PPO/GRPO training

- Gradient checkpointing of attention activations is expensive

With Flash Attention:

- Attention memory is _O_ ( _n_ ) – dominated by _Q, K, V, O_ tensors

- Longer rollouts (8K–32K tokens) become feasible with the same GPU memory

- Backward pass recomputes attention tiles from _Q, K, V_ (no stored _n_[2] matrix)

- This is the key enabler for long-context RLHF (e.g., reasoning models)

## **Flash Attention and Gradient Checkpointing**

Flash Attention’s backward pass recomputes the attention tiles on-the-fly from _Q, K, V_ (which are stored). This means Flash Attention _already implements_ a form of activation recomputation for the _O_ ( _n_[2] ) attention matrix. You do not need to additionally checkpoint the attention layer – doing so would recompute _Q, K, V_ unnecessarily.

```
#DeepSpeedZeRO -3configurationfor70BRLHFtraining
ds_config={
"bf16":{"enabled":True},
" zero_optimization ":{
"stage":3,
"overlap_comm":True ,#Overlapcommunicationwith
compute
" contiguous_gradients ":True ,#Bettermemorylayout
" reduce_scatter":True ,#Moreefficientthanallreduce
" reduce_bucket_size ":5e7 ,#50Mparamsperbucket
" prefetch_bucket_size ":5e7 ,#Prefetchnextbucket
" param_persistence_threshold ":1e5 ,#KeepsmallparamsonallGPUs
" offload_optimizer ":{"device":"cpu","pin_memory":True},#CPUoffload
" sub_group_size":1e9 ,#Reducefragmentation
},
" gradient_accumulation_steps ":4,
" gradient_clipping ":1.0,
" train_micro_batch_size_per_gpu ":2,
" wall_clock_breakdown ":True ,
}
```
