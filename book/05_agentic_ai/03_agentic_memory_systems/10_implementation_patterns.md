---
title: "Implementation Patterns"
chapter: "Agentic Memory Systems"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "324–336"
file_path: "book/05_agentic_ai/03_agentic_memory_systems/10_implementation_patterns.md"
tags: []
---
## **17.10 Implementation Patterns**

## **17.10.1 Vector Store Memory with Embeddings**

The most common memory pattern stores entries as embedding vectors alongside metadata (timestamps, importance scores, tags). Retrieval combines cosine similarity with temporal decay, so recent and important memories surface first. Duplicate detection and LRU eviction keep the store bounded.

```
importnumpyasnp
fromdataclassesimportdataclass ,field
fromdatetimeimportdatetime
fromtypingimportOptional
importjson
@dataclass
classMemoryEntry:
"""Asinglememoryentrywithmetadata."""
content:str
embedding:np.ndarray
timestamp:datetime=field( default_factory =datetime.now)
importance:float=0.5
access_count:int=0
last_accessed:Optional[datetime]=None
tags:list[str]=field( default_factory =list)
source:str="agent"
classVectorMemoryStore :
"""
Hybriddense+sparsememorystorewithtemporaldecay.
Supportsimportance -weightedretrievalandLRUeviction.
"""
def__init__(
self ,
embed_fn ,#callable:str->np.ndarray
max_entries:int=10_000 ,
decay_rate:float=0.01,#perhour
recency_weight :float=0.3,
):
self.embed_fn=embed_fn
self.max_entries=max_entries
self.decay_rate=decay_rate
self.recency_weight=recency_weight
self.entries:list[MemoryEntry]=[]
#--Write--------------------------------------------------------------
```



```
defwrite(
self ,
content:str ,
importance:float=0.5,
tags:list[str]|None=None ,
check_duplicates :bool=True ,
)->MemoryEntry:
"""Commitanewmemory ,evictingifatcapacity."""
ifcheck_duplicatesandself. _is_duplicate (content):
returnNone#Skipnear -duplicateentries
embedding=self.embed_fn(content)
entry=MemoryEntry(
content=content ,
embedding=embedding ,
importance=importance ,
tags=tagsor[],
)
iflen(self.entries)>=self.max_entries:
self._evict ()
self.entries.append(entry)
returnentry
def_is_duplicate(self ,content:str ,threshold:float=0.95)->bool:
"""Checkifanear -duplicatealreadyexists."""
ifnotself.entries:
returnFalse
emb=self.embed_fn(content)
sims=self. _cosine_similarities (emb)
returnfloat(np.max(sims))>threshold
def_evict(self):
"""Removetheleastimportant+leastrecententry."""
now=datetime.now()
scores=[]
foreinself.entries:
age_hours=(now-e.timestamp). total_seconds ()/3600
recency=np.exp(-self.decay_rate*age_hours)
score=e.importance*(1-self. recency_weight )\
+recency*self. recency_weight
scores.append(score)
worst_idx=int(np.argmin(scores))
self.entries.pop(worst_idx)
#--Retrieve-----------------------------------------------------------
defretrieve(
self ,
query:str ,
k:int=5,
recency_boost:bool=True ,
)->list[MemoryEntry ]:
"""
Hybridretrieval:densesimilarity+temporalrecency.
Returnstop -kentriessortedbycombinedscore.
"""
ifnotself.entries:
return[]
q_emb=self.embed_fn(query)
dense_scores=self. _cosine_similarities (q_emb)
now=datetime.now()
combined=[]
```



```
fori,(entry ,d_score)inenumerate(
zip(self.entries ,dense_scores )
):
ifrecency_boost:
age_h=(now-entry.timestamp). total_seconds ()/3600
recency=np.exp(-self.decay_rate*age_h)
score=(1-self. recency_weight )*d_score\
+self.recency_weight*recency
else:
score=d_score
combined.append ((score ,i))
combined.sort(reverse=True)
top_k=[self.entries[i]for_,iincombined [:k]]
#Updateaccessmetadata
forentryintop_k:
entry.access_count+=1
entry.last_accessed=now
returntop_k
def_cosine_similarities (self ,query_emb:np.ndarray)->np.ndarray:
"""Vectorizedcosinesimilarityagainstallstoredembeddings."""
matrix=np.stack ([e.embeddingforeinself.entries ])
norms=np.linalg.norm(matrix ,axis=1,keepdims=True)
matrix_norm=matrix/(norms+1e-8)
q_norm=query_emb/(np.linalg.norm(query_emb)+1e-8)
returnmatrix_norm@q_norm
#--Reflect------------------------------------------------------------
defreflect(self ,llm_fn ,k:int=10)->list[str]:
"""
Meta -cognitivereflection:retrieverecentmemories ,
synthesizehigher -levelinsights ,andstorethemback.
"""
iflen(self.entries)<3:
return[]
#Retrieverecenthigh -importancememories
recent=sorted(
self.entries ,key=lambdae:e.timestamp ,reverse=True
)[:k]
context="\n".join(f"-{e.content}"foreinrecent)
#AskLLMtogenerateinsights
prompt=(
"Giventheserecentmemories ,extract2-3high -level"
"insightsorpatterns :\n"+context
)
raw_insights=llm_fn(prompt)
#Storeeachinsightasahigh -importancememory
insights=[]
forlineinraw_insights.strip ().split("\n"):
line=line.strip ().lstrip(" -*").strip ()
iflen(line)>20:
self.write(
f"[INSIGHT]{line}",
importance =0.9 ,
check_duplicates =True ,
)
insights.append(line)
returninsights
```



```
defget_stats(self)->dict:
"""Returnmemorystatisticsformonitoring."""
return{
"total_entries":len(self.entries),
" avg_importance":float(
np.mean ([e.importanceforeinself.entries ])
)ifself.entrieselse0.0,
"oldest_entry":min(
(e.timestampforeinself.entries),default=None
),
}
```

**Listing 17.1:** Vector store memory with embeddings, importance scoring, and hybrid retrieval.

## **17.10.2 Hierarchical Memory Manager**

Inspired by MemGPT [316], this pattern organises memory into three tiers: _hot_ (in-context, immediate access), _warm_ (vector store, fast retrieval), and _cold_ (archival, unlimited capacity). Entries are automatically promoted or demoted based on access frequency and importance—analogous to CPU cache hierarchies.

```
fromenumimportEnum
fromcollectionsimportOrderedDict
classMemoryTier(Enum):
HOT="hot"#In -context:immediateaccess
WARM="warm"#Vectorstore:fastretrieval
COLD="cold"#Archival:slowbutunlimited
classHierarchicalMemoryManager :
"""
Three -tiermemorymanagerinspiredbyMemGPT.
HottierisanLRUcache;warmisavectorstore;
coldisappend -onlyarchivalstorage.
"""
def__init__(
self ,
vector_store:VectorMemoryStore ,
hot_capacity:int=20,#maxentriesinhottier
warm_capacity:int=5_000 ,
llm_summarize_fn =None ,#callableforsummarization
):
self.vector_store=vector_store
self.hot_capacity=hot_capacity
self.warm_capacity=warm_capacity
self.summarize=llm_summarize_fn
#Hottier:ordereddictforLRUsemantics
self.hot:OrderedDict[str ,MemoryEntry]=OrderedDict ()
#Coldtier:append -onlylist(wouldbeaDBinproduction)
self.cold:list[MemoryEntry]=[]
#--Page -in:promotewarm->hot---------------------------------------
defpage_in(self ,query:str ,k:int=3)->list[MemoryEntry ]:
"""
Retrievefromwarmstoreandpromotetohottier.
Evictsleast -recently -usedhotentriesifneeded.
"""
candidates=self.vector_store.retrieve(query ,k=k)
promoted=[]
forentryincandidates:
key=entry.content [:64]#useprefixaskey
ifkeynotinself.hot:
```



```
iflen(self.hot)>=self.hot_capacity :
self._evict_hot ()
self.hot[key]=entry
self.hot.move_to_end(key)
promoted.append(entry)
returnpromoted
def_evict_hot(self):
"""EvictLRUentryfromhottierbacktowarm."""
#OrderedDict:firstitemisLRU
key ,entry=self.hot.popitem(last=False)
#Re -insertintowarmstore(alreadythere ,justupdateaccess)
#Inarealsystem ,we’dupdatethewarmstore ’smetadata
#--Writewithtierassignment------------------------------------------
defwrite(
self ,
content:str ,
importance:float=0.5,
tier:MemoryTier=MemoryTier.WARM ,
)->MemoryEntry:
"""Writetotheappropriatetier."""
iftier==MemoryTier.HOT:
entry=MemoryEntry(
content=content ,
embedding=self.vector_store.embed_fn(content),
importance=importance ,
)
key=content [:64]
iflen(self.hot)>=self.hot_capacity :
self._evict_hot ()
self.hot[key]=entry
returnentry
eliftier==MemoryTier.WARM:
returnself.vector_store .write(content ,importance=importance)
else:#COLD
entry=MemoryEntry(
content=content ,
embedding=np.array ([]) ,#noembeddingforcold
importance=importance ,
)
self.cold.append(entry)
returnentry
#--Summarizeandcompress---------------------------------------------
defcompress_hot_to_warm (self)->Optional[str]:
"""
Summarizehottiercontentsandwritesummarytowarm.
Calledwhenhottierisfullandnewimportantcontentarrives.
"""
ifnotself.hotornotself.summarize:
returnNone
hot_contents="\n".join(
f"-{e.content}"foreinself.hot.values ()
)
summary=self.summarize(
f"Summarizethesememoryentriesconcisely :\n{ hot_contents}"
)
self.vector_store.write(summary ,importance =0.7)
returnsummary
```



```
#--Unifiedretrieval--------------------------------------------------
defretrieve(self ,query:str ,k:int=5)->list[MemoryEntry ]:
"""
Retrievefromalltiers ,prioritizinghot.
Returnsuptokentriessortedbyrelevance.
"""
results=[]
#1.Checkhottier(exact+semantic)
q_emb=self.vector_store.embed_fn(query)
forentryinself.hot.values ():
ifentry.embedding.size>0:
sim=float(
np.dot(q_emb ,entry.embedding)
/(np.linalg.norm(q_emb)*np.linalg.norm(entry.embedding)+1
e-8)
)
ifsim>0.7:
results.append ((sim+1.0,entry))#+1hotbonus
#2.Retrievefromwarmstore
warm_results=self.vector_store .retrieve(query ,k=k)
forentryinwarm_results:
results.append ((0.5 ,entry))
#3.Deduplicateandsort
seen=set()
final=[]
forscore ,entryinsorted(results ,reverse=True):
key=entry.content [:64]
ifkeynotinseen:
seen.add(key)
final.append(entry)
iflen(final)>=k:
break
returnfinal
defget_hot_context (self)->str:
"""Returnhottierasaformattedcontextstring."""
ifnotself.hot:
return""
lines=["[MemoryContext]"]
forentryinlist(self.hot.values ())[ -10:]:#last10
lines.append(f"*{entry.content}")
return"\n".join(lines)
```

**Listing 17.2:** Hierarchical memory manager implementing hot/warm/cold tiers with automatic promotion and demotion.

## **17.10.3 Memory-Augmented Agent Loop**

This pattern, introduced by MemGPT [316] and formalized in the CoALA framework [329], wires the memory system into the agent’s reasoning loop via a _read–act–reflect–write_ cycle: before responding, the agent retrieves relevant memories; after responding, it decides what to store. Special tokens in the LLM output trigger memory operations, giving the model self-directed control over its own persistence.

```
importre
fromtypingimportAny
classMemoryAugmentedAgent :
"""
```



```
AnLLMagentwithafullread -act -reflect -writememorycycle.
ImplementstheMemGPT -styleself -directedmemorymanagement.
"""
SYSTEM_PROMPT="""Youareamemory -augmentedAIassistant.
Youhaveaccesstopersistentmemoryacrossconversations .
Ateachturnyoumayissuememorycommands:
[ MEMORY_SEARCH:<query >]-retrieverelevantmemories
[MEMORY_WRITE:<content >]-storeimportantinformation
[ MEMORY_REFLECT ]-synthesizeinsightsfrommemory
Alwaysthinkstepbystep.Usememorytoavoidrepeatingmistakes
andtopersonalizeyourresponses."""
def__init__(
self ,
llm_fn ,#callable:messages->str
memory_manager :HierarchicalMemoryManager ,
importance_threshold :float=0.6,
max_memory_tokens :int=1500 ,
):
self.llm=llm_fn
self.memory=memory_manager
self. importance_threshold=importance_threshold
self. max_memory_tokens=max_memory_tokens
self. conversation_history :list[dict]=[]
#--Mainagentstep----------------------------------------------------
defstep(self ,user_message:str)->str:
"""
Fullagentstep:
1.Retrieverelevantmemories
2.Constructaugmentedprompt
3.Generateresponse(possiblywithmemorycommands)
4.Executememorycommands
5.Reflectandconsolidate
6.Returnresponsetouser
"""
#Step1:Retrieverelevantmemories
memories=self.memory.retrieve(user_message ,k=5)
memory_context=self. _format_memories (memories)
#Step2:Constructaugmentedprompt
messages=self. _build_messages (user_message ,memory_context )
#Step3:Generateresponse
raw_response=self.llm(messages)
#Step4:Executeanymemorycommandsintheresponse
clean_response ,memory_ops=self. _parse_memory_commands (
raw_response
)
self. _execute_memory_ops (memory_ops ,user_message ,clean_response )
#Step5:Auto -writeimportantinformation
self._auto_write(user_message ,clean_response )
#Step6:Updateconversationhistory
self. conversation_history .append(
{"role":"user","content":user_message}
)
self. conversation_history .append(
{"role":"assistant","content":clean_response }
)
```



```
returnclean_response
#--Memoryretrievalandformatting-----------------------------------
def_format_memories (self ,memories:list[MemoryEntry ])->str:
ifnotmemories:
return""
lines=["Relevantmemories:"]
fori,minenumerate(memories ,1):
age=(datetime.now()-m.timestamp).days
lines.append(
f"[{i}](importance ={m.importance :.1f},"
f"{age}dago){m.content}"
)
return"\n".join(lines)
def_build_messages (
self ,user_message:str ,memory_context :str
)->list[dict ]:
system=self.SYSTEM_PROMPT
ifmemory_context :
system+=f"\n\n{memory_context }"
system+=f"\n\n{self.memory. get_hot_context ()}"
messages=[{"role":"system","content":system }]
#Includerecentconversationhistory(last6turns)
messages.extend(self. conversation_history [ -6:])
messages.append ({"role":"user","content":user_message })
returnmessages
#--Memorycommandparsing---------------------------------------------
def_parse_memory_commands (
self ,response:str
)->tuple[str ,list[dict ]]:
"""Extractandremovememorycommandsfromresponse."""
ops=[]
patterns={
"search":r"\[ MEMORY_SEARCH :\s*(.+?) \]",
"write":r"\[ MEMORY_WRITE :\s*(.+?) \]",
"reflect":r"\[ MEMORY_REFLECT \]",
}
clean=response
forop_type ,patterninpatterns.items ():
formatchinre.finditer(pattern ,response ,re.DOTALL):
content=match.group (1)ifop_type!="reflect"elseNone
ops.append ({"type":op_type ,"content":content })
clean=clean.replace(match.group (0),"").strip ()
returnclean ,ops
def_execute_memory_ops (
self ,
ops:list[dict],
user_msg:str ,
response:str ,
):
"""ExecutememorycommandsissuedbytheLLM."""
foropinops:
ifop["type"]=="search":
results=self.memory.retrieve(op["content"],k=3)
#Pageresultsintohottierforimmediateuse
self.memory.page_in(op["content"],k=3)
elifop["type"]=="write":
self.memory.write(
```



```
op["content"],
importance =0.8 ,#explicitlywritten=important
tier=MemoryTier.WARM ,
)
elifop["type"]=="reflect":
self._reflect ()
#--Auto -writeheuristic-----------------------------------------------
def_auto_write(self ,user_msg:str ,response:str):
"""
Automaticallystoreimportantinformationwithoutexplicitcommand.
Usesasimpleheuristic:writeifresponsecontainsfacts ,
decisions ,oruserpreferences.
"""
importance_keywords=[
"remember","important","notethat","youprefer",
"yournameis","decidedto","theansweris",
"keyinsight","learnedthat",
]
combined=(user_msg+""+response).lower ()
ifany(kwincombinedforkwinimportance_keywords ):
summary=f"User:{user_msg [:100]}|Agent:{response [:200]}"
self.memory.write(
summary ,
importance=self.importance_threshold ,
tier=MemoryTier.WARM ,
)
#--Reflection--------------------------------------------------------
def_reflect(self):
"""
Meta -cognitivereflection:synthesizeinsightsfromrecentmemory.
Storeshigh -levelinsightsbackintosemanticmemory.
"""
recent=self.memory.retrieve("recentimportantevents",k=10)
iflen(recent)<3:
return#Notenoughtoreflecton
recent_text="\n".join(f"-{m.content}"forminrecent)
insight_prompt=[
{"role":"system","content":"Youextracthigh -levelinsights."},
{"role":"user","content":
f"Basedonthesememories ,whatare2-3keyinsights ?\n"
f"{recent_text }\ nRespondwithbulletpointsonly."},
]
insights=self.llm( insight_prompt )
#Storeeachinsightasahigh -importancesemanticmemory
forlineininsights.split("\n"):
line=line.strip ().lstrip("*-").strip ()
iflen(line)>20:
self.memory.write(
f"[INSIGHT]{line}",
importance =0.9 ,
tier=MemoryTier.WARM ,
)
```

**Listing 17.3:** Complete memory-augmented agent loop with read-act-reflect-write cycle.

## **The Read-Act-Reflect-Write Cycle**

The memory-augmented agent loop implements a four-phase cognitive cycle:

1. **Read:** Before acting, retrieve relevant memories to inform the response.



2. **Act:** Generate a response conditioned on retrieved context.

3. **Reflect:** Periodically synthesize higher-level insights from accumulated memories.

4. **Write:** Selectively commit important new information to persistent storage.

This cycle mirrors the _observe-orient-decide-act_ (OODA) loop from military strategy and the _encode-store-retrieve_ model from cognitive psychology. The key insight is that memory is not a passive store but an _active participant_ in cognition.
