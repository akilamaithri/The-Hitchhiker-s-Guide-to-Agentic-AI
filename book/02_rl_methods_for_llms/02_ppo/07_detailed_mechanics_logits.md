---
title: "Detailed Mechanics: Logits and Policy Updates · TRL Implementation · Critical Hyperparameters"
chapter: "PPO — Proximal Policy Optimization"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "129–134"
file_path: "book/02_rl_methods_for_llms/02_ppo/07_detailed_mechanics_logits.md"
tags: []
---
## **5.7 Detailed Mechanics: Logits and Policy Updates**

PPO manages two distinct parameter states in memory, which share the same neural network topology but hold different weight values during optimization:



> 🖼 [Figure: image omitted from PDF extraction]

**Figure 5.1:** PPO end-to-end: from prompt batch through generation, reward scoring, KL computation, advantage estimation, to clipped policy update. The feedback loop shows the updated policy being used for the next generation step.

## **Core Architecture: Two Networks**

1. **The Policy Network (** _πθ_ **):** The active, live network parameterized by weights _θ_ . Continuously updated via backpropagation during optimization.

2. **The Old Policy Network (** _πθ_ **old):** A frozen snapshot parameterized by weights _θ_ old. Acts as a static anchor during a single optimization cycle to prevent the policy from shifting too drastically.

## **5.7.1 Phase 1: Rollout (Data Collection)**

During data collection, the agent interacts with the environment for _T_ steps. At each time-step _t_ :

1. The environment yields the current state/observation _st_ (for LLMs: prompt + tokens generated so far).

2. State _st_ is passed through the current network snapshot ( _θ_ old).

3. The network outputs raw unnormalized values — **logits** _z_ old — a vector of size _|V |_ (vocabulary size 32K–128K).

4. Probabilities are computed via Softmax:

> 🖼 [Figure: image omitted from PDF extraction]

5. An action _at_ (next token) is sampled from _P_ ( _a | st_ ), and the transition tuple _⟨st, at, rt, st_ +1 _⟩_ along with log _πθ_ old( _at | st_ ) is stored in the rollout buffer.

## **Why Store Log-Probabilities?**

Storing log _πθ_ old( _at | st_ ) as a scalar during rollout avoids re-running the frozen network during optimization. This saves one full forward pass per mini-batch — significant for 70B models.

## **5.7.2 Phase 2: Optimization Loop (Mini-Batch Updates)**

Once the rollout buffer is full, PPO runs _K_ epochs (typically 3–10) over mini-batches. For every gradient step, logits are generated for both policies using the stored state _st_ :

**Old Policy Evaluation** (frozen):

> 🖼 [Figure: image omitted from PDF extraction]

_Implementation shortcut: reuse the stored scalar from rollout instead of re-computing._



## **Live Policy Evaluation** (updating):

> 🖼 [Figure: image omitted from PDF extraction]

Because _θ_ updates after every mini-batch gradient step, _z_ new changes continuously throughout the optimization loop, whereas _z_ old remains perfectly static.

## **5.7.3 From Logits to Probability Ratio**

The core PPO ratio measures how much more or less likely an action is under the new policy vs the old:

> 🖼 [Figure: image omitted from PDF extraction]

To avoid catastrophic numerical underflow/overflow from dividing raw probabilities, the calculation is performed in **log-space** :

> 🖼 [Figure: image omitted from PDF extraction]

The ratio is recovered via exponentiation of the difference:

> 🖼 [Figure: image omitted from PDF extraction]

This ratio is injected into the PPO clipping objective:

> 🖼 [Figure: image omitted from PDF extraction]

## **How Clipping Works**

- If _A_[ˆ] _t >_ 0 (good action): ratio is clipped at 1 + _ϵ_ — cannot over-exploit good actions.

- If _A_[ˆ] _t <_ 0 (bad action): ratio is clipped at 1 _− ϵ_ — cannot over-penalize bad actions.

- The min( _·_ ) ensures we always take the more conservative estimate.

Result: monotonic improvement within a trust region — no catastrophic collapses.

## **5.7.4 The PPO Weight Lifecycle**

**Table 5.1:** Evolution of _θ_ and _θ_ old across PPO training phases.

|**Phase**|**Live** _θ_|**Old** _θ_**old**|**Ratio** _rt_(_θ_)|
|---|---|---|---|
|1. Rollout Start|Active copy|Same active copy|Always 1_._0 (by identity)|
|2. Batch Step 1|Computes gradients|Frozen|1_._0 (initial step)|
|3. Batch Step _N_|Modifying (_θ _=_θ_old)|Frozen|Deviates from 1_._0 (e.g., 1_._06, 0_._94)|
|4. Clipping Active|Bounded by _ϵ_|Frozen|Trapped at bound (1_± ϵ_)|
|5. Optimization End|Highly optimized|Discarded|N/A|
|6. Next Cycle|_θ →θ_old|Receives fresh _θ_|Resets back to 1_._0|



## **5.7.5 Continuous Action Spaces Extension**

For continuous action spaces (not typical for LLMs, but important for robotics RL), the network outputs distribution parameters instead of discrete logits:

- Predicted mean vector _µ_



- Predicted standard deviation vector _σ_

Log-probabilities are computed via the Gaussian log-PDF:

> 🖼 [Figure: image omitted from PDF extraction]

The ratio _rt_ ( _θ_ ) = exp(log _πθ −_ log _πθ_ old) is then computed identically and fed into the same clipping objective.

## **5.8 TRL Implementation**

The HuggingFace TRL library [176] provides production-ready implementations of all major RL methods for LLMs.

```
fromtrlimportPPOConfig ,PPOTrainer ,AutoModelForCausalLMWithValueHead
fromtransformersimportAutoTokenizer
frompeftimportLoraConfig
#Modelsetup
model=AutoModelForCausalLMWithValueHead . from_pretrained (
"meta -llama/Llama -3.1 -8B-Instruct",
torch_dtype=torch.bfloat16 ,device_map="auto",
peft_config=LoraConfig(r=64,lora_alpha =16,target_modules =["q_proj","v_proj",
"k_proj","o_proj"])
)
tokenizer=AutoTokenizer. from_pretrained ("meta -llama/Llama -3.1 -8B-Instruct")
#PPOconfigwithallcriticalhyperparameters
ppo_config=PPOConfig(
learning_rate =1.5e-6,#LowLRforstability
batch_size =128,#Promptsperstep
mini_batch_size =16,#Gradientaccumulationunit
ppo_epochs =4,#Epochsperbatch(reusedata)
gamma =1.0,#Nodiscounting(singleturn)
lam =0.95 ,#GAElambda
cliprange =0.2,#PPOepsilon
cliprange_value =0.2,#Valuefunctionclipping
vf_coef =0.1,#Valuelosscoefficient
init_kl_coef =0.05 ,#InitialKLpenalty
target_kl =6.0,#AdaptiveKLtarget
whiten_rewards =True ,#Normalizeadvantages
gradient_accumulation_steps =4,
max_grad_norm =1.0,
)
```

```
ppo_trainer=PPOTrainer(config=ppo_config ,model=model ,tokenizer=tokenizer ,
dataset=prompt_dataset ,data_collator =collator)
```

```
#Trainingloop
forbatchinppo_trainer.dataloader:
#1.Generateresponses
query_tensors=batch["input_ids"]
response_tensors=ppo_trainer.generate(
query_tensors ,max_new_tokens =512 ,temperature =0.7 ,top_p =0.9 ,do_sample=
True
)
#2.Scorewithrewardmodel
texts=[tokenizer.decode(r,skip_special_tokens =True)forrin
response_tensors ]
rewards=[torch.tensor(reward_model .score(q,r))forq,rinzip(batch["query
"],texts)]
#3.PPOupdate(handlesKL ,GAE ,clippinginternally)
```



```
stats=ppo_trainer.step(query_tensors ,response_tensors ,rewards)
#Monitor:stats ["ppo/mean_scores "],stats ["ppo/policy/approx_kl "]
```

## **5.9 Critical Hyperparameters**

|**Parameter**|**Typical**|**Efect of Getting It Wrong**|
|---|---|---|
|`cliprange`|0.2|Too low: no learning. Too high: instability.|
|`init_kl_coef`|0.01–0.1|Too low: reward hacking. Too high: stuck at|
|||SFT.|
|`target_kl`|4–8|Adaptive controller target. Lower = conserva-|
|||tive.|
|`ppo_epochs`|4|Too many: overfts to batch. Too few: wastes|
|||gen compute.|
|`learning_rate`|1_−_5_×_10_−_6|Too high: catastrophic forgetting.|
|`batch_size`|64–256|Larger = smoother gradients, more gen compute.|
|`temperature`|0.7–1.0|Lower: less exploration. Higher: noisier advan-|
|||tages.|




## **Chapter 6**

## **— DPO Direct Preference Optimization**
