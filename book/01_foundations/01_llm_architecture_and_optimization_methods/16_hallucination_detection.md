---
title: "Hallucination Detection"
chapter: "LLM Architecture and Optimization Methods"
part: "Part I — Foundations"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "95–96"
file_path: "book/01_foundations/01_llm_architecture_and_optimization_methods/16_hallucination_detection.md"
tags: []
---
## **1.16 Hallucination Detection**

LLMs generate fluent text that may be factually incorrect—a phenomenon called **hallucination** [148]. This section covers basic detection methods at the model level (without external retrieval or multiagent verification).

## **1.16.1 Types of Hallucination**

## **Hallucination Taxonomy**

- **Intrinsic** : Contradicts the provided input/context (e.g., summary says the opposite of the source)

- **Extrinsic** : Generates claims that cannot be verified from the input and are factually wrong

- **Faithfulness** : Output diverges from the instruction or specified constraints

## **1.16.2 Detection Methods (Model-Level)**

**Table 1.20:** Basic hallucination detection methods that operate at the model level.

|**Method**|**Mechanism**|**Signal**|
|---|---|---|
|Token-level entropy|High entropy at generation time indi-|_H_(_P_(_xt_))_> τ_|
||cates uncertainty [149]||
|Sequence log-prob|Low average log-probability of the out-|1<br>_T_<br>�<br>_t_ log_P_(_xt_)|
||put suggests confabulation||
|Consistency sampling|Generate _N_ responses; low agreement|Contradiction rate|
||= likely hallucination [150]||
|Semantic entropy|Cluster meanings (not strings); high|Cluster diversity|
||semantic entropy = uncertain [151]||
|DoLA|Contrast logits between later vs. earlier|Layer divergence|
||layers; amplifes factual knowledge [152]||



**Semantic Entropy.** Kuhn et al. [151] observe that token-level entropy is unreliable (paraphrases have different tokens but same meaning). Instead, they generate multiple responses, cluster them by semantic equivalence (via NLI), and compute entropy over meaning clusters:

> 🖼 [Figure: image omitted from PDF extraction]

High SE means the model produces _semantically different_ answers—a strong hallucination signal.

**SelfCheckGPT.** Manakul et al. [150] detect hallucinations by checking self-consistency: generate multiple responses and verify whether claims in the main response are supported by the alternatives. If the model “disagrees with itself,” the claim is likely hallucinated. No external knowledge needed.

**DoLA (Decoding by Contrasting Layers).** Chuang et al. [152] observe that factual knowledge emerges in later transformer layers while earlier layers retain more generic/uncertain representations. DoLA contrasts the logit distributions between a later (“mature”) layer and an earlier (“premature”) layer at each decoding step:

> 🖼 [Figure: image omitted from PDF extraction]

By amplifying the signal from factual knowledge encoded in deeper layers, DoLA reduces hallucinations at inference time _without any retraining_ —requiring only a single additional forward pass through the contrasted layer. It is complementary to sampling-based methods and can be combined with them.



## **Limitations of Model-Level Detection**

These methods detect _uncertainty_ , not _incorrectness_ . A model can be confidently wrong (low entropy, consistent responses—but factually false). For reliable detection, combine with retrievalbased verification (RAG) or external fact-checking tools.
