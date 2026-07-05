---
title: "5.8 TRL Implementation"
chapter: "Chapter 5 — PPO: Proximal Policy Optimization"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "137–139"
file_path: "book/02_rl_methods_for_llms/02_ppo/08_trl_implementation.md"
tags: []
---

# 5.8 TRL Implementation

The HuggingFace TRL library [176] provides production-ready implementations of all major RL methods for LLMs.

```python
from trl import PPOConfig, PPOTrainer, AutoModelForCausalLMWithValueHead
from transformers import AutoTokenizer
from peft import LoraConfig

# Model setup
model = AutoModelForCausalLMWithValueHead.from_pretrained(
    "meta-llama/Llama-3.1-8B-Instruct",
    torch_dtype=torch.bfloat16, device_map="auto",
    peft_config=LoraConfig(r=64, lora_alpha=16, target_modules=["q_proj", "v_proj",
    "k_proj", "o_proj"])
)
tokenizer = AutoTokenizer.from_pretrained("meta-llama/Llama-3.1-8B-Instruct")

# PPO config with all critical hyperparameters
ppo_config = PPOConfig(
    learning_rate=1.5e-6,  # Low LR for stability
    batch_size=128,  # Prompts per step
    mini_batch_size=16,  # Gradient accumulation unit
    ppo_epochs=4,  # Epochs per batch (reuse data)
    gamma=1.0,  # No discounting (single turn)
    lam=0.95,  # GAE lambda
    cliprange=0.2,  # PPO epsilon
    cliprange_value=0.2,  # Value function clipping
    vf_coef=0.1,  # Value loss coefficient
    init_kl_coef=0.05,  # Initial KL penalty
    target_kl=6.0,  # Adaptive KL target
    whiten_rewards=True,  # Normalize advantages
    gradient_accumulation_steps=4,
    max_grad_norm=1.0,
)
```

```python
ppo_trainer = PPOTrainer(config=ppo_config, model=model, tokenizer=tokenizer,
    dataset=prompt_dataset, data_collator=collator)
```

```python
# Training loop
for batch in ppo_trainer.dataloader:
    # 1. Generate responses
    query_tensors = batch["input_ids"]
    response_tensors = ppo_trainer.generate(
        query_tensors, max_new_tokens=512, temperature=0.7, top_p=0.9, do_sample=True
    )
    # 2. Score with reward model
    texts = [tokenizer.decode(r, skip_special_tokens=True) for r in response_tensors]
    rewards = [torch.tensor(reward_model.score(q, r)) for q, r in zip(batch["query"], texts)]
    # 3. PPO update (handles KL, GAE, clipping internally)
    stats = ppo_trainer.step(query_tensors, response_tensors, rewards)
    # Monitor: stats["ppo/mean_scores"], stats["ppo/policy/approx_kl"]
```
