---
title: "Transformer Architecture Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "545–546"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/11_transformer_architecture_questions.md"
tags: []
---
## **27.11 Transformer Architecture Questions**

## **Q: Why does RoPE dominate over learned absolute positional embeddings in modern LLMs?**

**Answer** : RoPE encodes _relative_ position directly into the Q/K dot product via rotation matrices. Key advantages:

1. Attention scores depend only on relative distance _i−j_ , not absolute position — this generalizes better to unseen sequence lengths.

2. Can be extended beyond training length via frequency scaling (NTK-aware, YaRN) without retraining.

3. No additional parameters (rotations are deterministic from position index).

4. Learned absolute embeddings are fixed to training length and don’t extrapolate — a model trained at 4K context fails at 8K.

_**Review:** Chapter 1 (LLM Architecture and Optimization Methods)._

## **Q: Explain SwiGLU and why it replaced ReLU in modern transformers.**

**Answer** : SwiGLU: FFN( _x_ ) = _W_ 2(Swish( _W_ 1 _x_ ) _⊙ W_ 3 _x_ ), where Swish( _x_ ) = _x · σ_ ( _x_ ). **Why it’s better** :

- The _gating_ mechanism ( _⊙W_ 3 _x_ ) allows the network to selectively suppress or amplify dimensions — more expressive than pointwise ReLU.

- Swish is smooth (no dead neurons like ReLU’s zero-gradient region).

- Empirically: 1–2% improvement on language modeling benchmarks at same FLOP count.

- Tradeoff: requires 3 weight matrices instead of 2 (solved by reducing hidden dim from 4 _d_ to 8 _d/_ 3).

_**Review:** Chapter 1 (LLM Architecture and Optimization Methods)._

## **Q: What is Grouped Query Attention (GQA) and why does Llama-3 use it?**

**Answer** : Standard MHA: _H_ query heads, _H_ key heads, _H_ value heads. GQA: _H_ query heads but only _G < H_ key/value heads (shared across query groups).

Llama-3 70B: 64 query heads, 8 KV heads (each KV head shared by 8 query heads). **Benefits** :

- KV cache size reduced by _H/G_ = 8 _×_ — critical for inference (KV cache is the dominant memory cost at long sequences).

- Minimal quality loss ( _<_ 0.5% on benchmarks) because KV patterns are highly correlated across heads.

- Inference throughput increases proportionally to KV cache reduction (more sequences fit in memory = higher batch size).

_**Review:** Chapter 1 (LLM Architecture and Optimization Methods)._



## **Q: Why did decoder-only architectures win over encoder-decoder for LLMs?**

**Answer** :

1. **Unified objective** : Pretraining = fine-tuning = inference all use next-token prediction. No architectural mismatch.

2. **Parameter efficiency** : All parameters contribute to generation. In encoder-decoder, encoder params are “wasted” during pure generation tasks.

3. **Simpler scaling** : One model, one loss function, one set of hyperparameters to tune.

4. **KV cache efficiency** : Decoder-only has one KV cache; encoder-decoder has two (encoder + decoder cross-attention).

5. **Emergent few-shot** : Decoder-only naturally supports in-context learning (prepend examples to the prompt).

Encoder-decoder still wins for seq2seq tasks with fixed input length (translation), but these are a shrinking fraction of LLM use cases.

_**Review:** Chapter 1 (LLM Architecture and Optimization Methods)._
