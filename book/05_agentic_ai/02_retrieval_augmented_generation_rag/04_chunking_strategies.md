---
title: "Chunking Strategies"
chapter: "Retrieval-Augmented Generation (RAG)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "293–295"
file_path: "book/05_agentic_ai/02_retrieval_augmented_generation_rag/04_chunking_strategies.md"
tags: []
---
## **16.4 Chunking Strategies**

Chunking is the process of splitting documents into segments that are (1) small enough to fit in an embedding model’s context window, (2) semantically coherent, and (3) contain enough context to be useful when retrieved in isolation.



## **16.4.1 Fixed-Size Chunking with Overlap**

The simplest strategy: split every _W_ tokens with an overlap of _O_ tokens between consecutive chunks.

```
fromlangchain.text_splitterimportRecursiveCharacterTextSplitter
splitter=RecursiveCharacterTextSplitter (
chunk_size =512,#tokensperchunk
chunk_overlap =64,#overlaptopreservecontextacrossboundaries
length_function =len ,
separators =["\n\n","\n",".","",""]
)
chunks=splitter. split_documents (documents)
```

**Listing 16.2:** Fixed-size chunking with overlap

**Overlap formula** : For a document of length _L_ tokens, the number of chunks is:

> 🖼 [Figure: image omitted from PDF extraction]

## **16.4.2 Semantic Chunking**

Rather than splitting at fixed intervals, semantic chunking splits at _topic boundaries_ detected by measuring embedding similarity between consecutive sentences:

```
fromlangchain_experimental .text_splitterimportSemanticChunker
fromlangchain_openaiimportOpenAIEmbeddings
```

```
chunker=SemanticChunker (
embeddings= OpenAIEmbeddings (),
breakpoint_threshold_type ="percentile",#or" standard_deviation "
breakpoint_threshold_amount =95,#splitattop5%dissimilarity
)
chunks=chunker. split_documents (documents)
```

**Listing 16.3:** Semantic chunking via embedding similarity

## **16.4.3 Document-Structure-Aware Chunking**

For structured documents (Markdown, HTML, code), split at natural boundaries:

- **Markdown** : split at `##` headers, preserving section context

- **HTML** : split at `<section>` , `<article>` , `<p>` tags

- **Code** : split at function/class definitions, preserving imports in each chunk

- **Tables** : keep entire tables as single chunks; never split mid-row

## **16.4.4 Parent-Child Chunking**

A powerful pattern that decouples retrieval granularity from generation context:

1. **Index small child chunks** (e.g., 128 tokens) for precise retrieval

2. **Return large parent chunks** (e.g., 512 tokens) to the LLM for richer context

```
fromlangchain.retrieversimportParentDocumentRetriever
fromlangchain.storageimportInMemoryStore
fromlangchain.text_splitterimportRecursiveCharacterTextSplitter
```



```
parent_splitter=RecursiveCharacterTextSplitter (chunk_size =2000)
child_splitter=RecursiveCharacterTextSplitter (chunk_size =400)
retriever=ParentDocumentRetriever (
vectorstore=vectorstore ,
docstore=InMemoryStore (),
child_splitter =child_splitter ,
parent_splitter =parent_splitter ,
)
retriever. add_documents(documents)
```

**Listing 16.4:** Parent-child chunking with LangChain

## **16.4.5 Empirical Guidelines for Chunk Size**

**Table 16.3:** Chunk size recommendations by use case

|**Use Case**|**Recommended Chunk Size**|**Overlap**|
|---|---|---|
|Factoid QA (precise facts)|128–256 tokens|20–32 tokens|
|Summarization / synthesis|512–1024 tokens|64–128 tokens|
|Code retrieval|Full function|None|
|Legal / regulatory documents|Paragraph-level|1 sentence|
|Conversational / chat|256–512 tokens|32–64 tokens|
