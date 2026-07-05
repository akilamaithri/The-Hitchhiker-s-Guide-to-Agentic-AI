#!/usr/bin/env python3
"""Fix three issues:
1. Delete wrong single-file 03_transformer_architecture.md (keep _part1/_part2)
2. Delete wrong 05_optimization_theory.md + parts; re-extract 1.5 only; add 06_flash_attention.md
3. Write Ch2 sections 01_gpu_architecture.md and 02_vllm_pagedattention.md
"""
import re, pathlib

BASE = pathlib.Path("/Users/S4160163/Documents/Books/The-Hitchhiker-s-Guide-to-Agentic-AI")
RAW  = BASE / "raw_extracted.md"
BOOK = BASE / "book"

TITLE  = "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
AUTHOR = "Haggai Roitman"
PAGES  = 603

IMG_RE   = re.compile(r'\*\*==>.*?intentionally omitted.*?<==\*\*')
RUN_RE   = re.compile(r'_H\. Roitman.*Hitchhiker.*_')
PGNUM_RE = re.compile(r'^\d{1,3}$')

def clean(lines):
    out = []
    for ln in lines:
        s = ln.rstrip()
        if RUN_RE.search(s): continue
        if PGNUM_RE.match(s.strip()): continue
        s = IMG_RE.sub("> 🖼 [Figure: image omitted from PDF extraction]", s)
        out.append(s)
    while out and not out[0].strip():  out.pop(0)
    while out and not out[-1].strip(): out.pop()
    return out

def wc(lines):
    return sum(len(l.split()) for l in lines)

def est_pg(line_idx):
    return max(1, min(PAGES, round(line_idx / 29290 * PAGES)))

def write_section(rel_path, title, chapter, part, start_idx, body_lines):
    pg_s = est_pg(start_idx)
    pg_e = est_pg(start_idx + len(body_lines))
    hdr = f"""---
title: "{title}"
chapter: "{chapter}"
part: "{part}"
book: "{TITLE}"
author: "{AUTHOR}"
pages: "{pg_s}–{pg_e}"
file_path: "book/{rel_path}"
tags: []
---

"""
    out_path = BOOK / rel_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(hdr + "\n".join(body_lines) + "\n", encoding="utf-8")
    print(f"  WROTE {rel_path} ({wc(body_lines)}w)")

print(f"Reading {RAW} ...")
raw = RAW.read_text(encoding="utf-8", errors="replace").splitlines()
print(f"  {len(raw)} lines.")

# ── Fix 1: delete wrongly-written single file for 1.3 (keep parts) ──────────
p = BOOK / "01_foundations/01_llm_architecture_and_optimization_methods/03_transformer_architecture.md"
if p.exists():
    p.unlink()
    print(f"DELETED {p.name}")

# ── Fix 2: delete all 1.5 files; re-extract 1.5 and 1.6 separately ──────────
for name in ["05_optimization_theory.md",
             "05_optimization_theory_part1.md",
             "05_optimization_theory_part2.md"]:
    p = BOOK / "01_foundations/01_llm_architecture_and_optimization_methods" / name
    if p.exists():
        p.unlink()
        print(f"DELETED {name}")

# 1.5: lines 2480–2950 (0-indexed; grep lines 2481–2951)
sec15 = clean(raw[2480:2951])
write_section(
    "01_foundations/01_llm_architecture_and_optimization_methods/05_optimization_theory.md",
    "Optimization Theory for LLM Training",
    "LLM Architecture and Optimization Methods",
    "Part I — Foundations",
    2480, sec15
)

# 1.6 Flash Attention: lines 2951–3101
sec16 = clean(raw[2951:3101])
write_section(
    "01_foundations/01_llm_architecture_and_optimization_methods/06_flash_attention.md",
    "Flash Attention",
    "LLM Architecture and Optimization Methods",
    "Part I — Foundations",
    2951, sec16
)

# ── Fix 3: Ch2 sections ───────────────────────────────────────────────────────
# 2.1 GPU Architecture: lines 4749–5071
sec21 = clean(raw[4749:5071])
write_section(
    "01_foundations/02_systems_foundations_for_llms/01_gpu_architecture.md",
    "GPU Architecture",
    "Systems Foundations for LLMs",
    "Part I — Foundations",
    4749, sec21
)

# 2.2 vLLM / PagedAttention: lines 5071–5357
sec22 = clean(raw[5071:5357])
write_section(
    "01_foundations/02_systems_foundations_for_llms/02_vllm_pagedattention.md",
    "vLLM and PagedAttention",
    "Systems Foundations for LLMs",
    "Part I — Foundations",
    5071, sec22
)

print("\nFix complete.")
