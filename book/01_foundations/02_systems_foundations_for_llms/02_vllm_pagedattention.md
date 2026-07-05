---
title: "vLLM and PagedAttention"
chapter: "Systems Foundations for LLMs"
part: "Part I — Foundations"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "104–110"
file_path: "book/01_foundations/02_systems_foundations_for_llms/02_vllm_pagedattention.md"
tags: []
---

## **2.2.1 The KV Cache Fragmentation Problem**

## **KV Cache Memory Formula**

For a model with _L_ layers, _H_ heads, head dimension _d_ , and a sequence of _n_ tokens:

KV cache size = 2 _× L × H × d × n ×_ bytes_per_element

For Llama-3 70B (BF16): _L_ = 80, _H_ = 8 (GQA), _d_ = 128:

= 2 _×_ 80 _×_ 8 _×_ 128 _× n ×_ 2 = 327 _,_ 680 _× n_ bytes

At _n_ = 4096 tokens: _≈_ 1 _._ 3 GB per sequence.

## **Internal and External Fragmentation**

Traditional inference systems pre-allocate a contiguous memory block for each sequence’s KV cache, sized to the _maximum possible sequence length_ . This causes two types of waste: **Internal fragmentation:** A sequence that generates only 500 tokens still holds a block reserved for 4096 tokens. The unused 3596 token slots are wasted.

**External fragmentation:** After many sequences complete, the free memory consists of many small non-contiguous gaps. A new long sequence cannot be allocated even if total free memory is sufficient, because no single contiguous block is large enough.

In practice, GPU memory utilization with naive allocation is often only 20–40%.

**– 2.2.2 PagedAttention Virtual Memory for KV Caches**

PagedAttention (Kwon et al., 2023) borrows the _paging_ abstraction from operating systems. Instead of one contiguous block per sequence, the KV cache is carved into fixed-size **pages** (blocks), and an indirection table—analogous to a CPU page table—translates each sequence’s logical token positions into scattered physical GPU memory addresses.

## **PagedAttention Core Concepts**

- **Block size:** Typically 16 tokens per block (tunable). Each block stores 16 _×_ 2 _× L × H × d_ elements.

- **Block table:** A per-sequence mapping from logical block index to physical block index in the GPU memory pool.

- **Physical block pool:** A pre-allocated pool of fixed-size blocks. Allocation is _O_ (1) – just pop from a free list.

- **Attention kernel:** Modified to gather KV blocks from non-contiguous physical locations using the block table during attention computation.

## **Block Table Example**

Suppose block size = 4 tokens, and we have two sequences:

- Sequence A (7 tokens): logical blocks [0,1] _→_ physical blocks [3, 7]

- Sequence B (5 tokens): logical blocks [0,1] _→_ physical blocks [1, 5]

Physical block 3 holds tokens 0–3 of sequence A. Physical block 7 holds tokens 4–6 of sequence A



(partially filled). The attention kernel for sequence A reads from physical blocks 3 and 7 in order, using the block table as an indirection layer.

## **2.2.3 Benefits of PagedAttention**

**Near-zero waste.** Internal fragmentation is bounded by at most one partially-filled block per sequence (the last block). With block size 16, worst-case waste is 15 tokens per sequence – negligible. External fragmentation is eliminated because blocks are fixed-size and interchangeable.

**Dynamic allocation.** Blocks are allocated on demand as the sequence grows. No need to know the final sequence length in advance. This is critical for generation, where output length is unknown.

**Prefix sharing (copy-on-write).** Multiple sequences sharing a common prefix (e.g., a system prompt) can share the _same physical blocks_ for that prefix. The block table simply points multiple sequences to the same physical blocks. When a sequence needs to write to a shared block (diverging from the prefix), a copy-on-write is triggered.

## **Prefix Sharing Savings**

In a chatbot with a 1000-token system prompt serving 128 concurrent users:

- Without prefix sharing: 128 _×_ 1000 _×_ 327 _,_ 680 _/_ 10[9] _≈_ 42 GB just for system prompt KV cache

- With prefix sharing: 1 _×_ 1000 _×_ 327 _,_ 680 _/_ 10[9] _≈_ 0 _._ 33 GB

- Savings: _∼_ 128 _×_ for the shared prefix portion

**Preemption via swap.** When GPU memory is exhausted, vLLM can _preempt_ a sequence by swapping its KV blocks to CPU DRAM (or simply discarding them and recomputing later). This is only feasible because blocks are self-contained and non-contiguous – swapping a contiguous allocation would require copying the entire buffer.

## **2.2.4 Continuous Batching**

Traditional batching (“static batching“) waits until _all_ sequences in a batch finish before starting new ones. If one sequence generates 500 tokens and another generates 10, the GPU is idle for 490 steps on the short sequence. This is extremely wasteful.

## **Continuous Batching**

Continuous batching (also called iteration-level scheduling) processes one _decode step_ at a time. After each step:

1. Check which sequences have finished (generated EOS token)

2. Remove finished sequences from the batch, freeing their KV blocks

3. Add new waiting sequences to fill the freed slots

4. Run the next decode step with the updated batch

The batch composition changes every step — sequences join and leave dynamically. This keeps GPU utilization near 100% and dramatically improves throughput (1.5–3 _×_ over static batching). PagedAttention is essential here: adding/removing sequences mid-batch requires dynamic KV block allocation/deallocation, which is only efficient with paged memory.



## **2.2.5 Speculative Decoding in vLLM**

Speculative decoding uses a small _draft model_ (e.g., 1B parameters) to propose _k_ candidate tokens quickly, which the large _target model_ verifies in a single forward pass. All tokens up to the first rejection are accepted (expected acceptance: 3–5 tokens per verification step). This yields 2–3 _×_ speedup for latency-sensitive single-sequence generation without any quality loss. vLLM integrates speculative decoding with PagedAttention:

- Draft tokens are allocated speculative KV blocks

- On rejection, speculative blocks are freed (cheap with paged allocation)

- On acceptance, speculative blocks are promoted to the main sequence

- The block table update is _O_ ( _k_ ) – just updating a few table entries

## **– 2.2.6 Concrete Memory Savings 70B Model at Scale**

## **Memory Budget – 70B BF16 Inference**

**Setup:** Llama-3 70B, BF16, single A100 80GB node (8 GPUs, tensor parallel). **Model weights:** 70 _×_ 10[9] _×_ 2 bytes = 140 GB _÷_ 8 GPUs = 17 _._ 5 GB/GPU. **Remaining for KV cache:** 80 _−_ 17 _._ 5 _−_ 3 (overhead) = 59 _._ 5 GB/GPU. **KV cache per token per GPU** (with TP=8, each GPU holds 1 _/_ 8 of heads): 2 _×_ 80 _×_ 1 _×_ 128 _×_ 2 = 40 _,_ 960 bytes _≈_ 40 KB/token.

**Max tokens in KV cache:** 59 _._ 5 _×_ 10[9] _/_ 40 _,_ 960 _≈_ 1 _._ 45 million tokens.

**With 128 concurrent sequences of 4096 tokens each:** 128 _×_ 4096 = 524 _,_ 288 tokens – well within budget.

**Without PagedAttention** (pre-allocating max length 4096 for each): Same math, but fragmentation wastes _∼_ 50% on average _→_ only 64 sequences fit.

## **Block Size Tradeoff**

Larger block sizes reduce the overhead of the block table and improve memory access locality (fewer scattered reads). Smaller block sizes reduce internal fragmentation and enable finer-grained prefix sharing. vLLM defaults to 16 tokens/block, which is a good balance. For very long sequences (100K+ tokens), larger blocks (32–64) may be preferable.

## **2.2.7 vLLM: End-to-End System**

vLLM wraps PagedAttention inside a full serving stack: continuous batching, prefix caching, speculative decoding, and tensor-parallel model sharding all work together to maximize throughput per GPU dollar.

## **2.2.8 Architecture Overview**

## **2.2.9 Core Components**

- **API Server** : Accepts OpenAI-compatible requests (completions, chat). Tokenizes inputs and creates “sequence groups” (for beam search or multiple samples).

- **Scheduler** : The brain of vLLM. Maintains three queues:

   - `waiting` : New requests not yet started (prefill pending)

   - `running` : Actively generating tokens (decode phase)

   - `swapped` : Preempted requests whose KV cache was offloaded to CPU

Each iteration, the scheduler decides which requests to run based on available GPU memory blocks.



> 🖼 [Figure: image omitted from PDF extraction]

**Figure 2.4:** vLLM architecture: Requests flow top-down. The Scheduler manages admission and preemption, the Block Manager handles virtual-to-physical KV cache mapping (like OS page tables), and the Model Executor runs batched inference reading from the pre-allocated block pool in GPU HBM.

- **Block Manager** : Implements the virtual memory abstraction for KV caches. Maps logical blocks (per-sequence) to physical blocks (in GPU memory pool). Handles:

   - Allocation (new tokens generated _→_ new blocks needed)

   - Copy-on-write (for beam search: multiple beams share prefix blocks, copy only on divergence)

   - Swap (GPU _↔_ CPU migration when preempting/resuming)

   - Prefix caching (reuse cached blocks when prompts share common prefixes)

- **Model Executor** : Runs the actual LLM forward pass. Manages tensor parallelism across GPUs, dispatches attention kernels that read from paged KV cache blocks.

- **KV Cache Pool** : Pre-allocated GPU memory divided into fixed-size blocks (default: 16 tokens _×_ num_heads _×_ head_dim _×_ 2 bytes per block). No dynamic allocation at runtime _→_ zero fragmentation.

## **2.2.10 Request Lifecycle (End-to-End Flow)**

1. **Arrival** : Client sends prompt. API server tokenizes it, creates a `SequenceGroup` , places it in the `waiting` queue.

2. **Scheduling** : At each step, the scheduler runs:

   - (a) Check if any `swapped` sequences can be resumed (enough free blocks).

   - (b) Check if any `waiting` sequences can start prefill (enough blocks for the full prompt).

   - (c) Budget remaining blocks across `running` sequences (need 1 new block per sequence per step if current block is full).

   - (d) If over budget: **preempt** lowest-priority running sequences (swap KV to CPU or recompute later).

3. **Prefill** (first iteration for a request): The entire prompt is processed in one forward pass. KV cache is computed for all prompt tokens and stored in allocated blocks. This is compute-bound (large batch of tokens).



4. **Decode** (subsequent iterations): One new token generated per sequence per step. All running sequences are batched together (continuous batching). This is memory-bound (reads full KV cache, generates 1 token).

5. **Block Allocation** : After each decode step, if the last block for a sequence is full, the Block Manager allocates a new physical block and maps it to the next logical block.

6. **Completion** : When a sequence hits EOS or max length, it’s removed from `running` . Its physical blocks are freed immediately _→_ available for other sequences. Response is streamed back to client.

## **2.2.11 Prefix Caching (Automatic Prompt Caching)**

When multiple requests share a common prefix (system prompt, few-shot examples):

1. Hash the token content of each logical block.

2. On new request arrival, check if any prefix blocks are already in the cache.

3. If hit: skip prefill for those tokens, directly reuse physical KV blocks. Time-to-first-token drops dramatically.

4. Eviction: LRU policy. Cached blocks are freed only when memory pressure requires it.

**Impact** : For chat applications with long system prompts (2K+ tokens shared across all users), prefix caching reduces TTFT by 60–80%.

## **2.2.12 Guided (Constrained) Decoding in vLLM**

vLLM natively supports constrained decoding (Section 1.12.11) through pluggable backends, enabling _guaranteed_ structured output at serving time with minimal performance overhead.

**Supported constraint types.** The OpenAI-compatible API accepts constraints via the `guided_*` parameters or the `response_format` field:

```
fromopenaiimportOpenAI
client=OpenAI(base_url="http :// localhost :8000/ v1")
#---JSONSchemaconstraint---
response=client.chat.completions.create(
model="meta -llama/Llama -3-70B-Instruct",
messages =[{"role":"user",
"content":"Extract:name ,age ,cityfrom:"
"’Johnis30andlivesinNYC’"}],
extra_body ={
"guided_json":{
"type":"object",
"properties":{
"name":{"type":"string"},
"age":{"type":"integer"},
"city":{"type":"string"}
},
"required":["name","age","city"]
}
}
)
#OutputisguaranteedvalidJSONmatchingtheschema
#---Regexconstraint---
response=client.completions.create(
model="meta -llama/Llama -3-70B-Instruct",
prompt="GenerateanIPv4address:",
```



```
extra_body ={
"guided_regex":r"\d{1 ,3}\.\d{1 ,3}\.\d{1 ,3}\.\d{1 ,3}"
}
)
#---Choiceconstraint---
response=client.completions.create(
model="meta -llama/Llama -3-70B-Instruct",
prompt="Sentiment:",
extra_body ={"guided_choice":["positive","negative","neutral"]}
)
```

**Backend architecture.** vLLM delegates mask computation to a backend engine:

- **XGrammar** (default since v0.7): Pushdown-automaton engine supporting JSON schemas, regexes, and arbitrary EBNF grammars. Fastest for complex schemas due to efficient C++ core.

- **Outlines** [115]: FSM-based; supports JSON and regex. Used as fallback when XGrammar is unavailable.

The mask is applied _after_ the model’s forward pass produces logits and _before_ sampling—adding _<_ 1 ms per step in practice, since the FSM/PDA state transition and precomputed index lookup are _O_ (1).

**Performance impact.** Because the constraint only masks logits (no recomputation of attention or FFN), throughput loss is negligible ( _<_ 2% in benchmarks). The main cost is _compilation_ of the schema into an FSM/PDA index, which takes 0.5–5 s depending on schema complexity. vLLM caches compiled schemas across requests, so this cost is paid once per unique schema.

## **Structured Output** = **Correct Output**

Constrained decoding guarantees the output is _syntactically_ valid (parses as JSON, matches the schema types). It does _not_ guarantee _semantic_ correctness—the model may still hallucinate values that parse correctly but are factually wrong. Always validate business logic downstream.

**Table 2.4:** vLLM performance vs. alternatives (70B model, A100 _×_ 4, TP=4).

|**Metric**|**vLLM**|**HF Generate**|**Why**|
|---|---|---|---|
|Throughput (tok/s)|2,500–4,000|300–600|Continuous batching + PagedAtten-|
||||tion|
|Memory utilization|90–95%|50–60%|Zero fragmentation, dynamic block|
||||alloc|
|Max concurrent seqs|200–500|16–32|Paged KV eliminates per-seq reser-|
||||vation|
|Time-to-frst-token|100–300ms|500–2000ms|Prefx caching for repeated system|
||||prompts|
