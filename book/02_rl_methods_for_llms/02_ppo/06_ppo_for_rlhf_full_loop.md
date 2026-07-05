---
title: "PPO for RLHF: The Full Loop"
chapter: "PPO — Proximal Policy Optimization"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "129–129"
file_path: "book/02_rl_methods_for_llms/02_ppo/06_ppo_for_rlhf_full_loop.md"
tags: []
---
## **5.6 PPO for RLHF: The Full Loop**

> 🖼 [Figure: image omitted from PDF extraction]

## **Concrete PPO Step for a 70B Chat Model**

**Setup** : Batch of 128 prompts, Llama-3-70B policy, 512 max tokens. **Step 1 — Generate** : Sample 128 responses (temperature=0.7, top-p=0.9). This takes 60% of time.

**Step 2 — Score** : Reward model scores each (prompt, response) pair. Range: 0.2–0.95. **Step 3 — KL** : Compute per-token KL: KL _t_ = log _πθ_ ( _yt|y<t_ ) _−_ log _π_ ref( _yt|y<t_ ). Mean KL across tokens: typically 3–8.

**Step 4 — Final reward** : _R_ = _r_ RM _−_ 0 _._ 05 _×_ mean_KL (only at last token). **Step 5 — GAE** : Compute _A_[ˆ] _t_ for each token position using value head predictions. Whiten advantages (zero mean, unit variance).

**Step 6 — Update** : 4 epochs of SGD on mini-batches of 16. Clip ratio _ϵ_ = 0 _._ 2. Gradient norm clipping at 1.0.

**Result** : Policy improves by _∼_ 0.005 win-rate per step. After 10K steps: 5–10% absolute improvement over SFT.

## **Tokenization Pitfalls in RL for LLMs**

When computing per-token KL penalties and advantages, remember that tokenization determines what a “step” is. A single conceptual action (e.g., outputting “2024”) might span 1–4 tokens depending on the tokenizer. This creates subtle issues:

- **KL accounting** : Per-token KL sums to different totals for the same semantic content tokenized differently (e.g., rare words split into more subwords get higher total KL penalty).

- **Credit assignment** : GAE assigns advantage per token position—but semantic “decisions” often span multiple tokens. The model only truly “decides” at the first token of a word; subsequent subword tokens are largely deterministic.

- **Reward placement** : Placing reward only at the final token means all preceding tokens must propagate credit backward through GAE—longer responses suffer from more diluted signal.

**Mitigation** : Some systems normalize KL by sequence length, use word-level reward shaping, or apply reward at semantic boundaries rather than the final token.
