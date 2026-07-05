---
title: "LLM-as-Judge"
chapter: "LLM Evaluation"
part: "Part IV — Evaluation"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "280–283"
file_path: "book/04_evaluation/01_llm_evaluation/07_llm_as_judge.md"
tags: []
---
## **14.7 LLM-as-Judge**

LLM-as-judge [257] uses a capable LLM to evaluate the outputs of other (or the same) LLMs. This approach scales to large evaluation sets without human annotation and can provide detailed rationales for its judgments.



**Table 14.4:** Comparison of agentic evaluation benchmarks.

|**Benchmark**|**Domain**|**# Tasks**|**Eval Method**|**SOTA (%)**|
|---|---|---|---|---|
|SWE-bench|Software engineer-|2,294|Test execution|_∼_43|
||ing||||
|SWE-bench Lite|Software engineer-|300|Test execution|_∼_50|
||ing||||
|WebArena|Web navigation|812|State/URL/program|_∼_40|
|ALFWorld [268]|Household tasks|3,553|Simulator state|_∼_90|
|AgentBench [269]|Multi-domain|1,091|Task-specifc|_∼_45|



## **14.7.1 Setup and Prompt Templates**

The judge is presented with a prompt, one or more model responses, and an evaluation rubric. Three common formats:

**Pointwise scoring.** The judge assigns an absolute score to a single response:

**Pointwise Judge Prompt**

```
POINTWISE_PROMPT="""
Youareanexpertevaluator.Ratethefollowingresponseonascale
of1-10forhelpfulness ,accuracy ,andclarity.
[Question]
{question}
[Response]
{response}
Provideyourevaluationinthefollowingformat:
Reasoning:<step -by -stepanalysis >
Score:<integerfrom1to10>
"""
```

**Pairwise comparison.** The judge compares two responses and selects the better one:

## **Pairwise Judge Prompt**

```
PAIRWISE_PROMPT="""
Youareanexpertevaluator.Comparethetworesponsesbelowand
determinewhichisbetter.Considerhelpfulness ,accuracy ,and
depthofexplanation.
[Question]
{question}
[ResponseA]
{response_a}
[ResponseB]
{response_b}
Outputexactlyoneof:[[A]],[[B]],or[[C]](tie).
Reasoning:<youranalysis >
Verdict:<[[A]],[[B]],or[[C]]>
"""
```

**Reference-guided scoring.** The judge is provided with a reference answer and rates the response relative to it. This is particularly useful for factual tasks where the judge may not have reliable



knowledge.

## **14.7.2 Position Bias Mitigation**

LLM judges exhibit _position bias_ : a systematic preference for the response appearing in a particular position (first or last). This bias can be as large as 10–15 percentage points. Mitigation strategies:

1. **Swap augmentation:** Evaluate each pair in both orders (A vs. B and B vs. A). A consistent judgment is accepted; an inconsistent judgment is recorded as a tie.

2. **Calibration prompting:** Explicitly instruct the judge: “Your evaluation should not be influenced by the order in which the responses are presented.”

3. **Ensemble judging:** Use multiple judges with different position orderings and aggregate their verdicts.

4. **Chain-of-thought forcing:** Require the judge to produce a detailed rationale before the verdict, which reduces reliance on superficial positional cues.

## **Verbosity Bias**

LLM judges also exhibit verbosity bias: longer responses are systematically preferred, even when the additional content is irrelevant or repetitive. To mitigate this, instruct the judge to penalise unnecessary length and to focus on the quality of information rather than quantity. Alternatively, truncate responses to a fixed length before judging.

## **14.7.3 Multi-Judge Panels**

A single judge may have systematic biases. A panel of judges from different model families provides more robust evaluations. Given _J_ judges with verdicts _v_ 1 _, . . . , vJ ∈{A, B,_ tie _}_ , the panel verdict is determined by majority vote. The panel agreement rate is:

> 🖼 [Figure: image omitted from PDF extraction]

For a three-judge panel, a unanimous verdict (all three agree) is treated as high-confidence; a 2–1 split as medium-confidence; and a three-way tie as low-confidence.

## **14.7.4 Agreement Metrics for LLM Judges**

To validate an LLM judge, its verdicts are compared to human annotations on a held-out set. Key metrics:

- **Agreement rate:** Fraction of items where judge and human agree.

- **Cohen’s** _κ_ **:** Chance-corrected agreement (Equation 14.1).

- **Spearman’s** _ρ_ **:** Rank correlation between judge scores and human scores, appropriate for ordinal ratings.

- **Kendall’s** _τ_ **:** Alternative rank correlation that is more robust to ties.

A judge is considered reliable if it achieves _κ >_ 0 _._ 6 and agreement rate _>_ 80% with human annotators on a representative sample.



## **14.7.5 G-Eval Framework**

G-Eval [270] is a structured framework for LLM-based evaluation that uses chain-of-thought prompting and token probability weighting to produce more reliable scores. The framework:

1. **Generate evaluation steps:** Prompt the LLM to generate a detailed rubric for the evaluation task (e.g., “List the steps you would take to evaluate the coherence of a summary”).

2. **Score with probability weighting:** For each score value _s ∈{_ 1 _,_ 2 _,_ 3 _,_ 4 _,_ 5 _}_ , obtain the log-probability log _Pθ_ ( _s |_ prompt, steps, response) from the judge model. The final score is the probability-weighted average:

> 🖼 [Figure: image omitted from PDF extraction]

3. **Normalise:** Map the score to [0 _,_ 1] by dividing by the maximum score.

G-Eval achieves higher correlation with human judgments than direct prompting, particularly for nuanced dimensions like coherence and consistency, because the probability weighting captures the judge’s uncertainty rather than forcing a discrete choice.

## **Why G-Eval Works**

Standard prompting asks the judge to output a single token (e.g., “4”), which discards the model’s uncertainty. G-Eval reads the probability distribution over all score tokens, effectively computing the expected score under the judge’s belief. This is analogous to using the mean of a posterior distribution rather than the mode.
