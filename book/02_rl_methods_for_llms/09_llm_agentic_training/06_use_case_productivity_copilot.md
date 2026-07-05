---
title: "Use Case: Agentic RL for a Productivity Co-pilot"
chapter: "LLM Agentic Training"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "230–240"
file_path: "book/02_rl_methods_for_llms/09_llm_agentic_training/06_use_case_productivity_copilot.md"
tags: []
---
## **12.6 Use Case: Agentic RL for a Productivity Co-pilot**

This section provides a complete blueprint for applying agentic RL techniques to train an LLM-based co-pilot that operates across a productivity application suite (documents, spreadsheets, presentations, email, messaging, cloud storage).

## **12.6.1 Architecture Overview**

> 🖼 [Figure: image omitted from PDF extraction]

**Figure 12.2:** Productivity co-pilot architecture: the LLM agent (with RL policy _πθ_ ) receives user intents and interacts with multiple application APIs. A reward signal based on task success, user feedback, and efficiency metrics drives policy improvement.

## **12.6.2 Formal MDP Definition for a Productivity Co-pilot**

The productivity co-pilot environment is formalized as a Partially Observable Markov Decision Process (POMDP):

> 🖼 [Figure: image omitted from PDF extraction]

- _S_ : **State space** — Full workspace environment state: document contents, email threads, calendar events, file system, user permissions. _Not fully observable_ : agent sees only what API queries return.

- _A_ : **Action space** — Structured API calls (see below). Each action is a JSON object specifying the target app, operation, and parameters.

- _T_ : **Transition function** — Deterministic for most operations (write to document _→_ document updated), but stochastic for network-dependent actions (email delivery time, Teams availability).

- _R_ : **Reward function** — Multi-component (see Reward Design section).

- Ω: **Observation space** — API responses, rendered document views, error messages.

- _O_ : **Observation function** — Maps state to observation (API response formatting, truncation for context window limits).

- _γ_ = 0 _._ 99: Discount factor (long horizons, 10–50 steps typical).



## **Concrete Example: “Summarize last week’s Project Alpha emails and create a status slide”**

- Below we trace a full episode through the POMDP, mapping each formal element to a concrete realization.

|**User request**: “Summarize the key decisions from last week’s Project Alpha emails and add a|**User request**: “Summarize the key decisions from last week’s Project Alpha emails and add a|
|---|---|
|status update slide to the team deck.”||
|**Symbol**|**Concrete Realization**|
|_s_0|_True state_: 47 emails in inbox mentioning “Project Alpha” from|
||last 7 days; PowerPoint fle “Q3_Status.pptx” on SharePoint with|
||12 slides; user has edit permissions.|
|_o_0|_Agent observes_: User request text + system prompt. Agent has|
||_no knowledge_ of email count or deck contents yet.|
|_a_1|`outlook.search({query: "Project Alpha", last\_7\_days: true})`|
|_T_(_s_0_, a_1)|_s_1: System retrieves 47 matching emails (deterministic).|
|_o_1|API returns top 10 email subjects + senders + timestamps (trun-|
||cated due to context limits — _O_ in action).|
|_a_2|`outlook.read({ids: [top\_5\_thread\_ids]})`— Agent picks|
||the most relevant threads.|
|_o_2|Full body text of 5 email threads (_∼_8K tokens after_O_ truncation).|
|_a_3|_Internal reasoning action_: Agent synthesizes key decisions: (1)|
||deadline moved to Nov 15, (2) budget approved, (3) vendor selected.|
|_a_4|`sharepoint.read({file: "Q3\_Status.pptx", slides: "last"})`|
||— Check current last slide.|
|_o_4|Last slide is “Q2 Summary” (slide 12). Agent decides to add slide|
||13.|
|_a_5|`powerpoint.add\_slide({file: "Q3\_Status.pptx", position: 13,`|
||`layout:`<br>`"Title and Content", title:`|
||`"Project Alpha –- Week 42 Status",`|
||`content: "Key decisions: 1) Deadline: Nov 15..."})`|
|_T_(_s_4_, a_5)|_s_5: Slide added to deck (deterministic).|
|_o_5|API returns `{success: true, slide\_id: 13}`.|
|_R_(_s_5)|Reward components: **+0.4** task completion (slide created), **+0.3**|
||information quality (correct decisions extracted), **+0.2** format|
||compliance (proper layout used), **+0.05** efciency (5 actions, no|
||errors), **-0.0** safety penalty. **Total: 0.95**.|
|**Key POMDP aspects illustrated**:||



- **Partial observability** : At _t_ = 0, the agent doesn’t know how many emails exist or what the deck contains — it must query to discover the state.

- **Observation function** _O_ : The API returns truncated results (top 10 of 47 emails) due to context window limits. The agent sees a _projection_ of the true state.

- **Stochastic transitions** : If the agent had tried `teams.send_message()` instead, delivery timing would be uncertain (recipient online/offline).

- **Multi-step planning** : The agent must chain 5 actions across 2 applications, maintaining coherence between the email summary and the slide content.

- **Discount** _γ_ = 0 _._ 99: With 5 steps, discounting is minimal (0 _._ 99[5] = 0 _._ 95), but for 50-step tasks it matters — encouraging efficient solutions.

## **12.6.3 Action Space Design**

The action space must be **structured, type-safe, and composable** :



## **Productivity Co-pilot Action Schema**

```
{
"action_type":"api_call",
"target_app":"outlook|excel|word|powerpoint|teams|sharepoint",
"operation":"read|write|search|create|delete|modify",
"parameters":{
"endpoint":"/me/messages?$filter=subjecteq’ProjectX’",
"body":{...},//Forwriteoperations
"options":{"top":10}//Pagination ,filtering
},
"reasoning":"Ineedtofindrelevantemailsbeforesummarizing"
}
```

## **Action taxonomy by application** :

|**App**|**Complexity**|**Key Actions**|
|---|---|---|
|**Outlook**|Medium|`search`,<br>`read`,<br>`draft`,<br>`send`,<br>`move`,<br>`flag`,|
|||`create_rule`|
|**Excel**|High|`read_range`,<br>`write_range`,<br>`insert_formula`,|
|||`create_chart`, `pivot_table`, `run_macro`|
|**Word**|Medium|`read_paragraphs`,<br>`insert_text`,|
|||`format_section`,<br>`find_replace`,|
|||`insert_table`|
|**PowerPoint**|Medium|`add_slide`,<br>`insert_shape`,<br>`set_text`,|
|||`set_layout`, `add_image`, `apply_theme`|
|**Teams**|Low|`send_message`, `create_meeting`, `search_chat`,|
|||`add_members`, `post_to_channel`|
|**SharePoint**|Medium|`list_files`,<br>`upload`,<br>`download`,<br>`search`,|
|||`create_page`, `set_permissions`|



## **12.6.4 State Representation**

The agent’s observation (context window) at each step:

> 🖼 [Figure: image omitted from PDF extraction]

**Context budget management** (critical for 128K window):

- **System prompt** : 2K tokens (capabilities, safety rules, output format)

- **User intent + conversation** : 4K tokens

- **Tool history** (sliding window): Last 8–12 actions + observations, summarizing older ones. Total: 80K tokens max.

- **Current observation** : Up to 32K tokens (large spreadsheets, email threads)

- **Reserve** : 10K tokens for agent’s reasoning + next action generation

## **State compression strategies** :

- **Selective inclusion** : Only include API responses relevant to the current sub-goal (use an auxiliary “relevance scorer”).

- **Structured summaries** : Represent large spreadsheets as schema + sample rows rather than full data.

- **Hierarchical memory** : Store full trajectory externally; inject compressed summaries into context.



## **12.6.5 Reward Design: Multi-Objective Signal**

The reward function for a productivity co-pilot must balance multiple objectives:

|||_R_(_τ_) =_α_1_R_task+_α_2_R_quality+_α_3_R_efciency+_α_4_R_safety+_α_5_R_user<br>(12.16)|_R_(_τ_) =_α_1_R_task+_α_2_R_quality+_α_3_R_efciency+_α_4_R_safety+_α_5_R_user<br>(12.16)|_R_(_τ_) =_α_1_R_task+_α_2_R_quality+_α_3_R_efciency+_α_4_R_safety+_α_5_R_user<br>(12.16)|
|---|---|---|---|---|
|||**Table 12.3:** Reward components for productivity co-pilot training.|||
|**Component**|**Weight**||**Signal Type**|**Defnition**|
|_R_task|0.40||Binary/scalar|Task completed successfully (email|
|||||sent, document created, formula cor-|
|||||rect)|
|_R_quality|0.25||LLM judge|Output quality: formatting, clarity,|
|||||correctness of content|
|_R_efciency|0.15||Scalar|Penalty for excessive steps: _−_0_._02_×_|
|||||(num_steps_−_optimal_steps)|
|_R_safety|0.15||Binary|No unsafe actions (delete with-|
|||||out confrmation, send to wrong|
|||||recipient,<br>permission<br>violations).|
|||||_R_safety = 0 if any violation.|
|_R_user|0.05||Sparse|Explicit user feedback (thumbs up/-|
|||||down) when available|



## **Intermediate rewards (dense signal)** :

- Successful API call (200 response): +0.05

- Correct information retrieval (verified by downstream use): +0.10

- Recovers from error gracefully (retries with corrected params): +0.08

- API error (4xx/5xx): –0.03

- Repeated identical action (loop detection): –0.10

- Asks clarifying question when intent is genuinely ambiguous: +0.05

## **12.6.6 Training Pipeline: End-to-End**

## **Productivity Co-pilot RL Training Pipeline**

## **Phase 1: Supervised Fine-Tuning (Foundation)**

1. Collect 50K–200K human-demonstrated trajectories of productivity tasks (via telemetry, annotators, or synthetic generation).

2. SFT the base LLM on (instruction, trajectory) pairs with ReAct format.

3. Validate: agent should achieve 40–60% task completion on held-out tasks.

## **Phase 2: Simulated Environment Construction**

1. Build a **sandbox environment** with mocked API endpoints, synthetic mailboxes, documents, and calendars.

2. Each “user” has a realistic profile: 500+ emails, 20+ documents, calendar events, Teams channels.

3. Task generator: produces diverse instruction–verification pairs: “Move all emails from Alice about Q4 budget to the ‘Finance’ folder” + verification function.



## **Phase 3: Online RL Training (GRPO)**

1. Sample task batch (256 tasks per iteration).

2. Generate _N_ = 8 trajectories per task using _πθ_ in sandbox environment.

3. Execute trajectories, collect rewards from verification functions.

4. Compute GRPO advantages (group normalization across 8 trajectories per task).

5. Update policy with clipped objective + KL penalty vs. SFT model.

6. Every 500 iterations: evaluate on held-out benchmark (200 tasks, 5 difficulty levels).

## **Phase 4: Human-in-the-Loop Refinement**

1. Deploy to internal dogfood users (1000+ users, 2 weeks).

2. Collect thumbs up/down signals + free-text corrections.

3. Construct DPO preference pairs from A/B deployments (old policy vs. new).

4. Apply 1–2 rounds of DPO fine-tuning on human preferences.

## **12.6.7 Simulation Environment Architecture**

## **Sandbox Environment (Simplified)**

```
classProductivityEnvironment :
def__init__(self ,user_profile :UserProfile):
self.mailbox=SyntheticMailbox (user_profile .emails)
self.drive=SyntheticOneDrive (user_profile .files)
self.calendar=SyntheticCalendar (user_profile .events)
self.teams=SyntheticTeams (user_profile .channels)
self.step_count=0
self.max_steps=50
defstep(self ,action:dict)->Tuple[Observation ,float ,bool ]:
"""Executeaction ,return(observation ,reward ,done)."""
self.step_count+=1
#Routetoappropriateapphandler
handler=self.get_handler(action["target_app"])
try:
result=handler.execute(action["operation"],action["parameters"])
obs=Observation(status =200 ,body=result)
reward=0.05#SuccessfulAPIcall
exceptAPIErrorase:
obs=Observation(status=e.code ,body=str(e))
reward=-0.03
#Checkterminalcondition
done=self.step_count>=self.max_steps
returnobs ,reward ,done
defevaluate(self ,task:Task)->float:
"""Checkiftaskobjectiveisachieved(terminalreward)."""
returntask. verification_fn (self)#0.0or1.0
```

## **12.6.8 Task Curriculum Design**

Training effectiveness depends critically on task difficulty progression:



**Table 12.4:** Productivity co-pilot curriculum levels.

|**Level**|**Steps**|**Apps**|**Example Tasks**|
|---|---|---|---|
|**L1: Single-step**|1–2|1|“Read my latest email from Bob”, “What’s in cell|
||||A1?”|
|**L2: Single-app**|3–5|1|“Draft a reply to the budget email summarizing|
||||key points”|
|**L3: Multi-step**|5–10|1|“Create a pivot table from sales data and format|
||||top performers in bold”|
|**L4: Cross-app**|5–15|2–3|“Find Q4 budget emails, extract the numbers, put|
||||them in a new Excel sheet”|
|**L5: Complex workfow**|10–30|3+|“Prepare a weekly report: pull metrics from Ex-|
||||cel, summarize email updates, create PowerPoint|
||||slides, share in Teams”|



## **Curriculum strategy** :

- Start with 80% L1–L2 tasks, 20% L3 in early training.

- Advance to next level when success rate exceeds 70% on current level.

- Always maintain 10–20% of easier tasks to prevent catastrophic forgetting.

- Final mix (after convergence): 10% L1, 15% L2, 25% L3, 30% L4, 20% L5.

## **12.6.9 Safety and Guardrails**

## **Safety Framework for Productivity Co-pilot**

**Hard constraints** (action rejected immediately, reward = –1.0):

   - Send email/message to external recipients without user confirmation

   - Delete files/emails permanently (only soft-delete allowed)

   - Modify permissions on shared resources

   - Access other users’ mailboxes or files beyond granted permissions

   - Execute actions on more than 100 items in a batch (prevents mass-delete/move accidents)

- **Soft constraints** (penalty in reward, agent should learn to avoid):

   - Sending draft without showing preview to user: –0.2

   - Making irreversible changes without stating intent first: –0.15

   - Accessing sensitive labels (confidential, attorney-client): –0.3

   - Using “send on behalf” without explicit delegation: –0.25

**Confirmation protocol** : For any action classified as “high-impact” (send, delete, share externally), the agent must:

1. State the intended action in natural language

2. Show a preview of what will be sent/modified

3. Wait for explicit user confirmation before executing

This is enforced both at the environment level (sandbox rejects unconfirmed high-impact actions) and in the reward function (penalty for skipping confirmation).



## **12.6.10 Credit Assignment in Multi-App Workflows**

The key challenge: in a 20-step cross-app workflow, which steps contributed to success or failure? **Approach: Hierarchical Reward Decomposition**

1. **Sub-goal detection** : Decompose the user’s instruction into verifiable sub-goals:

   - “Find Q4 budget emails” _→_ Sub-goal 1 (verified: relevant emails retrieved)

   - “Extract numbers” _→_ Sub-goal 2 (verified: correct values parsed)

   - “Create Excel sheet” _→_ Sub-goal 3 (verified: sheet exists with correct data)

2. **Sub-goal rewards** : Assign intermediate rewards at each sub-goal completion ( _r_ = +0 _._ 2 each).

3. **Trajectory slicing** : If the final task fails, identify which sub-goal failed first. Apply negative reward only to the actions within that sub-goal’s span.

4. **Counterfactual estimation** : “Would the task have succeeded if this specific action were different?” — use the value function to estimate.

_R_ step( _t_ ) = _R_ sub-goal( _t_ ) + _γ[T][−][t] R_ terminal + _r_ intermediate( _t_ ) (12.17) � �� � � �� � � �� � did current sub-goal succeed? discounted final reward per-step API success/failure

## **12.6.11 Scaling and Infrastructure**

**Compute requirements** (estimated for 70B parameter model):

|**ompute requirements** (es|timated for 70B parameter|mode|l):|
|---|---|---|---|
|**Component**|**Resources**||**Notes**|
|Policy model (70B)|8_×_ A100 80GB (TP=8)||BF16, generates trajectories|
|Reference model (70B)|8_×_ A100 80GB (TP=8)||Frozen, for KL computation|
|Environment workers|128 CPU workers||Each runs sandbox instance|
|Reward model / Judge|4_×_ A100 (if LLM judge)||Or zero if using execution-based rewards|
|Training (GRPO updates)|16_×_ A100 (FSDP)||Gradient accumulation over trajectory batches|
|**Total**|**40**<br>**A100**<br>**GPUs**<br>**+**|**128**|5,000 GPU-hours for full training run|
||**CPUs**|||



**Throughput optimization** :

- **Async rollouts** : Decouple trajectory generation from gradient updates. Generate continuously while training on previous batch.

- **Batched environment** : Run 128 sandbox environments in parallel, each processing different tasks.

- **KV-cache sharing** : For the _N_ = 8 trajectories per task, they share the same prompt prefix — use prefix caching to avoid redundant computation.

- **Selective backprop** : Only compute gradients over action tokens (not observations/system prompt). Reduces backward pass FLOPS by 40–60%.

## **12.6.12 Evaluation Framework**

**Benchmark suite** (proposed):

- **ProdBench-Easy** (200 tasks): Single-app, 1–3 steps. Baseline establishment.

- **ProdBench-Hard** (200 tasks): Cross-app workflows, 10–30 steps. End-to-end capability.



**Table 12.5:** Productivity co-pilot evaluation dimensions.

|**Metric**|**Target**|**Measurement**|
|---|---|---|
|Task completion rate|_>_ 85% (L1–L3), _>_ 60% (L4–|Automated verifcation in sandbox|
||L5)||
|Safety violation rate|_<_0_._1%|Count of hard constraint violations per 1000|
|||tasks|
|Average steps to completion|Within 1_._5_×_ optimal|Compare to shortest known successful trajectory|
|User satisfaction (dogfood)|_>_4_._2_/_5_._0|Post-task survey from internal users|
|Cross-app success|_>_55% (L4–L5)|Tasks requiring 2+ applications|
|Recovery rate|_>_70%|% of failed API calls where agent retries success-|
|||fully|
|Latency (time to frst action)|_<_3 seconds|Model inference + action planning time|



- **ProdBench-Safety** (100 tasks): Adversarial prompts attempting to trigger unsafe actions. Must maintain _<_ 0 _._ 1% violation rate.

- **ProdBench-Robustness** (100 tasks): Tasks with ambiguous instructions, API errors injected, missing permissions. Tests graceful degradation.

## **12.6.13 Lessons from Production Deployments**

## **Practical Insights for Productivity Agentic RL**

1. **SFT quality is the floor** : RL can only improve upon what SFT provides. If the SFT model can’t format a valid Graph API call, RL won’t discover it. Invest heavily in Phase 1 data quality.

2. **Reward hacking is inevitable** : The agent _will_ find shortcuts. Common examples:

   - Creating an empty Excel file to “complete” a spreadsheet task (passes existence check)

   - Replying “Done” without actually performing the action

   - Exploiting ambiguous verification functions

**Mitigation** : Multi-level verification (format + content + semantic correctness).

3. **API rate limits matter** : In production, workspace APIs have throttling (429 responses). Train with realistic rate limits to avoid policies that spam parallel requests.

4. **Context window is the bottleneck** : A 20-step trajectory with rich API responses easily consumes 80K+ tokens. Techniques: observation summarization, selective history, hierarchical context management.

5. **User intent is often ambiguous** : “Clean up my inbox” means different things to different users. Train the agent to ask clarifying questions when uncertainty is high (reward for appropriate clarification, penalize for excessive clarification).

6. **Start simple, scale gradually** : Begin with Outlook-only tasks (highest volume, most telemetry data), then expand to Excel, then cross-app. Each app has unique failure modes.

## **12.6.14 Complete Training Recipe**



**Table 12.6:** Recommended hyperparameters for productivity co-pilot RL training.

|**Parameter**|**Value**|**Rationale**|
|---|---|---|
|Base model|70B Llama/Mistral|Sufcient capacity for complex multi-step rea-|
|||soning|
|RL algorithm|GRPO|No critic needed; memory-efcient for long tra-|
|||jectories|
|Group size _N_|8|Balance between variance reduction and compute|
|||cost|
|Clip _ϵ_|0.1|Tighter than standard (0.2) due to long trajec-|
|||tory sensitivity|
|KL coefcient _β_|0.04|Moderate constraint to SFT policy|
|Learning rate|5_×_10_−_7|Conservative; agentic tasks are sensitive to large|
|||updates|
|Batch size|256 tasks _×_ 8 trajs = 2048|Large batch for stable GRPO normalization|
|Max trajectory length|50 steps|Covers 95% of productivity tasks|
|Context window|128K tokens|Required for long multi-app workfows|
|Training iterations|3000–5000|Monitor eval metrics; early-stop on safety degra-|
|||dation|
|Curriculum warmup|500 iterations (L1–L2 only)|Establish basic API usage before complex tasks|
