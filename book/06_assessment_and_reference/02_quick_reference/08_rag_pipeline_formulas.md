---
title: "RAG Pipeline Formulas"
chapter: "Quick Reference"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "574–574"
file_path: "book/06_assessment_and_reference/02_quick_reference/08_rag_pipeline_formulas.md"
tags: []
---
## **28.8 RAG Pipeline Formulas**

_q · d_ Cosine similarity: sim( _q, d_ ) = (28.17) _∥q∥· ∥d∥_ Retrieval: _Dk_ = top- _kd∈C_ sim(embed( _q_ ) _,_ embed( _d_ )) (28.18) RAG generation: _P_ ( _y|q_ ) = _P_ LLM( _y | q, Dk_ ) (28.19) Chunking overlap: stride = chunk_size _−_ overlap (28.20) Reranker (cross-enc): score( _q, d_ ) = MLP(BERT([ _q_ ; _d_ ])) (28.21)
