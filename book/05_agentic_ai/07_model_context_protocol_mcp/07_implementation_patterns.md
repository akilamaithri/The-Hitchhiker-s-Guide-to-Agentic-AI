---
title: "Implementation Patterns"
chapter: "Model Context Protocol (MCP)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "396–401"
file_path: "book/05_agentic_ai/07_model_context_protocol_mcp/07_implementation_patterns.md"
tags: []
---
## **21.7 Implementation Patterns**

## **21.7.1 Building an MCP Server in Python**

The official Python SDK provides `FastMCP` , a high-level framework that handles protocol negotiation, serialization, and transport automatically. Below is a complete note-taking MCP server:

```
#!/usr/bin/envpython3
"""
AsimpleMCPserverexposingnote -takingtoolsandresources.
Install:pipinstall"mcp[cli]"
Run:mcprunnotes_server.py(stdio)
mcprunnotes_server.py--transportstreamable -http(HTTP)
"""
frompathlibimportPath
frommcp.server.fastmcpimportFastMCP
#--Serversetup--------------------------------------------------------------
mcp=FastMCP("notes -server")
NOTES_DIR=Path.home ()/".notes"
NOTES_DIR.mkdir(exist_ok=True)
#--Tools(LLM -invokedactions)-----------------------------------------------
@mcp.tool ()
defcreate_note(title:str ,content:str ,tags:list[str]|None=None)->str:
"""Createanewtextnotewithagiventitleandcontent.
Usethiswhentheuserwantstosaveinformationforlater.
Returnsthepathwherethenotewassaved.
"""
tags=tagsor[]
safe_title="".join(
cifc.isalnum ()orcin"-_"else"_"forcintitle
).strip ()
note_path=NOTES_DIR/f"{safe_title }.md"
frontmatter=f" ---\ntitle:{title }\ ntags:{tags }\n---\n\n"
note_path.write_text(frontmatter+content ,encoding="utf -8")
returnf"Notesavedto{note_path}"
@mcp.tool ()
defsearch_notes(query:str)->str:
"""Searchnotesbykeyword.Searchesbothtitlesandcontent.
Returnsalistofmatchingnotetitlesandsnippets.
Usethisbeforecreatinganotetocheckifonealreadyexists.
"""
query_lower=query.lower ()
results=[]
fornote_fileinNOTES_DIR.glob("*.md"):
text=note_file.read_text(encoding="utf -8")
ifquery_lowerintext.lower ():
idx=text.lower ().find(query_lower)
snippet=text[max(0,idx-50):idx+100]. replace("\n","")
results.append(f"-**{ note_file.stem }**:...{ snippet }...")
return"\n".join(results)ifresultselsef"Nonotesfoundmatching’{query}’"
#--Resources(contextdatafortheLLM)-------------------------------------
@mcp.resource("notes ://{ title}")
defget_note(title:str)->str:
"""Readanotebytitle."""
note_path=NOTES_DIR/f"{title }.md"
ifnotnote_path.exists ():
raiseValueError(f"Notenotfound:{title}")
```



```
returnnote_path.read_text(encoding="utf -8")
#--Entrypoint----------------------------------------------------------------
if__name__=="__main__":
mcp.run()#defaultstostdiotransport
```

**Listing 21.1:** Complete MCP Server: Note-Taking Tool (FastMCP)

Key differences from older low-level APIs:

- **Declarative tools** : The `@mcp.tool()` decorator infers the JSON Schema from Python type hints and the docstring—no manual `inputSchema` needed.

- **Automatic transport** : `mcp.run()` handles stdio or Streamable HTTP based on how the server is launched.

- **Resources as functions** : `@mcp.resource("uri-template")` exposes data with URI-based routing.

## **21.7.2 Building an MCP Client**

A minimal client that connects to the notes server and calls a tool:

```
importasyncio
frommcpimportClientSession ,StdioServerParameters
frommcp.client.stdioimportstdio_client
asyncdefmain ():
#Connecttothenotesserverviastdio
server_params=StdioServerParameters (
command="python",
args =["notes_server.py"],
env=None#inheritenvironment
)
asyncwithstdio_client(server_params )as(read ,write):
asyncwithClientSession(read ,write)assession:
#Phase1:Initialize
awaitsession.initialize ()
#Phase2:Discoveravailabletools
tools_result=awaitsession.list_tools ()
print("Availabletools:")
fortoolintools_result .tools:
"-
print(f{tool.name }:{tool.description [:60]}...")
#Phase3:Callatool
result=awaitsession.call_tool(
"create_note",
arguments ={
"title":"MCPArchitectureNotes",
"content":"MCPusesJSON -RPC2.0overstdioorHTTP+SSE.",
"tags":["mcp","architecture"]
}
)
print(f"\nToolresult:{result.content [0]. text}")
#Phase4:Listresources
resources=awaitsession. list_resources ()
print(f"\nAvailableresources:{len(resources.resources)}")
asyncio.run(main ())
```

**Listing 21.2:** MCP Client: Connecting and Calling Tools



## **21.7.3 Connecting to Multiple Servers Simultaneously**

A host application typically manages multiple server connections. The pattern uses a connection pool:

```
importasyncio
fromcontextlibimportAsyncExitStack
frommcpimportClientSession ,StdioServerParameters
frommcp.client.stdioimportstdio_client
classMCPHost:
"""ManagesconnectionstomultipleMCPservers."""
def__init__(self):
self.sessions:dict[str ,ClientSession ]={}
self.tool_registry:dict[str ,tuple[str ,object ]]={}
self._exit_stack=AsyncExitStack ()
asyncdefconnect(self ,name:str ,params:StdioServerParameters ):
"""ConnecttoanamedMCPserverandregisteritstools."""
read ,write=awaitself._exit_stack. enter_async_context (
stdio_client(params)
)
session=awaitself._exit_stack. enter_async_context (
ClientSession(read ,write)
)
awaitsession.initialize ()
self.sessions[name]=session
#Registeralltoolsfromthisserver
tools=awaitsession.list_tools ()
fortoolintools.tools:
self.tool_registry[tool.name]=(name ,tool)
print(f"Registeredtool’{tool.name}’fromserver’{name}’")
asyncdefcall_tool(self ,tool_name:str ,arguments:dict):
"""Routeatoolcalltotheappropriateserver."""
iftool_namenotinself.tool_registry :
raiseValueError(f"Unknowntool:{tool_name}")
server_name ,_=self.tool_registry [tool_name]
session=self.sessions[server_name]
returnawaitsession.call_tool(tool_name ,arguments)
asyncdefget_all_tools(self)->list:
"""Returnalltoolsacrossallconnectedservers."""
return[toolfor_,toolinself. tool_registry .values ()]
asyncdefclose(self):
awaitself._exit_stack.aclose ()
asyncdefmain ():
host=MCPHost ()
#Connecttomultipleserversconcurrently
awaitasyncio.gather(
host.connect("filesystem",StdioServerParameters (
command="npx",args =["-y"," @modelcontextprotocol /server -filesystem",
"/home/user"]
)),
host.connect("github",StdioServerParameters (
command="npx",args =["-y"," @modelcontextprotocol /server -github"]
)),
host.connect("notes",StdioServerParameters (
command="python",args =["notes_server .py"]
)),
```



```
)
```

```
#Alltoolsavailablethroughasingleinterface
all_tools=awaithost.get_all_tools ()
print(f"Totaltoolsavailable:{len(all_tools)}")
awaithost.close ()
asyncio.run(main ())
```

**Listing 21.3:** Multi-Server MCP Host Pattern

## **21.7.4 Error Recovery and Reconnection**

Production MCP clients must handle server crashes and network interruptions:

```
importasyncio
importlogging
frommcpimportClientSession ,StdioServerParameters
frommcp.client.stdioimportstdio_client
logger=logging.getLogger(__name__)
asyncdefresilient_tool_call (
params:StdioServerParameters ,
tool_name:str ,
arguments:dict ,
max_retries:int=3,
backoff_base:float=1.0
):
"""Callatoolwithautomaticreconnectiononfailure."""
forattemptinrange(max_retries):
try:
asyncwithstdio_client(params)as(read ,write):
asyncwithClientSession (read ,write)assession:
awaitsession.initialize ()
returnawaitsession.call_tool(tool_name ,arguments)
except(ConnectionError ,TimeoutError ,OSError)ase:
ifattempt==max_retries-1:
raise
wait_time=backoff_base*(2**attempt)
logger.warning(
f"Toolcallfailed(attempt{attempt +1}/{ max_retries }):{e}."
f"Retryingin{wait_time :.1f}s..."
)
awaitasyncio.sleep(wait_time)
```

**Listing 21.4:** Resilient MCP Connection with Retry Logic
