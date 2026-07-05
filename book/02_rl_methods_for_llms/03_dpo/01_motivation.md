---
title: "Motivation · Mathematical Derivation · Gradient Analysis · TRL Implementation · How DPO Works: Full Mechanics"
chapter: "DPO — Direct Preference Optimization"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "134–139"
file_path: "book/02_rl_methods_for_llms/03_dpo/01_motivation.md"
tags: []
---
## **6.1 Motivation**

PPO requires 4 models in memory (policy, reference, reward model, value head), complex RL infrastructure, and is notoriously unstable. DPO [10] asks: _can we skip the RL and learn directly from preferences?_

**Key insight** : The optimal policy under the RLHF objective (reward maximization + KL penalty) has a **closed-form solution** . We can derive a supervised loss that implicitly optimizes the same objective.

## **6.2 Mathematical Derivation**

**Step 1** : RLHF objective: max _π_ E _x,y∼π_ [ _r_ ( _x, y_ )] _− βD_ KL[ _π∥π_ ref]

1 _r_ ( _x,y_ ) **Step 2** : The optimal solution is: _π[∗]_ ( _y|x_ ) = _Z_ ( _x_ ) _[π]_[ref][(] _[y][|][x]_[) exp] � _β_ � **Step 3** : Rearrange to express reward in terms of policy: _r_ ( _x, y_ ) = _β_ log _π[π]_ ref _[∗]_[(] ( _[y] y[|] |[x] x_[)] )[+] _[ β]_[ log] _[ Z]_[(] _[x]_[)]

**Step 4** : Substitute into Bradley-Terry preference model _P_ ( _yw ≻ yl_ ) = _σ_ ( _r_ ( _yw_ ) _− r_ ( _yl_ )). The _Z_ ( _x_ ) cancels!

> 🖼 [Figure: image omitted from PDF extraction]

## **What DPO Actually Does**

Define the **implicit reward** as _r_ ˆ( _x, y_ ) = _β_ log _π[π]_ ref _[θ]_[(] ( _[y] y[|][x] |x_[)] )[.] DPO minimizes the cross-entropy loss where the “label” is: chosen should have higher implicit reward than rejected. The margin is controlled by _β_ :

- Large _β_ : need large margin _→_ policy moves aggressively _→_ risk forgetting

- Small _β_ : small margin suffices _→_ policy stays close to reference _→_ conservative

The reference model acts as a regularizer: the policy must “justify” any deviation from it by showing preference alignment.

## **6.3 Gradient Analysis**

The DPO gradient decomposes as:

> 🖼 [Figure: image omitted from PDF extraction]



**Interpretation** : The gradient increases probability of chosen and decreases rejected. The weight is largest when the model currently prefers the wrong answer — it focuses learning on “confusing” pairs.

## **Concrete DPO Example**

**Prompt** : “Explain quantum entanglement to a 10-year-old.” **Chosen** ( _yw_ ): “Imagine you have two magic coins. When you flip one and it’s heads, the other one instantly becomes tails, no matter how far apart they are!”

log _πθ_ ( _yw|x_ ) = _−_ 15 _._ 3, log _π_ ref( _yw|x_ ) = _−_ 16 _._ 1 **Rejected** ( _yl_ ): “Quantum entanglement is a phenomenon where two particles become correlated such that the quantum state of one particle cannot be described independently.”

log _πθ_ ( _yl|x_ ) = _−_ 12 _._ 8, log _π_ ref( _yl|x_ ) = _−_ 12 _._ 5 ˆ ˆ **Implicit rewards** : _rw_ = 0 _._ 1 _×_ (( _−_ 15 _._ 3) _−_ ( _−_ 16 _._ 1)) = 0 _._ 08, _rl_ = 0 _._ 1 _×_ (( _−_ 12 _._ 8) _−_ ( _−_ 12 _._ 5)) = _−_ 0 _._ 03 **Loss input** : _σ_ (0 _._ 08 _−_ ( _−_ 0 _._ 03)) = _σ_ (0 _._ 11) = 0 _._ 527 **Loss** : _−_ log(0 _._ 527) = 0 _._ 64 — The model barely prefers the chosen. Gradient will push hard. After training: chosen probability increases, rejected decreases, until margin stabilizes around 1 _/_ (2 _β_ ).

## **6.4 TRL Implementation**

The following shows a minimal working example using HuggingFace TRL.

```
fromtrlimportDPOConfig ,DPOTrainer
fromtransformersimportAutoModelForCausalLM ,AutoTokenizer
frompeftimportLoraConfig
fromdatasetsimportload_dataset
```

```
model=AutoModelForCausalLM . from_pretrained ("meta -llama/Llama -3.1 -8B-Instruct",
torch_dtype=torch.bfloat16 ,attn_implementation =" flash_attention_2 ")
tokenizer=AutoTokenizer. from_pretrained ("meta -llama/Llama -3.1 -8B-Instruct")
```

```
#Datasetformat:{" prompt ":str ,"chosen ":str ,"rejected ":str}
dataset=load_dataset("argilla/ultrafeedback -binarized -preferences")
lora_config=LoraConfig(r=64,lora_alpha =16,lora_dropout =0.05 ,
"
target_modules =["q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj",
down_proj"])
dpo_config=DPOConfig(
output_dir="./ dpo_output",
beta =0.1,#KLregularizationstrength
learning_rate =5e-7,#VerylowLRforstability
loss_type="sigmoid",#StandardDPOloss
max_length =2048 ,#Maxsequencelength
max_prompt_length =1024 ,#Truncationforprompts
per_device_train_batch_size =2,
gradient_accumulation_steps =8,#Effectivebatch=16
gradient_checkpointing =True ,
bf16=True ,
num_train_epochs =1,#DPOoverfitsfast-1epoch!
warmup_ratio =0.1,
logging_steps =10,
eval_strategy="steps",
eval_steps =200,
save_strategy="steps",
save_steps =500,
)
```

```
trainer=DPOTrainer(
model=model ,
```



```
ref_model=None ,#WithLoRA ,ref=basemodel(nocopyneeded !)
args=dpo_config ,
train_dataset=dataset["train"],
eval_dataset=dataset["test"],
tokenizer=tokenizer ,
peft_config=lora_config ,
)
trainer.train ()
#Keymetricstomonitor:train/rewards/chosen ,train/rewards/rejected ,train/
rewards/margins
```

## **6.5 How DPO Works: Full Mechanics**

This section provides the complete computational details of DPO — what happens at the token level during training.

## **6.5.1 Sequence-Level Log-Probabilities**

The key quantity in DPO is the log-probability of an **entire sequence** _y_ = ( _y_ 1 _, y_ 2 _, . . . , yT_ ) given prompt _x_ . This is computed as the **sum of per-token log-probabilities** :

> 🖼 [Figure: image omitted from PDF extraction]

Each term log _πθ_ ( _yt|x, y<t_ ) is the log-softmax output at position _t_ for the _actual_ token _yt_ in the sequence. This is identical to the cross-entropy loss used in standard language modeling — but here we **sum** rather than average.

**Critical detail** : The gradient flows through **every token position** in both _yw_ and _yl_ . There is no masking of intermediate tokens — every token contributes to the sequence-level log-probability.

## **6.5.2 The DPO Loss Decomposed**

Starting from the loss:

> 🖼 [Figure: image omitted from PDF extraction]

where the “implicit reward margin” _hθ_ is:

> 🖼 [Figure: image omitted from PDF extraction]

Expanding into token-level terms:

> 🖼 [Figure: image omitted from PDF extraction]

## **6.5.3 Forward Pass: Step by Step**

For one training example ( _x, yw, yl_ ):

1. **Concatenate** : Form two sequences: [ _x_ ; _yw_ ] and [ _x_ ; _yl_ ]. Pad to equal length within the batch.

2. **Forward pass (policy** _πθ_ **)** : Run both sequences through the model. Collect logits at every response position.



3. **Extract log-probs** : At each position _t_ in the response, take log softmax(logits _t_ )[ _yt_ ] — the log-probability of the actual token.

4. **Sum over tokens** :

> 🖼 [Figure: image omitted from PDF extraction]

5. **Subtract reference** (pre-computed or from second forward pass):

> 🖼 [Figure: image omitted from PDF extraction]

6. **Compute loss** : _L_ = _−_ log _σ_ ( _β ·_ (ratio_w _−_ ratio_l))

7. **Backward pass** : Gradients flow back through steps 5 _→_ 4 _→_ 3 _→_ 2 to update _θ_ .

## **6.5.4 Token-Level Gradient Analysis**

**Does every token get a gradient?** Yes. The gradient with respect to the logits at position _t_ in the chosen sequence is:

> 🖼 [Figure: image omitted from PDF extraction]

**Key insight** : The scaling factor _σ_ ( _−β · hθ_ ) is **shared across all tokens** in both sequences. It acts as an adaptive learning rate:

- When _hθ_ is small (model can’t distinguish chosen from rejected): scaling _≈_ 0 _._ 5 — strong gradient, learn aggressively.

- When _hθ_ is large (model already prefers chosen): scaling _≈_ 0 — negligible gradient, don’t over-fit.

**Effect on chosen tokens** : Probability is _increased_ (log-prob pushed up).

**Effect on rejected tokens** : Probability is _decreased_ (log-prob pushed down).

**Relative to reference** : Only the _difference_ from _π_ ref matters. If the model already assigns high probability to the chosen response (matching the reference), there’s little gradient.

## **6.5.5 Per-Token vs. Sequence-Level: Length Normalization**

- A subtle issue: longer sequences naturally have lower log-probabilities (more terms summed, each

- _≤_ 0). If _|yw| ≫|yl|_ , the loss can be biased toward preferring shorter responses. **Solutions** :

   - 1

   - • **Length-normalized DPO** : Replace log _πθ_ ( _y|x_ ) with _|y|_ � _t_[log] _[ π][θ]_[(] _[y][t][|·]_[).][Used][in][some][imple-] mentations (SimPO adopts this).

   - **Standard DPO** : Uses raw sum (no normalization). This _implicitly_ penalizes verbosity — the model must assign high probability to every token in the chosen response.

   - **Practical impact** : On benchmarks, length-normalized DPO reduces length gaming but can hurt instruction-following quality. Standard (unnormalized) is more common in production.

## **6.5.6 Label Masking: What Gets Gradients**



## **Which Tokens Receive Gradient in DPO**

- **Prompt tokens** ( _x_ ): **NO gradient** . The loss is computed only over response positions. Prompt tokens provide context but their logits don’t contribute to log _π_ ( _y|x_ ).

- **Chosen response tokens** ( _yw_ ): **ALL tokens get gradient** . Each _yw[t]_[contributes][to][the] sum. Gradient pushes their probabilities up.

- **Rejected response tokens** ( _yl_ ): **ALL tokens get gradient** . Each _yl[t]_[contributes][to][the] sum. Gradient pushes their probabilities down.

- **Padding tokens** : **NO gradient** . Masked out with attention mask.

## **6.5.7 Pseudocode: DPO Training Step**

## **DPO Forward + Backward (PyTorch-style)**

```
defdpo_loss(model ,ref_model ,batch ,beta =0.1):
"""OneDPOtrainingstep."""
#batchcontains:input_ids_chosen ,input_ids_rejected ,
#labels_chosen ,labels_rejected(promptmaskedto-100)
#1.Forwardpass:getper -tokenlog -probs
logps_chosen=get_sequence_logprob (model ,batch["chosen"])
logps_rejected=get_sequence_logprob (model ,batch["rejected"])
#2.Referencelog -probs(pre -computedorcomputedhere)
withtorch.no_grad ():
ref_logps_chosen=get_sequence_logprob (ref_model ,batch["chosen"])
ref_logps_rejected=get_sequence_logprob (ref_model ,batch["rejected"])
#3.Computeimplicitrewardmargins
chosen_rewards=beta*(logps_chosen-ref_logps_chosen )
rejected_rewards=beta*(logps_rejected-ref_logps_rejected )
#4.DPOloss=-log(sigmoid( chosen_reward-rejected_reward ))
loss=-F.logsigmoid(chosen_rewards-rejected_rewards ).mean ()
returnloss
defget_sequence_logprob (model ,sequences):
"""Sumoflog -probsoverresponsetokensonly."""
outputs=model(sequences["input_ids"],attention_mask =sequences["mask"])
logits=outputs.logits [:,:-1,:]#Shiftfornext -tokenprediction
#Gatherlog -probofactualtokens
labels=sequences["labels"][:,1:]#Shiftedlabels
log_probs=F.log_softmax(logits ,dim=-1)
token_logps=log_probs.gather (-1,labels.unsqueeze (-1)).squeeze (-1)
#Mask:onlysumoverresponsetokens(labels!=-100)
mask=(labels!=-100).float ()
return(token_logps*mask).sum(dim=-1)#Shape:[batch_size]
```

## **6.5.8 Common Pitfalls**

## **DPO Implementation Pitfalls**

- **Forgetting to mask the prompt** : If prompt tokens are included in the log-prob sum, the model optimizes for prompt likelihood (useless) and the effective _β_ is wrong.

- 1

- • **Using mean instead of sum** : _T_ � _t_[log] _[ π]_[vs.][�] _t_[log] _[ π]_[—][these][give][different][implicit] length penalties. Must be consistent between _πθ_ and _π_ ref.



- **Stale reference model** : If _π_ ref is too far from _πθ_ (e.g., base model vs. fine-tuned), the KL term dominates and gradients vanish. Solution: use the SFT checkpoint (not base) as reference.

- _β_ **too large** : Magnifies log-prob differences _→_ sigmoid saturates _→_ zero gradients. Start with _β_ = 0 _._ 1, tune in [0 _._ 05 _,_ 0 _._ 5].

- _β_ **too small** : Theoretically allows more freedom from reference (weaker KL constraint), but the gradient _∝ β · σ_ ( _−βh_ ) becomes vanishingly small _→_ loss landscape is flat _→_ extremely slow convergence. The model has “permission” to move far but receives almost no signal telling it _where_ to move.
