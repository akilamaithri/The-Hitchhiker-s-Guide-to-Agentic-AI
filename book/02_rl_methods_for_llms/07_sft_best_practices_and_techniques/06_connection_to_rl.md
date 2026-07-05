---
title: "Connection to RL – SFT Quality Determines RL Ceiling"
chapter: "Chapter 10 — SFT Best Practices and Techniques"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "191–193"
file_path: "book/02_rl_methods_for_llms/07_sft_best_practices_and_techniques/06_connection_to_rl.md"
tags: []
---

# 10.6 Connection to RL – SFT Quality Determines RL Ceiling

## The SFT-RL Relationship

The SFT model is the starting point for RL training. RL can:

- **Amplify** behaviours that are present but weak in the SFT model.

- **Suppress** behaviours that are present but undesirable.

- **Refine** the style and format of responses.

## RL _cannot_ :

- Introduce capabilities that are entirely absent from the SFT model.

- Recover from severe catastrophic forgetting in the SFT stage.

- Compensate for a reward model that is systematically biased.

## The Exploration-Exploitation Tradeoff in SFT

For RL to work, the SFT model must occasionally produce correct responses (so the reward signal is non-zero). If the SFT model _never_ produces a correct response to a given prompt, RL cannot learn to produce correct responses – there is no positive signal to amplify. This is why SFT quality is the ceiling for RL performance.

Concretely: if the SFT model solves 10% of math problems correctly, RL can potentially push this to 80%. If the SFT model solves 0% of math problems, RL will make no progress (all rewards are zero, all advantages are zero, no gradient).

## Practical Implications

1. **SFT data quality** : use high-quality, diverse data. A small amount of high-quality data is better than a large amount of low-quality data.

2. **SFT data coverage** : ensure the SFT data covers the tasks you want to improve with RL. If a task is not in the SFT data, RL will struggle.

3. **SFT training duration** : do not over-train the SFT model. Over-training reduces diversity and makes RL exploration harder.

4. **Warm-up** : consider a short SFT warm-up on task-specific data before RL, even if the base model is already instruction-tuned.

## Checking SFT Quality Before RL

```python
import numpy as np
from tqdm import tqdm

def estimate_pass_at_k(model, tokenizer, dataset, k=8, n_samples=100):
    """
    Estimate pass@k for the SFT model.
    If pass@1 < 5%, RL will likely fail.
    If pass@k < 20%, RL will struggle.
    """
    pass_at_1_scores = []
    pass_at_k_scores = []
    for example in tqdm(dataset.select(range(n_samples))):
        prompt = example["prompt"]
        ground_truth = example["answer"]
        # Sample k completions
        inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
        outputs = model.generate(
            **inputs,
            max_new_tokens=512,
            do_sample=True,
            temperature=0.8,
            num_return_sequences=k,
        )
        correct = 0
        for output in outputs:
            response = tokenizer.decode(output, skip_special_tokens=True)
            if ground_truth in response:
                correct += 1
        # pass@1: fraction of samples that are correct (estimated success rate)
        pass_at_1_scores.append(correct / k)
        # pass@k: at least one of k samples is correct
        pass_at_k_scores.append(correct >= 1)
    print(f"Pass@1 (estimated): {np.mean(pass_at_1_scores):.2%}")
    print(f"Pass@{k}: {np.mean(pass_at_k_scores):.2%}")
    print(f"RL viability: {'Good' if np.mean(pass_at_1_scores) > 0.05 else 'Poor'}")

estimate_pass_at_k(sft_model, tokenizer, eval_dataset)
```

## SFT Best Practices Summary

1. Use sequence packing to maximise GPU utilisation.

2. Apply completion-only masking to focus gradient on assistant responses.

3. Use the correct chat template for your model family.

4. Mix data proportionally with temperature scaling ( _T ≈_ 2) for multi-task SFT.

5. Use LoRA to prevent catastrophic forgetting.

6. Evaluate pass@k before starting RL to ensure the SFT model is a viable starting point.

7. Do not over-train: 1–3 epochs is usually sufficient for instruction fine-tuning.

8. Monitor diversity metrics (entropy, n-gram diversity) to detect mode collapse.
