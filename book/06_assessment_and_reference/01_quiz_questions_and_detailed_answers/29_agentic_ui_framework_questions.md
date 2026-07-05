---
title: "Agentic UI Framework Questions"
chapter: "Quiz Questions & Detailed Answers"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "568–569"
file_path: "book/06_assessment_and_reference/01_quiz_questions_and_detailed_answers/29_agentic_ui_framework_questions.md"
tags: []
---
## **27.29 Agentic UI Framework Questions**

## **Q: Compare chat-based vs canvas-based UI paradigms for agents**

**Answer** :

**Chat-based** (ChatGPT; Claude default):

- Linear message stream: user _→_ assistant _→_ user _→_ . . .

- **Pro** : Familiar UX; natural for exploration and Q&A; easy to implement

- **Con** : Generated artifacts (code/documents) are buried in conversation. Hard to iterate on a specific artifact. Context gets lost in long conversations.

**Canvas/Artifact-based** (Claude Artifacts; ChatGPT Canvas; Cursor):

- Side panel displays generated content; chat panel for instructions

- Agent can create and edit and iterate on persistent artifacts

- **Pro** : Artifacts persist independently of chat. Direct editing by user. Version history.

- **Con** : More complex UI; requires artifact type detection; harder to implement streaming to both panels.

## **When to use which** :

- Chat: brainstorming; Q&A; quick tasks; mobile interfaces

- Canvas: code generation; document writing; data analysis — any task with persistent output that needs iteration

- **Hybrid** (most modern UIs): Chat by default; auto-elevate to canvas when detecting code/document/visualization output

**For agent training** : The UI paradigm affects the reward signal. Canvas UIs provide explicit edit feedback (user modifies the artifact) which can be used for online learning. _**Review:** Chapter 25 (Agentic UI Frameworks)._



## **Q: How do you design approval gates for human-in-the-loop agent systems?**

**Answer** : Approval gates pause agent execution at critical points for human review. **Three-tier model** :

1. **Auto-approve** (no gate): Safe reversible actions. Read operations; searches; calculations.

2. **Notify** (soft gate): Potentially impactful but recoverable. Send email; create draft; modify file. Agent proceeds but user is notified and can undo.

3. **Block** (hard gate): Irreversible or high-stakes. Delete data; send money; publish content; execute code with side effects. Agent MUST wait for explicit approval.

## **Design principles** :

- **Minimize interruptions** : Too many gates = user abandons the agent. The 3-tier model lets most actions flow while catching dangerous ones.

- **Show context** : At approval gate display: what action; why (agent’s reasoning); what will change; how to undo.

- **Batch approvals** : If agent needs 5 file writes present them together not one by one.

- **Timeout handling** : If user doesn’t respond within _T_ minutes either retry notification or proceed with safe default or abort gracefully.

- **Learning from approvals** : Track approval/rejection patterns. If users always approve a certain action type consider auto-promoting it.

**Implementation** : Tool annotations (MCP’s `destructiveHint` and `readOnlyHint` ) drive automatic gate assignment. Custom rules can override based on context.

_**Review:** Chapters 17 and 25 (Agent Harness; Agentic UI Frameworks)._
