---
title: "Transformer & Architecture Formulas"
chapter: "Quick Reference"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "572–572"
file_path: "book/06_assessment_and_reference/02_quick_reference/02_transformer_and_architecture_formulas.md"
tags: []
---
## **28.2 Transformer & Architecture Formulas**

|Self-Attention:|Attn(_Q, K, V_) = softmax(_QK⊤/_<br>�<br>_dk_)_· V_|||(28.11)|
|---|---|---|---|---|
|Multi-Head:|MHA(_X_) = Concat(head1_, . . . ,_head_h_)_W O,_|head_i_|=|Attn(_XW Q_<br>_i , XW K_<br>_i , XW V_<br>_i_ )|
|||||(28.12)|
|RoPE:|_f_(_xm, m_) =_xmeimθj,_<br>_θj_ = 10000_−_2_j/d_|||(28.13)|
|LoRA:|_W ′_ =_W_0+ (_α/r_)_· BA,_<br>_B ∈_R_d×r, A ∈_R_r×k_|||(28.14)|
|KD (soft targets):|_L_KD = (1_−α_)_L_CE(_y,_ˆ_y_) +_α T_ 2 _·_KL(_p_teacher<br>_T_|_∥p_student<br>_T_|)|(28.15)|
|FFN (SwiGLU):|FFN(_x_) = (Swish(_xW_1)_⊙xW_3)_W_2|||(28.16)|
