---
title: "Metrics for Ranking Tasks"
chapter: "LLM Evaluation"
part: "Part IV — Evaluation"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "274–275"
file_path: "book/04_evaluation/01_llm_evaluation/04_metrics_for_ranking_tasks.md"
tags: []
---
## **14.4 Metrics for Ranking Tasks**

When the goal is to rank models by quality, pairwise comparison data is more reliable than absolute scores. This section derives the major ranking systems used in LLM evaluation.

## **14.4.1 ELO Rating System**

The ELO system [258], originally developed for chess, assigns each player (model) a scalar rating _R_ such that the expected score of player _A_ against player _B_ is:

> 🖼 [Figure: image omitted from PDF extraction]

**Derivation.** The ELO model assumes that each player’s performance on a given game is a random variable drawn from a logistic distribution centred at their rating. The probability that _A_ beats _B_ is:

> 🖼 [Figure: image omitted from PDF extraction]

where _s_ = 400 _/_ ln(10) _≈_ 173 _._ 7 is a scale parameter chosen so that a 400-point difference corresponds to a 10 : 1 odds ratio. After each game with outcome _SA ∈{_ 0 _,_ 0 _._ 5 _,_ 1 _}_ (loss, draw, win), ratings are updated:

> 🖼 [Figure: image omitted from PDF extraction]

where _K_ is the _K_ -factor controlling the learning rate. In Chatbot Arena, _K_ = 4 is used.



## **ELO Intuition**

ELO is a stochastic gradient descent update on the log-likelihood of the observed outcomes under the logistic model. Each game provides a noisy gradient signal; the _K_ -factor controls the step size. A large _K_ adapts quickly but is noisy; a small _K_ is stable but slow to reflect true skill changes.

**Bootstrap Confidence Intervals for ELO.** Because ELO ratings depend on the order in which games are processed, confidence intervals are computed by bootstrap resampling: resample the battle log with replacement _B_ = 1000 times, recompute ELO ratings from scratch for each resample, and report the 2.5th and 97.5th percentiles as the 95% confidence interval.

## **14.4.2 Bradley–Terry Model**

The Bradley–Terry (BT) model [198] is a maximum-likelihood alternative to ELO. Given _n_ models with strength parameters _β_ 1 _, . . . , βn >_ 0, the probability that model _i_ beats model _j_ is:

> 🖼 [Figure: image omitted from PDF extraction]

Given a set of pairwise outcomes _{_ ( _ik, jk, yk_ ) _}[M] k_ =1[where] _[y][k]_[= 1][if] _[i][k]_[beats] _[j][k]_[and] _[y][k]_[= 0][otherwise,] the log-likelihood is:

> 🖼 [Figure: image omitted from PDF extraction]

The MLE _**β**_[ˆ] is found by iterative scaling or gradient ascent. The BT model is identifiable only up to a multiplicative constant; a common normalisation is[�] _i_[log] _[ β][i]_[= 0.][Working][in][log-space][with] _θi_ = log _βi_ gives:

> 🖼 [Figure: image omitted from PDF extraction]

which is equivalent to a logistic regression with item-specific intercepts. The BT model is preferred over ELO when the full battle history is available, as it uses all data simultaneously rather than processing games sequentially.

## **14.4.3 TrueSkill**

TrueSkill [259] is a Bayesian skill rating system that models each player’s skill as a Gaussian random variable _si ∼N_ ( _µi, σi_[2][).][The][performance][of][player] _[i]_[in][a][game][is] _[p][i]_[=] _[ s][i]_[ +] _[ ϵ][i]_[where] _[ϵ][i][∼N]_[(0] _[, β]_[2][)][is] game-specific noise. Player _i_ beats player _j_ if _pi > pj_ .

The posterior update after observing _i ≻ j_ is computed via expectation propagation (EP). The key update equations for the winner are:

> 🖼 [Figure: image omitted from PDF extraction]

> 🖼 [Figure: image omitted from PDF extraction]

where _c_ = �2 _β_[2] + _σi_[2][+] _[ σ] j_[2][,][and] _[v]_[(] _[t]_[) =] _[ ϕ]_[(] _[t]_[)] _[/]_[Φ(] _[t]_[),] _[w]_[(] _[t]_[) =] _[ v]_[(] _[t]_[)(] _[v]_[(] _[t]_[) +] _[ t]_[)][are][the][truncated][Gaussian] correction factors ( _ϕ_ and Φ are the standard normal PDF and CDF). TrueSkill’s uncertainty estimate _σi_ is particularly useful for identifying models that need more evaluation data.



## **14.4.4 Win Rate with Confidence Intervals**

The simplest ranking metric is the win rate: the fraction of pairwise comparisons in which model _A_ ˆ is preferred. Given _n_ comparisons with _w_ wins, the win rate is _p_ = _w/n_ . A Wilson score confidence interval [260] is preferred over the naive Wald interval because it has better coverage near _p_ = 0 and _p_ = 1:

> 🖼 [Figure: image omitted from PDF extraction]

where _z_ = 1 _._ 96 for a 95% interval. For multi-way comparisons, win rate should be computed against a fixed baseline model to ensure comparability.

## **14.4.5 Chatbot Arena Methodology**

Chatbot Arena [257] combines the above elements into a production-scale evaluation system:

1. Users submit prompts and receive responses from two anonymised models.

2. Users vote for the preferred response (or declare a tie).

3. Votes are aggregated using the BT model to produce a leaderboard.

4. Bootstrap confidence intervals are reported for each model’s score.

5. Models with overlapping confidence intervals are considered statistically indistinguishable.

As of 2024, Chatbot Arena has collected over one million human preference votes, making it the largest publicly available LLM preference dataset.
