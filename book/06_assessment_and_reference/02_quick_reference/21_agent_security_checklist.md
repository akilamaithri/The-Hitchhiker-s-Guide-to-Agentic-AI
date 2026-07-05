---
title: "Agent Security Checklist"
chapter: "Quick Reference"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "579–579"
file_path: "book/06_assessment_and_reference/02_quick_reference/21_agent_security_checklist.md"
tags: []
---
## **28.21 Agent Security Checklist**

|**Threat**|**Layer**|**Mitigation**|
|---|---|---|
|Prompt injection (direct)|Input|Input validation, instruction hierarchy, delimiters|
|Prompt injection (indirect)|Tool output|Treat tool output as untrusted; don’t follow in-|
|||structions in retrieved docs|
|Tool misuse|Execution|Least-privilege permissions; `destructiveHint`|
|||gates; sandboxing|
|Data exfltration|Output|Output fltering; restrict tool access to allowed|
|||domains|
|Excessive autonomy|Architecture|Max iterations; cost budgets; human approval|
|||gates|
|Confused deputy|Multi-agent|Verify task origin; capability-based access control|
