---
title: "The Generation Bottleneck: Quantitative Analysis"
chapter: "System Architecture & Infrastructure at Scale"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "200–202"
file_path: "book/02_rl_methods_for_llms/08_system_architecture_and_infrastructure/03_the_generation_bottleneck.md"
tags: []
---
## **11.3 The Generation Bottleneck: Quantitative Analysis**

## **Roofline Analysis: Why Generation is Memory-Bound**

**A100 specs** : 312 TFLOPS (BF16 tensor cores), 2 TB/s HBM bandwidth. **Roofline crossover** : 312T _/_ 2T = 156 FLOP/byte. Operations below 156 FLOP/byte are _memory-bound_ .

**Autoregressive generation** : For each token, read all weights (140GB for 70B) and do 2 _×_ 70B = 140G FLOPs per token (at batch=1). **Arithmetic intensity** : 140G FLOP _/_ 140GB = 1 FLOP/byte. That’s 156 _×_ below the roofline! **Utilization** : 1 _/_ 156 = 0 _._ 6% of peak FLOPS utilized. The GPU is 99.4% idle, waiting for memory reads. **Token rate** : 2TB/s _/_ 140GB = 14 _._ 3 tokens/second (single stream, batch=1). **For 512 tokens** : 512 _/_ 14 _._ 3 = 35 _._ 8 seconds per response (batch=1, TP=1). **Batching helps** : Batch=64 with TP=4 _→_ reads weights once, generates 64 tokens in parallel. Arithmetic intensity: 64 _×_ 1 = 64 FLOP/byte. Better, but still below roofline!

**Table 11.4:** Generation throughput for 70B model (512 tokens, various configurations)

|**Confg**|||**Batch**|**Time/batch**|**Tok/s/GPU**|**Notes**|
|---|---|---|---|---|---|---|
|TP=1,|batch=1||1|36s|14|Baseline, worst case|
|TP=4,|batch=1||1|9s|57|Linear TP scaling for gen|
|TP=4,|batch=32||32|15s|1092|Near-optimal batching|
|TP=4,|batch=128,|vLLM|128|45s|1456|Continuous batching|
|TP=4,|batch=128,|INT8|128|25s|2621|2_×_ bandwidth savings|





**Optimization stack** (cumulative speedup):

1. **vLLM + PagedAttention** [157] (2–4 _×_ ): Eliminates KV cache fragmentation, enables larger batches

2. **Continuous batching** [215] (1.5–2 _×_ ): Don’t wait for longest sequence; start new ones as others finish

3. **Speculative decoding** [143] (2–3 _×_ ): Small draft model proposes 5 tokens, large model verifies in one forward pass. Accept 3–4 on average.

4. **INT8/FP8 weights for gen** (2 _×_ ): Halve bandwidth needs. Quality loss is minimal since we’re sampling (not computing exact logits for training)

5. **CUDA graphs** (1.1–1.3 _×_ ): Eliminate kernel launch overhead for fixed-shape operations

6. **Prefix caching** (1.5 _×_ for shared-prefix prompts): Don’t recompute system prompt KV cache

```
#ProductionvLLMgenerationsetup
fromvllmimportLLM ,SamplingParams
engine=LLM(
model="./ policy_checkpoint ",
tensor_parallel_size =4,#TP=4perinstance
gpu_memory_utilization =0.92 ,#LeaveheadroomforKVcache
max_num_batched_tokens =16384 ,#Maxtokensinflight
max_num_seqs =256,#Maxconcurrentsequences
dtype="bfloat16",
enable_prefix_caching =True ,#CachesystempromptKV
speculative_model ="./ draft_1B",#Speculativedecoding
num_speculative_tokens =5,
block_size =16,#PagedAttentionblocksize
swap_space =4,#GBswapspaceforpreemption
)
#GenerateresponsesforRLHFbatch
sampling_params=SamplingParams(
temperature =0.7,top_p =0.9,max_tokens =512 ,
logprobs =1,#Needlog -probsforPPOratiocalculation
)
outputs=engine.generate(prompts ,sampling_params )
#Extract:responses ,log_probsforeachtoken(neededforPPO/GRPO)
```
