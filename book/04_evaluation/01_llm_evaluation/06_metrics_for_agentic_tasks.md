---
title: "Metrics for Agentic Tasks"
chapter: "LLM Evaluation"
part: "Part IV — Evaluation"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "278–280"
file_path: "book/04_evaluation/01_llm_evaluation/06_metrics_for_agentic_tasks.md"
tags: []
---
## **14.6 Metrics for Agentic Tasks**

Agentic LLMs operate in environments, take sequences of actions, and must complete multi-step tasks. Standard generation metrics are insufficient; agentic evaluation requires metrics that capture task completion, efficiency, and the quality of intermediate steps.

## **14.6.1 Task Success Rate**

The primary metric for agentic tasks is the task success rate (TSR): the fraction of tasks for which the agent achieves the specified goal state:

> 🖼 [Figure: image omitted from PDF extraction]

Goal achievement is typically verified by a deterministic oracle (e.g., checking database state, file system state, or test case execution). For tasks with partial credit, a graded success metric can be defined:

> 🖼 [Figure: image omitted from PDF extraction]

## **14.6.2 Trajectory Efficiency**

A successful agent should complete tasks with minimal unnecessary actions. Trajectory efficiency measures the ratio of the optimal trajectory length to the agent’s actual trajectory length:

> 🖼 [Figure: image omitted from PDF extraction]

where _L[∗]_ is the length of the shortest successful trajectory (computed by an oracle or human expert) and _L_ agent is the number of actions taken by the agent. _η ∈_ (0 _,_ 1] with _η_ = 1 indicating optimal efficiency. For failed trajectories, _η_ = 0.

A complementary metric is the _redundancy rate_ : the fraction of agent actions that are not present in any optimal trajectory.

## **14.6.3 Tool-Use Accuracy**

For agents that invoke external tools (APIs, code interpreters, search engines), tool-use accuracy measures the correctness of tool calls:

> 🖼 [Figure: image omitted from PDF extraction]

A tool call is correct if (a) the correct tool is selected, (b) the arguments are valid, and (c) the call is made at the appropriate point in the trajectory. Partial credit can be assigned for correct tool selection with incorrect arguments.



## **14.6.4 Multi-Step Reasoning Accuracy**

For tasks requiring chains of reasoning (e.g., multi-hop QA, mathematical problem solving), step-level accuracy measures the fraction of reasoning steps that are correct:

> 🖼 [Figure: image omitted from PDF extraction]

where _Sτ_ is the set of reasoning steps in trajectory _τ_ . Step correctness can be verified by a process reward model (PRM) or by human annotation.

## **14.6.5 SWE-bench Methodology**

SWE-bench [266] evaluates LLMs on real-world software engineering tasks: given a GitHub issue description and the repository codebase, the model must generate a patch that resolves the issue. Evaluation proceeds as follows:

1. The model is given the issue description and relevant code context.

2. The model generates a patch (unified diff format).

3. The patch is applied to the repository.

4. The repository’s test suite is executed; the task is successful if all tests pass.

The primary metric is **% Resolved** : the fraction of issues for which the generated patch passes all tests. SWE-bench Verified is a curated subset of 500 problems verified by human annotators to be solvable and unambiguous. SWE-bench Lite is a 300-problem subset designed for faster evaluation.

## **SWE-bench Key Statistics (as of 2024)**

- **Full benchmark:** 2,294 tasks from 12 popular Python repositories.

- **Best open-source agent:** _∼_ 43% resolved (SWE-bench Verified).

- **Human performance:** _∼_ 87% resolved (with 15 minutes per task).

- **Evaluation cost:** _∼_ $0.25 per task for API-based models.

## **14.6.6 WebArena Methodology**

WebArena [267] evaluates agents on realistic web navigation tasks in a sandboxed browser environment. The benchmark includes 812 tasks across five web applications (e-commerce, social forum, collaborative development, content management, and maps). Evaluation:

- **Functional evaluation:** The task outcome is verified by checking the application state (e.g., “Was the item added to the cart?”, “Was the post created?”).

- **URL-based evaluation:** For navigation tasks, the final URL is compared to the expected URL.

- **Program-based evaluation:** A custom evaluator script checks complex conditions (e.g., “Is the price less than $50?”).

The primary metric is task success rate. Human performance is approximately 78%; state-of-the-art agents achieve approximately 35–45%.
