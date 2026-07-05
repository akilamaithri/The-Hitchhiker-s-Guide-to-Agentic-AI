---
title: "Synthetic Data Generation for Evaluation"
chapter: "LLM Evaluation"
part: "Part IV — Evaluation"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "272–274"
file_path: "book/04_evaluation/01_llm_evaluation/03_synthetic_data_generation.md"
tags: []
---
## **14.3 Synthetic Data Generation for Evaluation**

Human annotation is expensive and slow. Synthetic data generation uses LLMs themselves to produce evaluation data at scale. This section covers the major paradigms.

## **14.3.1 LLM-as-Judge for Calibration**

When using an LLM to generate evaluation labels, calibration is essential: the judge’s scores must be aligned with human judgments. Let _hi ∈_ [0 _,_ 1] be the human preference score for item _i_ and _h_[ˆ] _i_ be the judge’s predicted score. Calibration error is measured by the Expected Calibration Error (ECE) [254]:

> 🖼 [Figure: image omitted from PDF extraction]

where _Bb_ is the _b_ -th confidence bin, acc( _Bb_ ) is the fraction of items in the bin where the judge agrees with humans, and conf( _Bb_ ) is the mean judge confidence in that bin.

A well-calibrated judge satisfies E[ _h_[ˆ] _i | h_[ˆ] _i_ = _p_ ] = _p_ for all _p ∈_ [0 _,_ 1]. Calibration can be improved by temperature scaling: replacing the judge’s raw logit _z_ with _z/T_ where _T_ is tuned on a held-out calibration set to minimise negative log-likelihood.



## **14.3.2 Self-Instruct**

Self-Instruct [255] bootstraps instruction-following data from a seed set of human-written tasks. The algorithm:

1. Maintain a task pool initialised with 175 seed tasks.

2. Sample 8 tasks from the pool; use them as few-shot examples to prompt the LLM to generate new tasks.

3. Filter generated tasks: remove near-duplicates (ROUGE-L similarity _>_ 0 _._ 7 with any existing task), classify as classification vs. non-classification, and generate input–output instances.

4. Add accepted tasks to the pool.

5. Repeat until the desired pool size is reached.

## **Self-Instruct Prompt Template**

```
system_prompt="""
Comeupwithaseriesoftasks:
Task1:{ seed_task_1_instruction }
Task2:{ seed_task_2_instruction }
...
Task8:{ seed_task_8_instruction }
Task9:"""
```

The model completes the prompt, generating a new task instruction. A separate prompt then generates input–output pairs for the new task.

## **14.3.3 Evol-Instruct**

Evol-Instruct [256] evolves a seed instruction set by iteratively rewriting instructions to be more complex or diverse. Two evolution operators are applied:

- **In-depth evolution:** Add constraints, increase reasoning steps, concretise abstractions, deepen domain knowledge requirements.

- **In-breadth evolution:** Generate a new instruction on a related but different topic, increasing topic diversity.

An instruction is accepted if it passes an elimination filter: the evolved instruction must not be a simple copy, must not contain “I’m sorry” or similar refusals, and must not be shorter than the original.

## **14.3.4 Constitutional AI Data Generation**

Constitutional AI (CAI) [129] generates preference data by having the model critique and revise its own outputs according to a set of principles (the “constitution”). The pipeline:

1. **Supervised learning phase:** Sample a harmful prompt, generate an initial response, then prompt the model to critique the response according to a constitutional principle and revise it. Use the revised response as a supervised fine-tuning target.

2. **RL phase:** Generate pairs of responses (original vs. revised), use the model to label which is more constitutional, and train a preference model on these labels. Use the preference model as a reward signal for RLHF.

This approach generates preference data without human labelling of harmful content, reducing annotator exposure to distressing material.



## **14.3.5 Distillation for Evaluation Data**

A powerful teacher model (e.g., GPT-4) can generate high-quality evaluation data for training a smaller judge model. The distillation pipeline:

1. Collect a diverse set of prompts and model responses.

2. Use the teacher to generate detailed judgments (scores + rationales).

3. Fine-tune a smaller model on (prompt, response, judgment) triples.

4. Validate the student judge against held-out human annotations.

## **Distillation Bias**

A student judge distilled from a single teacher inherits the teacher’s biases, including verbosity bias (preferring longer responses), self-enhancement bias (if the teacher is also the model being evaluated), and positional bias. Always validate distilled judges against independent human annotations.

## **14.3.6 Arena-Style Pairwise Generation**

Chatbot Arena [257] generates evaluation data through a crowdsourced battle platform where users submit prompts and vote on which of two anonymised model responses they prefer. This produces a large-scale, naturally diverse dataset of pairwise preferences. The key design choices:

- **Anonymisation:** Model identities are hidden to prevent brand bias.

- **User-submitted prompts:** Ensures prompt diversity and real-world relevance.

- **Tie handling:** Users can declare a tie or indicate that both responses are bad.

- **Deduplication:** Near-duplicate prompts are filtered to prevent over-representation of common queries.
