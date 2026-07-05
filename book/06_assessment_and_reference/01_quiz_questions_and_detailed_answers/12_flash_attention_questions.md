---
title: "Flash Attention Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "546–547"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/12_flash_attention_questions.md"
tags: []
---
## **27.12 Flash Attention Questions**

## **Q: Flash Attention computes the same result as standard attention but is 2–4** _×_ **faster. How is this possible if it does the same number of FLOPs?**

**Answer** : Flash Attention is faster because it reduces _HBM memory traffic_ , not FLOPs. Standard attention materializes the _n × n_ attention matrix in HBM (slow), reads it back for softmax, reads again for _PV_ multiply — 4 HBM round-trips over _O_ ( _n_[2] ) data.

Flash Attention tiles the computation so the _n × n_ matrix is computed and consumed entirely in SRAM (fast, 19 TB/s) without ever writing it to HBM (2 TB/s). The “online softmax” trick enables this by maintaining running statistics.

Result: HBM traffic drops from _O_ ( _n_[2] _d_ ) to _O_ ( _n_[2] _d/M_ ) where _M_ is SRAM size. Same FLOPs, 10–50 _×_ less memory traffic _→_ 2–4 _×_ wall-clock speedup.

_**Review:** Chapters 1 and 2 (LLM Architecture; Systems Foundations)._

## **Q: Why doesn’t Flash Attention help the FFN layers?**

**Answer** : FFN layers are _compute-bound_ , not memory-bound. Their arithmetic intensity ( _I ≈_ 300 FLOP/byte for large batch GEMMs) is already above the roofline ridge point (156 FLOP/byte on A100).

Flash Attention helps attention because attention is deeply memory-bound ( _I ≈_ 1–60 FLOP/byte). By keeping data in SRAM, it removes the memory bottleneck.

For FFN: the bottleneck is already the Tensor Cores (not memory bandwidth), so reducing memory traffic doesn’t help. Instead, FFN benefits from quantization (reduces weight size _→_ higher arithmetic intensity) and larger batch sizes.

_**Review:** Chapters 1 and 2 (LLM Architecture; Systems Foundations)._

## **Q: Explain the online softmax trick and why it’s essential for Flash Attention.**

**Answer** : Standard softmax needs the global maximum _m_ = max _j xj_ before computing any output — this requires seeing all _n_ attention scores first, forcing materialization of the full _n × n_ matrix. The online softmax trick processes blocks sequentially, maintaining a running ( _m, ℓ, O_ ) state:

1. Process new block _→_ update running max: _m_ new = max( _m_ old _,_ max( _s_ new))

2. Rescale old sum: _ℓ_ new = _e[m]_[old] _[−][m]_[new] _· ℓ_ old + new terms



3. Rescale output: _O_ new = rescaled( _O_ old) + new contribution

This is mathematically exact — no approximation. It enables block-by-block processing where each block fits in SRAM, never needing the full _n × n_ matrix in memory. _**Review:** Chapters 1 and 2 (LLM Architecture; Systems Foundations)._
