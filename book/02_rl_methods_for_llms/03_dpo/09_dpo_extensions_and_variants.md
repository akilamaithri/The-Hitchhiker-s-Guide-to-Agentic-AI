---
title: "DPO Extensions and Variants"
chapter: "DPO — Direct Preference Optimization"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "141–149"
file_path: "book/02_rl_methods_for_llms/03_dpo/09_dpo_extensions_and_variants.md"
tags: []
---
## **6.9 DPO Extensions and Variants**

Direct Preference Optimization (DPO) reformulates RLHF as a supervised learning problem by deriving a closed-form mapping between the reward function and the optimal policy. The standard DPO loss is:

> 🖼 [Figure: image omitted from PDF extraction]

where _yw_ is the preferred (winning) response, _yl_ is the dispreferred (losing) response, and _β_ controls the strength of the KL penalty. The following subsections cover the most important extensions and variants.

## **– 6.9.1 f-DPO Generalised f-Divergence DPO**

## **Beyond Reverse KL**

Standard DPO uses reverse KL divergence as the regulariser between policy and reference. Reverse KL is _mode-seeking_ : it prefers to concentrate probability mass on a few high-reward responses. Forward KL is _mode-covering_ : it spreads probability mass to cover all plausible responses. f- DPO [177] generalises to any f-divergence, allowing practitioners to trade off these behaviours.

The f-DPO loss replaces the log-ratio with the derivative of the f-divergence generator:

> 🖼 [Figure: image omitted from PDF extraction]

where _f[′]_ is the derivative of the f-divergence generator function.

## **f-Divergence Options in TRL**

- **reverse_kl** : _f[′]_ ( _u_ ) = log _u_ . Standard DPO. Mode-seeking.

- **forward_kl** : _f[′]_ ( _u_ ) = _−_ 1 _/u_ . Mode-covering. Better diversity.

- **js_divergence** : _f[′]_ ( _u_ ) = log(2 _u/_ ( _u_ + 1)). Balanced mode-seeking/covering.

- **alpha_divergence** : _f[′]_ ( _u_ ) = _u[α][−]_[1] . Interpolates between forward and reverse KL.

## **f-DPO in TRL**

```
fromtrlimportDPOConfig ,DPOTrainer
#Jensen -Shannondivergence(balanced)
config=DPOConfig(
f_divergence_type ="js_divergence ",
beta =0.1,
)
#Alphadivergence(alpha =0:forwardKL ,alpha =1:reverseKL)
config_alpha=DPOConfig(
f_divergence_type =" alpha_divergence ",
f_alpha_divergence_coef =0.5,#alphaparameter
beta =0.1,
)
trainer=DPOTrainer(
model=model ,
ref_model=ref_model ,
args=config ,
train_dataset=dataset ,
)
```



## **When to Use f-DPO**

- Use **JS divergence** when you want a balance between diversity and quality.

- Use **forward KL** for creative tasks where diversity is paramount.

- Use **reverse KL** (standard DPO) for tasks with a single correct answer.

- Use **alpha divergence** to continuously interpolate and tune the trade-off.

## **6.9.2 Robust DPO**

## **Noisy Labels in Preference Data**

Human preference annotations are noisy. Annotators disagree, make mistakes, and sometimes flip the preferred/dispreferred labels. Standard DPO treats all labels as ground truth, which can cause the model to overfit to noise. Robust DPO [178] analytically debiases the loss under a known noise model.

Assume each label is flipped with probability _ϵ_ (the noise rate). The debiased loss is:

> _[y][l]_[)] _[ −][ϵ][ L]_[DPO][(] _[y][l][,][y][w]_[)] _L_ robust =[(][1] _[ −][ϵ]_[)] _[ L]_[DPO][(] _[y][w]_ 1 _[,] −_ 2 _ϵ ,_

where _L_ DPO( _yw, yl_ ) is the standard DPO loss treating _yw_ as preferred, and _L_ DPO( _yl, yw_ ) is the loss with labels flipped. This correction removes the bias introduced by label noise.

## **Intuition for Robust DPO**

The formula is a linear combination that “subtracts out” the contribution of flipped labels. When _ϵ_ = 0, it reduces to standard DPO. When _ϵ_ = 0 _._ 5, the denominator goes to zero – the labels are pure noise and no learning is possible. In practice, _ϵ ∈_ [0 _._ 05 _,_ 0 _._ 2] covers most real annotation noise levels.

## **Robust DPO in TRL**

```
fromtrlimportDPOConfig ,DPOTrainer
config=DPOConfig(
loss_type="robust",
label_smoothing =0.1,#correspondstoepsilon=0.1
beta =0.1,
)
trainer=DPOTrainer(
model=model ,
ref_model=ref_model ,
args=config ,
train_dataset=dataset ,
)
```

## **– 6.9.3 TR-DPO Trust Region DPO**

## **Stale Reference Model Problem**

Standard DPO uses a fixed reference model _π_ ref throughout training. As the policy _πθ_ improves, the KL penalty _β_ log( _πθ/π_ ref) grows, eventually dominating the loss and preventing further improvement. TR-DPO [179] periodically updates the reference model to track the current policy.

TR-DPO updates the reference model using an exponential moving average (EMA):

> 🖼 [Figure: image omitted from PDF extraction]

where _α ∈_ (0 _,_ 1) is the mixup coefficient. This is applied every _T_ sync gradient steps.



## **TR-DPO in TRL**

```
fromtrlimportDPOConfig ,DPOTrainer
config=DPOConfig(
loss_type="sigmoid",#standardDPOloss
sync_ref_model =True ,#enableTR -DPO
ref_model_mixup_alpha =0.6,#alpha:howmuchofcurrentpolicytomixin
ref_model_sync_steps =512,#T_sync:syncevery512steps
beta =0.1,
)
trainer=DPOTrainer(
model=model ,
ref_model=ref_model ,
args=config ,
train_dataset=dataset ,
)
```

## **When to Use TR-DPO**

- Long training runs where the policy drifts far from the initial reference.

- When you observe the DPO loss plateauing early due to KL penalty domination.

- Iterative DPO pipelines where new preference data is collected from the current policy.

- Set _α_ close to 1 for fast reference updates; close to 0 for slow updates.

## **– 6.9.4 EXO Exact Optimisation**

## **DPO’s KL Direction Problem**

DPO is derived by solving for the optimal policy under a reverse KL constraint. However, the resulting loss actually optimises a _forward_ KL objective in the reward space, which is the wrong direction. EXO [180] corrects this by using reverse KL probability matching, which is the theoretically correct objective for alignment.

EXO minimises the reverse KL between the model distribution and the target (reward-optimal) distribution:

> 🖼 [Figure: image omitted from PDF extraction]

where _p[∗]_ ( _y|q_ ) _∝ π_ ref( _y|q_ ) exp( _r_ ( _y, q_ ) _/β_ ) is the optimal policy. In practice, EXO approximates this using the available preference pairs:

> 🖼 [Figure: image omitted from PDF extraction]

Note the _swapped_ roles of _πθ_ and _π_ ref compared to DPO.

## **EXO in TRL**

```
fromtrlimportDPOConfig ,DPOTrainer
config=DPOConfig(
loss_type="exo_pair",
beta =0.1,
)
trainer=DPOTrainer(
model=model ,
ref_model=ref_model ,
args=config ,
```



```
train_dataset=dataset ,
)
```

## **– 6.9.5 NCA Noise Contrastive Alignment**

## **Likelihood Collapse in DPO**

A known failure mode of DPO is _likelihood collapse_ : the model learns to decrease the probability of the losing response but also decreases the probability of the winning response (since the loss only cares about the _difference_ ). NCA [181] adds an absolute likelihood term to prevent this.

NCA reframes alignment as noise-contrastive estimation. The loss has three terms:

> 🖼 [Figure: image omitted from PDF extraction]

where _ry_ = _β_ log( _πθ_ ( _y|q_ ) _/π_ ref( _y|q_ )) is the implicit reward. The first term encourages high reward for _yw_ ; the second and third terms penalise high reward for both _yw_ and _yl_ (preventing collapse).

## **NCA in TRL**

```
fromtrlimportDPOConfig ,DPOTrainer
config=DPOConfig(
loss_type="nca_pair",
beta =0.01 ,#smallbeta:absolutelikelihoodtermdominates
)
trainer=DPOTrainer(
model=model ,
ref_model=ref_model ,
args=config ,
train_dataset=dataset ,
)
```

## **When to Use NCA**

- When you observe the winning response probability decreasing during DPO training.

- For tasks where absolute response quality matters, not just relative ranking.

- Use small _β_ (e.g., 0.01) to give the absolute likelihood term more weight.

## **– 6.9.6 SLiC-HF Sequence Likelihood Calibration**

## **Hinge Loss as a Simpler Alternative**

The log-sigmoid loss in DPO is smooth but can be slow to converge when the margin is large. SLiC-HF [182] uses a hinge loss, which is zero when the margin exceeds a threshold and linear otherwise. This is simpler, faster, and surprisingly competitive.

The SLiC-HF loss is:

> 🖼 [Figure: image omitted from PDF extraction]

where _δ_ is the margin threshold. When the model already assigns a margin of _δ_ between winning and losing responses, the loss is zero.

## **SLiC-HF in TRL**

```
fromtrlimportDPOConfig ,DPOTrainer
```

```
config=DPOConfig(
```



```
loss_type="hinge",
beta =0.1,
)
trainer=DPOTrainer(
model=model ,
ref_model=ref_model ,
args=config ,
train_dataset=dataset ,
)
```

## **– 6.9.7 Iterative RPO Reasoning Preference Optimisation**

## **DPO Forgets How to Generate**

Standard DPO trains the model to _discriminate_ between winning and losing responses. But for reasoning tasks, the model also needs to _generate_ correct reasoning traces. A model that can discriminate but not generate is useless at inference time. RPO adds an NLL (negative log-likelihood) term on the winning response to ensure the model learns to generate it.

The RPO loss combines DPO and SFT:

_L_ RPO = _λ_ 1 _L_ DPO( _yw, yl_ ) + _λ_ 2 _L_ NLL( _yw_ ) _,_

where _L_ NLL( _yw_ ) = _−_ log _πθ_ ( _yw|q_ ) is the standard language modelling loss on the winning response.

## **Iterative RPO in TRL**

```
fromtrlimportDPOConfig ,DPOTrainer
config=DPOConfig(
loss_type="sigmoid",#StandardDPOloss
rpo_alpha =1.0,#NLLregularisationweight(RPO)
beta =0.1,
)
trainer=DPOTrainer(
model=model ,
ref_model=ref_model ,
args=config ,
train_dataset=dataset ,
)
```

## **When to Use RPO**

- Reasoning tasks (math, code, logic) where the model must generate step-by-step solutions.

- When DPO training causes the model to lose fluency or generation quality.

- Iterative pipelines: generate rollouts, label them, train with RPO, repeat.

- The NLL term acts as a regulariser, preventing the policy from collapsing.

## **– 6.9.8 SimPO Simple Preference Optimisation**

## **Reference-Free Preference Learning**

DPO requires a reference model to compute the implicit reward. This doubles memory usage and adds complexity. SimPO [183] eliminates the reference model by using the _average log-probability_ of the response as an implicit reward, with a length normalisation term to prevent the model from preferring short responses.

SimPO defines the implicit reward as:



> 🖼 [Figure: image omitted from PDF extraction]

and the loss as:

> 🖼 [Figure: image omitted from PDF extraction]

where _γ >_ 0 is a target reward margin that ensures the winning response has strictly higher reward than the losing response by at least _γ_ .

## **SimPO vs DPO vs ORPO**

- **DPO** : uses reference model; ratio-based implicit reward.

- **ORPO** : reference-free; adds odds-ratio term to SFT loss.

- **SimPO** : reference-free; length-normalised log-prob reward + margin.

- SimPO is simpler than DPO (no reference model) and more principled than ORPO.

- The length normalisation in SimPO is critical: without it, the model prefers long responses.

## **SimPO in TRL**

```
fromtrlimportDPOConfig ,DPOTrainer
config=DPOConfig(
loss_type="simpo",
simpo_gamma =0.5,#targetrewardmargingamma
beta =2.5,#lengthnormalisationcoefficient
#Noref_modelneeded!
)
trainer=DPOTrainer(
model=model ,
ref_model=None ,#SimPOisreference -free
args=config ,
train_dataset=dataset ,
)
```


## **Chapter 7**

## **— GRPO Group Relative Policy Optimization**

Group Relative Policy Optimization (GRPO) [14] is a reinforcement learning algorithm designed specifically for language models that eliminates the need for a separate value network (critic). Introduced by DeepSeek as part of their DeepSeekMath work and later scaled to DeepSeek-R1 [15], GRPO has rapidly become the dominant RL method for LLM training—adopted by most open-source alignment frameworks (TRL, OpenRLHF, veRL) as the default algorithm.

The core idea is deceptively simple: instead of training a neural network to predict expected reward (the critic in PPO), GRPO _estimates_ it empirically by generating multiple responses to the same prompt and using the group’s reward statistics as a baseline. This removes an entire model from memory, halves the engineering complexity, and—surprisingly—often outperforms PPO because empirical baselines are more accurate than a poorly-trained value function. GRPO is particularly effective for:

- **Reasoning tasks** with verifiable rewards (math, code) where binary correctness provides a clean signal.

- **Large models** (70B+) where the memory savings from removing the critic are critical.

- **Multi-turn and agentic settings** where value estimation across tool calls is intractable.

This chapter covers GRPO’s motivation, algorithm, key variants (Dr. GRPO, DAPO, 2-GRPO, GDPO), and practical implementation with TRL.
