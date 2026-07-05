---
title: "Comparison of Major Agentic Environments · Summary"
chapter: "Agentic Environments and Benchmarks"
part: "Part V — Agentic AI"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "384–385"
file_path: "book/05_agentic_ai/06_agentic_environments_and_benchmarks/09_comparison_of_major_environments.md"
tags: []
---
## **20.9 Comparison of Major Agentic Environments**

Table 20.2 summarizes the key properties of the major agentic environments discussed in this section. **Table 20.2:** Comparison of major agentic environments for LLM agents. “SoTA” refers to the best published LLM agent result at the time of writing. Human performance is shown where available.

|**Environment**|**Obs. Type**|**Obs. Type**|**Action**||**Domain**|**# Tasks**|**Human**|**SoTA **|**LLM**|
|---|---|---|---|---|---|---|---|---|---|
||||**Space**|||||||
|WebArena|Text|+|Browser API||Web naviga-|812|78%|_∼_45%||
||DOM||||tion|||||
|VisualWebArena|Screenshot|+|Browser API||Visual web|910|88%|_∼_35%||
||DOM|||||||||
|Mind2Web|Screenshot|+|Browser API||Real<br>web-|2,000|—|_∼_30%||
||DOM||||sites|||||
|OSWorld|Screenshot||Mouse|+|Desktop OS|369|72%|_∼_18%||
||||keyboard|||||||
|WindowsAgentArena|Screenshot||Mouse|+|Windows|154|75%|_∼_20%||
||||keyboard||apps|||||
|SWE-bench Verifed|Text (repo)||Shell + edi-||Code repair|500|100%|_∼_50%||
||||tor|||||||
|GAIA (Level 1)|Text + fles||Tool calls||General QA|165|92%|_∼_55%||
|GAIA (Level 3)|Text + fles||Tool calls||Hard QA|42|92%|_∼_10%||
|NetHack (NLE)|Text|+|Discrete|ac-|Roguelike|—|_>_10k score|_∼_5k score||
||glyphs||tions||game|||||
|Voyager (Minecraft)|Text + code||Code execu-||Open-world|Curriculum|—|15+|tech|
||||tion||game|||tree||
|MLAgentBench|Text + code||Shell + edi-||ML engineer-|13|—|_∼_40%||
||||tor||ing|||||



## **Reading the Comparison Table**

The gap between human performance and SoTA LLM performance is largest for _computer use_ tasks (OSWorld: 72% vs. 18%) and smallest for _code repair_ (SWE-bench: 100% vs. 50%). This pattern reflects the maturity of the action space: LLMs have been trained on vast amounts of code but relatively little screenshot-based interaction data. As computer-use training data accumulates, the gap is expected to narrow.



## **20.10 Summary**

Agentic environments are the substrate on which LLM agents are trained and evaluated. The key takeaways from this section are:

1. **Environments are not optional.** Safe exploration, reproducible evaluation, and curriculum learning all require a structured environment. The gap between chatbot and agent evaluation cannot be bridged without one.

2. **Design all four axes carefully.** Observation space, action space, reward signal, and episode structure each have failure modes that can invalidate an entire benchmark.

3. **The landscape is rich but fragmented.** Code sandboxes, web environments, computer-use environments, SWE environments, scientific environments, games, and multi-agent arenas each test different capabilities. No single environment is sufficient.

4. **Standardization matters.** OpenEnv [366] provides a Gymnasium-style API with Docker isolation and Hugging Face Spaces as a registry—reducing the cost of building new environments and comparing agents across them.

5. **The human gap is real and closing.** Current LLM agents achieve 20–50% of human performance on most benchmarks. The fastest progress is in domains with abundant training data (code) and the slowest in domains requiring fine-grained perception (GUI control).

## **Open Research Questions in Agentic Environments**

- How do we design reward functions for tasks where correctness is subjective or contextdependent?

- Can a single agent architecture generalize across text-based and multimodal environments without task-specific fine-tuning?

- What is the right level of environment fidelity for training? Does training on simplified simulators transfer to real deployments?

- How do we prevent benchmark contamination as LLMs are trained on ever-larger web corpora that may include benchmark solutions?


## **Chapter 21**

## **Model Context Protocol (MCP)**

The rise of tool-augmented language models has created a fragmentation problem: every agent framework, every LLM provider, and every enterprise deployment invents its own mechanism for connecting models to external tools and data sources. The **Model Context Protocol (MCP)** [335], introduced by Anthropic in late 2024, is an open standard designed to solve this problem once and for all—providing a universal, vendor-neutral interface between AI applications and the tools they need.
