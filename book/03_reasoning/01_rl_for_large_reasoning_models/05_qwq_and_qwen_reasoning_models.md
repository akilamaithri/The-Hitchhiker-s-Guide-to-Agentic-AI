---
title: "QwQ and Qwen Reasoning Models"
chapter: "RL for Large Reasoning Models"
part: "Part III — Reasoning"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "261–262"
file_path: "book/03_reasoning/01_rl_for_large_reasoning_models/05_qwq_and_qwen_reasoning_models.md"
tags: []
---
## **13.5 QwQ and Qwen Reasoning Models**

Alibaba’s Qwen team has developed a series of reasoning models (QwQ-32B [244], Qwen3 [245]) that represent the open-source frontier alongside DeepSeek-R1. Their approach differs in several key respects.

## **13.5.1 Multi-Stage RL Pipeline**

The Qwen reasoning pipeline uses a more elaborate multi-stage approach:

1. **Base pretraining** : Qwen2.5 base model with strong mathematical and coding capabilities

2. **SFT on diverse reasoning** : Fine-tuning on a broad mixture of reasoning tasks (math, code, science, logic)

3. **Rejection sampling fine-tuning (RFT)** : Generate _N_ solutions per problem, keep correct ones, fine-tune

4. **RL phase 1** : GRPO on math and code with verifiable rewards

5. **RL phase 2** : Broader RL including instruction following and safety

## **13.5.2 Rejection Sampling + RL Combination**

A key innovation in the Qwen approach is the **iterative combination of rejection sampling and RL** :

1. **Initialize** : Policy _π_ 0 from SFT model.

2. **Rejection Sampling** : Sample _N_ solutions: _{yi}[N] i_ =1 _[∼][π][k][−]_[1][(] _[·][|][q]_[).][Keep][correct][solutions:] _Y_[+] ( _q_ ) = _{yi_ : _r_ ( _yi, y[∗]_ ) = 1 _}_ .

3. **SFT update** : _πk_[SFT] _←_ SFT( _πk−_ 1 _,_[�] _q[Y]_[+][(] _[q]_[))]

4. **RL update** : _πk ←_ GRPO( _πk_[SFT] _, D_ )

5. **Repeat** steps 2–4 for _K_ iterations to obtain final policy _πK_ .

The rejection sampling step provides high-quality positive examples that anchor the policy, while RL explores beyond the current distribution. This combination is more stable than pure RL and more capable than pure SFT.



## **13.5.3 Tool-Integrated Reasoning**

QwQ-32B and Qwen3 models support **tool-integrated reasoning** : the model can invoke external tools (Python interpreter, search engine, calculator) during its reasoning chain. This is implemented via special tokens:

```
<think >
Letmesolvethisstepbystep.
First ,I’llcomputetheeigenvaluesofthematrix.
<tool_call >
{" name ":"python","arguments ":{" code ":"importnumpyasnp\nA=np.array
([[2 ,1] ,[1 ,3]])\neigenvalues=np.linalg.eigvals(A)\nprint(eigenvalues)"}}
</tool_call >
<tool_response >
[1.381966013.61803399]
</tool_response >
Theeigenvaluesareapproximately1.382and3.618.
Theseare(5+/-sqrt5)/2,whicharethegoldenratioanditsconjugate ...
</think >
<answer >Theeigenvaluesare(5+/-sqrt5)/2</answer >
```

**Listing 13.1:** Tool-integrated reasoning format in QwQ

The RL training reward is computed on the final answer, but the model learns to use tools strategically because tool use improves the probability of reaching the correct answer.
