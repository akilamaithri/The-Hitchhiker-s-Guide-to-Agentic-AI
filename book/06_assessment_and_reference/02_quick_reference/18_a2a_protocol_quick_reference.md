---
title: "A2A Protocol Quick Reference"
chapter: "Quick Reference"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "578–578"
file_path: "book/06_assessment_and_reference/02_quick_reference/18_a2a_protocol_quick_reference.md"
tags: []
---
## **28.18 A2A Protocol Quick Reference**

|**Concept**|**Description**|||||
|---|---|---|---|---|---|
|Agent Card|JSON at `/.well-known/agent.json` — name, skills, supported|||||
||content types|||||
|Task|Unit of work: `id`, `status`, `artifacts`. Lifecycle:|||submitted _→_||
||working _→_completed/failed|||||
|Message|Communication unit within a|task|(role: user/agent, parts:||text/-|
||fle/data)|||||
|Artifact|Output produced by the agent (structured data, fles, generated|||||
||content)|||||
|Push Notifcations|Webhook-based<br>updates|for|long-running|tasks|(via|
||`tasks/pushNotification/set`)|||||



**Key endpoints** : `tasks/send` (create/update), `tasks/get` (poll status), `tasks/sendSubscribe` (SSE stream).
