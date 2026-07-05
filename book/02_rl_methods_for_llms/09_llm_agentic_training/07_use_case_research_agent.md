---
title: "Use Case: Building a Research Agent from Scratch"
chapter: "LLM Agentic Training"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "240–246"
file_path: "book/02_rl_methods_for_llms/09_llm_agentic_training/07_use_case_research_agent.md"
tags: []
---
## **12.7 Use Case: Building a Research Agent from Scratch**

This use case demonstrates how to build a fully autonomous **research agent** — an LLM that can formulate hypotheses, search literature, analyze data, write code, run experiments, and produce a final report — using the techniques discussed throughout this paper.

## **12.7.1 Problem Definition**

## **Research Agent Requirements**

**Input** : A research question (e.g., “What is the effect of learning rate warmup duration on GRPO convergence for 7B models?”)

**Output** : A complete research report with methodology, experiments, results, and conclusions. **Capabilities required** :

1. **Literature search** : Query arXiv, Semantic Scholar, find relevant papers

2. **Hypothesis generation** : Formulate testable hypotheses from background knowledge

3. **Experiment design** : Write training scripts with proper controls

4. **Code execution** : Run experiments, collect metrics

5. **Data analysis** : Parse logs, compute statistics, generate plots

6. **Scientific writing** : Synthesize findings into a coherent report

7. **Self-correction** : Detect failed experiments and retry with modified parameters

## **12.7.2 MDP Formulation**

## **Research Agent MDP**

- **State** _st_ : System prompt + research question + full history of actions/observations (tool outputs, code results, search results). Context window: 128K tokens.

- **Action** _at_ : Structured tool call from the action space (see below) + reasoning trace (CoT).



- **Transition** _T_ ( _st_ +1 _|st, at_ ): Deterministic — append action + tool output to context.

- **Reward** _R_ : Sparse terminal reward based on report quality (see reward design below).

- **Horizon** : 20–100 steps (typical research trajectory).

- **Discount** _γ_ = 1 _._ 0 (episodic; no discounting for finite tasks).

## **12.7.3 Action Space**

**Table 12.7:** Research Agent tool/action space.

|**Tool**|**Category**|**Description**|
|---|---|---|
|`search_papers`|Literature|Query Semantic Scholar/arXiv. Returns titles,|
|||abstracts, citations.|
|`read_paper`|Literature|Fetch full text or specifc sections of a paper.|
|`write_code`|Experiment|Write Python/training scripts to a workspace.|
|`execute_code`|Experiment|Run scripts in a sandboxed environment. Re-|
|||turns stdout/stderr.|
|`read_file`|Analysis|Read logs, CSVs, or intermediate results.|
|`plot_data`|Analysis|Generate matplotlib/seaborn visualizations.|
|`compute_stats`|Analysis|Run statistical tests (t-test, confdence intervals).|
|`write_report`|Output|Write sections of the fnal research report (La-|
|||TeX/Markdown).|
|`think`|Reasoning|Internal reasoning step (no external tool call).|
|`submit`|Terminal|Submit fnal report. Ends the episode.|



## **12.7.4 Architecture: Model and Infrastructure Choices**

## **Architecture Decisions — Applying Paper Concepts**

- **Base model** : Qwen-2.5 72B (strong reasoning + code). QLoRA fine-tuning ( _r_ = 32, all linear layers) — see Section on LoRA.

- **Inference** : vLLM with TP=4, prefix caching enabled (system prompt shared across rollouts)

- — see vLLM section.

- **Training** : GRPO with _N_ = 4 trajectories per research question — no value model needed (see GRPO section).

- **Hardware** : 8 _×_ H100 node. QLoRA adapters fit in 48 GB; vLLM generation uses remaining capacity.

- **Context management** : 128K context with Flash Attention (see Flash Attention section). Sliding window summarization for trajectories exceeding context.

- **Speculative decoding** : Eagle heads for fast generation during long research trajectories (see Speculative Decoding section).

## **12.7.5 Reward Design**

## **Multi-Component Research Reward**

The terminal reward is computed when the agent calls `submit` :

_R_ = _w_ 1 _R_ quality + _w_ 2 _R_ correctness + _w_ 3 _R_ novelty + _w_ 4 _R_ efficiency + _w_ 5 _R_ format



|**Component**|**Weight**|**How Measured**||||
|---|---|---|---|---|---|
|_R_quality|0.30|LLM-as-judge (GPT-4 rates report|||1–10 on clar-|
|||ity, depth, rigor)||||
|_R_correctness|0.30|Code executes without errors + results are re-||||
|||producible||||
|_R_novelty|0.15|LLM-judge: does the report provide insight be-||||
|||yond summarizing papers?||||
|_R_efciency|0.15|Bonus for fewer steps:|_R_ef|=|max(0_,_1 _−_|
|||steps_/_100)||||
|_R_format|0.10|Report has all required sections (intro, method,||||
|||results, conclusion)||||



**Intermediate shaping** : +0.1 for each successful code execution; _−_ 0.05 for each runtime error (encourages writing correct code first).

## **Reward Hacking Risks**

- **Fake results** : Agent fabricates experiment outputs. _Fix_ : Verify code actually ran by checking execution logs against reported numbers.

- **Shallow reports** : Agent copies paper abstracts verbatim. _Fix_ : Novelty reward + plagiarism detection.

- **Length gaming** : Long reports score higher. _Fix_ : Efficiency reward + length penalty.

- **Easy questions** : Agent avoids hard research questions. _Fix_ : Curriculum with difficulty levels.

## **12.7.6 Training Pipeline**

1. **Phase 1 — SFT Warmup** (500 steps):

   - Collect 200 expert research trajectories (human researchers using the tools)

   - SFT on successful trajectories with completion-only masking (mask tool outputs)

   - This teaches the agent tool-use syntax and basic research workflow

2. **Phase 2 — GRPO Training** (3000 steps):

   - Prompt pool: 500 research questions across 10 domains (ML, NLP, CV, systems, etc.)

   - Per question: generate _N_ = 4 complete research trajectories

   - Score each trajectory with multi-component reward

   - GRPO advantage: _A_[ˆ] _i_ = ( _Ri − µG_ ) _/σG_

   - Update policy with clipped objective (clip _ϵ_ = 0 _._ 2, KL _β_ = 0 _._ 05)

   - Curriculum: start with simple “summarize findings on X” tasks, progress to “design and run experiment on X”

3. **Phase 3 — Rejection Sampling Fine-Tuning** (200 steps):

   - Generate 16 trajectories per hard question, keep top-2 by reward

   - SFT on these high-quality trajectories

   - Stabilizes performance on the hardest research tasks

## **12.7.7 Example Trajectory: Full MDP Trace**

To illustrate how all the MDP components work together in practice, we trace a complete research episode from question to submission, annotating each step with its formal MDP elements.



## **Research Agent Trajectory — Full MDP Trace**

**Research question** : “Does increasing GRPO group size beyond _N_ = 16 improve math reasoning performance?” Below is a complete trajectory with explicit MDP notation for each step: state _st_ , action _at_ , transition _T_ , observation _ot_ , and cumulative reward.

> 🖼 [Figure: image omitted from PDF extraction]

**----- Start of picture text -----**<br>
t Element Description<br>a 0 think : “I need papers on GRPO group size ablations, then a controlled<br>experiment.”<br>o 0 Internal reasoning (no tool output). Shaping reward: r 0 = 0.<br>1 s 1 s 0  ⊕ ( a 0 , o 0) — context now includes reasoning plan.<br>a 1 search_papers(query="GRPO group size ablation math")<br>o 1 Returns 5 papers: [DAPO, DeepSeek-Math, Dr. GRPO, ...]. r 1 = 0.<br>2 s 2 s 1  ⊕ ( a 1 , o 1) — search results in context.<br>a 2 read_paper(id="DAPO", sections=["experiments", "ablations"])<br>o 2 Key finding: “diminishing returns above N = 16 on code tasks; math<br>untested.” r 2 = 0.<br>3 s 3 s 2  ⊕ ( a 2 , o 2) — literature gap identified.<br>a 3 think : “DAPO tested code only. I’ll test N ∈{ 4 ,  8 ,  16 ,  32 ,  64 } on GSM8K<br>with Llama-3 8B. Control: same total training tokens.”<br>o 3 Hypothesis formed. r 3 = 0.<br>4 s 4 s 3  ⊕ ( a 3 , o 3) — experiment plan in context.<br>a 4 write_code("train_grpo_gsm8k.py") — 85-line script with argparse for<br>group_size, proper seed, eval on GSM8K test split.<br>o 4 File written successfully. r 4 = 0.<br>5 s 5 s 4  ⊕ ( a 4 , o 4) — code available in workspace.<br>a 5 execute_code("python train_grpo_gsm8k.py –N 4 –seed 42")<br>o 5 Accuracy: 67.2% (CI: 65.1–69.3) . r 5 = +0 . 1 (successful execution).<br>6–8 a 6–8 Execute with N = 8 ,  16 ,  32 → results: 71.4%, 74.8%, 75.9%. Each rt =<br>+0 . 1.<br>9 s 9 Context includes 4 data points.<br>a 9 execute_code("python train_grpo_gsm8k.py –N 64 –seed 42")<br>o 9 Accuracy: 75.6% (CI: 73.4–77.8)  — slight  decrease from  N = 32! r 9 =<br>+0 . 1.<br>10 s 10 All 5 results available.<br>a 10 compute_stats(test="paired_t_test", data=[67.2, 71.4, 74.8,<br>75.9, 75.6], groups=[4,8,16,32,64])<br>o 10 p < 0 . 01 for N = 4 vs N = 16; p = 0 . 72 for N = 32 vs N = 64 (not<br>significant). r 10 = 0.<br>11 s 11 Statistical evidence for diminishing returns.<br>a 11 plot_data(x=[4,8,16,32,64], y=[67.2,71.4,74.8,75.9,75.6],<br>xlabel="Group Size N", ylabel="GSM8K Accuracy (%)", title="GRPO<br>Group Size vs Math Reasoning")<br>o 11 Plot saved to results/group_size_curve.png . r 11 = 0.<br>12 s 12 Full evidence assembled.<br>a 12 write_report : 4-section report (Introduction, Method, Results with figure,<br>Conclusion: “ N = 16–32 is optimal; N = 64 shows no gain and increases<br>compute 4 × ”).<br>o 12 Report written (2,100 words). r 12 = 0.<br>13 a 13 submit — episode terminates.<br>R terminal LLM-judge scores: quality=8/10, code correct, novel (extends DAPO to<br>math), 13 steps, all sections present.<br>Terminal reward computation :<br>R  = 0� . 30quality��  × 10 [8] � + 0� . 30correct��  ×  1 . 0� + 0� . 15novelty�  × � 10 [7] � + 0� . 15  × efficiency (1��  − 100 [13] � [)] + 0� . 10format�  × �  1 . 0�<br>= 0 . 24 + 0 . 30 + 0 . 105 + 0 . 13 + 0 . 10 =  0 . 875<br>Intermediate shaping total : 5  ×  (+0 . 1) = +0 . 5 (5 successful code executions).<br>**----- End of picture text -----**<br>




**GRPO context** : This trajectory scored highest among the _N_ = 4 group (others scored 0.61, 0.72, 0.53). GRPO advantage:

> 🖼 [Figure: image omitted from PDF extraction]

## **Key MDP properties illustrated** :

- **Deterministic** _T_ : Each tool call produces a predictable state extension ( _st_ +1 = _st ⊕_ ( _at, ot_ )).

- **Sparse terminal reward** : The real quality signal comes only at `submit` ; intermediate shaping is small.

- **Long horizon** : 13 steps with _γ_ = 1 _._ 0 (no discounting for episodic tasks).

- **Self-correction opportunity** : At step 9, the agent observes _N_ = 64 doesn’t improve — adjusts its conclusion accordingly rather than cherry-picking.

- **Action diversity** : Mix of reasoning ( `think` ), information gathering ( `search` , `read` ), execution ( `write_code` , `execute` ), analysis ( `compute_stats` , `plot` ), and output ( `write_report` , `submit` ).

## **12.7.8 Key Design Decisions and Tradeoffs**

**Table 12.8:** Design decisions for the research agent, mapped to paper sections.

|**Decision**|**Paper Section**|**Rationale**|
|---|---|---|
|QLoRA (_r_ = 32)|LoRA section|72B model; full fne-tune too expensive. _r_ = 32|
|||for complex reasoning.|
|GRPO (not PPO)|GRPO section|No value model needed; research quality is hard|
|||to predict mid-trajectory.|
|Sparse terminal reward|Reward Shaping|Research quality only measurable at completion;|
|||intermediate shaping minimal.|
|_N_ = 4 trajectories|GRPO Group Size|Balance: enough diversity for ranking, not too|
|||expensive (100-step trajectories).|
|128K context|Flash Attention|Long trajectories with paper contents + code +|
|||results.|
|vLLM + prefx caching|vLLM section|System prompt + research question shared across|
|||4 rollouts.|
|Curriculum training|Agentic RL|Start simple (literature review) _→_hard (design|
|||+ execute experiments).|
|LLM-as-judge reward|Reward Models|Research quality is subjective; LLM judge is|
|||more fexible than rule-based.|



## **12.7.9 Evaluation**

## **Research Agent Evaluation Framework**

- **Held-out questions** (50): Research questions unseen during training, covering diverse domains.

- **Human evaluation** : Domain experts rate reports on a 1–5 scale (quality, correctness, actionability).

- **Reproducibility** : Re-run the agent’s code from the report; verify results match.

- **Comparison baselines** : (1) Zero-shot GPT-4 + tools (no RL training), (2) SFT-only



agent, (3) Human researchers.

- **Efficiency metric** : Steps-to-completion normalized by task difficulty.

**Expected results** (based on similar agentic RL work):

|**Expected results** (based|on similar agentic RL wor|k):|
|---|---|---|
|**Agent**|**Report Quality (1–5)**|**Avg Steps**|
|Zero-shot GPT-4 + tools|2.8|25|
|SFT-only|3.4|18|
|GRPO-trained (ours)|4.1|14|
|Human researcher|4.5|N/A|



## **12.7.10 Lessons and Failure Modes**

## **Common Failures in Research Agent Training**

- **Infinite loops** : Agent repeatedly searches for papers without progressing. _Fix_ : Step budget

- + penalty for repeated tool calls with same arguments.

- **Code debugging spirals** : Agent spends 20+ steps fixing a single bug. _Fix_ : Cap retries at 3; if code fails 3 times, abandon approach and try alternative.

- **Hallucinated citations** : Agent invents paper titles/results. _Fix_ : Verify all citations exist via tool output; penalize unverifiable claims.

- **Premature submission** : Agent submits incomplete reports to avoid penalty for long trajectories. _Fix_ : Minimum quality threshold ( _R >_ 0 _._ 4) to count as valid submission; below threshold is treated as failure.

- **Reward hacking the judge** : Agent learns to produce text that scores high with the LLM judge but is scientifically shallow. _Fix_ : Rotate judge models; include human eval in the reward periodically.
