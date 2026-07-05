---
title: "Comparison of Reasoning Models · Summary and Open Problems"
chapter: "RL for Large Reasoning Models"
part: "Part III — Reasoning"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "267–269"
file_path: "book/03_reasoning/01_rl_for_large_reasoning_models/08_comparison_of_reasoning_models.md"
tags: []
---
## **13.8 Comparison of Reasoning Models**

**Table 13.3:** Comparison of training methodologies for reasoning models.

|**Method**|**PRM**|**ORM**|**MCTS**|**Distill**|**Tool**|**Open**|
|---|---|---|---|---|---|---|
|OpenAI o1/o3|✓|✓|Unknown|–|✓|_×_|
|DeepSeek-R1|_×_|✓|_×_|✓|_×_|✓|
|QwQ / Qwen3|Partial|✓|_×_|_×_|✓|✓|
|AlphaProof|✓|✓|✓|–|✓|_×_|
|Math-Shepherd|✓|✓|_×_|–|_×_|✓|
|STaR / Quiet-STaR|_×_|✓|_×_|–|_×_|✓|



## **13.9 Summary and Open Problems**

The field of RL for reasoning models has advanced remarkably rapidly. Several key lessons have emerged:

1. **Verifiable rewards are sufficient** : For domains with ground-truth verification (math, code), outcome-only rewards are sufficient for RL to discover sophisticated reasoning strategies, without requiring process reward models.

2. **Test-time compute is a new axis** : Reasoning models introduce a new dimension of scaling— inference compute—that is roughly substitutable with training compute for hard reasoning tasks.

3. **Distillation is highly effective** : Large reasoning models can transfer their capabilities to much smaller models via supervised fine-tuning on generated chains, often outperforming direct RL training of small models.

4. **Emergent meta-cognition** : RL training on reasoning tasks produces emergent self-correction and verification behaviors that were not explicitly trained.



## **Open Problems in RL for Reasoning**

Several fundamental questions remain open:

- **Generalization** : Do reasoning capabilities trained on math/code transfer to other domains (scientific reasoning, planning, social reasoning)?

- **Faithfulness** : Are the generated reasoning chains causally responsible for the final answer, or are they post-hoc rationalizations?

- **Optimal search** : What is the optimal search strategy during inference—beam search, MCTS, or something else?

- **Reward design** : For domains without ground-truth verifiers, how can we design reliable reward signals for reasoning?

- **Overthinking** : How can models learn to allocate the _right_ amount of thinking—neither too little nor too much?

- **Compositional reasoning** : Can RL-trained reasoning models solve problems that require composing multiple distinct reasoning skills?

The development of reasoning models represents a paradigm shift: from language models that _know_ things to language models that can _figure things out_ . The RL methods described in this section are the primary engine driving this shift, and their continued development is likely to be a central focus of AI research in the coming years.


## **Part IV**

## **Evaluation**


## **Chapter 14**

## **LLM Evaluation**

Evaluation is the backbone of any rigorous machine learning pipeline, yet it is perhaps the most underappreciated component in the development of large language models. Unlike classical supervised learning, where a held-out test set with ground-truth labels provides a clean signal, evaluating LLMs requires grappling with open-ended generation, subjective quality judgments, multi-step reasoning chains, and the ever-present risk of benchmark contamination. This section provides a systematic treatment of the evaluation landscape: from the taxonomy of evaluation types and the mechanics of human annotation, through the mathematics of ranking metrics and the practicalities of LLM-as-judge, to the pitfalls that silently corrupt evaluation pipelines.

## **Why Evaluation is Hard for LLMs**

**Three fundamental challenges** distinguish LLM evaluation from classical ML evaluation:

1. **Output space is unbounded.** A language model can produce any string; there is rarely a single correct answer.

2. **Quality is multidimensional.** Helpfulness, factuality, safety, coherence, and style are distinct axes that may trade off against each other.

3. **Evaluation is itself a language task.** Judging whether a response is good requires understanding, which means evaluation is susceptible to the same failure modes as generation.
