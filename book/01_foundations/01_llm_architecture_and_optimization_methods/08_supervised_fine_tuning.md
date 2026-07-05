---
title: "Supervised Fine-Tuning (SFT)"
chapter: "LLM Architecture and Optimization Methods"
part: "Part I — Foundations"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "65–68"
file_path: "book/01_foundations/01_llm_architecture_and_optimization_methods/08_supervised_fine_tuning.md"
tags: []
---
## **1.8 Supervised Fine-Tuning (SFT)**

SFT transforms a pretrained language model into an instruction-following assistant by training on curated prompt–response pairs. This is the bridge between raw language modeling and RLHF.

## **1.8.1 SFT Objective**

The loss is identical to CLM, but computed only on **response tokens** :

> 🖼 [Figure: image omitted from PDF extraction]

Prompt tokens provide context but receive no gradient (labels set to _−_ 100).

## **1.8.2 Data Quality: The LIMA Principle**

Zhou et al. [87] demonstrated that 1,000 carefully curated examples can match models trained on 50K+ noisy examples. Key requirements:



- **Diversity** : Cover QA, summarization, code, math, creative writing, multi-turn dialogue

- **Correctness** : Every response must be factually accurate and well-formatted

- **Length balance** : Mix short (1-sentence) and long (multi-paragraph) responses

- **Decontamination** : Remove overlap with evaluation benchmarks

## **1.8.3 Training Configuration**

```
fromtrlimportSFTTrainer ,SFTConfig
sft_config=SFTConfig(
output_dir="./ sft_output",
max_seq_length =4096 ,
packing=True ,#Packshortexamplesintofullsequences
learning_rate =2e-5,
lr_scheduler_type ="cosine",
warmup_ratio =0.1,
weight_decay =0.01 ,
max_grad_norm =1.0,
num_train_epochs =3,
per_device_train_batch_size =4,
gradient_accumulation_steps =8,
bf16=True ,
gradient_checkpointing =True ,
)
trainer=SFTTrainer(model=model ,args=sft_config ,
train_dataset =dataset ,processing_class =tokenizer)
trainer.train ()
```

## **1.8.4 Efficient Training Solutions**

Standard HuggingFace training leaves significant performance on the table. Several libraries provide drop-in efficiency gains for SFT workloads:

**Liger Kernel [88].** An open-source set of **Triton-fused kernels** from LinkedIn that replace standard PyTorch operators during training. Key fusions include:

- **Fused Cross-Entropy** : Merges the final linear projection, softmax, and loss computation into a single kernel—avoids materializing the full (batch _×_ seq _×_ vocab) logit tensor.

- **Fused RMSNorm / SwiGLU / RoPE** : Eliminates intermediate memory allocations for common LLM building blocks.

- **Chunked operations** : Processes large tensors in tiles to keep peak memory bounded.

**Result** : 20% higher throughput and up to 60% memory reduction with a one-line integration ( `apply_liger_kernel_to_llama()` ). Compatible with FSDP, DeepSpeed, and LoRA.

**Unsloth [89].** A specialized fine-tuning library that combines **custom CUDA/Triton kernels** with aggressive memory optimization:

- Manual backpropagation through LoRA layers (avoids autograd overhead).

- 4-bit QLoRA with fused dequantization—trains 70B models on a single 48 GB GPU.

- Intelligent RoPE and attention kernel fusion specific to each architecture (Llama, Mistral, Qwen, Gemma).

**Result** : 2–5 _×_ faster than vanilla HuggingFace + PEFT, with 60–70% less VRAM. Particularly impactful for single-GPU and consumer-hardware workflows.



**torchtune [90].** Meta’s native PyTorch fine-tuning library (development wound down in 2025), designed around **composability** rather than monolithic abstractions:

- Pure PyTorch—no trainer class; recipes are readable single-file scripts.

- Native integration with `torch.compile` , FSDP2, and activation checkpointing.

- First-class support for QLoRA, full fine-tuning, and knowledge distillation.

- Built-in quantization-aware training (QAT) for post-training compression.

**Result** : Comparable speed to custom solutions but with full debuggability and no framework lock-in.

## **Choosing an Efficiency Stack**

   - **Quick LoRA/QLoRA on** _≤_ **1 GPU** : Unsloth (fastest time-to-train, minimal setup)

   - **Multi-GPU full fine-tune** : TRL/DeepSpeed + Liger Kernel (best throughput at scale)

- **Research / custom training loops** : torchtune (transparent, hackable, native PyTorch)

- These are _complementary_ : Liger kernels can be used inside both TRL and torchtune workflows.

## **1.8.5 Best Practices**

**Table 1.11:** SFT training guidelines.

|**Practice**|**Details**|
|---|---|
|Packing|Concatenate multiple short examples into one sequence (separated|
||by EOS). Avoids padding waste.|
|NEFTune [91]|Add uniform noise to embeddings (_α_= 5). Improves MT-Bench|
||by 5–15% at zero cost.|
|Chat template|Always use the model’s native template. Mismatched templates|
||degrade quality.|
|Epochs|2–3 for large datasets; up to 5 for small (_<_10K) curated sets. Over-|
||training causes format memorization.|



## **SFT Is Not Enough**

SFT teaches format and basic instruction following, but cannot reliably teach: _preference_ (which response is better—needs RLHF/DPO), _refusal_ (when not to answer—needs safety training), _calibration_ (saying “I don’t know”—needs RL with truthfulness rewards), or _complex reasoning_ (multi-step chains—needs RL with verifiable rewards). The full pipeline is: Pretrain _→_ SFT _→_ RLHF/DPO.
