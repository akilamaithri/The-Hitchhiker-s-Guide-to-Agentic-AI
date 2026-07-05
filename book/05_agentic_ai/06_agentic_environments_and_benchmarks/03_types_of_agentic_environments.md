---
title: "Types of Agentic Environments"
chapter: "Agentic Environments and Benchmarks"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "372–374"
file_path: "book/05_agentic_ai/06_agentic_environments_and_benchmarks/03_types_of_agentic_environments.md"
tags: []
---
## **20.3 Types of Agentic Environments**

## **20.3.1 Code Execution Sandboxes**

The most fundamental agentic environment for LLMs is a code execution sandbox: the agent writes code, the sandbox runs it, and the output is returned. This simple loop underlies a surprising fraction of real-world agent deployments.

**Docker-based isolation** is the most common approach. Each episode spawns a fresh container from a known image, executes the agent’s code inside it, and destroys the container at episode end. Network access, filesystem writes, and process spawning can all be controlled at the container level.1

**E2B** (Environments to Benchmarks)2 provides a managed cloud sandbox API: the agent sends code over HTTP, E2B executes it in an isolated Firecracker microVM that boots in under 200 ms, and returns stdout/stderr. E2B handles the infrastructure complexity of container lifecycle management, making it easy to integrate into agent training loops.

**Modal** 3 offers a similar managed execution model with stronger GPU support, making it suitable for agents that need to run ML workloads as part of their task.

## **Sandbox Escape and Security**

Code execution sandboxes are a primary attack surface. A sufficiently capable agent (or a promptinjected payload) may attempt to escape the sandbox via kernel exploits, network exfiltration, or resource exhaustion. Defense-in-depth is essential: combine container isolation with seccomp profiles, read-only root filesystems, network egress filtering, and CPU/memory cgroups. Never run agent-generated code with host-level privileges.

## **20.3.2 Web Environments**

Web environments present the agent with a browser and ask it to complete tasks on real or simulated websites.

**WebArena** [267] provides a self-hosted testbed of four functional web applications—an e-commerce store, a social forum, a GitLab instance, and a CMS—plus a map service, totalling 812 long-horizon tasks. The agent interacts via a browser automation API; tasks require multi-step navigation, form filling, and information retrieval. Human performance is approximately 78%; state-of-the-art LLM agents achieve around 35–45%.

**VisualWebArena** [354] extends WebArena with visually grounded tasks that require interpreting images on web pages. The observation is a screenshot paired with an accessibility tree; the agent must ground its actions in both modalities.

**Mind2Web** [355] is a large-scale dataset of 2,000 tasks across 137 real websites, collected via human demonstrations. Unlike WebArena, Mind2Web focuses on generalization to unseen websites, making it a harder out-of-distribution test.

## **WebArena Task Example**

**Task** : “Find the cheapest red dress under $50 on the e-commerce site and add it to the cart.” **Agent trajectory** :



1. Navigate to the clothing category.

2. Apply color filter: red.

3. Sort by price ascending.

4. Identify the first item under $50.

5. Click “Add to Cart”.

6. Verify cart contents.

The environment checks the final cart state against the ground truth item; reward is 1 if correct, 0 otherwise.

## **20.3.3 Computer Use Environments**

Computer use environments give the agent control of a full desktop operating system, observed through screenshots and/or accessibility APIs.

**OSWorld** [356] tests desktop automation across three operating systems (Ubuntu, Windows, macOS) with 369 tasks spanning productivity apps (LibreOffice, VS Code, Chrome, GIMP, etc.). The agent observes screenshots and acts via `pyautogui` -style mouse and keyboard commands. The human–agent gap is stark: annotators succeed on roughly 72% of tasks while the strongest LLM agent manages only _∼_ 18%, underscoring the difficulty of pixel-level GUI control.

**WindowsAgentArena** [357] focuses specifically on Windows 11, with 154 tasks across 19 applications. It emphasizes enterprise workflows: Excel formulas, PowerPoint editing, Outlook email management.

## **The Screenshot Bottleneck**

Computer use agents face a fundamental challenge: screenshots are high-dimensional (typically 1920 _×_ 1080 _×_ 3 pixels) but most of the information is irrelevant to the current action. Efficient agents learn to attend to small regions of the screen, use accessibility trees to identify interactive elements by name rather than pixel coordinate, and maintain a compact working memory of previously visited UI states.

## **20.3.4 Software Engineering Environments**

Software engineering (SWE) environments ask the agent to solve real-world programming tasks: fixing bugs, implementing features, writing tests.

**SWE-bench** [266] draws on 2,294 real pull requests from 12 widely-used Python projects (Django, Flask, scikit-learn, among others). Each instance pairs an issue description with a held-out test suite that passes only after the correct patch is applied. The agent must understand the repository structure, locate the relevant code, implement a fix, and verify it with the test suite. The **SWEbench Verified** subset (500 issues) has been human-validated for correctness and is the standard evaluation target.

**SWE-agent** [232] is both a benchmark environment and an agent framework. It introduces the _Agent-Computer Interface_ (ACI): a set of shell commands optimized for LLM agents (e.g., `search_file` , `open` , `edit` ) that reduce the action space complexity compared to raw bash.

## **SWE-bench Workflow**

**Input** : A GitHub issue description and the full repository at the commit where the issue was filed. **Agent actions** : `find_file` , `view` , `edit` , `python -m pytest tests/` . **Reward** : 1 if all target tests pass after the agent’s patch; 0 otherwise. No partial credit.



## **20.3.5 Scientific Research Environments**

Scientific research environments push agents toward autonomous knowledge generation: reading papers, forming hypotheses, designing experiments, and interpreting results.

**PaperQA2** [358] is a retrieval-augmented agent that answers scientific questions by searching a corpus of PDFs, extracting relevant passages, and synthesizing an answer with citations. It serves as both a tool and a benchmark for literature-grounded reasoning.

**AI Scientist** [359] is an end-to-end research automation system: given a research direction, the agent generates hypotheses, writes and runs experiments, interprets results, and produces a draft paper. The environment includes a Python execution sandbox, a literature search API, and a LaTeX compiler.

**MLAgentBench** [360] evaluates agents on machine learning engineering tasks: improving model accuracy on a given dataset within a compute budget. The agent can read data, write training scripts, run experiments, and iterate.

## **20.3.6 Game and Simulation Environments**

Games provide rich, long-horizon environments with well-defined reward signals and no real-world consequences.

**NetHack** [361] is a procedurally generated roguelike with an enormous state space, requiring long-term planning, inventory management, and adaptation to unexpected events. The NetHack Learning Environment (NLE) provides a Gym-compatible interface.

**Voyager / Minecraft** [228] uses the Minecraft game engine as an open-ended environment. Voyager introduces a curriculum of progressively harder tasks (collect wood _→_ craft tools _→_ build shelter _→_ explore the Nether) and a skill library that accumulates reusable code snippets across episodes.

**GAIA** [362] poses 466 questions that demand chained tool use—web search, code execution, file parsing—graded into three difficulty levels by the number of reasoning steps involved. The benchmark starkly exposes the gap between human capability ( _∼_ 92% accuracy) and current LLM agents (GPT-4 with plugins scored _∼_ 15% at launch; later systems reach _∼_ 30%).

## **20.3.7 Multi-Agent Environments**

Multi-agent environments involve two or more LLM agents interacting with each other and/or a shared world.

- **Negotiation** : agents with private utility functions must reach a deal through dialogue. Classic environments include DealOrNoDeal [363] and CaSiNo [364].

- **Debate** : two agents argue opposing positions; a judge agent (or human) evaluates the quality of arguments. Used to elicit truthful reasoning via adversarial pressure.

- **Collaborative task completion** : agents with complementary capabilities (planner, executor, critic) must coordinate to complete a task neither could solve alone. Frameworks include AutoGen [338], CrewAI [341], and MetaGPT [365].

- **Competitive games** : agents play zero-sum games (chess, Go, poker) where the opponent is itself an LLM agent. Self-play in these environments has produced superhuman performance in narrow domains.
