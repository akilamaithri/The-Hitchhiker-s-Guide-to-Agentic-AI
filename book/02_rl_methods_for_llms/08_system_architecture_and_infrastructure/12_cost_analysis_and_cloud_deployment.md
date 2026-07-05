---
title: "Cost Analysis and Cloud Deployment · Distributed Checkpointing · Hardware Selection Guide · Optimizer Configuration for RL Training"
chapter: "System Architecture & Infrastructure at Scale"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "210–217"
file_path: "book/02_rl_methods_for_llms/08_system_architecture_and_infrastructure/12_cost_analysis_and_cloud_deployment.md"
tags: []
---
## **11.12 Cost Analysis and Cloud Deployment**

Understanding the economics of RLHF training is essential for planning.

## **11.12.1 Hardware Cost Comparison**

**Table 11.9:** Approximate cloud GPU costs for RLHF training (2024–2025 pricing)

|**GPU**|**On-Demand/hr**|**Spot/hr**|**Memory**|**Use Case**||
|---|---|---|---|---|---|
|A100 80GB|$2.50–3.50|$1.00–1.50|80 GB HBM2e|Budget training, gen||
|||||cluster||
|H100 80GB|$4.00–6.00|$2.00–3.00|80 GB HBM3|Production training||
|H200 141GB|$6.00–8.00|—|141 GB HBM3e|Large context,|fewer-|
|||||GPU confgs||
|MI300X 192GB|$3.50–5.00|$1.50–2.50|192 GB HBM3|Cost-efective|alter-|
|||||native||



## **11.12.2 RLHF Training Cost Estimation**

Cost = _[N]_[ste][p][s] _[ ×][ T]_[ste][p] _× N_ GPUs _× C_ GPU/hr (11.9) 3600

|**Cost Example: 70B Model **|**RLHF (10K steps)**|
|---|---|
|Steps|10,000|
|Time per step (decoupled)|45 seconds|
|Total training time|10000_×_45_/_3600 = 125 hours|
|GPUs (generation + training)|64 A100-80GB|
|Cost per GPU-hour (spot)|$1.20|
|**Total cost**|125_×_64_×_$1_._20 = **$9,600**|



**Breakdown by phase** :

- Generation cluster (32 GPUs): $4,800 (60% of time)

- Training cluster (32 GPUs): $4,800 (could overlap _→_ $3,400 effective)

- Scoring (shared with gen GPUs): included above

**With overlap** : Effective cost _≈_ **$7,500** for full RLHF alignment of a 70B model.

## **11.12.3 Cost Optimization Strategies**

- **Spot/preemptible instances** : 50–70% savings. Requires robust checkpointing (save every 5 minutes).

- **Right-sizing** : Don’t use H100 for generation (memory-bound); A100 achieves similar tokens/$ for inference.

- **Quantized inference** : INT8/FP8 for generation and scoring halves GPU count for those clusters.

- **Progressive training** : Start with 8B proxy model for reward engineering/debugging ( _∼_ $200), then scale to 70B.

- **LoRA for reference-free** : Eliminates reference model entirely (50% memory reduction).



- **Shorter sequences first** : Curriculum from 256 _→_ 512 _→_ 1024 token generations saves 40% compute.

## **11.13 Distributed Checkpointing**

At scale, naive checkpointing becomes a bottleneck. A 70B model with optimizer state requires saving _∼_ 840 GB per checkpoint (FP32 master weights + Adam m + v).

## **11.13.1 Checkpointing Strategies**

**Table 11.10:** Checkpointing approaches for large-scale RLHF

|**Strategy**|**Save Time (70B)**|**Storage/ckpt**|**Characteristics**|
|---|---|---|---|
|Synchronous (all ranks)|30–60s (blocking)|420 GB|Simple, stalls training|
|Async (background copy)|_<_1s (non-blocking)|420 GB|Overlaps with next step|
|Incremental (delta)|_<_1s|5–20 GB|Only save changed params|
|Sharded (FSDP native)|5–10s|420 GB sharded|Each rank saves its shard|



## **11.13.2 Production Checkpointing with torch.distributed.checkpoint**

```
importtorch.distributed.checkpointasdcp
fromtorch.distributed.checkpoint.state_dictimportget_state_dict ,
StateDictOptions
```

```
#Save:eachrankwritesitsshardinparallel
state_dict={"model":get_state_dict (model ,options= StateDictOptions (
full_state_dict =False))}
dcp.save(
state_dict=state_dict ,
storage_writer =dcp. FileSystemWriter ("/mnt/checkpoints/step_5000"),
planner=dcp. DefaultSavePlanner (),#HandlesFSDPshardingautomatically
```

```
)
```

```
#Asyncsave:non -blocking ,runsinbackgroundthread
future=dcp.async_save(
state_dict=state_dict ,
storage_writer =dcp. FileSystemWriter ("/mnt/checkpoints/step_5000"),
)
#Trainingcontinuesimmediately;future.result ()blocksonlyifneeded
```

## **Checkpoint Hygiene for RLHF**

RLHF checkpoints must capture _more_ than standard pre-training:

- Policy model weights + optimizer states (standard)

- KL coefficient ( _β_ ) and its schedule state

- Replay buffer contents (for off-policy corrections)

- RNG states for all GPUs (reproducibility)

- Prompt iterator position (avoid re-processing prompts)

- Reward model version tag (for auditability)

- Wandb/metrics run ID (for continuous logging)



## **11.14 Hardware Selection Guide**

Choosing the right hardware depends on model size, budget, and training phase.

**Table 11.11:** Hardware recommendations by model scale and training phase

|**Model **|**Size**|**Training Phase**|**Recommended**|**Confguration**|
|---|---|---|---|---|
|_≤_7B||SFT + RLHF|1–2_×_ A100|Single node, no parallelism needed|
|7–13B||SFT + RLHF|4–8_×_ A100|FSDP, optional TP=2 for gen|
|13–34B||SFT + RLHF|8–16_×_ A100/H100|FSDP + TP=4 for gen|
|70B||RLHF (full)|32–64_×_ A100/H100|Decoupled, FSDP + TP=8|
|70B||RLHF (LoRA)|8–16_×_ A100/H100|No ref model, LoRA adapters|
|_>_100B||RLHF|128+_×_ H100|3D parallelism (TP+PP+DP)|



## **H100 vs A100: When is the Upgrade Worth It?**

H100 provides:

- _∼_ 1.6 _×_ peak FLOPS (989 vs 624 TFLOPS for BF16 with sparsity; 495 vs 312 without sparsity)

- _∼_ 2 _×_ memory bandwidth (3.35 vs 2.0 TB/s)

- FP8 support (additional 2 _×_ for inference)

- NVLink 4.0 (900 vs 600 GB/s)

**For training** : _∼_ 1.8–2.2 _×_ faster end-to-end (FP8 support and higher bandwidth amplify the raw FLOPS advantage).

**For generation** : _∼_ 1.7 _×_ faster (bandwidth-bound, so 2 _×_ BW _≈_ 1.7 _×_ throughput with overhead). **Cost-performance** : At 1.5 _×_ the price, H100 is almost always better value for training. For inference-only (generation clusters), A100 at spot pricing can be more cost-effective.

## **11.15 Optimizer Configuration for RL Training**

RL training (PPO, GRPO, DPO) imposes unique demands on the optimizer compared to pretraining or SFT. The loss landscape is non-stationary (the policy changes what data is generated), gradients are noisier (reward signal variance), and training is more prone to catastrophic forgetting or reward hacking. This section consolidates RL-specific optimizer guidance, using AdamW [80] as the default optimizer.

## **11.15.1 Why RL Requires Different Optimizer Settings**

## **RL vs. SFT Optimization – Key Differences**

- **Non-stationary data distribution** : unlike SFT where the dataset is fixed, RL generates new rollouts each iteration—the data distribution shifts with the policy.

- **High gradient variance** : reward signals are sparse and noisy; gradients have much higher variance than cross-entropy on curated data.

- **Smaller updates required** : the policy must stay close to the reference model (KL constraint), so learning rates are 10–100 _×_ smaller than SFT.

- **No weight decay** : regularization comes from the KL penalty, not weight decay. Adding WD on top can fight the KL constraint.

- **Shorter warmup** : RL starts from a converged SFT checkpoint—the optimizer state needs minimal warmup.



## **11.15.2 Recommended Hyperparameters by RL Method**

**Table 11.12:** Optimizer settings for RL training phases. All use _β_ 1 = 0 _._ 9, _β_ 2 = 0 _._ 95, _ϵ_ = 10 _[−]_[8] , `max_grad_norm` =1.0, BF16.

|**Method**|**Optimizer**|**LR**|**WD**|**Warmup**|**Schedule**|
|---|---|---|---|---|---|
|DPO|AdamW|5e-7|0.0|50 steps|Constant or Linear|
|PPO (policy)|AdamW|1e-6|0.0|20 steps|Constant|
|PPO (critic)|AdamW|1e-6|0.0|20 steps|Constant|
|GRPO|AdamW|1e-6|0.0|20 steps|Constant|



## **Why Constant Schedule for RL?**

Cosine and linear-decay schedules assume a fixed training horizon and monotonically decreasing loss. RL training has neither: reward may plateau, spike, or oscillate unpredictably. A constant LR (after brief warmup) keeps the optimizer responsive throughout training. If you must decay, use a very gentle linear schedule with a high minimum LR ratio ( _≥_ 0 _._ 5).

## **11.15.3 Beta-2 = 0.95 for RL: Faster Adaptation**

The default Adam _β_ 2 = 0 _._ 999 gives a very long memory for the second moment ( _∼_ 1000-step effective window). In RL training, the loss landscape changes rapidly as the policy evolves—the gradient variance from 1000 steps ago is irrelevant. Using _β_ 2 = 0 _._ 95 shortens the window to _∼_ 20 steps, making the adaptive learning rate respond quickly to changing gradient statistics.

## **When beta2 = 0.95 Hurts**

For very small batch sizes (e.g., batch=1 in online RL), _β_ 2 = 0 _._ 95 can make the second moment estimates too noisy. In this regime, use _β_ 2 = 0 _._ 99 as a compromise, or increase the effective batch size via gradient accumulation.

## **11.15.4 Mixed Precision for RL: FP32 Master Weights Are Critical**

RL training is particularly sensitive to numerical precision:

- Gradients are noisier—small updates must accumulate accurately over many steps

- Learning rates are very small (10 _[−]_[6] –10 _[−]_[7] ), making ∆ _θ ≪ θ_

- BF16 mantissa (7 bits _≈_ 0.8% relative precision) cannot represent updates of magnitude 10 _[−]_[6] relative to weights of magnitude 10[0]

**Always use FP32 master weights for RL training.** BF16-only training (no FP32 copy) reliably causes reward collapse in PPO/GRPO after 100–500 steps.

## **11.15.5 Gradient Clipping is Critical for RL**

In PPO and GRPO, the reward signal can be highly variable, especially early in training. A single bad batch can produce gradients with norm _>_ 100, which would completely destroy the model weights. `max_grad_norm=1.0` is the standard setting. For SFT, clipping is less critical but still recommended.

## **Never Disable Gradient Clipping for RL**

Unlike SFT where gradient norms are typically stable (0.1–1.0 range), RL gradients are spiky because: (1) reward variance propagates through the policy gradient, (2) rare high-reward trajectories create outsized updates, and (3) the KL penalty term can produce large gradients when the policy drifts. A single unclipped step with _∥∇∥ >_ 50 can undo hundreds of training steps.



## **11.15.6 Diagnosing RL Training Instability**

## **Red Flags and Fixes for RL Optimization**

> 🖼 [Figure: image omitted from PDF extraction]

**----- Start of picture text -----**<br>
Symptom Likely Cause and Fix<br>Reward improves then collapses LR too high or KL coefficient too low. Reduce LR by 2–5 × or<br>increase β KL.<br>Gradient norm constantly at clip threshold Updates too aggressive. Reduce LR (clipping means you’re<br>losing gradient direction info every step).<br>KL divergence explodes ( > 15 nats) LR too high. Reduce by 10 × or add adaptive KL penalty.<br>Reward stuck at baseline LR too low, or reward model has low signal. Try 2–5 × higher<br>LR. Check reward model calibration.<br>Loss NaN after 100+ steps FP32 master weights missing, or grad norm overflow. Enable<br>FP32 master weights; verify BF16 mode.<br>**----- End of picture text -----**<br>


## **11.15.7 HuggingFace TRL Configuration for RL**

The TRL library [176] provides production-ready implementations of PPO, DPO, and other RL methods for LLMs.

```
fromtrlimportPPOConfig ,PPOTrainer ,DPOConfig ,DPOTrainer
#---PPOConfiguration---
ppo_config=PPOConfig(
#Optimizer(AdamWwithRL -specificsettings)
learning_rate =1e-6,#10 -100xsmallerthanSFT
#PPO -specific
ppo_epochs =4,#mini -batchupdatesperrollout
mini_batch_size =16,
batch_size =64,#rolloutbatchsize
#Gradientcontrol
max_grad_norm =1.0,
#KLpenalty(replacesweightdecayasregularizer)
init_kl_coef =0.2,#initialKLpenaltycoefficient
adap_kl_ctrl=True ,#adaptiveKLtargeting
target_kl =6.0,#targetKLdivergence
#Mixedprecision
bf16=True ,#BF16compute ,FP32masterweights
)
ppo_trainer=PPOTrainer(
model=model ,
ref_model=ref_model ,
config=ppo_config ,
tokenizer=tokenizer ,
dataset=dataset ,
)
```

```
#---DPOConfiguration---
dpo_config=DPOConfig(
output_dir="./ dpo_output",
#Optimizer
learning_rate =5e-7,#evensmallerthanPPO
optim="adamw_torch",
adam_beta1 =0.9,
adam_beta2 =0.95 ,#shortermemoryforRL
weight_decay =0.0,#noWD--KLprovidesregularization
#Schedule
```



```
lr_scheduler_type =" constant_with_warmup ",
warmup_steps =50,
```

```
#Gradientcontrol
max_grad_norm =1.0,
#DPO -specific
beta =0.1,#KLconstraintstrength
loss_type="sigmoid",#standardDPOloss
#Mixedprecision
bf16=True ,
#Training
num_train_epochs =1,#DPOtypically1epoch
per_device_train_batch_size =4,
gradient_accumulation_steps =8,
```

```
)
```

```
dpo_trainer=DPOTrainer(
model=model ,
ref_model=ref_model ,
args=dpo_config ,
train_dataset=dataset ,
tokenizer=tokenizer ,
)
dpo_trainer.train ()
```

**Listing 11.1:** Complete PPO and DPO optimizer configuration using TRL.

## **11.15.8 MoE Considerations for RL Training**

## **MoE for RLHF**

Mixture-of-Experts (MoE) models [109] are increasingly used in RLHF:

- **Advantage** : 3–4 _×_ more capacity at same compute cost. Better for reward models (more capacity to judge).

- **Challenge** : Expert parallelism requires all-to-all communication (tokens routed across GPUs). This conflicts with pipeline parallelism.

- **GRPO with MoE** : Works well since generation cost is dominated by active params (not total params).

- **LoRA for MoE** : Can apply LoRA to router + shared layers only, or to all experts (expensive).

## **The RL Optimizer Mantra**

For RL fine-tuning: **small LR, no weight decay, constant schedule, FP32 master weights, aggressive clipping** . Let the KL penalty handle regularization—the optimizer’s job is just to follow the policy gradient without overshooting.


## **Chapter 12**

## **LLM Agentic Training**
