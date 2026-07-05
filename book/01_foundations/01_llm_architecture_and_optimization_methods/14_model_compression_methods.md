---
title: "Model Compression Methods"
chapter: "LLM Architecture and Optimization Methods"
part: "Part I — Foundations"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "88–92"
file_path: "book/01_foundations/01_llm_architecture_and_optimization_methods/14_model_compression_methods.md"
tags: []
---
## **1.14 Model Compression Methods**

Model compression reduces model size and inference cost while preserving quality. Three main approaches: quantization (reduce precision), pruning (remove parameters), and distillation (train a smaller model to mimic a larger one).

## **1.14.1 Quantization**

Quantization reduces model size and inference cost by representing weights (and optionally activations) in lower-precision formats. The core trade-off is compression ratio versus quality degradation.

## **Quantization Overview**

Quantization reduces the numerical precision of model weights (and optionally activations) from FP32/BF16 to lower-bit formats:

> 🖼 [Figure: image omitted from PDF extraction]

where _s_ is the scale factor and _z_ is the zero-point.

## **When to Quantize**

- **Inference serving** : Always quantize. W4A16 (4-bit weights, BF16 activations) is the sweet spot — 2 _×_ memory savings, _<_ 1% quality loss for 70B+ models.

- **Training** : FP8 on H100 gives 2 _×_ throughput with minimal quality loss. BF16 is still the default for smaller models.

- **Edge deployment** : GGUF Q4_K_M for local inference on consumer hardware.



**Table 1.17:** Quantization methods for LLMs.

|**Method**|**Bits**|**Type**|**Key Idea**|
|---|---|---|---|
|**GPTQ** [134]|4-bit|PTQ, weight-only|Layer-wise quantization minimiz-|
||||ing _∥WX −_ˆ_WX∥_2 via optimal|
||||brain surgeon.|
|**AWQ** [135]|4-bit|PTQ, weight-only|Protects salient weights (those|
||||with large activations).<br>1% of|
||||weights carry 99% importance.|
|**GGUF** [136]|2–8 bit|PTQ, weight-only|CPU-optimized<br>format|
||||(llama.cpp). Per-block quantiza-|
||||tion with multiple types.|
|**FP8** (E4M3)|8-bit|Training + inference|Native<br>H100<br>support.<br>2_×_|
||||throughput vs BF16.|
|**SmoothQuant** [137]|W8A8|PTQ, weight+act.|Smooths activation outliers into|
||||weights before quantization. En-|
||||ables INT8 GEMM.|
|**QAT** [138]|4-bit|QAT|Trains with simulated quantiza-|
||||tion. Highest quality but expen-|
||||sive.|
|**AQLM** [139]|2-bit|PTQ, additive codes|Extreme compression via learned|
||||additive quantization codebooks.|



- **RLHF** : Quantize the frozen models (reference, reward model) to INT8/FP8. Keep the policy in BF16 for training precision.

## **1.14.2 Pruning**

**Why Prune?** Modern LLMs contain billions of parameters, yet empirical studies consistently show that a large fraction of these weights contribute minimally to model outputs. Pruning exploits this over-parameterization: by removing redundant weights, we reduce **memory footprint** (enabling deployment on smaller GPUs or edge devices), **inference latency** (fewer multiply-accumulate operations per forward pass), and **serving cost** (higher throughput per dollar). Unlike quantization, which reduces the precision of all weights uniformly, pruning selectively eliminates weights—enabling multiplicative savings when combined with quantization (e.g., a 50% sparse, 4-bit model uses 4 _×_ less memory than the dense BF16 baseline). The challenge is achieving high sparsity without degrading generation quality, which has driven the development of principled one-shot methods that require no retraining.

## **Pruning Methods**

- **Unstructured pruning** : Zero out individual weights below a threshold. High sparsity (50–90%) possible. Requires sparse GEMM kernels (2:4 on A100/H100).

- **Structured pruning** : Remove entire attention heads, layers, or FFN neurons. Directly reduces FLOPS without specialized kernels.

- **SparseGPT** [140]: One-shot pruning using approximate inverse Hessian. 50% unstructured sparsity with minimal quality loss on 175B models.

- **Wanda** [141]: Prune by _|w| × ∥x∥_ (weight magnitude times input activation norm). No calibration data needed. Competitive with SparseGPT.

## **NVIDIA 2:4 Structured Sparsity**

A100/H100 Tensor Cores natively support 2:4 sparsity: out of every 4 elements, at most 2 are non-zero. This gives exactly 2 _×_ speedup on supported operations with hardware acceleration. The constraint: you must achieve _exactly_ 50% sparsity in this specific pattern, which limits flexibility compared to arbitrary sparsity.



## **1.14.3 Knowledge Distillation**

Knowledge distillation [142] transfers the learned behaviour of a large _teacher_ model into a smaller, cheaper _student_ model. The core idea is that the teacher’s output distribution over tokens carries far richer signal than ground-truth hard labels alone — revealing inter-class similarities, calibration, and uncertainty that the student can exploit.

**Temperature-Scaled Softmax.** To expose the “dark knowledge” in the teacher’s logits we soften the distribution with a temperature _T >_ 1:

> 🖼 [Figure: image omitted from PDF extraction]

At high temperature the probability mass spreads across more tokens, making near-miss alternatives visible. During training the same temperature is applied to the student; at inference the student uses _T_ = 1.

## **General Distillation Loss.**

> 🖼 [Figure: image omitted from PDF extraction]

The _T_[2] factor compensates for the reduced gradient magnitude of softened distributions. Typical values: _T ∈_ [2 _,_ 20], _α ∈_ [0 _._ 5 _,_ 0 _._ 9] (more weight on KL when teacher quality is high).

**Table 1.18:** Knowledge distillation paradigms for LLMs.

|**Paradigm**|**Mechanism**|**Pros**|||**Cons**|||
|---|---|---|---|---|---|---|---|
|**Ofine / White-box**|Teacher<br>logits<br>pre-|Full distribution sig-|||Stale|data;|storage|
||computed;<br>student|nal; one-time||teacher|heavy|||
||trains on full distribu-|cost||||||
||tions|||||||
|**Online / Co-training**|Teacher generates on-|Adapts|to|student|2_×_compute;||complex in-|
||the-fy; student sees|weaknesses|||fra|||
||fresh logits|||||||
|**Black-box (API)**|Only teacher_text_ out-|Works|with|propri-|Loses|dark|knowledge;|
||puts available (no log-|etary models|||SFT-like|||
||its)|||||||
|**Self-distillation**|Model distills into a|No separate||teacher|Teacher = student fam-|||
||smaller version of it-|needed|||ily; ceiling|||
||self|||||||



**Offline (White-Box) Distillation.** The teacher’s full logit vector (or top- _k_ logits for storage efficiency) is recorded for each training token. The student minimises the KL divergence against these stored distributions. This is the most data-efficient paradigm when teacher access is unrestricted. **Motivation:** Decouple teacher inference from student training — run the teacher once on high-end hardware, then train many students cheaply.

**Pros:** Deterministic, reproducible; teacher cost is amortised; full distributional signal.

**Cons:** Requires storing _|V |_ -dimensional vectors per token (mitigated by top- _k_ pruning); teacher cannot adapt to student failures.

**Online (Co-Training) Distillation.** Teacher and student are run jointly: the teacher generates logits for the student’s current training batch.

**Motivation:** Let the teacher focus on inputs where the student currently struggles (curriculumlike).



**Pros:** Freshness; can use student-generated inputs for on-policy distillation.

**Cons:** Double the GPU cost; synchronisation complexity; harder to scale.

**Black-Box (API) Distillation.** When only text outputs are available (e.g. distilling from a proprietary API), the student is trained via SFT on the teacher’s generations, optionally augmented with chain-of-thought traces.

**Motivation:** Practical reality — most frontier models do not expose logits.

- **Pros:** Simple pipeline; works with any model behind an API.

**Cons:** No soft-label signal; prone to hallucination amplification; effectively supervised fine-tuning.

**Self-Distillation.** A model distils from a larger version within the same architecture family (e.g. Llama-3 70B _→_ 8B) or from its own checkpoints during training.

**Motivation:** Avoid training a separate teacher; leverage the model’s own capacity at different scales.

**Pros:** Architecture compatibility; no external dependency.

**Cons:** Teacher ceiling equals model ceiling; cannot introduce genuinely new knowledge.

## **Dark Knowledge**

Consider a language model predicting the next word after “The capital of France is”. Hard labels say only “Paris” is correct. But the teacher’s soft distribution might assign 5% to “Lyon”, 2% to “Marseille”, and near-zero to “banana” — telling the student _which errors are reasonable_ , which dramatically improves calibration and generalisation.

## **Practical Considerations for LLM Distillation.**

- **Sequence-level vs. token-level:** Token-level KL is standard; sequence-level distillation (minimising KL over full sequences) better captures long-range coherence but is harder to optimise.

- **Layer-wise hints:** Matching intermediate representations (attention maps, hidden states) provides additional learning signal — especially useful when student architecture differs.

- **Data selection:** Distillation data quality matters; curating diverse, hard examples yields better students than random sampling.

- **Student capacity:** Diminishing returns below _∼_ 10% of teacher parameters; at extreme compression, architecture changes (e.g. MoE _→_ dense) may be needed.

- **Combining with quantization:** Distillation + 4-bit quantization (e.g. QLoRA-distilled models) achieves near-teacher quality at 20 _×_ compression.



## **Compression Method Comparison – 70B Model**

> 🖼 [Figure: image omitted from PDF extraction]

**----- Start of picture text -----**<br>
Method Size Speed Quality Use Case<br>BF16 (baseline) 140 GB 1 × 100% Training, refer-<br>ence<br>FP8 (E4M3) 70 GB 2 × 99.5% H100 inference<br>INT8 (SmoothQuant) 70 GB 1.8 × 99% A100 inference<br>4-bit (AWQ) 35 GB 2.5 × 97–98% Serving at scale<br>2-bit (AQLM) 17.5 GB 3 × 90–93% Edge, experimen-<br>tal<br>Pruned 50% (2:4) 70 GB 1.8 × 97% Structured<br>speedup<br>Distilled 8B 16 GB 10 × 80–85% Mobile, edge<br>**----- End of picture text -----**<br>
