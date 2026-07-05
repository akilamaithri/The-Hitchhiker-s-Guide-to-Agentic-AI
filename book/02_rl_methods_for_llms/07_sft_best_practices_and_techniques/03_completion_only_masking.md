---
title: "Completion-Only Masking · Data Mixing Strategies for Multi-Task SFT"
chapter: "Chapter 10 — SFT Best Practices and Techniques"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "186–187"
file_path: "book/02_rl_methods_for_llms/07_sft_best_practices_and_techniques/03_completion_only_masking.md"
tags: []
---

# 10.3 Completion-Only Masking · 10.4 Data Mixing Strategies for Multi-Task SFT

## 10.3 Completion-Only Masking

## Why Mask the Prompt?

In instruction fine-tuning, the model should learn to generate the assistant's response, not to predict the user's question or the system prompt. Computing loss on the prompt tokens wastes gradient signal and can cause the model to "memorise" prompts rather than learning to respond to them. Completion-only masking sets the loss to zero for all non-assistant tokens.

## Completion-Only Masking in TRL

```python
from trl import SFTConfig, SFTTrainer, DataCollatorForCompletionOnlyLM
from transformers import AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("meta-llama/Llama-3.1-8B-Instruct")

# Define the response template (tokens after which loss is computed)
response_template = "<|start_header_id|>assistant<|end_header_id|>"
collator = DataCollatorForCompletionOnlyLM(
    response_template=response_template,
    tokenizer=tokenizer,
)
config = SFTConfig(
    max_seq_length=2048,
    output_dir="sft_model",
)
trainer = SFTTrainer(
    model=model,
    tokenizer=tokenizer,
    args=config,
    train_dataset=dataset,
    data_collator=collator,  # completion-only masking
    formatting_func=formatting_func,
)
```

## Completion Masking Pitfalls

- The response template must exactly match the tokenised form. Off-by-one errors in tokenisation can cause the mask to be applied incorrectly.

- For very short responses, masking the prompt may leave too few tokens for meaningful gradient signal. Consider a minimum response length threshold.

- Multi-turn conversations require masking all non-assistant turns, not just the first.

## 10.4 Data Mixing Strategies for Multi-Task SFT

## The Multi-Task Challenge

Training on multiple tasks simultaneously can improve generalisation but also causes _task interference_ : gradients from different tasks conflict, degrading performance on individual tasks. Data mixing strategies control the relative contribution of each task to the training signal.

## Proportional Mixing

Sample from each dataset proportionally to its size:

> 🖼 [Figure: proportional mixing equation, p_k ∝ N_k]

where _Nk_ is the number of examples in dataset _k_. This is the default in most frameworks and works well when datasets are of similar quality.

## Temperature Mixing

Apply a temperature _T_ to smooth the proportions:

> 🖼 [Figure: temperature mixing equation, p_k ∝ N_k^(1/T)]

_T_ = 1: proportional mixing. _T →∞_ : uniform mixing. _T <_ 1: over-samples large datasets. _T >_ 1: over-samples small datasets.

## Quality-Weighted Mixing

Weight datasets by estimated quality (e.g., perplexity under a reference model, human quality ratings):

> 🖼 [Figure: quality-weighted mixing equation, p_k ∝ N_k · q_k]

where _qk_ is the quality score for dataset _k_.

## Data Mixing in TRL

```python
from datasets import concatenate_datasets, interleave_datasets

# Proportional mixing (default)
mixed_dataset = concatenate_datasets([
    dataset_math,
    dataset_code,
    dataset_general,
]).shuffle(seed=42)

# Temperature mixing (T=2: over-samples small datasets)
mixed_dataset = interleave_datasets(
    [dataset_math, dataset_code, dataset_general],
    probabilities=[0.4, 0.4, 0.2],  # manually set after temperature scaling
    seed=42,
)
config = SFTConfig(output_dir="sft_model")
trainer = SFTTrainer(
    model=model,
    args=config,
    train_dataset=mixed_dataset,
)
```
