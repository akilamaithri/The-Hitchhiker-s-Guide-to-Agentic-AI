---
title: "21.10 MCP for Agent Training · 21.11 Summary"
chapter: "Chapter 21 — Model Context Protocol (MCP)"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "401–404"
file_path: "book/05_agentic_ai/07_model_context_protocol_mcp/10_mcp_for_agent_training.md"
tags: []
---

## 21.10 MCP for Agent Training

Beyond deployment, MCP has significant implications for _training_ tool-using agents. This section explores how MCP can serve as infrastructure for reinforcement learning and supervised fine-tuning of LLMs.

### 21.10.1 MCP Servers as RL Environment Interfaces

In reinforcement learning for LLMs (see Section 3), the agent must interact with an environment to receive rewards. MCP servers provide a natural, standardized interface for this:

- **Action space**: The set of available tools defines the agent's action space. MCP's `tools/list` endpoint provides a structured, machine-readable action space that can be dynamically updated.

- **Observation space**: MCP resources provide structured observations. A coding environment might expose the current file contents, test results, and error messages as resources.

- **Reward signals**: Tool call results can encode reward signals. A test-running tool might return `{"passed": 8, "failed": 2, "reward": 0.8}` alongside the test output.

- **Environment reset**: A `reset_environment` tool can restore the environment to its initial state between episodes.

## SWE-bench as an MCP Environment

The SWE-bench benchmark (software engineering tasks from real GitHub issues) can be implemented as an MCP server:

- **Tools**: `read_file`, `write_file`, `run_tests`, `apply_patch`, `search_codebase`

- **Resources**: Current file tree, failing test output, issue description

- **Reward**: Fraction of tests passing after the agent's changes

Any RL training framework that speaks MCP can train on SWE-bench without custom environment code.

### 21.10.2 Standardized Action Spaces via MCP

One challenge in training tool-using agents is that different environments have different action spaces, making it difficult to transfer learned policies. MCP provides a **universal action space abstraction**:

> 🖼 [Figure: equation defining the MCP action space as the union of tool sets across connected servers]

where _S_ is the set of connected MCP servers and Tools(_s_) is the tool set of server _s_. The agent learns a policy _π_(_a | o, A_MCP) that conditions on the available action set, enabling zero-shot generalization to new tool sets.

The JSON Schema format for tool parameters provides a **structured action representation** that the LLM can parse and generate reliably. This is more tractable than free-form API documentation and enables systematic exploration of the action space during training.

### 21.10.3 Recording Tool-Use Trajectories for SFT

MCP's structured protocol makes it easy to record high-quality tool-use trajectories for supervised fine-tuning:

```python
import json
import time
from dataclasses import dataclass, field, asdict
from typing import Any
from mcp import ClientSession

@dataclass
class ToolCallRecord:
    timestamp: float
    tool_name: str
    arguments: dict[str, Any]
    result: dict[str, Any]
    duration_ms: float
    is_error: bool

@dataclass
class Trajectory:
    task_description: str
    tool_calls: list[ToolCallRecord] = field(default_factory=list)
    final_answer: str = ""
    success: bool = False
    total_reward: float = 0.0

class RecordingMCPClient:
    """Wraps an MCP session to record all tool calls for SFT data."""
    def __init__(self, session: ClientSession, trajectory: Trajectory):
        self.session = session
        self.trajectory = trajectory

    async def call_tool(self, name: str, arguments: dict) -> Any:
        start = time.monotonic()
        result = await self.session.call_tool(name, arguments)
        duration = (time.monotonic() - start) * 1000
        self.trajectory.tool_calls.append(ToolCallRecord(
            timestamp=time.time(),
            tool_name=name,
            arguments=arguments,
            result={"content": [c.text for c in result.content
                                 if hasattr(c, "text")]},
            duration_ms=duration,
            is_error=result.isError
        ))
        return result

    def save_trajectory(self, path: str):
        with open(path, "w") as f:
            json.dump(asdict(self.trajectory), f, indent=2)
```

**Listing 21.5:** Trajectory Recording Middleware for SFT Data Collection

Recorded trajectories can be converted to instruction-following training examples:

```python
def trajectory_to_sft_example(traj: Trajectory) -> dict:
    """Convert a recorded MCP trajectory to a chat-format SFT example."""
    messages = [
        {"role": "system", "content": (
            "You are a helpful assistant with access to tools. "
            "Use tools to complete tasks step by step."
        )},
        {"role": "user", "content": traj.task_description}
    ]
    for i, call in enumerate(traj.tool_calls):
        call_id = f"call_{i:04d}"
        # Assistant decides to call a tool
        messages.append({
            "role": "assistant",
            "content": None,
            "tool_calls": [{
                "id": call_id,
                "type": "function",
                "function": {
                    "name": call.tool_name,
                    "arguments": json.dumps(call.arguments)
                }
            }]
        })
        # Tool returns a result
        messages.append({
            "role": "tool",
            "content": json.dumps(call.result),
            "tool_call_id": call_id,
        })
    # Final answer
    messages.append({
        "role": "assistant",
        "content": traj.final_answer
    })
    return {
        "messages": messages,
        "metadata": {
            "success": traj.success,
            "reward": traj.total_reward,
            "num_tool_calls": len(traj.tool_calls)
        }
    }
```

**Listing 21.6:** Converting MCP Trajectories to SFT Training Examples

## MCP as a Universal Gym for Tool-Using Agents

Could MCP serve as the `gymnasium` (formerly OpenAI Gym) of tool-using LLM training? The analogy is compelling: just as Gym standardized RL environments for robotics and game-playing agents, MCP could standardize tool environments for language agents. Key open questions:

- **Reward specification**: How should rewards be encoded in MCP responses? A standard `reward` field in tool results would enable plug-and-play RL training.

- **Episode management**: MCP sessions map naturally to episodes, but reset semantics need standardization.

- **Observation spaces**: Resources provide observations, but structured observation schemas (analogous to Gym's `observation_space`) are not yet standardized.

- **Benchmark suites**: A collection of MCP-compatible benchmark environments (coding, web navigation, data analysis) would accelerate research.

## 21.11 Summary

The Model Context Protocol represents a significant step toward standardizing how AI agents interact with the world. By reducing the _N × M_ integration problem to _N_ + _M_, MCP lowers the barrier to building capable, tool-augmented AI systems. Its key design decisions—JSON-RPC 2.0 as the wire format, stateful sessions, four core primitives (tools, resources, prompts, sampling), and a clear security model—reflect hard-won lessons from the LSP and USB ecosystems.

For practitioners building RL-trained agents, MCP offers a particularly compelling value proposition: a standardized, extensible interface for defining action spaces, collecting training trajectories, and deploying trained agents across diverse environments. As the ecosystem matures and benchmark suites emerge, MCP may become the de facto substrate for tool-using agent research—the gymnasium of the LLM era.

> 🖼 [Figure: "MCP at a Glance" summary table]

| Property | Value |
|---|---|
| Wire protocol | JSON-RPC 2.0 |
| Transports | stdio, Streamable HTTP |
| Core primitives | Tools, Resources, Prompts, Sampling |
| Session model | Stateful (persistent connection) |
| Tool schema format | JSON Schema (Draft 7) |
| Security model | Host-enforced consent + trust hierarchy |
| Primary use case | Standardized LLM ↔ tool integration |
| RL relevance | Standardized action spaces + trajectory recording |
| Official SDKs | Python, TypeScript (Node.js) |
| License | Open standard (MIT) |
