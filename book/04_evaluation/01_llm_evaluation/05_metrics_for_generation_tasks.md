---
title: "Metrics for Generation Tasks"
chapter: "LLM Evaluation"
part: "Part IV — Evaluation"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "275–278"
file_path: "book/04_evaluation/01_llm_evaluation/05_metrics_for_generation_tasks.md"
tags: []
---
## **14.5 Metrics for Generation Tasks**

Generation metrics quantify the quality of model outputs for tasks with reference answers or welldefined correctness criteria.

## **14.5.1 BLEU**

BLEU (Bilingual Evaluation Understudy) [261] measures _n_ -gram precision between a hypothesis _h_ and one or more references _R_ :

> 🖼 [Figure: image omitted from PDF extraction]

where _pn_ is the modified _n_ -gram precision, _wn_ = 1 _/N_ are uniform weights, and BP is the brevity penalty:

> 🖼 [Figure: image omitted from PDF extraction]

with _|r|_ being the length of the closest reference. Modified _n_ -gram precision clips each _n_ -gram count to its maximum count in any reference:

> 🖼 [Figure: image omitted from PDF extraction]

## **BLEU Limitations**

BLEU was designed for machine translation with multiple references. For open-ended generation with a single reference, BLEU scores are often near zero even for high-quality outputs. BLEU does not capture semantic similarity, penalises valid paraphrases, and is sensitive to tokenisation. Use



BLEU only when multiple diverse references are available and the task has low output diversity.

## **14.5.2 ROUGE**

ROUGE (Recall-Oriented Understudy for Gisting Evaluation) [262] is a family of recall-oriented metrics designed for summarisation:

> 🖼 [Figure: image omitted from PDF extraction]

> 🖼 [Figure: image omitted from PDF extraction]

where LCS denotes the longest common subsequence. ROUGE-1 and ROUGE-2 measure unigram and bigram recall; ROUGE-L captures sentence-level structure. The F-measure variant balances precision and recall:

> 🖼 [Figure: image omitted from PDF extraction]

with _β_ = 1 for equal weighting.

## **14.5.3 BERTScore**

BERTScore [263] computes token-level similarity using contextual embeddings from a pre-trained BERT model. Given hypothesis tokens **x** ˆ = _⟨x_ ˆ1 _, . . . ,_ ˆ _xm⟩_ and reference tokens **x** = _⟨x_ 1 _, . . . , xn⟩_ with embeddings **e** ˆ _i_ and **e** _j_ :

> 🖼 [Figure: image omitted from PDF extraction]

> 🖼 [Figure: image omitted from PDF extraction]

BERTScore correlates better with human judgments than BLEU and ROUGE, particularly for paraphrases and semantically equivalent but lexically different outputs. Importance weighting using inverse document frequency (IDF) further improves correlation:

> 🖼 [Figure: image omitted from PDF extraction]

## **14.5.4 METEOR**

METEOR [264] addresses BLEU’s recall blindness by computing an F-score over unigram matches, with additional modules for stemming and synonym matching:

> 🖼 [Figure: image omitted from PDF extraction]

where _F_ mean = _R_ 10+9 _PRP_[(recall-weighted][harmonic][mean)][and][the][fragmentation][penalty][Pen][=] 0 _._ 5 _·_ ( _c/um_ )[3] penalises non-contiguous matches ( _c_ = number of chunks, _um_ = number of matched unigrams).



## **14.5.5 Perplexity**

Perplexity measures how well a language model predicts a held-out text sequence _w_ 1 _, w_ 2 _, . . . , wT_ :

> 🖼 [Figure: image omitted from PDF extraction]

Lower perplexity indicates better predictive performance. Perplexity is useful for comparing models on the same tokenisation and test set, but is not directly comparable across models with different vocabularies or tokenisers. For evaluation purposes, perplexity is most useful as a sanity check and for detecting distribution shift.

## **14.5.6 Pass@k for Code**

For code generation, functional correctness is measured by executing generated code against test cases. The pass@ _k_ metric [265] estimates the probability that at least one of _k_ generated samples passes all tests:

> 🖼 [Figure: image omitted from PDF extraction]

where _n_ is the total number of samples generated per problem and _c_ is the number that pass. This unbiased estimator avoids the high variance of the naive estimator (which samples exactly _k_ solutions and checks if any pass). In practice, _n_ = 200 samples are generated and pass@1, pass@10, pass@100 are reported.

## **Pass@k Computation**

```
importnumpyasnp
fromscipy.specialimportcomb
defpass_at_k(n:int ,c:int ,k:int)->float:
"""Unbiasedestimatorforpass@k.
Args:
n:totalsamplesgeneratedperproblem
c:numberofsamplesthatpassalltests
k:numberofsamplestoconsider
"""
ifn-c<k:
return1.0
return1.0-comb(n-c,k,exact=True)/comb(n,k,exact=True)
#Example:200samples ,15pass ,computepass@1 ,pass@10 ,pass@100
forkin[1,10,100]:
score=pass_at_k(n=200,c=15,k=k)
print(f"pass@{k}:{score :.4f}")
#pass@1:0.0750
#pass@10:0.5391
#pass@100:0.9999
```

## **14.5.7 Exact Match and F1**

For extractive question answering (e.g., SQuAD), two standard metrics are:

- **Exact Match (EM):** Binary indicator of whether the predicted answer string exactly matches any gold answer after normalisation (lowercasing, removing articles and punctuation).

- **Token-level F1:** Treats prediction and gold answer as bags of tokens and computes the F1 score:

> 🖼 [Figure: image omitted from PDF extraction]



For multi-answer settings, the maximum F1 over all gold answers is reported.

**Table 14.3:** Summary of generation metrics: applicability and key properties.

|**Metric**|**Task**|**Reference-free?**|**Human correlation**|
|---|---|---|---|
|BLEU|Translation|No|Low–Medium|
|ROUGE|Summarisation|No|Medium|
|BERTScore|General NLG|No|High|
|METEOR|Translation|No|Medium–High|
|Perplexity|LM quality|Yes|Low|
|Pass@k|Code generation|No (tests)|Very high|
|Exact Match|Extractive QA|No|Very high|
|Token F1|Extractive QA|No|High|
