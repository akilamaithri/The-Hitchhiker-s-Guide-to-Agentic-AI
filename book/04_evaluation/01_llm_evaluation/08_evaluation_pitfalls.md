---
title: "Evaluation Pitfalls"
chapter: "LLM Evaluation"
part: "Part IV — Evaluation"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "283–285"
file_path: "book/04_evaluation/01_llm_evaluation/08_evaluation_pitfalls.md"
tags: []
---
## **14.8 Evaluation Pitfalls**

Even carefully designed evaluation pipelines can produce misleading results. This section catalogues the most common failure modes.

## **14.8.1 Benchmark Contamination**

Benchmark contamination occurs when evaluation data appears in the model’s training set, either directly (verbatim inclusion) or indirectly (paraphrased or semantically similar content). Contaminated models achieve inflated scores that do not reflect true generalisation ability.

## **Detection methods:**

- _n_ **-gram overlap:** Compute the fraction of evaluation examples with high _n_ -gram overlap (e.g., ROUGE-L _>_ 0 _._ 8) with the training corpus.

- **Membership inference:** Use a membership inference attack to estimate the probability that each evaluation example was in the training set.

- **Canary strings:** Embed unique, randomly generated strings in evaluation examples and check if the model can complete them.

- **Temporal holdout:** Use evaluation data created after the model’s training cutoff date.

## **Mitigation:**

- Maintain a private test set that is never released publicly.

- Regularly refresh benchmarks with new examples.

- Report training data cutoff dates and decontamination procedures.



## **14.8.2 Overfitting to Benchmarks**

Even without direct contamination, models can be implicitly optimised for specific benchmarks through repeated evaluation and hyperparameter tuning. This is a form of _adaptive overfitting_ : the benchmark leaks information into model development decisions.

## **The Benchmark Lifecycle**

A benchmark’s utility degrades over time as the research community optimises for it. MMLU [271], once a challenging test of world knowledge, now has models achieving near-human performance, yet these models still fail on novel knowledge tasks. New benchmarks should be treated as temporary signal sources, not permanent ground truth.

## **14.8.3 Goodhart’s Law in Evaluation**

Goodhart’s Law states: _“When a measure becomes a target, it ceases to be a good measure.”_ [272] In LLM evaluation, this manifests in several ways:

- **Reward hacking:** Models trained with RLHF learn to exploit the reward model rather than genuinely improving. A model may learn to produce verbose, confident-sounding responses that score highly on the reward model but are factually incorrect.

- **Metric gaming:** Models fine-tuned to maximise BLEU or ROUGE may produce outputs that score well on these metrics but are less useful to humans.

- **Judge gaming:** Models trained with LLM-as-judge feedback may learn the judge’s biases (e.g., verbosity bias) rather than genuinely improving quality.

## **Defences Against Goodhart’s Law**

1. **Metric diversity:** Use multiple metrics from different families; a model that games one metric will likely not game all simultaneously.

2. **Held-out evaluation:** Maintain evaluation metrics that are not used in training or model selection.

3. **Human spot-checks:** Regularly sample model outputs for human review, independent of automated metrics.

4. **Adversarial evaluation:** Actively probe for failure modes that automated metrics miss.

5. **Extrinsic validation:** Periodically validate intrinsic metrics against extrinsic outcomes.

## **14.8.4 Additional Pitfalls**

**Prompt sensitivity.** LLM performance can vary dramatically with small changes to the evaluation prompt (e.g., adding “Think step by step” or changing the answer format). Always report the exact prompt used and consider evaluating across multiple prompt variants.

**Aggregation artefacts.** Averaging scores across tasks with different difficulty levels and score distributions can produce misleading aggregate metrics. A model that excels at easy tasks but fails at hard tasks may have the same average score as a model with uniform performance.

**Selection bias in human evaluation.** Human evaluators are not a random sample of end users. Annotators on crowdsourcing platforms may have different preferences, cultural backgrounds, and domain knowledge than the target user population.

**Evaluation–deployment mismatch.** Evaluation prompts are often shorter, cleaner, and more well-formed than real user queries. A model that performs well on benchmark prompts may degrade significantly on the noisy, ambiguous, multi-turn conversations that occur in production.



## **Key Questions for Evaluation Design**

Before deploying an evaluation pipeline, ask:

1. Does the evaluation metric align with the deployment objective?

2. Is the evaluation data representative of the target distribution?

3. Have contamination and overfitting risks been assessed?

4. Are confidence intervals reported for all metrics?

5. Is the evaluation reproducible (fixed seeds, versioned prompts, public test sets)?

6. Has the evaluation been validated against human judgments or extrinsic outcomes?


## **Part V Agentic AI**
