---
title: "Agentic Environments Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "567–568"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/28_agentic_environments_questions.md"
tags: []
---
## **27.28 Agentic Environments Questions**

## **Q: Design a reward function for a web browsing agent environment**

**Answer** : For WebArena-style tasks (e.g., “find the cheapest flight from NYC to SF on Dec 15”): **Sparse reward** (simple but hard to learn from):

1 if final page/state matches ground truth _r_ = 0 otherwise �

**Dense reward** (better for training; harder to design):

1. **Progress reward** : +0 _._ 1 for each page that brings agent closer to goal (measured by text similarity to target state)

2. **Efficiency penalty** : _−_ 0 _._ 01 per action (encourages shorter trajectories)

3. **Milestone rewards** : +0 _._ 3 for reaching intermediate goals (e.g., navigating to flight search page)

4. **Invalid action penalty** : _−_ 0 _._ 05 for actions that produce errors (404; form validation failures)

**Potential-based shaping** (preserves optimal policy):

_r_ shaped( _s, a, s[′]_ ) = _r_ ( _s, a, s[′]_ ) + _γ_ Φ( _s[′]_ ) _−_ Φ( _s_ )

where Φ( _s_ ) = _−_ min_steps_to_goal( _s_ ) (estimated by heuristic or learned value function). **Challenges** : Partial observability (can’t always tell if you’re closer to goal); stochastic environments (page content changes); reward hacking (agent finds shortcuts that satisfy reward but not user intent).

_**Review:** Chapters 12 and 19 (LLM Agentic Training; Agentic Environments)._

## **Q: What makes SWE-bench a particularly challenging agent benchmark?**

**Answer** : SWE-bench tests agents on real GitHub issues from popular Python repositories: **Why it’s hard** :

1. **Repository-scale context** : Agent must understand codebases with 100K+ lines. Cannot fit in context window — must explore and search and navigate.

2. **Underspecified tasks** : Issues are written by humans with implicit context. Agent must



infer what’s actually needed.

3. **Multi-file edits** : Solutions often span multiple files with cascading dependencies.

4. **Test verification** : Must pass existing tests AND new tests that verify the fix.

5. **No hand-holding** : Unlike HumanEval (single function) SWE-bench requires full software engineering workflow: read issue _→_ explore code _→_ localize bug _→_ implement fix _→_ verify.

**State of the art** (2024–2025): Best agents solve _∼_ 50% of SWE-bench Verified (curated subset). Full SWE-bench: _∼_ 30%.

**Key insight for training** : SWE-bench exposes the gap between “coding ability” (writing correct functions) and “software engineering ability” (understanding systems; navigating codebases; making minimal changes). RL training on SWE-bench-style environments teaches agents exploration and planning strategies not just code generation.

_**Review:** Chapter 19 (Agentic Environments and Benchmarks)._
