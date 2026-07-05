---
title: "Text Generation as an MDP"
chapter: "RL Foundations for Language Models"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "123–124"
file_path: "book/02_rl_methods_for_llms/01_rl_foundations_for_language_models/02_text_generation_as_an_mdp.md"
tags: []
---
## **4.2 Text Generation as an MDP**

The key insight that makes RL applicable to language models is recasting autoregressive generation as a Markov Decision Process:

## **The LLM-as-Agent Analogy**

Think of the LLM as an **agent** writing a response one token at a time. At each step, it looks at everything written so far (the _state_ ), chooses the next word (the _action_ ), and the page grows by one token (the _transition_ ). When the response is complete, a judge scores it (the _reward_ ). The goal: learn a writing strategy (a _policy_ ) that consistently earns high scores.

Formally, the MDP for text generation is:

- **State** _st_ = ( _x, y_ 1 _, . . . , yt−_ 1): the prompt concatenated with all tokens generated so far.

- **Action** _at ∈{_ 1 _, . . . , |V|}_ : choosing the next token from the vocabulary (32K–128K options).

- **Transition** _P_ ( _st_ +1 _|st, at_ ): deterministic—just append the chosen token. No environment stochasticity.

- **Reward** _r_ : typically given only at the end of generation (sparse). For RLHF: the reward model score. For RLVR: correctness of the final answer.

- **Policy** _πθ_ ( _at|st_ ): the LLM’s next-token probability distribution—exactly what the softmax output already computes.

- **Discount** _γ_ = 1 _._ 0: episodes are finite (one response), so no discounting needed.

This mapping is powerful because the LLM _already is_ a policy—its softmax output defines _πθ_ ( _at|st_ ) for every state. We don’t need to build a separate policy network; we just need to adjust the weights _θ_ so the model assigns higher probability to token sequences that earn higher reward.
