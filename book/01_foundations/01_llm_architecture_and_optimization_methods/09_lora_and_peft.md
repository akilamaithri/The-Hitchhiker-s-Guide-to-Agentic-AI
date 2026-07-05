---
title: "LoRA and Parameter-Efficient Fine-Tuning"
chapter: "LLM Architecture and Optimization Methods"
part: "Part I — Foundations"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "68–73"
file_path: "book/01_foundations/01_llm_architecture_and_optimization_methods/09_lora_and_peft.md"
tags: []
---
## **1.9 LoRA and Parameter-Efficient Fine-Tuning**

Full fine-tuning of a 70B model requires storing 70B trainable parameters plus their optimizer states (560+ GB of memory). LoRA [92] (Low-Rank Adaptation) provides a way to fine-tune with _<_ 1% of the parameters while achieving comparable quality.

## **1.9.1 The LoRA Insight**

## **LoRA Core Idea**

Instead of updating a full weight matrix _W ∈_ R _[d][×][d]_ , learn a low-rank perturbation:

> 🖼 [Figure: image omitted from PDF extraction]



- _W_ is **frozen** (no gradients, no optimizer states)

- Only _B_ and _A_ are trained: 2 _× d × r_ parameters instead of _d_[2]

- At rank _r_ = 16, _d_ = 4096: LoRA adds 2 _×_ 4096 _×_ 16 = 131 _K_ params per layer vs. 16 _._ 8 _M_ for full matrix

- _α/r_ scaling controls the magnitude of the update

## **Why Low-Rank Works**

Aghajanyan et al. [93] showed that fine-tuning operates in a very low-dimensional subspace — the “intrinsic dimensionality” of the fine-tuning task is much smaller than the model’s parameter count. A 175B model’s fine-tuning task may have intrinsic dimensionality _<_ 10,000. LoRA exploits this directly: rank _r_ constrains the update to an _r_ -dimensional subspace per weight matrix.

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 1.10:** LoRA decomposes the weight update ∆ _W_ into two small matrices _B × A_ . The original weight _W_ remains frozen; only _B_ and _A_ receive gradients. At inference, the product _BA_ can be merged into _W_ with zero overhead.

## **Why the** _α/r_ **Scaling Matters**

Without scaling, doubling the rank _r_ would roughly double the magnitude of ∆ _W_ = _BA_ (more columns in _B_ contribute to the sum). This means changing rank would also change how much the model is perturbed—you’d need to re-tune the learning rate every time you adjust _r_ .

The _α/r_ factor **normalizes the update magnitude** so that it stays approximately constant regardless of rank:

> 🖼 [Figure: image omitted from PDF extraction]

- **Fix** _α_ **, sweep** _r_ : The effective update magnitude stays _∼ α_ regardless of rank. You can try _r ∈{_ 8 _,_ 16 _,_ 32 _,_ 64 _}_ without re-tuning LR.

- **Common practice** : Set _α_ = _r_ (so _α/r_ = 1) or _α_ = 2 _r_ (so _α/r_ = 2). This is a convenient default where the scaling factor is a small integer.

- **Why not just tune LR?** You could, but _α/r_ provides a _rank-independent_ knob. Teams can share LR recipes across experiments with different ranks.

- **rsLoRA insight** [94]: At high ranks ( _r ≥_ 64), empirical evidence shows _α/[√] r_ is more stable than _α/r_ , because the variance of _BA_ scales with _[√] r_ , not _r_ .



## **1.9.2 LoRA Hyperparameters**

Choosing LoRA hyperparameters correctly is critical — the wrong rank or alpha can either under-fit (too constrained) or waste memory (too expressive).

**Table 1.12:** LoRA hyperparameter guide.

|**Hyperparameter**|**Typical Values**|**Guidance**||
|---|---|---|---|
|`r` (rank)|8, 16, 32, 64|Higher = more capacity but more|mem-|
|||ory. Start with 16.||
|`lora_alpha`|16, 32 (often =_r_ or 2_r_)|Controls update magnitude via_α/r_scal-||
|||ing.||
|`target_modules`|`q_proj, k_proj, v_proj,`|All<br>attention<br>projections.|Add|
||`o_proj`|`gate_proj, up_proj, down_proj` for||
|||full coverage.||
|`lora_dropout`|0.0–0.1|Regularization. Usually 0.05 for|small|
|||datasets.||
|`bias`|`"none"`|Training biases adds minimal params||
|||but rarely helps.||
|Learning rate|1e-4 to 3e-4|Higher<br>than<br>full<br>fne-tuning|(only|
|||adapters update).||



## **Rank Selection Rules of Thumb**

- **r=8** : Simple tasks (single-domain chat, classification). Very memory-efficient.

- **r=16** : General-purpose fine-tuning. Good default.

- **r=32–64** : Complex tasks (math, code, multi-turn reasoning). Approaches full fine-tune quality.

- **r=128+** : Diminishing returns; consider full fine-tuning or QLoRA with higher rank.

- **Key indicator** : If training loss plateaus well above full fine-tune loss, increase rank.

## **1.9.3 LoRA Variants**

**Table 1.13:** LoRA variants and their innovations.

|**Method**|**Key Innovation**|**When to Use**|
|---|---|---|
|**QLoRA** [95]|4-bit quantized base + LoRA|Fine-tune 70B on single 48GB GPU.|
||in BF16.<br>NF4 data type +||
||double quantization.||
|**DoRA** [96]|Decomposes _W_ into magni-|Better generalization for reasoning.|
||tude and direction; LoRA up-||
||dates direction only.||
|**LoRA+** [97]|Diferent LRs for _A_/_B_ (_ηB_ =|Free 2% gain; no extra cost.|
||_ληA_, _λ ≈_16).||
|**AdaLoRA** [98]|Dynamic rank budget across|Very tight compute budget.|
||layers<br>(SVD-based<br>impor-||
||tance).||
|**rsLoRA** [94]|Scales by_α/√_<br>_r_ instead of_α/r_.|When using _r ≥_64.|
||Stable at high ranks.||
|**VeRA** [99]|Shared frozen random _A, B_;|Extreme param efciency.|
||trains diagonal scaling only.||
|**LoRA-FA**|Freezes_A_after init; only trains|Memory-constrained scenarios.|
||_B_. Halves LoRA memory.||





## **Key Extensions Explained**

**DoRA – Weight-Decomposed Low-Rank Adaptation.** DoRA [96] observes that full finetuning tends to change the _direction_ of weight vectors more than their magnitude. Standard LoRA conflatesˆ both. DoRA decomposes each weight column into magnitude _m_ = _∥W ∥_ col and direction _V_ = _W/∥W ∥_ col, then applies LoRA only to the direction:

> 🖼 [Figure: image omitted from PDF extraction]

Magnitude _m_ is a separate learnable vector (one scalar per column). This consistently outperforms LoRA by 1–3% on reasoning and instruction-following benchmarks with no additional inference cost (merged at deployment).



**LoRA+ – Asymmetric Learning Rates.** Hayou et al. [97] show that matrices _A_ and _B_ in LoRA have different optimal learning rates. Since _B_ is initialized to zero, it starts in a very different regime than _A_ (initialized from _N_ (0 _, σ_[2] )). Setting _ηB ≈_ 16 _× ηA_ improves convergence speed and final quality by _∼_ 2% — a free gain requiring only a one-line config change:

```
#LoRA+inPEFT:setdifferentLRspermatrix
optimizer_grouped_parameters=[
{"params":[pforn,pinmodel. named_parameters ()if"lora_B"inn],
"lr":2e-4*16},#Bmatrix:higherLR
{"params":[pforn,pinmodel. named_parameters ()if"lora_A"inn],
"lr":2e-4},#Amatrix:baseLR
]
```

**VeRA – Vector-based Random Matrix Adaptation.** VeRA [99] takes parameter efficiency to the extreme: instead of learning _A_ and _B_ , it _freezes_ them as shared random matrices across all layers and only trains two diagonal scaling vectors _db ∈_ R _[r]_ and _da ∈_ R _[d]_ :

> 🖼 [Figure: image omitted from PDF extraction]

This reduces trainable parameters by _∼_ 10 _×_ vs. LoRA (only _r_ + _d_ params per layer) while achieving 90–95% of LoRA quality. Best for scenarios where you need hundreds of task-specific adapters with minimal storage.

## **QLoRA Memory Savings**

**70B model full fine-tune** : 140 GB (weights) + 280 GB (optimizer) + 140 GB (gradients) = 560 GB (7 _×_ A100-80GB). **70B QLoRA (r=16, all linear layers)** :

- Base model in NF4: 70B _×_ 0 _._ 5 = 35 GB

- LoRA adapters in BF16: _∼_ 160 MB

- Optimizer states (only for adapters): _∼_ 320 MB

- Activations (gradient checkpointing): _∼_ 8 GB

- **Total:** _∼_ **44 GB** — fits in a single 48GB GPU!

```
#QLoRAconfigurationwithPEFT
frompeftimportLoraConfig ,get_peft_model ,prepare_model_for_kbit_training
fromtransformersimportBitsAndBytesConfig
importtorch
#4-bitquantizationconfig
bnb_config=BitsAndBytesConfig (
load_in_4bit=True ,
bnb_4bit_quant_type ="nf4",#NormalFloat4-optimalforweights
bnb_4bit_compute_dtype =torch.bfloat16 ,#ComputeinBF16
bnb_4bit_use_double_quant =True ,#Quantizethequantizationconstants
)
#LoRAconfig
lora_config=LoraConfig(
r=16,
lora_alpha =32,#alpha/r=2xscaling
target_modules =["q_proj","k_proj","v_proj","o_proj",
"gate_proj","up_proj","down_proj"],
lora_dropout =0.05 ,
bias="none",
task_type="CAUSAL_LM",
)
```



```
model=prepare_model_for_kbit_training (model)#PrepareforQLoRA
model=get_peft_model(model ,lora_config)#AddLoRAadapters
model. print_trainable_parameters ()
#Output:trainableparams:83 ,886 ,080||allparams:70 ,553 ,706 ,496||0.12%
```

## **1.9.4 Other PEFT Approaches**

LoRA dominates modern practice, but it is not the only parameter-efficient method. For completeness, the main alternatives:

**Table 1.14:** PEFT method families. LoRA is the de facto standard for LLM fine-tuning; the others are included for historical context and niche use cases.

|**Method**|**Mechanism**|**Pros / Cons**|**Status**|
|---|---|---|---|
|**LoRA** [92] (and variants)|Low-rank<br>matrices|Mergeable at infer-|**Standard**|
||added<br>to<br>existing|ence (zero overhead);||
||weights|well-supported;||
|||works for all architec-||
|||tures||
|**Adapters** [100]|Small<br>bottleneck|Modular;<br>stack-|Rarely used|
||MLPs<br>inserted<br>be-|able; adds inference||
||tween layers|latency<br>(extra<br>se-||
|||quential layers)||
|**Prefx Tuning** [101]|Learnable “virtual to-|No weight modifca-|Niche|
||kens” prepended to|tion; efective for gen-||
||keys/values at each|eration tasks;<br>con-||
||layer|sumes context length||
|**Prompt Tuning** [102]|Learnable<br>soft|Extremely<br>few|Niche|
||prompt embeddings|params<br>(_<_0.01%);||
||prepended to input|weaker than LoRA||
|||for complex tasks||
|**IA3** [103]|Learned vectors that|Even fewer params|Deprecated|
||rescale keys, values,|than LoRA; merge-||
||and FFN activations|able; limited capacity||
|**BitFit** [104]|Train only bias terms|Near-zero<br>params;|Historical|
|||surprisingly efective||
|||for simple tasks; lim-||
|||ited expressiveness||



## **Why LoRA Won**

LoRA became the standard because it uniquely combines: (1) **zero inference overhead** — adapters merge into base weights, unlike Adapters or Prefix Tuning which add latency or consume context; (2) **composability** — multiple LoRA adapters can be swapped at serving time for multi-tenant deployments; (3) **ecosystem support** — HuggingFace PEFT, TRL, vLLM, and all major frameworks have first-class LoRA support; (4) **proven at scale** — used in production by Meta, Google, and most open-source fine-tunes on HuggingFace. Unless you have a specific constraint that LoRA cannot satisfy, it should be your default choice.
