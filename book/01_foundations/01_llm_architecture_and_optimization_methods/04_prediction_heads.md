---
title: "Prediction Heads: What Transformers Output"
chapter: "LLM Architecture and Optimization Methods"
part: "Part I — Foundations"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "47–51"
file_path: "book/01_foundations/01_llm_architecture_and_optimization_methods/04_prediction_heads.md"
tags: []
---
## **1.4 Prediction Heads: What Transformers Output**

The transformer body produces contextual hidden states **h** _t ∈_ R _[d]_ for each position. What we _do_ with these hidden states—the **prediction head** —defines the task. The same transformer backbone can serve radically different purposes simply by swapping the head.

## **1.4.1 Language Modeling Head (Pretraining)**

The standard LM head projects the final hidden state to vocabulary logits and trains with crossentropy loss over the next token:



> 🖼 [Figure: image omitted from PDF extraction]

**Figure 1.7:** The same transformer backbone supports different tasks by swapping the prediction head. All three heads used in this paper share identical architecture below the final projection layer.

> 🖼 [Figure: image omitted from PDF extraction]

> 🖼 [Figure: image omitted from PDF extraction]

## **LM Head Properties**

- **Training objective** : Causal language modeling (predict next token for every position)

- _T_

- • **Loss** : _L_ LM = _− T_[1] � _t_ =1[log] _[ P]_[(] _[x][t][|][x][<t]_[)]

- **Label** : Every token is both input (shifted right) and target (shifted left)

- **Used during** : Pretraining on large corpora (trillions of tokens)

- **Key insight** : The model learns general language understanding as a byproduct of next-token prediction

## **1.4.2 Conditional Generation Head (SFT / Instruction Following)**

For supervised fine-tuning (SFT), the architecture is _identical_ to the LM head—the same linear projection to vocabulary logits. The difference is purely in _what we compute loss on_ :

> 🖼 [Figure: image omitted from PDF extraction]

## **Conditional Head – Key Differences from LM Head**

- **Loss masking** : Only compute loss on the _response_ tokens, not the prompt/instruction. The prompt provides context but no gradient signal.

- **Conditioning** : The model learns to generate responses _conditioned on_ specific instruction formats (system prompts, user queries, tool calls).

- **Format tokens** : Special tokens ( `<|user|>` , `<|assistant|>` ) guide the model to produce structured outputs.

- **Used during** : SFT on curated instruction-response pairs; also during RL policy generation (the policy head that produces actions/responses).

## **Same Head – Different Training Signal**

The LM head and SFT head are architecturally identical (same **W** head). The only difference is that during SFT, we mask the loss on prompt tokens. This subtle change transforms a general text predictor into a instruction-following assistant. The head learns to “activate” different generation modes based on the conditioning context.



## **1.4.3 Value Head (Regression for RL)**

In reinforcement learning (PPO, GRPO), we need to estimate _how good_ a state is—this requires a scalar output, not vocabulary logits. The **value head** replaces the LM projection with a simple regression layer:

_V_ ( _st_ ) = **w** value _[T][·]_ **[ h]** _[t]_[+] _[ b][ ∈]_[R] (1.9)

where **w** value _∈_ R _[d]_ and _b ∈_ R.

## **Value Head Properties**

- **Output** : Single scalar (expected cumulative reward from this state)

- **Loss** : MSE between predicted and actual returns: _LV_ = _T_[1] � _t_[(] _[V]_[ (] _[s][t]_[)] _[ −][R][t]_[)][2]

- **Architecture** : Linear layer R _[d] →_ R[1] (sometimes with a small MLP: _d →_ 256 _→_ 1)

- **Backbone sharing** : Often shares the transformer body with the policy (with a separate value head), or uses a completely separate critic network

- **Used during** : PPO advantage estimation (GAE), reward model scoring

## **1.4.4 Head Selection Summary**

**Table 1.9:** Prediction heads used throughout this paper and their training contexts.

|**Head**|**Output**|**Loss**|**Stage**|**Purpose**||
|---|---|---|---|---|---|
|LM Head|R_|V|_|Cross-entropy|Pretraining|Learn language||
|||(all tokens)||from raw|text|
|Conditional Head|R_|V|_|Cross-entropy|SFT|Learn to|follow|
|||(response only)||instructions||
|Value Head|R1|MSE|RL (PPO)|Estimate|state|
|||||value for|advan-|
|||||tage||
|Reward Head|R1|Pairwise ranking|RM training|Score<br>response||
|||||quality||



## **Head Initialization Matters**

When adding a value head to a pretrained LM, initialize it near zero (small random weights). If initialized with large values, the initial value estimates will be wildly wrong, causing huge advantages and unstable PPO updates. Common practice: initialize the final linear layer with _N_ (0 _,_ 1 _/√d_ ) or simply zeros.

## **1.4.5 HuggingFace Implementation**

```
fromtransformersimport(
AutoModelForCausalLM ,#LMhead(pretraining+SFT)
AutoModelForSequenceClassification ,#Rewardhead
AutoTokenizer ,
)
fromtrlimportAutoModelForCausalLMWithValueHead#Valuehead(PPO)
importtorch
```

```
model_name="meta -llama/Llama -3.1 -8B-Instruct"
tokenizer=AutoTokenizer. from_pretrained (model_name)
#===1.LMHead(Pretraining/SFT)===
#ThedefaultCausalLMmodel--projectshiddenstatestovocablogits
lm_model=AutoModelForCausalLM . from_pretrained (
```



```
model_name ,
torch_dtype=torch.bfloat16 ,
device_map="auto",
)
#lm_model.lm_head:Linear(hidden_size->vocab_size)
#Output:logitsofshape(batch ,seq_len ,vocab_size)
inputs=tokenizer("ThecapitalofFranceis",return_tensors ="pt")
outputs=lm_model (** inputs)
next_token_logits=outputs.logits [:,-1,:]#(batch ,vocab_size)
probs=torch.softmax(next_token_logits ,dim=-1)
#===2.ConditionalHead(SFT)===
#ArchitecturallyidenticaltoLMhead--differenceisinlossmasking
#DuringSFT ,weonlycomputelossonresponsetokens:
messages=[
{"role":"user","content":"Whatis2+2?"},
{"role":"assistant","content":"4"},
]
formatted=tokenizer. apply_chat_template (messages ,return_tensors ="pt")
labels=formatted.clone ()
#Maskprompttokens(setto-100socross -entropyignoresthem)
prompt_len=len(tokenizer. apply_chat_template (messages [:1]))
labels [:,:prompt_len]=-100
loss=lm_model(input_ids=formatted ,labels=labels).loss
#===3.ValueHead(PPOCritic)===
#AddsaLinear(hidden_size->1)ontopoftheLMbackbone
value_model=AutoModelForCausalLMWithValueHead . from_pretrained (
model_name ,
torch_dtype=torch.bfloat16 ,
device_map="auto",
)
#value_model.v_head:Linear(hidden_size->1)
#ReturnsbothLMlogitsANDper -tokenvalueestimates
inputs=tokenizer("Explainquantumcomputing",return_tensors ="pt")
lm_logits ,loss ,values=value_model(
**inputs ,return_dict=False
)
#valuesshape:(batch ,seq_len ,1)--scalarestimatepertoken
#===4.RewardHead(RewardModel)===
#Classificationhead:Linear(hidden_size->1)onlasttoken
reward_model=AutoModelForSequenceClassification . from_pretrained (
model_name ,
num_labels =1,#singlescalaroutput
torch_dtype=torch.bfloat16 ,
device_map="auto",
)
#Scoresentiresequencebypoolingthelasttoken ’shiddenstate
inputs=tokenizer("Goodresponsehere",return_tensors ="pt")
reward_score=reward_model (** inputs).logits#shape:(batch ,1)
```

**Listing 1.3:** Loading and using different prediction heads with HuggingFace.

## **Weight Tying: LM Head = Embedding Matrix Transposed**

Most modern LLMs _tie_ the LM head weights with the input embedding matrix: `lm_head.weight = model.embed_tokens.weight` . This means the LM head is _not_ a separately learned layer—it reuses the embedding table. Benefits: fewer parameters ( _|V| × d_ saved), better generalization, and the geometric structure of the embedding space directly determines token probabilities. You can verify this in HuggingFace: `model.lm_head.weight is model.model.embed_tokens.weight` returns `True` for most models.
