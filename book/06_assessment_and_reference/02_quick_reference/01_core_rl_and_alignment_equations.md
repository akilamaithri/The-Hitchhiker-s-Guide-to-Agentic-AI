---
title: "Core RL & Alignment Equations"
chapter: "Quick Reference"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "572–572"
file_path: "book/06_assessment_and_reference/02_quick_reference/01_core_rl_and_alignment_equations.md"
tags: []
---
## **28.1 Core RL & Alignment Equations**

||PPO Clip:|_L_=E[min(_rt_ ˆ_At,_clip(_rt,_1_±ϵ_)ˆ_At_)]_,_<br>_rt_ =_πθ_(_at|st_)_/π_old(_at|st_)|(28.1)|
|---|---|---|---|
||DPO:|_L_=_−_E[log_σ_(_β_log _πθ_(_yw|x_)<br>_π_ref(_yw|x_) _−β_log _πθ_(_yl|x_)<br>_π_ref(_yl|x_))]|(28.2)|
||GRPO:|ˆ_Ai_ = (_ri −µG_)_/σG,_<br>then PPO clip update (no critic)|(28.3)|
||KTO:|_L_=_λw_(1_−v_(_yw_)) +_λl · v_(_yl_)_,_<br>_v_ =_σ_(_β_log(_πθ/π_ref)_−z_)|(28.4)|
||IPO:|_L_=E[(log(_πθ_(_yw_)_/π_ref(_yw_))_−_log(_πθ_(_yl_)_/π_ref(_yl_))_−_1_/_(2_β_))2]|(28.5)|
||ORPO:|_L_=_L_SFT(_yw_)_−λ_log_σ_(log(odds(_yw_)_/_odds(_yl_)))|(28.6)|
||GAE:|ˆ_At_ = �_T−t_<br>_l_=0 (_γλ_)_lδt_+_l,_<br>_δt_ =_rt_+_γV_(_st_+1)_−V_(_st_)|(28.7)|
||KL Penalty:|_R_total =_rϕ_(_x, y_)_−βD_KL[_πθ_(_y|x_)_∥π_ref(_y|x_)]|(28.8)|
|RM|(Bradley-Terry):|_L_=_−_E[log_σ_(_rϕ_(_x, yw_)_−rϕ_(_x, yl_))]|(28.9)|
||Best-of-N:|_y∗_= arg<br>max<br>_yi∼πθ_(_·|x_)_, i_=1_..N rϕ_(_x, yi_)|(28.10)|
