---
title: "Decoding Methods"
chapter: "Quick Reference"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "572–573"
file_path: "book/06_assessment_and_reference/02_quick_reference/03_decoding_methods.md"
tags: []
---
## **28.3 Decoding Methods**

|**Method**|**Formula / Rule**|||**Key Param**|
|---|---|---|---|---|
|Greedy|_yt_ = arg max_v P_(_v|y<t_)|||—|
|Beam search|Keep top-_B_ partial|sequences||_B_ = 4–8|
||by joint probability||||
|Temperature|_P ′_(_v_) = softmax(logit_v/T_)|||_T ∈_[0_._1_,_1_._5]|
|Top-_k_|Zero out all but top-_k_ logits,|||_k_ = 40–100|
||renormalize||||
|Top-_p_ (nucleus)|Keep<br>smallest|set|_V ′_|_p_= 0_._9–0_._95|
||s.t. �<br>_v∈V ′ P_(_v_)_≥p_||||
|Min-_p_|Keep tokens with|_P_(_v_)|_≥_|_p_min = 0_._05–0_._1|
||_p_min_· P_(_v_max)||||
|Repetition penalty|logit_v_<br>_←_<br>logit_v/θ_|if _v_|ap-|_θ_ = 1_._1–1_._3|
||peared before||||
