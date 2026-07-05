---
title: "Reward Model Architectures · Reward Model Training Tricks · Process Reward Models vs Outcome Reward Models"
chapter: "Reward Model Training"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "176–179"
file_path: "book/02_rl_methods_for_llms/06_reward_model_training/02_reward_model_architectures.md"
tags: []
---
## **9.2 Reward Model Architectures**

## **Classification Head on LLM**

The standard reward model architecture takes a pretrained LLM and replaces the language modelling head (which maps hidden states to vocabulary logits) with a scalar regression head (which maps the final hidden state to a single reward value).

The architecture is:

1. **Backbone** : a pretrained LLM (e.g., Llama, Mistral) that encodes the prompt-response pair into a sequence of hidden states.

2. **Pooling** : extract the hidden state at the last token position (for decoder-only models) or the `[CLS]` token (for encoder models).

3. **Regression head** : a linear layer _W ∈_ R _[d][×]_[1] that maps the pooled hidden state to a scalar reward.

## **Reward Model Training in TRL**

```
fromtrlimportRewardConfig ,RewardTrainer
fromtransformersimportAutoModelForSequenceClassification
#Loadmodelwithscalarhead(num_labels =1)
model=AutoModelForSequenceClassification . from_pretrained (
"meta -llama/Llama -3.1 -8B-Instruct",
num_labels =1,
)
config=RewardConfig(
output_dir="reward_model",
per_device_train_batch_size =4,
gradient_accumulation_steps =4,
learning_rate =1e-5,
num_train_epochs =1,
#Marginloss
center_rewards_coefficient =0.01 ,
)
trainer=RewardTrainer(
model=model ,
args=config ,
train_dataset=dataset ,#musthavechosen/rejectedcolumns
)
trainer.train ()
```

## **9.3 Reward Model Training Tricks**

## **Reward Centering**

Raw reward model outputs can have arbitrary scale and offset. Centering the rewards (subtracting the mean) stabilises RL training:

> 🖼 [Figure: image omitted from PDF extraction]

In TRL, this is implemented via the `center_rewards_coefficient` parameter, which adds a regularisation term to the reward model loss that penalises non-zero mean rewards.



## **Length Bias Correction**

Reward models are known to exhibit _length bias_ : they tend to assign higher rewards to longer responses, regardless of quality. This can be corrected by:

1. **Length normalisation** : divide the reward by the response length.

2. **Length-controlled training** : include length as a feature and train the model to be lengthinvariant.

3. **Calibration** : post-hoc regression to remove the length effect.

## **Margin Losses**

Adding a margin _m_ to the Bradley-Terry loss ensures the reward model assigns meaningfully different scores to preferred and dispreferred responses:

> 🖼 [Figure: image omitted from PDF extraction]

## **9.4 Process Reward Models vs Outcome Reward Models**

## **PRM vs ORM Comparison**

> 🖼 [Figure: image omitted from PDF extraction]

**----- Start of picture text -----**<br>
Property ORM PRM<br>Reward signal Final answer only Each reasoning step<br>Training data (prompt, answer, correct?) (prompt, steps, step labels)<br>Annotation cost Low High<br>Credit assignment Sparse Dense<br>Reward hacking Easier to hack Harder to hack<br>Best for Simple tasks Multi-step reasoning<br>Inference cost Low High (score each step)<br>**----- End of picture text -----**<br>


## **When to Use PRMs**

Process Reward Models are most valuable when:

- The task requires multi-step reasoning (math, code, logic).

- The final answer is binary (correct/incorrect) but intermediate steps vary in quality.

- You want to use the reward model for _search_ (e.g., beam search with step scores).

- You have access to step-level annotations (or can generate them automatically).

For simple tasks (sentiment, toxicity, factuality), ORMs are sufficient and much cheaper.

## **PBRS in RLHF for LLMs**

**Original reward** : Binary correctness (1 if final answer is right, 0 otherwise) — extremely sparse for multi-step reasoning.

**Potential function** : Φ( _s_ ) = partial credit from a verifier (e.g., fraction of intermediate reasoning steps that are logically valid).

**Shaped reward** : Agent gets incremental signal for each valid reasoning step while preserving the guarantee that the optimal policy still maximizes final-answer correctness. **Practical implementations** :

- Process reward models (PRMs) that score each step in a chain-of-thought

- Intermediate compilation checks in code generation



- Partial match scores for multi-part answers

This is a direct application of Potential-Based Reward Shaping (PBRS) [173] to the LLM setting— the theoretical guarantee that shaped rewards preserve the optimal policy makes PRMs a principled approach to dense reward in reasoning tasks.

## **Automatic PRM Annotation**

Step-level annotations can be generated automatically using:

1. **Monte Carlo rollouts** : for each intermediate step, sample multiple completions and use the fraction that reach the correct answer as the step reward.

2. **LLM-as-judge** : use a strong LLM to evaluate each step.

3. **Formal verification** : for math/code, use a verifier to check each step.
