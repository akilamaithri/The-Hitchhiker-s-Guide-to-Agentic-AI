---
title: "22.2 Skill Architecture Patterns"
chapter: "Chapter 22 — Agent Skills"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "406–407"
file_path: "book/05_agentic_ai/08_agent_skills/02_skill_architecture_patterns.md"
tags: []
---

## 22.2 Skill Architecture Patterns

### 22.2.1 Static Skill Loading

The simplest pattern: skills are loaded at agent initialization based on configuration. The agent always has access to all its skills.

```python
# Pseudocode -- framework-agnostic pattern
agent = Agent(
    model="claude-sonnet-4-20250514",
    skills=["code-review", "documentation", "testing"],
    # Each skill adds prompts, tools, and knowledge to the agent
)
```

**Pros:** Simple, predictable, low latency.

**Cons:** Context window waste when skills are unused; doesn't scale to hundreds of skills.

### 22.2.2 Dynamic Skill Discovery

The agent selects which skills to activate based on the current task. A skill router (often a lightweight classifier or embedding-based matcher) determines relevance:

```python
# Pseudocode -- framework-agnostic pattern
relevant_skills = skill_router.match(
    user_request=message,
    available_skills=skill_registry,
    max_skills=3
)
agent.activate(relevant_skills)
```

**Pros:** Scales to large skill libraries; context-efficient.

**Cons:** Routing errors can miss relevant skills; adds latency.

### 22.2.3 Hierarchical Skill Composition

Skills can depend on other skills, forming a DAG. A high-level skill (e.g., "Deploy Application") may invoke sub-skills ("Run Tests", "Build Docker Image", "Update DNS"):

- Skills declare dependencies explicitly

- The orchestrator resolves the dependency graph before execution

- Sub-skills can be shared across multiple parent skills
