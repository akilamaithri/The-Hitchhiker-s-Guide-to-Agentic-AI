---
title: "Flash Attention"
chapter: "LLM Architecture and Optimization Methods"
part: "Part I — Foundations"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "61–64"
file_path: "book/01_foundations/01_llm_architecture_and_optimization_methods/06_flash_attention.md"
tags: []
---

## **1.6.1 The Standard Attention Memory Problem**

Standard scaled dot-product attention is:

_QK[T]_ Attention( _Q, K, V_ ) = softmax _V_ � ~~_√_~~ _dk_ �

## **Standard Attention Memory Complexity**

For sequence length _n_ and head dimension _d_ :

- _Q, K, V ∈_ R _[n][×][d]_ : _O_ ( _nd_ ) memory

- _S_ = _QK[T] ∈_ R _[n][×][n]_ : _O_ ( _n_[2] ) **memory** – the bottleneck

- _P_ = softmax( _S_ ) _∈_ R _[n][×][n]_ : another _O_ ( _n_[2] )

- _O_ = _PV ∈_ R _[n][×][d]_ : _O_ ( _nd_ )

At _n_ = 8192, _d_ = 128, BF16: the attention matrix alone is 8192[2] _×_ 2 _≈_ 134 MB _per head_ . With 32 heads, that is 4.3 GB just for one layer’s attention scores.

## **Why** _O_ ( _n_[2] ) **is Catastrophic**

The attention matrix must be written to HBM (it does not fit in SRAM for long sequences), then read back for the softmax, then read again for the _PV_ product. Each of these HBM round-trips is slow. For _n_ = 32768 (32K context), the attention matrix is 32768[2] _×_ 2 _≈_ 2 GB _per head_ – completely infeasible to store.



## **– 1.6.2 The Flash Attention Key Insight Tiling and Online Softmax**

The core insight is: **we never need the full** _n × n_ **matrix in memory at once** . We can compute the output _O_ block-by-block if we use the _online softmax_ trick.

**Online Softmax.** Recall that softmax requires a global maximum for numerical stability:

> 🖼 [Figure: image omitted from PDF extraction]

The trick: we can _update_ the running maximum and normalization factor as we process new blocks, without ever materializing the full row.

## **Online Softmax Update Rule**

Given a running state ( _m_ old _, ℓ_ old _, O_ old) and a new block of scores _s_ new:

1. _m_ new = max( _m_ old _,_ max( _s_ new))

2. _ℓ_ new = _e[m]_[old] _[−][m]_[new] _· ℓ_ old +[�]  je[s]_[_new] _[,j][−][m]_[_new]

3. _O_ new = _ℓ_ new1 � _e[m]_[_old] _[−][m]_[_new] _· ℓ_ _old _· O_ _old + _e[s]_[_new] _[−][m]_[_new] _· V_ _new�

This is mathematically equivalent to computing softmax over all blocks at once.

## **1.6.3 The Flash Attention Algorithm**

## **Flash Attention Forward Pass – Block Tiling**

**Setup:** SRAM size _M_ . Block sizes _Br_ = _⌈M/_ (4 _d_ ) _⌉_ , _Bc_ = min( _⌈M/_ (4 _d_ ) _⌉, d_ ).

1. Divide _Q_ into _Tr_ = _⌈n/Br⌉_ blocks _Q_ 1 _, . . . , QTr_

2. Divide _K, V_ into _Tc_ = _⌈n/Bc⌉_ blocks _K_ 1 _, . . . , KTc_

3. Initialize output _O ∈_ R _[n][×][d]_ , running max _m ∈_ R _[n]_ , running sum _ℓ ∈_ R _[n]_ (all in HBM)

4. **Outer loop** over _j_ = 1 _, . . . , Tc_ :

   - (a) Load _Kj, Vj_ from HBM to SRAM

   - (b) **Inner loop** over _i_ = 1 _, . . . , Tr_ :

      - i. Load _Qi, Oi, mi, ℓi_ from HBM to SRAM

      - ii. Compute _Sij_ = _QiKj[T][/] √d_ (stays in SRAM)

      - iii. Apply online softmax update to get new _mi, ℓi, Oi_

      - iv. Write _Oi, mi, ℓi_ back to HBM

5. Return _O_

**Key:** _Sij_ (the attention tile) is computed and discarded in SRAM. It is _never written to HBM_ .

## **Flash Attention Complexity**

> 🖼 [Figure: image omitted from PDF extraction]

**----- Start of picture text -----**<br>
Standard Attention Flash Attention<br>Memory (HBM) O ( n [2] ) O ( n )<br>HBM reads/writes O ( n [2] d ) O ( n [2] d/M )<br>FLOPs O ( n [2] d ) O ( n [2] d ) (same)<br>Speedup 1 × 2–4 ×<br>**----- End of picture text -----**<br>




In the forward pass, the total FLOPs remain _O_ ( _n_[2] _d_ ) – identical to standard attention. Flash Attention gains speed entirely by slashing slow HBM traffic, not by reducing arithmetic. (The backward pass actually performs _more_ FLOPs due to recomputation, but the wall-clock time is still lower because the saved memory bandwidth dominates.)

## **– 1.6.4 Flash Attention 2 Better Parallelism**

Flash Attention 2 [82] made three key improvements:

1. **Reduced non-matmul FLOPs:** The original FA had unnecessary rescaling operations in the inner loop. FA2 restructures the loop to minimize these. On A100, Tensor Core matrix multiplications outpace scalar operations by roughly 16 _×_ , so even a small fraction of non-matmul work in the inner loop becomes the latency bottleneck.

2. **Better parallelism across sequence dimension:** FA1 parallelized over batch and heads only. FA2 also parallelizes over the query sequence dimension, enabling better GPU utilization for long sequences with small batch sizes.

3. **Causal masking optimization:** For autoregressive (causal) attention, roughly half the blocks are fully masked. FA2 skips these blocks entirely, giving _∼_ 2 _×_ speedup for causal attention vs. bidirectional.

## **– 1.6.5 Flash Attention 3 Hopper Architecture**

Flash Attention 3 [83] is designed specifically for H100 and exploits three Hopper-specific features:

- **TMA (Tensor Memory Accelerator):** H100 has a dedicated hardware unit for asynchronous bulk data movement between HBM and SRAM. FA3 uses TMA to overlap data loading with computation, hiding memory latency.

- **Warp-specialization:** FA3 assigns different warps to different roles (producer warps load data via TMA; consumer warps compute MMA). This is a software pipelining technique that keeps both the memory system and Tensor Cores busy simultaneously.

- **FP8 support:** H100 supports FP8 (E4M3/E5M2) Tensor Core operations at 2 _×_ the throughput of BF16. FA3 supports FP8 attention with per-block quantization to maintain accuracy.

FA3 achieves up to **75% of H100 theoretical peak** for FP16 attention, compared to _∼_ 35% for FA2.

## **– 1.6.6 Flash Attention 4 Blackwell Architecture**

Flash Attention 4 [84] targets NVIDIA’s Blackwell GPUs (B200/GB200), which double Tensor Core throughput to 2.25 PFLOP/s (BF16) while non-matmul units (exponential, shared memory bandwidth) scale at a slower rate. This _asymmetric hardware scaling_ means that the bottleneck shifts: on Blackwell, attention is limited not by matmul but by the softmax exponentials and shared memory traffic surrounding them.

FA4 addresses this with four key techniques:

- **Fully asynchronous MMA pipelines:** Blackwell’s MMA instructions are fully asynchronous (unlike Hopper’s wgmma which still blocked on completion). FA4 redesigns the pipeline to overlap MMA, TMA loads, and softmax rescaling across larger tile sizes, keeping all hardware units saturated.

- **Software-emulated exponential:** Instead of calling the hardware `ex2` unit (which is the throughput bottleneck), FA4 emulates _e[x]_ using polynomial approximations executed on the much faster Tensor Cores themselves. This trades extra matmul instructions for exponential-unit stalls.



- **Conditional softmax rescaling:** Standard FlashAttention rescales the running max every tile. FA4 skips the rescaling when the new tile’s max does not exceed the running max (common in practice), saving both register shuffles and synchronization barriers.

- **Tensor Memory + 2-CTA MMA mode (backward pass):** The backward pass uses Blackwell’s _Tensor Memory_ (a per-SM scratchpad larger than shared memory) and a 2-CTA cooperative mode that fuses _dQ_ accumulation across two thread-block clusters, halving shared memory round-trips.

## **FA4 Implementation: CuTe-DSL**

FA4 is the first FlashAttention version written in **CuTe-DSL** , a Python-embedded domain-specific language for GPU kernels (part of CUTLASS 4.x). CuTe-DSL compiles 20–30 _×_ faster than C++ CUTLASS templates while retaining full control over register allocation and pipeline scheduling. This dramatically lowers the iteration time for kernel development.

**Results.** On B200 with BF16 head-dim 128 (causal, seq-len 8K):

- **1613 TFLOP/s** – 71% of Blackwell peak utilization

- **1.3** _×_ faster than cuDNN 9.13 (NVIDIA’s proprietary fused kernel)

- **2.7** _×_ faster than Triton on the same hardware

## **Hardware–Software Co-evolution**

The FlashAttention series illustrates a key principle: each GPU generation shifts the bottleneck, demanding new algorithmic ideas rather than just re-compilation. A80 _→_ memory bandwidth limited (FA1/FA2: tiling + recomputation). H100 _→_ data movement limited (FA3: TMA + warpspecialization). B200 _→_ non-matmul compute limited (FA4: software-emulated exp + conditional rescaling). Understanding _where the hardware bottleneck lies_ is the prerequisite for writing efficient kernels.
