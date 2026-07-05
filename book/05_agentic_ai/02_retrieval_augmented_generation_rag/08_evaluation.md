---
title: "Evaluation"
chapter: "Retrieval-Augmented Generation (RAG)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "305–307"
file_path: "book/05_agentic_ai/02_retrieval_augmented_generation_rag/08_evaluation.md"
tags: []
---
## **16.8 Evaluation**

Evaluating a RAG system is harder than evaluating retrieval or generation in isolation, because errors can originate at _any stage_ of the pipeline—and they compound. A perfect generator cannot compensate for irrelevant retrievals, and a perfect retriever is wasted if the generator hallucinates or ignores the context.

Effective RAG evaluation therefore operates at **three levels** :

1. **Retrieval quality** : Did the retriever surface the right passages? (Recall, Precision, MRR, NDCG)

2. **Generation quality** : Is the answer correct, faithful to the retrieved context, and complete? (Correctness, Faithfulness, Answer Relevance)

3. **End-to-end quality** : Does the full system satisfy the user? (Human preference, task success rate, latency-adjusted utility)

A common failure mode is optimizing only one level—for example, maximizing Recall@ _K_ with large _K_ fills the context with marginally relevant passages that actually _degrade_ generation quality. The metrics below cover both retrieval and generation, enabling practitioners to diagnose which stage is the bottleneck.

## **16.8.1 Retrieval Metrics**

Let _Rk_ be the set of retrieved documents at rank _k_ , and _R[∗]_ be the set of relevant documents.

## **Recall@K.**

> 🖼 [Figure: image omitted from PDF extraction]



## **Mean Reciprocal Rank (MRR).**

> 🖼 [Figure: image omitted from PDF extraction]

where rank _i_ is the rank of the first relevant document for query _i_ .

## **Normalized Discounted Cumulative Gain (NDCG@K).**

> 🖼 [Figure: image omitted from PDF extraction]

where rel _i ∈{_ 0 _,_ 1 _,_ 2 _, . . .}_ is the graded relevance of the _i_ -th result and IDCG is the ideal (perfect) DCG.

## **16.8.2 Generation Metrics**

**Faithfulness.** Measures whether the generated answer is _grounded_ in the retrieved context—i.e., every claim in the answer can be attributed to a retrieved document. Evaluated by an LLM judge:

> 🖼 [Figure: image omitted from PDF extraction]

**Answer Relevance.** Measures whether the answer addresses the question. Computed by generating questions from the answer and measuring similarity to the original query:

> 🖼 [Figure: image omitted from PDF extraction]

where _q_ ˆ _i_ are questions generated from the answer.

## **Context Precision and Recall.**

> 🖼 [Figure: image omitted from PDF extraction]

## **16.8.3 RAGAs Framework**

RAGAs (Retrieval Augmented Generation Assessment) [297] provides a reference-free evaluation framework using LLM judges:

```
fromragasimportevaluate
fromragas.metricsimport(
faithfulness ,
answer_relevancy ,
context_precision ,
context_recall ,
answer_correctness ,
)
fromdatasetsimportDataset
eval_dataset=Dataset.from_dict ({
"question":questions ,
"answer":generated_answers ,
"contexts":retrieved_contexts ,#listoflists
"ground_truth":reference_answers ,
```



```
})
results=evaluate(
dataset=eval_dataset ,
metrics =[
faithfulness ,
answer_relevancy ,
context_precision ,
context_recall ,
answer_correctness ,
],
)
print(results.to_pandas ())
```

**Listing 16.12:** RAGAs evaluation (v0.1 API; v0.2+ uses `user_input` , `response` , `retrieved_contexts` , `reference` )

## **16.8.4 Common Failure Modes**

## **RAG Failure Modes to Monitor**

1. **Retrieval Miss** : The relevant document exists in the corpus but is not retrieved. Causes: poor chunking, embedding model mismatch, query-document vocabulary gap.

2. **Context Poisoning** : Retrieved documents contain misleading or contradictory information that causes the model to generate incorrect answers.

3. **Lost-in-the-Middle** : LLMs attend more strongly to the beginning and end of long contexts; relevant information in the middle may be ignored [298].

4. **Over-Retrieval** : Too many retrieved chunks dilute the relevant signal and increase latency and cost.

5. **Hallucination Despite Retrieval** : Model ignores retrieved context and generates from parametric memory, especially when context contradicts training data.

6. **Citation Fabrication** : Model attributes claims to documents that do not support them.
