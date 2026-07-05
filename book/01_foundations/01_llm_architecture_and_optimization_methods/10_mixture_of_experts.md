---
title: "Mixture of Experts (MoE)"
chapter: "LLM Architecture and Optimization Methods"
part: "Part I — Foundations"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "73–75"
file_path: "book/01_foundations/01_llm_architecture_and_optimization_methods/10_mixture_of_experts.md"
tags: []
---
## **1.10 Mixture of Experts (MoE)**

Mixture of Experts models [105, 106] scale model capacity without proportionally scaling compute cost by activating only a subset of parameters for each token.

## **1.10.1 Architecture**

## **MoE Layer**

In a MoE transformer, the FFN layer in each block is replaced by _N_ parallel “expert” FFNs plus a **router** that selects which experts to use:

_N_ MoE( _x_ ) = � _gi_ ( _x_ ) _· Ei_ ( _x_ ) _, g_ ( _x_ ) = TopK(softmax( _Wrx_ )) _i_ =1

- _Ei_ are expert networks (standard FFN layers)

- _gi_ ( _x_ ) are gating weights from the router (only top- _K_ are non-zero)

- Typically _K_ = 2 out of _N_ = 8–64 experts are active per token

- Total params scale with _N_ ; **active params** scale with _K/N_ of FFN size

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 1.11:** MoE layer with 8 experts and Top-2 routing. Only the two highest-gated experts are computed per token; the rest are skipped entirely.

## **1.10.2 Load Balancing**

## **The Load Balancing Problem**

Without constraints, the router may send most tokens to the same 1–2 experts (“expert collapse”). This wastes capacity and creates compute imbalance across GPUs (each expert typically lives on a different GPU).

**Solution** : Add an auxiliary load-balancing loss:

> 🖼 [Figure: image omitted from PDF extraction]

where _fi_ = fraction of tokens routed to expert _i_ , _pi_ = mean router probability for expert _i_ . This encourages uniform expert utilization.



## **1.10.3 Noisy Top-K Gating: Making Discrete Routing Trainable**

The core challenge in MoE is that **top-** _k_ **selection is not differentiable** — you can’t backpropagate through a hard “pick the top 2” operation. The field has developed two key tricks to solve this:

**The Routing Differentiability Problem**

The router computes logits _h_ ( _x_ ) = _Wr · x_ for each expert, then selects the top- _k_ . But:

- The _selected_ experts get gradients through their gate weights (softmax over selected)

- The _selection decision itself_ (which _k_ to pick) has zero gradient

- Without a trick, the router can get stuck: an expert never selected _→_ never gets a gradient signal _→_ never gets selected

**Approach 1: Noisy Top-K Gating [105].** Add learnable Gaussian noise to the router logits _before_ the top- _k_ selection:

> 🖼 [Figure: image omitted from PDF extraction]

- _W_ noise is a _learned_ noise magnitude — the model learns how much exploration each expert needs

- During training, noise occasionally promotes “underdog” experts into the top- _k_ , giving them gradient signal

- At inference, noise is removed: use clean logits _h_ ( _x_ ) for deterministic routing

- The Softplus ensures noise scale is always positive

**Approach 2: Gumbel-Softmax Trick (for differentiable discrete sampling).** An alternative from the variational inference literature [107]. The **Gumbel-Max trick** provides exact sampling from a categorical distribution:

> 🖼 [Figure: image omitted from PDF extraction]

where Gumbel noise is generated as _Gi_ = _−_ log( _−_ log( _Ui_ )) _, Ui ∼_ Uniform(0 _,_ 1).

For **top-** _k_ **routing** : taking the top- _k_ of (log _πi_ + _Gi_ ) gives _k_ samples _without replacement_ from the categorical distribution defined by _π_ .

Since arg max is non-differentiable, the **Gumbel-Softmax** relaxation replaces it with a temperaturecontrolled softmax:

> 🖼 [Figure: image omitted from PDF extraction]

- _τ →_ 0: approaches a hard one-hot (exact but non-differentiable)

- _τ →∞_ : approaches uniform (differentiable but uninformative)

- In practice, anneal _τ_ from 1.0 down to 0.1–0.5 during training

- **Straight-through estimator** : use hard top- _k_ in the forward pass, but Gumbel-Softmax gradients in the backward pass — best of both worlds



## **Which Approach Is Used in Practice?**

- **Sparsely-Gated MoE [105], Mixtral [106], DeepSeek-V2 [108]** : Use Noisy Top-K with Gaussian noise. Simple, effective, well-proven at scale.

- **Switch Transformer [109]** : Simplified to Top-1 with no noise (relies on load-balancing loss alone).

- **Research / smaller-scale MoE** : Some use Gumbel-Softmax for fully differentiable routing, especially when learning the routing itself is the research objective.

- **Key insight** : Both approaches solve the same problem (making discrete selection trainable) via noise injection. Gaussian noise is simpler; Gumbel noise has stronger theoretical guarantees for categorical sampling.

## **1.10.4 Notable MoE Models**

|**Model**|**Total Params**|**Active Params**|**Experts**|**Innovation**|
|---|---|---|---|---|
|Switch Transformer [109]|1.6T|100B|128, Top-1|First large-scale|
|||||MoE; simplifed|
|||||routing|
|Mixtral 8x7B [106]|47B|13B|8, Top-2|Open-weight;|
|||||matches Llama-2|
|||||70B quality|
|DeepSeek-V2 [108]|236B|21B|160, Top-6|DeepSeekMoE|
|||||with<br>shared<br>+|
|||||routed experts|
|Qwen-MoE [32]|14.3B|2.7B|60, Top-4|Fine-grained|
|||||experts<br>for|
|||||efciency|
|DBRX [110]|132B|36B|16, Top-4|Fine-grained|
|||||with 4 experts|
|||||per block|
