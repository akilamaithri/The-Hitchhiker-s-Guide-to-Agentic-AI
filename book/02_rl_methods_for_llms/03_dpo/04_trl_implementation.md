---
title: "6.4 TRL Implementation"
chapter: "Chapter 6 — DPO: Direct Preference Optimization"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "142–144"
file_path: "book/02_rl_methods_for_llms/03_dpo/04_trl_implementation.md"
tags: []
---

# 6.4 TRL Implementation

The following shows a minimal working example using HuggingFace TRL.

```python
from trl import DPOConfig, DPOTrainer
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import LoraConfig
from datasets import load_dataset

model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3.1-8B-Instruct",
    torch_dtype=torch.bfloat16, attn_implementation="flash_attention_2")
tokenizer = AutoTokenizer.from_pretrained("meta-llama/Llama-3.1-8B-Instruct")
```

```python
# Dataset format: {"prompt": str, "chosen": str, "rejected": str}
dataset = load_dataset("argilla/ultrafeedback-binarized-preferences")
lora_config = LoraConfig(r=64, lora_alpha=16, lora_dropout=0.05,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj",
    "down_proj"])
dpo_config = DPOConfig(
    output_dir="./dpo_output",
    beta=0.1,  # KL regularization strength
    learning_rate=5e-7,  # Very low LR for stability
    loss_type="sigmoid",  # Standard DPO loss
    max_length=2048,  # Max sequence length
    max_prompt_length=1024,  # Truncation for prompts
    per_device_train_batch_size=2,
    gradient_accumulation_steps=8,  # Effective batch=16
    gradient_checkpointing=True,
    bf16=True,
    num_train_epochs=1,  # DPO overfits fast - 1 epoch!
    warmup_ratio=0.1,
    logging_steps=10,
    eval_strategy="steps",
    eval_steps=200,
    save_strategy="steps",
    save_steps=500,
)
```

```python
trainer = DPOTrainer(
    model=model,
    ref_model=None,  # With LoRA, ref=base model (no copy needed!)
    args=dpo_config,
    train_dataset=dataset["train"],
    eval_dataset=dataset["test"],
    tokenizer=tokenizer,
    peft_config=lora_config,
)
trainer.train()
# Key metrics to monitor: train/rewards/chosen, train/rewards/rejected, train/rewards/margins
```
