---
title: "Accessibility and Trust"
chapter: "Agentic UI Frameworks"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "509–510"
file_path: "book/05_agentic_ai/12_agentic_ui_frameworks/08_accessibility_and_trust.md"
tags: []
---
## **26.8 Accessibility and Trust**

Trust is not a feature—it is an emergent property of a system that consistently behaves as expected, explains itself clearly, and recovers gracefully from failures. Agentic UIs must be designed with trust as a first-class concern.

## **26.8.1 Explaining Agent Decisions**

Explainability in agentic UIs goes beyond showing chain-of-thought. It requires:

- **Decision rationale** : For consequential decisions, the agent should explain not just _what_ it decided but _why_ —which factors were considered, what alternatives were rejected, and what assumptions were made.

- **Source attribution** : Claims should be linked to their sources; retrieved documents should be citable.

- **Counterfactual explanations** : “If you had said X instead of Y, I would have done Z”—helping users understand the agent’s decision boundary.

- **Uncertainty quantification** : Explicit statements of confidence, with the factors driving uncertainty.



## **26.8.2 Showing Confidence Levels**

Confidence indicators must be calibrated and meaningful:

- **Verbal confidence** : Natural language expressions (“I’m fairly confident”, “I’m not sure about this”) are more interpretable than numerical probabilities for most users.

- **Visual confidence** : Color coding (green/yellow/red), icon variants, or font weight can encode confidence without adding text.

- **Confidence by claim** : For multi-claim responses, per-claim confidence indicators (e.g., inline footnotes) are more informative than a single response-level score.

## **26.8.3 Undo and Rollback Capabilities**

Every consequential agent action should be undoable where technically feasible:

- **Action log with undo** : A chronological log of all agent actions with an “Undo” button for each reversible action.

- **Snapshot-based rollback** : For stateful tasks (e.g., code editing, document writing), periodic snapshots enable rollback to any prior state.

- **Dry-run mode** : Before executing a plan, the agent can simulate it and show the predicted state changes, allowing the user to approve or modify before any real action is taken.

- **Graceful degradation** : When an undo is not possible (e.g., an email has been sent), the UI clearly communicates this and offers the best available alternative (e.g., sending a follow-up).

## **26.8.4 Audit Trails in the UI**

For enterprise and regulated use cases, audit trails are essential:

- **Immutable action log** : Every agent action, tool call, and human approval is logged with timestamp, user identity, and full parameters.

- **Exportable history** : The audit trail can be exported as JSON, CSV, or PDF for compliance reporting.

- **Diff views** : For document or code modifications, the audit trail includes before/after diffs.

- **Session replay** : The ability to replay an entire agent session, step by step, for debugging or compliance review.

## **26.8.5 Managing User Expectations**

Miscalibrated expectations are a primary source of user distrust. Agentic UIs should actively manage expectations:

- **Capability disclosure** : Clear, accessible documentation of what the agent can and cannot do.

- **Limitation acknowledgment** : When the agent encounters a task outside its capabilities, it says so clearly rather than attempting and failing silently.

- **Uncertainty communication** : Proactive communication of uncertainty, rather than waiting for the user to discover errors.

- **Consistent persona** : A consistent agent identity and communication style builds familiarity and predictability.



## **Trust-Building Through Transparency: A Case Study**

Consider an agent tasked with booking a flight. A low-trust UI presents: “I’ve booked your flight. Confirmation: AA1234.” A high-trust UI presents: (1) a summary of the search parameters used, (2) the alternatives considered and why this flight was selected, (3) the exact actions taken (API calls to the booking system), (4) the confirmation details with a link to the booking, (5) an undo option valid for the next 24 hours, and (6) a note about what the agent cannot do (e.g., “I cannot modify this booking; you’ll need to call the airline directly”). The second UI takes more screen space but builds the user’s confidence that the agent acted correctly and gives them the information needed to verify and recover if needed.
