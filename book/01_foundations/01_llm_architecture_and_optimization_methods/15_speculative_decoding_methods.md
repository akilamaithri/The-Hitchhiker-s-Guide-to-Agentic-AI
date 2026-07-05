---
title: "Speculative Decoding Methods"
chapter: "LLM Architecture and Optimization Methods"
part: "Part I — Foundations"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "92–95"
file_path: "book/01_foundations/01_llm_architecture_and_optimization_methods/15_speculative_decoding_methods.md"
tags: []
---
## **1.15 Speculative Decoding Methods**

Speculative decoding [143] accelerates autoregressive generation by predicting multiple tokens simultaneously, then verifying them in a single forward pass of the target model. It produces **identical output distribution** to standard decoding (no quality loss) while achieving 2–3 _×_ speedup.

## **1.15.1 Core Principle**

## **Speculative Decoding Framework**

1. A fast **draft mechanism** proposes _k_ candidate tokens: _x_ ˆ1 _, . . . ,_ ˆ _xk_

2. The large **target model** runs a single forward pass on all _k_ tokens (batched)

- ˆ ˆ

- 3. **Verification** : Accept tokens left-to-right while _P_ target( _xi_ ) _≥ ri ·P_ draft( _xi_ ) (where _ri ∼ U_ [0 _,_ 1])

4. On first rejection at position _j_ : resample _xj_ from an adjusted distribution, discard _x_ ˆ _j_ +1 _, . . . ,_ ˆ _xk_

**Key property** : This acceptance/rejection scheme guarantees the final distribution equals _P_ target exactly.

**Speedup** : If acceptance rate is _α_ , expected tokens per step =[1] _[−]_ 1 _[α] −[k] α_[+1][.][At] _[ α]_[ = 0] _[.]_[8,] _[ k]_[= 5:][expected]

3.4 tokens/step vs. 1 for standard decoding.

## **1.15.2 Methods Comparison**

## **1.15.3 Medusa: Multi-Head Speculative Decoding**

## **How Medusa Works**

Medusa adds _k_ additional “prediction heads” to the LLM (sharing the same backbone):

   - Head 0 (original): predicts token at position _t_ + 1 (standard next-token)

   - Head 1: predicts token at position _t_ + 2 (skipping one)

   - Head _i_ : predicts token at position _t_ + _i_ + 1

   - All heads run in parallel during a single forward pass

   - A **tree-structured** verification validates multiple candidate sequences simultaneously

- **Training** : Fine-tune only the Medusa heads (backbone frozen). Cost: _∼_ 1 epoch on representative data.



**Table 1.19:** Speculative decoding methods supported by modern inference engines.

|**Method**|**Draft Source**|**Speedup**|**Key Idea**|
|---|---|---|---|
|**Standard** [143]|Small model (1–7B)|2–3_×_|Separate draft model generates can-|
||||didates. Simple but requires loading|
||||2 models.|
|**Medusa** [144]|Parallel LM heads|2–3_×_|Add _k_ extra prediction heads to the|
||||target model. Each predicts token|
||||at position +1_,_+2_, . . . ,_+_k_.|
|**Eagle** [145]|Feature-level|2.5–3.5_×_|Lightweight decoder generates draft|
||||tokens from target model’s hidden|
||||states.<br>Higher acceptance than|
||||Medusa.|
|**Eagle-2** [145]|Context-aware|3–4_×_|Dynamic draft tree with confdence-|
||||based expansion. State-of-the-art ac-|
||||ceptance rates.|
|**N-gram Lookup**|N-gram cache|1.5–2_×_|Match prompt n-grams against pre-|
||||viously generated text.<br>Zero cost;|
||||great for repetitive outputs.|
|**Lookahead** [146]|Jacobi iteration|2–2.5_×_|Parallel Jacobi decoding with n-|
||||gram verifcation. No draft model;|
||||uses target model itself.|
|**Multi-token** [147]|Modifed arch.|2–3_×_|Train the model to natively predict|
||||multiple tokens per step (Meta’s ap-|
||||proach in Llama).|



**Advantage** : No separate draft model; heads are tiny (one linear layer each). Memory overhead: _<_ 1%.

## **1.15.4 Eagle: Feature-Level Drafting**

## **Why Eagle Outperforms Medusa**

Medusa’s heads predict independently at each position — they cannot condition on their own previous predictions (token at _t_ + 2 doesn’t know what was predicted at _t_ + 1). Eagle fixes this with a lightweight autoregressive decoder that operates on the target model’s hidden states:

1. Extract hidden states from the target model’s last layer

2. Feed into a small (1-layer) decoder that autoregressively generates draft tokens conditioned on previous hidden states

3. This captures inter-token dependencies that Medusa misses

Result: Eagle achieves 85–95% acceptance rate vs. Medusa’s 60–80%.

## **1.15.5 N-gram Speculative Decoding**

## **N-gram Lookup Method**

The simplest speculative decoding — requires no additional model or training:

1. Maintain a cache of n-grams from the prompt and previously generated text

2. At each step, check if the current context’s last _n −_ 1 tokens match any cached n-gram

3. If yes: propose the continuation as draft tokens



4. Verify against target model as usual

**Best for** : Code generation (repetitive patterns), structured outputs (JSON/XML), and prompts with repeated elements. **Cost** : Essentially zero.



## **1.15.6 Integration with vLLM**

```
fromvllmimportLLM ,SamplingParams
#Standardspeculativedecoding(separatedraftmodel)
llm=LLM(
model="meta -llama/Llama -3-70B",
tensor_parallel_size =4,
speculative_config ={
"model":"meta -llama/Llama -3-8B",
" num_speculative_tokens ":5,
},
)
#N-gramspeculation(zero -cost ,nodraftmodelneeded)
llm=LLM(
model="meta -llama/Llama -3-70B",
speculative_config ={
"method":"ngram",
" num_speculative_tokens ":5,
" prompt_lookup_max ":4,#Matchupto4-gramsfromprompt
},
)
#EAGLE -style(feature -leveldraft ,highacceptancerate)
llm=LLM(
model="meta -llama/Meta -Llama -3-8B-Instruct",
tensor_parallel_size =4,
speculative_config ={
"model":"yuhuili/EAGLE -LLaMA3 -Instruct -8B",
" num_speculative_tokens ":2,
"method":"eagle",
" draft_tensor_parallel_size ":1,
},
)
#MLPspeculator(IBM -style ,lightweighthead)
llm=LLM(
model="meta -llama/Meta -Llama -3.1 -70B-Instruct",
tensor_parallel_size =4,
speculative_config ={
"model":"ibm -ai -platform/llama3 -70b-accelerator",
" draft_tensor_parallel_size ":1,
},
)
```

## **When NOT to Use Speculative Decoding**

- **High batch sizes** : At batch _≥_ 64, generation is already compute-efficient. Speculation adds overhead (draft generation + verification) that doesn’t pay off.

- **Very different distributions** : If draft model is too dissimilar to target, acceptance rate drops below 50% and speculation is slower than standard decoding.

- **Short outputs** : For _<_ 20 token outputs, the setup cost of speculation exceeds savings.

- **Rule of thumb** : Speculation helps most for latency-sensitive, single-stream generation (chatbots, interactive code completion).
