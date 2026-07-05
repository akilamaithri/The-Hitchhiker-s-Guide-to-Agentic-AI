---
title: "Motivation and Problem Statement"
chapter: "Retrieval-Augmented Generation (RAG)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "286–287"
file_path: "book/05_agentic_ai/02_retrieval_augmented_generation_rag/01_motivation_and_problem_statement.md"
tags: []
---
## **16.1 Motivation and Problem Statement**

## **Why LLMs Need External Knowledge**

Large language models store knowledge _parametrically_ —compressed into billions of weights during training. This creates three fundamental limitations:

1. **Hallucination** : Models confidently generate plausible-sounding but factually incorrect statements when queried beyond their reliable knowledge boundary.

2. **Knowledge Staleness** : Training data has a cutoff date; models cannot know about events, papers, or product updates that occurred after training.

3. **Domain Specificity** : General-purpose models lack deep knowledge of proprietary codebases, internal documents, specialized regulations, or enterprise data.

## **16.1.1 Parametric vs. Non-Parametric Knowledge**

We can formalize the distinction between the two knowledge sources. Let _Mθ_ denote a language model with parameters _θ_ , and let _D_ = _{d_ 1 _, d_ 2 _, . . . , dN }_ be an external document corpus. The probability of generating answer _a_ given query _q_ under each paradigm is:

> 🖼 [Figure: image omitted from PDF extraction]

> 🖼 [Figure: image omitted from PDF extraction]

where _P_ ret( _d | q, D_ ) is the retrieval distribution over documents. RAG marginalizes over retrieved evidence, grounding generation in non-parametric knowledge.

## **The Library Analogy**

Think of a parametric LLM as a scholar who has memorized an enormous library but graduated years ago. RAG gives that scholar a library card—they can look things up in real time, cite sources, and acknowledge when they need to check a reference rather than guessing from memory.



## **16.1.2 When to Use RAG vs. Fine-Tuning vs. Long Context**

**Table 16.1:** Decision guide: RAG vs. Fine-Tuning vs. Long Context

|**Criterion**|**RAG**|**Fine-Tuning**|**Long Context**|**RAG + FT**|
|---|---|---|---|---|
|Knowledge updates frequently|✓|_×_|_×_|✓|
|Need citations / grounding|✓|_×_|✓|✓|
|Proprietary large corpus|✓|_×_|_×_|✓|
|Adapt style / format|_×_|✓|_×_|✓|
|Teach new reasoning skills|_×_|✓|_×_|✓|
|Corpus fts in context window|_×_|_×_|✓|_×_|
|Low latency required|_×_|✓|_×_|_×_|



## **Common Misconception**

RAG is _not_ a replacement for fine-tuning. Fine-tuning teaches the model _how_ to reason and respond; RAG provides _what_ to reason about. They are complementary. A model fine-tuned to follow instructions well will use retrieved context more effectively than a base model.
