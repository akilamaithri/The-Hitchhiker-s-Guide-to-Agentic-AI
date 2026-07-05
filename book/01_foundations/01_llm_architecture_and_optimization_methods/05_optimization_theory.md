---
title: "Optimization Theory for LLM Training"
chapter: "LLM Architecture and Optimization Methods"
part: "Part I — Foundations"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "51–60"
file_path: "book/01_foundations/01_llm_architecture_and_optimization_methods/05_optimization_theory.md"
tags: []
---

## **1.5 Optimization Theory for LLM Training**

Training a large language model means finding the set of parameters _θ_ (billions of weights) that minimizes the loss function _L_ ( _θ_ ) — typically the negative log-likelihood of the next token. This is an optimization problem in extraordinarily high-dimensional space, and the algorithm used to navigate this space determines whether training succeeds, diverges, or stalls.

## **1.5.1 Gradient Descent: The Foundation**

**What is a Gradient?** The gradient _∇θL_ is a vector that points in the direction of _steepest increase_ of the loss. Each component _∂θ[∂][L] i_[tells][us][how][much][the][loss][would][change][if][we][slightly][increased] parameter _θi_ . To _decrease_ the loss, we move in the opposite direction:

> 🖼 [Figure: image omitted from PDF extraction]

where _η >_ 0 is the **learning rate** — the step size. This is **gradient descent** [77].

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 1.8:** Gradient descent: starting from a random initialization _θ_ 0, each step moves the parameters in the direction that reduces the loss, with step size controlled by the learning rate _η_ . The process converges toward a (local) minimum.

**Why Full Gradient Descent is Impractical.** Computing the exact gradient requires evaluating the loss over the _entire_ training dataset (trillions of tokens for LLMs). This is computationally prohibitive — a single gradient step would require a full pass over all data.

**Stochastic Gradient Descent (SGD).** The solution: estimate the gradient from a small random subset ( **mini-batch** ) of the data [78]:

> 🖼 [Figure: image omitted from PDF extraction]

where _B_ is the batch size (typically 1K–4M tokens for LLMs). The mini-batch gradient is a _noisy but unbiased_ estimate of the true gradient.

## **Why Mini-Batch SGD Works**

- **Computational efficiency** : Each step costs _O_ ( _B_ ) instead of _O_ ( _N_ total). With _B_ = 4096 tokens and 15T total tokens, each step is _∼_ 4 billion _×_ cheaper.

- **Noise as regularization** : The stochastic noise helps escape sharp local minima, finding flatter regions that generalize better.

- **GPU utilization** : Mini-batches are large enough to saturate GPU parallelism (matrix



multiplications become compute-bound rather than memory-bound).

- **Convergence** : Theoretically converges to a local minimum at rate _O_ (1 _/√T_ ) (slower than exact GD’s _O_ (1 _/T_ ), but each step is millions of times cheaper).

**From SGD to Adaptive Methods.** While SGD with momentum works well for vision models (CNNs), LLM training requires **adaptive optimizers** — algorithms that maintain a per-parameter learning rate.

## **1.5.2 Why Vanilla SGD Fails for LLMs**

Stochastic Gradient Descent updates weights as:

_θt_ +1 = _θt − η∇θL_ ( _θt_ )

## **SGD Problems for LLMs**

- **Different gradient scales per layer:** Early layers in a transformer have much smaller gradients than later layers (vanishing gradients). A single learning rate _η_ is too large for some parameters and too small for others.

- **Sparse gradients:** Embedding layers receive gradients only for tokens in the current batch. Most embedding rows have zero gradient. SGD with momentum wastes momentum on zero-gradient rows.

- **Saddle points:** High-dimensional loss landscapes have many saddle points. SGD can stall; adaptive methods escape faster.

- **Sensitivity to learning rate:** SGD requires careful tuning; a 2 _×_ change in _η_ can cause divergence.

## **– 1.5.3 Adam Adaptive Moment Estimation**

Adam [79] maintains per-parameter estimates of the first moment (mean of gradients) and second moment (uncentered variance of gradients).

## **Adam Update Equations**

Given gradient _gt_ = _∇θL_ ( _θt_ ), hyperparameters _β_ 1 _, β_ 2 _, ϵ, η_ : **Step 1 – Update biased first moment estimate:**

_mt_ = _β_ 1 _mt−_ 1 + (1 _− β_ 1) _gt_ **Step 2 – Update biased second moment estimate:** _vt_ = _β_ 2 _vt−_ 1 + (1 _− β_ 2) _gt_[2] **Step 3 – Bias correction:** ˆ _mt_ ˆ _vt mt_ = 1 _− β_ 1 _[t] , vt_ = 1 _− β_ 2 _[t]_ **Step 4 – Parameter update:** _m_ ˆ _t θt_ +1 = _θt − η ·_ ˆ ~~_√_~~ _vt_ + _ϵ_ **Typical values:** _β_ 1 = 0 _._ 9, _β_ 2 = 0 _._ 95 or 0 _._ 999, _ϵ_ = 10 _[−]_[8] , _η_ = 10 _[−]_[4] to 10 _[−]_[5] .



## **What Each Term Does**

- _mt_ ( **momentum** ): Exponential moving average of gradients. Smooths out noisy gradient estimates. _β_ 1 = 0 _._ 9 means the current gradient contributes 10% and the history contributes 90%.

- _vt_ ( **adaptive LR** ): EMA of squared gradients. Parameters with consistently large gradients get a smaller effective learning rate ( _η/[√] vt_ ). Parameters with small gradients get a larger effective LR. This is the key to handling different gradient scales per layer.

- ˆ

- • _mt,_ ˆ _vt_ ( **bias correction** ): At _t_ = 1, _m_ 1 = (1 _− β_ 1) _g_ 1 is much smaller than the true mean. Dividing by (1 _− β_ 1 _[t]_[)][corrects][this][initialization][bias.][Without][it,][early][steps][are][too][small.]

- _ϵ_ ( **numerical stability** ): Prevents division by zero. Also acts as a floor on the effective learning rate.

## **– 1.5.4 AdamW Decoupled Weight Decay**

AdamW [80] fixes a subtle but important issue with how weight decay interacts with adaptive optimizers.

**Why L2 Regularization** = **Weight Decay in Adam**

With L2 regularization, the loss becomes _L_ + _[λ]_ 2 _[∥][θ][∥]_[2][,][so][the][gradient][is] _[g][t]_[ +] _[ λθ][t]_[.][In][Adam,][this] regularization gradient is _scaled by the adaptive factor_ 1 _/[√] v_ ˆ _t_ :

> 🖼 [Figure: image omitted from PDF extraction]

Parameters with large _vt_ (large gradient variance) get _less_ regularization. This is not what we want – weight decay should be uniform.

## **AdamW – Decoupled Weight Decay**

AdamW (Loshchilov & Hutter, 2017) applies weight decay _directly_ to the parameters, outside the adaptive scaling:

> 🖼 [Figure: image omitted from PDF extraction]

The weight decay term _ηλθt_ is not divided by _[√] v_ ˆ _t_ . This gives uniform regularization across all parameters regardless of their gradient history.

**Typical value:** _λ_ = 0 _._ 1 for LLM training.

## **Always Use AdamW – Never Plain Adam – for LLMs**

The difference between Adam and AdamW is subtle but matters. With Adam + L2, the effective weight decay is stronger for parameters with small gradient variance (e.g., biases, LayerNorm parameters) and weaker for parameters with large gradient variance (e.g., attention weights). AdamW gives the intended uniform regularization. Most frameworks default to AdamW; doublecheck your optimizer class.



## **– 1.5.5 Learning Rate The Most Important Hyperparameter**

## **Typical Learning Rates by Training Phase**

> 🖼 [Figure: image omitted from PDF extraction]

**----- Start of picture text -----**<br>
Phase Typical LR Notes<br>Pretraining (from scratch) 1e-4 to 3e-4 Large model, large batch<br>Continued pretraining 1e-5 to 1e-4 Smaller LR to preserve knowledge<br>SFT (supervised fine-tune) 1e-5 to 2e-5 Standard range<br>LoRA fine-tuning 1e-4 to 3e-4 Higher LR for adapter weights<br>For RL learning rates (PPO, DPO, GRPO) see §11.15.<br>**----- End of picture text -----**<br>


## **1.5.6 Learning Rate Warmup**

## **Why Warmup is Necessary**

At the start of training, _vt_ (the second moment estimate) is initialized to zero. After bias correction: ˆ _vt_ = _vt/_ (1 _− β_ 2 _[t]_[).][At] _[ t]_[ = 1 with] _[ β]_[2][= 0] _[.]_[999:] _[v]_[ˆ][1][=] _[ v]_[1] _[/]_[(1] _[−]_[0] _[.]_[999) = 1000] _[v]_[1][.][This means the effective] learning rate is _η/[√]_ 1000 _v_ 1 – much smaller than intended.

However, if the first gradient is unusually large (common at initialization), the second moment estimate can be dominated by this outlier, causing erratic early steps. Warmup mitigates this by starting with a very small LR and gradually increasing it, giving _vt_ time to accumulate a reliable estimate.

- **Linear warmup:** _ηt_ = _η_ max _× t/T_ warmup

- **Typical warmup duration:** 1–5% of total steps for pretraining; 3–10% for fine-tuning (shorter runs need proportionally more warmup)

- **For SFT:** 50–200 warmup steps is typical

## **1.5.7 Learning Rate Schedules**

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 1.9:** Common learning rate schedules. All include a linear warmup phase. WSD (Warmup-StableDecay) is the emerging standard for pretraining.

**(a) Constant.** Simplest schedule. Good for short fine-tuning runs where you want to avoid over-decaying the LR. Risk: no annealing means the model may not converge to the sharpest minimum.



## **(b) Cosine Decay.**

> 🖼 [Figure: image omitted from PDF extraction]

Standard for pretraining and SFT. Smooth decay avoids abrupt LR changes. _η_ min is typically _η_ max _/_ 10.

**(c) Linear Decay.** Simpler than cosine, similar empirical results. Preferred when you want predictable LR at any step.

**(d) WSD – Warmup-Stable-Decay.** The new standard for large-scale pretraining [25, 81]. Three phases:

1. **Warmup:** Linear ramp to _η_ max (1–5% of steps)

2. **Stable:** Constant _η_ max for the majority of training

3. **Decay:** Fast cosine or linear decay to _η_ min (last 10–20% of steps)

Key advantage: the stable phase allows checkpointing at any point and continuing training. The decay phase can be applied at the end of any run.

**(e) Cosine with Restarts (SGDR).** Periodic restarts reset the LR to _η_ max. Can help escape local minima. Less common for LLMs; more useful for smaller models.

## **1.5.8 Gradient Clipping**

## **Gradient Clipping**

Gradient clipping rescales the gradient if its global norm exceeds a threshold:

> 🖼 [Figure: image omitted from PDF extraction]

where _τ_ is `max_grad_norm` (typically 1.0).

## **Gradient Clipping vs. LR Reduction**

Gradient clipping and reducing the learning rate both limit the size of parameter updates. The difference: clipping preserves the _direction_ of the gradient (just scales the magnitude), while a smaller LR scales all updates uniformly. Clipping is better for handling occasional large gradients without slowing down normal training steps.

## **Putting It Together: HuggingFace Optimizer Configuration**

The following snippet shows how the concepts from this section—AdamW with decoupled weight decay (§1.6.6), cosine learning-rate scheduling with linear warmup (§1.6.7), and gradient clipping (§1.6.8)—come together in practice using the HuggingFace `transformers` library.

```
fromtransformersimportTrainingArguments ,Trainer
fromtransformersimportget_cosine_schedule_with_warmup
importtorch
#---Option1:UsingTrainingArguments(recommended)---
training_args=TrainingArguments (
output_dir="./ checkpoints",
#AdamWoptimizer(decoupledweightdecay ,S1 .6.6)
optim="adamw_torch",
```



```
learning_rate =2e-5,#peakLRafterwarmup
adam_beta1 =0.9,#firstmomentdecay
adam_beta2 =0.999 ,#secondmomentdecay
adam_epsilon =1e-8,#numericalstability
weight_decay =0.01 ,#decoupledL2penalty
#Learningrateschedule(S1 .6.7)
lr_scheduler_type ="cosine",#cosinedecayto0
warmup_ratio =0.1,#10%ofsteps=linearwarmup
#Gradientclipping(S1 .6.8)
max_grad_norm =1.0,#clipbyglobalL2norm
#Mixedprecision(S1 .6.9)
bf16=True ,#useBFloat16onAmpere+GPUs
#Trainingduration
num_train_epochs =3,
per_device_train_batch_size =8,
gradient_accumulation_steps =4,#effectivebatch=8*4=32
)
trainer=Trainer(
model=model ,
args=training_args ,
train_dataset=dataset ,
)
trainer.train ()
```

```
#---Option2:Manualcontrol(forcustomtrainingloops)---
fromtorch.optimimportAdamW
#Separateweight -decaygroups(don’tregularizebiases/norms)
no_decay=["bias","LayerNorm.weight","layernorm.weight"]
param_groups=[
{
"params":[pforn,pinmodel. named_parameters ()
ifnotany(ndinnforndinno_decay)],
"weight_decay":0.01,
},
{
"params":[pforn,pinmodel. named_parameters ()
ifany(ndinnforndinno_decay)],
"weight_decay":0.0,
},
]
optimizer=AdamW(param_groups ,lr=2e-5,betas =(0.9 ,0.999))
#Cosineschedulewithlinearwarmup
total_steps=len( train_dataloader )*num_epochs
warmup_steps=int (0.1*total_steps)
scheduler=get_cosine_schedule_with_warmup (
optimizer ,
num_warmup_steps =warmup_steps ,
num_training_steps =total_steps ,
)
#Trainingloopwithgradientclipping
forbatchintrain_dataloader :
outputs=model (** batch)
loss=outputs.loss
loss.backward ()
#Clipgradientsbeforeoptimizerstep
torch.nn.utils. clip_grad_norm_ (model.parameters (),max_norm =1.0)
```



```
optimizer.step ()
scheduler.step ()
optimizer.zero_grad ()
```

**Listing 1.4:** Complete optimizer configuration combining AdamW – cosine schedule – and gradient clipping.

## **Practical Tips**

- **Weight decay exclusion** : bias terms and layer-norm weights should not be regularized— they have few parameters and regularizing them hurts performance [80].

- **Warmup ratio** : 5–10% of total steps is standard; too little warmup with a high LR can destabilize early training.

- **Gradient accumulation** : simulates larger batches on limited GPU memory; clipping applies to the _accumulated_ gradient.

- **BF16 vs. FP16** : prefer `bf16=True` on Ampere+ GPUs (wider dynamic range avoids loss scaling); fall back to `fp16=True` on older hardware.

## **1.5.9 Mixed Precision Training**

> 🖼 [Figure: image omitted from PDF extraction]

**----- Start of picture text -----**<br>
BF16 vs. FP16<br>Format Exponent bits Mantissa bits Dynamic range<br>FP32 8 23 ∼ 10 [−] [38] to 10 [38]<br>BF16 8 7 Same as FP32 (same ex-<br>ponent)<br>FP16 5 10 ∼ 6  ×  10 [−] [5] to 65504<br>**----- End of picture text -----**<br>


## **BF16 Over FP16: Why Range Beats Precision in LLM Training**

BF16 has the same exponent range as FP32, so it can represent the same range of values (just with less precision in the mantissa). FP16 has a much smaller dynamic range – gradients or activations that exceed 65504 cause overflow (NaN/Inf). This is why FP16 training requires _loss scaling_ (multiplying the loss by a large constant to keep gradients in FP16 range), while BF16 training typically does not. A100 and H100 support BF16 natively; use BF16 unless you have a specific reason for FP16.

## **Loss Scaling (FP16 only).**

1. Multiply loss by scale factor _S_ (e.g., _S_ = 2[15] )

2. Compute gradients in FP16 (scaled by _S_ )

3. Before optimizer step, divide gradients by _S_

4. Check for overflow (NaN/Inf); if found, skip step and reduce _S_

5. If no overflow for _N_ consecutive steps, increase _S_

**FP32 Master Weights.** In mixed precision training, weights are stored in FP32 (master copy) and cast to BF16/FP16 for the forward/backward pass. The optimizer step is done in FP32. This is important because:

- Small gradient updates (∆ _θ ≪ θ_ ) would be lost in BF16 precision (7 mantissa bits _≈_ 0.8% relative precision)



- FP32 master weights ensure accurate accumulation of small updates over many steps

- Memory cost: 2 _×_ weight storage (FP32 + BF16 copy)

## **When FP32 Master Weights Are Critical**

FP32 master weights are most important for:

- Long training runs (many small gradient steps accumulate)

- Small learning rates (updates are tiny relative to weight magnitude)

For short SFT runs with large LR, BF16-only training (no FP32 master weights) often works fine and saves memory. For RL training, FP32 master weights are essential—see §11.15.

## **Mixed Precision in Practice: HuggingFace**

```
#===HuggingFaceTrainingArguments(simplestapproach)===
fromtransformersimportTrainingArguments
#BF16onAmpere+GPUs(A100 ,H100 ,RTX30xx/40xx)
args_bf16=TrainingArguments (
output_dir="./out",
bf16=True ,#BF16forward/backward;FP32masterweights
bf16_full_eval =True ,#alsouseBF16duringevaluation
#Nolossscalingneeded--BF16hasFP32 -equivalentrange
)
#FP16onolderGPUs(V100 ,T4 ,RTX20xx)
args_fp16=TrainingArguments (
output_dir="./out",
fp16=True ,#FP16forward/backward
fp16_full_eval =False ,#keepevalinFP32foraccuracy
#LossscalingisautomaticviaPyTorchGradScaler
)
#===ManualPyTorchAMP(forcustomtrainingloops)===
importtorch
#Setup(PyTorch2.xAPI)
use_fp16=nottorch.cuda. is_bf16_supported ()
scaler=torch.amp.GradScaler("cuda",enabled=use_fp16)#onlyneededforFP16
optimizer=torch.optim.AdamW(model.parameters (),lr=2e-5)
dtype=torch.float16ifuse_fp16elsetorch.bfloat16
forbatchintrain_dataloader :
optimizer.zero_grad ()
#Autocast:runforwardpassinreducedprecision
withtorch.autocast("cuda",dtype=dtype):
outputs=model (** batch)
loss=outputs.loss
ifuse_fp16:
#FP16path:scalelosstopreventgradientunderflow
scaler.scale(loss).backward ()
scaler.unscale_(optimizer)#unscalebeforeclipping
torch.nn.utils. clip_grad_norm_ (model.parameters (),1.0)
scaler.step(optimizer)#skipssteponoverflow
scaler.update ()#adjustscalefactor
else:
#BF16path:noscalingneeded
loss.backward ()
torch.nn.utils. clip_grad_norm_ (model.parameters (),1.0)
```



```
optimizer.step ()
```

```
scheduler.step ()
```

**Listing 1.5:** Mixed precision training with HuggingFace and manual PyTorch AMP.

## **Key Differences: BF16 vs. FP16 in Code**

- **BF16** : just wrap with `autocast(dtype=torch.bfloat16)` —no scaler needed. Simpler code and more numerically stable.

- **FP16** : requires `GradScaler` to prevent gradient underflow. The scaler dynamically adjusts a multiplier; if overflow is detected (NaN), the optimizer step is skipped and the scale is reduced.

- **Gradient clipping + FP16** : you _must_ call `scaler.unscale_(optimizer)` before `clip_grad_norm_` , otherwise you’re clipping scaled gradients (wrong threshold).

- **Memory savings** : % reduction in activation memory (activations stored in 16-bit); weight memory depends on whether you keep FP32 master copies.

## **1.5.10 Practical Optimizer Settings by Training Phase**

|**Optimizer **|**Hyperparameter Reference **|**Hyperparameter Reference **|**Table**|||
|---|---|---|---|---|---|
|**Phase**|**Optimizer**|**LR**|**WD**|**Warmup**|**Schedule**|
|Pretraining|AdamW|3e-4|0.1|2000 steps|WSD or Co-|
||||||sine|
|SFT|AdamW|2e-5|0.01|100 steps|Cosine|
|LoRA SFT|AdamW|2e-4|0.01|100 steps|Cosine|



_All use: β_ 1=0 _._ 9 _, β_ 2=0 _._ 95 _, ϵ_ =10 _[−]_[8] _,_ _`max_grad_norm` =1.0, BF16. For RL settings see §11.15._

## **Diagnosing Training Instability**

```
#Monitorthesemetricstodiagnoseoptimizerissues:
#1.Gradientnorm--shouldbe<max_grad_normmostofthetime
#2.Lossscale(FP16)--shouldbestable ,notconstantlydecreasing
#3.Parameterupdatenorm--shouldbe<<parameternorm
importtorch
deflog_optimizer_stats (model ,optimizer ,step):
#Gradientnorm(beforeclipping)
total_norm=0.0
forpinmodel.parameters ():
ifp.gradisnotNone:
total_norm+=p.grad.data.norm (2).item ()**2
total_norm=total_norm**0.5
#Adamsecondmomentstats(proxyforadaptiveLR)
v_norms=[]
forgroupinoptimizer.param_groups :
forpingroup[’params ’]:
state=optimizer.state[p]
if’exp_avg_sq ’instate:
v_norms.append(state[’exp_avg_sq ’]. mean ().item ())
print(f"Step{step }:grad_norm ={ total_norm :.3f},"
f"mean_v ={sum(v_norms)/len(v_norms):.6f}")
#Redflags:
```



```
#grad_norm>>1.0repeatedly->reduceLRorincreasewarmup
#grad_norm==0.0->gradientvanishingorwrongloss
#loss_scaledecreasing->FP16overflow ,switchtoBF16
#vverysmall->Adamnotwarmedupyet ,extendwarmup
```

## **The Learning Rate is the Most Important Hyperparameter**

In practice, getting the learning rate right matters more than any other hyperparameter. A rule of thumb for LLM fine-tuning:

- Start with the values in the table above

- If loss diverges (increases after initial decrease): LR is too high

- If loss decreases very slowly and plateaus early: LR is too low

- If loss is unstable (oscillates): LR is too high or warmup is too short

The second most important hyperparameter is batch size (affects gradient noise and effective LR via the linear scaling rule). Everything else is secondary.

## **– 1.6 Flash Attention Algorithm and Hardware Awareness**

Flash Attention [7, 82] is one of the most impactful algorithmic innovations in deep learning since the transformer itself. It does not change the mathematical result of attention – it computes _exactly_ the same output – but it restructures the memory access pattern so that the GPU’s limited fast SRAM does all the heavy lifting, cutting HBM footprint from _O_ ( _n_[2] ) to _O_ ( _n_ ) and delivering 2–4 _×_ end-to-end wall-clock gains on typical workloads.
