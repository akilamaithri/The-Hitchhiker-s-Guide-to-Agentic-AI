---
title: "Test-Time Scaling Methods"
chapter: "RL for Large Reasoning Models"
part: "Part III — Reasoning"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "249–256"
file_path: "book/03_reasoning/01_rl_for_large_reasoning_models/02_test_time_scaling_methods.md"
tags: []
---
## **13.2 Test-Time Scaling Methods**

The scaling laws above show that investing more compute at inference can dramatically improve reasoning performance. This section provides a comprehensive treatment of the **methods** that operationalize test-time scaling — from simple chain-of-thought to sophisticated tree and graph search algorithms. These methods form a spectrum trading inference cost for accuracy, and understanding their structure is essential for designing modern reasoning systems.

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 13.2:** Spectrum of test-time scaling methods. Each method trades additional inference compute for improved reasoning accuracy. Methods build on each other conceptually: CoT introduces explicit reasoning, Self-Consistency adds sampling, ToT adds structured search, GoT adds merging operations, and MCTS adds learned value guidance.

## **13.2.1 Chain-of-Thought (CoT)**

Chain-of-Thought prompting [122] is the foundation of all test-time scaling methods. Rather than directly outputting an answer, the model generates intermediate reasoning steps that decompose complex problems into manageable sub-problems.

**Zero-Shot CoT.** Kojima et al. [123] demonstrated that appending “Let’s think step by step” to a prompt elicits reasoning behavior without any exemplars. This simple trigger activates latent reasoning capabilities in sufficiently large models ( _≥_ 100B parameters).

**Few-Shot CoT.** Wei et al. [122] showed that providing a few exemplars with explicit reasoning traces enables smaller models to reason effectively:

> 🖼 [Figure: image omitted from PDF extraction]

where _zi_ are hand-written reasoning traces for exemplar ( _xi, yi_ ).

**Formal characterization.** CoT converts a single-step prediction _p_ ( _y|x_ ) into a multi-step sequential generation:

> 🖼 [Figure: image omitted from PDF extraction]

where _z[∗]_ = ( _z_ 1 _, z_ 2 _, . . . , zT_ ) is the greedy reasoning chain. The summation over all possible chains is intractable; standard CoT uses a single sample (greedy or temperature sampling).

**Limitations.** Single-chain CoT is fragile: if an early reasoning step is wrong, all subsequent steps build on a flawed foundation with no mechanism for recovery.

## **13.2.2 Self-Consistency (Majority Voting)**

Self-Consistency [124] addresses CoT’s single-chain fragility by sampling **multiple independent reasoning chains** and taking a majority vote over the final answers:

> 🖼 [Figure: image omitted from PDF extraction]

**Key properties** :



- Uses temperature _T >_ 0 sampling to generate diverse chains (typically _T_ = 0 _._ 7–1 _._ 0)

- No interaction between chains — fully parallelizable

- Accuracy improves monotonically with _N_ (diminishing returns after _N ≈_ 40)

- On GSM8K: CoT = 56.5%, Self-Consistency ( _N_ =40) = 74.4% (with PaLM-540B [221])

- Equivalent to **Best-of-N with outcome reward** (majority vote acts as implicit ORM)

## **Why Majority Voting Works**

If the model has probability _p >_ 0 _._ 5 of generating a correct reasoning chain, then by the law of large numbers, majority voting over _N_ independent samples approaches 100% accuracy as _N →∞_ . Even with _p_ = 0 _._ 3 (model is usually wrong), if correct answers concentrate on one value while incorrect answers are diverse, majority voting still recovers the correct answer. This is the statistical foundation of test-time scaling.

## **13.2.3 Tree-of-Thoughts (ToT)**

Tree-of-Thoughts [234] generalizes CoT from a **linear chain** to a **tree structure** , enabling the model to explore multiple reasoning paths, evaluate intermediate states, and backtrack from unpromising branches. This introduces deliberate planning into the reasoning process.

**Core Abstraction.** A reasoning problem is decomposed into a search over a tree where:

- **Root** : Initial problem statement _x_

- **Nodes** : Partial reasoning states _s_ = ( _x, z_ 1 _, . . . , zk_ )

- **Edges** : Individual reasoning steps (“thoughts”) _zk_ +1

- **Leaves** : Complete solutions with final answers

- **Value function** : _V_ ( _s_ ) estimates how promising a partial solution is

## **Formal Definition.**

ToT = ( _G, E, V, πθ,_ Search) (13.5)

where:

- _G_ : **Thought generator** — produces _b_ candidate next thoughts: _{z_[(1)] _, . . . , z_[(] _[b]_[)] _} ∼ πθ_ ( _·|s_ )

- _E_ : **State evaluator** — scores partial solutions: _V_ ( _s_ ) _∈{sure_ , _maybe_ , _impossible}_ or _V_ ( _s_ ) _∈_ [0 _,_ 1]

- _πθ_ : The language model generating thoughts

- Search: Search algorithm (BFS or DFS)

**Search Algorithms. BFS (Breadth-First Search):**

1. Generate _b_ candidate thoughts for each node at current depth

2. Evaluate all candidates with _V_ ( _·_ )

3. Keep top- _k_ most promising states (beam search)

4. Advance all _k_ states to the next level



> 🖼 [Figure: image omitted from PDF extraction]

**Figure 13.3:** Tree-of-Thoughts on the “Game of 24” task: use operations on 4, 9, 10, 13 to make 24. At each level, the model generates _b_ = 3 candidate thoughts, evaluates each (sure/maybe/impossible), prunes unpromising branches, and expands the most promising ones. The green path leads to a solution; red paths are pruned early.

5. Repeat until a solution is found or depth limit reached

## **DFS (Depth-First Search):**

1. Generate _b_ candidate thoughts for current state

2. Evaluate: if _V_ ( _s_ ) = _impossible_ , backtrack immediately

3. If _V_ ( _s_ ) = _sure/maybe_ , recurse deeper (pick the most promising)

4. If depth limit reached without solution, backtrack

5. Continue until solution found or all branches explored

## **ToT: Value Evaluation Prompt**

```
#TheLLMevaluatespartialreasoningstates:
EVAL_PROMPT="""Evaluateifthispartialsolutioncanreach24.
Numbersremaining:[4,4,10]
Stepssofar:13-9=4
Cantheseremainingnumbers(4,4,10)becombinedusing+,-,*,/
tomake24?
Analysis:4*(10-4)=4*6=24.Yes!
Judge:sure/maybe/impossible
Answer:sure"""
#Thoughtgenerationprompt:
GEN_PROMPT="""Input:491013
Possiblenextsteps:
1.13-9=4(left:4410)
2.10+13=23(left:4923)
3.9-4=5(left:51013)
..."""
```

**Computational Cost.** For ToT with branching factor _b_ , depth _d_ , and beam width _k_ : LLM calls (BFS) = � _k_ �� _· b_ � + � _k_ �� _· b_ � = 2 _kb_ per level = _⇒_ Total = 2 _kbd_ (13.6) generation evaluation

For the 24 game: _b_ = 3 _, k_ = 2 _, d_ = 3 = _⇒_ 36 LLM calls vs. 1 for standard CoT.



**Results.** On the Game of 24 (a challenging arithmetic reasoning task), ToT achieves 74% success rate vs. CoT’s 4% — a massive improvement from structured search over the same base model (GPT-4).

## **13.2.4 Graph-of-Thoughts (GoT)**

Graph-of-Thoughts [235] extends ToT from a tree to a **directed acyclic graph (DAG)** , introducing a critical capability: **merging** partial solutions from different branches. This allows the model to synthesize insights from multiple reasoning paths into a single refined solution.

**Key Operations.** GoT introduces three operations beyond ToT:

- **Generate** : Produce new thoughts from a state (same as ToT)

- **Aggregate/Merge** : Combine multiple thoughts into one refined thought — this is impossible in a tree

- **Refine** : Iteratively improve a thought based on feedback

- **Score** : Evaluate thought quality (same as ToT’s value function)

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 13.4:** Comparison of CoT (linear chain), ToT (tree — branches but no merging), and GoT (DAG — branches can merge). For a sorting task, GoT can split the array into sub-problems, solve them independently (parallel), then **merge** the results — impossible in a pure tree structure. This enables divide-and-conquer reasoning.

**Graph Operations (formal).** Let _V_ = _{v_ 1 _, . . . , vn}_ be thought vertices and _E ⊆V ×V_ be directed edges. GoT supports:

|**Generate**(_v_) :_v →{vc_1_, . . . , vcb}_|(create children)|(13.7)|
|---|---|---|
|**Aggregate**(_v_1_, . . . , vk_)_→v_merged|(merge _k_ thoughts into one)|(13.8)|
|**Refne**(_v, n_)_→v′_|(improve _v_ through _n_ iterations)|(13.9)|
|**Score**(_v_)_→s ∈_[0_,_1]|(evaluate thought quality)|(13.10)|



The **Aggregate** operation is the key differentiator: it creates edges from multiple parent nodes to a single child, forming a DAG rather than a tree. This enables:

- **Divide-and-conquer** : Split problem _→_ solve sub-problems in parallel _→_ merge solutions

- **Ensemble reasoning** : Generate multiple perspectives, then synthesize the best ideas

- **Iterative refinement** : Feed evaluation results back to improve earlier thoughts



**Results.** On sorting (a task requiring merging), GoT achieves 62% cost reduction vs. ToT at equivalent quality. On set intersection and keyword counting, GoT matches ToT quality with 30–40% fewer LLM calls due to the merge operation enabling more efficient decomposition.

## **13.2.5 Best-of-N with Reward Models**

Best-of-N (BoN) [196, 236] is the simplest scaling method that uses a **learned reward model** to select among candidates:

> 🖼 [Figure: image omitted from PDF extraction]

**Variants by reward model type** :

- **BoN with ORM** : Score complete solutions; select the highest-scoring one. Equivalent to Self-Consistency when ORM _≈_ correctness check.

- **BoN with PRM** : Score at each reasoning step; select the solution with highest minimum step score (least likely to have an error at any step).

- **Weighted BoN** : Weight candidates by reward: _y[∗] ∼_ softmax( _R_ ( _y_ 1) _/τ, . . . , R_ ( _yN_ ) _/τ_ ).

## **BoN Scaling Law**

For a model with per-sample accuracy _p_ , the probability of at least one correct sample in _N_ tries:

_P_ (success with BoN) = 1 _−_ (1 _− p_ ) _[N]_ (13.12)

With a perfect reward model (oracle that always selects correctly):

• _p_ = 0 _._ 3 _, N_ = 10: success = 97% • _p_ = 0 _._ 1 _, N_ = 50: success = 99 _._ 5%

In practice, imperfect reward models cap the effective _N_ — beyond _N ≈_ 64–256, reward model errors dominate and accuracy plateaus or decreases ( **reward hacking** ).

**13.2.6 Monte Carlo Tree Search (MCTS) for Reasoning**

MCTS [19, 237] combines the structured exploration of ToT with **learned value estimates** and **visit-count statistics** to allocate inference compute optimally. Originally developed for game-playing (AlphaGo [19]), MCTS has been adapted for LLM reasoning by systems including AlphaProof [238] and rStar [239].

**Algorithm (adapted for LLM reasoning).** Each MCTS iteration consists of four phases:

**UCB for Reasoning.** Node selection uses PUCT (Predictor + UCB applied to Trees):

> 🖼 [Figure: image omitted from PDF extraction]

where _P_ ( _s, a_ ) = _πθ_ ( _a|s_ ) is the LLM’s prior probability of generating step _a_ from state _s_ . This biases exploration toward steps the LLM already considers likely, while the UCB term encourages trying under-explored alternatives.

**MCTS for Math Reasoning: Running Example**

**Problem** : Prove that _√_ 2 is irrational. **Iteration 1** (Selection _→_ root, Expansion):



> 🖼 [Figure: image omitted from PDF extraction]

**Figure 13.5:** Four phases of MCTS for reasoning: (1) **Selection** : traverse tree using UCB to find a promising leaf; (2) **Expansion** : generate new reasoning steps from the leaf; (3) **Simulation** : complete the reasoning to a terminal state and evaluate; (4) **Backpropagation** : update value estimates along the path.

   - Generate 3 candidate first steps: 1. “Assume for contradiction that _√_ 2 = _p/q_ in lowest terms.” ( _P_ = 0 _._ 7) 2. “Consider the decimal expansion of _√_ 2 = 1.414...” ( _P_ = 0 _._ 15) 3. “Use the fundamental theorem of arithmetic.” ( _P_ = 0 _._ 10)

   - • Rollout from _z_ 1: reaches correct proof in 4 steps _→ r_ = 1 _._ 0

- Rollout from _z_ 2: fails (decimal doesn’t prove irrationality) _→ r_ = 0 _._ 0

- • Backprop: _Q_ ( _s_ 0 _, z_ 1) = 1 _._ 0, _N_ ( _s_ 0 _, z_ 1) = 1

- **Iteration 2** (Selection: pick _z_ 1 by UCB):

• Expand from state “Assume _√_ 2 = _p/q_ ...”: 1. “Then 2 = _p_[2] _/q_[2] , so _p_[2] = 2 _q_[2] .” ( _P_ = 0 _._ 8) 2. “Then _p_ and _q_ share no common factors.” ( _P_ = 0 _._ 15) • Rollout from _z_ 4: correct continuation _→ r_ = 1 _._ 0 • Backprop: _Q_ ( _s_ 0 _, z_ 1) = 1 _._ 0, _Q_ ( _s_ 1 _, z_ 4) = 1 _._ 0

**After 20 iterations** : The tree has explored 8 distinct reasoning paths. The most-visited path is selected as the final proof: _z_ 1 _→ z_ 4 _→ z_ 6 _→ z_ 8 (classical proof by contradiction via even/odd argument).

## **Comparison: ToT vs. MCTS.**

## **13.2.7 Beam Search over Reasoning Steps**

Beam search — long standard in NMT and text generation — can be applied at the _reasoning step_ level rather than the token level. Instead of tracking the top- _k_ token sequences, we track the top- _k_ **reasoning prefixes** :

> 🖼 [Figure: image omitted from PDF extraction]

where the scoring combines the LLM log-probability (fluency) with a value model estimate (correctness). This is effectively ToT-BFS with a learned value function rather than a prompted one.



**Table 13.1:** Tree-of-Thoughts vs. Monte Carlo Tree Search for reasoning.

|**Dimension**|**ToT**|**MCTS**|
|---|---|---|
|Value estimation|LLM<br>prompt<br>(“sure/may-|Learned value network + rollout statistics|
||be/impossible”)||
|Exploration|Fixed beam width; no revisit-|UCB adaptively allocates budget to promising|
||ing|nodes|
|Compute allocation|Uniform across depth levels|Focused:<br>more simulations on harder sub-|
|||problems|
|Training integration|No training; pure prompting|Can distill MCTS policy into the base model [19]|
|Best for|Simple branching problems (24|Complex problems requiring deep exploration|
||game)|(proofs, code)|



## **13.2.8 Iterative Refinement and Self-Correction**

Rather than exploring _breadth_ (multiple parallel chains), iterative refinement invests compute in _depth_ — repeatedly improving a single solution:

> 🖼 [Figure: image omitted from PDF extraction]

where _e_[(] _[t]_[)] may come from:

- **Self-verification** : Ask the model to check its own answer

- **External verification** : Run code, check math symbolically

- **Critic model** : A separate model identifies errors

Notable methods: **Self-Refine** [240] (iterative self-feedback), **Reflexion** [224] (verbal RL via reflections stored in memory), and **LATS** [225] (tree search + reflection-based pruning).

## **13.2.9 Method Comparison and Selection Guide**

**Table 13.2:** Comprehensive comparison of test-time scaling methods.

|**Method**|**Structure**|**LLM Calls**|**Parallelizable**|**Needs RM?**|**Best For**|
|---|---|---|---|---|---|
|CoT [122]|Chain|1|N/A|No|Easy–medium problems|
|Self-Consistency [124]|Parallel chains|_N_|✓Fully|No (majority vote)|Math with discrete answers|
|Best-of-N + ORM|Parallel chains|_N_ + 1|✓Fully|Yes (ORM)|General tasks with good RM|
|Best-of-N + PRM|Parallel chains|_N_ + _N·K_|✓Fully|Yes (PRM)|Complex multi-step reasoning|
|ToT [234]|Tree (BFS/DFS)|_O_(_kbd_)|Partial|LLM-as-judge|Structured search problems|
|GoT [235]|DAG|_O_(_kbd_)|Partial|LLM-as-judge|Decomposable problems|
|MCTS [237]|Tree + values|_O_(_N_sim_· d_)|Partial|Yes (value net)|Hard proofs, coding|
|Self-Refne [240]|Linear (iterative)|2_T_|No|Self-critic|Open-ended generation|
|LATS [225]|Tree + refection|_O_(_N · d_)|Partial|LLM-as-judge|Agent tasks|



## **When to Use Which Method**

- **Budget** _<_ **5** _×_ **base cost** : Use CoT or Self-Consistency. Maximum bang for the buck.

- **Budget 5–50** _×_ : Use Best-of-N with PRM (if you have a good reward model) or ToT-BFS with _b_ = 3 _, k_ = 2.

- **Budget 50–500** _×_ : Use MCTS with a trained value function. This is the regime where DeepSeek-R1 and OpenAI o1 operate — long reasoning chains with implicit tree search.

- **Parallelism required** : Self-Consistency and Best-of-N are fully parallel; ToT/MCTS require sequential depth expansion.

- **No reward model available** : Use Self-Consistency (majority vote) or ToT with LLM-asjudge evaluation.



- **Decomposable problems** : GoT excels when the problem has natural sub-problems (sorting, multi-document synthesis, code with modules).

## **The Implicit Test-Time Scaling in Reasoning Models**

Modern reasoning models (DeepSeek-R1 [15], OpenAI o1/o3 [241, 242]) perform **implicit testtime scaling** via long chain-of-thought generation. Their “thinking” tokens serve a function analogous to MCTS rollouts: the model explores multiple approaches, backtracks (“Wait, let me reconsider...”), verifies intermediate steps, and allocates more tokens to harder sub-problems. The key insight of R1/o1 training is that GRPO/RL teaches the model to perform this implicit search _within a single generation_ , eliminating the need for external orchestration (ToT prompts, MCTS infrastructure). The model becomes its own search algorithm.
