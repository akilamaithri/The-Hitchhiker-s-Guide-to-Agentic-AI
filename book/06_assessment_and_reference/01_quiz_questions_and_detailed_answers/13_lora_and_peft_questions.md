---
title: "LoRA and PEFT Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "547–548"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/13_lora_and_peft_questions.md"
tags: []
---
## **27.13 LoRA and PEFT Questions**

## **Q: Why does LoRA work? What theoretical insight justifies low-rank updates?**

**Answer** : Aghajanyan et al. [93] showed that fine-tuning operates in a very low _intrinsic dimensionality_ — the effective parameter space for a fine-tuning task is far smaller than the model’s total parameter count. A 175B model may have intrinsic dimensionality _<_ 10,000 for a given task. LoRA directly exploits this: by constraining updates to rank _r_ ( _W[′]_ = _W_ + _BA_ , _B ∈_ R _[d][×][r]_ ), it restricts learning to an _r_ -dimensional subspace per weight matrix. Since the true task subspace is low-dimensional, this loses almost nothing while reducing trainable parameters by 100–1000 _×_ . **Intuition** : Fine-tuning doesn’t change what the model “knows” (the full-rank _W_ stays frozen); it only adjusts _how_ existing knowledge is combined for the new task — a low-rank perturbation. _**Review:** Chapter 1 (LLM Architecture and Optimization Methods)._

## **Q: Compare QLoRA vs. full LoRA vs. full fine-tuning for a 70B model. When would you choose each?**

|**Answer**:||||||
|---|---|---|---|---|---|
|**Method**|**Memory**|**GPUs**|**Quality**|**Use When**||
|Full fne-tune|560+ GB|8+ A100|Best|Unlimited<br>budget;|pre-|
|||||training continuation||
|LoRA (_r_ = 16)|145 GB|2 A100|95–98%|Good budget; general|fne-|
|||||tuning||
|QLoRA (_r_ = 16)|44 GB|1_×_48GB|93–96%|Single-GPU; prototyping;|con-|
|||||strained resources||



**Decision tree** : (1) If task requires deep knowledge change _→_ full fine-tune. (2) If adapting to new style/format _→_ LoRA. (3) If memory-constrained or rapid iteration _→_ QLoRA. (4) If rank matters: start _r_ = 16; increase if training loss plateaus above full fine-tune level. _**Review:** Chapters 1 and 10 (LLM Architecture; SFT Best Practices)._

## **Q: What is DoRA and why does it outperform standard LoRA?**

**Answer** : DoRA (Weight-Decomposed Low-Rank Adaptation) decomposes _W_ into magnitude _∥W ∥_ and direction _W/∥W ∥_ , then applies LoRA only to the direction component:

> 🖼 [Figure: image omitted from PDF extraction]

where _m_ (magnitude) is also trainable but as a simple scalar per output neuron. **Why it helps** : Full fine-tuning naturally updates both magnitude and direction independently. Standard LoRA couples them (the low-rank update changes both simultaneously in a constrained way). DoRA decouples them, giving LoRA the same “degrees of freedom” structure as full fine-tuning. Result: 1–3% improvement on reasoning tasks with no extra compute at inference (merge adapters).

_**Review:** Chapter 1 (LLM Architecture and Optimization Methods)._
