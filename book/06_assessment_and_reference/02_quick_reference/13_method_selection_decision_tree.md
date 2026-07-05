---
title: "Method Selection Decision Tree"
chapter: "Quick Reference"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "576–576"
file_path: "book/06_assessment_and_reference/02_quick_reference/13_method_selection_decision_tree.md"
tags: []
---
## **28.13 Method Selection Decision Tree**

1. **Have paired preferences (chosen + rejected)?**

   - Noisy labels _→_ **IPO**

   - Memory-constrained, no SFT done yet _→_ **ORPO**

   - Clean data, limited compute _→_ **DPO**

   - DPO plateaus, want exploration _→_ **Online DPO**

2. **Have only binary feedback (thumbs up/down)?** _→_ **KTO**

3. **Have verifiable rewards (math/code)?** _→_ **GRPO**

4. **Need maximum quality, any cost?** _→_ **PPO**

5. **Want training-free improvement?** _→_ **Best-of-N**
