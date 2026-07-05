---
title: "Best-of-N Sampling (Rejection Sampling)"
chapter: "Preference Optimization Variants"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "172–174"
file_path: "book/02_rl_methods_for_llms/05_preference_optimization_variants/05_best_of_n_sampling.md"
tags: []
---
## **8.5 Best-of-N Sampling (Rejection Sampling)**

## **8.5.1 Motivation**

Sometimes the simplest approach wins. Best-of-N [196] requires _no training at all_ during the RL phase — just generate multiple candidates and pick the best one.

## **8.5.2 Algorithm**

1. For each prompt, generate _N_ responses from the policy (typically _N_ = 4–64)

2. Score all responses with a reward model

3. Select the highest-scoring response

4. (Optional) Use selected responses as SFT data for the next iteration

Best-of-N response : _y[∗]_ = arg max (8.4) _yi∼πθ_ ( _·|x_ ) _[r][ϕ]_[(] _[x, y][i]_[)]

## **Why Best-of-N is a Legitimate “RL” Method**

- **At inference time** : Best-of-N improves output quality without changing model weights. With _N_ = 64, win-rate improves 10–20% over greedy — sometimes matching or exceeding PPO. **As a training method** (Rejection Sampling Fine-Tuning / RFT):

   1. Generate many responses, select best ones

   2. SFT on the selected responses

   3. Repeat (iterative refinement)

This is how many production models are trained: simpler than PPO, almost as effective, completely stable.

**Theoretical connection** [197]: Best-of-N implements an implicit KL-constrained policy: _π_ BoN( _y|x_ ) _∝ πθ_ ( _y|x_ )[1] _[−]_[1] _[/N] · r_ ( _x, y_ )[1] _[/N]_ .



## **8.5.3 TRL Implementation**

The following shows a minimal working example using HuggingFace TRL.

```
fromtransformersimportpipeline
importnumpyasnp
#Inference -timeBest -of -N(manualimplementation )
gen_pipeline=pipeline("text -generation",model=model ,tokenizer=tokenizer)
defbest_of_n(prompt ,n=16,temperature =0.8):
"""GenerateNcandidatesandreturnthehighest -rewardone."""
candidates=gen_pipeline(
prompt ,num_return_sequences =n,
temperature=temperature ,do_sample=True ,max_new_tokens =512 ,
)
scores=[reward_model.score(prompt ,c[" generated_text "])forcincandidates]
returncandidates[np.argmax(scores)][" generated_text "]
best_response=best_of_n(prompt ,n=16)
#Training:RejectionSamplingFine -Tuning(RFT)
fromtrlimportSFTConfig ,SFTTrainer
#Step1:Generateandfilter
all_responses=[]
forpromptinprompts:
candidates=[generate(prompt ,temp =0.9)for_inrange (16)]
scores=[reward_model.score(prompt ,c)forcincandidates]
best_idx=np.argmax(scores)
ifscores[best_idx]>threshold:#Qualitygate
all_responses.append ({"prompt":prompt ,"completion":candidates[best_idx
]})
#Step2:SFTonbestresponses
sft_config=SFTConfig(output_dir="./ rft_output",learning_rate =2e-5,
num_train_epochs =2,max_seq_length =2048)
trainer=SFTTrainer(model=model ,args=sft_config ,train_dataset =all_responses ,
tokenizer=tokenizer)
trainer.train ()
#Step3:RepeatfromStep1withupdatedmodel(iterativeRFT)
```

## **8.5.4 Scaling Laws for Best-of-N**

|_N_|**Quality Gain**|**Cost**|**Notes**|
|---|---|---|---|
|1|Baseline|1_×_|Standard sampling|
|4|+5–8% win-rate|4_×_|Minimum useful. Good cost/quality|
||||ratio|
|16|+10–15% win-rate|16_×_|Strong. Often matches PPO quality|
|64|+15–20% win-rate|64_×_|Diminishing returns start|
|256|+18–22% win-rate|256_×_|Only for critical applications|



## **Best-of-N as Baseline**

Always compare your RL method against Best-of-N with the same compute budget. If PPO with 64 GPU-hours doesn’t beat Best-of-N with 64 GPU-hours of generation, your PPO has a bug.
