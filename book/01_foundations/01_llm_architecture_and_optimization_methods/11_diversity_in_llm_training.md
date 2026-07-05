---
title: "Diversity in LLM Training · Text Generation: Decoding Methods"
chapter: "LLM Architecture and Optimization Methods"
part: "Part I — Foundations"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "75–81"
file_path: "book/01_foundations/01_llm_architecture_and_optimization_methods/11_diversity_in_llm_training.md"
tags: []
---
## **1.11 Diversity in LLM Training**

Diversity — in training data, model outputs, and optimization trajectories — is critical for preventing mode collapse and ensuring robust, general-purpose LLMs. This section covers the key diversity mechanisms applicable to all LLM training phases.

## **1.11.1 Sampling Diversity**

## **Sampling Strategies for Diverse Generation**

- **Temperature** _τ_ : _P_ ( _xi_ ) _∝_ exp(logit _i/τ_ ). Higher _τ_ = more uniform distribution = more diverse. Typical: _τ_ = 0 _._ 7–1 _._ 0 for RLHF generation.

- **Top-** _k_ : Only sample from the _k_ highest-probability tokens. Prevents degenerate lowprobability tokens.

- **Top-** _p_ **(nucleus)** : Sample from the smallest set of tokens whose cumulative probability _≥ p_ . Adaptive: more diverse when the model is uncertain.

- **Min-** _p_ : Only keep tokens with _P ≥ p_ min _× P_ max. More principled than top- _k_ .

- **Frequency/presence penalty** : Penalize tokens that appeared in the response. Encourages lexical diversity.



## **1.11.2 Training Data Diversity**

- **Prompt diversity** : Cover different domains, difficulty levels, and formats. The Goldilocks principle: prompts should have 20–80% success rate.

- **Deduplication** : Remove near-duplicate training examples (MinHash, n-gram overlap). Duplicates cause overfitting to specific patterns.

- **Data mixing** : Balance across tasks/domains using temperature-weighted sampling or curriculum strategies.

## **1.11.3 Diversity-Promoting Methods**

|**Method**|**How It Promotes Diversity**|
|---|---|
|Temperature scaling|Higher _τ_ fattens the distribution; more tokens become plausible.|
|Top-_p_ / Min-_p_|Adaptive thresholds allow wider sampling when the model is un-|
||certain.|
|Frequency penalty|Penalizes repeated tokens, forcing lexical variety within a response.|
|Data deduplication|Removing near-duplicates from training data prevents overftting|
||to specifc patterns.|
|Multi-domain mixing|Temperature-weighted sampling across domains ensures broad|
||coverage.|
|Verbalized sampling|Prompt the model to explicitly verbalize a probability distribution|
||over responses [111]. See §7.5.|



## **1.12 Text Generation: Decoding Methods**

A trained language model outputs a probability distribution over the vocabulary at each step: _P_ ( _xt|x<t_ ). The **decoding strategy** determines how we select the next token from this distribution. This choice profoundly affects output quality, diversity, and coherence.

## **1.12.1 Greedy Decoding**

The simplest strategy: always pick the highest-probability token.

> 🖼 [Figure: image omitted from PDF extraction]

**Intuition:** Like always taking the most obvious next word in a sentence. “The capital of France is...” _→_ “Paris” (probability 0.92).

**Pros:** Deterministic, fast, no hyperparameters.

**Cons:** Produces repetitive, generic text. Misses high-quality sequences where an early lowprobability token leads to a globally better output. No diversity.

## **1.12.2 Beam Search**

Maintain _B_ (beam width) partial hypotheses in parallel, expanding each by the top- _k_ tokens and keeping the _B_ highest-scoring complete sequences:

> 🖼 [Figure: image omitted from PDF extraction]

With **length normalization** to avoid favoring short sequences:

> 🖼 [Figure: image omitted from PDF extraction]



**Intuition:** Like exploring multiple paths in a maze simultaneously, keeping only the _B_ most promising ones at each junction.

**Pros:** Finds higher-likelihood sequences than greedy; good for translation and summarization where there’s a single “correct” output.

**Cons:** Still tends toward generic, repetitive text for open-ended generation; _B×_ more compute; all beams often converge to similar outputs.

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 1.12:** Beam search with _B_ = 2. At each step, only the 2 highest-scoring partial sequences survive (blue). Lower-scoring alternatives are pruned (gray).

## **1.12.3 Diverse Beam Search**

Standard beam search produces near-duplicate beams. Diverse beam search [112] partitions beams into _G_ groups and adds a **dissimilarity penalty** between groups:

> 🖼 [Figure: image omitted from PDF extraction]

where ∆measures overlap (e.g., Hamming diversity) with tokens already selected by earlier groups, and _λ_ controls diversity strength.

**Intuition:** Like forcing a brainstorming group to generate different ideas — each subgroup is penalized for repeating what earlier subgroups said.

**Pros:** Produces genuinely different candidate sequences; useful for reranking pipelines.

**Cons:** Diversity penalty can degrade individual beam quality; more hyperparameters ( _G_ , _λ_ ).

## **1.12.4 Top-** _k_ **Sampling**

Sample from only the _k_ most probable tokens, redistributing probability mass:

> 🖼 [Figure: image omitted from PDF extraction]

**Intuition:** After “The cat sat on the...”, only consider the top _k_ plausible continuations (“mat”, “floor”, “couch”, ...) and ignore extremely unlikely ones (“quantum”, “archipelago”).

**Pros:** Removes tail noise; simple to implement.

**Cons:** Fixed _k_ is too restrictive for peaked distributions (wastes probability mass) and too permissive for flat distributions (lets in garbage tokens).



## **1.12.5 Top-** _p_ **(Nucleus) Sampling**

Sample from the smallest set of tokens whose cumulative probability exceeds _p_ :

> 🖼 [Figure: image omitted from PDF extraction]

where tokens are sorted by descending probability and added until the threshold _p_ is reached.

**Intuition:** Adaptively resize the candidate pool. If the model is confident (“Paris” at 95%), the nucleus is tiny. If uncertain (“The movie was...”), the nucleus expands to include many plausible adjectives.

**Pros:** Adapts to distribution shape; widely used default ( _p_ = 0 _._ 9–0 _._ 95).

**Cons:** Still includes some low-quality tokens at the tail of the nucleus; the threshold is a single global hyperparameter.

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 1.13:** Top- _p_ (nucleus) sampling: tokens are sorted by probability and included until cumulative mass reaches _p_ = 0 _._ 9. The nucleus (dark blue) adapts its size to the distribution shape — here 5 tokens suffice.

## **Top-kk vs. Top-pp**

Consider predicting the next word:

- After “2 + 2 =”: distribution is peaked — top-1 token (“4”) has 99% mass. Top- _k_ =50 wastefully considers 49 wrong answers. Top- _p_ =0.9 correctly picks just “4”.

- After “I enjoy eating”: distribution is flat — many foods are plausible. Top- _k_ =5 is too restrictive. Top- _p_ =0.9 might include 50+ tokens, matching the actual uncertainty.

Top- _p_ adapts; top- _k_ doesn’t. In practice, both are often combined: sample from top- _p_ intersected with top- _k_ .

## **1.12.6 Min-** _p_ **Sampling**

A recent alternative that sets a **relative** probability floor [113]:

> 🖼 [Figure: image omitted from PDF extraction]

Only tokens with probability at least _p_ min times the top token’s probability are kept.

**Intuition:** “Only consider tokens that are at least 10% as likely as the best token.” If the top token has probability 0.8, only tokens above 0.08 survive. If the top token has probability 0.05 (very uncertain), tokens above 0.005 survive — naturally expanding the pool.

**Pros:** Scales naturally with model confidence; fewer degenerate samples than top- _p_ on peaked distributions; single intuitive parameter.



**Cons:** Newer, less battle-tested; not yet standard in all inference frameworks.

## **1.12.7 Temperature Scaling**

Before applying any sampling strategy, logits are divided by temperature _T_ :

> 🖼 [Figure: image omitted from PDF extraction]

- _T <_ 1: Sharpens distribution _→_ more deterministic, focused outputs.

- _T_ = 1: Unmodified model distribution.

- _T >_ 1: Flattens distribution _→_ more random, creative outputs.

- _T →_ 0: Becomes greedy decoding. _T →∞_ : Becomes uniform sampling.

**Common settings:** _T_ = 0 _._ 7 for factual tasks, _T_ = 1 _._ 0–1 _._ 2 for creative writing, _T_ = 0 _._ 0 (greedy) for code/math.

## **1.12.8 Contrastive Decoding**

Contrastive decoding [114] exploits the difference between a strong model (expert) and a weak model (amateur) to amplify the expert’s unique knowledge:

> 🖼 [Figure: image omitted from PDF extraction]

where _V_ ( _x<t_ ) = _{v_ : _P_ expert( _v|x<t_ ) _≥ α ·_ max _v′ P_ expert( _v[′] |x<t_ ) _}_ is an adaptive plausibility constraint.

**Intuition:** The amateur model captures generic, obvious patterns (common words, repetition). Subtracting its log-probabilities removes this “generic signal,” leaving the expert’s distinctive knowledge and reasoning. Like removing background noise from a recording to hear the signal.

**Pros:** Reduces repetition and generic phrasing; improves factuality and coherence without additional training; works with any model pair.

**Cons:** Requires running two models (2 _×_ compute); sensitive to amateur model choice; the plausibility threshold _α_ needs tuning.

## **1.12.9 Repetition Penalties**

Orthogonal to the sampling strategy, repetition penalties discourage the model from repeating tokens. Given the raw logit _zv_ for token _v_ (i.e., the unnormalized score output by the LM head _before_ softmax), the penalized logit is:

> 🖼 [Figure: image omitted from PDF extraction]

where _θ >_ 1 is the penalty factor (typically 1.1–1.3). In both cases, the effect is to push the logit toward zero—reducing the probability of previously generated tokens. Frequency and presence penalties are simpler additive variants used by OpenAI APIs:

> 🖼 [Figure: image omitted from PDF extraction]

where _α_ is the frequency penalty (proportional to how many times _v_ appeared) and _β_ is the presence penalty (flat penalty for any prior occurrence).

## **1.12.10 Practical Comparison**



**Table 1.15:** Decoding method comparison for LLM text generation.

|**Method**|**Deterministic**|**Diversity**|**Quality**|**Best For**|
|---|---|---|---|---|
|Greedy|Yes|None|Medium|Code,<br>factual|
|||||QA|
|Beam Search (_B_=4–8)|Yes|Low|High (narrow)|Translation,|
|||||summarization|
|Diverse Beam Search|Yes|Medium|High|Candidate gener-|
|||||ation for rerank-|
|||||ing|
|Top-_k_ (_k_=50)|No|Medium|Medium|General-purpose|
|||||generation|
|Top-_p_ (_p_=0.9)|No|Adaptive|High|Default for open-|
|||||ended tasks|
|Min-_p_ (_p_min=0.1)|No|Adaptive|High|Robust alterna-|
|||||tive to top-_p_|
|Contrastive|Yes|Low|Very High|Factual,<br>coher-|
|||||ent long-form|



## **Decoding in Practice: “Once upon a time”**

Given the prompt “Once upon a time,”:

- **Greedy** : “there was a young girl who lived in a small village...” (generic fairy tale)

- **Top-** _p_ **=0.9,** _T_ **=1.0** : “the rivers ran backwards and the fish learned to fly...” (creative, surprising)

- **Top-** _p_ **=0.9,** _T_ **=0.3** : “there was a kingdom ruled by a wise and just king...” (coherent, conventional)

- **Contrastive** : “in the amber-lit corridors of a collapsing star, two minds argued about the nature of time...” (distinctive, avoids clichés)

Same model, same prompt — decoding strategy determines the character of the output.

## **1.12.11 Constrained Decoding (Structured Generation)**

All methods above sample from the _full_ vocabulary at each step. **Constrained decoding** restricts the set of allowed tokens so that the output is _guaranteed_ to conform to a formal grammar—typically a JSON schema, regex, or context-free grammar (CFG).

**Core mechanism.** At each decoding step _t_ , a **token mask** _Mt ⊆V_ is computed from the current parser state. Only tokens in _Mt_ receive their original logits; all others are set to _−∞_ before softmax:

> 🖼 [Figure: image omitted from PDF extraction]

where _Z_ =[�] _v∈Mt[P]_[(] _[v][|][x][<t]_[)][renormalizes.][Because][the][mask][changes][every][step][(it][depends][on][what] has been generated so far), the constraint is enforced _incrementally_ —the model cannot produce an invalid prefix at any point.

**From schema to mask.** The compilation pipeline is:

compile compile index JSON Schema _−−−−→_ Regex _−−−−→_ FSM (DFA) _−−−→_ Token Mask per State

The FSM states correspond to positions in the regex. For each state, all vocabulary tokens that would keep the string in the language are precomputed into an index (a one-time cost per schema).



At runtime, looking up the mask is an _O_ (1) table access—adding negligible latency to each decoding step.

## **Key libraries.**

- **Outlines** [115]: Compiles JSON schemas and regexes into interleaved FSM-guided generation. Supports any model with a logits interface.

- **lm-format-enforcer**[1] : Similar FSM approach with a focus on integration with serving frameworks (vLLM, TGI).

- **Guidance**[2] (Microsoft): Interleaves constrained generation with control flow (loops, conditions), enabling complex structured outputs beyond flat schemas.

- **XGrammar** [116]: Pushdown-automaton-based engine supporting full context-free grammars (not just regular languages), used in MLC-LLM and vLLM for grammar-mode decoding.

**Trade-offs.** Constrained decoding _guarantees_ syntactic validity—no post-hoc parsing failures, no retries. However:

- **Semantic quality** : Forcing structure can degrade content quality if the model’s probability mass for the “correct” answer lies outside the grammar. In practice this is rare for well-trained models on well-designed schemas.

- **Compilation cost** : The FSM index must be built per schema. For complex schemas this can take 1–5 s, but it is amortized over all requests using that schema.

- **Grammar coverage** : Regex/FSM handles JSON, YAML, SQL fragments, and most structured formats. Full CFGs (via XGrammar or LALR parsers) cover languages like Python or XML.

## **When to Use Constrained Decoding**

Use constrained decoding whenever the consumer of the model’s output is a program rather than a human. Tool-calling agents, API backends, and data-extraction pipelines all benefit from _guaranteed_ valid structure. For free-form prose or creative text, unconstrained sampling remains appropriate.
