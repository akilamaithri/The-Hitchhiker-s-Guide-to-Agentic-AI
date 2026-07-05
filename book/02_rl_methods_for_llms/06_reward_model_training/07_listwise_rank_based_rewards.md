---
title: "Listwise Rank-Based Rewards"
chapter: "Reward Model Training"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "181–184"
file_path: "book/02_rl_methods_for_llms/06_reward_model_training/07_listwise_rank_based_rewards.md"
tags: []
---
## **9.7 Listwise Rank-Based Rewards**

While the Bradley-Terry model handles _pairwise_ preferences ( _yw ≻ yl_ ), many practical scenarios involve ranking multiple responses simultaneously. Listwise reward models learn from complete orderings, providing richer training signal and enabling better calibration.

## **Motivation: Beyond Pairwise**

## **Why Listwise?**

- _K_

- • **Richer signal** : A ranking of _K_ responses contains � 2 � implicit pairwise comparisons, but also captures _relative margins_ (how much better rank 1 is vs. rank 3).

- **Better calibration** : Pairwise BT models only learn _differences_ in reward; listwise models learn absolute reward scale.

- **Natural fit for GRPO** : GRPO generates _N_ responses per prompt and ranks them — listwise rewards align directly with this workflow.

- **Annotator efficiency** : Ranking 5 responses is faster than labeling all 10 possible pairs independently.

## **Plackett-Luce Model**

The Plackett-Luce (PL) model [199] is the standard extension of Bradley-Terry to full rankings. Given _K_ responses _y_ 1 _, . . . , yK_ with ranking _π_ (where _π_ (1) is the best):

## **Plackett-Luce Likelihood**

> 🖼 [Figure: image omitted from PDF extraction]

**Intuition** : Sequentially select the best remaining item. At each step, the probability of selecting item _π_ ( _i_ ) is softmax over the remaining items.

**Loss function** :

> 🖼 [Figure: image omitted from PDF extraction]

## **Plackett-Luce Reduces to Bradley-Terry**

For _K_ = 2, the PL model gives: _P_ ( _y_ 1 _≻ y_ 2) = _e[r]_[(] _[y] e_[1)] _[r]_[(] + _[y] e_[1)] _[r]_[(] _[y]_[2)][=] _[σ]_[(] _[r]_[(] _[y]_[1][)] _[ −][r]_[(] _[y]_[2][))][—][exactly][the] Bradley-Terry model. PL is a strict generalization.

## **ListMLE and Rank-Based Losses**

## **Listwise Loss Functions**

- **ListMLE** [200]: Directly maximizes the PL likelihood of the ground-truth ranking. Simple and effective.

- **ListNet** [201]: Minimizes KL divergence between the model’s top-1 probability distribution



and the ground-truth:

_K L_ ListNet = _−_ � _P_ true( _yi_ is best) _·_ log _P_ model( _yi_ is best) _i_ =1 _e[rϕ]_[(] _[yi]_[)] where _P_ model( _yi_ is best) =[.] � _j[e][rϕ]_[(] _[yj]_[)]

- **LambdaRank** [202]: Weights pairwise gradients by the change in ranking metric (e.g., NDCG). Useful when ranking quality matters more at the top.

- **RankNet** [203]: Pairwise cross-entropy summed over all pairs — equivalent to BT on all � _K_ 2 � pairs extracted from the ranking.

## **Listwise Rewards for GRPO and Rejection Sampling**

## **Integration with GRPO**

GRPO naturally produces ranked groups: for each prompt, _N_ responses are scored and ranked. A listwise reward model can be trained directly on these rankings:

1. **Generate** : Sample _N_ = 8 responses per prompt from the policy.

2. **Rank** : Use an existing reward model (or human annotators) to produce a full ranking _π_ .

3. **Train listwise RM** : Optimize the PL loss on ( _q, π_ ) tuples.

4. **Use in GRPO** : The listwise RM assigns scalar rewards _r_ ( _yi, q_ ) to each response; GRPO computes advantages as _A_[ˆ] _i_ = ( _ri − µ_ ) _/σ_ .

**Advantage over pairwise** : The listwise RM sees all _N_ responses simultaneously, learning that rank-1 should have much higher reward than rank- _N_ (not just “slightly better than one other response”).

## **Practical Considerations**

## **Listwise Training Challenges**

- **Annotation cost** : Full rankings are expensive. Partial rankings (top-3 out of 8) reduce cost with minimal quality loss.

- **Ties** : Real rankings often have ties. Use the Plackett-Luce extension for ties: assign equal probability mass to tied items.

- **Position bias** : Annotators tend to prefer items shown first. Randomize presentation order and train debiasing.

- **List length** : Training on _K_ = 4–8 is typical. Longer lists ( _K >_ 16) add noise without much benefit.

- **Consistency** : Rankings from different annotators may disagree. Use inter-annotator agreement ( _κ >_ 0 _._ 6) as a quality filter.

## **Plackett-Luce Training Code**

```
importtorch
importtorch.nn.functionalasF
```

```
defplackett_luce_loss (rewards ,rankings):
"""
```



```
Args:
rewards:(batch ,K)-predictedscalarrewardsforKresponses
rankings:(batch ,K)-ground -truthrankingindices(0=best)
Returns:
scalarloss
"""
batch_size ,K=rewards.shape
#Sortrewardsbyground -truthrankingorder
sorted_rewards=torch.gather(rewards ,1,rankings)#(batch ,K)
#PLlog -likelihood:sumoverpositions
loss=0.0
foriinrange(K-1):
#Log -softmaxoverremainingitems(positionitoK)
remaining=sorted_rewards [:,i:]#(batch ,K-i)
log_probs=remaining [:,0]-torch.logsumexp(remaining ,dim =1)
loss-=log_probs.mean ()
returnloss/(K-1)
#Example:8responsesperprompt ,rankedbyannotator
rewards=reward_model(responses)#(batch ,8)
rankings=torch.argsort(human_scores ,descending=True)#bestfirst
loss=plackett_luce_loss (rewards ,rankings)
loss.backward ()
```


## **Chapter 10**

## **SFT Best Practices and Techniques**

Supervised Fine-Tuning (SFT) is the foundation of the RLHF pipeline. The quality of the SFT model determines the ceiling of what RL can achieve: RL can refine and improve a behaviour, but it cannot reliably introduce a behaviour that is entirely absent from the SFT model. This section covers the key techniques for effective SFT.
