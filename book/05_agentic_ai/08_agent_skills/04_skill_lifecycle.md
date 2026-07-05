---
title: "22.4 Skill Lifecycle · 22.5 Skill Registries and Marketplaces · 22.6 Skills vs. Fine-Tuning"
chapter: "Chapter 22 — Agent Skills"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "409–410"
file_path: "book/05_agentic_ai/08_agent_skills/04_skill_lifecycle.md"
tags: []
---

## 22.4 Skill Lifecycle

1. **Discovery**: The system identifies which skills are available (registry, marketplace, local definitions).

2. **Selection**: Based on the user request, relevant skills are matched and loaded.

3. **Activation**: Skill prompts, tools, and knowledge are injected into the agent's context.

4. **Execution**: The agent uses the skill's capabilities to accomplish the task.

5. **Deactivation**: Skill context is removed to free context window space for subsequent tasks.

6. **Learning**: Execution results may update the skill's few-shot examples or fine-tune routing.

## 22.5 Skill Registries and Marketplaces

Production skill systems require infrastructure:

- **Skill manifest**: A structured description (name, capabilities, required tools, input/output schema) enabling automatic discovery and routing.

- **Version control**: Skills evolve; agents need to pin specific versions for reproducibility.

- **Dependency resolution**: Skills may require specific MCP servers, API keys, or other skills.

- **Permission model**: Not all agents should have access to all skills (security, cost, capability boundaries).

- **Marketplace**: Organizations can publish, share, and install skills — analogous to package managers for code.

## Skill Manifest Example

A skill manifest declares everything an orchestrator needs to load and invoke a skill. No industry-standard schema exists yet; below is an illustrative format that captures common fields across real implementations (Anthropic MCP, OpenAI function specs, LangChain tool definitions):

```json
// Illustrative schema -- not a specific SDK format
{
  "name": "code-review",
  "description": "Review code changes for bugs, style, and security issues",
  "version": "2.1.0",
  "requires": {
    "tools": ["file_read", "grep", "git_diff"],
    "mcp_servers": ["github"],
    "models": ["claude-sonnet-4-20250514"]
  },
  "input_schema": {
    "type": "object",
    "properties": {
      "repo": {"type": "string"},
      "pr_number": {"type": "integer"}
    }
  },
  "prompts": ["skills/code-review/system.md"],
  "knowledge": ["skills/code-review/style-guide.md"]
}
```

## 22.6 Skills vs. Fine-Tuning

A natural question: why use runtime skill injection instead of fine-tuning the model?

**Table 22.2:** Skills (in-context) vs. fine-tuning for adding capabilities.

| **Dimension** | **Skills (In-Context)** | **Fine-Tuning** |
|---|---|---|
| Deployment speed | Instant | Hours–days |
| Flexibility | Swap/combine at runtime | Fixed at training time |
| Context cost | Uses context window | Zero runtime cost |
| Deep behavior change | Limited by context length | Deep parametric change |
| Multi-tenant | Different skills per user | Same model for all |
| Maintenance | Update text files | Retrain on new data |

In practice, the two approaches are complementary: fine-tuning provides _base capabilities_ (instruction following, tool use format, reasoning), while skills provide _task-specific expertise_ layered on top at runtime.
