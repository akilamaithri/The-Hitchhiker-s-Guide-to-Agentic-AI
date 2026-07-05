---
title: "LLM Evaluation Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "556–558"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/21_llm_evaluation_questions.md"
tags: []
---
## **27.21 LLM Evaluation Questions**

## **Q: Derive the ELO rating update rule and explain why Chatbot Arena uses it**

## **Answer** : **ELO derivation** :

Expected score of player A vs B: _EA_ = 1[(logistic][model).] 1+10[(] _[RB][−][RA]_[)] _[/]_[400] After a match with actual score _SA ∈{_ 0 _,_ 0 _._ 5 _,_ 1 _}_ : _RA[′]_[=] _[ R][A]_[ +] _[ K]_[(] _[S][A][ −][E][A]_[)] The _K_ -factor controls update magnitude (higher _K_ = more reactive to recent results). **Why Chatbot Arena uses ELO** :

1. **Transitivity** : If model A beats B and B beats C, ELO predicts A beats C. This gives a total ordering from pairwise comparisons.

2. **Online updates** : New models can be added without re-evaluating all pairs. Each new comparison updates ratings incrementally.

3. **Confidence** : After _N_ comparisons, rating uncertainty shrinks as _O_ (1 _/√N_ ). Standard error: SE _≈_[400] ~~_√_~~ _N_[.]

4. **Human preference capture** : Real users provide honest preferences without needing to articulate criteria. The aggregate reveals true model quality.

**Chatbot Arena specifics** : Uses Bradley-Terry MLE (equivalent to ELO at convergence) with bootstrap confidence intervals. Style-controlled ELO removes length/formatting bias. _**Review:** Chapter 14 (LLM Evaluation)._

## **Q: What is the pass@k metric for code generation and why is the unbiased estimator important?**

**Answer** : **pass@k** = probability that at least one of _k_ generated samples passes all test cases. **Naive (biased) estimator** : Generate _k_ samples, check if any passes. Problem: high variance, expensive (need many trials per problem).

**Unbiased estimator** (Chen et al., 2021): Generate _n ≥ k_ samples, count _c_ that pass:

pass@ _k_ = 1 _−_ � _n_ � _n−kk_ � _c_ �

## **Why unbiased matters** :

1. Generates _n_ samples once (e.g., _n_ = 200) and computes pass@1, pass@10, pass@100 from the same samples

2. No need to repeat the entire evaluation _k_ times

3. Statistically exact (combinatorial argument: fraction of _k_ -subsets with no correct sample)

4. Numerically stable computation via log-space: pass@ _k_ = 1 _− k−_ 1 exp �� _i_ =0[log(] _[n][ −][c][ −][i]_[)] _[ −]_[log(] _[n][ −][i]_[)] �



**Intuition** : If 50/200 samples pass ( _c_ = 50, _n_ = 200), pass@1 _≈_ 0 _._ 25, pass@10 _≈_ 0 _._ 94. The estimator counts what fraction of _k_ -sized draws would contain at least one success. _**Review:** Chapters 14 and 19 (LLM Evaluation; Agentic Environments)._

## **Q: How do you detect and mitigate benchmark contamination?**

**Answer** : **Contamination** : Training data contains benchmark test examples (or close paraphrases), inflating scores.

## **Detection methods** :

1. **N-gram overlap** : Check if training data contains exact or near-exact matches to test items. 8-gram overlap with _>_ 80% coverage is suspicious.

2. **Canary strings** : Insert unique identifiers in test sets; check if model can reproduce them.

3. **Rephrased benchmarks** : Create semantically equivalent but textually different versions of benchmarks. Large accuracy drops suggest memorization.

4. **Temporal analysis** : Model performance on pre-training-cutoff vs post-cutoff test items. Unusually high performance on old items suggests contamination.

5. **Membership inference** : Statistical tests for whether specific examples were in training data.

## **Mitigation** :

- **Dynamic benchmarks** : Regularly generate new test items (LiveCodeBench, Chatbot Arena)

- **Private test sets** : Keep test items secret (LMSYS)

- **Decontamination during training** : Remove detected overlaps from training data

- **Report contamination analysis** : Disclose overlap metrics alongside benchmark scores

_**Review:** Chapter 14 (LLM Evaluation)._

## **Q: Explain position bias in LLM-as-Judge and how to mitigate it**

**Answer** : **Position bias** : When using an LLM to judge two responses (A vs B), the model systematically prefers the response in a particular position (usually first or last), regardless of quality.

**Empirical magnitude** : GPT-4 shows 10–15% position bias; Claude shows 5–10%. Smaller models show larger bias.

**Mitigation strategies** :

1. **Position swapping** : Judge each pair twice (A-B and B-A). Final decision = majority. If disagreement, mark as “tie.” This eliminates systematic position bias but doubles cost.

2. **Multi-judge panels** : Use 3+ different models as judges. Majority vote reduces individual model biases.

3. **Reference-guided** : Provide a rubric or reference answer. Judges score each response independently against the rubric, then compare scores (eliminates pairwise comparison entirely).

4. **Calibrated prompting** : Add explicit instruction: “The order of presentation is random and should not influence your judgment.”

**Additional biases** : Verbosity bias (prefers longer responses), self-enhancement bias (models prefer their own outputs), authority bias (defers to responses that cite sources).



_**Review:** Chapter 14 (LLM Evaluation)._
