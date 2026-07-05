---
title: "Paradigm Comparison · Major Techniques in Agentic RL"
chapter: "LLM Agentic Training"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "220–230"
file_path: "book/02_rl_methods_for_llms/09_llm_agentic_training/04_paradigm_comparison.md"
tags: []
---
## **12.4 Paradigm Comparison**

**Table 12.1:** Traditional RL Buffers vs. LLM Agent Buffers

|**Feature**|**Traditional RL Bufer**|**LLM Agent Bufer**|
|---|---|---|
|**Data Format**|Continuous vectors / tensors|Tokenized text, JSON, code blocks, tool outputs|
|**Data Volume**|Massive (105–107 items)|Small to medium (103–105 traces)|
|**Primary Goal**|Breaking data correlation|Providing reasoning demonstrations|
|**Sampling**|Random uniform / PER|Semantic retrieval / success priority / diversity|
|**State Size**|Fixed (e.g., 84_×_84 pixels)|Variable (1K–128K tokens per state)|
|**Action Space**|Discrete/continuous vectors|Structured text (reasoning + tool calls)|
|**Reward Source**|Environment simulator|External execution / LLM judge / unit tests|



## **12.5 Major Techniques in Agentic RL**

**Table 12.2:** Key methods for training LLM agents with RL.

|**Method**|**Type**|**Key Idea**|
|---|---|---|
|**STaR** [223]|Iterative SFT|Bootstrap reasoning by fne-tuning on own suc-|
|||cessful traces|
|**Refexion** [224]|In-context RL|Verbal self-critique stored as episodic memory;|
|||no weight updates|
|**ReAct** [127]|Prompting|Interleave reasoning (“think”) and acting (“tool|
|||call”) in a single generation|
|**LATS** [225]|Tree search|Monte Carlo Tree Search over action sequences;|
|||backpropagate rewards|
|**AgentQ** [226]|Of-policy RL|DPO on agent trajectories with AI-generated|
|||preference pairs|
|**OpenHands** [227]|GRPO|Group-relative optimization with execution-|
|||based rewards (tests pass/fail)|
|**Voyager** [228]|Skill library|Successful code snippets stored and retrieved for|
|||compositional reuse|
|**RLEF** [229]|Online RL|RL from Execution Feedback — binary reward|
|||from code/test execution|





## **12.5.1 STaR: Self-Taught Reasoner (Detailed)**

STaR [223] is an **iterative self-improvement** method that bootstraps reasoning capabilities without external reward models. The core insight: if the model can occasionally solve a problem correctly, it can learn from its own successes.

**Algorithm** :

1. **Generate** : For each problem _xi_ in dataset _D_ , sample a reasoning trace _zi ∼ πθ_ ( _·|xi_ ) followed ˆ

by an answer _yi_ .

- ˆ

- 2. **Filter** : Keep only traces where _yi_ = _yi[∗]_[(correct answer).][Define success set] _[ D]_[pass][=] _[ {]_[(] _[x][i][, z][i][, y] i[∗]_[) :] ˆ _yi_ = _yi[∗][}]_[.]

3. **Rationalization** (key innovation): For problems where the model failed, generate a “rationalization” — a trace conditioned on the correct answer: _zi_[rat] _∼ πθ_ ( _·|xi, yi[∗]_[).][This][teaches][the] model to reason _backward_ from solutions.

4. **Fine-tune** : Update _θ_ via SFT on _D_ pass _∪D_ rationalized.

5. **Iterate** : Repeat from step 1 with the improved model.

> 🖼 [Figure: image omitted from PDF extraction]

**Convergence dynamics** : Each iteration _k_ increases the model’s solve rate _pk_ . If _p_ 0 = 0 _._ 3 (solves 30% of problems), after rationalization + SFT, _p_ 1 _≈_ 0 _._ 5. Typically converges in 3–5 iterations to _p ≈_ 0 _._ 7–0 _._ 9.

## **STaR Rationalization Prompt**

```
#Standardgeneration(Step1):
PROMPT="""Solvethefollowingproblemstepbystep.
Problem:Astorehas45apples.Itsells3/5ofthem.Howmanyremain?
Let’sthinkstepbystep:"""
#Rationalizationprompt(Step3-conditionedoncorrectanswer):
PROMPT_RATIONALIZE="""Solvethefollowingproblemstepbystep.
Thecorrectansweris18.
Problem:Astorehas45apples.Itsells3/5ofthem.Howmanyremain?
Let’sthinkstepbysteptoarriveat18:"""
#Agentvariant(codetaskwitherrorconditioning):
PROMPT_AGENT_RATIONALIZE="""Thefollowingcodetaskfailedwiththeerror
below.
Generateacorrectsolutionstepbystep.
Task:Implementbinarysearchthathandlesduplicates.
Previouserror:IndexError:listindexoutofrange(line12)
Correctbehavior:Returnleftmostindexoftarget.
Letmefixthisbyreasoningabouttheboundaryconditions:"""
```

## **STaR Variants for Agents**

- **Quiet-STaR** [230]: Inserts “thinking tokens” between every token of generation. The model learns to reason _implicitly_ without explicit CoT prompting. Training objective: predict next tokens better when thinking tokens are included.

- **STaR for Code Agents** : Replace answer verification with test execution. “Correct” = all tests pass. Rationalization = generate a new approach conditioned on the error message.



- **V-STaR** [231]: Adds a verifier model trained on ( _z, y,_ correct/incorrect) triples. The verifier provides process-level supervision, filtering bad reasoning traces that accidentally reach correct answers.

## **12.5.2 Reflexion: Verbal Reinforcement Learning (Detailed)**

Reflexion [224] introduces a radical paradigm: **RL without weight updates** . Instead of gradientbased learning, the agent improves through natural-language self-critique stored in an episodic memory.

## **Full Architecture** :

1. **Actor** : The LLM agent _π_ that executes actions in the environment.

2. **Evaluator** : A binary signal (task success/failure) or a scalar heuristic (e.g., number of test cases passed).

3. **Self-Reflection Generator** : Given the failed trajectory _τ_ fail and environment feedback, generates a natural-language reflection _r_ text:

> 🖼 [Figure: image omitted from PDF extraction]

4. **Episodic Memory** : A sliding window buffer _M_ = [ _r_ 1 _, r_ 2 _, . . . , rm_ ] of past reflections (typically _m ≤_ 3 to fit in context).

5. **Retry Loop** : On the next attempt, reflections are injected into the prompt:

> 🖼 [Figure: image omitted from PDF extraction]

**Example reflection** : _“In my previous attempt, I called the search API before validating the input format, which caused a 400 error. Next time, I should validate the JSON schema first, then make the API call.”_

## **Reflexion: Agent Prompt with Injected Memory**

```
#===ATTEMPT2PROMPT(afterfirstfailure)===
SYSTEM="""Youareacodingagent.Youcanrunbashcommandsandeditfiles.
Completethetaskbelow.Learnfromyourpreviousreflections."""
USER="""Task:Fixthefailingtestinauth_service .py
===REFLECTIONSFROMPREVIOUSATTEMPTS===
[Attempt1reflection ]:Itriedtomodifytheauthenticate ()function
directlybutforgotthatitdependsontoken_validator ().Thetest
failedbecausetoken_validator ()wasstillreturningtheoldformat.
IshouldtracethedependencychainFIRST:checkwhatauthenticate ()
calls ,thenfixtherootcause( token_validator ),notthesymptom.
===ENDREFLECTIONS===
Therepositoryisin/workspace /.Thefailingtestis:
test_auth.py:: test_expired_token_returns_401
Beginbyreadingtherelevantfiles ,thenfixtheissue."""
```

**Strengths and Limitations** :



**Strengths Limitations** Zero gradient computation; works with frozen API Limited to context window; can’t accumulate infimodels (GPT-4) nite knowledge Fast iteration (seconds per retry vs. hours for RL No generalization to unseen tasks (memory is tasktraining) specific) Interpretable: human-readable self-corrections Relies on the model’s existing ability to identify errors Composes with any base agent architecture Degrades when base model is too weak to generate useful critiques

## **12.5.3 ReAct: Reasoning + Acting (Detailed)**

ReAct [127] establishes the dominant prompting paradigm for tool-using agents by **interleaving explicit reasoning steps with environment actions** in a single generation stream.

## **ReAct System Prompt (Typical)**

```
SYSTEM="""Youarearesearchassistantwithaccesstothefollowingtools:
-search(query):Searchthewebforinformation
-lookup(term):LookupatermonthecurrentWikipediapage
-finish(answer):Submityourfinalanswer
Solvetheuser ’squestionbyinterleavingThoughtandActionsteps.
Format:
Thought:<yourreasoningaboutwhattodonext >
Action:<tool_name >( arguments)
YouwillreceiveanObservationaftereachAction.Useittoplan
yournextstep.Continueuntilyoucanprovideafinalanswer.
Rules:
-Alwaysthinkbeforeacting
-Neverguess-verifywithtools
-Usefinish ()onlywhenyouareconfidentinyouranswer"""
USER="WhowasthepresidentoftheUSwhentheiPhonewasreleased?"
```

## **Generation format** :

## **ReAct Trace Format**

```
Thought:IneedtofindwhentheiPhonewasreleased ,thendetermine
whowaspresidentatthattime.Letmesearchforthereleasedate.
Action:search("iPhoneoriginalreleasedate")
Observation:TheoriginaliPhonewasreleasedonJune29,2007.
Thought:TheiPhonecameoutJune2007.NowIneedtofindwhowas
theUSpresidentinJune2007.
Action:lookup("PresidentoftheUnitedStatesin2007")
Observation:GeorgeW.Bushservedasthe43rdpresidentfrom
January20,2001toJanuary20,2009.
Thought:GeorgeW.Bushwaspresidentfrom2001 -2009 ,whichcovers
June2007whentheiPhonewasreleased.Ihavemyanswer.
Action:finish("GeorgeW.BushwastheUSpresidentwhentheiPhone
wasreleasedonJune29,2007.")
```

**Formal definition** : A ReAct trajectory is _τ_ = ( _t_ 1 _, a_ 1 _, o_ 1 _, t_ 2 _, a_ 2 _, o_ 2 _, . . ._ ) where:

- _ti_ : Thought (internal reasoning, not executed)

- _ai_ : Action (tool call, executed in environment)

- _oi_ : Observation (environment response, appended to context)



**Why it works** : Thoughts create an “inner monologue” that helps the model plan before acting, reducing impulsive tool calls. The explicit reasoning trace also makes the agent’s decision process **auditable** and **debuggable** .

## **Training ReAct agents with RL** :

- **Action-level rewards** : Only actions receive reward signals (thoughts are auxiliary).

- **Thought quality** : Implicitly optimized — better thoughts _→_ better actions _→_ higher rewards.

- **Format enforcement** : Include format penalties in the reward for malformed actions (missing JSON, hallucinated tools).

- **RL objective** : _r_ ( _τ_ ) = _r_ task _− λ_ format _·_ format_violations _− λ_ length _·_ num_steps

## **12.5.4 LATS: Language Agent Tree Search (Detailed)**

LATS [225] applies **Monte Carlo Tree Search (MCTS)** to LLM agent action selection, trading inference compute for significantly better trajectories.

**Algorithm (adapted for LLM agents)** :

1. **Selection** : Starting from root (initial state), traverse the tree using UCB1:

> 🖼 [Figure: image omitted from PDF extraction]

where _Q_[¯] = average reward of subtree, _N_ = visit counts, _c_ = exploration constant.

2. **Expansion** : At a leaf node, generate _k_ candidate actions via LLM sampling (temperature _>_ 0): _{a_ 1 _, . . . , ak} ∼ πθ_ ( _·|s_ leaf)

3. **Simulation** : For each candidate, execute the action in the environment and continue with a fast rollout policy (greedy decoding) until terminal state or depth limit.

4. **Backpropagation** : Propagate the terminal reward up through all ancestor nodes, updating _Q_[¯] and _N_ counts.

5. **Repeat** : Run steps 1–4 for a fixed computation budget (e.g., 50–200 iterations).

6. **Action selection** : Choose the most-visited child of the root.

## **LLM-specific adaptations** :

- **Value function** : Use a separate LLM call to estimate state value: “On a scale of 0–1, how likely is this state to lead to task success?”

- **Reflection-based pruning** : When a branch fails, generate a reflection and prune similar branches.

- **Caching** : Store LLM outputs at each node to avoid redundant generation during backtracking.

- **Depth budget** : Limit tree depth to 10–20 steps (agents rarely need more).

**Performance** : On WebShop (web navigation), LATS achieves 75% success vs. ReAct’s 40%. On HumanEval (code), pass@1 improves from 68% _→_ 94% with tree search. The cost: 10–50 _×_ more inference FLOPs per task.

## **LATS Prompts: Value Estimation and Node Expansion**

> `# === VALUE ESTIMATION PROMPT (used during simulation) === VALUE_PROMPT = """You are evaluating an agent ’s progress on a task.`



```
Task:BookaflightfromNYCtoLondonforunder\$500 ,departingDec15.
Currentstate(after3actions):
-SearchedflightsonKayak:found12results
-Filteredbyprice<\$500:4optionsremain
-ClickedonBritishAirways\$489option:viewingdetailspage
Onascaleof0.0to1.0,howlikelyistheagenttosuccessfully
completethetaskfromthisstate?Consider:
-Howcloseistheagenttothegoal?
-Arethereremainingobstacles(payment ,seatselection)?
-Hastheagentmadeanyerrorsthatneedcorrection?
Score:"""#Modeloutputse.g."0.75"
#===NODEEXPANSIONPROMPT(generatingcandidateactions)===
EXPAND_PROMPT="""Youareawebnavigationagent.Giventhecurrent
pagestate ,propose3DIFFERENTnextactionstotry.
Currentpage:BritishAirwaysbooking-flightdetails
Price:\$489|Departure:Dec158:30 am|Arrival:Dec158:45 pm
[Button:Select][Button:Backtoresults][Link:Farerules]
Generate3diversecandidateactions(exploredifferentstrategies):
Action1:"""#Modelgenerates3optionsfortreeexpansion
```

## **12.5.5 AgentQ: DPO on Agent Trajectories (Detailed)**

AgentQ [226] bridges **offline preference learning (DPO)** with **online agent execution** by automatically generating preference pairs from trajectory outcomes. **Pipeline** :

1. **Rollout** : Execute _N_ trajectories per task using the current policy _πθ_ .

2. **Evaluate** : Score each trajectory with execution-based reward (binary pass/fail or scalar metric).

3. **Pair construction** : For each task, construct preference pairs:

> 🖼 [Figure: image omitted from PDF extraction]

Among trajectories for the same task, the one with highest reward = chosen; lowest = rejected.

4. **DPO update** : Apply standard DPO loss over trajectory-level log-probabilities:

> 🖼 [Figure: image omitted from PDF extraction]

5. **Iterate** : Updated _πθ_ generates new (better) trajectories in the next round.

**Key design choices** :

- **MCTS-guided exploration** : Use LATS during rollout phase to generate diverse, high-quality trajectories (better training data).

- **Step-level DPO** : Instead of comparing full trajectories, compare at the _action level_ — given the same prefix, which next action leads to success?

- **Self-play improvement** : Each DPO iteration produces a better policy that generates better trajectories that produce better training pairs — a virtuous cycle.

**Results** : On WebShop, AgentQ achieves absolute 50% _→_ 82% success rate improvement over the base policy in 3 DPO iterations.



## **12.5.6 Voyager: Lifelong Learning via Skill Libraries (Detailed)**

Voyager [228] introduces **compositional skill accumulation** — the agent builds a growing library of reusable code functions that serve as high-level actions.

**Architecture** :

1. **Automatic Curriculum** : An LLM proposes progressively harder tasks based on the agent’s current skill inventory: “You can now mine wood and craft planks. Next challenge: build a crafting table.”

2. **Skill Generation** : For each task, the agent writes a JavaScript function (executable code) that solves it:

      - skill _i_ = LLM(task _i,_ environment_docs _,_ error_feedback) (12.11)

3. **Verification** : Execute the code in the environment. If it succeeds, add to the skill library. If not, iterate with error feedback (up to 5 retries).

4. **Skill Library** (vector DB): Each verified skill stored with:

   - Function signature + docstring (for retrieval)

   - Embedding of the task description (for semantic search)

   - Dependencies (which other skills it calls)

5. **Retrieval + Composition** : For new tasks, retrieve the top- _k_ most relevant skills and compose them:

solution = LLM(new_task _,_ retrieve(skill_library _, k_ =5)) (12.12)

**Key insight** : Skills are **compositional** — complex behaviors emerge from combining simple verified functions. The agent never forgets (library is persistent) and improves monotonically (only verified skills are added).

## **Voyager: Curriculum and Skill Generation Prompts**

```
#===AUTOMATICCURRICULUMPROMPT===
CURRICULUM_PROMPT="""YouareacurriculumdesignerforanAIagent.
Agent ’scurrentskillinventory:
-mine_wood ():Minesnearbyoak/birchtrees
-craft_planks ():Convertslogstoplanks
-craft_sticks ():Convertsplankstosticks
-mine_stone ():Minesstonewithwoodenpickaxe
Proposethenexttaskthat:
1.Buildsonexistingskills(reachablefromcurrentabilities)
2.IntroducesexactlyONEnewconceptorchallenge
3.Isconcreteandverifiable(clearsuccesscondition)
Nexttaskproposal:"""
#Output:"Craftafurnace(requires8cobblestoneblocksarranged
#inasquare).Youalreadyknowmine_stone ()."
#===SKILLGENERATIONPROMPT===
SKILL_GEN_PROMPT="""WriteaJavaScriptfunctiontoaccomplishthistask
inMinecraft.UsethebotAPI(bot.dig ,bot.craft ,bot.equip ,etc.)
Task:Smelt5ironingotsusingafurnace.
Prerequisitesavailable:mine_stone (),craft_furnace (),mine_iron_ore ()
Errorfrompreviousattempt:"Cannotsmeltwithoutfuelinfurnace"
Writethecorrectedfunction:
asyncfunctionsmeltIronIngots (bot ,count =5){"""
```



## **12.5.7 RLEF: RL from Execution Feedback (Detailed)**

RLEF [229] applies **online RL with deterministic execution-based rewards** to code generation agents, establishing the simplest effective paradigm for agentic training.

**Training loop** :

1. **Sample task** : Draw a coding problem with test cases ( _x,_ tests) from the training set.

2. **Generate** : The agent produces a solution trajectory (reading files, writing code, running tests) using the current policy _πθ_ .

3. **Execute** : Run the test suite in a sandboxed environment. Reward:

> 🖼 [Figure: image omitted from PDF extraction]

4. **Update** : Apply GRPO/PPO using _r_ as the reward signal.

5. **Repeat** : Thousands of iterations with fresh tasks.

**Why execution feedback is ideal for RL** :

- **Zero noise** : Unlike human preferences, test results are deterministic. Same code _→_ same reward every time. This eliminates reward noise that destabilizes RL training.

- **Infinite scale** : Can generate unlimited tasks programmatically (random algorithms, API integration tests, data transformations).

- **No reward hacking** : Unlike learned reward models, a test suite can’t be “fooled” (assuming tests are well-written). The agent must actually solve the problem.

- **Dense signal** : Partial test passage ( _r_ = 0 _._ 6) provides richer gradient than binary pass/fail.

## **12.5.8 OpenHands / SWE-Agent: GRPO for Software Engineering**

OpenHands [227] and SWE-Agent [232] apply GRPO to train agents that autonomously resolve GitHub issues — reading code, writing patches, and running test suites.

**Training specifics** :

- **Environment** : Docker container with full repo, test suite, and developer tools (git, grep, lint).

- **Action space** : Bash commands, file edits, git operations, test execution.

- **Trajectory length** : 15–50 actions typical for resolving a GitHub issue.

- **Reward** : Binary — does the generated patch pass the issue’s regression tests?

- **Group size** : _N_ = 8–16 trajectories per issue for GRPO normalization.

- **Curriculum** : Start with issues labeled “good first issue”, progress to complex multi-file refactors.

**State-of-the-art results** : SWE-bench Verified: 30% _→_ 55% resolve rate after RL training (vs. SFT-only baseline).



## **OpenHands / SWE-Agent: System Prompt**

```
SYSTEM="""Youareanautonomoussoftwareengineer.Youaregivena
GitHubissuetoresolve.Youhaveaccesstothefullrepositoryin
/workspace/andcanexecuteanybashcommand.
AVAILABLECOMMANDS:
-bash(command):Executeashellcommand
-edit(file ,start_line ,end_line ,new_content):Editafile
-search(pattern ,path):Searchfortextinfiles
-submit ():Submityourpatchwhendone
WORKFLOW:
1.Readtheissuecarefullyandunderstandtheexpectedbehavior
2.Explorethecodebasetofindrelevantfiles
3.Reproducethebug(write/runatestthatfails)
4.Implementthefix
5.Verifythefix(runthetestagain-mustpass)
6.Runthefulltestsuitetocheckforregressions
7.Submitwhenalltestspass
RULES:
-DoNOTmodifytestfilesunlesstheissueexplicitlyasksforit
-Preferminimal ,targetedchangesoverlargerefactors
-Alwaysverifyyourfixbeforesubmitting"""
USER="""GitHubIssue#4521:‘DataFrame.merge ()‘silentlydrops
rowswhen‘on ‘columncontainsNaNvalues.
Expected:NaNkeysshouldbepreserved(matchedwithotherNaNrows)
Actual:RowswithNaNkeysaredroppedentirely
```

```
Repository:/workspace/pandas -dev/pandas/"""
```

## **The Future: RL + Agents**

The field is converging on a pattern: **online RL with execution-based rewards** applied to multi-step agent trajectories. Key trends:

- GRPO/PPO with binary pass/fail rewards from code execution or tool success

- Curriculum learning: start with easy tasks, progressively increase difficulty

- Trajectory-level optimization (not token-level) — reward only at the end of a multi-step sequence

- Hybrid approaches: use retrieval (non-parametric) for rare tasks + RL (parametric) for common ones

- Scaling law: more compute at inference (search/retry) often beats more training compute
