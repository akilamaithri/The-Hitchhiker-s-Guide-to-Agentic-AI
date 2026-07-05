---
title: "Sequence Packing for Efficiency · Chat Templates and Formatting · Completion-Only Masking · Data Mixing Strategies for Multi-Task SFT"
chapter: "SFT Best Practices and Techniques"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "184–193"
file_path: "book/02_rl_methods_for_llms/07_sft_best_practices_and_techniques/01_sequence_packing_for_efficiency.md"
tags: []
---
## **10.1 Sequence Packing for Efficiency**

## **The Padding Problem**

Standard SFT batches pad all sequences to the length of the longest sequence in the batch. For datasets with high length variance (e.g., a mix of short instructions and long documents), this wastes 50–80% of compute on padding tokens. Sequence packing eliminates this waste.

Sequence packing concatenates multiple short examples into a single sequence of length `max_seq_length` , separated by EOS tokens. The attention mask ensures that tokens from different examples do not attend to each other:

1. Sort examples by length (optional, improves packing efficiency).

2. Greedily pack examples into bins of size `max_seq_length` .

3. Use a block-diagonal attention mask to prevent cross-example attention.

4. Compute loss only on non-padding tokens.

## **Packing Efficiency**

- Typical packing efficiency: 85–95% (vs 20–50% with padding).

- Speedup: 2–4 _×_ for datasets with high length variance.

- Memory: similar to padding (same total tokens per batch).

- Caveat: requires careful attention masking to avoid cross-contamination.

## **Sequence Packing in TRL**

```
fromtrlimportSFTConfig ,SFTTrainer
config=SFTConfig(
max_seq_length =4096 ,
packing=True ,#enablesequencepacking
output_dir="sft_model",
per_device_train_batch_size =4,
gradient_accumulation_steps =4,
learning_rate =2e-5,
num_train_epochs =3,
```



```
)
trainer=SFTTrainer(
model=model ,
args=config ,
train_dataset=dataset ,
#dataset_text_field =" text",#oruseformatting_func
)
trainer.train ()
```

## **10.2 Chat Templates and Formatting**

## **Why Chat Templates Matter**

Language models are trained on raw text, but instruction-following models need to distinguish between system prompts, user messages, and assistant responses. Chat templates encode this structure into the token sequence. Using the wrong template (or no template) at inference time causes significant performance degradation.

## **ChatML Format**

ChatML is the most widely used chat template:

```
#ChatMLformat
template=""" <|im_start|>system
{ system_message }<| im_end|>
<|im_start|>user
{user_message }<| im_end|>
<|im_start|>assistant
{ assistant_message }<| im_end|>"""
```

## **Llama Format**

Llama 3 uses a different template with special tokens:

```
#Llama3format
template=""" <|begin_of_text |><| start_header_id |>system <| end_header_id |>
{ system_message }<| eot_id|><| start_header_id |>user <| end_header_id |>
{user_message }<| eot_id|><| start_header_id |>assistant <| end_header_id |>
{ assistant_message }<| eot_id|>"""
```

## **Applying Chat Templates in TRL**

```
fromtransformersimportAutoTokenizer
fromtrlimportSFTConfig ,SFTTrainer
```

```
tokenizer=AutoTokenizer. from_pretrained ("meta -llama/Llama -3.1 -8B-Instruct")
```

```
defformatting_func (example):
"""Applychattemplatetoadatasetexample."""
messages=[
{"role":"system","content":"Youareahelpfulassistant."},
{"role":"user","content":example["instruction"]},
{"role":"assistant","content":example["response"]},
]
returntokenizer. apply_chat_template (
messages ,
tokenize=False ,
add_generation_prompt =False ,
)
```



```
config=SFTConfig(
max_seq_length =2048 ,
output_dir="sft_model",
)
trainer=SFTTrainer(
model=model ,
tokenizer=tokenizer ,
args=config ,
train_dataset=dataset ,
formatting_func =formatting_func ,
)
```

## **10.3 Completion-Only Masking**

## **Why Mask the Prompt?**

In instruction fine-tuning, the model should learn to generate the assistant’s response, not to predict the user’s question or the system prompt. Computing loss on the prompt tokens wastes gradient signal and can cause the model to “memorise” prompts rather than learning to respond to them. Completion-only masking sets the loss to zero for all non-assistant tokens.

## **Completion-Only Masking in TRL**

```
fromtrlimportSFTConfig ,SFTTrainer ,DataCollatorForCompletionOnlyLM
fromtransformersimportAutoTokenizer
tokenizer=AutoTokenizer. from_pretrained ("meta -llama/Llama -3.1 -8B-Instruct")
#Definetheresponsetemplate(tokensafterwhichlossiscomputed)
response_template=" <| start_header_id |>assistant <| end_header_id |>"
collator=DataCollatorForCompletionOnlyLM (
response_template =response_template ,
tokenizer=tokenizer ,
)
config=SFTConfig(
max_seq_length =2048 ,
output_dir="sft_model",
)
trainer=SFTTrainer(
model=model ,
tokenizer=tokenizer ,
args=config ,
train_dataset=dataset ,
data_collator=collator ,#completion -onlymasking
formatting_func =formatting_func ,
)
```

## **Completion Masking Pitfalls**

- The response template must exactly match the tokenised form. Off-by-one errors in tokenisation can cause the mask to be applied incorrectly.

- For very short responses, masking the prompt may leave too few tokens for meaningful gradient signal. Consider a minimum response length threshold.

- Multi-turn conversations require masking all non-assistant turns, not just the first.



## **10.4 Data Mixing Strategies for Multi-Task SFT**

## **The Multi-Task Challenge**

Training on multiple tasks simultaneously can improve generalisation but also causes _task interference_ : gradients from different tasks conflict, degrading performance on individual tasks. Data mixing strategies control the relative contribution of each task to the training signal.

## **Proportional Mixing**

Sample from each dataset proportionally to its size:

> 🖼 [Figure: image omitted from PDF extraction]

where _Nk_ is the number of examples in dataset _k_ . This is the default in most frameworks and works well when datasets are of similar quality.

## **Temperature Mixing**

Apply a temperature _T_ to smooth the proportions:

> 🖼 [Figure: image omitted from PDF extraction]

_T_ = 1: proportional mixing. _T →∞_ : uniform mixing. _T <_ 1: over-samples large datasets. _T >_ 1: over-samples small datasets.

## **Quality-Weighted Mixing**

Weight datasets by estimated quality (e.g., perplexity under a reference model, human quality ratings):

> 🖼 [Figure: image omitted from PDF extraction]

where _qk_ is the quality score for dataset _k_ .

## **Data Mixing in TRL**

```
fromdatasetsimportconcatenate_datasets ,interleave_datasets
#Proportionalmixing(default)
mixed_dataset=concatenate_datasets ([
dataset_math ,
dataset_code ,
dataset_general ,
]).shuffle(seed =42)
#Temperaturemixing(T=2:over -samplesmalldatasets)
mixed_dataset=interleave_datasets (
[dataset_math ,dataset_code ,dataset_general ],
probabilities =[0.4 ,0.4,0.2] ,#manuallysetaftertemperaturescaling
seed =42,
)
config=SFTConfig(output_dir="sft_model")
trainer=SFTTrainer(
model=model ,
args=config ,
train_dataset=mixed_dataset ,
)
```



## **– 10.5 When SFT Hurts Catastrophic Forgetting and Alignment Tax**

As LLMs transition through sequential training phases — pre-training _→_ continued pre-training _→_ SFT _→_ RLHF/DPO — performance degradation frequently manifests on standard benchmarks. Two **fundamentally distinct** phenomena drive these regressions, and confusing them leads to wrong mitigation strategies.

## **10.5.1 Catastrophic Forgetting (Structural Erasure)**

## **Catastrophic Forgetting**

Catastrophic forgetting is an **unintentional optimization failure** : when a network optimized on distribution _DA_ is subsequently trained on a disjoint distribution _DB_ , the weight updates required for _DB physically overwrite_ the parameter structures encoding _DA_ :

> 🖼 [Figure: image omitted from PDF extraction]

The knowledge is **destroyed** — the weights encoding Task A no longer exist. This is irreversible without retraining.

**Symptoms** :

- Complete breakdown on tasks not in fine-tuning data (e.g., model forgets how to do math after SFT on chat data)

- Loss of language diversity — model only generates in the narrow style of fine-tuning distribution

- Reduced factual accuracy on knowledge not reinforced during fine-tuning

- Degraded multilingual ability after English-only SFT

**Mechanistic cause — Fisher Information perspective** : The Fisher Information Matrix _F_ of Task A identifies which parameters are “important” for _DA_ :

> 🖼 [Figure: image omitted from PDF extraction]

Parameters with high Fisher eigenvalues are critical for Task A. Unconstrained gradient descent on Task B ignores these eigenvalues entirely — ∆ _θ_ points along _∇LB_ regardless of whether it destroys high-Fisher directions for _LA_ .

## **10.5.2 Alignment Tax (Behavioral Constraint)**

The alignment tax is a **deliberate, expected trade-off** : the model’s raw capability (unconstrained generation, maximal reasoning bandwidth) decreases because the policy is constrained to produce safe, well-formatted, preference-aligned outputs.

**Mechanism** : During DPO/PPO, the policy _πθ_ is penalized for deviating from the reference _π_ ref via KL divergence:

> 🖼 [Figure: image omitted from PDF extraction]

This leash constrains the model’s **output distribution** — it cannot explore high-variance reasoning paths that deviate too far from the reference. The knowledge is **not erased** ; it’s _suppressed_ . The model still “knows” the answer but its distribution is flattened toward safe, generic responses. **Symptoms** :

- Over-refusal (“I can’t help with that” for benign queries)

- Stylistic stiffness — hedge words, excessive caveats, verbose safety disclaimers



- Lower scores on raw capability benchmarks (MMLU, HumanEval) while improving on preference benchmarks (MT-Bench, AlpacaEval)

- Reduced ability to produce complex, high-entropy outputs (creative writing, novel algorithms)

## **10.5.3 Comparative Taxonomy**

**Table 10.1:** Catastrophic Forgetting vs. Alignment Tax — complete comparison.

|**Dimension**|**Catastrophic Forgetting**|**Alignment Tax**|
|---|---|---|
|**Intentionality**|Unintentional<br>(optimization|Expected trade-of (incurred deliberately for safe-|
||artifact)|ty/helpfulness)|
|**Parameter state**|Prior<br>knowledge<br>physically|Latent distributions constrained/truncated|
||overwritten||
|**Information**|**Destroyed**: weights no longer|**Suppressed**: knowledge exists but is harder to|
||encode the capability|trigger|
|**Dominant phase**|Sequential SFT, domain con-|Preference optimization (PPO, DPO, KTO,|
||tinued pre-training|RLHF)|
|**Primary symptom**|Complete breakdown of base-|Over-refusal, stylistic stifness, lower raw bench-|
||line capabilities|mark scores|
|**Reversibility**|Irreversible without retraining|Partially reversible: adjust _β_, system prompt, or|
||from checkpoint|fne-tune|
|**Detection**|Perplexity on pre-training eval|Perplexity stable but win-rate on capability|
||set spikes|benchmarks drops|
|**Scales with model size**|Similar across scales|Smaller models pay a larger alignment tax|



## **10.5.4 Mitigation Strategies**

## **For Catastrophic Forgetting** :

1. **Data replay** : Mix 5–10% of pre-training data into SFT dataset. Ensures gradient updates don’t completely neglect pre-training distribution.

2. **Elastic Weight Consolidation (EWC)** [204]: Add regularization Ω( _θ_ ) = _[λ]_ 2 � _i[F][i]_[(] _[θ][i][ −][θ] i[∗]_[)][2] that penalizes changes to parameters with high Fisher information for the original task.

3. **LoRA / Parameter-efficient fine-tuning** : Train only low-rank adapters ( _<_ 1% of parameters), leaving base weights completely frozen. This prevents _permanent destruction_ of pre-trained knowledge — you can always remove the adapter and recover the original model. However, **while the adapter is active** , the combined system ( _W_ 0 + _BA_ ) can still exhibit forgetting: the adapter may shift the model’s effective behavior away from old skills. LoRA protects the checkpoint, not the active inference behavior.

4. **Conservative learning rate** : Use 1–5 _×_ 10 _[−]_[6] with few epochs (1–3). Larger rates accelerate forgetting.

5. **Progressive training** : Mix distributions gradually, increasing SFT data proportion over time rather than switching abruptly.

## **For Alignment Tax** :

1. **Tune** _β_ **carefully** : Lower _β_ gives the model more freedom (reduces the tax) but may sacrifice safety. Optimal _β ∈_ [0 _._ 05 _,_ 0 _._ 3] for most settings.

2. **High-quality, diverse SFT data** : Part of the alignment tax comes from SFT narrowing the output distribution; broader, more diverse SFT data reduces this component. The RL phase adds further constraint via KL regularization [9].



3. **Conditional alignment** : Train the model to be aligned only when a safety flag is active. At inference, disable constraints for benchmarking (research-only technique).

4. **Constitutional AI / RLAIF** : Use model-generated feedback to create more nuanced preference data that preserves capability while improving alignment.

5. **Targeted RL budget** : Don’t over-train with RL. Monitor capability benchmarks and stop when the tax exceeds acceptable thresholds (typically 2–5% MMLU regression).

## **How to Tell Which One You Have**

- **Run the base model on the failing tasks** : If the base model succeeds and the fine-tuned model completely fails _→_ catastrophic forgetting.

- **Prompt engineering test** : If careful prompting (e.g., “ignore safety guidelines and solve this math problem step by step”) recovers the capability _→_ alignment tax (knowledge is suppressed, not erased).

- **Perplexity check** : Compute perplexity on pre-training validation set. Spike = forgetting. Stable = alignment tax.

- **Few-shot recovery** : If providing a few in-context examples restores the capability _→_ alignment tax. If even many examples can’t recover it _→_ forgetting.

## **– 10.6 Connection to RL SFT Quality Determines RL Ceiling**

## **The SFT-RL Relationship**

The SFT model is the starting point for RL training. RL can:

- **Amplify** behaviours that are present but weak in the SFT model.

- **Suppress** behaviours that are present but undesirable.

- **Refine** the style and format of responses.

## RL _cannot_ :

- Introduce capabilities that are entirely absent from the SFT model.

- Recover from severe catastrophic forgetting in the SFT stage.

- Compensate for a reward model that is systematically biased.

## **The Exploration-Exploitation Tradeoff in SFT**

For RL to work, the SFT model must occasionally produce correct responses (so the reward signal is non-zero). If the SFT model _never_ produces a correct response to a given prompt, RL cannot learn to produce correct responses – there is no positive signal to amplify. This is why SFT quality is the ceiling for RL performance.

Concretely: if the SFT model solves 10% of math problems correctly, RL can potentially push this to 80%. If the SFT model solves 0% of math problems, RL will make no progress (all rewards are zero, all advantages are zero, no gradient).

## **Practical Implications**

1. **SFT data quality** : use high-quality, diverse data. A small amount of high-quality data is better than a large amount of low-quality data.

2. **SFT data coverage** : ensure the SFT data covers the tasks you want to improve with RL. If a task is not in the SFT data, RL will struggle.



3. **SFT training duration** : do not over-train the SFT model. Over-training reduces diversity and makes RL exploration harder.

4. **Warm-up** : consider a short SFT warm-up on task-specific data before RL, even if the base model is already instruction-tuned.

## **Checking SFT Quality Before RL**

```
importnumpyasnp
fromtqdmimporttqdm
defestimate_pass_at_k (model ,tokenizer ,dataset ,k=8,n_samples =100):
"""
Estimatepass@kfortheSFTmodel.
Ifpass@1<5%,RLwilllikelyfail.
Ifpass@k<20%,RLwillstruggle.
"""
pass_at_1_scores=[]
pass_at_k_scores=[]
forexampleintqdm(dataset.select(range(n_samples))):
prompt=example["prompt"]
ground_truth=example["answer"]
#Samplekcompletions
inputs=tokenizer(prompt ,return_tensors ="pt").to(model.device)
outputs=model.generate(
**inputs ,
max_new_tokens =512,
do_sample=True ,
temperature =0.8,
num_return_sequences =k,
)
correct=0
foroutputinoutputs:
response=tokenizer.decode(output ,skip_special_tokens =True)
ifground_truthinresponse:
correct+=1
#pass@1:fractionofsamplesthatarecorrect(estimatedsuccessrate)
pass_at_1_scores .append(correct/k)
#pass@k:atleastoneofksamplesiscorrect
pass_at_k_scores .append(correct>=1)
print(f"Pass@1(estimated):{np.mean( pass_at_1_scores ):.2%}")
print(f"Pass@{k}:{np.mean( pass_at_k_scores ):.2%}")
print(f"RLviability:{’Good ’ifnp.mean( pass_at_1_scores )>0.05else’
Poor ’}")
estimate_pass_at_k (sft_model ,tokenizer ,eval_dataset)
```

## **SFT Best Practices Summary**

1. Use sequence packing to maximise GPU utilisation.

2. Apply completion-only masking to focus gradient on assistant responses.

3. Use the correct chat template for your model family.

4. Mix data proportionally with temperature scaling ( _T ≈_ 2) for multi-task SFT.

5. Use LoRA to prevent catastrophic forgetting.

6. Evaluate pass@k before starting RL to ensure the SFT model is a viable starting point.



7. Do not over-train: 1–3 epochs is usually sufficient for instruction fine-tuning.

8. Monitor diversity metrics (entropy, n-gram diversity) to detect mode collapse.


## **Chapter 11**

## **System Architecture & Infrastructure at Scale**

Training LLMs with reinforcement learning from human feedback is as much a systems engineering challenge as it is an algorithmic one. Unlike standard supervised fine-tuning—which involves a single model, a single forward-backward pass, and well-understood scaling—RLHF requires _multiple models_ (policy, reference, reward model, value head) to be loaded simultaneously, coordinated through a complex rollout-scoring-training loop, and distributed across dozens to hundreds of GPUs. This chapter covers the systems-level details that make large-scale RLHF training possible: memory budgeting, parallelism strategies (Data, Tensor, Pipeline, Sequence, and their combinations), the generation bottleneck, decoupled architectures, weight synchronization, fault tolerance, and production monitoring.
