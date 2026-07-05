---
title: "Rule-Based Rewards for RLVR"
chapter: "Reward Model Training"
part: "Part II — RL Methods for LLMs"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "179–181"
file_path: "book/02_rl_methods_for_llms/06_reward_model_training/05_rule_based_rewards_for_rlvr.md"
tags: []
---
## **9.5 Rule-Based Rewards for RLVR**

Reinforcement Learning from Verifiable Rewards (RLVR) uses deterministic, rule-based reward functions instead of learned reward models. This substantially reduces reward hacking (though models can still exploit format tricks, edge cases, or test memorization) and is the approach used in DeepSeek-R1 [15].

## **Rule-Based Reward Functions in TRL**

```
importre
defformat_reward(completions ,** kwargs):
"""Rewardforusing<think >... </ think ><answer >... </ answer >format."""
rewards=[]
pattern=r"<think >.*? </ think >\s*<answer >.*? </ answer >"
forcompletionincompletions:
text=completion [0]["content"]
rewards.append (1.0ifre.fullmatch(pattern ,text ,re.DOTALL)else0.0)
returnrewards
defcorrectness_reward (completions ,ground_truth ,** kwargs):
"""Rewardforcorrectfinalanswer."""
rewards=[]
forcompletion ,gtinzip(completions ,ground_truth):
text=completion [0]["content"]
match=re.search(r"<answer >(.*?) </answer >",text ,re.DOTALL)
ifmatch:
answer=match.group (1).strip ()
rewards.append (1.0ifanswer==gtelse0.0)
else:
rewards.append (0.0)
returnrewards
defcode_execution_reward (completions ,test_cases ,** kwargs):
"""Rewardforcodethatpassestestcases."""
importsubprocess ,tempfile ,os
rewards=[]
forcompletion ,testsinzip(completions ,test_cases):
code=completion [0]["content"]
passed=0
fortestintests:
withtempfile. NamedTemporaryFile (
mode="w",suffix=".py",delete=False
)asf:
f.write(code+"\n"+test)
fname=f.name
```



```
try:
result=subprocess.run(
["python",fname],capture_output =True ,
timeout =5,text=True
)
passed+=int(result.returncode==0)
exceptException:
pass
finally:
os.unlink(fname)
rewards.append(passed/len(tests))
returnrewards
```

## **Rule-Based Reward Pitfalls**

- **Format gaming** : models learn to produce the correct format without correct content. Always combine format and correctness rewards.

- **Test case leakage** : if test cases are in the training data, the model memorises them.

- **Timeout exploitation** : models may generate code that times out (avoiding failure). Use strict timeouts and penalise timeouts explicitly.

- **Reward sparsity** : binary rewards (0/1) can be too sparse for complex tasks. Consider partial credit or intermediate rewards.

## **– 9.6 Multi-Objective Rewards Combination Strategies**

When training with multiple reward signals, the combination strategy significantly affects the final policy.

## **Multi-Reward Combination Strategies**

1. **Weighted sum** : _r_ =[�] _n[w][n][r][n]_[.][Simple][but][sensitive][to][scale.]

2. **Normalise then sum (GDPO)** : normalise each reward to zero mean and unit variance within the group, then sum with weights. Scale-invariant.

3. **Lexicographic** : optimise rewards in priority order; only consider lower-priority rewards when higher-priority ones are tied.

4. **Constrained** : maximise primary reward subject to constraints on secondary rewards.

5. **Pareto** : maintain a Pareto front of policies and select based on preference.

## **Multi-Reward Training in TRL**

```
fromtrlimportGRPOConfig ,GRPOTrainer
config=GRPOConfig(
#GDPO:normaliseeachrewardindependently
multi_objective_aggregation =" normalize_then_sum ",
reward_weights =[1.0 ,0.3,0.1] ,#correctness ,format ,length
num_generations =8,
)
trainer=GRPOTrainer(
model=model ,
reward_funcs =[
correctness_reward ,
format_reward ,
length_penalty_reward ,
],
```



```
args=config ,
train_dataset=dataset ,
)
```
