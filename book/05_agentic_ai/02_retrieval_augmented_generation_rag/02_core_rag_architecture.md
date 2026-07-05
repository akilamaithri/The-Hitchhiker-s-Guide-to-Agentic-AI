---
title: "Core RAG Architecture · Retrieval Methods"
chapter: "Retrieval-Augmented Generation (RAG)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "287–293"
file_path: "book/05_agentic_ai/02_retrieval_augmented_generation_rag/02_core_rag_architecture.md"
tags: []
---
## **16.2 Core RAG Architecture**

A standard RAG system consists of two phases: an **offline indexing pipeline** that processes and stores documents, and an **online retrieval-generation pipeline** that serves queries.

## **16.2.1 Full Pipeline Diagram**

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 16.1:** End-to-end RAG architecture. The offline pipeline (blue) indexes documents once; the online pipeline (green/orange) serves each query at inference time.

## **16.2.2 Indexing Pipeline**

**Document Loading.** Documents arrive in heterogeneous formats (PDF, HTML, Markdown, DOCX, code). Loaders extract clean text and preserve metadata (source URL, page number, section title, timestamp) that will be stored alongside embeddings for filtering and citation.

**Chunking.** Long documents must be split into chunks that fit within the embedding model’s context window (typically 512 tokens) and are semantically coherent. Chunking strategy is one of the highest-impact decisions in RAG system design (see Section 16.4).

**Embedding.** Each chunk _ci_ is encoded into a dense vector **e** _i_ = _fϕ_ ( _ci_ ) _∈_ R _[d]_ using an embedding model _fϕ_ . These vectors are stored in a vector database alongside the original text and metadata.



## **16.2.3 Retrieval**

Given a query _q_ , the retrieval step encodes it as **q** = _fϕ_ ( _q_ ) and finds the _k_ most similar chunks by cosine similarity:

> 🖼 [Figure: image omitted from PDF extraction]

The top- _k_ chunks _Ck_ = _{c_ (1) _, . . . , c_ ( _k_ ) _}_ are returned as context.

## **16.2.4 Generation**

Retrieved chunks are injected into a prompt template:

```
SYSTEM_PROMPT="""Youareahelpfulassistant.AnswerthequestionusingONLY
theprovidedcontext.Ifthecontextdoesnotcontainenoughinformation ,
saysoexplicitly.Citeyoursourcesusing[DocN]notation."""
```

```
defbuild_rag_prompt (query:str ,chunks:list[dict ])->str:
context_str="\n\n".join(
f"[Doc{i+1}](Source:{c[’source ’]},Page:{c.get(’page ’,’N/A ’)})\n{c[’
text ’]}"
fori,cinenumerate(chunks)
)
returnf"""{SYSTEM_PROMPT}
Context:
{context_str}
Question:{query}
Answer:"""
```

**Listing 16.1:** Standard RAG prompt template

## **16.3 Retrieval Methods**

## **16.3.1 Sparse Retrieval: BM25 and TF-IDF**

Sparse retrieval methods represent documents and queries as high-dimensional sparse vectors over the vocabulary. The classic BM25 scoring function [273] for document _d_ given query _q_ with terms _t_ 1 _, . . . , tn_ is:

> 🖼 [Figure: image omitted from PDF extraction]

where _f_ ( _ti, d_ ) is term frequency, _|d|_ is document length, avgdl is average document length, and _k_ 1 _∈_ [1 _._ 2 _,_ 2 _._ 0], _b_ = 0 _._ 75 are tuning parameters.

## **When Sparse Retrieval Still Wins**

- **Exact keyword matching** : product codes, error codes, proper nouns, rare terms

- **Low-resource domains** : insufficient training data for dense models

- **Interpretability** : easy to debug why a document was retrieved

- **Speed** : no GPU required; scales to billions of documents with inverted indices

- **Out-of-vocabulary terms** : new terminology not seen during embedding training



## **16.3.2 Dense Retrieval: DPR**

Dense Passage Retrieval (DPR) [274] uses two separate BERT-based encoders—a _query encoder EQ_ and a _passage encoder EP_ —trained with contrastive loss to place relevant query-passage pairs close together in embedding space.

## **Bi-Encoder Architecture.**

> 🖼 [Figure: image omitted from PDF extraction]

**Training with In-Batch Negatives.** Given a batch of _B_ query-passage pairs _{_ ( _qi, p_[+] _i_[)] _[}] i[B]_ =1[,][the] contrastive loss treats all other passages in the batch as negatives:

> 🖼 [Figure: image omitted from PDF extraction]

where _τ_ is a temperature hyperparameter. Hard negatives (passages that are lexically similar but semantically irrelevant) are crucial for training strong retrievers.

**Approximate Nearest Neighbor Search.** At scale, exhaustive search over millions of embeddings is infeasible. FAISS [275] (Facebook AI Similarity Search) provides efficient approximate nearest neighbor (ANN) search using:

- **IVF (Inverted File Index)** : cluster vectors into Voronoi cells; search only nearby cells

- **HNSW (Hierarchical Navigable Small World)** [276]: graph-based index with _O_ (log _N_ ) search

- **PQ (Product Quantization)** : compress vectors to reduce memory footprint

## **16.3.3 Hybrid Retrieval with Reciprocal Rank Fusion**

Hybrid retrieval combines sparse and dense scores. A simple linear combination is:

> 🖼 [Figure: image omitted from PDF extraction]

However, scores from different systems are not directly comparable. **Reciprocal Rank Fusion (RRF)** [277] avoids this by operating on ranks rather than scores:

> 🖼 [Figure: image omitted from PDF extraction]

where _R_ is the set of ranked lists (e.g., BM25 ranking and dense ranking), rank _r_ ( _d_ ) is the rank of document _d_ in list _r_ , and _k_ = 60 is a smoothing constant that reduces the impact of very high-ranked documents.

## **RRF Calculation**

Suppose BM25 ranks document _d_ at position 3, and dense retrieval ranks it at position 7. With _k_ = 60:

> 🖼 [Figure: image omitted from PDF extraction]



## **16.3.4 Learned Sparse Retrieval: SPLADE and SPLADEv2**

## **Why SPLADE?**

Traditional sparse retrieval (BM25) relies on exact lexical matching — it fails when the query says “car” but the document says “automobile.” Dense retrieval (DPR) captures semantics but loses interpretability, requires GPU at query time, and produces large indexes. **SPLADE** gets the best of both worlds: sparse vectors (fast inverted-index lookup like BM25) with learned semantic expansion (handles synonyms and related concepts like dense models).

**SPLADE (v1) — Core Idea.** SPLADE (Sparse Lexical and Expansion Model) [278] uses a pre-trained masked language model (e.g., BERT/DistilBERT) to produce a sparse vector over the _entire vocabulary_ for each document or query. The key insight: the MLM head already knows which words are semantically related to each position in a text — SPLADE repurposes this knowledge as term importance weights.

**Architecture.** Given input text _x_ = [ _x_ 1 _, . . . , xn_ ]:

1. Pass through a transformer encoder to get contextual representations **H** _∈_ R _[n][×|V|]_ via the MLM head

2. Aggregate across positions and apply a saturating activation:

> 🖼 [Figure: image omitted from PDF extraction]

where **H** _i_ [ _t_ ] is the MLM logit for vocabulary token _t_ at input position _i_ .

- The log(1 + _·_ ) saturation prevents any single term from dominating (similar to TF saturation in BM25)

- The ReLU ensures sparsity — most vocabulary terms get weight zero

- The max pooling across positions captures the strongest signal for each term from any position in the text

- **Expansion** : Even tokens _not present_ in the original text can get non-zero weight (e.g., a document about “neural networks” may get weight for “deep learning,” “AI,” “backpropagation”)

**Scoring.** Query and document are each mapped to sparse vectors **w** _[q] ,_ **w** _[d] ∈_ R _[|V|]_ . The relevance score is a simple dot product:

> 🖼 [Figure: image omitted from PDF extraction]

Because both vectors are sparse (typically 20–200 non-zero entries out of 30K vocabulary), this can be computed efficiently using standard inverted indexes (Lucene, Anserini) — no GPU needed at query time.

**Training.** SPLADE is trained with contrastive learning (in-batch negatives + hard negatives) plus two regularization terms:

> 🖼 [Figure: image omitted from PDF extraction]

The _L_ 1 penalties on query and document representations encourage sparsity — without them, the model would learn dense representations that defeat the purpose.



**SPLADEv2 — Key Improvements.** SPLADEv2 [279] introduces several refinements that significantly improve efficiency and effectiveness:

1. **Distillation from cross-encoder** : Instead of training only on binary relevance labels, SPLADEv2 uses a cross-encoder teacher (e.g., MonoT5 [280]) to provide soft relevance scores. This gives richer training signal:

> 🖼 [Figure: image omitted from PDF extraction]

2. **Separate query/document encoders** : SPLADEv2 uses different sparsity targets for queries vs. documents. Queries are encouraged to be _more sparse_ (faster lookup) while documents can be slightly denser (pre-computed offline):

> 🖼 [Figure: image omitted from PDF extraction]

3. **FLOPS regularization** : Instead of simple _L_ 1, SPLADEv2 introduces a FLOPS-aware regularizer that directly penalizes the expected retrieval cost:

> 🖼 [Figure: image omitted from PDF extraction]

   - where _at_ is the mean activation for term _t_ across the batch. This penalizes terms that are non-zero for many documents (high posting list length = slow retrieval).

4. **Efficient backbone** : Uses DistilBERT (66M params) instead of BERT-base (110M), halving encoding time with minimal quality loss.

## **SPLADE vs. SPLADEv2 Comparison**

> 🖼 [Figure: image omitted from PDF extraction]

**----- Start of picture text -----**<br>
Aspect SPLADE (v1) SPLADEv2<br>Training signal Binary relevance + hard negatives Cross-encoder distillation<br>Sparsity control L 1 regularization FLOPS-aware regularization<br>Query/doc symmetry Same encoder, same λ Asymmetric (sparser queries)<br>Backbone BERT-base (110M) DistilBERT (66M)<br>MRR@10 (MS MARCO [281]) 34.0 36.8<br>Avg non-zero terms/doc ∼ 200 ∼ 120 (40% sparser)<br>**----- End of picture text -----**<br>


## **When to Use SPLADE**

- **Use SPLADE/v2 when** : You need semantic retrieval without GPU at query time, your infrastructure already has inverted indexes (Elasticsearch, Lucene), or you need interpretable relevance scores (you can inspect which expanded terms matched).

- **Prefer dense retrieval when** : You have GPU budget for query encoding, need multilingual support (dense models transfer better), or your queries are very short (1–2 words where expansion helps less).

- **Best practice** : Use SPLADEv2 as the first-stage retriever + cross-encoder reranker for top- _k_ . This matches or beats dense retrieval pipelines at lower latency.

## **16.3.5 ColBERT: Late Interaction**

ColBERT [282] encodes queries and documents into _sets_ of token-level embeddings and uses a _MaxSim_ operator for scoring:

> 🖼 [Figure: image omitted from PDF extraction]

This late interaction mechanism is more expressive than single-vector bi-encoders while being far faster than cross-encoders, since document embeddings are pre-computed offline.



**Architecture.** Both the query encoder _EQ_ and document encoder _ED_ are BERT-based models that produce _per-token_ embeddings (not a single [CLS] vector). Each token embedding is projected to a lower dimension (typically 128) via a linear layer:

> 🖼 [Figure: image omitted from PDF extraction]

**Training.** ColBERT is trained with a pairwise softmax cross-entropy loss over positive and negative passages. Given a query _q_ , a positive passage _d_[+] , and a set of negative passages _{d[−]_ 1 _[, . . . , d][−] N[}]_[:]

> 🖼 [Figure: image omitted from PDF extraction]

where _s_ ( _q, d_ ) is the MaxSim score from Equation 16.15. Negatives are sourced from:

- **In-batch negatives** : Other passages in the same training batch (free, abundant)

- **Hard negatives** : Passages retrieved by BM25 that are lexically similar but semantically irrelevant (most impactful for quality)

- **Distillation negatives** (ColBERTv2 [283]): Use a cross-encoder teacher to mine the hardest negatives and distill its scores into ColBERT

**Indexing and Serving.** At index time, all document token embeddings are pre-computed and stored (with optional compression via residual quantization in ColBERTv2). At query time, only the query tokens are encoded live, and MaxSim is computed against the stored document embeddings. This separation enables:

- **Offline document encoding** : Encode once, serve many queries

- **PLAID indexing** [283]: Cluster document embeddings, use centroids for initial candidate retrieval, then compute exact MaxSim only on candidates—reducing latency by 5–10 _×_

- **Index size** : _|d| ×_ 128 floats per document (larger than single-vector methods but compressible to _∼_ 2 bytes/dimension with quantization)

## **16.3.6 Retrieval Method Comparison**

**Table 16.2:** Comparison of retrieval methods across key dimensions

|**Method**|**Latency**|**Accuracy**|**Index Size**|**GPU**|**Best For**|
|---|---|---|---|---|---|
|TF-IDF [284]|Very Low|Low|Small|No|Baseline, exact match|
|BM25 [273]|Very Low|Medium|Small|No|Keyword search, rare terms|
|DPR / bi-encoder [274]|Low|High|Large|Yes|Semantic similarity|
|SPLADE [278]|Low|High|Medium|Yes|Hybrid accuracy + speed|
|ColBERT [282]|Medium|Very High|Very Large|Yes|High-accuracy retrieval|
|Cross-encoder [285]|High|Highest|N/A|Yes|Re-ranking top-_k_|
|Hybrid (RRF) [277]|Low|Very High|Large|Yes|Production systems|
