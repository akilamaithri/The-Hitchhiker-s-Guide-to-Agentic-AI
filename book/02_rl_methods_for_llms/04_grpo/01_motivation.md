---
title: "Motivation · Algorithm · TRL Implementation · Group Size Analysis · GRPO Variants and Extensions"
chapter: "GRPO — Group Relative Policy Optimization"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "149–166"
file_path: "book/02_rl_methods_for_llms/04_grpo/01_motivation.md"
tags: []
---
## **7.1 Motivation**

PPO’s value model (critic) has three major problems for language:

1. **Memory** : The value head shares the policy backbone (140GB for 70B). Doubles memory if separate.

2. **Accuracy** : Predicting expected reward for a partial sequence is extremely hard. The value function is often wrong _→_ wrong advantages _→_ wrong gradient direction.

3. **Training** : Value head needs many samples to converge. During early RL, it gives noisy predictions that destabilize policy learning.

**GRPO’s key insight** [14]: Instead of learning _V_ ( _s_ ), _estimate_ it empirically from a group of samples. Generate _G_ responses to the same prompt, compute their rewards, and use the group statistics as the baseline.



## **7.2 Algorithm**

1. For each prompt _x_ , sample _G_ completions: _{y_ 1 _, . . . , yG} ∼ πθ_ ( _·|x_ )

2. Score each: _ri_ = _R_ ( _x, yi_ )

> 🖼 [Figure: image omitted from PDF extraction]

4. Apply PPO-style clipped update using these advantages

> 🖼 [Figure: image omitted from PDF extraction]

## **Why Group Normalization Works**

**The group mean approximates** _V_ ( _s_ ): If you sample enough responses to the same prompt, their average reward is a Monte Carlo estimate of the expected reward = value function. **Above mean = good move** : _A_[ˆ] _i >_ 0 means this response is better than average for this prompt. Reinforce it.

**Below mean = bad move** : _A_[ˆ] _i <_ 0 means worse than average. Suppress it. **Normalization** : Dividing by _σG_ ensures advantages are scale-invariant across prompts with different reward ranges.

**DeepSeek-R1 breakthrough** [15]: Pure GRPO with binary correctness rewards ( _r_ = 1 if answer correct, _r_ = 0 otherwise) trained on math/code spontaneously developed chain-of-thought reasoning, self-verification, and error correction — without any explicit instruction to do so.

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 7.1:** GRPO in action: _G_ =5 responses are sampled for a single math prompt. Three are correct ( _r_ =1), two are wrong ( _r_ =0). The group mean _µG_ =0 _._ 6 acts as the baseline; correct responses receive positive advantage (reinforced), wrong ones receive negative advantage (suppressed).

## **7.3 TRL Implementation**

The following shows a minimal working example using HuggingFace TRL.

```
fromtrlimportGRPOConfig ,GRPOTrainer
fromtransformersimportAutoModelForCausalLM ,AutoTokenizer
model=AutoModelForCausalLM . from_pretrained ("Qwen/Qwen2 .5-7B-Instruct",
torch_dtype=torch.bfloat16 ,attn_implementation =" flash_attention_2 ")
tokenizer=AutoTokenizer. from_pretrained ("Qwen/Qwen2 .5-7B-Instruct")
grpo_config=GRPOConfig(
output_dir="./ grpo_output",
num_generations =8,#G=groupsize
temperature =1.0,#Hightempfordiversitywithingroup
max_completion_length =2048 ,#Maxresponselength
beta =0.04 ,#KLpenaltycoefficient
learning_rate =1e-6,
```



```
per_device_train_batch_size =2,#Promptsperdevice(x8gens=16responses)
gradient_accumulation_steps =8,
num_train_epochs =2,
bf16=True ,
gradient_checkpointing =True ,
max_grad_norm =0.5,
logging_steps =10,
#vLLMgenerationforspeed(criticalforGRPOdueto8xgeneration)
use_vllm=True ,
vllm_gpu_memory_utilization =0.7 ,
)
#Rewardfunction:binarycorrectnessformath
defreward_fn(completions ,prompts ,** kwargs):
"""Returnlistoffloats:1.0ifcorrect ,0.0ifwrong."""
rewards=[]
forcompletion ,promptinzip(completions ,prompts):
answer=extract_answer (completion)
expected=get_ground_truth (prompt)
rewards.append (1.0ifanswer==expectedelse0.0)
returnrewards
#Cancombinemultiplerewardfunctions!
defformat_reward_fn (completions ,** kwargs):
"""BonusforusingproperLaTeXformatting."""
return[0.5if"\\ boxed{"incelse0.0forcincompletions]
trainer=GRPOTrainer(
model=model ,
args=grpo_config ,
reward_funcs =[ reward_fn ,format_reward_fn ],#Multi -objective!
train_dataset=math_dataset ,
tokenizer=tokenizer ,
)
trainer.train ()
```

## **7.4 Group Size Analysis**

|_G_|**Signal Quality**|**Compute**|**When to Use**|
|---|---|---|---|
|2|Very noisy (coin fip)|Low|Never recommended — too noisy for|
||||stable learning|
|4|Moderate|Moderate|Quick experiments, easy tasks (pass|
||||rate _>_ 50%)|
|8|Good (standard)|High|Default.<br>Good balance for most|
||||tasks|
|16|Excellent|Very high|Hard tasks (pass rate _<_ 20%), need|
||||many attempts to get positives|
|32|Near-perfect|Extreme|Only if you have massive compute|
||||and very hard task|



## **Critical: Group Must Contain Both Successes and Failures**

If all _G_ responses are correct ( _ri_ = 1 _∀i_ ): all advantages = 0, no learning signal!

If all wrong: same problem. The prompt’s difficulty must match model’s capability.

**Goldilocks rule** : Filter prompts to 20–80% pass rate for current model. Re-filter every 500 steps as model improves.



## **7.5 GRPO Variants and Extensions**

## **7.5.1 Diversity in GRPO Groups**

## **Mode Collapse in RL Training**

Without diversity pressure, RL-trained LLMs collapse to a narrow set of high-reward responses:

- The model learns one “template” answer for each question type

- Entropy drops rapidly; the model becomes deterministic

- Reward hacking becomes easier (narrow outputs are easier to exploit)

- Generalization suffers: the model memorizes reward patterns, not reasoning

The KL penalty _βD_ KL[ _πθ∥π_ ref] is the primary diversity mechanism, but it’s not sufficient alone.

## **GRPO Group Diversity**

GRPO generates _N_ responses per prompt and uses within-group ranking. Diversity within the group is critical:

- **High temperature** ( _τ_ = 0 _._ 8–1 _._ 0): Ensures varied responses for meaningful comparison

- **Large** _N_ (8–16): More samples = more likely to include both good and bad approaches

- **DAPO’s “No Repeat” penalty** : Rejects duplicate responses within a group to force exploration

- If all _N_ responses are identical: advantage is zero, no learning signal

- If responses are too diverse (random): reward signal is noisy, slow learning

**Sweet spot** : Temperature that gives distinct approaches while staying on-topic.

**Table 7.1:** Diversity-promoting methods for RL training.

|**Method**|**How It Promotes Diversity**|
|---|---|
|Entropy bonus|Add _αH_(_πθ_) to the reward. Directly penalizes low-entropy (deter-|
||ministic) policies.|
|KL penalty|_−βD_KL[_πθ∥π_ref] prevents collapse toward a single mode.|
|Rejection sampling|Generate many candidates, keep top-_k_ by reward. Naturally selects|
||for diverse high-quality responses.|
|Best-of-N|At inference: generate _N_ responses, score all, return the best.|
||Diversity comes from sampling.|
|DPO with diverse pairs|Train on pairs where chosen/rejected difer in _approach_, not just|
||quality.|
|Multi-reward|Use multiple reward models (safety, helpfulness, code quality).|
||Prevents collapsing to one dimension.|



## **Diversity vs. Quality Tradeoff**

More diversity is not always better:

- Too much diversity (high entropy) = random, unhelpful responses

- Too little diversity (low entropy) = repetitive, reward-hacked responses

- **Monitor** : Track response entropy, unique n-gram ratio, and reward distribution width during training. If all three are dropping simultaneously, you have a collapse problem.



## **Verbalized Sampling for RL Data Collection**

Post-training alignment (RLHF, DPO) often reduces output diversity due to _typicality bias_ : human annotators systematically prefer familiar, “typical” text over novel alternatives. This mode collapse is a data-level phenomenon, not purely algorithmic.

Verbalized Sampling (VS) [111] is a training-free prompting strategy that circumvents this collapse by asking the model to **explicitly verbalize a probability distribution** over multiple responses in a single generation.

## **Verbalized Sampling – Core Idea**

Instead of sampling a single response (which collapses to the mode), prompt the model to output _multiple candidate responses along with their probabilities_ :

`“Generate 5 jokes about coffee and their corresponding probabilities.”` The model produces a list like:

1. Joke A (probability: 0.35)

2. Joke B (probability: 0.25)

3. Joke C (probability: 0.20)

4. Joke D (probability: 0.12)

5. Joke E (probability: 0.08)

Then sample from this verbalized distribution. Because the model explicitly represents the full distribution (not just the argmax), lower-probability but creative/diverse responses become accessible.

```
#VerbalizedSampling:promptmodeltooutputdistribution
defverbalized_sample (model ,tokenizer ,task ,n=5):
prompt=(
f"{task }\n\n"
f"Generate{n}differentresponsesandassignaprobability"
f"toeach(probabilitiesshouldsumto1.0)."
f"Format:[response](probability:X.XX)"
)
output=model.generate(
tokenizer(prompt ,return_tensors ="pt").input_ids ,
max_new_tokens =1024 ,
temperature =0.7,
do_sample=True ,
)
#Parseresponsesandprobabilitiesfromoutput
responses ,probs=parse_verbalized_distribution (
tokenizer.decode(output [0])
)
#Samplefromtheverbalizeddistribution
importrandom
chosen=random.choices(responses ,weights=probs ,k=1) [0]
returnchosen
```

## **Why Verbalized Sampling Works**

- **Bypasses mode collapse** : Standard sampling from aligned models heavily concentrates on one or two “safe” responses. VS forces the model to articulate alternatives it _knows_ but wouldn’t normally surface.

- **Diversity is semantic** : Unlike temperature scaling (lexical noise), VS produces genuinely different approaches—the model reasons about distinct options.

- **Scales with capability** : More capable models produce better-calibrated verbalized



distributions—they benefit _more_ from VS (1.6–2.1 _×_ diversity gain in creative writing).

- **Training-free** : No fine-tuning or modified decoding; works with any instruction-following model at inference time.

- **For GRPO** : Use VS to generate the _G_ response candidates per prompt—ensures the group contains semantically diverse approaches rather than surface-level variations.

Before diving into the extensions, let us briefly recap the base GRPO algorithm established in the previous sections. The core mechanism—sampling a group of completions, normalizing their rewards, and applying a clipped policy gradient—is elegant in its simplicity. However, practitioners quickly discovered specific failure modes: pretraining bias diluting gradients (Dr. GRPO), symmetric clipping limiting exploration (DAPO), wasteful large group sizes (2-GRPO), and reward-scale imbalance in multi-objective settings (GDPO). The following sections address each of these in turn.

## **GRPO Baseline Recap**

Given a prompt _q_ , sample _G_ completions _{o_ 1 _, . . . , oG}_ from the current policy _πθ_ . Compute rewards _{r_ 1 _, . . . , rG}_ and normalise:

> 🖼 [Figure: image omitted from PDF extraction]

**----- Start of picture text -----**<br>
�<br>ˆ G � 1 G<br>Ai = [r][i][ −] [µ][r] µr = [1] � ri, σr = � �( ri − µr ) [2] .<br>σr  +  ϵ [,] G i =1 � G i =1<br>The clipped surrogate loss (per token) is:<br>G |oi|<br>1<br>L GRPO =  − G [1] � i =1 |oi| � t =1 min� ρi,t A [ˆ] i, clip( ρi,t,  1 −ϵ,  1+ ϵ ) A [ˆ] i � ,<br>where ρi,t =  πθ ( oi,t|q, oi,<t )  / π old( oi,t|q, oi,<t ).<br>**----- End of picture text -----**<br>


## **– 7.5.2 DAPO Dynamic Adaptive Policy Optimization**

## **Why DAPO?**

Base GRPO uses _symmetric_ clipping: the policy is equally constrained whether it wants to increase or decrease the probability of a token. But exploration and exploitation have different risk profiles. Increasing the probability of a good token is generally safe; suppressing a token that happened to appear in a bad completion can be catastrophically wrong if the token itself is neutral. DAPO [184] introduces five targeted fixes that together substantially improve training stability and final performance.

## **Component 1 – Asymmetric Clipping (Clip-Higher)**

Standard PPO/GRPO clips the importance ratio symmetrically at [1 _− ϵ,_ 1 + _ϵ_ ]. DAPO replaces this with an asymmetric band:

> 🖼 [Figure: image omitted from PDF extraction]

where _ϵ_ high _> ϵ_ (typical values: _ϵ_ = 0 _._ 2, _ϵ_ high = 0 _._ 28). When the advantage is positive the policy is allowed to move further toward the good token; when the advantage is negative the usual conservative clipping applies to avoid over-suppression.

## **Component 2 – Token-Level Loss Aggregation**

Base GRPO divides the loss by the _number of sequences G_ . DAPO divides by the _total number of tokens_ across all sequences:



> 🖼 [Figure: image omitted from PDF extraction]

This prevents long completions from dominating the gradient signal simply because they contain more tokens.

## **Component 3 – Overlong Filtering**

When a completion is truncated (no EOS token within the maximum length budget), it provides _misleading_ signal: the model is penalised for tokens that were generated correctly but happened to appear before the truncation boundary. DAPO masks these completions entirely:

> 🖼 [Figure: image omitted from PDF extraction]

## **Component 4 – Soft Overlong Punishment**

Rather than a hard mask, a softer variant applies a length penalty that grows smoothly as completions approach the maximum length _L_ max:

> 🖼 [Figure: image omitted from PDF extraction]

where _L_ cache is a “safe” length threshold.

## **Component 5 – Dynamic Sampling**

DAPO re-samples prompts whose entire group of completions receives the same reward (all correct or all incorrect), because such groups contribute zero gradient after normalisation. This keeps the effective batch size stable throughout training.

## **DAPO in TRL**

```
fromtrlimportGRPOConfig ,GRPOTrainer
config=GRPOConfig(
#Asymmetricclipping
epsilon =0.2,
epsilon_high =0.28 ,#Clip -Higher
#Token -levelloss
loss_type="dapo",#enablestoken -levelaggregation
#Overlongfiltering
mask_truncated_completions =True ,
#Generationbudget
max_completion_length =1024 ,
num_generations =8,
#Note:DAPOlossinternallyhandleszero -variancegroupfiltering
)
trainer=GRPOTrainer(
model=model ,
reward_funcs =[ reward_fn],
args=config ,
train_dataset=dataset ,
)
trainer.train ()
```

## **When to Use DAPO**

• Long-form reasoning tasks where completions frequently hit the length limit.



- Any setting where you observe reward variance collapsing mid-training.

- When base GRPO shows instability (loss spikes, entropy collapse).

- Recommended as a _drop-in improvement_ over base GRPO for most tasks.

## **– 7.5.3 GSPO Group Sequence Policy Optimization**

## **The Off-Policy Problem**

GRPO clips importance ratios _per token_ . But a sequence of 500 tokens can have a product of per-token ratios that is astronomically large or small, even if each individual ratio is within [1 _− ϵ,_ 1 + _ϵ_ ]. When training for multiple gradient steps on the same batch (off-policy), this mismatch grows rapidly and the clipping bound becomes meaningless at the sequence level.

GSPO [185] defines a _sequence-level_ importance weight as the geometric mean of per-token ratios, which equals the _|oi|_ -th root of the full sequence probability ratio:

> 🖼 [Figure: image omitted from PDF extraction]

This is the _length-normalised_ sequence probability ratio. The GSPO loss clips this single scalar per sequence:

> 🖼 [Figure: image omitted from PDF extraction]

## **GSPO vs GRPO Clipping**

- **GRPO** : clips each of the _|oi|_ per-token ratios independently. A sequence can have all ratios within bounds yet have a product ratio of 10[50] .

- **GSPO** : clips the geometric mean once per sequence. Guarantees the _sequence-level_ policy shift is bounded.

- GSPO is theoretically correct for off-policy IS; GRPO is an approximation.

## **GSPO in TRL**

```
fromtrlimportGRPOConfig ,GRPOTrainer
config=GRPOConfig(
#Sequence -levelimportancesampling
importance_sampling_level ="sequence",#GSPOmode
#Off -policy:reuseeachbatchformultiplegradientsteps
steps_per_generation =4,
num_generations =8,
epsilon =0.2,
)
trainer=GRPOTrainer(
model=model ,
reward_funcs =[ reward_fn],
args=config ,
train_dataset=dataset ,
)
```

## **When to Use GSPO**

GSPO is most beneficial when `steps_per_generation > 1` (off-policy training). For purely on-policy training (steps_per_generation = 1) the difference from GRPO is negligible. Off-policy



training can dramatically reduce generation cost (the most expensive step), making GSPO + off-policy a strong efficiency choice.

## **– 7.5.4 Dr. GRPO Debiased Reward GRPO**

## **The Pretraining Bias Problem**

Standard GRPO normalises advantages within a group, but the _pretraining distribution_ introduces a systematic bias: tokens that are common in pretraining data receive large gradients even when they carry no task-relevant information. Dr. GRPO [186] identifies and corrects this bias, focusing gradient signal on _informative_ tokens.

Dr. GRPO modifies the per-token gradient weight to account for the token’s marginal contribution to the reward signal. Tokens that the model already assigns high probability to (regardless of the reward) are down-weighted:

> 🖼 [Figure: image omitted from PDF extraction]

where _π_ ref is the reference (pretrained) model. This is a form of _token efficiency_ : the gradient is concentrated on tokens where the policy genuinely needs to change.

## **Dr. GRPO in TRL**

```
fromtrlimportGRPOConfig ,GRPOTrainer
config=GRPOConfig(
loss_type="dr_grpo",
num_generations =8,
beta =0.04 ,#KLpenaltycoefficient
)
trainer=GRPOTrainer(
model=model ,
ref_model=ref_model ,#requiredfortokenweighting
reward_funcs =[ reward_fn],
args=config ,
train_dataset=dataset ,
)
```

## **When to Use Dr. GRPO**

- When training on tasks with a large vocabulary mismatch between pretraining and RL.

- When you observe that common filler tokens dominate the gradient.

- Pairs well with a reference model that is close to the initial policy.

## **– 7.5.5 2-GRPO Minimal Two-Rollout GRPO**

## **“It Takes Two” Insight**

The “It Takes Two” paper [187] demonstrates empirically and theoretically that GRPO with _G_ = 2 (just two completions per prompt) matches or exceeds GRPO with _G_ = 16 on most reasoning benchmarks. This is surprising – why would fewer samples be sufficient?

The key insight is that GRPO’s effectiveness does _not_ primarily come from accurate advantage estimation (which requires large _G_ ). Instead, it comes from an implicit _contrastive objective_ that is structurally similar to DPO:

> 🖼 [Figure: image omitted from PDF extraction]



where _o_[+] is the higher-reward completion and _o[−]_ the lower-reward one. With _G_ = 2, this contrastive structure is explicit. With _G_ = 16, the same signal is present but diluted by redundant pairs.

## **Compute Savings from 2-GRPO**

## • _G_ = 2 vs _G_ = 16: **8** _×_ **less generation compute** .

- Generation is typically the bottleneck (60–80% of wall-clock time).

- Total training speedup: approximately 4–6 _×_ end-to-end.

- No accuracy loss on GSM8K, MATH, and code benchmarks.

## **2-GRPO in TRL**

```
fromtrlimportGRPOConfig ,GRPOTrainer
config=GRPOConfig(
num_generations =2,#Thekeychange--justtworollouts
loss_type="grpo",#StandardGRPOlossisfine
epsilon =0.2,
#WithG=2,batchsizemustbeatleast2*num_prompts_per_step
per_device_train_batch_size =2,
)
trainer=GRPOTrainer(
model=model ,
reward_funcs =[ reward_fn],
args=config ,
train_dataset=dataset ,
)
```

## **Caveats of 2-GRPO**

With _G_ = 2, advantage normalisation is over only two values, so the normalised advantages are always _{_ +1 _, −_ 1 _}_ (or _{_ 0 _,_ 0 _}_ if rewards are equal). This means the gradient magnitude is fixed regardless of the reward gap. For tasks where the _magnitude_ of the reward difference matters (e.g., partial credit), larger _G_ may still be beneficial.

## **– 7.5.6 SAPO Soft Adaptive Policy Optimization**

## **The Brittleness of Hard Clipping**

PPO-style clipping creates a discontinuous gradient: the gradient is zero outside the clip band and non-zero inside. This “cliff edge” can cause instability near the boundary and makes the trust region sensitive to the choice of _ϵ_ . SAPO [188] replaces the hard clip with a smooth, temperature-controlled gate function.

SAPO replaces the min( _ρA,_ clip( _ρ, ·_ ) _A_ ) objective with a smooth surrogate:

> 🖼 [Figure: image omitted from PDF extraction]

where _σ_ is the sigmoid function and _τ_ + _, τ−_ are asymmetric temperature parameters. A higher temperature produces a softer gate (more exploration); a lower temperature approaches hard clipping.

## **SAPO Temperature Intuition**

- _τ_ + = 1 _._ 0: moderate gate for positive advantages (allow exploration).

- _τ−_ = 1 _._ 05: slightly softer gate for negative advantages (avoid over-suppression).



- As _τ →_ 0: recovers hard PPO clipping.

- As _τ →∞_ : recovers unclipped policy gradient.

**SAPO in TRL** **`from`** `trl` **`import`** `GRPOConfig , GRPOTrainer config = GRPOConfig( loss_type= "sapo" , sapo_temperature_pos =1.0, # tau_+ for positive advantages sapo_temperature_neg =1.05 , # tau_ - for negative advantages num_generations =8, ) trainer = GRPOTrainer( model=model , reward_funcs =[ reward_fn], args=config , train_dataset=dataset , )`

## **– 7.5.7 TIS and MIS Truncated and Masked Importance Sampling**

## **The Silent vLLM Probability Mismatch**

When using vLLM for fast generation, the log-probabilities returned by vLLM differ from those computed during the training forward pass [189]. This is _not_ a bug – it arises from different CUDA kernels, different floating-point precision, and different attention implementations (e.g., FlashAttention vs PagedAttention). The mismatch silently breaks the on-policy assumption: the “old policy” probabilities used to compute importance ratios are wrong, leading to biased gradient estimates.

## **Truncated Importance Sampling (TIS)**

TIS corrects the bias by multiplying the gradient by a truncated correction factor:

> 🖼 [Figure: image omitted from PDF extraction]

where _π_ train is the probability from the training forward pass and _π_ vllm is the probability reported by vLLM. The truncation at _C_ prevents extreme corrections from destabilising training.

## **Masked Importance Sampling (MIS)**

MIS takes a harder approach: it zeros out the gradient for any sequence where the correction ratio exceeds a threshold _C_ :

> 🖼 [Figure: image omitted from PDF extraction]

This is more conservative but avoids the risk of large (even truncated) correction weights.

## **Sequence-Level vs Token-Level IS**

Both TIS and MIS can be applied at the token level or the sequence level:

- **Sequence-level** : compute the ratio as the geometric mean over all tokens (as in GSPO). Theoretically correct but higher variance.



- **Token-level** : compute a separate ratio for each token. Biased (the product of per-token corrections is not the sequence correction) but lower variance.

## **TIS and MIS in TRL**

```
fromtrlimportGRPOConfig ,GRPOTrainer
#TruncatedIScorrectionforvLLMprobabilitymismatch
config_tis=GRPOConfig(
use_vllm=True ,
vllm_importance_sampling_correction =True ,
vllm_importance_sampling_mode =" sequence_truncate ",#TIS
vllm_importance_sampling_cap =5.0 ,#Cthreshold
)
#MaskedIScorrection
config_mis=GRPOConfig(
use_vllm=True ,
vllm_importance_sampling_correction =True ,
vllm_importance_sampling_mode =" sequence_mask ",#MIS
vllm_importance_sampling_cap =3.0 ,
)
```

## **When to Use TIS/MIS**

- **Always** consider enabling when using vLLM for generation.

- TIS is preferred when the mismatch is small (same model, different precision).

- MIS is preferred when the mismatch is large or unpredictable.

- Sequence-level IS is theoretically preferred; token-level is a practical compromise.

## **– 7.5.8 VESPO Variational Sequence-Level Soft Policy Optimization**

## **Principled Reward Reshaping**

Most GRPO variants modify the clipping mechanism heuristically. VESPO derives a principled reward-reshaping kernel from a variational inference framework, treating policy optimisation as approximate posterior inference. VESPO [190] derives a resulting kernel that is smooth, asymmetric, and naturally handles staleness in asynchronous or off-policy training.

VESPO derives a weighting function _W_ ( _τ_ ) for each trajectory _τ_ from the variational objective. The final gradient weight takes the form:

> 🖼 [Figure: image omitted from PDF extraction]

where _W_ ( _τ_ ) = _πθ_ ( _τ_ ) _/π_ old( _τ_ ) is the sequence-level importance weight, _k_ controls the sharpness of the weighting, and _λ_ controls the exponential decay for stale (low-weight) trajectories. This kernel:

- Is smooth everywhere (no discontinuous gradient at clip boundaries).

- Naturally down-weights stale trajectories ( _W ≪_ 1) via the exponential term.

- Is asymmetric: high-weight trajectories ( _W >_ 1) are treated differently from low-weight ones.

## **VESPO in TRL**

```
fromtrlimportGRPOConfig ,GRPOTrainer
```

```
config=GRPOConfig(
loss_type="vespo",
```



```
vespo_k_pos =2.0,#sharpnessexponent(positiveadvantages)
vespo_lambda_pos =3.0,#stalenessdecay(positiveadvantages)
num_generations =8,
steps_per_generation =2,#off -policy;VESPOhandlesstaleness
)
trainer=GRPOTrainer(
model=model ,
reward_funcs =[ reward_fn],
args=config ,
train_dataset=dataset ,
)
```

## **– 7.5.9 DPPO Direct Policy Divergence Policy Optimization**

## **The Problem with Ratio Clipping**

PPO’s ratio clipping is a proxy for constraining the KL divergence between old and new policy. But the proxy is imperfect: clipping over-penalises low-probability tokens (where a small absolute change in probability corresponds to a large ratio change) and under-penalises high-probability tokens (where a large absolute change corresponds to a small ratio change). DPPO [191] replaces ratio clipping with _direct divergence estimates_ .

DPPO computes the trust region constraint directly using either Total Variation (TV) or KL divergence between the old and new policy distributions:

ˆ _L_ DPPO = _−_ E _A · πθ_ ( _o|q_ ) _·_ **1** [ _D_ ( _πθ∥π_ old) _≤ δ_ ] _,_ � �

where _D_ is the chosen divergence measure. In practice, DPPO approximates this with token-level binary or top- _k_ masks:

- **binary_tv** : mask tokens where _|πθ − π_ old _| > δ_ .

- **binary_kl** : mask tokens where _πθ_ log( _πθ/π_ old) _> δ_ .

- **topk_tv** : keep only the top- _k_ tokens by TV contribution.

- **topk_kl** : keep only the top- _k_ tokens by KL contribution.

## **DPPO – Conceptual Implementation**

DPPO is not yet available as a built-in TRL trainer. A custom implementation would use GRPOTrainer with a modified loss that clips based on distributional divergence (TV or KL) rather than the standard probability ratio:

```
#Pseudocode:DPPOrequiresacustomtrainersubclass
fromtrlimportGRPOConfig ,GRPOTrainer
config=GRPOConfig(
num_generations =8,
beta =0.04 ,
)
#Overridethelosscomputationtousedistributionalclipping:
#clipwhenTV(pi_new||pi_old)>delta ,ratherthanwhen
#pi_new/pi_oldexceeds[1-eps ,1+eps]
```

## **DPPO is Research-Stage**

DPPO is a recent research contribution and is not yet integrated into mainstream RL libraries. It is most useful when you observe that standard ratio clipping is failing (e.g., on tasks with highly skewed token probability distributions).



## **7.5.10 ScaleRL and CISPO**

## **Scaling Laws for RL**

The ScaleRL paper [192] conducts a systematic study of what makes RL training for LLMs scale effectively. The key finding is that two modifications – batch-level reward scaling and DAPO-style token-level loss – together unlock strong performance at scale, while neither alone is sufficient. CISPO (Clipped IS Policy Optimization) is the resulting algorithm.

## **Batch-Level Reward Scaling**

Standard GRPO normalises rewards within a group of _G_ completions for a single prompt. CISPO normalises rewards across the _entire batch_ :

> 🖼 [Figure: image omitted from PDF extraction]

where _µ_ batch and _σ_ batch are computed over all rewards in the current training batch. This provides a more stable baseline and prevents any single prompt from dominating the gradient.

## **CISPO Loss**

CISPO combines batch-level scaling with DAPO’s token-level loss aggregation and asymmetric clipping:

> 🖼 [Figure: image omitted from PDF extraction]

where _mi,t_ is the overlong-filtering mask.

## **CISPO in TRL**

```
fromtrlimportGRPOConfig ,GRPOTrainer
config=GRPOConfig(
loss_type="cispo",
scale_rewards="batch",#batch -levelrewardnormalisation
mask_truncated_completions =True ,
epsilon =0.2,
epsilon_high =5.0,#epsilon_maxforCISPO(ScaleRLpaper)
num_generations =8,
)
trainer=GRPOTrainer(
model=model ,
reward_funcs =[ reward_fn],
args=config ,
train_dataset=dataset ,
)
```

## **ScaleRL Key Findings**

1. Batch-level reward scaling alone: modest improvement.

2. Token-level loss alone: modest improvement.

3. Both together: **synergistic** – significantly better than either alone.

4. Larger batch sizes benefit more from batch-level scaling.

5. CISPO is the recommended default for large-scale RL training.



## **– 7.5.11 GDPO Group Reward-Decoupled Policy Optimization**

## **The Multi-Reward Collapse Problem**

In multi-objective RL (e.g., optimising for both correctness and format), standard GRPO normalises the _combined_ reward. If one reward has much higher variance than another, it dominates the normalised advantage, effectively ignoring the other reward. This is _advantage collapse_ : the lowvariance reward contributes near-zero gradient. GDPO [193] normalises each reward _independently_ before aggregating.

The core mechanism normalises each reward _independently_ before aggregating:

> 🖼 [Figure: image omitted from PDF extraction]

where _rn_[(] _[i]_[)] is the _n_ -th reward for completion _i_ , _µn_ and _σn_ are the mean and standard deviation of reward _n_ within the group, and _wn_ are user-specified weights.

## **GDPO vs Standard Multi-Reward GRPO**

• **Standard** : _A_[ˆ][(] _[i]_[)] = � _n[w][n] σ[r]_ combined _n_[(] _[i]_[)] _[−][µ]_ combined . High-variance rewards dominate.

- **GDPO** : normalise each reward separately, then combine. Each reward contributes proportionally to its weight _wn_ .

- GDPO is essential when rewards have very different scales or variances.

## **GDPO in TRL**

```
fromtrlimportGRPOConfig ,GRPOTrainer
config=GRPOConfig(
multi_objective_aggregation =" normalize_then_sum ",
reward_weights =[1.0 ,0.5],#weightsfor[correctness ,format]
num_generations =8,
)
defcorrectness_reward (completions ,** kwargs):
return[1.0ifis_correct(c)else0.0forcincompletions]
defformat_reward(completions ,** kwargs):
return[0.1ifhas_good_format (c)else0.0forcincompletions]
trainer=GRPOTrainer(
model=model ,
reward_funcs =[ correctness_reward ,format_reward ],
args=config ,
train_dataset=dataset ,
)
```

## **– 7.5.12 GOPO Group Ordinal Policy Optimization**

GOPO [194] starts from a simple observation: reward models are trained with pairwise comparisons (“is A better than B?”), so only the **rank order** of their outputs is trustworthy—the raw numeric scores carry no inherent meaning. Yet GRPO feeds those raw magnitudes directly into the advantage calculation. For tasks with non-verifiable rewards—summarization, open-ended chat, instruction following—this mismatch introduces noise, because a gap of 0.6 reward points might reflect genuine quality in one region of the output space and mean nothing in another.

**Key Insight** : Discard reward magnitudes entirely. Use only the **ordinal ranking** of rewards within a group.

**Algorithm** : Given a group of _N_ responses _{o_ 1 _, . . . , oN }_ with rewards _{r_ 1 _, . . . , rN }_ :



1. Rank responses by reward: assign rank rank( _oi_ ) _∈{_ 1 _, . . . , N }_ (1 = worst, _N_ = best).

2. Replace raw advantages with rank-based scores:

|ˆ_A_GOPO<br>_i_<br>=_f_<br>�|rank(_oi_)<br>_N_<br>�|(7.2)|
|---|---|---|



where _f_ is a monotonic transformation (e.g., linear mapping to [ _−_ 1 _,_ 1] or quantile normalization).

3. Apply PPO-style clipped objective using rank-based advantages.

## **Comparison with GRPO** :

|**Comparison with GRPO**|:||
|---|---|---|
|**Aspect**|**GRPO**|**GOPO**|
|Advantage signal|ˆ_Ai_ = (_ri −µ_)_/σ_ (uses magni-|ˆ_Ai_ =_f_(rank_i/N_) (uses ordinal rank only)|
||tudes)||
|Sensitivity to reward scale|High — miscalibrated RM|None — invariant to monotonic reward transfor-|
||scores distort advantages|mations|
|Best for|Verifable<br>rewards<br>(binary,|Non-verifable rewards (RM-based, noisy magni-|
||well-calibrated)|tudes)|



**Empirical gains** (over GRPO on non-verifiable tasks):

- Reward curves (both training and held-out) sit above GRPO throughout optimization

- Win-rates judged by a separate LLM evaluator improve at most training checkpoints

- Convergence is markedly faster—matching GRPO’s final quality with fewer gradient steps

- The advantage grows as the reward model becomes noisier or more poorly calibrated

## **When to Use GOPO vs. GRPO**

- **Use GRPO** : When rewards are verifiable and exact (math correctness, code tests pass/fail, binary signals). Magnitudes carry meaningful information.

- **Use GOPO** : When rewards come from a learned reward model on subjective tasks (helpfulness, style, safety). The RM’s relative ordering is trustworthy but its absolute scores are arbitrary.


## **Chapter 8**

## **Preference Optimization Variants**

This chapter covers the family of methods that extend or replace DPO with different objectives, data assumptions, or architectural trade-offs. Each addresses a specific limitation of standard offline DPO: distribution shift (Online DPO), the need for paired data (KTO), overfitting to noisy labels (IPO), reference model memory cost (ORPO), or training complexity (Best-of-N).
