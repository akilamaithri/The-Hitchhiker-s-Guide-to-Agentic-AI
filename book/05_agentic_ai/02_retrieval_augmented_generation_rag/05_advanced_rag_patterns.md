---
title: "Advanced RAG Patterns"
chapter: "Retrieval-Augmented Generation (RAG)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "295–298"
file_path: "book/05_agentic_ai/02_retrieval_augmented_generation_rag/05_advanced_rag_patterns.md"
tags: []
---
## **16.5 Advanced RAG Patterns**

## **16.5.1 Query Transformation**

Raw user queries are often ambiguous, too short, or poorly matched to document language. Query transformation techniques improve retrieval before the search step.

**HyDE (Hypothetical Document Embeddings) [286].** Instead of embedding the query directly, generate a _hypothetical answer_ and embed that:

> 🖼 [Figure: image omitted from PDF extraction]

The intuition: a hypothetical answer is in the same linguistic register as real documents, reducing the query-document distribution gap.

**Step-Back Prompting.** For specific questions, first generate a more general “step-back” question, retrieve for both, and combine the contexts. Example: “What is the boiling point of ethanol at 2 atm?” _→_ step-back: “What factors affect the boiling point of liquids?”

**Multi-Query Generation.** Generate _M_ diverse reformulations of the query, retrieve for each, and union the results:

```
fromlangchain.retrievers.multi_queryimportMultiQueryRetriever
fromlangchain_openaiimportChatOpenAI
retriever=MultiQueryRetriever .from_llm(
retriever=vectorstore.as_retriever( search_kwargs ={"k":5}),
llm=ChatOpenAI(temperature =0.7) ,
include_original =True ,#alsoretrievefororiginalquery
)
#Internallygenerates3queryvariants ,retrievesforeach ,deduplicates
docs=retriever. get_relevant_documents (query)
```

**Listing 16.5:** Multi-query retrieval



## **16.5.2 Re-Ranking**

After initial retrieval of top- _k_ candidates, a _cross-encoder_ re-ranker scores each query-document pair jointly (attending to both simultaneously), producing much more accurate relevance scores at the cost of higher latency:

> 🖼 [Figure: image omitted from PDF extraction]

Cross-encoders cannot be used for first-stage retrieval (no pre-computed document embeddings), but are ideal for re-ranking a small candidate set (typically _k_ = 20–100).

```
fromsentence_transformersimportCrossEncoder
```

```
reranker=CrossEncoder("BAAI/bge -reranker -large")
```

```
defrerank(query:str ,docs:list[str],top_n:int=5)->list[str]:
pairs=[(query ,doc)fordocindocs]
scores=reranker.predict(pairs)
ranked=sorted(zip(scores ,docs),reverse=True)
return[docfor_,docinranked [: top_n ]]
```

**Listing 16.6:** Cross-encoder re-ranking with BGE

## **16.5.3 Contextual Compression**

Retrieved chunks often contain irrelevant sentences surrounding the relevant passage. Contextual compression uses an LLM to extract only the relevant portions:

```
fromlangchain.retrieversimportContextualCompressionRetriever
fromlangchain.retrievers. document_compressorsimportLLMChainExtractor
```

```
compressor=LLMChainExtractor .from_llm(llm)
compression_retriever=ContextualCompressionRetriever (
base_compressor =compressor ,
base_retriever =vectorstore.as_retriever ()
)
compressed_docs=compression_retriever . get_relevant_documents (query)
```

**Listing 16.7:** LLM-based contextual compression

## **16.5.4 Self-RAG**

Self-RAG [287] trains a single model to (1) decide _whether_ to retrieve, (2) generate with or without retrieval, and (3) _critique_ its own output using special reflection tokens:

- `[Retrieve]` : should the model retrieve additional passages?

- `[IsRel]` : is the retrieved passage relevant to the query?

- `[IsSup]` : does the generated statement follow from the retrieved passage?

- `[IsUse]` : is the overall response useful?

The model is trained end-to-end to predict these tokens alongside the response, enabling finegrained control over retrieval and self-grading.

## **16.5.5 CRAG: Corrective RAG**

CRAG [288] adds a _retrieval evaluator_ that grades retrieved documents and triggers corrective actions:



1. Retrieve top- _k_ documents

2. Grade each document: **Correct** / **Ambiguous** / **Incorrect**

3. If all documents are incorrect or ambiguous _→_ fall back to web search

4. If some documents are correct _→_ use knowledge refinement (strip irrelevant sentences)

5. Generate answer from refined context

## **16.5.6 Adaptive RAG**

Adaptive RAG [289] routes queries to different retrieval strategies based on predicted complexity:

- **No retrieval** : simple factual queries the model can answer from parameters

- **Single-step RAG** : standard retrieve-then-generate for moderate queries

- **Multi-step RAG** : iterative retrieval for complex multi-hop questions

A lightweight classifier trained on query complexity labels routes each incoming query.

## **16.5.7 Graph RAG**

Microsoft’s Graph RAG [290] constructs a _knowledge graph_ from the document corpus and uses community detection to generate hierarchical summaries:

1. **Entity extraction** : LLM extracts entities and relationships from each chunk

2. **Graph construction** : build a graph _G_ = ( _V, E_ ) where nodes are entities and edges are relationships

3. **Community detection** : apply Leiden algorithm to find communities at multiple resolutions

4. **Community summaries** : LLM generates a summary for each community

5. **Query** : for global queries, map-reduce over community summaries; for local queries, use standard vector search

## **When to Use Graph RAG**

Graph RAG excels at _global_ queries that require synthesizing information across many documents (“What are the main themes in this corpus?”) but is expensive to build and maintain. Standard RAG is better for _local_ queries (“What did document X say about topic Y?”).

## **16.5.8 RAG-Fusion**

RAG-Fusion [291] generates multiple search queries from the original, retrieves for each, and fuses the ranked lists using RRF (Equation 16.8):

```
defreciprocal_rank_fusion (ranked_lists :list[list[str]],k:int=60)->list[str
]:
"""FusemultiplerankeddocumentlistsusingRRF."""
scores:dict[str ,float]={}
forrankedinranked_lists:
forrank ,doc_idinenumerate(ranked ,start =1):
scores[doc_id]=scores.get(doc_id ,0.0)+1.0/(k+rank)
returnsorted(scores ,key=scores.get ,reverse=True)
defrag_fusion(query:str ,retriever ,llm ,n_queries:int=4)->str:
#Step1:Generatequeryvariants
variants=generate_query_variants (query ,llm ,n=n_queries)
```



```
#Step2:Retrieveforeachvariant
all_ranked=[retriever.retrieve(q)forqin[query]+variants]
#Step3:FusewithRRF
fused_docs=reciprocal_rank_fusion (all_ranked)
#Step4:Generateanswer
returngenerate_answer (query ,fused_docs [:5] ,llm)
```

**Listing 16.8:** RAG-Fusion with RRF
