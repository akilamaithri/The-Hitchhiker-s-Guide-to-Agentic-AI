---
title: "Code Example: Minimal Custom LLM Agent Environment"
chapter: "Agentic Environments and Benchmarks"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "380–384"
file_path: "book/05_agentic_ai/06_agentic_environments_and_benchmarks/08_code_example_minimal_environment.md"
tags: []
---
## **20.8 Code Example: Minimal Custom LLM Agent Environment**

## **Minimal Custom Environment for LLM Agent Training**

The following Python class implements a file-editing environment where the agent must modify a Python file to make a failing test pass. It follows the Gymnasium API adapted for LLM agents.

```
"""
minimal_env.py--Aminimalfile -editingenvironmentforLLMagents.
TheagentreceivesaPythonfilewithabugandafailingtest.
Itmusteditthefileuntilthetestpasses.
Reward:1.0ifalltestspass ,0.0otherwise.
"""
from__future__importannotations
importsubprocess ,shutil ,tempfile ,textwrap
frompathlibimportPath
fromdataclassesimportdataclass ,field
fromtypingimportAny
#---------------------------------------------------------------------------
#Datastructures
#---------------------------------------------------------------------------
@dataclass
classStepResult:
observation:str#TextfedtotheLLM
reward:float#0.0or1.0
terminated:bool#Episodeover(tasksolvedormaxsteps)
truncated:bool#Episodecutshort(budgetexceeded)
info:dict[str ,Any]=field( default_factory =dict)
#---------------------------------------------------------------------------
#Environment
#---------------------------------------------------------------------------
classFileEditEnv:
"""
AGymnasium -styleenvironmentforLLM -basedcoderepair.
Observationspace:str(filecontents+testoutput)
Actionspace:str(oneof:view ,edit ,run_tests ,submit)
Reward:1.0onpassingalltests ,0.0otherwise
"""
MAX_STEPS=20#Hardepisodelimit
TIMEOUT=30#Secondspertestrun
def__init__(self ,buggy_code:str ,test_code:str ,
task_description :str):
self.buggy_code=buggy_code
self.test_code=test_code
self. task_description=task_description
self._workdir:Path|None=None
self._step_count=0
```



```
#------------------------------------------------------------------
#CoreAPI
#------------------------------------------------------------------
defreset(self ,seed:int|None=None)->tuple[str ,dict ]:
"""Initialiseafreshepisode;return(observation ,info)."""
ifself._workdirandself._workdir.exists ():
shutil.rmtree(self._workdir)
self._workdir=Path(tempfile.mkdtemp(prefix="fileenv_"))
self._step_count=0
#Writeinitialfiles
(self._workdir/"solution.py").write_text(self.buggy_code)
(self._workdir/"test_solution .py").write_text(self.test_code)
obs=self. _build_observation (
action_taken="[Episodestart]",
test_output=self._run_tests ()
)
returnobs ,{"step":0}
defstep(self ,action:str)->StepResult:
"""Executeoneagentaction;returnStepResult."""
self._step_count+=1
action=action.strip ()
#---Parseanddispatchaction---
ifaction.startswith("view"):
result_text=self._action_view ()
elifaction.startswith("edit"):
result_text=self._action_edit(action)
elifaction.startswith("run_tests"):
result_text=self._run_tests ()
elifaction.startswith("submit"):
result_text=self._run_tests ()
else:
result_text=(
f"Unknownaction:{action!r}\n"
"Validactions:view|edit<new_content >|"
"run_tests|submit"
)
test_output=self._run_tests ()
passed="passed"intest_outputand"failed"notintest_output
reward=1.0ifpassedelse0.0
terminated=passedoraction.startswith("submit")
truncated=self._step_count>=self.MAX_STEPS
obs=self. _build_observation (action ,test_output)
returnStepResult(obs ,reward ,terminated ,truncated ,
{"step":self._step_count ,
"passed":passed })
defrender(self)->str:
"""Returnahuman -readablesummaryofthecurrentstate."""
ifself._workdirisNone:
return"[Environmentnotinitialised]"
code=(self._workdir/"solution.py").read_text ()
returnf"===solution.py===\n{code }\n"
defclose(self)->None:
"""Releaseresources."""
ifself._workdirandself._workdir.exists ():
shutil.rmtree(self._workdir)
self._workdir=None
```



```
#------------------------------------------------------------------
#Privatehelpers
#------------------------------------------------------------------
def_action_view(self)->str:
code=(self._workdir/"solution.py").read_text ()
returnf"Currentsolution.py:\n‘‘‘python\n{code }\n‘‘‘"
def_action_edit(self ,action:str)->str:
#Expect:edit\n‘‘‘python\n<code >\n‘‘‘
try:
new_code=action.split("‘‘‘python")[1]. split("‘‘‘")[0]
(self._workdir/"solution.py").write_text(new_code)
return"Fileupdatedsuccessfully ."
exceptIndexError:
return"Editfailed:wrapnewcodein‘‘‘python...‘‘‘"
def_run_tests(self)->str:
result=subprocess.run(
["python","-m","pytest"," test_solution .py",
"-v","--tb=short","--no -header"],
cwd=self._workdir ,
capture_output =True ,text=True ,
timeout=self.TIMEOUT
)
returnresult.stdout+result.stderr
def_build_observation (self ,action_taken :str ,
test_output:str)->str:
code=(self._workdir/"solution.py").read_text ()
returntextwrap.dedent(f"""
TASK:{self. task_description }
STEP:{self._step_count }/{ self.MAX_STEPS}
---Lastaction---
{action_taken}
---Currentsolution.py---
{code}
---Testoutput---
{test_output}
---Availableactions---
view#showcurrentfile
edit\n‘‘‘python\n<code >\n‘‘‘#replacefilecontents
run_tests#runpytest
submit#finaliseandendepisode
""").strip ()
#---------------------------------------------------------------------------
#Exampleusage
#---------------------------------------------------------------------------
if__name__=="__main__":
BUGGY="defadd(a,b):\nreturna-b\n"#bug:minusnotplus
TESTS=(
"fromsolutionimportadd\n"
"deftest_add ():assertadd(2,3)==5\n"
)
env=FileEditEnv(BUGGY ,TESTS ,"Fixtheadd()function.")
obs ,_=env.reset(seed =0)
print(obs)
```



```
#Simulateonecorrectedit
fix="edit\n‘‘‘python\ndefadd(a,b):\nreturna+b\n‘‘‘"
result=env.step(fix)
print(f"\nReward:{result.reward}|Terminated:{result.terminated}")
env.close ()
```

**Listing 20.1:** Minimal LLM agent environment following the Gymnasium API.

## **Design Decisions in the Example Environment**

- **Text-only interface** : observations and actions are plain strings, compatible with any LLM.

- **Execution-based reward** : the reward is derived from running the actual test suite, not from an LLM judge. This makes it tamper-proof and perfectly aligned.

- **Isolated subprocess** : tests run in a separate process with a timeout, preventing infinite loops from crashing the training loop.

- **Gymnasium-compatible** : `reset` / `step` / `render` / `close` follow the standard API, enabling drop-in use with RL training frameworks.
